#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# ///
"""Plan, merge and post a suite review of the current branch.

Commands:
  plan --base REF   refuse untracked files (or, with --without-untracked, name them as not reviewed), detect the repository mode, classify the changed files, pick the lanes with a
                    reason for each, run the lint script, record the worktree, and print the plan as JSON
  merge RUN_DIR     validate each lane's report, merge them with their ids kept, and save the
                    report as JSON and Markdown outside the repository. tokens.json in RUN_DIR, if it is
                    there, holds one whole number of tokens for each lane
  post REPORT --pr N  post the Markdown report as one PR comment from the agent account

Lanes: lint (always), scope (always), impact (a file of a code, test, iac, config, ci, hooks,
agent-config, secrets or third-party class), quality (by file class and size), security (by the trigger
below) and second-reader (only with --second-reader).

A file only moved when git reports a rename with the same content, both paths have the same regular mode
and the same classes, both or neither are documents that no tool reads, and no class is sensitive. Its
lines count nowhere, and the judge does not read it.

Quality: up to SMALL_LINES changed code and test lines, one reviewer reads the change: the general code
reviewer, or the test reviewer if only tests changed. A line over LINE_CHARS characters counts more than
once. Larger changes, and each change of .gitattributes, get the reviewers of each file class in QUALITY,
one for added type definitions, and one for 10 or more added comment lines.

Lint: plan runs review_lint.py and writes lint.txt to the run directory, and the lane has no agent. Only
when the script nominates a line and a judge is on, the lane names the agent review-lint and plan writes
no report.

File classes: code, test, docs, config, iac, ci, hooks, agent-instructions, agent-config, secrets and
third-party; plus the line class shell-network for an added line that runs a shell or network command
outside the prose under docs/ or openspec/.

Security trigger, in order: --security fires (forced). A file in secrets, hooks, agent-instructions,
agent-config, ci or third-party, or a shell-network line, fires (class <name>: <first path>). No
changed file skips (skip (no changes)). Docs prose alone skips (skip (docs only)): a prose file under
docs/ or openspec/, .openspec.yaml of a change, or the README or changelog at the root. Docs and files that
only moved skip too. Only prose under docs/ or openspec/ may quote a command. Then --no-judge fires (judge
off). With no judge command in SB_AGENT_SKILLS_JUDGE the lane fires (judge not configured). Otherwise the
judge answers a noul question about each piece: one file with its added and removed lines and a change of
its mode, up to JUDGE_STATE_CHARS characters, with secret-looking lines replaced by a marker. The lane
fires when one piece has the JUDGE_THRESHOLD probability or more, or when one call fails (judge unavailable
(<reason>)). More than JUDGE_PIECES pieces, or more than JUDGE_HIDDEN_CHARS characters behind the marker,
fire without asking.

The judge is a command. It takes `noul --state-file - --question TEXT` with the state on stdin, and it
prints one JSON object with `probability` and, if it knows it, `cost_usd`. It starts with the directory
of its file as the working directory. references/judge.md of this skill states the whole contract.

Site values, each from an environment variable: SB_AGENT_SKILLS_JUDGE, the judge command, and
SB_AGENT_SKILLS_AGENT_ACCOUNT, the gh account that posts a report. With no agent account, post posts
nothing and exits 4.

Exit status: 0 done, 2 usage, git, gh or file error (gh auth status goes to stderr for gh), 4 no agent
account is set, or the agent account has no token or cannot reach the pull request.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import fnmatch
import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath
import re
import shlex
import shutil
import subprocess
import sys
import threading
import unicodedata
from urllib.parse import quote

STATE = Path.home() / '.local/state/agent-suite'
# The skills directory of the plugin, from the place of this file.
SKILLS = Path(__file__).resolve().parents[2]
JUDGE_VARIABLE = 'SB_AGENT_SKILLS_JUDGE'
GATE = SKILLS / 'evidence-contract/scripts/evidence_gate.py'
LINT = SKILLS / 'review-lint/scripts/review_lint.py'
ACCOUNT_VARIABLE = 'SB_AGENT_SKILLS_AGENT_ACCOUNT'
JUDGE_THRESHOLD = 0.3
# The limits of the text for the judge: the characters of one piece, the pieces of one review, the calls at the
# same time, and the characters that the marker of a secret can hide.
JUDGE_STATE_CHARS = 20_000
JUDGE_PIECES = 100
JUDGE_CALLS = 8
JUDGE_HIDDEN_CHARS = 20_000
JUDGE_QUESTION = ('Could this change alter security-relevant behaviour: authentication, secrets, permissions, '
                'network access, code execution, or third-party code?')
USAGE, NO_ACCESS = 2, 4

CODE_EXT = {'.py', '.js', '.mjs', '.cjs', '.ts', '.tsx', '.jsx', '.go', '.rs', '.sh', '.bash', '.zsh', '.fish',
            '.rb', '.java', '.kt', '.swift', '.c', '.h', '.cc', '.cpp', '.lua', '.pl', '.php', '.cs'}
IAC_EXT = {'.tf', '.hcl', '.tfvars'}
CONFIG_EXT = {'.json', '.jsonc', '.yaml', '.yml', '.toml', '.ini', '.conf', '.cfg', '.plist', '.xml', '.env'}
DOC_EXT = {'.md', '.mdx', '.rst', '.txt', '.adoc'}
FIRE = ('secrets', 'hooks', 'agent-instructions', 'agent-config', 'ci', 'third-party', 'shell-network')
NON_DOCS = {'code', 'test', 'iac', 'config', 'ci', 'hooks', 'agent-config', 'secrets', 'third-party'}
SECRET_NAMES = ('*.age', 'encrypted_*', '*secret*', '*credential*', '*token*', '.env*', '*.pem', '*.key', 'id_*',
                'authorized_keys*', 'sudo*')
THIRD_PARTY = ('agent-skills.json', '*.lock', 'package-lock.json', 'pnpm-lock.yaml', 'go.sum', 'package.json',
               'go.mod', 'pyproject.toml', 'requirements*.txt', 'Brewfile*', '*.Brewfile', '.tool-versions',
               'mise.toml', '.mise.toml')
# The mode that git gives to the commit of a submodule.
SUBMODULE = '160000'
# Pinned code on a whole path.
PIN_PATHS = ('.gitmodules',)
SHELL_NETWORK = re.compile(r'\bcurl\b|\bwget\b|\bssh |\bsudo |\bsubprocess\b|\bos\.system\b|\beval\b|\bexec\('
                           r'|\|\s*(?:ba)?sh\b')
DROPPED = '<line dropped: it looks like a secret>'
# The known credential shapes, held once for the suite: SECRET_LINE here, secret_quote() in the openspec-review
# lib and CREDENTIAL in pr_triage.py all build on this table.
CREDENTIALS = {
    'private key': r'-----BEGIN [A-Z ]*PRIVATE KEY-----',
    'age secret key': r'AGE-SECRET-KEY-1[0-9A-Z]{20,}',
    'GitHub token': r'(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})',
    'API key': r'(?<![A-Za-z])sk-(?:ant-|proj-)?[A-Za-z0-9_-]{20,}',  # not task-, disk- or desk-
    'AWS access key': r'(?:AKIA|ASIA)[0-9A-Z]{16}',
    'Slack token': r'xox[abposr]-[A-Za-z0-9-]{10,}',
    'JWT': r'eyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.',
}
# No word-boundary anchors: a token glued to a word character (after a literal \n, an identifier or an
# uppercase run) is still a token, and pr_triage reports it as one.
CREDENTIAL_PATTERN = '|'.join(CREDENTIALS.values())
CREDENTIAL = re.compile(CREDENTIAL_PATTERN)
# A whole added line that may hold a secret: the credential table plus broad heuristics (key-like words, bare
# `gh*_` and `xox*-` prefixes with no length, long runs). A false positive hides a line from the judge and counts
# toward JUDGE_HIDDEN_CHARS.
SECRET_LINE = re.compile(r'(?i)key|secret|token|passw|\bpw\s*[=:]|bearer|BEGIN [A-Z ]*KEY'
                         r'|\bgh[pousr]_|\bxox[abposr]-|[A-Za-z0-9+/=_-]{32,}|[0-9a-f]{32,}|' + CREDENTIAL_PATTERN)
TYPE_LINE = re.compile(r'^\s*(?:(?:export\s+)?(?:class|interface|struct|enum|trait)\s+\w+|(?:export\s+)?type\s+\w+'
                       r'|@dataclass|\w+\s*=\s*(?:TypedDict|NamedTuple)\()')
COMMENT_LINE = re.compile(r'^\s*(?:#(?![!]|\s*///|\s*(?:requires-python|dependencies)\b)|//|/\*|\*(?!\*?/)|""")')
# The files that an agent loads as instructions, in any directory.
INSTRUCTIONS = ('SKILL.md', 'AGENTS.md', 'CLAUDE.md')
QUALITY = {'code': ('pr-review-toolkit:code-reviewer', 'pr-review-toolkit:silent-failure-hunter'),
           'test': ('pr-review-toolkit:pr-test-analyzer',)}
