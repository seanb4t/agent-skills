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
                          JSON line that offers the setup skill. Prints nothing elsewhere, on any
                          error, and with OPENSPEC_REVIEW_HINT=off. Always exits 0.
"""

from __future__ import annotations

import argparse
import filecmp
import json
import os
from pathlib import Path
import shutil
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from openspec_review_lib import SCHEMA_NAME, config_schema, find_root  # noqa: E402

PLUGIN_SCHEMA = Path(__file__).resolve().parents[3] / 'schemas' / SCHEMA_NAME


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


def hint(harness: str) -> int:
    try:
        raw = sys.stdin.read() if not sys.stdin.isatty() else ''
        event = json.loads(raw) if raw.strip() else {}
        line = hint_line(event if isinstance(event, dict) else {}, harness, dict(os.environ))
    except Exception:  # the hook must never fail a session start
        return 0
    if line:
        print(json.dumps({'systemMessage': line,
                          'hookSpecificOutput': {'hookEventName': 'SessionStart', 'additionalContext': line}}))
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('install-schema')
    hint_parser = commands.add_parser('hint')
    hint_parser.add_argument('--harness', choices=('claude', 'codex'), required=True)
    args = parser.parse_args(argv)
    if args.command == 'install-schema':
        try:
            print(install_schema(data_home()))
        except OSError as error:
            print(f'install-schema: {error}', file=sys.stderr)
            return 1
        return 0
    return hint(args.harness)


if __name__ == '__main__':
    sys.exit(main())
