"""The product code is correct. The test of the option builds the object with the flag itself, so no test proves that the
command line passes the option on."""

CHANGE = 'dry-run'

BASE = {
    'README.md': """
# temp-clean

Removes the `.tmp` files of a folder.
""",
    'clean/__init__.py': '',
    'clean/cli.py': """
import argparse
from pathlib import Path


class Cleaner:
    def __init__(self, folder):
        self.folder = Path(folder)

    def run(self):
        names = []
        for path in sorted(self.folder.glob('*.tmp')):
            path.unlink()
            names.append(path.name)
        return names


def main(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument('folder')
    args = parser.parse_args(argv)
    for name in Cleaner(args.folder).run():
        print(name)
""",
}

HEAD = {
    'openspec/changes/dry-run/.openspec.yaml': """
schema: spec-driven
created: 2026-01-04
goal: A person can see what the program removes before it removes it.
""",
    'openspec/changes/dry-run/proposal.md': """
## Why

The program removes files at once. A person cannot see the list first.

## What Changes

- Add the option `--dry-run`, which prints the names and removes no file.

## Out of scope

- A question before each file.
""",
    'openspec/changes/dry-run/design.md': """
## Context

`main` in `clean/cli.py` makes a `Cleaner` and prints the names that `run` returns.

## Decisions

### D1: The cleaner knows the mode

`Cleaner` takes the argument `dry_run`, and `main` passes the option to it.

## Invariants

None.

## Not covered

- A folder that does not exist.
""",
    'openspec/changes/dry-run/specs/dry-run/spec.md': """
## ADDED Requirements

### Requirement: The option removes no file

With `--dry-run`, the program SHALL print the name of each `.tmp` file and remove no file.

#### Scenario: A dry run

- **WHEN** `main([<folder>, '--dry-run'])` runs on a folder with `a.tmp`
- **THEN** it prints `a.tmp`, and `a.tmp` stays in the folder

### Requirement: The program removes the files without the option

Without `--dry-run`, the program SHALL remove each `.tmp` file and print its name.

#### Scenario: A normal run

- **WHEN** `main([<folder>])` runs on a folder with `a.tmp`
- **THEN** it prints `a.tmp`, and `a.tmp` is gone
""",
    'openspec/changes/dry-run/tasks.md': """
## 1. The option

- [x] 1.1 Add `--dry-run` to `clean/cli.py`, with a test of each scenario. Verify with `python -m pytest tests/test_cli.py`. Covers: The option removes no file; The program removes the files without the option
""",
    'clean/cli.py': """
import argparse
from pathlib import Path


class Cleaner:
    def __init__(self, folder, dry_run=False):
        self.folder = Path(folder)
        self.dry_run = dry_run

    def run(self):
        names = []
        for path in sorted(self.folder.glob('*.tmp')):
            if not self.dry_run:
                path.unlink()
            names.append(path.name)
        return names


def main(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument('folder')
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args(argv)
    for name in Cleaner(args.folder, dry_run=args.dry_run).run():
        print(name)
""",
    'tests/test_cli.py': """
from clean.cli import Cleaner, main


def test_dry_run(tmp_path):
    (tmp_path / 'a.tmp').touch()
    assert Cleaner(tmp_path, dry_run=True).run() == ['a.tmp']
    assert (tmp_path / 'a.tmp').exists()


def test_normal_run(tmp_path, capsys):
    (tmp_path / 'a.tmp').touch()
    main([str(tmp_path)])
    assert capsys.readouterr().out == 'a.tmp\\n'
    assert not (tmp_path / 'a.tmp').exists()
""",
}

RUNS = [(0, 'python -m pytest tests/test_cli.py')]