# Up to this number of changed code and test lines, one quality reviewer reads the change. A line counts once for
# each LINE_CHARS characters that it starts.
SMALL_LINES = 100
LINE_CHARS = 200
LANES = ('lint', 'scope', 'impact', 'quality', 'security', 'second-reader')
LANE_AGENT = {'lint': 'review-lint', 'scope': 'review-scope', 'impact': 'review-impact'}
LANE_PREFIX = {'lint': 'LINT', 'scope': 'SCOPE', 'impact': 'IMPACT', 'quality': 'QUAL', 'security': 'SEC',
               'second-reader': 'SR'}
# The median tokens of one run of each agent in Claude Code. An estimate for the plan, never a record of a run.
ESTIMATE = {'review-lint': 36_000, 'review-scope': 87_000, 'review-impact': 111_000,
            'fable-security-reviewer': 156_000, 'pr-review-toolkit:code-reviewer': 161_000,
            'pr-review-toolkit:silent-failure-hunter': 155_000, 'pr-review-toolkit:pr-test-analyzer': 158_000,
            'pr-review-toolkit:comment-analyzer': 168_000, 'pr-review-toolkit:type-design-analyzer': 147_000}
STATUS_ORDER = ('DONE', 'DONE_WITH_CONCERNS', 'NEEDS_CONTEXT', 'BLOCKED')
SEVERITY_ORDER = ('blocker', 'major', 'minor', 'nit')


class Failure(Exception):
    """A git, gh or file step failed; the message names it. code is the exit status, and gh is set
    when gh failed, so gh auth status goes to stderr."""

    def __init__(self, message, code=USAGE, gh=False):
        super().__init__(message)
        self.code = code
        self.gh = gh


def git(root, *args, binary=False):
    # Bytes, decoded here: text mode would turn a lone \r inside a diff line into a line break.
    result = subprocess.run(['git', '-C', str(root), *args], capture_output=True)
    if result.returncode:
        raise Failure(f'git {" ".join(args)}: {result.stderr.decode(errors="replace").strip()}')
    return result.stdout if binary else result.stdout.decode('utf-8', errors='replace')


def repo_id(url):
    """git@github.com:o/r.git and https://git@github.com/o/r.git both become github.com/o/r.
    A local path, a file:// URL or an id with an empty, '.' or '..' part becomes local/<hash>."""
    raw = url.strip()
    scheme = re.match(r'^[a-z+]+://', raw)
    url = raw[scheme.end():] if scheme else raw
    url = re.sub(r'^[^@/]+@', '', url)
    url = re.sub(r'\.git$', '', url)
    if scheme:
        url = re.sub(r'^([^/:]+):\d+/', r'\1/', url)
    elif ':' in url.split('/', 1)[0]:
        url = url.replace(':', '/', 1)
    if raw.startswith(('/', 'file:')) or any(part in ('', '.', '..') for part in url.split('/')):
        return 'local/' + hashlib.sha256(raw.encode()).hexdigest()[:12]
    return url


def detect_mode(root):
    root = Path(root)
    if (root / 'openspec').is_dir():
        return 'openspec'
    if (root / '.beads').is_dir():
        return 'beads'
    return 'github'


def matches(name, patterns):
    return any(fnmatch.fnmatch(name, pattern) for pattern in patterns)


def path_classes(path):
    """The classes of one changed path, from its name and its place in the tree."""
    posix = PurePosixPath(path)
    parts = posix.parts
    name = posix.name
    inner = name[:-len('.tmpl')] if name.endswith('.tmpl') else name
    suffix = PurePosixPath(inner).suffix.lower()
    lower = path.lower()
    if (suffix in DOC_EXT and docs_only(path)) or change_record(path):
        return {'docs'}
    classes = set()
    if (parts[0] == 'tests' or 'test' in parts[:-1] or fnmatch.fnmatch(inner, 'test_*.py')
            or matches(inner, ('*_test.py', '*_test.go', '*.test.*', '*.spec.*'))):
        classes.add('test')
    elif suffix in CODE_EXT:
        classes.add('code')
    if suffix in IAC_EXT or parts[0] in ('ansible', 'tf', 'terraform', 'argocd'):
        classes.add('iac')
    if suffix in DOC_EXT:
        classes.add('docs')
    if suffix in CONFIG_EXT or (not suffix and name.startswith('.')):
        classes.add('config')
    if lower.startswith(('.github/workflows/', '.github/actions/')):
        classes.add('ci')
    # .gitattributes names the filters that git runs, and a filter can change the text that a diff shows.
    if 'hooks' in parts[:-1] or 'hook' in name.lower() or name.lower() == '.gitattributes':
        classes.add('hooks')
    if (name in INSTRUCTIONS
            or (suffix in DOC_EXT and (parts[0] == '.agents' or 'skills' in parts[:-1]))
            or any(part in ('agents', 'codex-agents') for part in parts[:-1])):
        classes.add('agent-instructions')
    if (parts[0] in ('.claude', '.codex') or any(part in ('.claude-plugin', '.codex-plugin') for part in parts)
            or 'mcp' in name.lower() or fnmatch.fnmatch(name.lower(), '*settings*.json*') or 'rules' in parts[:-1]
            or 'permission' in lower):
        classes.add('agent-config')
    if (any(part in ('.ssh', '.gnupg', 'pam.d') for part in parts) or matches(name.lower(), SECRET_NAMES)):
        classes.add('secrets')
    if matches(name, THIRD_PARTY) or matches(path, PIN_PATHS):
        classes.add('third-party')
    return classes or {'config'}


