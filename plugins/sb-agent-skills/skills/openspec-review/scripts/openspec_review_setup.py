#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# ///
"""The per-machine and per-session side of the OpenSpec review step.

Commands:
  install-schema          copy the plugin's spec-driven-reviewed schema into the OpenSpec user schema
                          directory ($XDG_DATA_HOME or ~/.local/share, then openspec/schemas/). A copy
                          that differs from the plugin's schema is replaced, and a link is replaced by
                          a copy. A run on an equal copy changes nothing. Exit 0 in each case.
  hint --harness claude|codex
                          SessionStart hook. Reads the hook input on stdin. In a repository whose
                          openspec/config.yaml names a schema other than spec-driven-reviewed, prints one
                          JSON line that offers the setup skill. In a repository on spec-driven-reviewed
                          with an outdated setup, a new session gets one line with the outdated parts and
                          the instruction to ask the operator. Prints nothing elsewhere, on any error, and
                          with OPENSPEC_REVIEW_HINT=off. Writes no file and always exits 0.
  status [--session ID]   print one line for each outdated part of the setup of this repository: the files that
                          OpenSpec generated before 2.3.0, the user copy of the schema, the two lifecycle
                          actions, and the skill names from before the move out of the plugin sb. OpenSpec 2.1.0
                          and later write no version into the files, so for a file with no readable version the
                          installed `openspec` decides: its version and `openspec update --dry-run --json`, offline
                          and within 5 seconds. Only an `openspec` in an absolute PATH entry outside the repository
                          runs. With no answer, the file counts as outdated, and the line says why. Prints nothing
                          when each part is up to date, when the operator declined in the session ID, and with
                          OPENSPEC_REVIEW_HINT=off. Exit 0 in each case.
  rename-skills           replace the guidance entries that an older setup wrote in the openspec/config.yaml of
                          this repository by the current ones, and then each name of a skill that moved. Prints
                          one line for each old entry, and one line with the old names. A run on a file with no
                          old name and no old entry changes nothing. Exit 1 with no change when the file is
                          missing, is a link out of the repository, or cannot be read or written.
  decline --session ID    record that the operator declined the update in this session, and delete the records
                          older than 30 days. Exit 1 when the record cannot be written, 2 for a wrong ID.
"""

from __future__ import annotations

import argparse
import filecmp
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from openspec_review_lib import SCHEMA_NAME, SUITE_REVIEW, config_schema, find_root, load_module  # noqa: E402

PLUGIN = Path(__file__).resolve().parents[3]
PLUGIN_SCHEMA = PLUGIN / 'schemas' / SCHEMA_NAME
NEEDED = (2, 3, 0)  # the first OpenSpec whose propose command handles the create actions
GENERATED_BY = re.compile(r'''^\s*generatedBy:\s*["']?(\d{1,6})\.(\d{1,6})\.(\d{1,6})(?!\d)''', re.M)
CLI_VERSION = re.compile(r'(\d{1,6})\.(\d{1,6})\.(\d{1,6})(?!\d)')
OPENSPEC_SECONDS = 5.0  # for both calls together, so the hook keeps half of its timeout of 10 seconds
# Telemetry, the update check of OpenSpec, and the install of a missing tool by a mise shim each use the network.
OFFLINE = {'OPENSPEC_TELEMETRY': '0', 'DO_NOT_TRACK': '1', 'OPENSPEC_NO_UPDATE_CHECK': '1', 'MISE_NOT_FOUND_AUTO_INSTALL': '0'}
ACTIONS = ('explore-before-create', 'explore-adopt')
# The skills that moved from the plugin sb to this plugin. The plugin sb still owns other skills, so the prefix alone is no
# old name.
MOVED = ('evidence-contract', 'fable-security-review', 'grepping', 'handoff', 'house-rules', 'openspec-review',
         'openspec-review-setup', 'pickup', 'pr-triage', 'pr-watch', 'review-lint', 'second-opinion', 'suite-review', 'terraform',
         'wrap')
