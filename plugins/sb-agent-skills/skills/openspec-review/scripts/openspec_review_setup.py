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
                          OpenSpec generated before 2.3.0, the user copy of the schema, and the two lifecycle
                          actions. Prints nothing when each part is up to date, when the operator declined in
                          the session ID, and with OPENSPEC_REVIEW_HINT=off. Exit 0 in each case.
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
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from openspec_review_lib import SCHEMA_NAME, SUITE_REVIEW, config_schema, find_root, load_module  # noqa: E402

PLUGIN = Path(__file__).resolve().parents[3]
PLUGIN_SCHEMA = PLUGIN / 'schemas' / SCHEMA_NAME
NEEDED = (2, 3, 0)  # the first OpenSpec whose propose command handles the create actions
GENERATED_BY = re.compile(r'''^\s*generatedBy:\s*["']?(\d{1,6})\.(\d{1,6})\.(\d{1,6})(?!\d)''', re.M)
ACTIONS = ('explore-before-create', 'explore-adopt')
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


def old_files(root: Path) -> list[str]:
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
    return parts + ([f'no version can be read in {", ".join(unread)}, and the exploration needs {needed}'] if unread else [])


def has_actions(root: Path) -> bool:
    """Whether the `lifecycle` block of the configuration defines both actions and has a trigger for each."""
    text = (root / 'openspec/config.yaml').read_text(encoding='utf-8')
    block = re.search(r'^lifecycle:.*\n(?:(?:[ \t#].*)?\n)*', text + '\n', re.M)
    kept = re.sub(r'(?m)(?:^|\s)#.*$', '', block[0]) if block else ''
    return all(len(re.findall(rf'(?<![\w-]){name}(?![\w-])', kept)) >= 2 for name in ACTIONS)


def outdated(root: Path, home: Path) -> list[str]:
    """One text for each outdated part of the setup of a repository on the reviewed schema."""
    parts = old_files(root)
    copy = home / 'openspec/schemas' / SCHEMA_NAME
    if not (root / 'openspec/schemas' / SCHEMA_NAME).is_dir() and not (copy.is_dir() and same_tree(PLUGIN_SCHEMA, copy)):
        parts.append(f'the user copy of the schema {SCHEMA_NAME} is not the one of the plugin')
    if not has_actions(root):
        parts.append('openspec/config.yaml has not both lifecycle actions of the exploration')
    return parts


def state_home() -> Path:
    return load_module('suite_review', SUITE_REVIEW).STATE


def declined(state: Path, session) -> bool:
    return isinstance(session, str) and bool(SESSION.fullmatch(session)) and (state / 'openspec-setup' / session).is_file()


def setup_parts(root: Path | None, session, state: Path, env: dict) -> list[str]:
    """The outdated parts that the session can ask about."""
    if env.get('OPENSPEC_REVIEW_HINT', '').lower() == 'off' or root is None or config_schema(root) != SCHEMA_NAME:
        return []
    return [] if declined(state, session) else outdated(root, data_home(env))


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