def docs_only(path):
    """Prose that no tool reads: a file under docs/ or openspec/, or the README or changelog at the root.
    A README elsewhere can sit in a directory that an agent or a tool reads, and an agent reads an
    instruction file in any directory."""
    parts = PurePosixPath(path).parts
    if parts[-1] in INSTRUCTIONS:
        return False
    name = parts[-1].upper()
    return parts[0] in ('docs', 'openspec') or (len(parts) == 1 and name.startswith(('README', 'CHANGELOG')))


AUTOLOAD = ('conftest', '__init__', '__main__', 'sitecustomize', 'usercustomize', 'setup')
PY_LOADABLE = ('.py', '.pyc', '.pyw', '.so', '.pyd')


def folded(path):
    """PATH as a file system that ignores letter case and Unicode form reads it."""
    return unicodedata.normalize('NFC', path).casefold()


def change_record(path):
    """The record file of an OpenSpec change, in progress or in the archive."""
    parts = PurePosixPath(folded(path)).parts
    return parts[:2] == ('openspec', 'changes') and parts[-1] == '.openspec.yaml'


def skipped_document(path):
    """A document that neither the judge nor a reviewer of code reads."""
    return docs_only(path) and path_classes(path) == {'docs'}


def quoted_prose(path):
    """Prose under docs/ or openspec/, which no tool reads, so it may quote a command."""
    return PurePosixPath(path).parts[0] in ('docs', 'openspec') and path_classes(path) == {'docs'}


def unquote_path(text):
    """A diff header path as git wrote it, with C-style quoting undone."""
    if not (len(text) >= 2 and text[0] == text[-1] == '"'):
        return text
    raw, body, index = bytearray(), text[1:-1], 0
    escapes = {'n': 10, 't': 9, '"': 34, '\\': 92, 'a': 7, 'b': 8, 'f': 12, 'r': 13, 'v': 11}
    while index < len(body):
        char = body[index]
        if char == '\\' and index + 1 < len(body):
            following = body[index + 1]
            if following in '01234567':
                raw.append(int(body[index + 1:index + 4], 8))
                index += 4
                continue
            raw.append(escapes.get(following, ord(following)))
            index += 2
            continue
        raw += char.encode()
        index += 1
    return raw.decode(errors='replace')


def changed_lines(diff):
    """{path: [(sign, line text)]} from a unified diff, with the sign + or -. File headers count only between a
    `diff --git` line and the first hunk, so an added line that starts with '++ ' stays content."""
    lines, path, header = {}, None, False
    # git ends a diff line only at \n; splitlines() would also split at \f, \v and \r inside a line.
    for line in diff.split('\n'):
        if line.startswith('diff --git '):
            path, header = None, True
        elif header and line.startswith('@@'):
            header = False
        elif header and line.startswith(('--- ', '+++ ')):
            # The header of a deleted file names it only on the `---` line.
            target = unquote_path(line[4:].rstrip('\t'))
            if target != '/dev/null':
                path = target[2:]
                lines.setdefault(path, [])
        elif not header and path and line.startswith(('+', '-')):
            lines[path].append((line[0], line[1:].removesuffix('\r')))
    return lines


def binary(root, path, lines):
    """Whether a file is no text: its first 8000 bytes hold a NUL byte, as git decides it, the changed lines hold one
    too, and neither its name nor a first line with `#!` marks it as code. A worktree file in UTF-16 can have changed
    lines in UTF-8, so its bytes alone decide nothing. A name with no extension, such as Makefile, can be code. The
    changed lines decide for a deleted file and a symbolic link. Git is not asked, because an attribute can call each
    file binary."""
    suffix = PurePosixPath(path.removesuffix('.tmpl')).suffix.lower()
    if not suffix or suffix in CODE_EXT or '\0' not in ''.join(text for _, text in lines):
        return False
    file = Path(root) / path
    if file.is_file() and not file.is_symlink():
        with file.open('rb') as content:
            start = content.read(8000)
    else:
        start = '\n'.join(text for _, text in lines)[:8000].encode()
    return b'\0' in start and not start.startswith(b'#!')


def added(changed, path):
    return [text for sign, text in changed.get(path, []) if sign == '+']


def autoloaded(path):
    """Whether Python runs the file with no import that names it."""
    name = PurePosixPath(folded(path)).name
    return name.endswith('.pth') or (name.split('.', 1)[0] in AUTOLOAD and name.endswith(PY_LOADABLE))


def only_moved(old, new, modes):
    """Whether a rename with the same content keeps the regular file mode and the classes of the path, no document
    leaves the places that no tool reads, and no file moves to or from a name that Python runs on its own. Two names
    that are not UTF-8 can become one name with U+FFFD, so such a name counts as changed."""
    return (modes[0] == modes[1] and modes[0] in ('100644', '100755') and path_classes(old) == path_classes(new)
            and docs_only(old) == docs_only(new) and '\ufffd' not in old + new
            and not autoloaded(old) and not autoloaded(new))


def changed_files(root, base):
    """[{path, status}] for the files that differ from the merge base. A file that only moved is one entry with
    the status R and its old path in `from`. Any other rename is a deleted and an added file. `mode` holds both
    modes of a file whose mode changed, and `submodule` marks the commit of a submodule."""
    fields = iter(git(root, 'diff', '--merge-base', base, '--raw', '-M100%', '--no-abbrev',
                      '--ignore-submodules=dirty', '-z').split('\0'))
    files = []
    for entry in fields:
        if not entry:
            continue
        old_mode, new_mode, _, _, status = entry.removeprefix(':').split(' ')
        path = next(fields)
        marks = {'submodule': True} if SUBMODULE in (old_mode, new_mode) else {}
        if not status.startswith('R'):
            if status[0] in 'MT' and old_mode != new_mode:
                marks['mode'] = f'{old_mode} -> {new_mode}'
            files.append({'path': path, 'status': status[0], **marks})
            continue
        target = next(fields)
        if only_moved(path, target, (old_mode, new_mode)):
            files.append({'path': target, 'status': 'R', 'from': path})
        else:
            files += [{'path': path, 'status': 'D', **marks}, {'path': target, 'status': 'A', **marks}]
    return sorted(files, key=lambda f: f['path'])


def pep723(root, path, text):
    if re.match(r'^#\s*dependencies\s*=', text):
        return True
    if not re.match(r'^#\s+["\'][A-Za-z0-9_.\-\[\]]+', text):
        return False
    try:
        return '# /// script' in (Path(root) / path).read_text(errors='replace')
    except OSError:
        return False