OLD_NAME = re.compile(rf'([/$])sb:({"|".join(MOVED)})(?![\w-])')
# (what the entry is for, an entry that an older setup wrote, the entry of step 3 of the setup skill). The first version of
# the setup in this plugin wrote the first entry with the new name of the skill.
ENTRIES = (
    ('the implementation review',
     'Before the final task group, run {skill} <change> implementation and treat changes-requested as a blocker',
     'After the last task outside the post-merge group, and before the change merges, run /sb-agent-skills:openspec-review '
     '<change> implementation and treat changes-requested as a blocker'),
    ('the archive',
     "Archive only with an implementation-phase review.md whose verdict is not changes-requested; the sb plugin's gate refuses "
     'otherwise',
     'Archive only with an implementation-phase review.md whose verdict is not changes-requested; the gate of the plugin refuses '
     'otherwise'),
)
SESSION = re.compile(r'[A-Za-z0-9_-]{1,200}')
DECLINE_DAYS = 30


def data_home(env: dict | None = None) -> Path:
    env = os.environ if env is None else env
    base = env.get('XDG_DATA_HOME')
    return Path(base) if base else Path.home() / '.local' / 'share'


def same_tree(one: Path, other: Path) -> bool:
    """Both directories hold the same files with the same bytes, at each depth."""
    compared = filecmp.dircmp(one, other, ignore=[])
    if compared.left_only or compared.right_only or compared.funny_files:
        return False
    _, differ, errors = filecmp.cmpfiles(one, other, compared.common_files, shallow=False)
    return not differ and not errors and all(same_tree(one / name, other / name) for name in compared.common_dirs)


def install_schema(home: Path, source: Path = PLUGIN_SCHEMA) -> str:
    """Make the user schema directory hold a copy of SOURCE. A new copy is complete before it takes the place of
    an old copy or a link, so a failed run leaves the old state."""
    target = home / 'openspec' / 'schemas' / SCHEMA_NAME
    if not (source / 'schema.yaml').is_file():
        raise FileNotFoundError(f'plugin schema not found at {source}')
    link = target.is_symlink()
    if not link and target.exists():
        if not (target / 'schema.yaml').is_file():
            raise FileNotFoundError(f'{target} exists without schema.yaml; remove it and run again')
        if same_tree(source, target):
            return f'present: {target}'
    replaced = link or target.exists()
    target.parent.mkdir(parents=True, exist_ok=True)
    fresh = target.with_name(f'.{SCHEMA_NAME}.new')
    old = target.with_name(f'.{SCHEMA_NAME}.old')
    for leftover in (fresh, old):
        if leftover.is_symlink() or leftover.is_file():
            leftover.unlink()
        elif leftover.exists():
            shutil.rmtree(leftover)
    shutil.copytree(source, fresh)
    if link:
        target.unlink()
    elif replaced:
        target.rename(old)
    fresh.rename(target)
    if old.exists():
        shutil.rmtree(old)
    return f'{"replaced" if replaced else "installed"}: {target}'


def find_openspec(root: Path, env: dict) -> tuple[str | None, str]:
    """The path of the `openspec` that the check may run, or None, and the PATH for its call. Only absolute entries of the
    PATH outside the repository count, because a relative entry resolves in the working directory, which is ROOT. The
    repository is the nearest directory above ROOT that holds `.git`, so a ROOT in a subdirectory protects the whole
    repository. The first `openspec` found decides: if it is in the repository, the check runs none."""
    resolved = root.resolve()
    inside = next((path for path in (resolved, *resolved.parents) if (path / '.git').exists()), resolved)
    entries = [entry for entry in env.get('PATH', '').split(os.pathsep)
               if entry and os.path.isabs(entry) and not Path(entry).resolve().is_relative_to(inside)]
    for entry in env.get('PATH', '').split(os.pathsep):
        candidate = Path(entry) / 'openspec'
        if not (entry and os.path.isabs(entry) and candidate.is_file() and os.access(candidate, os.X_OK)):
            continue
        if entry not in entries or candidate.resolve().is_relative_to(inside):
            return None, os.pathsep.join(entries)
        return str(candidate), os.pathsep.join(entries)
    return None, os.pathsep.join(entries)


