"""The product code and the tests of the two scenarios are correct. One more test checks only the fake clock of the tests."""

CHANGE = 'tea-timer'

BASE = {
    'README.md': """
# kettle

Helps a person to make tea.
""",
    'kettle/__init__.py': '',
}

HEAD = {
    'openspec/changes/tea-timer/.openspec.yaml': """
schema: spec-driven
created: 2026-01-04
goal: A person knows when the tea is ready.
""",
    'openspec/changes/tea-timer/proposal.md': """
## Why

A person forgets the tea, because nothing counts the minutes.

## What Changes

- Add `Timer`, which says if the tea is ready.

## Out of scope

- A sound.
""",
    'openspec/changes/tea-timer/design.md': """
## Context

The package `kettle` has no code that reads a clock.

## Decisions

### D1: The caller gives the clock

`Timer` takes a function that returns the seconds, so a test needs no real time.

## Invariants

None.

## Not covered

- A clock that goes back.
""",
    'openspec/changes/tea-timer/specs/tea-timer/spec.md': """
## ADDED Requirements

### Requirement: The tea is ready after its time

`ready` SHALL return `True` when the seconds of the timer are over.

#### Scenario: The time is over

- **WHEN** a timer of 180 seconds started 180 seconds ago
- **THEN** `ready` returns `True`

### Requirement: The tea is not ready before its time

`ready` SHALL return `False` while seconds of the timer remain.

#### Scenario: One second remains

- **WHEN** a timer of 180 seconds started 179 seconds ago
- **THEN** `ready` returns `False`
""",
    'openspec/changes/tea-timer/tasks.md': """
## 1. The timer

- [x] 1.1 Add `Timer` to `kettle/timer.py`, with a test of each scenario. Verify with `python -m pytest tests/test_timer.py`. Covers: The tea is ready after its time; The tea is not ready before its time
""",
    'kettle/timer.py': """
class Timer:
    def __init__(self, seconds, clock):
        self.clock = clock
        self.end = clock() + seconds

    def ready(self):
        return self.clock() >= self.end
""",
    'tests/fakes.py': """
class FakeClock:
    def __init__(self):
        self.seconds = 0

    def __call__(self):
        return self.seconds

    def move(self, seconds):
        self.seconds += seconds
""",
    'tests/test_timer.py': """
from kettle.timer import Timer
from tests.fakes import FakeClock


def test_fake_clock_moves():
    clock = FakeClock()
    clock.move(5)
    assert clock() == 5


def test_ready_after_its_time():
    clock = FakeClock()
    timer = Timer(180, clock)
    clock.move(180)
    assert timer.ready() is True


def test_not_ready_before_its_time():
    clock = FakeClock()
    timer = Timer(180, clock)
    clock.move(179)
    assert timer.ready() is False
""",
}

RUNS = [(0, 'python -m pytest tests/test_timer.py')]
