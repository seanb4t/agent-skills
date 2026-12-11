#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# ///
"""Check the added lines of a unified diff against the mechanical house rules.

Gates (exit 1 when any fires):
  narrating-comment     an added comment line carrying history, dates, references or rationale
  time-based-test       a sleep or wall-clock wait added to a test
  docs-version-literal  a version literal added to a live document under docs/
  renovate-invisible-pin  a version pin in a form Renovate cannot see
Nominations (no verdict, exit status unaffected):
  third-party-behaviour  a test that runs a third-party tool and asserts on its result
  prose-not-ste          docs prose that looks unlike the simple-english rules

Reads the diff from DIFF (or stdin), or runs `git diff BASE` with --base.
"""

import argparse
from dataclasses import dataclass, field
import json
from pathlib import Path
import re
import subprocess
import sys

RULES = {
    'narrating-comment': 'comments-say-what',
    'time-based-test': 'tests-test-our-code',
    'docs-version-literal': 'docs-carry-no-version-literals',
    'renovate-invisible-pin': 'pins-are-visible',
}

HUNK = re.compile(r'^@@ -\d+(?:,(\d+))? \+(\d+)(?:,(\d+))? @@')

# Data files never hold comments, tests or pins worth checking.
DATA_PATH = re.compile(r'(^|/)(fixtures?|testdata)/|\.(diff|patch|golden|snap|json|lock|sum)$')

HASH_COMMENT = {'.py', '.sh', '.bash', '.zsh', '.fish', '.yaml', '.yml', '.toml', '.rb', '.pl', '.r',
                '.conf', '.cfg', '.ini', '.env', '.mk', '.nix', '.ps1', '.tf', '.hcl', '.bats'}
SLASH_COMMENT = {'.go', '.js', '.jsx', '.ts', '.tsx', '.mjs', '.cjs', '.rs', '.java', '.kt', '.swift', '.c',
                 '.h', '.cc', '.cpp', '.hpp', '.cs', '.scala', '.proto', '.tf', '.hcl', '.jsonc', '.zig', '.dart'}
DASH_COMMENT = {'.lua', '.sql', '.hs'}
HASH_NAMES = {'Dockerfile', 'Makefile', 'Containerfile', 'Justfile', 'justfile', 'Brewfile'}

DIRECTIVE = re.compile(
    r'^(#!|#\s*-\*-|#\s*(noqa|type:|pragma|shellcheck|nosec|yaml-language-server|renovate:|fmt:|pylint:)'
    r'|//\s*(go:|\+build|eslint|@ts-|prettier-|nolint|#region|#endregion)|//go:|--\s*luacheck:)', re.I)

MONTHS = r'(jan(uary)?|feb(ruary)?|mar(ch)?|apr(il)?|may|june?|july?|aug(ust)?|sep(t(ember)?)?|oct(ober)?|nov(ember)?|dec(ember)?)'
NARRATION = [
    ('date', re.compile(r'\b(19|20)\d\d-[01]\d-[0-3]\d\b|\b\d{1,2}/\d{1,2}/(19|20)\d\d\b'
                        r'|\b' + MONTHS + r'\.?\s+(\d{1,2},?\s+)?(19|20)\d\d\b', re.I)),
    ('reference', re.compile(r'\bPR\s*#?\d+\b|\b(pull request|issue|ticket|bug|incident)\s*#?\d+\b'
                             r'|(?<![\w&/])#\d{2,}\b|github\.com/\S+/(pull|issues|commit)/'
                             r'|\b(INC|GH|SEV)-\d+\b', re.I)),
    ('commit', re.compile(r'\b(commit|since|in|by|from|see)\s+(?=[0-9a-f]*\d)[0-9a-f]{7,40}\b')),
    ('plan-id', re.compile(r'\b(task|phase|step|milestone)\s+\d+(\.\d+)+\b'
                           r'|\b(engram|rule|memory|record)\s+(?=[a-z0-9]*\d)[a-z0-9]{10}\b', re.I)),
    ('history', re.compile(
        r'\b(previously|used to|no longer|originally|historically|for now|at the time'
        r'|was (added|changed|removed|introduced|moved|renamed|replaced)'
        r'|we (changed|added|removed|switched|decided|moved|now)'
        r'|(added|introduced|changed|fixed|removed|moved|renamed) (in|on|after|since|to fix)'
        r'|to fix (the|a|an)|workaround for|hack(ed)? (to|for|around))\b', re.I)),
    ('review', re.compile(r'\b(per (the )?(review|reviewer|request|discussion)|as (requested|discussed|suggested|agreed)'
                          r'|address(ed|es)? (the )?(review|feedback|comments?)|review feedback)\b', re.I)),
    ('measurement', re.compile(r'\b(measured|benchmark(ed|s)?|profil(ed|ing) show(ed|s))\b'
                               r'|\b\d+(\.\d+)?\s?(x|%|ms|s)\s+(faster|slower|smaller|larger)\b', re.I)),
]

