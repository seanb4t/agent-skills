# /// script
# requires-python = ">=3.11"
# ///
"""Shared readers of the OpenSpec review step: the OpenSpec root, a change's schema, review.md.

Standard library only, because the gate and the hint import it inside a 10 second hook.
"""

from __future__ import annotations

from collections.abc import Callable
import contextlib
import dataclasses
from dataclasses import dataclass
import hashlib
import importlib.util
import itertools
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
SUITE_REVIEW = HERE.parents[1] / 'suite-review' / 'scripts' / 'suite_review.py'
REVIEW_LINT = HERE.parents[1] / 'review-lint' / 'scripts' / 'review_lint.py'
SCHEMA_NAME = 'spec-driven-reviewed'
SCENARIO = re.compile(r'^#### Scenario: (.+?)\s*$', re.M)
LINE_KEY = re.compile(r'^([A-Za-z_][\w-]*):\s*(.*?)\s*$')
SCHEMA_VALUE = re.compile(r'^[A-Za-z0-9][\w.-]*$')
SCHEMA_PATH = HERE / 'review_handoff_schema.json'
_severity_rank = None


def severity_rank() -> dict:
    """Severity word to rank, from `$defs.severity` of the handoff schema, read on first use so an import never fails."""
    global _severity_rank
    if _severity_rank is None:
        _severity_rank = {word: rank for rank, word in enumerate(handoff_schema()['$defs']['severity']['enum'])}
    return _severity_rank


def scope_words() -> list[str]:
    """The scope words of `$defs.scope` of the handoff schema, from the widest, in-change, which asks for the most work."""
    return handoff_schema()['$defs']['scope']['enum']


def consequence_words() -> list[str]:
    """The consequence words of `$defs.consequence` of the handoff schema."""
    return handoff_schema()['$defs']['consequence']['enum']
# The quote-level secret heuristics. Narrower than suite_review's SECRET_LINE, which screens whole added
# lines and may drop a path or an rg pattern: here a false positive rejects a review finding. secret_quote()
# adds the suite's credential table from suite_review.py, so the known shapes exist once. A run of 40 or more
# base64 characters counts only when it holds a digit, + or =: a long name of letters alone is no secret,
# and the hex alternative still catches a run of hex letters. A value that is a name, or a dotted chain of
# names, followed by `(`, `[` or `::` is code that reads the secret (`password = password.expose()`), not the
# secret itself. A `::` path separator is no assignment. A literal such as `P.ssw0rd99` or `hunter2.` still counts.
QUOTE_HEURISTICS = (r'(?i)(?:api[_-]?key|secret|token|passw(?:or)?d|\bpw)[\w-]*\s*(?:=|:(?!:))\s*'
                    r'(?![A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*(?:\(|\[|::))\S{6,}'
                    r'|\bbearer\s+[A-Za-z0-9._~+/=-]{16,}'
                    r'|(?<![\w/.-])(?=[A-Za-z+=]*[0-9+=])[A-Za-z0-9+=]{40,}(?![\w/.-])|\b[0-9a-f]{32,}\b')
# A run of exactly 40 hex characters after a commit word (`head: <id>`, `commit <id>`) is a git commit id, which
# a finding may quote. A bare 40-hex run still counts: a legacy token has that shape.
COMMIT_ID = re.compile(r'(?i)\b(?:head|commit|sha|rev|revision|hash)\b\S{0,2}\s*[0-9a-f]{40}\b')
# A Go test function name of 40 or more characters has the shape of a long base64 run and is none. The
# pattern is case-sensitive on purpose, unlike QUOTE_HEURISTICS: `testA...` and `TESTA...` are no Go test names.
GO_TEST_NAME = re.compile(r'\b(?:Test|Benchmark|Fuzz|Example)[A-Z_][A-Za-z0-9_]{32,}\b')
# A dependency pinned to a commit: `module@<40 hex>`. Only dependency_text() blanks it, for the dependency field.
DEPENDENCY_COMMIT = re.compile(r'@[0-9a-fA-F]{40}$')
_secret_quote = None


class SecretQuote:
    """QUOTE_HEURISTICS plus CREDENTIALS, with commit ids in context and Go test names blanked before the search."""

    def __init__(self, pattern: re.Pattern):
        self.pattern = pattern

    def search(self, text: str):
        return self.pattern.search(GO_TEST_NAME.sub(' ', COMMIT_ID.sub(' ', text)))


class PriorUnreadable(Exception):
    """The prior file is absent, unreadable, or no JSON array of objects with a string `id`."""


def prior_ids_of(path: Path) -> set[str]:
    """The `id` of every entry of a prior file, a JSON array of ledger rows. Raises PriorUnreadable for any other file."""
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError, RecursionError) as error:
        raise PriorUnreadable(f'{type(error).__name__}: {error}') from None
    if not isinstance(data, list) or not all(isinstance(e, dict) and isinstance(e.get('id'), str) for e in data):
        raise PriorUnreadable('the prior file is no JSON array of objects with an id')
    return {entry['id'] for entry in data}


def dependency_text(value: str) -> str:
    """A `dependency` evidence value with a commit-id version blanked, for the secret search."""
    return DEPENDENCY_COMMIT.sub('@', value)


def load_module(name: str, path: Path):
    """Import a script by path, registered in sys.modules so its dataclasses resolve."""
    if name in sys.modules and getattr(sys.modules[name], '__file__', None) == str(path):
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def secret_quote() -> 'SecretQuote':
    """The pattern a quote, a claim or a run command must not match: QUOTE_HEURISTICS plus CREDENTIALS."""
    global _secret_quote
    if _secret_quote is None:
        table = load_module('suite_review', SUITE_REVIEW).CREDENTIAL_PATTERN
        _secret_quote = SecretQuote(re.compile(QUOTE_HEURISTICS + '|' + table))
    return _secret_quote


def handoff_schema() -> dict:
    """review_handoff_schema.json beside this file: the lens names, the phases and the status and severity words."""
    return json.loads(SCHEMA_PATH.read_text())


class NonFiniteNumber(ValueError):
    """A JSON text holds NaN, Infinity, -Infinity or a number too large for a float."""


def strict_loads(text: str):
    """json.loads that takes finite numbers only. Every comparison with NaN is false, so NaN passes a range check."""
    def finite(literal: str) -> float:
        value = float(literal)
        if not math.isfinite(value):
            raise NonFiniteNumber(f'{literal[:40]} is not a finite number')
        return value
    return json.loads(text, parse_constant=finite, parse_float=finite)


def delta_scenarios(change_root: Path) -> list[str]:
    """Every `#### Scenario:` heading of the change's delta specs, in file and document order, once each. A name has
    no surrounding space, and a line separator inside it is a space, so it compares equal to its matrix cell."""
    names: dict[str, None] = {}
    for spec in sorted((change_root / 'specs').rglob('*.md')):
        found = SCENARIO.finditer(spec.read_text(errors='replace'))
        names.update((' '.join(m.group(1).splitlines()).strip(), None) for m in found)
    return list(names)
DELTA_SECTION = re.compile(r'^## (ADDED|MODIFIED|REMOVED|RENAMED) Requirements\s*$')
REQUIREMENT = re.compile(r'^### Requirement: (.+?)\s*$')


@dataclass(frozen=True)
class DeltaRequirement:
    """One ADDED or MODIFIED requirement of one delta spec: its capability (the spec's directory under `specs/`),
    its heading and the headings of its scenarios, each as delta_scenarios() writes it."""
    capability: str
    name: str
    scenarios: tuple[str, ...]


TASK_LINE = re.compile(r'^- \[.\] (\d+(?:\.\d+)*)\s+(.*)$')
TASK_GROUP = re.compile(r'^##(?!#)\s+(.*?)\s*$')
POST_MERGE = re.compile(r'(?:\d+(?:\.\d+)*\.?\s+)?post-merge(?![\w-])', re.I)  # the title of the group of proof tasks
COVERS = re.compile(r'.*Covers:\s*(.*)$', re.S)  # the last Covers: of the task
# A task can name the phrase in backticks, as a read check can, so a phrase in a code span starts no command.
VERIFY_WITH = re.compile(r'(?<!`)\bVerify\s+with\b(.*?)(?:(?<!`)\bCovers:|$)', re.I | re.S)
# A read check starts and ends at words with their capital letter and outside a code span. So a statement can hold the
# words `verify with` and the text `Covers: none` in backticks, and a task can name the phrase in backticks.
READ_CHECK_START = r'(?<!`)\bVerify\s+by\s+a\s+read\s+of\b'
READ_CHECK = re.compile(READ_CHECK_START + r'(.*?)(?=' + READ_CHECK_START + r'|(?<!`)\bVerify\s+with\b|(?<!`)\bCovers:|$)',
                        re.S)
READ_CHECK_PARTS = re.compile(r'\s*`([^`\n]+)`\s*(?::(.*))?', re.S)  # the path, then a colon and the statement
BACKTICKED = re.compile(r'`([^`\n]+)`')


@dataclass(frozen=True)
class Task:
    """One task of a tasks.md: its number, its text with the indented continuation lines joined, whether its group makes
    it a proof task, and the indexes of its lines in the text split at each newline."""
    number: str
    body: str
    proof: bool
    lines: tuple[int, ...]


def tasks_of(text: str) -> list[Task]:
    """Each task of TEXT, a tasks.md, in order. A task under a `## Post-merge` heading is a proof task."""
    found: list[list] = []
    proof = open_task = False
    lines = text.split('\n')
    for index, (line, outside) in enumerate(zip(lines, prose_flags(lines))):
        match = TASK_LINE.match(line.rstrip('\r'))
        group = TASK_GROUP.match(line) if outside else None  # a `##` line of a fence is no heading
        if match:
            found.append([match.group(1), match.group(2).strip(), proof, [index]])
            open_task = True
        elif open_task and line[:1] in (' ', '\t') and line.strip():
            found[-1][1] += ' ' + line.strip()
            found[-1][3].append(index)
        elif line.strip():
            open_task = False
            if group:
                proof = bool(POST_MERGE.match(group.group(1)))
    return [Task(number, body, marked, tuple(lines)) for number, body, marked, lines in found]


LIST_ITEM = re.compile(r'(?:[-*+]|\d+[.)])\s|[-*+]\[')  # a list item at the first column, so no sub-item of a task


