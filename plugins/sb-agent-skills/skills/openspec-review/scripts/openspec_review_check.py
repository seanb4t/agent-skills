#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# ///
"""Say whether the review record of one OpenSpec change is current.

    openspec_review_check.py <change> [--repo-root <dir>]

Prints one line, `openspec review check: <change>: <text>`, with each character that is not printable as its
escape. Exit 0: the record is current, or the change's
schema (from its .openspec.yaml, else openspec/config.yaml) is not spec-driven-reviewed. Exit 1: every other
case, with the reason in the line. Exit 2: a usage error. A caller treats each exit code other than 0 as a
failure.

The rules are review_reason() of openspec_review_gate.py with `check`: the record can be of the plan phase or
of the implementation phase, its lens map holds the lenses of that phase, its verdict is not
changes-requested and equals the verdict that its tables compute, and no file under the change root differs
from its reviewed content at the current commit. The change's review.md does not count, its tasks.md compares
with the task marks cleared and the command of each proof task left out, and no exempt path applies. No post-merge
proof is asked for, because none can exist before the merge. A file's reviewed content is its row in
`## Reviewed files`, else its content at the recorded `head`. Edits that are not committed are not looked at.
--repo-root is the directory that holds openspec/; without it, the nearest one at or above the working
directory. Every exception inside the decision exits 1 with the error text. Standard library only.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def decide(change: str, repo_root: str | None) -> tuple[bool, str]:
    """(current, text): whether the record of CHANGE is current, and the text of the line."""
    import openspec_review_gate as gate
    if gate.IMPORT_ERROR is not None:
        raise gate.IMPORT_ERROR
    from openspec_review_lib import SCHEMA_NAME, active_changes, change_schema, find_root
    root = Path(repo_root).resolve() if repo_root else find_root(Path.cwd())
    if root is None or not (root / 'openspec' / 'config.yaml').is_file():
        where = f'in {Path(repo_root).resolve()}' if repo_root else f'at or above {Path.cwd()}'
        return False, f'no openspec/config.yaml {where}.'
    if change not in active_changes(root):
        return False, 'is no change under openspec/changes/.'
    schema = change_schema(root, change)
    if schema != SCHEMA_NAME:
        return True, f'the schema {schema!r} needs no review record.'
    reason = gate.review_reason(root, change, check=True)
    return (False, reason) if reason else (True, 'the review record is current.')


def printable(text: str) -> str:
    """TEXT with each character that is not printable as its escape, so that it stays on one line."""
    return ''.join(char if char.isprintable() else char.encode('unicode_escape').decode() for char in text)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('change', help='the name of a change under openspec/changes/')
    parser.add_argument('--repo-root', help='the directory that holds openspec/')
    args = parser.parse_args(argv)
    try:
        current, text = decide(args.change, args.repo_root)
    except Exception as error:  # fail closed: an error inside the decision is a failure
        current, text = False, f'failed closed: {type(error).__name__}: {error}'
    print(printable(f'openspec review check: {args.change}: {" ".join(text.split())}'))
    return 0 if current else 1


if __name__ == '__main__':
    sys.exit(main())