def openspec_answer(root: Path, env: dict) -> tuple[str, int | tuple[int, int, int] | str]:
    """What the installed `openspec` says about the files of ROOT: ('old', its version) when it is older than NEEDED,
    ('changes', n) with the number of files that `openspec update` changes, or ('none', a reason from a fixed set). Each
    call runs offline in its own process group, and both together stop after OPENSPEC_SECONDS. Only integers and the fixed
    reasons leave this function, because the command can be one that the repository controls."""
    command, path = find_openspec(root, env)
    if command is None:
        return 'none', 'openspec was not found outside the repository'
    deadline = time.monotonic() + OPENSPEC_SECONDS

    def call(*args: str) -> tuple[str | None, str]:
        left = deadline - time.monotonic()
        if left <= 0:
            return None, f'openspec did not answer in {OPENSPEC_SECONDS:g} seconds'
        try:
            process = subprocess.Popen([command, *args], cwd=root, env={**env, 'PATH': path, **OFFLINE}, stdin=subprocess.DEVNULL,
                                       stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, errors='replace',
                                       start_new_session=True)
        except (OSError, ValueError):
            return None, 'openspec could not start'
        try:
            out, _ = process.communicate(timeout=left)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except (AttributeError, OSError):
                process.kill()
            process.wait()
            return None, f'openspec did not answer in {OPENSPEC_SECONDS:g} seconds'
        return (out, '') if process.returncode == 0 else (None, 'openspec failed')

    unreadable = 'none', 'openspec printed an answer that the check cannot read'
    out, reason = call('--version')
    if out is None:
        return 'none', reason
    if (found := CLI_VERSION.match(out.strip())) is None:
        return unreadable
    if (version := tuple(map(int, found.groups()))) < NEEDED:
        return 'old', version
    out, reason = call('update', '--dry-run', '--json')
    if out is None:
        return 'none', reason
    try:
        plan = json.loads(out)
    except (ValueError, RecursionError):
        return unreadable
    if not isinstance(plan, dict) or not isinstance(plan.get('changes'), list) or not isinstance(plan.get('failures'), list):
        return unreadable
    if plan['failures']:
        return 'none', 'openspec update reports a failure'
    return 'changes', len(plan['changes'])


def old_files(root: Path, env: dict) -> list[str]:
    """What is outdated in the skills that OpenSpec generated. The text of a file never reaches the message, because the
    repository can belong to another person."""
    versions, unread = set(), []
    for base in ('.claude', '.agents'):
        skills = root / base / 'skills'
        # `iterdir` raises for a directory that cannot be read, and `glob` finds nothing in it.
        for path in sorted(home / 'SKILL.md' for home in (skills.iterdir() if skills.is_dir() else ())
                           if home.name.startswith('openspec-') and (home / 'SKILL.md').exists()):
            found = GENERATED_BY.search(path.read_text(encoding='utf-8', errors='replace').split('\n---', 1)[0])
            if found is None:
                name = path.parent.name if re.fullmatch(r'[a-z0-9-]{1,64}', path.parent.name) else 'openspec-*'
                unread.append(f'{base}/skills/{name}/SKILL.md')
            elif (version := tuple(map(int, found.groups()))) < NEEDED:
                versions.add(version)
    needed = '.'.join(map(str, NEEDED))
    parts = [f'OpenSpec {", ".join(".".join(map(str, version)) for version in sorted(versions))} generated its files, and the '
             f'exploration needs {needed}'] if versions else []
    answer = openspec_answer(root, env) if unread else None
    if answer and answer[0] == 'none':
        parts.append(f'no version can be read in {", ".join(unread)} ({answer[1]}), and the exploration needs {needed}')
    elif answer and answer[0] == 'old':
        parts.append(f'OpenSpec {".".join(map(str, answer[1]))} is installed, and the exploration needs {needed}')
    elif answer and answer[1]:
        parts.append(f'openspec update has {answer[1]} file{"s" if answer[1] != 1 else ""} to change, and the exploration '
                     f'needs {needed}')
    return parts


def has_actions(root: Path) -> bool:
    """Whether the `lifecycle` block of the configuration defines both actions and has a trigger for each."""
    text = (root / 'openspec/config.yaml').read_text(encoding='utf-8')
    block = re.search(r'^lifecycle:.*\n(?:(?:[ \t#].*)?\n)*', text + '\n', re.M)
    kept = re.sub(r'(?m)(?:^|\s)#.*$', '', block[0]) if block else ''
    return all(len(re.findall(rf'(?<![\w-]){name}(?![\w-])', kept)) >= 2 for name in ACTIONS)


def old_names(text: str) -> list[str]:
    """The skills of MOVED that TEXT names with the prefix of the plugin sb. No other part of TEXT is in the result."""
    found = {name for _, name in OLD_NAME.findall(text)}
    return [name for name in MOVED if name in found]