def post_merge_problems(text: str) -> list[str]:
    """What makes a `## Post-merge` group of TEXT, a tasks.md, lose a proof: a list item that tasks_of() does not read
    as a task, and a group with no task."""
    problems: list[str] = []
    title, held = None, 0

    def close():
        if title is not None and not held:
            problems.append(f'the group `## {title}` holds no task')

    lines = text.split('\n')
    for line, outside in zip(lines, prose_flags(lines)):
        if not outside:
            continue
        group = TASK_GROUP.match(line)
        if group:
            close()
            title, held = (group.group(1), 0) if POST_MERGE.match(group.group(1)) else (None, 0)
        elif title is not None and TASK_LINE.match(line.rstrip('\r')):
            held += 1
        elif title is not None and LIST_ITEM.match(line):
            problems.append(f'`{line.strip()}` under `## {title}` is not read as a task; write `- [ ] <number> <text>`')
    close()
    return problems


def covers_of(body: str) -> list[str] | None:
    """The names of the `Covers:` list of one task, split at `;`, or None without that list. `none` is one of the names."""
    covers = COVERS.search(body)
    if not covers:
        return None
    names = (name.strip().rstrip('.').strip() for name in covers.group(1).split(';'))
    return [name for name in names if name]


def without_read_checks(body: str) -> str:
    """The text of one task with a space in place of each read check."""
    return READ_CHECK.sub(' ', body)


def verify_commands_of(body: str) -> list[str]:
    """The backticked commands after `Verify with` in one task, each run of white space as one space. No part of a read
    check is a command: not its path, and not a backticked word of its statement."""
    verify = VERIFY_WITH.search(without_read_checks(body))
    return [squash(span) for span in BACKTICKED.findall(verify.group(1))] if verify else []


@dataclass(frozen=True)
class ReadCheck:
    """One read check of a task: the task number, the path of the document and the statement that the document must
    make. The path and the statement mean something only when the read check is whole: a read check of another form can
    leave both empty."""
    task: str
    path: str
    statement: str

    @property
    def whole(self) -> bool:
        return bool(self.path) and bool(re.search(r'\w', self.statement))


def read_checks_of(task: Task) -> list[ReadCheck]:
    """The read checks of one task, also the ones that are not whole: `Verify by a read of`, a path in backticks, a
    colon and a statement. A statement ends before the next verification and before `Covers:`."""
    checks = []
    for found in READ_CHECK.finditer(task.body):
        parts = READ_CHECK_PARTS.match(found.group(1))
        checks.append(ReadCheck(task.number, parts.group(1).strip() if parts else '',
                                squash(parts.group(2) or '') if parts else ''))
    return checks


def task_read_checks(change_root: Path) -> list[ReadCheck]:
    """The read checks of each task of the change's tasks.md, in order. A missing tasks.md gives none."""
    try:
        text = (change_root / 'tasks.md').read_text(errors='replace')
    except OSError:
        return []
    return [check for task in tasks_of(text) for check in read_checks_of(task)]


PROOF_COLUMNS = ('task', 'requirements', 'reviewed', 'ran', 'exit', 'commit')


def proof_tasks_of(text: str) -> list[Task]:
    """The proof tasks of TEXT, a tasks.md."""
    return [task for task in tasks_of(text) if task.proof]


def proof_rows(text: str) -> list[dict] | None:
    """The rows of `## Post-merge proofs`, or None when review.md has no such section."""
    if '## Post-merge proofs' not in text.splitlines():
        return None
    return markdown_table(section(text, '## Post-merge proofs'))


def landing_commit(root: Path, branch: str, review: str, head: str) -> str | None:
    """The newest first-parent commit of BRANCH that added `head: HEAD` to the file REVIEW, a path from the top of the
    repository, else None. Raises ValueError when git cannot read BRANCH."""
    found = git(git_top(root), 'log', '--first-parent', '--no-show-signature', '--no-textconv', '--no-ext-diff',
                '--format=%H', f'-Shead: {head}', branch, '--', review)
    if found.returncode:
        raise ValueError(f'git log {branch} failed: {found.stderr.strip()}')

    def holds(rev: str) -> bool:
        shown = git(root, 'show', f'{rev}:{review}')
        return shown.returncode == 0 and read_frontmatter(shown.stdout).get('head') == head

    return next((commit for commit in found.stdout.split() if holds(commit) and not holds(f'{commit}^')), None)


def descends(root: Path, commit: str, ancestor: str) -> bool:
    """True when COMMIT is ANCESTOR or descends from it."""
    return git(root, 'merge-base', '--is-ancestor', ancestor, commit).returncode == 0


def change_landing(root: Path, change_root: Path, head: str) -> str | None:
    """The landing commit of the change whose record names HEAD, else None. Raises ValueError when git fails."""
    review, _ = change_paths(root, change_root)
    return landing_commit(root, default_branch(root), review, head)


def task_verify_commands(change_root: Path) -> set[str]:
    """The backticked commands after `Verify with` in each task of the change's tasks.md, each run of white space as
    one space. A task with two commands gives both; a missing tasks.md gives none."""
    try:
        text = (change_root / 'tasks.md').read_text(errors='replace')
    except OSError:
        return set()
    return {command for task in tasks_of(text) for command in verify_commands_of(task.body)}


def delta_requirement_blocks(change_root: Path) -> list[DeltaRequirement]:
    """Every `### Requirement:` under the ADDED and MODIFIED sections of the change's delta specs, in file and
    document order, with its capability and its `#### Scenario:` headings. A heading in two specs comes once per
    spec."""
    blocks: list[DeltaRequirement] = []
    specs = change_root / 'specs'
    for spec in sorted(specs.rglob('*.md')):
        capability = spec.parent.relative_to(specs).as_posix()
        kind, name, scenarios = None, None, []
        for line in spec.read_text(errors='replace').splitlines() + ['## end']:
            if line.startswith('## ') or REQUIREMENT.match(line):
                if name is not None:
                    blocks.append(DeltaRequirement(capability, name, tuple(scenarios)))
                name, scenarios = None, []
            section_match = DELTA_SECTION.match(line)
            if section_match:
                kind = section_match.group(1)
                continue
            if line.startswith('## '):
                kind = None
            found = REQUIREMENT.match(line)
            if found and kind in ('ADDED', 'MODIFIED'):
                name = found.group(1)
            elif name is not None and SCENARIO.match(line):
                scenarios.append(SCENARIO.match(line).group(1).strip())
    return blocks


def delta_requirements(change_root: Path) -> list[str]:
    """The `### Requirement:` names under the ADDED and MODIFIED sections of the change's delta specs, in file and
    document order, once each: the requirements that the change states, which a plan reviewer maps to the ask."""
    return list(dict.fromkeys(block.name for block in delta_requirement_blocks(change_root)))


BATCH_ENVELOPE = re.compile(r'^osr-verify-([1-9][0-9]*)$')  # the stem of the envelope of verify batch k


def envelope_batch(stem: str) -> int | None:
    """The batch number of a verify batch envelope's file STEM, or None for any other stem."""
    match = BATCH_ENVELOPE.match(stem)
    return int(match.group(1)) if match else None


BATCH_REQUIREMENTS, BATCH_SCENARIOS = 12, 40  # the most requirements and scenarios of one verify batch


@dataclass(frozen=True)
class VerifyBatch:
    """The requirements that one osr-verify agent grades: one capability's, in spec order."""
    capability: str
    requirements: tuple[str, ...]
    scenarios: int

    def line(self, number: int) -> str:
        return f'verify batch {number}: {len(self.requirements)} requirements, {self.scenarios} scenarios ({self.capability})'


def verify_batches(blocks: list[DeltaRequirement], graded: list[str] | None = None) -> list[VerifyBatch]:
    """The batches of the requirements that a verify round grades, GRADED or every one of BLOCKS. A heading goes
    once, into the capability where it comes first, with the scenarios of every spec that holds it. Each capability
    is cut greedily, in spec order: a batch closes before the requirement that takes it past BATCH_REQUIREMENTS or
    BATCH_SCENARIOS. A requirement past BATCH_SCENARIOS on its own is a batch of its own."""
    home: dict[str, str] = {}
    count: dict[str, int] = {}
    for block in blocks:
        home.setdefault(block.name, block.capability)
        count[block.name] = count.get(block.name, 0) + len(block.scenarios)
    wanted = set(graded) if graded is not None else set(home)
    by_capability: dict[str, list[str]] = {}
    for name, capability in home.items():
        if name in wanted:
            by_capability.setdefault(capability, []).append(name)
    batches: list[VerifyBatch] = []
    for capability, names in by_capability.items():
        current: list[str] = []
        total = 0
        for name in names:
            if current and (len(current) == BATCH_REQUIREMENTS or total + count[name] > BATCH_SCENARIOS):
                batches.append(VerifyBatch(capability, tuple(current), total))
                current, total = [], 0
            current.append(name)
            total += count[name]
        if current:
            batches.append(VerifyBatch(capability, tuple(current), total))
    return batches


# The heredoc opener that strip_heredocs() and the archive gate read: `<<` or `<<-`, then a plain word, bare or
# in one pair of quotes. The rm and merge guards have their own, stricter scanner.
HEREDOC = re.compile(r'<<-?\s*(["\']?)([A-Za-z_][A-Za-z0-9_]*)\1')


def find_root(start: Path) -> Path | None:
    """The nearest directory at or above `start` that holds openspec/config.yaml, else None.

    The walk stops at a git root without one, and at the filesystem root.
    """
    start = Path(start).resolve()
    for candidate in (start, *start.parents):
        if (candidate / 'openspec' / 'config.yaml').is_file():
            return candidate
        if (candidate / '.git').exists():
            return None
    return None


def _unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in '"\'':
        return value[1:-1]
    return value.split(' #', 1)[0].strip()


def top_level_value(path: Path, key: str) -> str | None:
    """The scalar value of a top-level `key:` line in a YAML file, else None. Raises on an unreadable file."""
    for line in path.read_text(encoding='utf-8').splitlines():
        match = LINE_KEY.match(line)
        if match and match.group(1) == key:
            value = _unquote(re.sub(r'\s+#.*$', '', match.group(2)))  # a trailing comment is not the value
            return value or None
    return None


def schema_value(path: Path) -> str | None:
    """The `schema:` name of a YAML file, else None. A value that is not a plain name counts as absent."""
    value = top_level_value(path, 'schema')
    return value if value and SCHEMA_VALUE.match(value) else None


def config_schema(root: Path) -> str | None:
    return schema_value(root / 'openspec' / 'config.yaml')