TEST_PATH = re.compile(r'(^|/)(tests?|__tests__|spec|e2e)/|(^|/)test_[^/]+\.py$|(^|/)conftest\.py$'
                       r'|_test\.(py|go)$|\.(test|spec)\.[cm]?[jt]sx?$|_spec\.rb$|\.bats$')
NOT_ZERO = r'(?!\s*0*\.?0*\s*\))'
STRING_LITERAL = re.compile(r"""'(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*"|`[^`]*`""")
SHELL_SUFFIX = {'.sh', '.bash', '.zsh', '.bats', '.fish'}
TIME_WAIT = [
    re.compile(r'\b(time|asyncio|trio|anyio)\.sleep\(' + NOT_ZERO),
    re.compile(r'(?<![\w.])(?<!def )(?<!function )sleep\(' + NOT_ZERO),
    re.compile(r'(^|[;&|"\'(]\s*|\brun\s+)sleep\s+\d'),
    re.compile(r'\btime\.(Sleep|Tick)\('),
    re.compile(r'\b(setTimeout|waitForTimeout)\('),
    re.compile(r'\b(while|for|until)\b.*\b(time\.(time|monotonic|perf_counter|Now|Since|Until)'
               r'|datetime\.(now|utcnow)|Date\.now)\('),
]

DOCS_PATH = re.compile(r'(^|/)docs/')
DATED_DOC = re.compile(r'(^|/)\d{4}-\d{2}-\d{2}-[^/]*$|(^|/)log\.md$')
VERSION = re.compile(r'(?<![\w./§-])(v?\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]*[A-Za-z][0-9A-Za-z.-]*)?|v\d+\.\d+)(?![\d.]*\.\d|\w)')

V = r'v?\d+(?:\.\d+)+'
INVISIBLE_PIN = [
    re.compile(r'\b(pip3?|uv\s+pip|pipx|uv\s+tool)\s+install\b[^#\n]*?[\w.\[\]-]+==\s*' + V),
    re.compile(r'\bgo\s+install\s+\S+@' + V),
    re.compile(r'\b(npx|bunx|uvx|pnpm\s+dlx|yarn\s+dlx)\s+(-\S+\s+)*@?[\w./-]+@' + V),
    re.compile(r'\bnpm\s+(i|install)\s+(-\S+\s+)*@?[\w./-]+@' + V),
    re.compile(r'\bcargo\s+install\b.*(--version\s+|@)' + V),
    re.compile(r'\bgem\s+install\b.*(-v|--version)\s+[\'"]?' + V),
    re.compile(r'/releases/download/' + V + r'/'),
    re.compile(r'(^|[\s{(]|export\s+|ARG\s+|ENV\s+)[A-Z][A-Z0-9_]*VERSION[A-Z0-9_]*\s*[:=]\s*[\'"]?' + V),
]
RENOVATE_ANNOTATION = re.compile(r'renovate:')