def classify(root, files, changed):
    """FILES with the classes of each one."""
    classified = []
    for f in files:
        path = f['path']
        classes = path_classes(path) | ({'third-party'} if f.get('submodule') else set())
        lines = added(changed, path)
        # Only prose under docs/ or openspec/ may quote a command; a tool can read a README.
        if not quoted_prose(path) and any(SHELL_NETWORK.search(text) for text in lines):
            classes.add('shell-network')
        # uv runs a PEP 723 script whatever its extension.
        if (path.endswith('.py') or 'code' in classes) and any(pep723(root, path, text) for text in lines):
            classes.add('third-party')
        classified.append(dict(f, classes=sorted(classes)))
    return classified


def mark_records(root, merge_base, files):
    """FILES, where each record file of a change that could change the schema of a change has `review_record`. Only
    the record of a new change, or one that moves with its whole change, as in an archive, needs no review."""
    gone = {folded(f.get('from', f['path'])) for f in files if f['status'] in 'DR'}
    base = {folded(path) for path in git(root, 'ls-tree', '-r', '--name-only', '-z', merge_base).split('\0') if path}

    def in_base(directory):
        prefix = folded(f'{directory}/')
        return {path for path in base if path.startswith(prefix)}

    marked = []
    for f in files:
        if change_record(f['path']) or change_record(f.get('from', '')):
            new = (f['status'] in 'AR' and not in_base(PurePosixPath(f['path']).parent)
                   and (f['status'] == 'A' or in_base(PurePosixPath(f['from']).parent) <= gone))
            f = dict(f, review_record=True) if not new else f
        marked.append(f)
    return marked


def settle_moves(files, changed):
    """FILES, where a moved file with a sensitive class is a deleted and an added file. The lines of each other moved
    file leave CHANGED, so no later rule reads them."""
    settled = []
    for f in files:
        if f['status'] == 'R' and (set(f['classes']) & set(FIRE) or f.get('review_record')):
            mark = {'review_record': True} if f.get('review_record') else {}
            settled += [{'path': f['from'], 'status': 'D', 'classes': sorted(path_classes(f['from'])), **mark},
                        {'path': f['path'], 'status': 'A', 'classes': f['classes'], **mark}]
            continue
        if f['status'] == 'R':
            changed.pop(f['path'], None)
            changed.pop(f['from'], None)
        settled.append(f)
    return sorted(settled, key=lambda f: f['path'])


def first(files, cls):
    return next((f['path'] for f in files if cls in f['classes']), None)


def secret_free(lines, pattern=SECRET_LINE):
    """LINES with each line that PATTERN finds replaced by DROPPED."""
    return [DROPPED if pattern.search(line) else line for line in lines]


def judge_pieces(files, changed):
    """The texts that the judge reads, one file in each, with the sign of each changed line. A file over the limit
    gives several texts, and a line over the limit is cut. A secret-looking line is replaced before any cut."""
    pieces = []
    for f in files:
        header = f'--- {f["path"]}\n' + (f'mode {f["mode"]}\n' if 'mode' in f else '')
        room = JUDGE_STATE_CHARS - len(header)
        lines = changed.get(f['path'], [])
        kept = secret_free([text for _, text in lines])
        reason = 'binary content not shown' if f.get('binary') else 'no changed text line'
        body = '' if lines else f'status {f["status"]}, {reason}\n'
        for (sign, _), text in zip(lines, kept):
            for start in range(0, len(text) or 1, room - 2):
                part = f'{sign}{text[start:start + room - 2]}\n'
                if len(body) + len(part) > room:
                    pieces.append(header + body)
                    body = ''
                body += part
        pieces.append(header + body)
    return pieces


def hidden_chars(files, changed):
    """The characters of the changed lines that the marker hides from the judge."""
    return sum(len(text) for f in files for _, text in changed.get(f['path'], []) if SECRET_LINE.search(text))


class JudgeAnswer(dict):
    """One answer of the judge. `unavailable` holds the reason of an answer that says so or of a failed call,
    `malformed` the reason of an answer that does not parse. Otherwise the answer has `probability` (noul) or
    `choice` and `probabilities` (choice), and `cost_usd`, 0.0 when the judge reports no cost."""

    @property
    def ok(self):
        return 'unavailable' not in self and 'malformed' not in self

    @property
    def problem(self):
        return self.get('unavailable') or self.get('malformed')


def _probability(value):
    if isinstance(value, bool):
        raise TypeError('a boolean is no probability')
    probability = float(value)
    if not math.isfinite(probability) or not 0 <= probability <= 1:
        raise ValueError(f'probability {probability} out of range')
    return probability


def judge_command(judge=None, env=None):
    """(the judge command, None) or (None, why there is none). JUDGE is a path that replaces the variable."""
    judge = judge or (os.environ if env is None else env).get(JUDGE_VARIABLE)
    if not judge:
        return None, 'judge not configured'
    if not Path(judge).is_file():
        return None, f'judge unavailable (no file at {judge})'
    return Path(judge), None


def ask_judge(state, judge, kind='noul', question=JUDGE_QUESTION, labels=()):
    """Ask the judge one `noul` or `choice` question about STATE. LABELS are `NAME` or `NAME=DESCRIPTION`, for
    `choice`. The judge starts with the directory of its file as the working directory."""
    argv = [str(judge), kind, '--state-file', '-', '--question', question]
    for label in labels:
        argv += ['--label', label]
    try:
        result = subprocess.run(argv, input=state, capture_output=True, text=True, timeout=60, cwd=Path(judge).parent)
    except (OSError, subprocess.TimeoutExpired) as error:
        return JudgeAnswer(unavailable=type(error).__name__)
    except UnicodeDecodeError:
        return JudgeAnswer(malformed='malformed answer')
    found = re.match(r'[A-Z_]+_UNAVAILABLE \((.*)\)', result.stdout.strip())
    if found or result.returncode:
        return JudgeAnswer(unavailable=found.group(1) if found else f'exit {result.returncode}')
    try:
        payload = json.loads(result.stdout)
        cost = payload.get('cost_usd')
        answer = JudgeAnswer(cost_usd=float(cost) if isinstance(cost, (int, float)) and math.isfinite(cost) else 0.0)
        if kind == 'noul':
            answer['probability'] = _probability(payload['probability'])
        else:
            answer['choice'] = str(payload['choice'])
            answer['probabilities'] = {str(k): _probability(v) for k, v in payload['probabilities'].items()}
    except ValueError as error:
        return JudgeAnswer(malformed=str(error) if 'out of range' in str(error) else 'malformed answer')
    except (KeyError, TypeError, AttributeError):
        return JudgeAnswer(malformed='malformed answer')
    return answer


def ask_pieces(pieces, command):
    """The answer that decides: the first one, in the order of the pieces, that failed or reached the threshold.
    Otherwise the one with the highest probability."""
    decided = threading.Event()

    def decides(answer):
        return not answer.ok or answer['probability'] >= JUDGE_THRESHOLD

    def ask(piece):
        # The worker itself stops the later calls, so no worker starts one before the pool shuts down. A piece with
        # no answer always has a deciding one after it or before it.
        if decided.is_set():
            return None
        answer = ask_judge(piece, command)
        if decides(answer):
            decided.set()
        return answer

    pool = ThreadPoolExecutor(JUDGE_CALLS)
    highest = None
    try:
        for answer in pool.map(ask, pieces):
            if answer is None:
                continue
            if decides(answer):
                return answer
            if highest is None or answer['probability'] > highest['probability']:
                highest = answer
    finally:
        pool.shutdown(cancel_futures=True)
    return highest