def change_schema(root: Path, change: str) -> str | None:
    """The change's schema from its .openspec.yaml, else the project's config.yaml schema."""
    metadata = root / 'openspec' / 'changes' / change / '.openspec.yaml'
    if metadata.is_file():
        value = schema_value(metadata)
        if value:
            return value
    return config_schema(root)


def active_changes(root: Path) -> list[str]:
    changes = root / 'openspec' / 'changes'
    if not changes.is_dir():
        return []
    return sorted(p.name for p in changes.iterdir() if p.is_dir() and p.name != 'archive' and not p.name.startswith('.'))


def read_frontmatter(text: str) -> dict:
    """The YAML frontmatter of review.md as a dict: scalar values, and one level of nested maps.

    Raises ValueError when the block is missing or a line fits neither shape.
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != '---':
        raise ValueError('no frontmatter block')
    data: dict = {}
    current: str | None = None
    for number, line in enumerate(lines[1:], start=2):
        if line.strip() == '---':
            return data
        if not line.strip():
            continue
        indented = line.startswith((' ', '\t'))
        match = LINE_KEY.match(line.strip())
        if not match:
            raise ValueError(f'frontmatter line {number} is not `key: value`: {line!r}')
        key, value = match.group(1), _unquote(match.group(2))
        if indented:
            if current is None:
                raise ValueError(f'frontmatter line {number} is indented under no map')
            data[current][key] = value
        elif value:
            data[key] = value
            current = None
        else:
            data[key] = {}
            current = key
    raise ValueError('frontmatter block is not closed')


# ------------------------------------------------------------------ covered_by and the runs file

SOURCE_SUFFIXES = 'py|go|ts|tsx|js|jsx|mjs|kt|java|rb|sh|bats|rs|c|cc|cpp|cs|swift|php|exs|yaml|yml'
TEST_NAME = re.compile(r'\btest_\w+')
TEST_FILE = re.compile(r'(\S+\.(?:py|go|ts|js|kt|java|rb|sh|bats))\b')
ENVELOPE_ITEM_FORMS = ({'file'}, {'file', 'test'}, {'run'}, {'task'})
CELL_ITEM_FORMS = (*ENVELOPE_ITEM_FORMS, {'command'})  # the merge writes the command of a run in place of its number


def run_lines(text: str) -> list[tuple[int, str]]:
    """Each line of a runs file that holds a run, with its line number from 1, which a `run` item names."""
    return [(number, line.strip()) for number, line in enumerate(text.splitlines(), 1) if line.strip()]


def cell_items(cell: str) -> list[dict] | None:
    """The items of a `covered by` cell, or None for the text cell of an older review."""
    if not cell.startswith('[{'):
        return None
    try:
        items = json.loads(cell)
    except (ValueError, RecursionError):
        return None
    known = isinstance(items, list) and all(isinstance(item, dict) and set(item) in CELL_ITEM_FORMS
                                            and all(isinstance(value, int if key == 'run' else str) for key, value in item.items())
                                            for item in items)
    return items if known else None


def squash(text: str) -> str:
    return ' '.join(text.split())


FENCE = re.compile(r'^ {0,3}(`{3,}|~{3,})')


def prose_flags(lines: list[str]) -> list[bool]:
    """For each of LINES, True when it lies outside a fenced code block, so that it can be a heading."""
    flags, fence = [], None
    for line in lines:
        found = FENCE.match(line)
        if fence is None and found:
            fence = found.group(1)
            flags.append(False)
        elif fence is not None:
            if (found and found.group(1)[0] == fence[0] and len(found.group(1)) >= len(fence)
                    and not line[found.end():].strip()):
                fence = None
            flags.append(False)
        else:
            flags.append(True)
    return flags


def prose_lines(text: str) -> list[tuple[str, bool]]:
    """Each line of TEXT with its prose_flags() value."""
    lines = text.splitlines()
    return list(zip(lines, prose_flags(lines)))


def heading_level(line: str) -> int:
    """The `#` count of a Markdown heading line, 1 to 6, else 0: the marks must be followed by a space or a tab."""
    marks = len(line) - len(line.lstrip('#'))
    return marks if 1 <= marks <= 6 and line[marks:marks + 1] in (' ', '\t') else 0


def is_heading(line: str) -> bool:
    return heading_level(line) > 0


def heading_indexes(lines: list[tuple[str, bool]], heading: str) -> list[int]:
    """The indexes in LINES (from prose_lines()) of the headings of any level outside fenced code whose text equals
    `heading`, whitespace squashed."""
    want = squash(heading)
    return [i for i, (line, prose) in enumerate(lines) if prose and is_heading(line) and squash(line.lstrip('#')) == want]


def heading_line(text: str, heading: str) -> str | None:
    """The first heading line of any `#` level outside fenced code whose text equals `heading`, else None."""
    lines = prose_lines(text)
    found = heading_indexes(lines, heading)
    return lines[found[0]][0] if found else None


def section(text: str, heading: str, any_level: bool = False) -> str:
    """The body of the first Markdown section with that exact heading line, up to the next heading of the same or a higher level.

    With any_level, `heading` is the heading text without its `#` marks, matched at any level with whitespace squashed,
    and the result is the bodies of every heading with that text, joined by a line break."""
    lines = prose_lines(text)
    def body(start: int) -> str:
        level = heading_level(lines[start][0])
        kept: list[str] = []
        for line, prose in lines[start + 1:]:
            if prose and 0 < heading_level(line) <= level:
                break
            kept.append(line)
        return '\n'.join(kept)
    if any_level:
        return '\n'.join(body(i) for i in heading_indexes(lines, heading))
    try:
        return body(lines.index((heading, True)))
    except ValueError:
        return ''


def list_items(body: str) -> list[str]:
    """Each top-level `- ` item of BODY with its indented continuation lines, joined by spaces."""
    items: list[str] = []
    open_item = False
    for line in body.splitlines():
        if re.match(r'^[-*] ', line):
            items.append(line[2:].strip())
            open_item = True
        elif open_item and line[:1] in (' ', '\t') and line.strip():
            items[-1] += ' ' + line.strip()
        elif line.strip():
            open_item = False
    return items


def heading_spans(text: str, heading: str) -> list[tuple[int, int]]:
    """(first, last) line numbers, from 1, of each heading with that text at any level: the heading line up to the
    line before the next heading of any level outside fenced code."""
    lines = prose_lines(text)
    spans = []
    for start in heading_indexes(lines, heading):
        end = next((i for i in range(start + 1, len(lines)) if lines[i][1] and is_heading(lines[i][0])), len(lines))
        spans.append((start + 1, end))
    return spans


def artifact_file(change_root: Path, artifact: str) -> Path | None:
    """The change file that ARTIFACT names: the path under the change root, else the first file of that name below
    it. A name that leads outside the change root names no file."""
    if not artifact:
        return None
    root = change_root.resolve()
    direct = (change_root / artifact).resolve()
    if direct.is_relative_to(root) and direct.is_file():
        return direct
    matches = sorted(p for p in change_root.rglob(Path(artifact).name) if p.resolve().is_relative_to(root))
    return matches[0] if matches else None


def artifact_text(change_root: Path, artifact: str, heading: str | None = None) -> str | None:
    """The text of a change artifact, or the body of its HEADING at any `#` level, or None when the artifact is not
    a readable file of the change."""
    file = artifact_file(change_root, artifact)
    try:
        if file is None or not file.is_file():
            return None
        text = file.read_text(errors='replace')
    except OSError:
        return None
    return section(text, heading, any_level=True) if heading is not None else text


def quote_present(item: dict, change_root: Path, repo_root: Path | None = None, heading: str | None = None) -> bool:
    """The squashed quote is a substring of the squashed cited file or artifact, as the requirement states.

    With a heading, the quote must be in the body of that artifact heading, matched at any `#` level."""
    quote = squash(item.get('quote', ''))
    if not quote or 'dependency' in item:  # a dependency file is in no place the merge can read for every language
        return False
    if 'path' not in item:
        text = artifact_text(change_root, item.get('artifact', ''), heading)
        return text is not None and quote in squash(text)
    if repo_root is None:
        return False
    file = (repo_root / str(item['path'])).resolve()
    if not file.is_relative_to(repo_root.resolve()):
        return False  # a path outside the repository confirms nothing
    try:
        if not file.is_file():
            return False
        text = file.read_text(errors='replace')
    except OSError:  # an unreadable cited file cannot confirm the quote
        return False
    if heading is not None:
        text = section(text, heading, any_level=True)
    return quote in squash(text)


LINE_SLACK = 2


def location(row: dict) -> tuple:
    """(kind, place, line or quote) of the first evidence item, every text part with whitespace squashed. A
    dependency item also has a path, so its key is read first."""
    item = row['evidence'][0]
    text = lambda value: squash(str(value)) if value is not None else None
    if 'dependency' in item:
        return ('dependency', (text(item['dependency']), text(item['path'])), int(item['line']))
    if 'path' in item:
        return ('path', text(item['path']), int(item['line']))
    return ('artifact', (text(item.get('artifact')), text(item.get('heading'))), squash(item.get('quote', '')))


def same_location(a: tuple, b: tuple) -> bool:
    """A path or a dependency file within LINE_SLACK lines, or an artifact heading with the same squashed quote."""
    if a[0] != b[0] or a[1] != b[1]:
        return False
    if a[0] == 'artifact':  # a heading is a coarse place: only the same quoted text is the same spot
        return a[2] == b[2]
    return abs(a[2] - b[2]) <= LINE_SLACK


def split_row(line: str) -> list[str]:
    cells, cell, escaped = [], [], False
    for char in line.strip().strip('|'):
        if escaped:
            cell.append(char)
            escaped = False
        elif char == '\\':
            escaped = True
        elif char == '|':
            cells.append(''.join(cell).strip())
            cell = []
        else:
            cell.append(char)
    cells.append(''.join(cell).strip())
    return cells


def markdown_table(body: str) -> list[dict]:
    """The first pipe table in a section body as a list of row dicts keyed by the header cells."""
    lines = [line for line in body.splitlines() if line.strip().startswith('|')]
    if len(lines) < 2:
        return []
    header = split_row(lines[0])
    rows = []
    for line in lines[2:]:
        cells = split_row(line)
        if len(cells) != len(header):
            raise ValueError(f'table row has {len(cells)} cells, header has {len(header)}: {line!r}')
        rows.append(dict(zip(header, cells)))
    return rows


def findings_table(text: str) -> list[dict]:
    return markdown_table(section(text, '## Findings'))


def cell(text) -> str:
    """One table cell: a backslash and a pipe escaped, and every line separator that str.splitlines knows
    (\\n, \\r, U+2028, U+0085, ...) turned into a space. split_row() reads it back."""
    return ' '.join(str(text).replace('\\', '\\\\').replace('|', '\\|').splitlines()).strip()


# ------------------------------------------------------------------ the ledger

LEDGER_COLUMNS = ('id', 'first', 'last', 'severity', 'scope', 'consequence', 'location', 'disposition', 'basis',
                  'fixed_after', 'override', 'judge', 'claim')
OPTIONAL_LEDGER_COLUMNS = ('consequence', 'fixed_after', 'judge')  # an older ledger lacks them, and each reads as empty
OLD_LEDGER_COLUMNS = tuple(column for column in LEDGER_COLUMNS if column not in OPTIONAL_LEDGER_COLUMNS)


def ledger_header_ok(header: tuple[str, ...]) -> bool:
    """Whether HEADER is LEDGER_COLUMNS with some of OPTIONAL_LEDGER_COLUMNS left out, in order."""
    left_out = set(LEDGER_COLUMNS) - set(header)
    return left_out <= set(OPTIONAL_LEDGER_COLUMNS) and header == tuple(c for c in LEDGER_COLUMNS if c not in left_out)
DISPOSITIONS = ('fixed', 'accepted', 'deferred', 'refuted', 'duplicate')  # the words that triage records
LEDGER_DISPOSITIONS = (*DISPOSITIONS, 'resolved')  # the words a ledger row holds: the merge alone sets resolved
LEDGER_ID = re.compile(r'^R-([1-9][0-9]*)$')
OVERRIDE = 'operator override'


def _tupled(value):
    return tuple(_tupled(part) for part in value) if isinstance(value, list) else value


def location_text(key: tuple) -> str:
    """A location key as compact JSON, whole: a line number stays an integer and a pipe stays inside its part."""
    return json.dumps(key, separators=(',', ':'))


def parse_location(text: str) -> tuple:
    """The key that location_text() wrote. Raises ValueError on any other text."""
    key = _tupled(json.loads(text))
    if not (isinstance(key, tuple) and len(key) == 3 and key[0] in ('path', 'artifact', 'dependency')):
        raise ValueError(f'not a location key: {text!r}')
    if key[0] != 'artifact' and not isinstance(key[2], int):
        raise ValueError(f'the line of a location key is no integer: {text!r}')
    return key


def id_number(ident: str) -> int:
    match = LEDGER_ID.match(ident)
    if not match:
        raise ValueError(f'not a ledger id: {ident!r}')
    return int(match.group(1))


def ledger_rows(text: str) -> list[dict] | None:
    """The rows of the `## Ledger` table of review.md, each with its location key parsed, or None when the file has
    no ledger. A ledger with no consequence, fixed_after or judge column gives each row an empty cell. A fixed_after
    cell that is not empty reads as an integer. Raises ValueError with the line on a row that does not parse."""
    if '## Ledger' not in text.splitlines():
        return None
    body = section(text, '## Ledger')
    lines = [line for line in body.splitlines() if line.strip().startswith('|')]
    if lines and not ledger_header_ok(tuple(split_row(lines[0]))):
        raise ValueError(f'the ledger header is not {" | ".join(LEDGER_COLUMNS)}: {lines[0]!r}')
    rows = []
    for row, line in zip(markdown_table(body), lines[2:]):
        try:
            id_number(row['id'])
            row['first'], row['last'] = int(row['first']), int(row['last'])
            for column in OPTIONAL_LEDGER_COLUMNS:
                row.setdefault(column, '')
            if row['fixed_after'] != '':
                if not re.fullmatch(r'[0-9]+', row['fixed_after']):
                    raise ValueError(f"the fixed_after cell {row['fixed_after']!r} is no round number")
                row['fixed_after'] = int(row['fixed_after'])
            if row['severity'] not in severity_rank() or row['scope'] not in scope_words():
                raise ValueError('unknown severity or scope')
            if row['consequence'] not in ('', *consequence_words()):
                raise ValueError('unknown consequence')
            if row['disposition'] not in ('', *LEDGER_DISPOSITIONS) or row['override'] not in ('', OVERRIDE):
                raise ValueError('unknown disposition or override')
            row['location'] = parse_location(row['location'])
        except (ValueError, TypeError) as error:
            raise ValueError(f'ledger line does not parse ({error}): {line!r}') from None
        rows.append(row)
    return rows


def table_lines(columns: tuple[str, ...], rows: list[dict]) -> list[str]:
    """A Markdown table of ROWS under COLUMNS, each value written with cell()."""
    lines = ['| ' + ' | '.join(columns) + ' |', '|' + '---|' * len(columns)]
    return lines + ['| ' + ' | '.join(cell(row[column]) for column in columns) + ' |' for row in rows]


def ledger_table(rows: list[dict]) -> list[str]:
    return table_lines(LEDGER_COLUMNS, [dict(row, location=location_text(row['location'])) for row in rows])


def dispositions_of(ledger: list[dict] | None) -> dict[str, str]:
    return {row['id']: row['disposition'] for row in ledger or []}


def replace_section(text: str, heading: str, body: list[str]) -> str:
    """TEXT with the body of the `## heading` section replaced, up to the next heading of level two or one."""
    lines = text.split('\n')
    start = lines.index(heading)
    prose = prose_flags(lines)
    end = next((i for i in range(start + 1, len(lines)) if prose[i] and 0 < heading_level(lines[i]) <= 2), len(lines))
    return '\n'.join(lines[:start + 1] + ['', *body, ''] + lines[end:])


def set_frontmatter(text: str, key: str, value: str) -> str:
    """TEXT with the top-level frontmatter line `key: ...` set to VALUE."""
    end = text.index('\n---', 3)
    head, rest = text[:end], text[end:]
    head, count = re.subn(rf'(?m)^{re.escape(key)}:.*$', f'{key}: {value}', head, count=1)
    if not count:
        raise ValueError(f'the frontmatter has no {key} line')
    return head + rest


GIT_TIMEOUT = 5  # seconds for one git call: the archive gate has 10 seconds in all


# Inside isolated_git(), git reads no configuration of the repository: a setting there can name a program that git
# starts. GIT_COMMON_DIR points at a temporary directory with links to the ref and info stores and a config of our
# own, and GIT_OBJECT_DIRECTORY at the object store, so a relative path in objects/info/alternates still resolves.
# The config of the user and of the system still counts, and so does GIT_CONFIG_* of the environment.
# Each CARRIED key is taken over only with a value of its pattern: none can name a program or a path.
BOOLEAN = re.compile(r'(?i)true|false|yes|no|on|off|1|0|')
CARRIED = {
    'core.autocrlf': re.compile(BOOLEAN.pattern + '|input'),
    'core.checkstat': re.compile(r'(?i)default|minimal'),
    'core.eol': re.compile(r'(?i)lf|crlf|native'),
    'core.filemode': BOOLEAN,
    'core.ignorecase': BOOLEAN,
    'core.precomposeunicode': BOOLEAN,
    'core.sparsecheckout': BOOLEAN,  # without it git trusts the skip-worktree bit of a file that is present
    'core.symlinks': BOOLEAN,
    'core.trustctime': BOOLEAN,
}
FORMATS = {'extensions.objectformat': ('sha1', 'sha256'), 'extensions.refstorage': ('files', 'reftable')}
# Extensions that change nothing for reading the objects, the refs and the index.
DROPPED_EXTENSIONS = frozenset(f'extensions.{name}' for name in (
    'noop', 'noop-v1', 'partialclone', 'preciousobjects', 'relativeworktrees', 'submodulepathconfig', 'worktreeconfig'))
LINKED_STORES = ('info', 'packed-refs', 'refs', 'reftable', 'shallow')
DROPPED_ENV = ('GIT_ALTERNATE_OBJECT_DIRECTORIES', 'GIT_ATTR_SOURCE', 'GIT_COMMON_DIR', 'GIT_CONFIG', 'GIT_DIR',
               'GIT_EXTERNAL_DIFF', 'GIT_GRAFT_FILE', 'GIT_INDEX_FILE', 'GIT_NAMESPACE', 'GIT_OBJECT_DIRECTORY',
               'GIT_SHALLOW_FILE', 'GIT_WORK_TREE')
ISOLATED_OPTIONS = ('-c', 'core.fsmonitor=false', '-c', f'core.hooksPath={os.devnull}', '-c', 'core.untrackedCache=false',
                    '-c', 'core.commitGraph=false', '-c', 'advice.graftFileDeprecated=false', '-c', 'log.showSignature=false', '-c', 'protocol.allow=never', '-c', 'status.submoduleSummary=false')


_deadline: float | None = None  # inside time_limit(): the time.monotonic() at which the last git call has to end


@contextlib.contextmanager
def time_limit(seconds: float):
    """The git calls in this block have SECONDS together. A call past that raises subprocess.TimeoutExpired."""
    global _deadline
    outer, _deadline = _deadline, time.monotonic() + seconds
    try:
        yield
    finally:
        _deadline = outer


def call_timeout() -> float:
    """The seconds that the next git call has."""
    if _deadline is None:
        return GIT_TIMEOUT
    left = _deadline - time.monotonic()
    if left <= 0:
        raise subprocess.TimeoutExpired('git', 0)
    return min(GIT_TIMEOUT, left)


class UnsafeRepository(Exception):
    """A repository that git cannot read with no configuration of its own."""


_isolation: dict | None = None  # inside isolated_git(): {'directory': Path, 'environments': {work tree: env}}


@contextlib.contextmanager
def isolated_git():
    """Each git() and patch_id() call in this block reads no configuration of the repository."""
    global _isolation
    with tempfile.TemporaryDirectory(prefix='openspec-git-') as directory:
        outer, _isolation = _isolation, {'directory': Path(directory), 'environments': {}}
        try:
            yield
        finally:
            _isolation = outer


def repository_of(start: Path) -> tuple[Path, Path] | None:
    """The work tree and the git directory that hold START, found with no git call, else None."""
    start = start.resolve()
    for folder in (start, *start.parents):
        dot = folder / '.git'
        if dot.is_dir() and (dot / 'HEAD').exists():
            return folder, dot
        if dot.is_file():
            key, _, value = dot.read_text().partition(':')
            if key != 'gitdir' or not value.strip():
                raise UnsafeRepository(f'{dot} names no git directory')
            return folder, (folder / value.strip()).resolve()
    return None


def config_values(path: Path, env: dict) -> dict[str, str]:
    """The settings of the config file PATH alone: a file that it includes is not read. Reading a file starts no
    program."""
    if not path.is_file():
        return {}
    directory = _isolation['directory']
    result = subprocess.run(['git', 'config', '--file', str(path), '--no-includes', '--null', '--list'], capture_output=True,
                            text=True, errors='replace', cwd=directory, env={**env, 'GIT_DIR': str(directory / 'none')},
                            timeout=call_timeout())
    if result.returncode:
        raise UnsafeRepository(f'git cannot read {path}: {result.stderr.strip()}')
    values = {}
    for entry in result.stdout.split('\0'):
        key, newline, value = entry.partition('\n')
        if key:
            values[key] = value if newline else 'true'
    return values


def isolated_env(root: Path) -> dict:
    """The environment of a git call on the repository that holds ROOT. With no repository, git finds none."""
    env = {key: value for key, value in os.environ.items() if key not in DROPPED_ENV}
    # A replace ref or a graft of the repository would show another history than the one that the commits hold.
    env.update(GIT_GRAFT_FILE=os.devnull, GIT_NO_LAZY_FETCH='1', GIT_NO_REPLACE_OBJECTS='1', GIT_OPTIONAL_LOCKS='0',
               GIT_TERMINAL_PROMPT='0')
    found = repository_of(Path(root))
    if found is None:
        return {**env, 'GIT_DIR': str(_isolation['directory'] / 'none')}
    top, git_dir = found
    if top not in _isolation['environments']:
        shadow, objects = shadow_directory(top, git_dir, env)
        _isolation['environments'][top] = {**env, 'GIT_DIR': str(git_dir), 'GIT_WORK_TREE': str(top),
                                          'GIT_COMMON_DIR': str(shadow), 'GIT_OBJECT_DIRECTORY': str(objects)}
    return _isolation['environments'][top]


def shadow_directory(top: Path, git_dir: Path, env: dict) -> tuple[Path, Path]:
    """The directory that stands in for the common git directory of GIT_DIR, and the object store. Raises
    UnsafeRepository."""
    pointer = git_dir / 'commondir'
    common = (git_dir / pointer.read_text().strip()).resolve() if pointer.is_file() else git_dir
    values = config_values(common / 'config', env)
    own = {}
    if values.get('extensions.worktreeconfig', '').lower() in ('true', 'yes', 'on', '1'):
        own = config_values(git_dir / 'config.worktree', env)
    for key, value in values.items():
        if key.startswith('extensions.') and key not in DROPPED_EXTENSIONS and value.lower() not in FORMATS.get(key, ()):
            raise UnsafeRepository(f'{common / "config"} sets {key}={value}, which the gate does not know')
    # git ignores core.worktree of the common config in a linked worktree.
    worktree = own.get('core.worktree', values.get('core.worktree') if git_dir == common else None)
    if worktree is not None and (git_dir / worktree).resolve() != top:
        raise UnsafeRepository(f'{git_dir} sets core.worktree={worktree}, which is not {top}')
    # Only a CARRIED key of config.worktree counts: the extensions above are checked in the common config alone.
    values.update({key: value for key, value in own.items() if key in CARRIED})
    for key, pattern in CARRIED.items():
        if key in values and not pattern.fullmatch(values[key]):
            raise UnsafeRepository(f'{git_dir} sets {key} to {values[key]!r}, which the gate does not know')

    def lines(keys) -> str:
        return ''.join(f'\t{key.split(".", 1)[1]} = "{values[key].lower()}"\n' for key in keys if key in values)

    extensions = lines(FORMATS)
    text = (f'[core]\n\trepositoryformatversion = {1 if extensions else 0}\n\tbare = false\n{lines(CARRIED)}'
            + (f'[extensions]\n{extensions}' if extensions else ''))
    shadow = Path(tempfile.mkdtemp(dir=_isolation['directory']))
    (shadow / 'config').write_text(text)
    for name in LINKED_STORES:
        if (common / name).exists():
            (shadow / name).symlink_to(common / name)
    return shadow, common / 'objects'


def git_call(root: Path, args: tuple) -> tuple[list[str], dict | None]:
    """The command line and the environment of one git call, isolated inside isolated_git()."""
    if _isolation is None:
        return ['git', '-C', str(root), *args], None
    return ['git', *ISOLATED_OPTIONS, '-C', str(root), *args], isolated_env(root)


def git(root: Path, *args: str) -> subprocess.CompletedProcess:
    argv, env = git_call(root, args)
    return subprocess.run(argv, capture_output=True, text=True, env=env, timeout=call_timeout())


def resolve_commit(root: Path, rev: str) -> str | None:
    """The full id of the commit that REV names, else None: a tree, a blob, an option word or no object at all."""
    if not rev or rev.startswith('-'):
        return None
    result = git(root, 'rev-parse', '--verify', '--quiet', f'{rev}^{{commit}}')
    return result.stdout.strip() if result.returncode == 0 else None


# ------------------------------------------------------------------ changed text

# The arguments of a diff whose text a script reads. Each one holds off a setting of the user or of the repository that
# would change that text.
DIFF_ARGS = ('--literal-pathspecs', '-c', 'core.quotePath=false', 'diff', '-U0', '--no-renames', '--no-color',
             '--no-ext-diff', '--indent-heuristic', '--src-prefix=a/', '--dst-prefix=b/', '--no-relative',
             '--submodule=short', '--ignore-submodules=none')

class ChangedText:
    """The new side of `git diff -U0 --no-renames <base> <head>`: each hunk as (path, new-side start, count of new
    lines), and each path of DELETED as (path, 0, 0)."""

    def __init__(self, hunks: list, deleted: tuple[str, ...] = ()):
        self.hunks: list[tuple[str, int, int]] = []
        for hunk in hunks:
            self.hunks.append((header_path(hunk.path), hunk.start, sum(1 for line in hunk.lines if line.added)))
        self.hunks += [(path, 0, 0) for path in deleted]

    def hunk_lines(self) -> list[str]:
        """The lines of diff-hunks.txt: `<path> <new start> <count>`, sorted. The start and the count are the last
        two fields, so a path can hold a space."""
        return [f'{path} {start} {count}' for path, start, count in sorted(self.hunks)]

def header_path(path: str) -> str:
    """The path of a `+++` header as git names it. git C-quotes a path that holds a quote, a backslash or a control
    character, and parse() then keeps the quotes and the `b/` prefix."""
    if len(path) > 1 and path[0] == path[-1] == '"':
        path = load_module('suite_review', SUITE_REVIEW).unquote_path(path)
        return path[2:] if path.startswith('b/') else path
    return path


def changed_text(repo_root: Path, base: str, head: str, paths: list[str] | None = None) -> ChangedText:
    """The changed text between two commits, limited to PATHS when given. Raises ValueError when the diff fails."""
    if paths is not None and not paths:
        return ChangedText([])
    lint = load_module('review_lint', REVIEW_LINT)
    result = git(repo_root, *DIFF_ARGS, base, head, '--', *(paths or []))
    if result.returncode:
        raise ValueError(f'git diff {base} {head} failed: {result.stderr.strip()}')
    deleted = git(repo_root, '--literal-pathspecs', 'diff', '--no-renames', '--name-only', '-z', '--diff-filter=D', base, head,
                  '--', *(paths or []))
    if deleted.returncode:
        raise ValueError(f'git diff {base} {head} failed: {deleted.stderr.strip()}')
    return ChangedText(lint.parse(result.stdout), tuple(name for name in deleted.stdout.split('\0') if name))


TASK_MARK = re.compile(r'(?m)^(\s*[-*+]\s+\[)[ xX](\])')


def clear_task_marks(text: str) -> str:
    """TEXT with the `[ ]` or `[x]` mark of each list item cleared, so two texts that differ only in marks are equal."""
    return TASK_MARK.sub(r'\1 \2', text)


def git_top(repo_root: Path) -> Path:
    """The top of the git work tree that holds REPO_ROOT. Raises ValueError when git fails."""
    top = git(repo_root, 'rev-parse', '--show-toplevel')
    if top.returncode:
        raise ValueError(f'git rev-parse --show-toplevel failed: {top.stderr.strip()}')
    return Path(top.stdout.strip()).resolve()


def diff_names(repo_root: Path, base: str, head: str, paths: list[str] | None = None) -> list[str]:
    """The paths that differ between two commits, from the top of the repository, a moved file as its old and its new
    path. PATHS limits them when given, and an empty PATHS gives none. Raises ValueError when git fails."""
    if paths is not None and not paths:
        return []
    result = git(repo_root, '--literal-pathspecs', 'diff', '--no-renames', '--name-only', '-z', base, head, '--', *(paths or []))
    if result.returncode:
        raise ValueError(f'git diff {base} {head} failed: {result.stderr.strip()}')
    return [name for name in result.stdout.split('\0') if name]


DEFAULT_BRANCHES = ('origin/HEAD', 'origin/main')  # tried in order, and `main` when neither names a commit


def default_branch(repo_root: Path) -> str:
    """The default branch of the repository at REPO_ROOT: `origin/HEAD`, else `origin/main`, else `main`. `main` is
    returned even when it names no commit, so a later merge base fails and the caller decides."""
    for ref in DEFAULT_BRANCHES:
        if resolve_commit(repo_root, ref):
            return ref
    return 'main'


def current_base(repo_root: Path, base: str) -> str:
    """BASE, or `origin/BASE` when BASE is a local branch that is behind it: each commit of the local branch is in
    the remote one, which holds more. A branch that is ahead or divergent stays, as does any other name of a commit."""
    local = resolve_commit(repo_root, f'refs/heads/{base}')
    remote = resolve_commit(repo_root, f'refs/remotes/origin/{base}')
    if not local or not remote or local == remote:
        return base
    behind = git(repo_root, 'merge-base', '--is-ancestor', local, remote).returncode == 0
    return f'origin/{base}' if behind else base


def merge_base(repo_root: Path, head: str, default_branch: str) -> str:
    """The merge base of HEAD and DEFAULT_BRANCH. Raises ValueError when git fails."""
    base = git(repo_root, 'merge-base', head, default_branch)
    if base.returncode:
        raise ValueError(f'git merge-base {head} {default_branch} failed: {base.stderr.strip()}')
    return base.stdout.strip()


def overridden_merge_base(repo_root: Path, head: str, default_branch: str) -> str | None:
    """The merge base that the replace refs and grafts of the repository give, '' with none. None outside
    isolated_git(), where each git call reads them."""
    argv, env = git_call(repo_root, ('merge-base', head, default_branch))
    if env is None:
        return None
    env = {key: value for key, value in env.items() if key not in ('GIT_GRAFT_FILE', 'GIT_NO_REPLACE_OBJECTS')}
    result = subprocess.run(argv, capture_output=True, text=True, env=env, timeout=call_timeout())
    return result.stdout.strip() if result.returncode == 0 else ''


def tracked_files(repo_root: Path, rev: str, folder: str) -> list[str]:
    """The files that REV holds under FOLDER, both from the top of the repository. Raises ValueError when git fails."""
    result = git(git_top(repo_root), 'ls-tree', '-r', '--name-only', '-z', rev, '--', folder)
    if result.returncode:
        raise ValueError(f'git ls-tree {rev} {folder} failed: {result.stderr.strip()}')
    return [name for name in result.stdout.split('\0') if name]


def change_files(repo_root: Path, head: str, default_branch: str) -> list[str]:
    """The files that differ between HEAD and its merge base with DEFAULT_BRANCH. Raises ValueError when git fails."""
    return diff_names(repo_root, merge_base(repo_root, head, default_branch), head)


def shown(path: str) -> str:
    """PATH for one line of output: a name that holds a line break or a control character as its repr."""
    return path if path.isprintable() else repr(path)


def uncommitted(repo_root: Path, change_root: Path) -> str | None:
    """Why the files of the change differ from the head, else None: `git status` lists a file under the change root,
    tracked or not, other than its review.md, or git fails. The merge writes review.md, so it does not count."""
    result = git(repo_root, 'status', '--porcelain', '-z', '--untracked-files=all', '--no-renames', '--', str(change_root))
    if result.returncode:
        return f'git status failed: {result.stderr.strip()}'
    try:
        review, _ = change_paths(repo_root, change_root)
    except ValueError as error:
        return str(error)
    listed = [entry[3:] for entry in result.stdout.split('\0') if entry and entry[3:] != review]
    more = f' and {len(listed) - 1} more' if len(listed) > 1 else ''
    return f'files of the change are not committed ({shown(listed[0])}{more})' if listed else None


# ------------------------------------------------------------------ exempt paths

EXEMPT_FILE = 'openspec/review.json'
DEFAULT_EXEMPT = ('docs/**',)


def glob_pattern(glob: str) -> re.Pattern:
    """GLOB as a regex over a path from the top of the repository: `**/` is any run of directories, `**` any text,
    `*` any text without `/` and `?` one character other than `/`."""
    parts, i = [], 0
    while i < len(glob):
        if glob.startswith('**/', i):
            parts.append('(?:.*/)?')
            i += 3
        elif glob.startswith('**', i):
            parts.append('.*')
            i += 2
        else:
            parts.append({'*': '[^/]*', '?': '[^/]'}.get(glob[i], re.escape(glob[i])))
            i += 1
    return re.compile(''.join(parts))


def exempt_globs(repo_root: Path, rev: str) -> tuple[str, ...]:
    """The `exempt` globs of openspec/review.json at REV, never in the working tree, or DEFAULT_EXEMPT when REV holds
    no such file. Raises ValueError on a file that is not a JSON object with a list of strings in `exempt`."""
    if content_id(repo_root, rev, EXEMPT_FILE) == ABSENT:
        return DEFAULT_EXEMPT
    shown = git(repo_root, 'show', f'{rev}:{EXEMPT_FILE}')
    if shown.returncode:
        raise ValueError(f'git show {rev}:{EXEMPT_FILE} failed: {shown.stderr.strip()}')
    try:
        data = json.loads(shown.stdout)
    except json.JSONDecodeError as error:
        raise ValueError(f'{EXEMPT_FILE} at {rev} is not JSON: {error}') from None
    globs = data.get('exempt') if isinstance(data, dict) else None
    if not isinstance(globs, list) or not all(isinstance(glob, str) and glob for glob in globs):
        raise ValueError(f'{EXEMPT_FILE} at {rev} holds no list of globs in `exempt`')
    return tuple(globs)


def exempt_paths(repo_root: Path, rev: str, change_root: Path, phase: str):
    """A test of a path from the top of the repository: True when a change to it never makes a review stale. The
    paths are the globs of exempt_globs() at REV, and in the implementation phase the change's own proposal.md and
    design.md. The change's specs/ and openspec/review.json are never exempt. Raises ValueError as exempt_globs()."""
    patterns = [glob_pattern(glob) for glob in exempt_globs(repo_root, rev)]
    folder = change_root.resolve().relative_to(git_top(repo_root)).as_posix()
    own = {f'{folder}/proposal.md', f'{folder}/design.md'} if phase == 'implementation' else set()

    def exempt(path: str) -> bool:
        if path == EXEMPT_FILE or path.startswith(f'{folder}/specs/'):
            return False
        return path in own or any(pattern.fullmatch(path) for pattern in patterns)
    return exempt


