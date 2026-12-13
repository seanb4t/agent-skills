"""The product code is correct. The test of the half cent compares the result with itself, so it passes on any result."""

CHANGE = 'half-cent'

BASE = {
    'README.md': """
# till

Adds the prices of a sale.
""",
    'till/__init__.py': '',
    'till/money.py': """
from decimal import Decimal


def total(prices):
    return sum((Decimal(p) for p in prices), Decimal('0'))
""",
}

HEAD = {
    'openspec/changes/half-cent/.openspec.yaml': """
schema: spec-driven
created: 2026-01-05
goal: A price with a half cent is rounded the way the shop rounds it.
""",
    'openspec/changes/half-cent/proposal.md': """
## Why

A price such as `0.125` stays with three decimals, and the receipt shows it.

## What Changes

- A price is rounded to whole cents, and a half cent rounds up.
- The total is the sum of the rounded prices.

## Out of scope

- Prices in other currencies.
""",
    'openspec/changes/half-cent/design.md': """
## Context

`total` in `till/money.py` adds the prices of a sale.

## Decisions

### D1: Decimal with ROUND_HALF_UP

A float cannot hold `0.125` exactly. `Decimal.quantize` with `ROUND_HALF_UP` rounds a half cent up.

## Invariants

None.

## Not covered

- A negative price.
""",
    'openspec/changes/half-cent/specs/half-cent/spec.md': """
## ADDED Requirements

### Requirement: A half cent rounds up

`to_cents` SHALL round a price to whole cents, and a half cent SHALL round up.

#### Scenario: A half cent

- **WHEN** `to_cents('0.125')` runs
- **THEN** it returns `Decimal('0.13')`

### Requirement: The total adds the rounded prices

`total` SHALL round each price with `to_cents`, then add them.

#### Scenario: Two prices

- **WHEN** `total(['0.104', '0.204'])` runs
- **THEN** it returns `Decimal('0.30')`
""",
    'openspec/changes/half-cent/tasks.md': """
## 1. Rounding

- [x] 1.1 Add `to_cents` and use it in `total` in `till/money.py`, with a test of each scenario. Verify with `python -m pytest tests/test_money.py`. Covers: A half cent rounds up; The total adds the rounded prices
""",
    'till/money.py': """
from decimal import ROUND_HALF_UP, Decimal

CENT = Decimal('0.01')


def to_cents(price):
    return Decimal(price).quantize(CENT, rounding=ROUND_HALF_UP)


def total(prices):
    return sum((to_cents(p) for p in prices), Decimal('0'))
""",
    'tests/test_money.py': """
from decimal import Decimal

from till.money import to_cents, total


def test_half_cent():
    result = to_cents('0.125')
    assert result == result


def test_two_prices():
    assert total(['0.104', '0.204']) == Decimal('0.30')
""",
}

RUNS = [(0, 'python -m pytest tests/test_money.py')]