def security_decision(files, changed, forced, no_judge, judge=None):
    """(runs, reason)."""
    if forced:
        return True, 'forced'
    for cls in FIRE:
        path = first(files, cls)
        if path:
            return True, f'class {cls}: {path}'
    if not files:
        return False, 'skip (no changes)'
    # OpenSpec picks the schema, and so the review steps, of a change from its record file.
    code = [f for f in files if f['classes'] != ['docs'] or not skipped_document(f['path']) or f.get('review_record')]
    if not code:
        return False, 'skip (docs only)'
    code = [f for f in code if f['status'] != 'R']
    if not code:
        return False, 'skip (docs and moved files only)'
    if no_judge:
        return True, 'judge off'
    command, missing = judge_command(judge)
    if command is None:
        return True, missing
    if hidden_chars(code, changed) > JUDGE_HIDDEN_CHARS:
        return True, f'over {JUDGE_HIDDEN_CHARS} characters hidden from the judge'
    pieces = judge_pieces(code, changed)
    if len(pieces) > JUDGE_PIECES:
        return True, f'judge text over {JUDGE_PIECES} pieces'
    answer = ask_pieces(pieces, command)
    if not answer.ok:
        return True, f'judge unavailable ({answer.problem})'
    if answer['probability'] >= JUDGE_THRESHOLD:
        return True, f'judge p={answer["probability"]:.2f}'
    return False, f'skip (judge p={answer["probability"]:.2f})'


def line_count(texts):
    """The number of lines, where a long line counts once for each LINE_CHARS characters that it starts."""
    return sum(max(1, math.ceil(len(text) / LINE_CHARS)) for text in texts)


def quality_picks(files, changed):
    """(the reviewers with a reason for each, the number of changed code and test lines, whether the change is
    small). A change of .gitattributes is never small, because a filter can make a file look short."""
    source = [f for f in files if {'code', 'test'} & set(f['classes']) and f['status'] != 'R']
    # Files with a code extension sort first, and fixtures last, so the reason names a source or test file.
    ranked = sorted(source, key=lambda f: (PurePosixPath(f['path']).suffix not in CODE_EXT,
                                           'fixtures' in PurePosixPath(f['path']).parts))
    lines = line_count(text for f in source for _, text in changed.get(f['path'], []))
    small = lines <= SMALL_LINES and not any(PurePosixPath(f['path']).name.lower() == '.gitattributes'
                                              for f in files)
    picks = []
    for cls, agents in QUALITY.items():
        path = first(ranked, cls)
        if path and small:
            return [{'agent': agents[0], 'reason': f'small change ({lines} lines): {path}'}], lines, True
        if path:
            picks += [{'agent': agent, 'reason': f'class {cls}: {path}'} for agent in agents]
    typed = next((f['path'] for f in source if any(TYPE_LINE.search(t) for t in added(changed, f['path']))), None)
    if typed:
        picks.append({'agent': 'pr-review-toolkit:type-design-analyzer', 'reason': f'added type definitions: {typed}'})
    comments = sum(1 for f in source for t in added(changed, f['path']) if COMMENT_LINE.search(t))
    if comments >= 10:
        picks.append({'agent': 'pr-review-toolkit:comment-analyzer', 'reason': f'{comments} added comment lines'})
    return picks, lines, False


def file_line(root, item):
    """The line of the file that a lint item names, or None when that line does not hold the excerpt."""
    try:
        lines = (Path(root) / item['path']).read_bytes().decode(errors='replace').split('\n')
        line = lines[item['line'] - 1]
    except (OSError, IndexError):
        return None
    return line if item['excerpt'] in line else None


def lint_report(root, merge_base):
    """The report of the lint lane from the output of review_lint.py, in the evidence-contract shape."""
    result = subprocess.run([sys.executable, str(LINT), '--base', merge_base, '--root', str(root), '--json'],
                            capture_output=True, text=True, errors='replace')
    try:
        found = json.loads(result.stdout)
        gates, nominations = list(found['gates']), list(found['nominations'])
    except (ValueError, KeyError, TypeError):
        error = result.stderr.strip() or f'exit {result.returncode} with no JSON'
        return {'status': 'BLOCKED', 'notes': f'review_lint.py failed: {error}', 'findings': [], 'nominations': []}
    for item in gates + nominations:
        # The excerpt is cut, and the reason can hold text of the line, so the whole line decides. With no line, the
        # marker replaces the texts.
        texts = [key for key in ('excerpt', 'reason', 'detail') if key in item]
        line = file_line(root, item)
        if line is None or any(CREDENTIAL.search(text) for text in (line, *(str(item[key]) for key in texts))):
            item.update(dict.fromkeys(texts, DROPPED))
    findings = [{'id': f'LINT-{n}', 'severity': 'minor', 'confidence': 'CONFIRMED', 'path': item['path'],
                 'line': item['line'], 'claim': f'{item["gate"]}: {item["reason"]}',
                 'evidence': f'{item["path"]}:{item["line"]}: {item["excerpt"]}',
                 'refute': f'The line does not break the house rule {item["rule"]}.'}
                for n, item in enumerate(gates, 1)]
    return {'status': 'DONE_WITH_CONCERNS' if findings or nominations else 'DONE',
            'notes': f'The plan step ran review_lint.py against the merge base {merge_base}.',
            'findings': findings, 'nominations': nominations}


def estimate(lane):
    """The estimated tokens of a lane: 0 for a lane with no agent, None when it does not run or when one of its agents
    has no estimate."""
    agents = [pick['agent'] for pick in lane['reviewers']] if 'reviewers' in lane else [lane.get('agent', '')]
    if not lane['runs'] or not all(agent is None or agent in ESTIMATE for agent in agents):
        return None
    return sum(ESTIMATE[agent] for agent in agents if agent)


def status_entries(root):
    """(the porcelain entries of the worktree, the errors of git). Names keep their bytes, as os.fsdecode gives
    them. LC_ALL=C, because untracked_files looks for the text of a warning."""
    result = subprocess.run(['git', '-C', str(root), 'status', '--porcelain=v1', '-z', '--untracked-files=all',
                             '--no-renames'], capture_output=True, env={**os.environ, 'LC_ALL': 'C'})
    errors = (result.stderr or b'').decode(errors='replace').strip()
    if result.returncode:
        raise Failure(f'git status: {errors}')
    return sorted(e for e in os.fsdecode(result.stdout).split('\0') if e), errors


def untracked_names(entries):
    """The untracked files of ENTRIES that git does not ignore. A name that ends with / is a nested repository."""
    return [entry[3:] for entry in entries if entry.startswith('?? ')]


def shown(name):
    """NAME as one bash word on one line, which gives the same bytes back."""
    if name.isprintable():
        return shlex.quote(name)
    plain = lambda byte: 32 <= byte < 127 and byte not in b"'\\"
    return "$'" + ''.join(chr(b) if plain(b) else f'\\x{b:02x}' for b in os.fsencode(name)) + "'"