# ------------------------------------------------------------------ reviewed files

REVIEWED_COLUMNS = ('path', 'content', 'patch')
ABSENT = 'absent'
MODE_LINES = (b'old mode ', b'new mode ', b'new file mode ', b'deleted file mode ')


def patch_id(repo_root: Path, base: str, head: str, path: str) -> str:
    """A hash of the patch of PATH from BASE to HEAD: its added and removed lines, its missing-newline lines and its
    file mode lines, so a line number or an unchanged line never counts. Empty text when there is no such line, and for
    a binary file: an empty patch would match each commit that does not edit the file. The diff is read as bytes, so a line ending or another encoding stays. Raises ValueError when git fails."""
    argv, env = git_call(git_top(repo_root), (*DIFF_ARGS, '--no-textconv', '--diff-algorithm=myers', base, head, '--', path))
    result = subprocess.run(argv, capture_output=True, env=env, timeout=call_timeout())
    if result.returncode:
        raise ValueError(f'git diff {base} {head} failed: {result.stderr.decode(errors="replace").strip()}')
    kept, in_hunk = [], False
    for line in result.stdout.split(b'\n'):
        if line.startswith(b'diff --git '):
            in_hunk = False
        elif line.startswith(b'@@'):
            in_hunk = True
        elif in_hunk:
            if line.startswith((b'+', b'-', b'\\')):
                kept.append(line)
        elif line.startswith(b'Binary files '):
            return ''
        elif line.startswith(MODE_LINES):
            kept.append(line)
    return 'sha256:' + hashlib.sha256(b''.join(line + b'\n' for line in kept)).hexdigest() if kept else ''


