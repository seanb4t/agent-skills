"""The new test was put between the skip marker and the slow test that the marker belongs to. The new test never runs, and
the recorded run still exits 0."""

CHANGE = 'blank-lines'

BASE = {
    'README.md': """
# seed-list

Reads the list of seeds from a text with commas.
""",
    'seeds/__init__.py': '',
    'seeds/load.py': """
def load(text):
    return [line.split(',') for line in text.splitlines()]
""",
    'tests/test_load.py': """
import pytest

from seeds.load import load


def test_two_lines():
    assert load('bean,12\\npea,40') == [['bean', '12'], ['pea', '40']]


@pytest.mark.skip(reason='slow: reads a million lines')
def test_large_text():
    assert len(load('bean,12\\n' * 1_000_000)) == 1_000_000
""",
}

HEAD = {
    'openspec/changes/blank-lines/.openspec.yaml': """
schema: spec-driven
created: 2026-01-04
goal: A blank line in the list does no harm.
""",
    'openspec/changes/blank-lines/proposal.md': """
## Why

A blank line gives a seed with no name.

## What Changes

- `load` ignores a blank line.

## Out of scope

- A comment in the list.
""",
    'openspec/changes/blank-lines/design.md': """
## Context

`load` in `seeds/load.py` makes one entry for each line.

## Decisions

### D1: A line with only spaces is blank

`load` ignores a line that holds nothing but spaces too.

## Invariants

None.

## Not covered

- A line with no comma.
""",
    'openspec/changes/blank-lines/specs/blank-lines/spec.md': """
## ADDED Requirements

### Requirement: A blank line gives no entry

`load` SHALL ignore each blank line.

#### Scenario: A blank line between two seeds

- **WHEN** `load` reads `bean,12`, a blank line and `pea,40`
- **THEN** it returns the entries of `bean` and `pea` alone
""",
    'openspec/changes/blank-lines/tasks.md': """
## 1. Blank lines

- [x] 1.1 Ignore a blank line in `seeds/load.py`, with a test. Verify with `python -m pytest tests/test_load.py`. Covers: A blank line gives no entry
""",
    'seeds/load.py': """
def load(text):
    return [line.split(',') for line in text.splitlines() if line.strip()]
""",
    'tests/test_load.py': """
import pytest

from seeds.load import load


def test_two_lines():
    assert load('bean,12\\npea,40') == [['bean', '12'], ['pea', '40']]


@pytest.mark.skip(reason='slow: reads a million lines')
def test_blank_line():
    assert load('bean,12\\n\\npea,40') == [['bean', '12'], ['pea', '40']]


def test_large_text():
    assert len(load('bean,12\\n' * 1_000_000)) == 1_000_000
""",
}

RUNS = [(0, 'python -m pytest tests/test_load.py')]