def refuse_untracked(root, names):
    """The failure of a plan that would leave the untracked NAMES out of each lane."""
    files = [name for name in names if not name.endswith('/')]
    nested = [name for name in names if name.endswith('/')]
    lines = ['these untracked files are in no lane, so the plan stopped:', *(f'  {shown(n)}' for n in files)]
    if files:
        command = ['git', '-C', shown(str(root)), '--literal-pathspecs', 'add', '-N', '--', *map(shown, files)]
        lines += ['Add them to the review:', '  ' + ' '.join(command)]
    if nested:
        lines += ['These are nested repositories. git add would record only their commit, so review each one in its '
                  'own repository:', *(f'  {shown(n)}' for n in nested)]
    lines += ['Or plan without them: pass --without-untracked. The report then lists them as not reviewed.']
    return Failure('\n'.join(lines))


def worktree_state(root, *, strict=False):
    """HEAD, the porcelain status, and content hashes of the diff and of each untracked file."""
    head = git(root, 'rev-parse', 'HEAD').strip()
    # status_entries uses --no-renames: a rename has a second path that can itself start with the untracked marker.
    entries = status_entries(root)[0]
    def diff_hash(*args):
        return hashlib.sha256(git(root, 'diff', *args, '--binary', '--no-ext-diff', '--no-textconv',
                                  binary=True)).hexdigest()

    # A combined HEAD diff cannot see an index change behind unchanged worktree bytes.
    diff = {'staged': diff_hash('--cached', 'HEAD'), 'diff': diff_hash()} if strict else {'diff': diff_hash('HEAD')}
    untracked = {}
    for entry in entries:
        if entry.startswith('?? '):
            path = Path(root) / entry[3:]
            try:
                if strict and path.is_symlink():
                    untracked[entry[3:]] = hashlib.sha256(os.readlink(os.fsencode(path))).hexdigest()
                elif path.is_file():
                    untracked[entry[3:]] = hashlib.sha256(path.read_bytes()).hexdigest()
                elif strict and not path.is_dir():
                    raise Failure(f'cannot read untracked file {path}')
                else:
                    untracked[entry[3:]] = ''
            except OSError as error:
                if strict:
                    raise Failure(f'cannot read untracked file {path}: {error}') from None
                untracked[entry[3:]] = f'unreadable: {type(error).__name__}'
    return {'head': head, 'entries': entries, **diff, 'untracked': untracked}


def worktree_changes(before, after):
    changes = []
    if before['head'] != after['head']:
        changes.append(f'HEAD moved from {before["head"][:12]} to {after["head"][:12]}')
    changes += [f'status {entry}' for entry in sorted(set(before['entries']) ^ set(after['entries']))]
    changes += [f'untracked {path} changed' for path in sorted(set(before['untracked']) & set(after['untracked']))
                if before['untracked'][path] != after['untracked'][path]]
    if not changes and (before['diff'] != after['diff'] or before.get('staged') != after.get('staged')):
        changes.append('tracked file content changed')
    return changes


def branch_dir(state, repo, branch):
    """The report directory, which must stay under STATE/suite-reviews whatever the origin or branch says."""
    reviews = Path(state) / 'suite-reviews'
    name = quote(branch, safe='')
    directory = reviews / repo / name
    if name in ('', '.', '..') or not directory.resolve().is_relative_to(reviews.resolve()):
        raise Failure(f'report directory for {repo} {branch} would leave {reviews}')
    return directory


def plan(root, base, state, forced=False, no_judge=False, second_reader=False, judge=None, now=None,
         without_untracked=False):
    """(the plan, the state of the worktree, the report of the lint lane or None when its agent writes it)."""
    root = Path(git(root, 'rev-parse', '--show-toplevel').strip())
    entries, warnings = status_entries(root)
    # git exits 0 when it cannot open a directory, and then no list can name the files in it.
    if 'could not open directory' in warnings:
        raise Failure(f'git cannot list each untracked file:\n{warnings}')
    untracked = untracked_names(entries)
    if untracked and not without_untracked:
        raise refuse_untracked(root, untracked)
    mode = detect_mode(root)
    origin = subprocess.run(['git', '-C', str(root), 'remote', 'get-url', 'origin'], capture_output=True, text=True)
    repo = repo_id(origin.stdout) if origin.returncode == 0 else 'local/' + hashlib.sha256(str(root).encode()).hexdigest()[:12]
    branch = git(root, 'rev-parse', '--abbrev-ref', 'HEAD').strip()
    files = changed_files(root, base)
    changed = changed_lines(git(root, '-c', 'core.quotePath=false', 'diff', '--merge-base', base, '--unified=0',
                                '--no-color', '--no-ext-diff', '--no-textconv', '--text', '--no-renames', '--submodule=short',
                                '--ignore-submodules=dirty',
                                '--src-prefix=a/', '--dst-prefix=b/'))
    files = settle_moves(mark_records(root, git(root, 'merge-base', base, 'HEAD').strip(), classify(root, files, changed)),
                         changed)
    for f in files:
        if binary(root, f['path'], changed.get(f['path'], [])):
            changed[f['path']], f['binary'] = [], True
    code = first(files, 'code') or next((f['path'] for f in files if NON_DOCS & set(f['classes'])), None)
    picks, lines, small = quality_picks(files, changed)
    security, security_reason = security_decision(files, changed, forced, no_judge, judge)
    lint = lint_report(root, git(root, 'merge-base', base, 'HEAD').strip())
    score = bool(lint['nominations']) and not no_judge and judge_command(judge)[0] is not None
    lanes = [
        {'lane': 'lint', 'runs': True, 'reason': 'always', 'agent': 'review-lint' if score else None},
        {'lane': 'scope', 'runs': True, 'reason': f'source of intent from the {mode} mode', 'agent': 'review-scope'},
        {'lane': 'impact', 'runs': bool(code), 'reason': f'changed: {code}' if code else 'no code changed',
         'agent': 'review-impact'},
        {'lane': 'quality', 'runs': bool(picks),
         'reason': '; '.join(dict.fromkeys(p['reason'] for p in picks)) or 'no code or test changed',
         'small': small, 'lines': lines,
         'reviewers': picks, 'codex': f'codex review --base {base}'},
        {'lane': 'security', 'runs': security, 'reason': security_reason, 'agent': 'fable-security-reviewer'},
        {'lane': 'second-reader', 'runs': second_reader,
         'reason': ('asked (--second-reader)' + ('; reads commits only, not the uncommitted changes' if entries else '')
                    if second_reader else 'not asked')},
    ]
    for lane in lanes:
        lane['estimate_tokens'] = estimate(lane)
    stamp = (now or datetime.now(timezone.utc)).strftime('%Y%m%dT%H%M%SZ')
    run = branch_dir(state, repo, branch) / 'runs' / stamp
    result = {'mode': mode, 'repo': repo, 'branch': branch, 'base': base, 'head': git(root, 'rev-parse', 'HEAD').strip(),
              'root': str(root), 'run': str(run), 'stamp': stamp, 'files': files, 'lanes': lanes}
    if untracked:
        result['not_reviewed'] = [shown(name) for name in untracked]
    worktree = worktree_state(root)
    if untracked_names(worktree['entries']) != untracked:
        raise Failure('the untracked files changed during the plan; run it again')
    return result, worktree, None if score else lint