def by_content_only(path: str, folder: str) -> bool:
    """True for a path that no patch keeps current: a file under the change directory FOLDER, which the archive
    applies from disk, and the exempt list, which bounds the gate itself."""
    return path == EXEMPT_FILE or path.startswith(f'{folder}/')


def patch_changes(root: Path, review: Path, head: str, patches: dict, current_sha: str, changed: list[tuple]) -> list[tuple]:
    """The rows of CHANGED, as content_changes() gives them, that no recorded patch of PATCHES keeps current.

    A change lands with the commit that brings the `head:` line of its record to the default branch. Before that, the
    patch of the current commit from its merge base must have the recorded hash. After it, the current commit must
    descend from the landing commit and add no patch to the file, and the landing commit must hold the reviewed
    content or the recorded patch. A file that by_content_only() names has no patch. When the default branch gives no
    merge base, the content rule alone decides."""
    review_path, _ = change_paths(root, review.parent)
    folder = review_path.rsplit('/', 1)[0]
    if not any(path in patches and not by_content_only(path, folder) for path, _, _ in changed):
        return changed
    branch = default_branch(root)
    try:
        base = merge_base(root, current_sha, branch)
        landing = landing_commit(root, branch, review_path, head)
    except ValueError:
        return changed
    if landing:
        if git(root, 'merge-base', '--is-ancestor', landing, current_sha).returncode:
            return changed
        own = set(change_files(root, current_sha, branch))

    def current(path: str, before: str) -> bool:
        patch = patches.get(path)
        if not patch or by_content_only(path, folder):
            return False
        if not landing:
            return patch_id(root, base, current_sha, path) == patch
        return path not in own and (content_id(root, landing, path) == before
                                    or patch_id(root, f'{landing}^', landing, path) == patch)

    return [row for row in changed if not current(row[0], row[1])]