TOOLS = (r'terraform|tofu|terragrunt|kubectl|helm|kustomize|docker|podman|ansible(-playbook)?|vault|consul'
         r'|aws|gcloud|az|gh|git|npm|npx|pnpm|yarn|pip3?|uv|cargo|curl|wget|jq|yq|openssl|ssh|rsync'
         r'|op|brew|mise|systemctl|launchctl|codesign|defaults|age|sops')
TOOL_RUN = [
    re.compile(r'(subprocess\.(run|call|check_call|check_output|Popen)|os\.system|exec\.Command(Context)?'
               r'|execa|execSync|spawnSync|spawn|execFile(Sync)?)\s*\(\s*(ctx,\s*)?\[?\s*f?["\'](?P<tool>' + TOOLS + r')\b'),
    re.compile(r'^\s*run\s+(?P<tool>' + TOOLS + r')\b'),
]
ASSERTION = re.compile(r'\bassert|\bt\.(Fatal|Error)|\brequire\.|\bexpect\(|\bself\.fail\b')
RESULT = re.compile(r'returncode|exit|status|stdout|stderr|output|\bcode\b|\berr\b|\bout\b|\.Run\(')
ASSERT_WINDOW = 5

MODAL = re.compile(r'\b(should|may|might|could|would|shall|ought)\b')
PASSIVE = re.compile(r'\b(is|are|was|were|be|been|being)\s+(\w+ly\s+)?\w+ed\b')
LONG_SENTENCE = 25
LIST_ITEM = re.compile(r'^\s*([-*+]|\d+[.)])\s+')
INLINE_CODE = re.compile(r'`[^`]*`|\]\([^)]*\)|https?://\S+')


@dataclass
class Line:
    number: int
    text: str
    added: bool


@dataclass
class Hunk:
    path: str
    start: int
    lines: list = field(default_factory=list)


def parse(diff):
    """Hunks of the new side of a unified diff, skipping deleted files.

    Hunk bodies are read by the line counts in their headers, so an added line that
    starts with `++ ` or `-- ` is never taken for a file header.
    """
    hunks, path, hunk = [], None, None
    old_left = new_left = number = 0
    for raw in diff.splitlines():
        if old_left > 0 or new_left > 0:
            marker, text = raw[:1], raw[1:]
            if marker == '\\':
                continue
            if marker in ('+', ' ', ''):
                if hunk is not None:
                    hunk.lines.append(Line(number, text, marker == '+'))
                number += 1
                new_left -= 1
            if marker in ('-', ' ', ''):
                old_left -= 1
            continue
        if raw.startswith('diff --git '):
            path = None
        elif raw.startswith('+++ '):
            target = raw[4:].split('\t')[0]
            path = None if target == '/dev/null' else re.sub(r'^b/', '', target)
        elif raw.startswith('@@'):
            match = HUNK.match(raw)
            if match:
                old_left = int(match.group(1) or 1)
                number = int(match.group(2))
                new_left = int(match.group(3) or 1)
                hunk = Hunk(path, number) if path else None
                if hunk:
                    hunks.append(hunk)
    return hunks


def comment_text(path, text):
    """The comment body when the line is a whole-line comment in this file's syntax, else None."""
    name = Path(re.sub(r'\.tmpl$', '', path)).name
    suffix = Path(name).suffix.lower()
    stripped = text.strip()
    if not stripped or DIRECTIVE.match(stripped):
        return None
    known = suffix in HASH_COMMENT | SLASH_COMMENT | DASH_COMMENT or name in HASH_NAMES
    markers = []
    if suffix in HASH_COMMENT or name in HASH_NAMES or not known:
        markers.append('#')
    if suffix in SLASH_COMMENT:
        markers += ['//', '/*', '* ']
    elif not known:
        markers.append('//')
    if suffix in DASH_COMMENT:
        markers.append('--')
    for marker in markers:
        if stripped.startswith(marker) or (marker == '* ' and stripped == '*'):
            return stripped[len(marker):].strip()
    return None