def whole_item(entry: str) -> re.Pattern:
    """A YAML list item that holds ENTRY and nothing else: on one or more lines, plain, in quotes or as a block text. A
    comment can follow it. In a block text, each line with the indent of the text is text, also one that starts with `#`."""
    words = r'\s+'.join(map(re.escape, entry.split())).replace("'", "''?")
    words = words.replace(re.escape('{skill}'), '/sb(?:-agent-skills)?:openspec-review')
    return re.compile(rf'''^(?P<start>(?P<pad>[ \t]*)-[ \t]+(?P<block>[>|][-+]?[ \t]*\r?\n(?P<deep>[ \t]+))?(?P<quote>["']?)){words}'''
                      r'(?P=quote)(?=(?(block)|(?:[ \t]+#.*)?)[ \t]*\r?$)(?![ \t]*\r?\n(?:[ \t]*\r?\n)*(?:(?P=pad)[ \t]+[^\s#]|(?(block)(?P=deep)[ \t]*\S|(?!))))', re.M)


def rename_skills(root: Path) -> list[str]:
    """Replace the old entries and the old names in the configuration, and return the lines that say what was replaced. The
    new text is complete before it takes the place of the old one, so a failed run leaves the old file. The repository can
    belong to another person, so the new file has a random name and never opens a file or a link that exists."""
    root = root.resolve()
    repository = next((path for path in (root, *root.parents) if (path / '.git').exists()), root)
    config = (root / 'openspec/config.yaml').resolve()
    if not config.is_relative_to(repository):
        raise OSError('openspec/config.yaml is a link to a file outside the repository')
    before = text = config.read_bytes().decode('utf-8')
    lines = []
    for purpose, old, current in ENTRIES:
        text, count = whole_item(old).subn(rf'\g<start>{current}\g<quote>', text)
        lines += [f'replaced: the old entry for {purpose}'] * count
    if names := old_names(text):
        text = OLD_NAME.sub(r'\1sb-agent-skills:\2', text)
        lines.append(f'replaced: the old name of {", ".join(names)}')
    if text != before:
        descriptor, fresh = tempfile.mkstemp(dir=config.parent, prefix=f'.{config.name}.')
        try:
            with open(descriptor, 'wb') as file:
                file.write(text.encode('utf-8'))
            shutil.copymode(config, fresh)
            os.replace(fresh, config)
        finally:
            Path(fresh).unlink(missing_ok=True)
    return lines or ['present: openspec/config.yaml has no old skill name']


def outdated(root: Path, home: Path, env: dict) -> list[str]:
    """One text for each outdated part of the setup of a repository on the reviewed schema."""
    parts = old_files(root, env)
    copy = home / 'openspec/schemas' / SCHEMA_NAME
    if not (root / 'openspec/schemas' / SCHEMA_NAME).is_dir() and not (copy.is_dir() and same_tree(PLUGIN_SCHEMA, copy)):
        parts.append(f'the user copy of the schema {SCHEMA_NAME} is not the one of the plugin')
    if not has_actions(root):
        parts.append('openspec/config.yaml has not both lifecycle actions of the exploration')
    if names := old_names((root / 'openspec/config.yaml').read_text(encoding='utf-8')):
        parts.append(f'openspec/config.yaml names skills that moved to the plugin sb-agent-skills: {", ".join(names)}')
    return parts


def state_home() -> Path:
    return load_module('suite_review', SUITE_REVIEW).STATE


def declined(state: Path, session) -> bool:
    return isinstance(session, str) and bool(SESSION.fullmatch(session)) and (state / 'openspec-setup' / session).is_file()


def setup_parts(root: Path | None, session, state: Path, env: dict) -> list[str]:
    """The outdated parts that the session can ask about."""
    if env.get('OPENSPEC_REVIEW_HINT', '').lower() == 'off' or root is None or config_schema(root) != SCHEMA_NAME:
        return []
    return [] if declined(state, session) else outdated(root, data_home(env), env)


def decline(state: Path, session: str) -> int:
    if not SESSION.fullmatch(session):
        print(f'decline: {session!r} is no session id', file=sys.stderr)
        return 2
    directory = state / 'openspec-setup'
    try:
        directory.mkdir(parents=True, exist_ok=True)
        (directory / session).write_text('')
        for path in directory.iterdir():
            if path.is_file() and path.stat().st_mtime < time.time() - DECLINE_DAYS * 86400:
                path.unlink()
    except OSError as error:
        print(f'decline: {error}', file=sys.stderr)
        return 1
    return 0


