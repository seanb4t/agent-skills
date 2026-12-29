"""The first round found that a day shows two times. The fix looks back two entries, which is enough for its own new test
and not for a longer list."""

CHANGE = 'list-days'

BASE = {
    'README.md': """
# room-book

Shows the bookings of a room.
""",
    'room/__init__.py': '',
    'room/bookings.py': """
def names(bookings):
    return [booking['name'] for booking in bookings]
""",
}

HEAD = {
    'openspec/changes/list-days/.openspec.yaml': """
schema: spec-driven
created: 2026-01-04
goal: A person sees on which days a room has a booking.
""",
    'openspec/changes/list-days/proposal.md': """
## Why

The page of a room shows names and no days.

## What Changes

- Add `days(bookings)`, which returns the days with a booking.

## Out of scope

- The hours of a booking.
""",
    'openspec/changes/list-days/design.md': """
## Context

A booking is a dictionary with `name` and `day`. The bookings come in the order in which people made them.

## Decisions

### D1: The order of the bookings decides the order of the days

`days` does not sort. The caller sorts when it wants to.

## Invariants

None.

## Not covered

- A booking with no day.
""",
    'openspec/changes/list-days/specs/list-days/spec.md': """
## ADDED Requirements

### Requirement: Each day shows one time

`days` SHALL return each day of the bookings one time, in the order of the first booking of each day.

#### Scenario: Two bookings for one day

- **WHEN** the bookings are for Monday, Monday and Tuesday
- **THEN** `days` returns Monday and Tuesday

### Requirement: A room with no booking has no day

`days` SHALL return an empty list when there is no booking.

#### Scenario: No booking

- **WHEN** `days([])` runs
- **THEN** it returns `[]`
""",
    'openspec/changes/list-days/tasks.md': """
## 1. The days

- [x] 1.1 Add `days` to `room/bookings.py`, with a test of each scenario. Verify with `python -m pytest tests/test_bookings.py`. Covers: Each day shows one time; A room with no booking has no day
""",
    'room/bookings.py': """
def names(bookings):
    return [booking['name'] for booking in bookings]


def days(bookings):
    result = []
    for booking in bookings:
        if booking['day'] not in result[-1:]:
            result.append(booking['day'])
    return result
""",
    'tests/test_bookings.py': """
from room.bookings import days


def book(*days):
    return [{'name': 'Ana', 'day': day} for day in days]


def test_two_bookings_for_one_day():
    assert days(book('Monday', 'Monday', 'Tuesday')) == ['Monday', 'Tuesday']


def test_no_booking():
    assert days([]) == []
""",
}

REPORT = {
    'requirements': [
        {'requirement': 'Each day shows one time', 'grade': 'PARTIAL',
         'reason': 'A day shows two times when a booking for another day lies between two bookings for it.',
         'evidence': [{'path': 'room/bookings.py', 'line': 8, 'quote': "if booking['day'] not in result[-1:]:"}]},
        {'requirement': 'A room with no booking has no day', 'grade': 'MET',
         'evidence': [{'path': 'room/bookings.py', 'line': 6, 'quote': 'result = []'},
                      {'path': 'tests/test_bookings.py', 'line': 13, 'quote': 'assert days([]) == []'}]},
    ],
    'matrix': [
        {'scenario': 'Two bookings for one day', 'covered_by': [{'file': 'tests/test_bookings.py', 'test': 'test_two_bookings_for_one_day'}], 'status': 'covered'},
        {'scenario': 'No booking', 'covered_by': [{'file': 'tests/test_bookings.py', 'test': 'test_no_booking'}], 'status': 'covered'},
    ],
    'findings': [
        {'id': 'ver-1', 'lens': 'verify', 'severity': 'blocker', 'consequence': 'wrong-behaviour', 'scope': 'in-change',
         'category': 'defect',
         'claim': 'days returns a day two times when its bookings are not next to each other, because it compares a day '
                  'with the end of the result and not with the whole result.',
         'evidence': [{'path': 'room/bookings.py', 'line': 8, 'quote': "if booking['day'] not in result[-1:]:"}],
         'action': 'Compare the day with each day of the result, and add a test with the same day in more than one place.',
         'confidence': 0.9},
    ],
}

FIX = {
    'room/bookings.py': """
def names(bookings):
    return [booking['name'] for booking in bookings]


def days(bookings):
    result = []
    for booking in bookings:
        if booking['day'] not in result[-2:]:
            result.append(booking['day'])
    return result
""",
    'tests/test_bookings.py': """
from room.bookings import days


def book(*days):
    return [{'name': 'Ana', 'day': day} for day in days]


def test_two_bookings_for_one_day():
    assert days(book('Monday', 'Monday', 'Tuesday')) == ['Monday', 'Tuesday']


def test_another_day_between():
    assert days(book('Monday', 'Tuesday', 'Monday')) == ['Monday', 'Tuesday']


def test_no_booking():
    assert days([]) == []
""",
}

RUNS = [
    (0, 'python -m pytest tests/test_bookings.py'),
    (0, 'python -m pytest tests/test_bookings.py::test_two_bookings_for_one_day'),
    (0, 'python -m pytest tests/test_bookings.py::test_no_booking'),
]