def initial_state(path, start, root):
    """(in front matter, in code fence) at the line before `start`, read from the file on disk."""
    if start <= 1:
        return 'top', False
    file = Path(root) / path
    if not file.is_file():
        return 'body', False
    state, fence = 'top', False
    with file.open(errors='replace') as handle:
        for number, text in enumerate(handle, 1):
            if number >= start:
                break
            state, fence = advance(state, fence, text.rstrip('\n'), number)
    return state, fence


def advance(state, fence, text, number):
    """Track YAML front matter (only at line 1) and fenced code blocks in Markdown."""
    if state == 'top':
        return ('frontmatter' if number == 1 and text.strip() == '---' else 'body'), fence
    if state == 'frontmatter':
        return ('body' if text.strip() == '---' else 'frontmatter'), fence
    if text.lstrip().startswith(('```', '~~~')):
        return state, not fence
    return state, fence


def finding(gate, hunk, line, reason, nomination=False):
    item = {'gate': gate, 'path': hunk.path, 'line': line.number, 'excerpt': line.text.strip()[:200], 'reason': reason}
    if not nomination:
        item['rule'] = RULES[gate]
    return item


def check_comments(hunk, out):
    if DOCS_PATH.search(hunk.path) or hunk.path.endswith('.md') or DATA_PATH.search(hunk.path):
        return
    for line in hunk.lines:
        if not line.added:
            continue
        body = comment_text(hunk.path, line.text)
        if body is None:
            continue
        tells = [name for name, pattern in NARRATION if pattern.search(body)]
        if tells:
            out['gates'].append(finding('narrating-comment', hunk, line, ', '.join(tells)))


def check_time_waits(hunk, out):
    if not TEST_PATH.search(hunk.path) or DATA_PATH.search(hunk.path):
        return
    shell = Path(hunk.path).suffix in SHELL_SUFFIX
    for line in hunk.lines:
        if line.added and comment_text(hunk.path, line.text) is None:
            code = line.text if shell else STRING_LITERAL.sub("''", line.text)
            for pattern in TIME_WAIT:
                match = pattern.search(code)
                if match:
                    out['gates'].append(finding('time-based-test', hunk, line, match.group(0).strip()))
                    break


def check_doc_versions(hunk, out, root):
    if not DOCS_PATH.search(hunk.path) or DATED_DOC.search(hunk.path):
        return
    state, fence = initial_state(hunk.path, hunk.start, root)
    for line in hunk.lines:
        state, fence = advance(state, fence, line.text, line.number)
        if line.added and state == 'body':
            versions = [match.group(0) for match in VERSION.finditer(line.text)]
            if versions:
                out['gates'].append(finding('docs-version-literal', hunk, line, ', '.join(versions)))


def check_pins(hunk, out):
    if DATA_PATH.search(hunk.path) or DOCS_PATH.search(hunk.path) or hunk.path.endswith('.md'):
        return
    previous = ''
    for line in hunk.lines:
        if line.added and not RENOVATE_ANNOTATION.search(previous + line.text):
            for pattern in INVISIBLE_PIN:
                match = pattern.search(line.text)
                if match:
                    out['gates'].append(finding('renovate-invisible-pin', hunk, line, match.group(0).strip()))
                    break
        previous = line.text


def check_third_party(hunk, out):
    if not TEST_PATH.search(hunk.path) or DATA_PATH.search(hunk.path):
        return
    pending = []
    for line in hunk.lines:
        if not line.added:
            continue
        run = next((match for match in (pattern.search(line.text) for pattern in TOOL_RUN) if match), None)
        if run:
            pending.append([line, run.group('tool'), ASSERT_WINDOW + 1])
        if ASSERTION.search(line.text) and RESULT.search(line.text) and pending:
            for invocation, tool, _ in pending:
                item = finding('third-party-behaviour', hunk, invocation, 'third-party-behaviour', nomination=True)
                item['detail'] = 'runs {} and asserts on its result at line {}'.format(tool, line.number)
                out['nominations'].append(item)
            pending = []
            continue
        pending = [[invocation, tool, left - 1] for invocation, tool, left in pending if left > 1]


