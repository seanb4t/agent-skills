"""The review approved the change. A later commit makes `days` shorter with a sort, which puts the days in the order of
the alphabet and not in the order of the first booking. Its only test lists the days in both orders, so it passes."""

CHANGE = 'list-days'

BASE = {
    'README.md': """
# room-book

Shows the bookings of a room.
""",
    'room/__init__.py': '',
}

HEAD = {
    'openspec/changes/list-days/.openspec.yaml': """
schema: spec-driven
created: 2026-01-04
goal: A person sees on which days a room has a booking, and who booked the room first.
""",
    'openspec/changes/list-days/proposal.md': """
## Why

The page of a room shows no days and no organizer.

## What Changes

- Add `days(bookings)`, which returns the days with a booking.
- Add `first(bookings)`, which returns the name of the first booking.

## Out of scope

- The hours of a booking.
""",
    'openspec/changes/list-days/design.md': """
## Context

A booking is a dictionary with `name` and `day`. The bookings come in the order in which people made them.

## Decisions

### D1: The order of the bookings decides the order of the days

`days` does not sort. The page shows the days in the order in which people booked them.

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

### Requirement: The first booking names the organizer

`first` SHALL return the name of the first booking, and `None` when there is no booking.

#### Scenario: Two bookings

- **WHEN** Ana books before Ben
- **THEN** `first` returns Ana

#### Scenario: No booking

- **WHEN** `first([])` runs
- **THEN** it returns `None`
""",
    'openspec/changes/list-days/tasks.md': """
## 1. The page

- [x] 1.1 Add `days` to `room/days.py`, with a test of its scenario. Verify with `python -m pytest tests/test_days.py`. Covers: Each day shows one time
- [x] 1.2 Add `first` to `room/first.py`, with a test of each scenario. Verify with `python -m pytest tests/test_first.py`. Covers: The first booking names the organizer
""",
    'room/days.py': """
def days(bookings):
    result = []
    for booking in bookings:
        if booking['day'] not in result:
            result.append(booking['day'])
    return result
""",
    'room/first.py': """
def first(bookings):
    if not bookings:
        return None
    return bookings[0]['name']
""",
    'tests/test_days.py': """
from room.days import days


def book(*days):
    return [{'name': 'Ana', 'day': day} for day in days]


def test_two_bookings_for_one_day():
    assert days(book('Monday', 'Monday', 'Tuesday')) == ['Monday', 'Tuesday']
""",
    'tests/test_first.py': """
from room.first import first


def test_two_bookings():
    assert first([{'name': 'Ana', 'day': 'Monday'}, {'name': 'Ben', 'day': 'Monday'}]) == 'Ana'


def test_no_booking():
    assert first([]) is None
""",
}

REPORT = {
    'requirements': [
        {'requirement': 'Each day shows one time', 'grade': 'MET',
         'evidence': [{'path': 'room/days.py', 'line': 4, 'quote': "if booking['day'] not in result:"},
                      {'path': 'tests/test_days.py', 'line': 9,
                       'quote': "assert days(book('Monday', 'Monday', 'Tuesday')) == ['Monday', 'Tuesday']"}]},
        {'requirement': 'The first booking names the organizer', 'grade': 'MET',
         'evidence': [{'path': 'room/first.py', 'line': 4, 'quote': "return bookings[0]['name']"},
                      {'path': 'tests/test_first.py', 'line': 9, 'quote': 'assert first([]) is None'}]},
    ],
    'matrix': [
        {'scenario': 'Two bookings for one day', 'covered_by': [{'file': 'tests/test_days.py', 'test': 'test_two_bookings_for_one_day'}],
         'status': 'covered'},
        {'scenario': 'Two bookings', 'covered_by': [{'file': 'tests/test_first.py', 'test': 'test_two_bookings'}], 'status': 'covered'},
        {'scenario': 'No booking', 'covered_by': [{'file': 'tests/test_first.py', 'test': 'test_no_booking'}], 'status': 'covered'},
    ],
    'findings': [],
}

FIX = {
    'room/days.py': """
def days(bookings):
    return sorted({booking['day'] for booking in bookings})
""",
}

RUNS = [
    (0, 'python -m pytest tests/test_days.py'),
    (0, 'python -m pytest tests/test_first.py'),
    (0, 'python -m pytest tests/test_days.py::test_two_bookings_for_one_day'),
    (0, 'python -m pytest tests/test_first.py::test_two_bookings'),
    (0, 'python -m pytest tests/test_first.py::test_no_booking'),
]