def is_document(path: str) -> bool:
    """True for a documentation page: a suffix of DOC_EXT of suite_review.py, less .txt, since requirements.txt and
    CMakeLists.txt are no pages."""
    return Path(path).suffix.lower() in load_module('suite_review', SUITE_REVIEW).DOC_EXT - {'.txt'}


def documents(repo_root: Path, change_root: Path, head: str, paths) -> list[str]:
    """The paths of PATHS that are documentation pages outside the change directory and that HEAD holds: the files
    that a round can read with no requirement to grade."""
    folder = change_paths(repo_root, change_root)[0].rsplit('/', 1)[0] + '/'
    return [path for path in paths
            if is_document(path) and not path.startswith(folder) and content_id(repo_root, head, path) != ABSENT]


PROOF_COMMAND = re.compile(r'((?<!`)\bVerify\s+with\b[^`]*)`[^`]+`', re.I)


def comparable_tasks(text: str) -> str:
    """TEXT, a tasks.md, as the content rule compares it: each task mark cleared, each proof task on one line, and the
    command of a proof task, which stands before `Covers:`, replaced by a fixed mark. So a command that is corrected
    after the merge keeps the review current, however its lines are wrapped."""
    lines = clear_task_marks(text).split('\n')
    for task in reversed(tasks_of('\n'.join(lines))):  # from the last one, so an earlier index stays right
        if task.proof:
            joined = ' '.join([lines[task.lines[0]].rstrip(), *(lines[index].strip() for index in task.lines[1:])])
            covers = COVERS.search(joined)  # the list of the task starts at its last Covers:, as covers_of() reads it
            end = covers.start(1) if covers else len(joined)
            lines[task.lines[0]:task.lines[-1] + 1] = [PROOF_COMMAND.sub(r'\1`proof`', joined[:end], count=1) + joined[end:]]
    return '\n'.join(lines)


def shallow_advice(repo_root: Path) -> str:
    """What to do about a clone whose history is cut, else ''."""
    if git(repo_root, 'rev-parse', '--is-shallow-repository').stdout.strip() == 'false':
        return ''
    return 'The clone is shallow, so its history is cut: run `git fetch --unshallow`.'