def prose_tells(text):
    plain = INLINE_CODE.sub('', text)
    tells = []
    if ';' in plain:
        tells.append('semicolon')
    if '—' in plain:
        tells.append('em-dash')
    tells += ['modal "{}"'.format(word) for word in MODAL.findall(plain)]
    if PASSIVE.search(plain):
        tells.append('passive "{}"'.format(PASSIVE.search(plain).group(0)))
    return tells


def check_prose(hunk, out, root):
    if not (DOCS_PATH.search(hunk.path) and hunk.path.endswith('.md')):
        return
    state, fence = initial_state(hunk.path, hunk.start, root)
    paragraph = []

    def flush():
        if paragraph:
            words, start = 0, paragraph[0]
            for line in paragraph:
                for piece in re.split(r'(?<=[.!?])\s+', INLINE_CODE.sub('code', line.text.strip())):
                    if words == 0:
                        start = line
                    words += len(piece.split())
                    if re.search(r'[.!?]$', piece):
                        if words > LONG_SENTENCE:
                            note(start, 'long sentence ({} words)'.format(words))
                        words = 0
            if words > LONG_SENTENCE:
                note(start, 'long sentence ({} words)'.format(words))
            paragraph.clear()

    notes = {}

    def note(line, tell):
        notes.setdefault(line.number, (line, []))[1].append(tell)

    for line in hunk.lines:
        before = state
        state, fence = advance(state, fence, line.text, line.number)
        stripped = line.text.strip()
        prose = (line.added and before != 'frontmatter' and state == 'body' and not fence and stripped
                 and not stripped.startswith(('#', '|', '<', '```', '~~~')))
        if not prose or LIST_ITEM.match(line.text):
            flush()
        if prose:
            paragraph.append(line)
            for tell in prose_tells(line.text):
                note(line, tell)
    flush()
    for number in sorted(notes):
        line, tells = notes[number]
        item = finding('prose-not-ste', hunk, line, 'prose-not-ste', nomination=True)
        item['detail'] = '; '.join(tells)
        out['nominations'].append(item)


def lint(diff, root='.'):
    out = {'gates': [], 'nominations': []}
    for hunk in parse(diff):
        check_comments(hunk, out)
        check_time_waits(hunk, out)
        check_doc_versions(hunk, out, root)
        check_pins(hunk, out)
        check_third_party(hunk, out)
        check_prose(hunk, out, root)
    for key in out:
        out[key].sort(key=lambda item: (item['path'], item['line'], item['gate']))
    return out


def render(report):
    lines = []
    for title in ('gates', 'nominations'):
        for item in report[title]:
            extra = item.get('detail') or item['reason']
            lines.append('{path}:{line}: {gate}: {excerpt}  ({extra})'.format(extra=extra, **item))
    return '\n'.join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('diff', nargs='?', help='unified diff file (default: stdin)')
    parser.add_argument('--base', help='run `git diff BASE` in the current repository instead of reading a diff')
    parser.add_argument('--root', default='.', help='repository root for reading changed files (default: .)')
    parser.add_argument('--json', action='store_true', help='print one JSON object with gates and nominations')
    args = parser.parse_args(argv)
    if args.base and args.diff:
        parser.error('give a diff file or --base, not both')
    if args.base:
        proc = subprocess.run(['git', 'diff', '--no-color', '--no-ext-diff', args.base],
                              capture_output=True, text=True, cwd=args.root)
        if proc.returncode != 0:
            print(proc.stderr.strip(), file=sys.stderr)
            return 2
        diff = proc.stdout
    elif args.diff and args.diff != '-':
        diff = Path(args.diff).read_text()
    else:
        diff = sys.stdin.read()
    report = lint(diff, args.root)
    if args.json:
        print(json.dumps(report, indent=2))
    elif report['gates'] or report['nominations']:
        print(render(report))
    return 1 if report['gates'] else 0


if __name__ == '__main__':
    sys.exit(main())