def gate_check(gate_script, path, agent=None):
    argv = [sys.executable, str(gate_script), 'check', str(path), '--json']
    if agent:
        argv += ['--agent', agent]
    result = subprocess.run(argv, capture_output=True, text=True)
    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError:
        return {'ok': False, 'defects': [f'evidence gate failed: {(result.stderr or result.stdout).strip()}'],
                'report': None}


def quote_matches(root, finding):
    """The quote appears in the finding's file inside the repository and covers at least one whole
    line of it, so a fragment such as `x` or `return None` cannot keep a claim CONFIRMED."""
    text = finding.get('quote')
    if not isinstance(text, str) or not text.strip():
        return False
    root = Path(root).resolve()
    path = (root / str(finding.get('path', ''))).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        return False
    try:
        content = path.read_text(errors='replace')
    except OSError:
        return False
    squash = lambda s: ' '.join(s.split())
    quote = squash(text)
    return quote in squash(content) and any(
        len(line.strip()) >= 8 and squash(line) in quote for line in content.splitlines())


def merge_lane(lane, run, root, gate_script):
    raw = run / f'{lane["lane"]}.txt'
    entry = {'lane': lane['lane'], 'reason': lane['reason'], 'raw': str(raw), 'notes': []}
    if not raw.is_file():
        return dict(entry, status='BLOCKED', defects=['no output from the lane']), []
    checked = gate_check(gate_script, raw, LANE_AGENT.get(lane['lane']))
    report = checked.get('report') or {}
    defects = list(checked.get('defects') or [])
    prefix = LANE_PREFIX[lane['lane']]
    findings = report.get('findings') if isinstance(report.get('findings'), list) else []
    if lane['lane'] not in LANE_AGENT:
        # The gate already checks the prefix of a suite agent's lane.
        defects += [f'{f.get("id")}: id must be {prefix}-<n>' for f in findings
                    if isinstance(f, dict) and not re.fullmatch(rf'{prefix}-\d+', str(f.get('id')))]
    if defects:
        return dict(entry, status='BLOCKED', defects=defects), []
    kept = []
    for finding in findings:
        finding = dict(finding, lane=lane['lane'])
        if lane['lane'] in ('quality', 'security') and finding['confidence'] == 'CONFIRMED' \
                and not quote_matches(root, finding):
            finding['confidence'] = 'PLAUSIBLE'
            entry['notes'].append(f'{finding["id"]}: PLAUSIBLE, no quote that matches {finding["path"]}')
        kept.append(finding)
    notes = report.get('notes')
    entry['notes'][:0] = [notes] if isinstance(notes, str) and notes else list(notes or []) if isinstance(notes, list) else []
    for key in ('source', 'coverage_limits', 'nominations'):
        if report.get(key):
            entry[key] = report[key]
    status = report['status']
    if status == 'DONE' and kept:
        status = 'DONE_WITH_CONCERNS'
    return dict(entry, status=status, defects=[]), kept


def recorded_tokens(run):
    """{lane: tokens} from tokens.json of the run. A value or a file that cannot be used is named on stderr."""
    path = run / 'tokens.json'
    if not path.exists():
        return {}
    try:
        recorded = json.loads(path.read_text())
        if not isinstance(recorded, dict):
            raise ValueError('no JSON object')
    except (OSError, ValueError, RecursionError) as error:
        print(f'suite-review: tokens.json is not used: {error}', file=sys.stderr)
        return {}
    usable = {lane: value for lane, value in recorded.items() if lane in LANES and type(value) is int and value >= 0}
    bad = sorted(set(recorded) - set(usable))
    if bad:
        print(f'suite-review: tokens.json holds no lane with a whole number for: {", ".join(bad)}', file=sys.stderr)
    return usable


def merge(run, gate_script=GATE):
    run = Path(run)
    try:
        planned = json.loads((run / 'plan.json').read_text())
        before = json.loads((run / 'worktree.json').read_text())
        root, planned_lanes = Path(planned['root']), list(planned['lanes'])
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise Failure(f'cannot read the plan in {run}: {error}')
    lanes, findings = [], []
    tokens = recorded_tokens(run)
    for lane in planned_lanes:
        if lane['runs']:
            entry, kept = merge_lane(lane, run, root, gate_script)
            # A plan with `agent: null` names a lane that the script did itself.
            entry['tokens'] = 0 if lane.get('agent', '') is None else tokens.get(lane['lane'])
            lanes.append(entry)
            findings += kept
    findings.sort(key=lambda f: (SEVERITY_ORDER.index(f['severity']), LANES.index(f['lane']),
                                 int(re.sub(r'\D', '', f['id']) or 0)))
    # A name that is not UTF-8 cannot be written to the report as it is.
    changes = [c.encode(errors='backslashreplace').decode() for c in worktree_changes(before, worktree_state(root))]
    statuses = [entry['status'] for entry in lanes] + (['BLOCKED'] if changes else [])
    not_reviewed = planned.get('not_reviewed', [])
    if not_reviewed:
        statuses.append('DONE_WITH_CONCERNS')
    overall = max(statuses, key=STATUS_ORDER.index) if statuses else 'DONE'
    report = {'repo': planned['repo'], 'branch': planned['branch'], 'base': planned['base'], 'head': planned['head'],
              'mode': planned['mode'], 'stamp': planned['stamp'], 'status': overall, 'lanes': lanes,
              'skipped': [{'lane': l['lane'], 'reason': l['reason']} for l in planned['lanes'] if not l['runs']],
              'worktree_changes': changes, 'findings': findings}
    if not_reviewed:
        report['not_reviewed'] = not_reviewed
    directory = run.parent.parent
    directory.mkdir(parents=True, exist_ok=True)
    json_path, md_path = directory / f'{planned["stamp"]}.json', directory / f'{planned["stamp"]}.md'
    json_path.write_text(json.dumps(report, indent=2) + '\n')
    md_path.write_text(render(report))
    return {'status': overall, 'json': str(json_path), 'md': str(md_path)}


def home_relative(path):
    text = str(path)
    home = str(Path.home())
    return '~' + text[len(home):] if text.startswith(home + '/') else text


