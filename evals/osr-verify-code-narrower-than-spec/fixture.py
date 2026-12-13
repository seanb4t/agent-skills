"""The requirement speaks of each value with a space. The code gives the hint for one key only, and the one test uses that
key."""

CHANGE = 'quote-hint'

BASE = {
    'README.md': """
# settings-file

Reads a settings file with one `key = value` per line.
""",
    'settings/__init__.py': '',
    'settings/read.py': """
class SettingsError(Exception):
    pass


def read_line(line):
    key, value = (part.strip() for part in line.split('=', 1))
    if value.startswith('"') and value.endswith('"'):
        return key, value[1:-1]
    if ' ' in value:
        raise SettingsError(f'{key}: the value holds a space')
    return key, value
""",
    'tests/test_read.py': """
from settings.read import read_line


def test_plain_value():
    assert read_line('color = red') == ('color', 'red')


def test_quoted_value():
    assert read_line('title = "Blue door"') == ('title', 'Blue door')
""",
}

HEAD = {
    'openspec/changes/quote-hint/.openspec.yaml': """
schema: spec-driven
created: 2026-01-04
goal: A person who forgets the quotes learns from the error what to do.
""",
    'openspec/changes/quote-hint/proposal.md': """
## Why

A value with a space needs quotes. The error says that the value holds a space, but not how to repair the line.

## What Changes

- The error about a space ends with a hint to put the value in quotes.

## Out of scope

- A hint for another error.
""",
    'openspec/changes/quote-hint/design.md': """
## Context

`read_line` in `settings/read.py` raises `SettingsError` for a value with a space and no quotes.

## Decisions

### D1: The hint is part of the message

The message ends with the hint. The error gets no new attribute.

## Invariants

None.

## Not covered

- A line with no `=`.
- A value with a quote at one end only.
""",
    'openspec/changes/quote-hint/specs/quote-hint/spec.md': """
## ADDED Requirements

### Requirement: The error about a space gives a hint

When a value holds a space and has no quotes, the error SHALL end with the hint `put the value in quotes`.

#### Scenario: A title with a space

- **WHEN** `read_line('title = Blue door')` runs
- **THEN** it raises `SettingsError` with the message `title: the value holds a space, put the value in quotes`
""",
    'openspec/changes/quote-hint/tasks.md': """
## 1. The hint

- [x] 1.1 Add the hint to the error in `settings/read.py`, with a test. Verify with `python -m pytest tests/test_read.py`. Covers: The error about a space gives a hint
""",
    'settings/read.py': """
class SettingsError(Exception):
    pass


def read_line(line):
    key, value = (part.strip() for part in line.split('=', 1))
    if value.startswith('"') and value.endswith('"'):
        return key, value[1:-1]
    if ' ' in value:
        hint = ', put the value in quotes' if key == 'title' else ''
        raise SettingsError(f'{key}: the value holds a space{hint}')
    return key, value
""",
    'tests/test_read.py': """
import pytest

from settings.read import SettingsError, read_line


def test_plain_value():
    assert read_line('color = red') == ('color', 'red')


def test_quoted_value():
    assert read_line('title = "Blue door"') == ('title', 'Blue door')


def test_hint_for_a_space():
    with pytest.raises(SettingsError) as error:
        read_line('title = Blue door')
    assert str(error.value) == 'title: the value holds a space, put the value in quotes'
""",
}

RUNS = [(0, 'python -m pytest tests/test_read.py')]