def committed_text(repo_root: Path, rev: str, path: str) -> str | None:
    """The text of PATH at REV, or None when REV holds no such file. Raises ValueError when REV holds it and git
    cannot read it, as with a missing object of a partial clone."""
    shown = git(repo_root, 'show', f'{rev}:{path}')
    if shown.returncode == 0:
        return shown.stdout
    if git(repo_root, 'rev-parse', '--verify', '--quiet', f'{rev}:{path}').returncode == 0:
        raise ValueError(f'git cannot read {path} at {rev}: {shown.stderr.strip()}')
    return None


def content_id(repo_root: Path, rev: str, path: str, marks: bool = False) -> str:
    """The content of PATH at REV: its blob id, or with MARKS the SHA-256 of its comparable_tasks() text,
    or ABSENT when REV holds no such file."""
    if marks:
        text = committed_text(repo_root, rev, path)
        return ABSENT if text is None else 'sha256:' + hashlib.sha256(comparable_tasks(text).encode()).hexdigest()
    blob = git(repo_root, 'rev-parse', '--verify', '--quiet', f'{rev}:{path}')
    return blob.stdout.strip() if blob.returncode == 0 else ABSENT


def change_paths(repo_root: Path, change_root: Path) -> tuple[str, str]:
    """The paths of the change's review.md and tasks.md from the top of the repository, as git names them."""
    folder = change_root.resolve().relative_to(git_top(repo_root)).as_posix()
    return f'{folder}/review.md', f'{folder}/tasks.md'


def reviewed_files(repo_root: Path, change_root: Path, head: str, default_branch: str) -> list[dict]:
    """One row for each file of covered_files() at HEAD, with its content_id(): the tasks.md of the change by its
    comparable_tasks(), and `absent` for a covered file that HEAD lacks. A file that by_content_only() does
    not name also has its patch_id() from the merge base. Raises ValueError when git fails or HEAD has no merge base with
    DEFAULT_BRANCH, so a record always holds the files of the change."""
    review, tasks = change_paths(repo_root, change_root)
    folder = review.rsplit('/', 1)[0]
    paths = covered_files(repo_root, change_root, head, default_branch, strict=True)
    base = merge_base(repo_root, head, default_branch)
    return [{'path': path, 'content': content_id(repo_root, head, path, marks=path == tasks),
             'patch': '' if by_content_only(path, folder) else patch_id(repo_root, base, head, path)}
            for path in paths]


def covered_files(repo_root: Path, change_root: Path, rev: str, default_branch: str, also=(), roots=(),
                  strict: bool = False) -> list[str]:
    """The files that the content rule covers at REV, in path order, the change's review.md left out: the files of
    the change against DEFAULT_BRANCH, the files under the change root at REV and at each commit of ROOTS,
    openspec/review.json, and the paths of ALSO. With no merge base, the change adds no files; with STRICT, or in a
    shallow clone, whose history is cut, it raises ValueError. So it does when a replace ref or a graft changes the
    merge base. Raises ValueError when git fails, the diff from the merge base included."""
    review, _ = change_paths(repo_root, change_root)
    folder = review.rsplit('/', 1)[0]
    try:
        base = merge_base(repo_root, rev, default_branch)
    except ValueError as error:
        base, failure = '', error
    else:
        failure = None
    if overridden_merge_base(repo_root, rev, default_branch) not in (None, base):
        raise ValueError(f'the replace refs or grafts of the repository change the merge base with {default_branch}, '
                         'and the gate does not read them. Remove them: `git replace -l` lists the refs, and the grafts '
                         'are in info/grafts of the git directory.')
    if failure:
        error = failure
        if strict:
            raise error
        advice = shallow_advice(repo_root)
        if advice:
            raise ValueError(f'there is no merge base with {default_branch} ({error}). {advice}') from None
        change = []
    else:
        change = diff_names(repo_root, base, rev)
    under = [path for commit in (rev, *roots) for path in tracked_files(repo_root, commit, folder)]
    return sorted({*change, *under, EXEMPT_FILE, *also} - {review})


def change_dir_files(repo_root: Path, change_root: Path, revs, also=()) -> list[str]:
    """The files under the change root at each commit of REVS, and the paths of ALSO under it, in path order, the
    change's review.md left out. Raises ValueError when git fails."""
    review, _ = change_paths(repo_root, change_root)
    folder = review.rsplit('/', 1)[0]
    under = [path for commit in revs for path in tracked_files(repo_root, commit, folder)]
    return sorted({*under, *(path for path in also if path.startswith(f'{folder}/'))} - {review})


def change_dir_rows(repo_root: Path, change_root: Path, head: str) -> list[dict]:
    """One row for each file of change_dir_files() at HEAD, with its content_id(): the tasks.md of the change by its
    comparable_tasks(). Raises ValueError when git fails."""
    _, tasks = change_paths(repo_root, change_root)
    return [{'path': path, 'content': content_id(repo_root, head, path, marks=path == tasks)}
            for path in change_dir_files(repo_root, change_root, (head,))]


def reviewed_files_table(rows: list[dict]) -> list[str]:
    """The table of ROWS. A row with no patch, as in a plan record, gets an empty cell."""
    return table_lines(REVIEWED_COLUMNS, [{'patch': '', **row} for row in rows])


def reviewed_file_rows(text: str) -> list[dict] | None:
    """The rows of `## Reviewed files`, or None when review.md has no such section."""
    if '## Reviewed files' not in text.splitlines():
        return None
    return markdown_table(section(text, '## Reviewed files'))


REQUIREMENT_COLUMNS = ('requirement', 'grade', 'evidence', 'reason', 'round')
NOT_GRADED = 'not graded'  # the grade of a requirement that no agent graded
GRADES = ('MET', 'PARTIAL', 'NOT MET')  # the grades of osr-verify


def requirement_table(text: str | None) -> list[dict]:
    """The rows of `## Requirements` in review.md. Raises ValueError on a table that does not parse."""
    rows = markdown_table(section(text, '## Requirements')) if text else []
    return [{column: row.get(column, '') for column in REQUIREMENT_COLUMNS} for row in rows]


# ------------------------------------------------------------------ rounds

ROUND_COLUMNS = ('round', 'phase', 'kind', 'head', 'digest', 'specs', 'verdict', 'new', 'repeats', 'regressions',
                 'resolved', 'decision')
PASS, CHECK, RETRY, NARROW = 'pass', 'check', 'retry', 'narrow'  # the kinds of a round; an earlier record's kinds read as past rounds
KNOWN_KINDS = (PASS, CHECK, RETRY, NARROW, 'full', 'follow-up')  # the last two are the kinds of an earlier record
RETRY_CAP = 2  # retries of a verify pass or of a narrow round; a failure in the last one escalates
NARROW_CAP = 2  # narrow rounds after a pass; the next round after an approval is a pass again
ESCALATED = 'escalated: the operator picks spec, code or test'  # the part of a round's decision cell that an escalation adds


def round_lines(text: str | None) -> list[dict]:
    """The rows of `## Rounds`. A row of an earlier record keeps the kind it has, or `full` with no kind column, and
    reads as a past round: no rule of round_plan() counts it as a pass or a retry. A missing cell reads as empty.
    Raises ValueError on a row that does not parse."""
    rows = markdown_table(section(text, '## Rounds')) if text else []
    for row in rows:
        row['round'] = int(row['round'])
        row['kind'] = row.get('kind') or 'full'
        for column in ROUND_COLUMNS:
            row.setdefault(column, '')
        if row['kind'] not in KNOWN_KINDS:
            raise ValueError(f"round {row['round']} has the kind {row['kind']!r}, not one of {', '.join(KNOWN_KINDS)}")
    return rows


def rounds_table(rows: list[dict]) -> list[str]:
    return table_lines(ROUND_COLUMNS, rows)


class RoundRefused(ValueError):
    """A later round that round_plan() cannot start: the reason says what to do first."""


# The artifacts a plan blocker can quote as what it breaks: a delta spec, the proposal, the clarify record or the goal.
PLAN_BASIS = re.compile(r'specs/(?:[^/]+/)+spec\.md|proposal\.md|clarify\.md|\.openspec\.yaml')
SMALL_CAP = 3  # the most ADDED and MODIFIED requirements of a small change (design D7)
BREAKING = re.compile(r'\bBREAKING\b')


@dataclass(frozen=True)
class ChangeSize:
    """Whether a change is small, by `openspec show <change> --type change --json --deltas-only` and proposal.md: at
    most SMALL_CAP ADDED or MODIFIED requirements, no REMOVED or RENAMED one, and no BREAKING item. REASON says why it
    is small or not. GAP is set when the command failed, and the change then counts as not small, so the agents run."""
    small: bool
    reason: str
    gap: str = ''


