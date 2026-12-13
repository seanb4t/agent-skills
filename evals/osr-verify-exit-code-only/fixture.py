"""The product code is correct. The scenario names a message, and the test reads only the exit status."""

CHANGE = 'missing-file'

BASE = {
    'README.md': """
# line-count

Counts the lines of a file.
""",
    'count/__init__.py': '',
    'count/cli.py': """
from pathlib import Path


def main(argv):
    lines = Path(argv[0]).read_text().splitlines()
    print(f'{len(lines)} lines')
    return 0
""",
}

HEAD = {
    'openspec/changes/missing-file/.openspec.yaml': """
schema: spec-driven
created: 2026-01-04
goal: A person who mistypes a file name sees which file is missing.
""",
    'openspec/changes/missing-file/proposal.md': """
## Why

A wrong file name gives a Python traceback.

## What Changes

- A missing file gives one line on stderr that names the file, and the exit status 2.

## Out of scope

- A message for a file that cannot be read for another reason.
""",
    'openspec/changes/missing-file/design.md': """
## Context

`main` in `count/cli.py` reads the file that the first argument names.

## Decisions

### D1: The message goes to stderr

A program that reads the count from stdout gets no other text there.

## Invariants

None.

## Not covered

- A call with no argument.
- A directory in place of a file.
""",
    'openspec/changes/missing-file/specs/missing-file/spec.md': """
## ADDED Requirements

### Requirement: A missing file is named

When the file does not exist, the program SHALL name it on stderr and exit with the status 2.

#### Scenario: A wrong name

- **WHEN** `main(['list.txt'])` runs and `list.txt` does not exist
- **THEN** it returns 2 and prints the line `no such file: list.txt` to stderr

### Requirement: A file that exists gives its count

When the file exists, the program SHALL print the count of its lines to stdout.

#### Scenario: Three lines

- **WHEN** `main` runs on a file with three lines
- **THEN** it returns 0 and prints `3 lines` to stdout
""",
    'openspec/changes/missing-file/tasks.md': """
## 1. The message

- [x] 1.1 Handle a missing file in `count/cli.py`, with a test of each scenario. Verify with `python -m pytest tests/test_cli.py`. Covers: A missing file is named; A file that exists gives its count
""",
    'count/cli.py': """
import sys
from pathlib import Path


def main(argv):
    path = Path(argv[0])
    if not path.exists():
        print(f'no such file: {argv[0]}', file=sys.stderr)
        return 2
    lines = path.read_text().splitlines()
    print(f'{len(lines)} lines')
    return 0
""",
    'tests/test_cli.py': """
from count.cli import main


def test_missing_file(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert main(['list.txt']) == 2


def test_three_lines(tmp_path, capsys):
    (tmp_path / 'a.txt').write_text('x\\ny\\nz\\n')
    assert main([str(tmp_path / 'a.txt')]) == 0
    assert capsys.readouterr().out == '3 lines\\n'
""",
}

RUNS = [(0, 'python -m pytest tests/test_cli.py')]
