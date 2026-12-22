#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# ///
"""Prepare a private Codex review directory, check registrations and guard the checkout."""

import argparse
import json
from pathlib import Path
import sys
import tempfile
import tomllib

from openspec_review_lib import HERE, SUITE_REVIEW, handoff_schema, load_module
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
        raise OSError(f'cannot prepare a writable handoff directory in {directory}: {error}') from None
    return directory


def role(path):
    if not path.is_file():
        raise ValueError(f'no role file at {path}')
    return tomllib.loads(path.read_text(encoding='utf-8'))


def registrations(phase, kind):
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
    for path in agents.iterdir():
        if path.suffix != '.toml' or path.stem in required:
            continue
        try:
            name = role(path).get('name')
        except ValueError:
            continue  # A malformed TOML file cannot register another name.
        if isinstance(name, str) and name in required:
            raise ValueError(f'{name}: duplicate registration in {path} and {agents / (name + ".toml")}. Keep one and restart.')


def checkout(repo, directory, start):
    suite = load_module('suite_review', SUITE_REVIEW)
    path = directory / 'checkout.json'
    try:
        state = suite.worktree_state(repo, strict=True)
    except suite.Failure as error:
        raise ValueError(f'{repo}: {error}') from None
    if start:
        with path.open('x') as output:
            json.dump(state, output)
        return
    try:
        before = json.loads(path.read_text())
        if not isinstance(before, dict) or before.keys() != state.keys() or any(
                type(before[key]) is not type(value) for key, value in state.items()):
            raise ValueError('invalid snapshot fields')
        changes = suite.worktree_changes(before, state)
    except (TypeError, ValueError) as error:
        raise ValueError(f'invalid checkout snapshot {path}: {error}') from None
    if changes:
        raise ValueError('checkout changed: ' + ', '.join(changes))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('prepare')
    start = commands.add_parser('start')
    start.add_argument('directory', type=Path)
    commands.add_parser('compare').add_argument('directory', type=Path)
    start.add_argument('--phase', required=True, choices=('plan', 'implementation'))
    start.add_argument('--kind', required=True, choices=('pass', 'check', 'retry', 'narrow'))
    repo = Path.cwd().resolve()
    args = parser.parse_args()
    try:
        if args.command == 'prepare':
            print(prepare(repo))
            return
        if args.command == 'start':
            registrations(args.phase, args.kind)
        checkout(repo, args.directory, args.command == 'start')
    except (ValueError, OSError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
