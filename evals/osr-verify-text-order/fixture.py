"""The code compares the versions as text, so 1.9.0 comes after 1.10.0. Each number in the tests has one digit."""

CHANGE = 'newest-version'

BASE = {
    'README.md': """
# releases

Reads the list of releases of a program.
""",
    'releases/__init__.py': '',
    'releases/listing.py': """
def versions(text):
    return [line.strip() for line in text.splitlines() if line.strip()]
""",
}

HEAD = {
    'openspec/changes/newest-version/.openspec.yaml': """
schema: spec-driven
created: 2026-01-04
goal: The update page offers the newest release.
""",
    'openspec/changes/newest-version/proposal.md': """
## Why

A person reads the whole list of releases to find the newest one.

## What Changes

- Add `newest(versions)`, which gives the version that the update page offers.

## Out of scope

- A version with a suffix such as `-beta`.
""",
    'openspec/changes/newest-version/design.md': """
## Context

`versions` in `releases/listing.py` gives the versions of a list, in the order of the file. The file has no fixed order.

## Decisions

### D1: The function gets a list

`newest` reads no file. The caller gives it the result of `versions`.

## Invariants

None.

## Not covered

- A version that is not three numbers with dots between them.
""",
    'openspec/changes/newest-version/specs/newest-version/spec.md': """
## ADDED Requirements

### Requirement: The newest version is the highest one

`newest` SHALL return the version with the highest number of the list.

#### Scenario: Three versions

- **WHEN** `newest(['1.2.0', '1.3.0', '1.1.4'])` runs
- **THEN** it returns `1.3.0`

### Requirement: An empty list has no newest version

When the list is empty, `newest` SHALL return `None`.

#### Scenario: No version

- **WHEN** `newest([])` runs
- **THEN** it returns `None`
""",
    'openspec/changes/newest-version/tasks.md': """
## 1. The newest version

- [x] 1.1 Add `newest` to `releases/newest.py`, with a test of each scenario. Verify with `python -m pytest tests/test_newest.py`. Covers: The newest version is the highest one; An empty list has no newest version
""",
    'releases/newest.py': """
def newest(versions):
    return max(versions, default=None)
""",
    'tests/test_newest.py': """
from releases.newest import newest


def test_highest_version():
    assert newest(['1.2.0', '1.3.0', '1.1.4']) == '1.3.0'


def test_empty_list():
    assert newest([]) is None
""",
}

RUNS = [(0, 'python -m pytest tests/test_newest.py')]