def question(event: dict, harness: str, state: Path, env: dict) -> tuple[str, str] | None:
    """(the line for the operator, the instruction for the session) when a new session starts with an outdated setup."""
    root = find_root(Path(event.get('cwd') or env.get('PWD') or os.getcwd()))
    if event.get('source') != 'startup' or root is None or not any((p / '.git').exists() for p in (root, *root.parents)):
        return None
    session = event.get('session_id')
    parts = setup_parts(root, session, state, env)
    if not parts:
        return None
    skill = f'{"$" if harness == "codex" else "/"}sb-agent-skills:openspec-review-setup'
    line = f'The OpenSpec setup of this repository is outdated: {"; ".join(parts)}. {skill} updates it.'
    if harness == 'codex':
        return line, line
    record = ''
    if isinstance(session, str) and SESSION.fullmatch(session):
        command = [str(PLUGIN / 'scripts/run-script'), str(Path(__file__).resolve()), 'decline', '--session', session]
        record = f' On "Not in this session", run `{shlex.join(command)}`, and then do the work that the operator asked for.'
    return line, (f'{line} Before any other work, ask the operator with the AskUserQuestion tool whether to update the setup. Name '
                  f'the outdated parts, and give the answers "Update now" and "Not in this session". On "Update now", run {skill}.'
                  f'{record} If this session has no AskUserQuestion tool, go on with the work.')


def hint_line(event: dict, harness: str, env: dict) -> str | None:
    if env.get('OPENSPEC_REVIEW_HINT', '').lower() == 'off':
        return None
    cwd = event.get('cwd') or env.get('PWD') or os.getcwd()
    root = find_root(Path(cwd))
    if root is None or not any((p / '.git').exists() for p in (root, *root.parents)):
        return None  # outside any git repository the hint stays silent
    schema = config_schema(root)
    if schema is None or schema == SCHEMA_NAME:
        return None
    skill = '$sb-agent-skills:openspec-review-setup' if harness == 'codex' else '/sb-agent-skills:openspec-review-setup'
    return (f'OpenSpec here uses the {schema} schema. Run {skill} to add the review step '
            f'({SCHEMA_NAME}: a gated review.md before apply and archive).')


def hint(harness: str, state: Path | None = None) -> int:
    try:
        raw = sys.stdin.read() if not sys.stdin.isatty() else ''
        event = json.loads(raw) if raw.strip() else {}
        event, env = event if isinstance(event, dict) else {}, dict(os.environ)
        line = hint_line(event, harness, env)
        said = (line, line) if line else question(event, harness, state or state_home(), env)
    except Exception:  # the hook must never fail a session start
        return 0
    if said:
        print(json.dumps({'systemMessage': said[0],
                          'hookSpecificOutput': {'hookEventName': 'SessionStart', 'additionalContext': said[1]}}))
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--state-dir', type=Path, help='where the answers of the operator are kept (default ~/.local/state/agent-suite)')
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('install-schema')
    hint_parser = commands.add_parser('hint')
    hint_parser.add_argument('--harness', choices=('claude', 'codex'), required=True)
    commands.add_parser('status').add_argument('--session')
    commands.add_parser('rename-skills')
    commands.add_parser('decline').add_argument('--session', required=True)
    args = parser.parse_args(argv)
    if args.command == 'decline':
        return decline(args.state_dir or state_home(), args.session)
    if args.command == 'status':
        try:
            for part in setup_parts(find_root(Path.cwd()), args.session, args.state_dir or state_home(), dict(os.environ)):
                print(f'outdated: {part}')
        except (OSError, ValueError) as error:
            print(f'status: {error}', file=sys.stderr)
        return 0
    if args.command == 'rename-skills':
        root = find_root(Path.cwd())
        if root is None:
            print('rename-skills: no openspec/config.yaml here', file=sys.stderr)
            return 1
        try:
            print('\n'.join(rename_skills(root)))
        except (OSError, ValueError) as error:
            print(f'rename-skills: {error}', file=sys.stderr)
            return 1
        return 0
    if args.command == 'install-schema':
        try:
            print(install_schema(data_home()))
        except OSError as error:
            print(f'install-schema: {error}', file=sys.stderr)
            return 1
        return 0
    return hint(args.harness, args.state_dir)


if __name__ == '__main__':
    sys.exit(main())
