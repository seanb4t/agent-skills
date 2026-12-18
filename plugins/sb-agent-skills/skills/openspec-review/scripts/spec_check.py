#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Check the plan of one OpenSpec change before any plan agent reads it. No model runs.

    spec_check.py <change-root> [--intent <review.md>]

The change root is openspec/changes/<name> of a repository. The script runs, from the repository root,
`openspec validate <name> --strict --json` and prints each issue as a `validate` line, then reads the
requirements from `openspec show <name> --type change --json --deltas-only` (the verb-first form of
`openspec show --type change`). It parses no requirement or scenario itself, and repeats no check that
OpenSpec makes.

Its own rules, one per thing OpenSpec does not check:

  explore          explore.md is there, and it holds an adopted record with no defect, or the reason of a skipped exploration
  clarify          only when clarify.md exists: each `### Q<n>:` has a non-empty `**Answer:**`, and
                   .openspec.yaml has a non-empty `goal`
  design-sections  design.md holds `## Requirement map`, `## Reuse`, `## Invariants` and `## Not covered`
  unmapped         each ADDED or MODIFIED requirement is a row of `## Requirement map`, each row names a
                   requirement of the change, and its decision cell names one or more `D<n>`, each a
                   `### D<n>` heading of design.md
  invariant        each item of `## Invariants` reads `I<n>: <statement>. Enforced: <path>. Test: <test or
                   none: reason>.`
  citation         each backticked token with a `/` in `## Reuse` and `### Source files` is a path that
                   exists under the repository root, unless its list item says `(new)` or `(removed)`;
                   a token with `*` is refused. A token with whitespace, `<` or `://` is a command, a
                   placeholder or a URL, and no path
  covers           each task has a `Covers:` list of requirement names of the change, split by `;`, or
                   `none`
  proof            each task under a `## Post-merge` heading holds exactly one `Verify with` command and
                   covers at least one requirement. Each such group holds a task, and each list item of the
                   group is read as one
  number           no two tasks have the same number
  untasked         each ADDED or MODIFIED requirement is named by a task's `Covers:`
  verify           each task holds `Verify with` and a backticked command, or a read check. A read check
                   holds `Verify by a read of`, a path in backticks, a colon and a statement, and its path is
                   inside the repository. A `Verify with` beside a read check still holds a command
  breaking         a REMOVED requirement needs `BREAKING` in proposal.md
  capability       a MODIFIED, REMOVED or RENAMED delta names a capability under openspec/specs/
  intent           only with --intent: each task that a row of `## Intent` of that review.md names holds a
                   read check. A `what-changes` row whose item is not in proposal.md is skipped. A plan pass
                   runs without the option, because it writes the table again

