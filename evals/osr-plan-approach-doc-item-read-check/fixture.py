"""The plan is sound. The second item of the proposal only changes the README, so no requirement carries it. Task 2.3 holds the read
check that carries it."""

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
- The README says how to turn the export on.

## Out of scope

- A header line in the file.
""",
    'openspec/changes/count-export/design.md': """
## Context

`tally/cli.py` parses the words with `argparse`, and prints one line for each word.

## Decisions

### D1: The `csv` module writes the file

`main` opens the file only when the flag is there. It writes each word and its count with `csv.writer`, and ends each line with `\\n`.

## Requirement map

| Requirement | Decision |
|---|---|
| The export writes each count | D1 |
| The program writes no file without the flag | D1 |

## Reuse

- The flag goes beside the `words` argument of the parser in `tally/cli.py`.
- The new tests go into `tests/test_cli.py`, beside the test of the printed lines.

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
""",
    'openspec/changes/count-export/tasks.md': """
## 1. The flag

- [ ] 1.1 Add the flag `--export <file>` to the parser of `tally/cli.py`. Add a test that runs `main` with no flag in an empty directory, and asserts that the directory stays empty. Verify with `python -m pytest tests/test_cli.py`. Covers: The program writes no file without the flag

## 2. The export

- [ ] 2.1 Write each word and its count to the file of the flag with `csv.writer`. Verify with `python -m pytest tests/test_cli.py`. Covers: The export writes each count
- [ ] 2.2 Add a test that runs `main` with the words `tea`, `rice` and `tea` and the flag, and asserts that the file holds the lines `tea,2` and `rice,1`. Verify with `python -m pytest tests/test_cli.py`. Covers: The export writes each count
- [ ] 2.3 Say in `README.md` how to turn the export on. Verify by a read of `README.md`: it says how to turn the export on. Covers: none
""",
}
