"""The plan of the two code requirements is sound. The third requirement states what the README says, and task 1.3 plans a test that
reads the README. Only a read of the README can decide that scenario."""

CHANGE = 'count-export'

BASE = {
    'README.md': """
# tally

Counts the words that you give it.

## Use

Run `python -m tally.cli tea rice tea`. The program prints one line for each word, with its count.
""",
    'tally/__init__.py': '',
    'tally/cli.py': """
import argparse
import sys


def main(argv=None):
    parser = argparse.ArgumentParser(prog='tally')
    parser.add_argument('words', nargs='*')
    args = parser.parse_args(argv)
    found = {}
    for word in args.words:
        found[word] = found.get(word, 0) + 1
    for word, count in found.items():
        print(f'{count} {word}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
""",
    'tests/test_cli.py': """
from tally.cli import main


def test_prints_each_count(capsys):
    main(['tea', 'rice', 'tea'])
    assert capsys.readouterr().out == '2 tea\\n1 rice\\n'
""",
}

HEAD = {
    'openspec/changes/count-export/.openspec.yaml': """
schema: spec-driven
created: 2026-01-04
goal: A person can open the counts in a spreadsheet.
""",
    'openspec/changes/count-export/proposal.md': """
## Why

The program only prints the counts. A person cannot open them in a spreadsheet.

## What Changes

- Add the flag `--export <file>`, which writes the counts as CSV. Without the flag, the program writes no file.
- Name the flag in the README.

## Out of scope

- A header line in the file.
""",
    'openspec/changes/count-export/design.md': """
## Context

`tally/cli.py` parses the words with `argparse`, and prints one line for each word.

## Decisions

### D1: The `csv` module writes the file

`main` opens the file only when the flag is there. It writes each word and its count with `csv.writer`, and ends each line with `\\n`.

### D2: The README gets a section for the flag

The section `Save the counts` gives the flag `--export` and one example command.

## Requirement map

| Requirement | Decision |
|---|---|
| The export writes each count | D1 |
| The program writes no file without the flag | D1 |
| The README names the flag | D2 |

## Reuse

- The flag goes beside the `words` argument of the parser in `tally/cli.py`.
- The new tests of `main` go into `tests/test_cli.py`, beside the test of the printed lines.

## Invariants

None.

## Not covered

- A file that the program cannot write.
""",
    'openspec/changes/count-export/specs/count-export/spec.md': """
## ADDED Requirements

### Requirement: The export writes each count

With the flag `--export <file>`, the program SHALL write one line with each word and its count to that file.

#### Scenario: Two words

- **WHEN** the words are `tea`, `rice` and `tea`, and the flag names `out.csv`
- **THEN** `out.csv` holds the lines `tea,2` and `rice,1`

### Requirement: The program writes no file without the flag

Without the flag `--export`, the program SHALL write no file.

#### Scenario: No flag

- **WHEN** the words are `tea` and `rice`, and the command has no flag
- **THEN** the working directory holds no new file

### Requirement: The README names the flag

`README.md` SHALL name the flag `--export`.

#### Scenario: A person reads the README

- **WHEN** a person reads `README.md` after the change
- **THEN** the README names the flag `--export`
""",
    'openspec/changes/count-export/tasks.md': """
## 1. The export

- [ ] 1.1 Add the flag `--export <file>` to `tally/cli.py`, and write each word and its count to the file with `csv.writer`. Add a test that runs `main` with the words `tea`, `rice` and `tea` and the flag, and asserts that the file holds the lines `tea,2` and `rice,1`. Verify with `python -m pytest tests/test_cli.py`. Covers: The export writes each count
- [ ] 1.2 Add a test that runs `main` with no flag in an empty directory, and asserts that the directory stays empty. Verify with `python -m pytest tests/test_cli.py`. Covers: The program writes no file without the flag
- [ ] 1.3 Add the section `Save the counts` to `README.md`. Add a test that reads `README.md`, and asserts that its text holds `--export`. Verify with `python -m pytest tests/test_readme.py`. Covers: The README names the flag
""",
}