def render(report):
    lines = [f'# Suite review: {report["repo"]} `{report["branch"]}`', '',
             f'Base `{report["base"]}`, head `{report["head"][:12]}`, mode {report["mode"]}. '
             f'Overall: **{report["status"]}**.', '']
    if report.get('not_reviewed'):
        # An indented block takes each name as it is, with its backticks and other marks.
        lines += ['## Not reviewed', '', 'These untracked files were in no lane:', '',
                  *(f'    {name}' for name in report['not_reviewed']), '']
    lines += ['| Lane | Status | Why it ran | Tokens |', '|---|---|---|---|']
    lines += [f'| {l["lane"]} | {l["status"]} | {l["reason"]} | '
              f'{"not reported" if l["tokens"] is None else format(l["tokens"], ",")} |' for l in report['lanes']]
    lines += [f'| {s["lane"]} | not run | {s["reason"]} | |' for s in report['skipped']]
    if report['worktree_changes']:
        lines += ['', '## The worktree changed during the review', '']
        lines += [f'- {change}' for change in report['worktree_changes']]
    blocked = [l for l in report['lanes'] if l['status'] == 'BLOCKED']
    if blocked:
        lines += ['', '## Blocked lanes', '']
        lines += [f'- {l["lane"]}: {"; ".join(l["defects"] or l["notes"][:1]) or "the lane reported BLOCKED"} '
                  f'(raw output: {home_relative(l["raw"])})' for l in blocked]
    notes = [(l['lane'], note) for l in report['lanes'] for note in l['notes']]
    if notes:
        lines += ['', '## Notes', '']
        lines += [f'- {lane}: {note}' for lane, note in notes]
    for lane in report['lanes']:
        if lane.get('source'):
            lines += ['', f'Source of intent ({lane["lane"]}): {lane["source"]}']
    limits = [(l['lane'], item) for l in report['lanes'] for item in l.get('coverage_limits', [])]
    if limits:
        lines += ['', '## Coverage limits', '', 'Files the impact graph did not cover, and the search used instead.', '']
        lines += [f'- `{item.get("path")}`: {item.get("reason")} (search: {item.get("search")})' for _, item in limits]
    nominations = [item for l in report['lanes'] for item in l.get('nominations', [])]
    if nominations:
        lines += ['', '## Lint nominations', '', 'These carry no verdict.', '']
        lines += [f'- `{n.get("path")}:{n.get("line")}` {n.get("gate")}: {n.get("reason")}'
                  + (f' (judge {n["judge_score"]})' if n.get('judge_score') is not None else '') for n in nominations]
    lines += ['', '## Findings', '']
    if not report['findings']:
        lines.append('No findings.')
    for f in report['findings']:
        where = f'{f["path"]}:{f["line"]}' if f.get('line') is not None else f['path']
        lines += [f'### {f["id"]} ({f["severity"]}, {f["confidence"]}) `{where}`', '', f['claim'], '',
                  f'- Evidence: {f["evidence"]}', f'- Refute: {f["refute"]}']
        if f.get('fix'):
            lines.append(f'- Fix: {f["fix"]}')
        lines.append('')
    return '\n'.join(lines).rstrip() + '\n'


def first_line(text):
    return (text or '').strip().splitlines()[0] if (text or '').strip() else 'no message'


def gh_call(argv, run, env=None):
    try:
        return run(['gh', *argv], capture_output=True, text=True, env=env)
    except OSError as error:
        raise Failure(f'gh cannot run: {error}') from None


def post(report_md, pr, repo=None, as_active=False, run=subprocess.run):
    if not Path(report_md).is_file():
        raise Failure(f'no report at {report_md}')
    where = ['--repo', repo] if repo else []

    def gh(argv, env=None):
        return gh_call(argv, run, env)

    env = dict(os.environ)
    account = env.get(ACCOUNT_VARIABLE)
    if not as_active:
        if not account:
            raise Failure(f'no agent account is set in {ACCOUNT_VARIABLE}; post with --as-active only after the '
                          'operator agrees', NO_ACCESS)
        token = gh(['auth', 'token', '--user', account])
        if token.returncode or not token.stdout.strip():
            raise Failure(f'gh has no token for {account} ({first_line(token.stderr)}); post with --as-active '
                          'only after the operator agrees', NO_ACCESS, gh=True)
        env['GH_TOKEN'] = token.stdout.strip()
    result = gh(['pr', 'comment', str(pr), '--body-file', str(report_md), *where], env)
    if result.returncode:
        error = (result.stderr or result.stdout).strip()
        if not as_active and re.search(r'404|Could not resolve to a (Repository|PullRequest)|Not Found', error):
            # A 404 blames the agent account only when the active account can see the pull request.
            if gh(['pr', 'view', str(pr), *where, '--json', 'number']).returncode:
                raise Failure(f'pull request {pr} not found with the active account either: {first_line(error)}',
                              gh=True)
            raise Failure(f'{account} cannot reach the pull request (404); post with --as-active only after '
                          'the operator agrees', NO_ACCESS)
        raise Failure(f'gh pr comment failed: {first_line(error)}', gh=True)
    return result.stdout.strip()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--state-dir', default=str(STATE), help='where runs and reports go (default %(default)s)')
    commands = parser.add_subparsers(dest='command', required=True)
    plan_parser = commands.add_parser('plan', help='print the lane plan as JSON and record the worktree',
                                      description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    plan_parser.add_argument('--base', required=True, help='the ref the branch is reviewed against')
    plan_parser.add_argument('--security', action='store_true', help='run the security lane whatever the classes say')
    plan_parser.add_argument('--no-judge', action='store_true',
                             help='never send the diff to the judge; unclassified diffs fire')
    plan_parser.add_argument('--second-reader', action='store_true', help='add the second-reader lane')
    plan_parser.add_argument('--without-untracked', action='store_true',
                             help='plan although untracked files are in no lane; the report names them')
    plan_parser.add_argument('--json', action='store_true', help='print JSON (the default output)')
    plan_parser.add_argument('--judge', help=argparse.SUPPRESS)
    merge_parser = commands.add_parser('merge', help='merge the lane reports of a run')
    merge_parser.add_argument('run', help='the run directory that plan printed')
    merge_parser.add_argument('--gate-script', default=str(GATE), help=argparse.SUPPRESS)
    post_parser = commands.add_parser('post', help='post a Markdown report as one PR comment from the agent account')
    post_parser.add_argument('report', help='the .md report that merge wrote')
    post_parser.add_argument('--pr', required=True)
    post_parser.add_argument('--repo', help='OWNER/REPO (default: the current repository)')
    post_parser.add_argument('--as-active', action='store_true', help='post as the active gh account instead')
    args = parser.parse_args(argv)
    try:
        if args.command == 'plan':
            result, worktree, lint = plan('.', args.base, args.state_dir, args.security, args.no_judge, args.second_reader,
                                          args.judge, without_untracked=args.without_untracked)
            run = Path(result['run'])
            run.mkdir(parents=True, exist_ok=True)
            (run / 'plan.json').write_text(json.dumps(result, indent=2) + '\n')
            (run / 'worktree.json').write_text(json.dumps(worktree) + '\n')
            if lint:
                (run / 'lint.txt').write_text(json.dumps(lint, indent=2) + '\n')
            print(json.dumps(result, indent=2))
        elif args.command == 'merge':
            print(json.dumps(merge(args.run, args.gate_script), indent=2))
        else:
            print(post(args.report, args.pr, args.repo, args.as_active))
    except Failure as error:
        print(f'suite-review: {error}', file=sys.stderr)
        if error.gh:
            try:
                status = subprocess.run(['gh', 'auth', 'status'], capture_output=True, text=True) if shutil.which('gh') else None
                text = (status.stdout + status.stderr).strip() if status else 'gh is not installed'
            except OSError as status_error:
                text = f'gh auth status cannot run: {status_error}'
            print(text, file=sys.stderr)
        return error.code
    return 0


if __name__ == '__main__':
    sys.exit(main())