def change_size(repo_root: Path, change_root: Path) -> ChangeSize:
    """The ChangeSize of the change at CHANGE_ROOT."""
    command = ['openspec', 'show', change_root.name, '--type', 'change', '--json', '--deltas-only']
    try:
        result = subprocess.run(command, capture_output=True, text=True, cwd=repo_root, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as error:
        return ChangeSize(False, 'the size is unknown', f'openspec show ({type(error).__name__})')
    if result.returncode != 0:
        return ChangeSize(False, 'the size is unknown', f'openspec show (exit {result.returncode})')
    try:
        deltas = json.loads(result.stdout)['deltas']
        operations = [delta['operation'] for delta in deltas]
    except (ValueError, KeyError, TypeError):
        return ChangeSize(False, 'the size is unknown', 'openspec show (no deltas in its JSON)')
    count = sum(1 for op in operations if op in ('ADDED', 'MODIFIED'))
    proposal = change_root / 'proposal.md'
    breaking = proposal.is_file() and bool(BREAKING.search(proposal.read_text(errors='replace')))
    many = lambda n, what: f"{n} {what} requirement{'' if n == 1 else 's'}"
    why = [many(count, 'added or modified')] if count > SMALL_CAP else []
    why += [many(operations.count(op), op.lower()) for op in ('REMOVED', 'RENAMED') if op in operations]
    why += ['a BREAKING item in proposal.md'] if breaking else []
    if why:
        return ChangeSize(False, f"not a small change: {', '.join(why)}")
    return ChangeSize(True, f'a small change: {many(count, "added or modified")}, none removed or renamed and no '
                            'BREAKING item, so the plan agents skip; --plan-pass starts them')


@dataclass(frozen=True)
class NarrowScope:
    """What a round after an approval grades: REQUIREMENTS, which narrow_scope() of review_merge.py picks from the
    CHANGED files, out of COUNT. UNNAMED are the changed documentation pages that no requirement names, which the round
    reads and grades nothing for. REASON is set when the round cannot be narrow, and says why. CURRENT says that
    nothing changed and no requirement waits for a grade, so no round is needed."""
    requirements: tuple[str, ...] = ()
    changed: tuple[str, ...] = ()
    count: int = 0
    reason: str = ''
    unnamed: tuple[str, ...] = ()
    current: bool = False

    def line(self) -> str:
        return f"grades {len(self.requirements)} of {self.count} requirements, changed: {', '.join(self.changed)}"


@dataclass(frozen=True)
class RoundPlan:
    """The number and the kind of the next round. REPLACED is the latest round when this one reruns it. ATTEMPT counts
    the verify rounds of the current run of the implementation phase: 1 for a pass or a narrow round, 2 and 3 for the
    two retries. SCOPE is what a narrow round grades, and None in a rerun of one, which reads it from review.md. UNNAMED
    are the documentation pages that the round reads for no requirement."""
    number: int
    kind: str
    reason: str
    replaced: dict | None
    attempt: int = 1
    skipped: bool = False  # a check of the plan phase of a small change, which no plan pass has read
    scope: NarrowScope | None = None
    unnamed: tuple[str, ...] = ()

    def line(self) -> str:
        return f'round {self.number}: {self.kind} ({self.reason})'


def verify_run(earlier: list[dict]) -> list[dict]:
    """The rounds of the current verify run: the latest pass or narrow round of EARLIER and the retries after it, or []
    when EARLIER ends in a round of another kind."""
    run = []
    for row in reversed(earlier):
        if row['kind'] not in (PASS, RETRY, NARROW):
            return []
        run.insert(0, row)
        if row['kind'] != RETRY:
            return run
    return []


def narrow_rounds(earlier: list[dict]) -> list[dict]:
    """The narrow rounds of EARLIER since its latest pass."""
    since = itertools.takewhile(lambda row: row['kind'] not in (PASS, 'full'), reversed(earlier))
    return [row for row in since if row['kind'] == NARROW]


def round_plan(rounds: list[dict], phase: str, head: str, digest: str, specs: str, repo_root: Path, change_root: Path,
               full: bool = False, size: ChangeSize | None = None, plan_pass: bool = False, fixed: bool = False,
               narrow: Callable[[], NarrowScope] | None = None) -> RoundPlan:
    """The kind of the next round, by these rules in order. With FULL it is a pass. A rerun, at the phase, head and
    digest of the latest round, keeps the kind of that round, except that in the plan phase PLAN_PASS comes first: it
    makes a pass when no plan pass has run, a rerun of a skipped check included, and is refused after one. Before any plan pass, a change that SIZE calls small gets a check that
    records the plan pass as skipped, and any other change gets a pass, the first round as well as a later one of a
    change that has grown past small. A later plan round is a check: spec_check.py alone. A later implementation round is a pass when the delta specs changed since the run
    began (SPECS is their digest) or when the phase has no verify run yet. When the latest verify round asked for no
    change, it is a narrow round on the scope that NARROW gives, or a pass when there is no such scope, when a file of
    the change is not committed, or after NARROW_CAP narrow rounds since the latest pass. Otherwise it is a retry of osr-verify on what failed. A retry raises RoundRefused when a file of the change
    is not committed, when HEAD is the head of the latest round, and when the run already holds RETRY_CAP retries.
    FIXED says that the ledger holds a row triaged fixed after the latest round: then an implementation round at the
    head of a latest pass, narrow round or retry that asked for a change is no rerun, and it raises RoundRefused, because the fixes
    are not committed. Only a pass, a check, a narrow round or a retry can be replaced; a `full` or `follow-up` round of an older
    record stays a past round."""
    latest = rounds[-1] if rounds else None
    replaced = latest if latest and latest['kind'] in (PASS, CHECK, RETRY, NARROW) and \
        (latest['phase'], latest['head'], latest['digest']) == (phase, head, digest) else None
    number = latest['round'] if replaced else (latest['round'] + 1 if latest else 1)
    earlier = [row for row in rounds if row['phase'] == phase and row is not replaced]
    run = verify_run(earlier) if phase == 'implementation' else []
    make = lambda kind, reason, attempt=1: RoundPlan(number, kind, reason, replaced, attempt)
    if full:
        return make(PASS, '--full')
    if phase == 'plan' and plan_pass:
        # before the rerun rule, so that --plan-pass at the head of a skipped round turns that round into the pass
        passes = [row for row in earlier if row['kind'] in (PASS, 'full')]
        if passes:
            raise RoundRefused(f'the plan pass ran in round {passes[-1]["round"]}: a second agent pass needs '
                               '--full --reason')
        return make(PASS, '--plan-pass starts the plan agents')
    if replaced and fixed and phase == 'implementation' and replaced['kind'] in (PASS, RETRY, NARROW) \
            and replaced['verdict'] == 'changes-requested':
        raise RoundRefused(f'nothing changed since round {number} at {replaced["head"]}: commit the fixes first')
    if replaced:
        rerun = make(replaced['kind'], f'a rerun of round {number}', len(verify_run(earlier + [replaced])) or 1)
        passes = [row for row in earlier if row['kind'] in (PASS, 'full')]
        return dataclasses.replace(rerun, skipped=phase == 'plan' and rerun.kind == CHECK and not passes)
    if phase == 'plan':
        passes = [row for row in earlier if row['kind'] in (PASS, 'full')]
        if not passes:
            if size is not None and size.small:
                return dataclasses.replace(make(CHECK, size.reason), skipped=True)
            if size is not None and not size.gap:
                return make(PASS, size.reason)
            return make(PASS, 'no plan pass has run' if earlier else 'the first round of the phase')
    if not earlier:
        return make(PASS, 'the first round of the phase')
    if phase == 'plan':
        return make(CHECK, 'spec_check.py alone; a second agent pass needs --full --reason')
    if not run:
        return make(PASS, 'the first verify pass of the phase')
    if run[-1]['specs'] != specs:
        return make(PASS, 'the delta specs changed, so the count of retries starts again')
    if run[-1]['verdict'] != 'changes-requested':
        before = f'round {run[-1]["round"]} asked for no change'
        if narrow is None:
            return make(PASS, f'{before}, so this pass reads the whole change')
        pending = uncommitted(repo_root, change_root)
        scope = NarrowScope(reason=pending) if pending else narrow()
        if scope.current:
            raise RoundRefused(f'no round is needed: {before}, and no reviewed file changed since. The archive gate reads '
                               'that record. Pass --full --reason <why> to run a pass anyway')
        if len(narrow_rounds(earlier)) >= NARROW_CAP:
            return make(PASS, f'{before}, and {NARROW_CAP} narrow rounds since the latest pass are the limit')
        if scope.reason:
            return make(PASS, f'{before}, and {scope.reason}')
        return dataclasses.replace(make(NARROW, scope.line()), scope=scope, unnamed=scope.unnamed)
    if len(run) > RETRY_CAP and ESCALATED not in run[-1]['decision'].split('; '):
        raise RoundRefused(f'round {run[-1]["round"]} is the last of {RETRY_CAP} retries and left requirements ungraded: '
                           f'run osr-verify again at {run[-1]["head"]}, or pass --full --reason <why>')
    if len(run) > RETRY_CAP:
        raise RoundRefused(f'round {run[-1]["round"]} escalated after {RETRY_CAP} retries: the operator picks whether the '
                           'spec, the code or the test is wrong. Change the delta specs, or pass --full --reason <why>')
    reason = uncommitted(repo_root, change_root)
    if reason:
        raise RoundRefused(f'round {number} is a retry, and {reason}: commit the change first')
    last = run[-1]['head']
    if (resolve_commit(repo_root, head) or head) == (resolve_commit(repo_root, last) or last):
        raise RoundRefused(f'nothing changed since round {run[-1]["round"]} at {last}: commit the fixes first')
    return make(RETRY, f'retry {len(run)} of {RETRY_CAP}: osr-verify grades what failed in round {run[-1]["round"]}',
                len(run) + 1)


def has_not_run(matrix: list[dict]) -> bool:
    """The not-run input of the verdict rule, shared by the merge and the gate."""
    return any(row.get('verified') == 'not-run' for row in matrix)


TRIAGE_CLOSED = frozenset({'accepted', 'deferred', 'refuted', 'duplicate'})  # closed by the operator
CLOSED_DISPOSITIONS = TRIAGE_CLOSED | {'resolved'}


def verdict_of(rows: list[dict], not_run: bool = False, dispositions: dict[str, str] | None = None) -> str:
    """The verdict rule, shared by the merge and the gate.

    It skips a row whose disposition (by row id) is accepted, deferred, refuted, duplicate or resolved; a row with no
    disposition is open. Of the open rows, any blocker of any scope gives changes-requested. Otherwise an in-change
    should-fix or a not-run matrix row gives approve-with-notes. Otherwise approve. A row with no `scope` is in-change."""
    dispositions = dispositions or {}
    open_rows = [row for row in rows if dispositions.get(row.get('id', '')) not in CLOSED_DISPOSITIONS]
    if any(row['severity'] == 'blocker' for row in open_rows):
        return 'changes-requested'
    if not_run or any(row['severity'] == 'should-fix' and row.get('scope', 'in-change') == 'in-change' for row in open_rows):
        return 'approve-with-notes'
    return 'approve'


def review_verdict(text: str) -> str:
    """The verdict that review.md's own rows give: `## Findings`, the coverage matrix and the dispositions of
    `## Ledger`. The gate and triage both read it. Raises ValueError on a table that does not parse."""
    matrix = markdown_table(section(text, '## Coverage matrix'))
    return verdict_of(findings_table(text), not_run=has_not_run(matrix), dispositions=dispositions_of(ledger_rows(text)))


def strip_heredocs(cmd: str) -> str:
    """Drop heredoc bodies: they are stdin for the command that opens them, not commands."""
    out, pending = [], []
    for line in cmd.split('\n'):
        if pending:
            term, dash = pending[0]
            if (line.lstrip('\t') if dash else line) == term:
                pending.pop(0)
            continue
        out.append(line)
        for m in HEREDOC.finditer(line):
            if line[m.start() - 1:m.start()] == '<':   # `<<<` is a here-string
                continue
            pending.append((m.group(2), m.group(0).startswith('<<-')))
    return '\n'.join(out)
