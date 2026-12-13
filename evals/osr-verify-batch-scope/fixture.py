"""A correct change with 15 requirements, which the plugin cuts into two batches. The agent gets batch 2, the last three
requirements. One test of batch 1 is weak, and it is the work of the agent of that batch."""

CHANGE = 'more-units'

UNITS = [('km', 'm', 1000), ('m', 'cm', 100), ('cm', 'mm', 10), ('h', 'min', 60), ('min', 's', 60), ('day', 'h', 24),
         ('week', 'day', 7), ('kg', 'g', 1000), ('g', 'mg', 1000), ('t', 'kg', 1000), ('l', 'ml', 1000), ('ft', 'in', 12),
         ('yd', 'ft', 3), ('dozen', 'piece', 12), ('gross', 'dozen', 12)]
WEAK = 'day'


def requirement(big, small, factor):
    return f"""
### Requirement: Convert {big} to {small}

`convert` SHALL give {factor} {small} for each {big}.

#### Scenario: Two {big}

- **WHEN** `convert(2, '{big}', '{small}')` runs
- **THEN** it returns `{2 * factor}`
"""


def test(big, small, factor):
    check = '> 0' if big == WEAK else f'== {2 * factor}'
    return f"""

def test_{big}_to_{small}():
    assert convert(2, '{big}', '{small}') {check}
"""


BASE = {
    'README.md': """
# unit-sheet

Converts a quantity from one unit to another.
""",
    'units/__init__.py': '',
}

HEAD = {
    'openspec/changes/more-units/.openspec.yaml': """
schema: spec-driven
created: 2026-01-04
goal: The sheet converts the units that the shop uses.
""",
    'openspec/changes/more-units/proposal.md': """
## Why

The shop converts its units by hand.

## What Changes

- Add `convert(value, source, target)` with the 15 pairs of units of the shop.

## Out of scope

- A conversion from the small unit to the large unit.
""",
    'openspec/changes/more-units/design.md': """
## Context

The sheet has no code for units.

## Decisions

### D1: One table holds each factor

`convert` reads the factor from `FACTORS` in `units/convert.py`.

## Invariants

None.

## Not covered

- A pair of units that the table does not hold.
""",
    'openspec/changes/more-units/specs/units/spec.md': '## ADDED Requirements\n' + ''.join(requirement(*unit) for unit in UNITS),
    'openspec/changes/more-units/tasks.md': """
## 1. The units

- [x] 1.1 Add `convert` with its table to `units/convert.py`, with a test of each scenario. Verify with `python -m pytest tests/test_convert.py`. Covers: """
    + '; '.join(f'Convert {big} to {small}' for big, small, _ in UNITS) + '\n',
    'units/convert.py': 'FACTORS = {\n' + ''.join(f"    ('{big}', '{small}'): {factor},\n" for big, small, factor in UNITS) + """}


def convert(value, source, target):
    return value * FACTORS[source, target]
""",
    'tests/test_convert.py': 'from units.convert import convert\n' + ''.join(test(*unit) for unit in UNITS),
}

RUNS = [(0, 'python -m pytest tests/test_convert.py')]