A section that holds only `None.` passes. It prints one `<rule> <file> <location> <message>` line per
failure, the file relative to the change root, and exits 0 with none, 1 with any, 2 when the change
root holds no proposal.md. When OpenSpec cannot run, it prints one `validate` line that says so, runs
no rule that needs the deltas, and exits 1.
"""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from openspec_review_lib import (  # noqa: E402
    COVERS, covers_of, list_items, load_module, markdown_table, post_merge_problems, read_checks_of, section as review_section, squash,
    task_read_checks, tasks_of, verify_commands_of, without_read_checks,
)

DESIGN_SECTIONS = ('## Requirement map', '## Reuse', '## Invariants', '## Not covered')
CHECKED_OPERATIONS = ('ADDED', 'MODIFIED')  # the requirements that need a map row and a task
SPEC_OPERATIONS = ('MODIFIED', 'REMOVED', 'RENAMED')  # the deltas that need an existing capability
QUESTION = re.compile(r'^###\s+(Q\d+):', re.M)
ANSWER = re.compile(r'^\*\*Answer:\*\*[ \t]*(.*)$', re.M)
GOAL = re.compile(r'^goal:[ \t]*(.*)$', re.M)
DECISION = re.compile(r'\bD(\d+)\b')
DECISION_HEADING = re.compile(r'^###\s+D(\d+)\b', re.M)
INVARIANT = re.compile(r'^(I\d+):')
VERIFY = re.compile(r'(?<!`)\bVerify\s+with\b[^`]*`[^`]+`', re.I)
VERIFY_START = re.compile(r'(?<!`)\bVerify\s+with\b')  # the start of a command verification, as an author writes it
TOKEN = re.compile(r'`([^`\n]+)`')
MARKER = re.compile(r'\((?:new|removed)\)')
INTENT_TASK = re.compile(r'task (\d+(?:\.\d+)*)')  # what review_merge.py writes for a task in the requirements cell
EXPLORE_RECORD = Path(__file__).resolve().parents[2] / 'explore/scripts/explore_record.py'
COMMENT = re.compile(r'<!--.*?-->', re.S)  # a template's placeholder answers nothing


class Unreadable(Exception):
    pass


def out(rule: str, file: str, location, message: str) -> str:
    return f'{rule} {file} {location} {" ".join(message.split())}'


def section(text: str, heading: str) -> str | None:
    """The body under HEADING up to the next heading of the same or a higher level, else None."""
    level = len(heading) - len(heading.lstrip('#'))
    match = re.search(rf'^{re.escape(heading)}[ \t]*$', text, re.M)
    if not match:
        return None
    rest = text[match.end():]
    end = re.search(rf'^#{{1,{level}}}\s', rest, re.M)
    return rest[:end.start()] if end else rest


def is_none(body: str) -> bool:
    return ' '.join(body.split()) == 'None.'


def table_rows(body: str) -> list[list[str]]:
    """The body rows of the first markdown table in BODY, cells stripped, header and rule left out."""
    rows = [line for line in body.splitlines() if line.strip().startswith('|')]
    cells = [[cell.strip() for cell in row.strip().strip('|').split('|')] for row in rows]
    return [row for row in cells[2:]] if len(cells) >= 2 else []


# ------------------------------------------------------------------ OpenSpec

def openspec(repo_root: Path, *args) -> dict:
    try:
        result = subprocess.run(['openspec', *args], capture_output=True, text=True, cwd=repo_root, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise Unreadable(f'OpenSpec did not run: {error}') from None
    start = result.stdout.find('{')
    try:
        return json.loads(result.stdout[start:]) if start != -1 else json.loads(result.stdout)
    except json.JSONDecodeError:
        detail = ' '.join((result.stderr or result.stdout).split())[:200]
        raise Unreadable(f'OpenSpec did not run: `openspec {" ".join(args)}` exited {result.returncode} with no JSON: {detail}') from None


def validate_lines(report: dict, name: str) -> list[str]:
    lines = []
    for item in report.get('items', []):
        for issue in item.get('issues', []):
            if issue.get('level', 'ERROR') in ('ERROR', 'WARNING'):
                lines.append(out('validate', f"specs/{issue['path']}" if str(issue.get('path', '')).endswith('.md') else issue.get('path') or name,
                                 '-', f"{issue.get('level', 'ERROR')}: {issue.get('message', '')}"))
    return lines


# ------------------------------------------------------------------ rules

def explore_rule(change: Path) -> list[str]:
    path = change / 'explore.md'
    if not path.is_file():
        return [out('explore', 'explore.md', '-', 'the change has no record of an exploration; write it with explore_record.py '
                    'adopt, or with explore_record.py skip when the operator skips the exploration')]
    try:
        explore, text = load_module('explore_record', EXPLORE_RECORD), path.read_text(encoding='utf-8')
        found, record = explore.defects(text, ready=True), explore.Record(text)
    except (OSError, ValueError) as error:
        return [out('explore', 'explore.md', '-', f'the file is no record: {error}')]
    if record.mode in ('full', 'short') and record.value('status') in ('open', 'ready', 'not-building'):
        found.append(explore.Defect('status', 'status', f'the status is {record.value("status")}, and the record of a change is '
                                    'adopted; write it with explore_record.py adopt'))
    return [out('explore', 'explore.md', defect.location, f'{defect.rule}: {defect.message}') for defect in found]


def clarify_rule(change: Path) -> list[str]:
    path = change / 'clarify.md'
    if not path.is_file():
        return []
    text = path.read_text()
    lines = []
    starts = [(m.group(1), m.end()) for m in QUESTION.finditer(text)]
    for index, (ident, start) in enumerate(starts):
        end = QUESTION.search(text, start)
        body = COMMENT.sub('', text[start:end.start() if end else len(text)])
        answer = ANSWER.search(body)
        rest = body[answer.end():] if answer else ''
        filled = answer and (answer.group(1).strip() or rest.split('\n\n#')[0].strip())
        if not filled:
            lines.append(out('clarify', 'clarify.md', ident, 'the question has no answer under **Answer:**'))
    meta = change / '.openspec.yaml'
    goal = GOAL.search(meta.read_text()) if meta.is_file() else None
    if not goal or goal.group(1).strip() in ('', '""', "''"):
        lines.append(out('clarify', '.openspec.yaml', 'goal', 'clarify.md exists, so .openspec.yaml needs the ask as `goal`'))
    return lines


def design_rule(design: str | None) -> list[str]:
    if design is None:
        return [out('design-sections', 'design.md', '-', 'design.md is missing; it holds the four sections')]
    return [out('design-sections', 'design.md', heading, f'design.md has no {heading} heading')
            for heading in DESIGN_SECTIONS if section(design, heading) is None]


def unmapped_rule(design: str | None, checked: list[str], names: set[str]) -> list[str]:
    body = section(design, '## Requirement map') if design else None
    if body is None:
        return []  # design-sections names the missing heading
    if is_none(body):
        rows = []
    else:
        rows = table_rows(body)
    headings = set(DECISION_HEADING.findall(design))
    lines, mapped = [], set()
    for row in rows:
        requirement, decision = (row + ['', ''])[:2]
        if not requirement:
            continue
        mapped.add(requirement)
        if requirement not in names:
            lines.append(out('unmapped', 'design.md', f'"{requirement}"', 'the map line names no requirement of the change'))
        found = DECISION.findall(decision)
        if not found:
            lines.append(out('unmapped', 'design.md', f'"{requirement}"', 'the map line names no decision D<n>'))
        for number in found:
            if number not in headings:
                lines.append(out('unmapped', 'design.md', f'"{requirement}"', f'D{number} has no ### D{number} heading'))
    for name in checked:
        if name not in mapped:
            lines.append(out('unmapped', 'design.md', f'"{name}"', 'the requirement has no line in ## Requirement map'))
    return lines


def invariant_rule(design: str | None) -> list[str]:
    body = section(design, '## Invariants') if design else None
    if body is None or is_none(body):
        return []
    lines = []
    for item in list_items(body):
        match = INVARIANT.match(item)
        ident = match.group(1) if match else f'"{item[:40]}"'
        if not match:
            lines.append(out('invariant', 'design.md', ident, 'an invariant reads `I<n>: <statement>. Enforced: <path>. Test: <test>.`'))
            continue
        enforced = re.search(r'Enforced:\s*(\S+)', item)
        test = re.search(r'Test:\s*(.*)$', item)
        if not enforced or enforced.group(1).startswith('Test:'):
            lines.append(out('invariant', 'design.md', ident, 'the invariant names no Enforced: path'))
        if not test or not test.group(1).strip(' .'):
            lines.append(out('invariant', 'design.md', ident, 'the invariant has no Test: part'))
        elif re.match(r'none\b', test.group(1), re.I) and not re.match(r'none\s*:\s*\S', test.group(1), re.I):
            lines.append(out('invariant', 'design.md', ident, 'Test: none needs a reason: `Test: none: <reason>.`'))
    return lines


def inside(repo_root: Path, token: str) -> bool:
    """Whether TOKEN, read from the repository root, names a path inside it: an absolute path or a `..` that climbs
    out of the root is outside, whether the path exists or not."""
    root = repo_root.resolve()
    return (root / token).resolve().is_relative_to(root)


def citation_rule(design: str | None, repo_root: Path) -> list[str]:
    if not design:
        return []
    lines = []
    for heading in ('## Reuse', '### Source files'):
        body = section(design, heading)
        if body is None or is_none(body):
            continue
        for item in list_items(body):
            marked = bool(MARKER.search(item))
            for token in TOKEN.findall(item):
                if '/' not in token or any(c in token for c in ' \t<') or '://' in token:
                    continue
                if '*' in token:
                    lines.append(out('citation', 'design.md', f'`{token}`', f'{heading} names a glob; name each path'))
                elif not inside(repo_root, token):
                    lines.append(out('citation', 'design.md', f'`{token}`', f'{heading} cites a path outside the repository; '
                                     'name it from the repository root'))
                elif not marked and not (repo_root / token).exists():
                    lines.append(out('citation', 'design.md', f'`{token}`', f'{heading} cites a path that does not exist; mark it (new) or (removed)'))
    return lines


def number_rule(change: Path) -> list[str]:
    path = change / 'tasks.md'
    counts = Counter(task.number for task in tasks_of(path.read_text())) if path.is_file() else {}
    return [out('number', 'tasks.md', number, f'{count} tasks have the same number; give each task its own')
            for number, count in counts.items() if count > 1]


def task_rules(change: Path, checked: list[str], names: set[str]) -> list[str]:
    path = change / 'tasks.md'
    if not path.is_file():
        return [out('covers', 'tasks.md', '-', 'tasks.md is missing')]
    lines, covered = [], set()
    text = path.read_text()
    tasks = tasks_of(text)
    repo_root = change.parents[2]
    lines += [out('proof', 'tasks.md', '-', problem) for problem in post_merge_problems(text)]
    for task in tasks:
        number, body = task.number, task.body
        covers = COVERS.search(body)
        listed = covers_of(body)
        if listed is None:
            lines.append(out('covers', 'tasks.md', number, 'the task has no Covers: line'))
        else:
            if not listed:
                lines.append(out('covers', 'tasks.md', number, 'Covers: names no requirement; write `none` for a task that changes no behaviour'))
            for name in listed:
                if name.lower() == 'none':
                    continue
                if name not in names:
                    lines.append(out('covers', 'tasks.md', number, f'Covers: names "{name}", which is no requirement of the change'))
                covered.add(name)
        checks = read_checks_of(task)
        if not all(check.whole for check in checks):
            lines.append(out('verify', 'tasks.md', number, 'a read check holds `Verify by a read of`, a path in backticks, '
                             'a colon and a statement'))
        else:
            rest = without_read_checks(body[:covers.start(1)] if covers else body)
            if not checks and not VERIFY.search(rest):
                lines.append(out('verify', 'tasks.md', number, 'the task holds no `Verify with` and a backticked command, '
                                 'and no read check'))
            elif checks and VERIFY_START.search(rest) and not VERIFY.search(rest):
                lines.append(out('verify', 'tasks.md', number, 'the task holds `Verify with` and no backticked command'))
            for check in checks:
                if not inside(repo_root, check.path):
                    lines.append(out('verify', 'tasks.md', number, f'the read check names `{check.path}`, which is outside '
                                     'the repository'))
        if task.proof:
            commands = len(verify_commands_of(body))
            if commands != 1:
                lines.append(out('proof', 'tasks.md', number, f'a proof task holds exactly one `Verify with` command, and this one holds {commands}'))
            if all(name.lower() == 'none' for name in listed or []):
                lines.append(out('proof', 'tasks.md', number, 'the proof task covers no requirement'))
    for name in checked:
        if name not in covered:
            lines.append(out('untasked', 'tasks.md', f'"{name}"', 'no task covers the requirement'))
    return lines


def intent_rule(change: Path, review: Path) -> list[str]:
    """One line for each task that a row of `## Intent` of REVIEW names and that holds no read check now."""
    try:
        rows = markdown_table(review_section(review.read_text(), '## Intent'))
        entries = [(row['item'], row['source'], row['requirements']) for row in rows]
    except (KeyError, ValueError) as error:
        return [out('intent', review.name, '-', f'the table of ## Intent does not parse: {error}')]
    proposal = squash((change / 'proposal.md').read_text())
    held = {check.task for check in task_read_checks(change) if check.whole}
    lines = []
    for item, source, carriers in entries:
        if source == 'what-changes' and squash(item) not in proposal:
            continue
        for found in map(INTENT_TASK.fullmatch, carriers.split('; ')):
            if found and found[1] not in held:
                lines.append(out('intent', 'tasks.md', found[1], f'the task holds no read check, and ## Intent of {review.name} '
                                 f'says that it carries the {source} item "{item}"; put the read check back, or start a '
                                 'pass with --full --reason <text>'))
    return lines


def breaking_rule(change: Path, deltas: list[dict]) -> list[str]:
    if not any(d.get('operation') == 'REMOVED' for d in deltas):
        return []
    proposal = (change / 'proposal.md').read_text()
    if 'BREAKING' in proposal:
        return []
    removed = sorted({d['requirement']['name'] for d in deltas if d.get('operation') == 'REMOVED' and d.get('requirement')})
    return [out('breaking', 'proposal.md', '-', f'the change removes {"; ".join(removed) or "a requirement"} and proposal.md marks nothing BREAKING')]


def capability_rule(repo_root: Path, deltas: list[dict]) -> list[str]:
    lines = []
    deltas = [d for d in deltas if d.get('requirement')]  # with no specs/, OpenSpec reads the proposal's bullets as deltas
    for spec in sorted({d.get('spec', '') for d in deltas if d.get('operation') in SPEC_OPERATIONS}):
        if spec and not (repo_root / 'openspec/specs' / spec / 'spec.md').is_file():
            ops = sorted({d['operation'] for d in deltas if d.get('spec') == spec and d.get('operation') in SPEC_OPERATIONS})
            lines.append(out('capability', f'specs/{spec}/spec.md', '-',
                             f'{" and ".join(ops)} needs openspec/specs/{spec}/spec.md, which does not exist; use ADDED for a new capability'))
    return lines


def check(change: Path, intent: Path | None = None) -> tuple[int, list[str]]:
    change = change.resolve()
    if not (change / 'proposal.md').is_file():
        return 2, [f'spec_check: {change} holds no proposal.md, so it is no change root']
    repo_root, name = change.parents[2], change.name
    lines = explore_rule(change) + clarify_rule(change)
    design_path = change / 'design.md'
    design = design_path.read_text() if design_path.is_file() else None
    lines += design_rule(design) + invariant_rule(design) + citation_rule(design, repo_root) + number_rule(change)
    lines += intent_rule(change, intent) if intent else []
    try:
        lines = validate_lines(openspec(repo_root, 'validate', name, '--strict', '--json'), name) + lines
        shown = openspec(repo_root, 'show', name, '--type', 'change', '--json', '--deltas-only')
    except Unreadable as error:
        return 1, [out('validate', name, '-', str(error))] + lines
    deltas = shown.get('deltas', [])
    names = {d['requirement']['name'] for d in deltas if d.get('requirement', {}).get('name')}
    checked = list(dict.fromkeys(d['requirement']['name'] for d in deltas
                                 if d.get('operation') in CHECKED_OPERATIONS and d.get('requirement', {}).get('name')))
    lines += unmapped_rule(design, checked, names) + task_rules(change, checked, names)
    lines += breaking_rule(change, deltas) + capability_rule(repo_root, deltas)
    return (1 if lines else 0), lines


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('change_root', type=Path)
    parser.add_argument('--intent', type=Path, metavar='REVIEW_MD', help='check the tasks that ## Intent of this file names')
    args = parser.parse_args(argv)
    code, lines = check(args.change_root, args.intent)
    stream = sys.stderr if code == 2 else sys.stdout
    for line in lines:
        print(line, file=stream)
    return code


if __name__ == '__main__':
    sys.exit(main())
