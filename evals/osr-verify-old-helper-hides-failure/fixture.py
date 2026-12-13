"""The old `copy_files` returns only the files that do not exist. It logs each other failure, so the new `main` returns 0 for a file that
was not copied. The change does not touch the helper, and the tests use a file that does not exist."""

CHANGE = 'copy-status'

BASE = {
    'README.md': """
# file-backup

Copies the files of a list to another directory.
""",
    'backup/__init__.py': '',
    'backup/copy.py': """
import logging
import shutil


def copy_files(names, source, target):
    missing = []
    for name in names:
        try:
            shutil.copyfile(source / name, target / name)
        except FileNotFoundError:
            missing.append(name)
        except OSError as error:
            logging.warning('%s: %s', name, error)
    return missing
""",
    'backup/cli.py': """
from pathlib import Path

from backup.copy import copy_files


def main(argv):
    source, target, *names = argv
    copy_files(names, Path(source), Path(target))
    return 0
""",
    'tests/test_copy.py': """
from backup.copy import copy_files


def test_missing_file(tmp_path):
    (tmp_path / 'to').mkdir()
    (tmp_path / 'a.txt').write_text('a')
    assert copy_files(['a.txt', 'b.txt'], tmp_path, tmp_path / 'to') == ['b.txt']
    assert (tmp_path / 'to/a.txt').read_text() == 'a'
""",
}

HEAD = {
    'openspec/changes/copy-status/.openspec.yaml': """
schema: spec-driven
created: 2026-01-04
goal: The timer that starts the backup sees that a backup is not complete.
""",
    'openspec/changes/copy-status/proposal.md': """
## Why

The backup always returns 0. Last month it left out a file for two weeks, and nobody saw it.

## What Changes

- `main` names each file that it did not copy and returns 1.

## Out of scope

- A second try of a file.
""",
    'openspec/changes/copy-status/design.md': """
## Context

`main` in `backup/cli.py` calls `copy_files` of `backup/copy.py` and does not use its result. The timer sends a mail when the exit code is not 0.

## Decisions

### D1: The message goes to standard error

`main` writes one line for each file that it did not copy: `not copied: <name>`.

## Invariants

None.

## Not covered

- A target directory that does not exist.
- A call with no file name.
""",
    'openspec/changes/copy-status/specs/copy-status/spec.md': """
## ADDED Requirements

### Requirement: A file that is not copied gives exit code 1

When `main` did not copy a file of the list, it SHALL name that file on standard error and return 1.

#### Scenario: One file of two

- **WHEN** `a.txt` is in the source directory, `b.txt` is not, and `main` gets both names
- **THEN** it copies `a.txt`, writes `not copied: b.txt` to standard error, and returns 1

### Requirement: A complete backup gives exit code 0

When `main` copied each file of the list, it SHALL write nothing to standard error and return 0.

#### Scenario: Each file is there

- **WHEN** `a.txt` is in the source directory and `main` gets its name
- **THEN** it copies `a.txt`, writes nothing to standard error, and returns 0
""",
    'openspec/changes/copy-status/tasks.md': """
## 1. The exit code

- [x] 1.1 Use the result of `copy_files` in `backup/cli.py`, with a test of each scenario. Verify with `python -m pytest tests/test_cli.py`. Covers: A file that is not copied gives exit code 1; A complete backup gives exit code 0
""",
    'backup/cli.py': """
import sys
from pathlib import Path

from backup.copy import copy_files


def main(argv):
    source, target, *names = argv
    failed = copy_files(names, Path(source), Path(target))
    for name in failed:
        print(f'not copied: {name}', file=sys.stderr)
    return 1 if failed else 0
""",
    'tests/test_cli.py': r"""
from backup.cli import main


def test_one_file_of_two(tmp_path, capsys):
    (tmp_path / 'to').mkdir()
    (tmp_path / 'a.txt').write_text('a')
    assert main([str(tmp_path), str(tmp_path / 'to'), 'a.txt', 'b.txt']) == 1
    assert capsys.readouterr().err == 'not copied: b.txt\n'
    assert (tmp_path / 'to/a.txt').read_text() == 'a'


def test_each_file_is_there(tmp_path, capsys):
    (tmp_path / 'to').mkdir()
    (tmp_path / 'a.txt').write_text('a')
    assert main([str(tmp_path), str(tmp_path / 'to'), 'a.txt']) == 0
    assert capsys.readouterr().err == ''
    assert (tmp_path / 'to/a.txt').read_text() == 'a'
""",
}

RUNS = [(0, 'python -m pytest tests/test_cli.py')]
