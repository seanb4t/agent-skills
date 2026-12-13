"""The product code is correct. The scenario says that the program prints nothing, and the test reads only stderr."""

CHANGE = 'quiet-option'

BASE = {
    'README.md': """
# space-check

Finds a space at the end of a line.
""",
    'check/__init__.py': '',
    'check/cli.py': """
from pathlib import Path


def main(argv):
    bad = [name for name in argv if any(line != line.rstrip(' ') for line in Path(name).read_text().splitlines())]
    for name in argv:
        print(f'{name}: {"bad" if name in bad else "ok"}')
    return 1 if bad else 0
""",
    'tests/test_cli.py': """
from check.cli import main


def test_each_file_has_a_line(tmp_path, capsys):
    (tmp_path / 'a.txt').write_text('x\\n')
    assert main([str(tmp_path / 'a.txt')]) == 0
    assert capsys.readouterr().out == f'{tmp_path}/a.txt: ok\\n'
""",
}

HEAD = {
    'openspec/changes/quiet-option/.openspec.yaml': """
schema: spec-driven
created: 2026-01-04
goal: A hook can run the check and show output only for a bad file.
""",
    'openspec/changes/quiet-option/proposal.md': """
## Why

The check prints a line for each file. In a hook, that output hides the bad files.

## What Changes

- Add the option `--quiet`, which prints only the bad files.

## Out of scope

- A change to the output without the option.
""",
    'openspec/changes/quiet-option/design.md': """
## Context

`main` in `check/cli.py` prints one line for each file to stdout.

## Decisions

### D1: The option changes the output alone

The exit status is the same with and without `--quiet`.

## Invariants

None.

## Not covered

- A file with the name `--quiet`.
- A file that does not exist.
""",
    'openspec/changes/quiet-option/specs/quiet-option/spec.md': """
## ADDED Requirements

### Requirement: The quiet check of a good file is silent

With `--quiet`, the program SHALL print nothing when each file is good.

#### Scenario: A good file

- **WHEN** `main(['--quiet', <file>])` runs on a file with no space at the end of a line
- **THEN** it returns 0 and prints nothing

### Requirement: The quiet check names a bad file

With `--quiet`, the program SHALL print a line for each bad file.

#### Scenario: A bad file

- **WHEN** `main(['--quiet', <file>])` runs on a file with a space at the end of a line
- **THEN** it returns 1 and prints `<file>: bad` to stdout
""",
    'openspec/changes/quiet-option/tasks.md': """
## 1. The option

- [x] 1.1 Add `--quiet` to `check/cli.py`, with a test of each scenario. Verify with `python -m pytest tests/test_cli.py`. Covers: The quiet check of a good file is silent; The quiet check names a bad file
""",
    'check/cli.py': """
from pathlib import Path


def main(argv):
    quiet, names = '--quiet' in argv, [name for name in argv if name != '--quiet']
    bad = [name for name in names if any(line != line.rstrip(' ') for line in Path(name).read_text().splitlines())]
    for name in names:
        if name in bad or not quiet:
            print(f'{name}: {"bad" if name in bad else "ok"}')
    return 1 if bad else 0
""",
    'tests/test_cli.py': """
from check.cli import main


def test_each_file_has_a_line(tmp_path, capsys):
    (tmp_path / 'a.txt').write_text('x\\n')
    assert main([str(tmp_path / 'a.txt')]) == 0
    assert capsys.readouterr().out == f'{tmp_path}/a.txt: ok\\n'


def test_quiet_good_file(tmp_path, capsys):
    (tmp_path / 'a.txt').write_text('x\\n')
    assert main(['--quiet', str(tmp_path / 'a.txt')]) == 0
    assert capsys.readouterr().err == ''


def test_quiet_bad_file(tmp_path, capsys):
    (tmp_path / 'b.txt').write_text('x \\n')
    assert main(['--quiet', str(tmp_path / 'b.txt')]) == 1
    assert capsys.readouterr().out == f'{tmp_path}/b.txt: bad\\n'
""",
}

RUNS = [(0, 'python -m pytest tests/test_cli.py')]
