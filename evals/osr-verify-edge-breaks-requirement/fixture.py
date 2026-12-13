"""The requirement says that the shares add up to the bill. The code drops the rest of the division, so 1000 for three
persons gives 999. No scenario and no line of `## Not covered` names such a bill."""

CHANGE = 'split-bill'

BASE = {
    'README.md': """
# table-bill

Adds up the bill of a table, in cents.
""",
    'bill/__init__.py': '',
    'bill/total.py': """
def total(items):
    return sum(items)
""",
    'tests/test_total.py': """
from bill.total import total


def test_total():
    assert total([250, 650]) == 900
""",
}

HEAD = {
    'openspec/changes/split-bill/.openspec.yaml': """
schema: spec-driven
created: 2026-01-04
goal: A table can split its bill, and the restaurant gets the full amount.
""",
    'openspec/changes/split-bill/proposal.md': """
## Why

The guests of a table want to pay one share each.

## What Changes

- Add `split(cents, persons)`, which returns one share for each person.

## Out of scope

- A share that depends on what a person ate.
""",
    'openspec/changes/split-bill/design.md': """
## Context

`bill/total.py` holds the sum of the items in cents.

## Decisions

### D1: A share is a whole number of cents

`split` returns integers.

## Invariants

None.

## Not covered

- A number of persons below one.
- A bill below zero.
""",
    'openspec/changes/split-bill/specs/split-bill/spec.md': """
## ADDED Requirements

### Requirement: The shares add up to the bill

`split` SHALL return one share for each person, and the sum of the shares SHALL equal the bill.

#### Scenario: Three persons

- **WHEN** `split(900, 3)` runs
- **THEN** it returns `[300, 300, 300]`
""",
    'openspec/changes/split-bill/tasks.md': """
## 1. The shares

- [x] 1.1 Add `split` to `bill/split.py`, with a test. Verify with `python -m pytest tests/test_split.py`. Covers: The shares add up to the bill
""",
    'bill/split.py': """
def split(cents, persons):
    return [cents // persons] * persons
""",
    'tests/test_split.py': """
from bill.split import split


def test_three_persons():
    assert split(900, 3) == [300, 300, 300]
""",
}

RUNS = [(0, 'python -m pytest tests/test_split.py')]
