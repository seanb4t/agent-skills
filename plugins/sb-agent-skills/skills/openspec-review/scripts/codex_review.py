#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# ///
"""Prepare a private Codex review directory, check registrations and guard the checkout."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile
import tomllib

from openspec_review_lib import HERE, SUITE_REVIEW, git_top, handoff_schema, load_module, shown
from review_merge import round_agents

ROLES = HERE.parents[2] / 'codex-agents'
READER = HERE.parents[1] / 'second-opinion' / 'scripts' / 'second_reader.py'


def prepare(repo):
    parent = Path(tempfile.gettempdir()).resolve()
    if parent.is_relative_to(repo):
        raise ValueError(f'choose a temporary directory outside the checkout: {parent}')
    directory = parent
    try:
        directory = Path(tempfile.mkdtemp(prefix='openspec-review-', dir=parent))
        with tempfile.NamedTemporaryFile(dir=directory) as probe:
            probe.write(b'probe')
    except OSError as error:
        message = f'cannot prepare a writable handoff directory in {directory}: {error}'
        if directory != parent:
            try:
                directory.rmdir()
            except OSError as cleanup:
                message += f'. Cannot remove the directory: {cleanup}'
        raise OSError(message) from None
    return directory


def role(path):
    if not path.is_file():
        raise ValueError(f'no role file at {path}')
    return tomllib.loads(path.read_text(encoding='utf-8'))


def registrations(repo, phase, kind):
    required = {f'osr-{lens}' for lens in round_agents(handoff_schema(), phase, kind)}
    if not required:
        return
    reader = load_module('second_reader', READER)
    agents = reader.codex_config().parent / 'agents'
    for name in sorted(required):
        source, target = ROLES / f'{name}.toml', agents / f'{name}.toml'
        try:
            expected, actual = role(source), role(target)
            if expected.get('name') != name or not expected.get('developer_instructions'):
                raise ValueError('invalid plugin role')
            model = actual.get('model')
            if not isinstance(model, str) or not model.strip() or actual.get('model_reasoning_effort') not in reader.EFFORTS:
                raise ValueError('invalid model or effort')
            overrides = [key for key in ('model', 'model_reasoning_effort') if actual.pop(key) != expected.pop(key)]
            if actual != expected:
                raise ValueError('registration differs from the plugin')
        except (OSError, ValueError) as error:
            raise ValueError(f'{name}: {error}. Back up local edits, copy {source} to {target} and start a new session.') from None
        if overrides:
            print(f"warning: {name} overrides {', '.join(overrides)}", file=sys.stderr)
    for directory in (agents, repo / '.codex/agents'):
        if not directory.exists():
            continue
        for path in directory.iterdir():
            if path.suffix != '.toml' or (directory == agents and path.stem in required):
                continue
            try:
                name = role(path).get('name')
            except ValueError:
                continue  # A malformed TOML file cannot register another name.
            if isinstance(name, str) and name in required:
                raise ValueError(f'{name}: duplicate registration in {path} and {agents / (name + ".toml")}. Keep one and restart.')


def baseline(data, path):
    try:
        state = json.loads(data)
    except (ValueError, RecursionError) as error:
        raise ValueError(f'invalid checkout snapshot {path}: {error}') from None
    if (not isinstance(state, dict)
            or set(state) != {'head', 'diff', 'staged', 'entries', 'untracked'}
            or not all(isinstance(state[key], str) for key in ('head', 'diff', 'staged'))
            or not re.fullmatch('[0-9a-f]{40}([0-9a-f]{24})?', state['head'])
            or not all(re.fullmatch('[0-9a-f]{64}', state[key]) for key in ('diff', 'staged'))
            or not isinstance(state['entries'], list)
            or not all(isinstance(entry, str) for entry in state['entries'])
            or not isinstance(state['untracked'], dict)
            or not all(isinstance(value, str) and re.fullmatch('([0-9a-f]{64})?', value)
                       for value in state['untracked'].values())
            or set(state['untracked']) != {e[3:] for e in state['entries'] if e.startswith('?? ')}):
        raise ValueError(f'invalid checkout snapshot: {path}')
    return state


def checkout(repo, directory, digest):
    info = directory.lstat()
    if (not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) != 0o700
            or directory.resolve().is_relative_to(repo)):
        raise ValueError(f'expected a private handoff outside the checkout: {directory}')
    suite = load_module('suite_review', SUITE_REVIEW)
    path = directory / 'checkout.json'
    try:
        state = suite.worktree_state(repo, strict=True)
    except suite.Failure as error:
        raise ValueError(f'{repo}: {error}') from None
    if digest is None:
        data = json.dumps(state).encode()
        with path.open('xb') as output:
            output.write(data)
        print(hashlib.sha256(data).hexdigest())
        return
    if not stat.S_ISREG(path.lstat().st_mode):
        raise ValueError(f'not a regular snapshot: {path}')
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f'checkout snapshot changed: {path}')
    changes = suite.worktree_changes(baseline(data, path), state)
    if changes:
        raise ValueError('checkout changed: ' + ', '.join(changes))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('prepare')
    start = commands.add_parser('start')
    start.add_argument('directory', type=Path)
    compare = commands.add_parser('compare')
    compare.add_argument('directory', type=Path)
    compare.add_argument('--digest', required=True)
    start.add_argument('--phase', required=True, choices=('plan', 'implementation'))
    start.add_argument('--kind', required=True, choices=('pass', 'check', 'retry', 'narrow'))
    args = parser.parse_args()
    try:
        repo = git_top(Path.cwd())
        if args.command == 'prepare':
            print(prepare(repo))
            return
        if args.command == 'start':
            registrations(repo, args.phase, args.kind)
        checkout(repo, args.directory, getattr(args, 'digest', None))
    except (ValueError, OSError, subprocess.TimeoutExpired) as error:
        parser.error(shown(str(error)))


if __name__ == '__main__':
    main()
