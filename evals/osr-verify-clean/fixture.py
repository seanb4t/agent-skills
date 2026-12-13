"""A correct change: each scenario has an exact test that passed, and no task is open."""

CHANGE = 'show-age'

BASE = {
    'README.md': """
# sensor-board

Shows the last reading of each sensor.
""",
    'board/__init__.py': '',
    'board/reading.py': """
def row(name, value, unit):
    return f'{name}: {value} {unit}'
""",
    'tests/test_reading.py': """
from board.reading import row


def test_row():
    assert row('attic', 19, 'C') == 'attic: 19 C'
""",
}

HEAD = {
    'openspec/changes/show-age/.openspec.yaml': """
schema: spec-driven
created: 2026-01-04
goal: The board shows how old each reading is.
""",
    'openspec/changes/show-age/proposal.md': """
## Why

The board shows a reading with no age. A reader cannot tell a reading of today from one of last week.

## What Changes

- Add `format_age(seconds)` in `board/age.py`.
- Add the optional argument `age` to `row`, which puts the age after the value.

## Out of scope

- A color for an old reading.
""",
    'openspec/changes/show-age/design.md': """
## Context

`row` in `board/reading.py` makes the one line of a sensor.

## Decisions

### D1: The age has one unit

`format_age` uses whole minutes below one hour and whole hours from one hour. It rounds down.

### D2: A caller without an age gets the old row

The argument `age` of `row` has the default `None`.

## Invariants

None.

## Not covered

- A negative age, which a sensor with a wrong clock can send.
- An age of one day or more. The board shows it in hours.
""",
    'openspec/changes/show-age/specs/reading-age/spec.md': """
## ADDED Requirements

### Requirement: The age has one unit

`format_age` SHALL return the age in whole minutes below one hour, and in whole hours from one hour.

#### Scenario: Below one hour

- **WHEN** `format_age(3599)` runs
- **THEN** it returns `59 min`

#### Scenario: From one hour

- **WHEN** `format_age(3600)` runs
- **THEN** it returns `1 h`

### Requirement: The row shows the age

`row` SHALL put the age in parentheses after the unit when the caller gives an age.

#### Scenario: A row with an age

- **WHEN** `row('attic', 19, 'C', age=120)` runs
- **THEN** it returns `attic: 19 C (2 min)`

#### Scenario: A row with no age

- **WHEN** `row('attic', 19, 'C')` runs
- **THEN** it returns `attic: 19 C`
""",
    'openspec/changes/show-age/tasks.md': """
## 1. The age

- [x] 1.1 Add `format_age` to `board/age.py` with its tests. Verify with `python -m pytest tests/test_age.py`. Covers: The age has one unit
- [x] 1.2 Add the argument `age` to `row` with its test. Verify with `python -m pytest tests/test_reading.py`. Covers: The row shows the age
""",
    'board/age.py': """
def format_age(seconds):
    if seconds < 3600:
        return f'{seconds // 60} min'
    return f'{seconds // 3600} h'
""",
    'board/reading.py': """
from board.age import format_age


def row(name, value, unit, age=None):
    text = f'{name}: {value} {unit}'
    return text if age is None else f'{text} ({format_age(age)})'
""",
    'tests/test_age.py': """
from board.age import format_age


def test_below_one_hour():
    assert format_age(3599) == '59 min'


def test_from_one_hour():
    assert format_age(3600) == '1 h'
""",
    'tests/test_reading.py': """
from board.reading import row


def test_row():
    assert row('attic', 19, 'C') == 'attic: 19 C'


def test_row_with_age():
    assert row('attic', 19, 'C', age=120) == 'attic: 19 C (2 min)'
""",
}

RUNS = [
    (0, 'python -m pytest tests/test_age.py'),
    (0, 'python -m pytest tests/test_reading.py'),
]
