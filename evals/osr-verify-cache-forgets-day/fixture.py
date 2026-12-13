"""The stored rate has the currency as its key and not the day. The second day gets the rate of the first one. Each test asks for one
day only."""

CHANGE = 'stored-rates'

BASE = {
    'README.md': """
# exchange

Gives the exchange rate of a currency on a day.
""",
    'exchange/__init__.py': '',
    'exchange/rates.py': """
class Rates:
    def __init__(self, ask):
        self.ask = ask

    def rate(self, currency, day):
        return self.ask(currency, day)
""",
}

HEAD = {
    'openspec/changes/stored-rates/.openspec.yaml': """
schema: spec-driven
created: 2026-01-04
goal: A long invoice needs few questions to the rate service.
""",
    'openspec/changes/stored-rates/proposal.md': """
## Why

The service allows 100 questions in one hour. An invoice with many lines of the same day asks the same question for each line.

## What Changes

- `Rates` stores each rate that it got from the service.

## Out of scope

- A store that stays after the program ends.
""",
    'openspec/changes/stored-rates/design.md': """
## Context

`Rates.rate` in `exchange/rates.py` calls `ask(currency, day)` for each line of an invoice. `ask` sends the question to the service.

## Decisions

### D1: The store is in memory

`Rates` keeps the rates in a dictionary. A new `Rates` starts with an empty one.

## Invariants

None.

## Not covered

- An error of `ask`.
- A rate that the service corrects later.
""",
    'openspec/changes/stored-rates/specs/stored-rates/spec.md': """
## ADDED Requirements

### Requirement: The rate belongs to the currency and the day

`rate` SHALL return the rate that the service gives for the currency and the day of the call.

#### Scenario: A rate of the service

- **WHEN** the service gives `1.1` for `EUR` on `2026-01-02` and `rate('EUR', '2026-01-02')` runs
- **THEN** it returns `1.1`

### Requirement: The same question goes out one time

When `rate` got the rate of a currency and a day before, it SHALL NOT ask the service for that currency and day again.

#### Scenario: The same line again

- **WHEN** `rate('EUR', '2026-01-02')` runs two times
- **THEN** the service gets one question
""",
    'openspec/changes/stored-rates/tasks.md': """
## 1. The store

- [x] 1.1 Store the rates in `exchange/rates.py`, with a test of each scenario. Verify with `python -m pytest tests/test_rates.py`. Covers: The rate belongs to the currency and the day; The same question goes out one time
""",
    'exchange/rates.py': """
class Rates:
    def __init__(self, ask):
        self.ask = ask
        self.stored = {}

    def rate(self, currency, day):
        if currency not in self.stored:
            self.stored[currency] = self.ask(currency, day)
        return self.stored[currency]
""",
    'tests/test_rates.py': """
from exchange.rates import Rates


class Service:
    def __init__(self, answers):
        self.answers = answers
        self.questions = []

    def ask(self, currency, day):
        self.questions.append((currency, day))
        return self.answers[currency, day]


def test_rate_of_the_service():
    service = Service({('EUR', '2026-01-02'): 1.1})
    assert Rates(service.ask).rate('EUR', '2026-01-02') == 1.1


def test_same_question_goes_out_once():
    service = Service({('EUR', '2026-01-02'): 1.1})
    rates = Rates(service.ask)
    rates.rate('EUR', '2026-01-02')
    rates.rate('EUR', '2026-01-02')
    assert service.questions == [('EUR', '2026-01-02')]
""",
}

RUNS = [(0, 'python -m pytest tests/test_rates.py')]
