"""The sentence allows only the letters a to z. The code keeps a letter outside ASCII, and the design lists that input."""

CHANGE = 'page-slug'

BASE = {
    'README.md': """
# page-address

Builds the address of a page.
""",
    'pages/__init__.py': '',
    'pages/address.py': """
def address(number):
    return f'/pages/{number}'
""",
}

HEAD = {
    'openspec/changes/page-slug/.openspec.yaml': """
schema: spec-driven
created: 2026-01-04
goal: The address of a page is readable.
""",
    'openspec/changes/page-slug/proposal.md': """
## Why

The address of a page is a number. A reader cannot tell the pages apart.

## What Changes

- `slug` makes the last part of the address from the title.

## Out of scope

- Two pages with the same title.
""",
    'openspec/changes/page-slug/design.md': """
## Context

`address` in `pages/address.py` builds the address of a page from its number.

## Decisions

### D1: A dash for each run of other characters

`slug` writes one dash for each run of characters that are not letters or digits, and none at the ends.

## Invariants

None.

## Not covered

- A title with a character outside ASCII. The form of the title refuses it before the call.
- A title with no letter and no digit.
""",
    'openspec/changes/page-slug/specs/page-slug/spec.md': """
## ADDED Requirements

### Requirement: The slug is safe in an address

The slug SHALL hold only the letters `a` to `z`, digits and single dashes.

#### Scenario: A sign in the title

- **WHEN** `slug('Rock & Roll!')` runs
- **THEN** it returns `'rock-roll'`

#### Scenario: An underscore

- **WHEN** `slug('my_page 2')` runs
- **THEN** it returns `'my-page-2'`

### Requirement: The address ends with the slug

`address` SHALL return `/pages/` and the slug of the title.

#### Scenario: A title

- **WHEN** `address('Blue Door')` runs
- **THEN** it returns `'/pages/blue-door'`
""",
    'openspec/changes/page-slug/tasks.md': """
## 1. The slug

- [x] 1.1 Add `slug` to `pages/address.py` and use it in `address`, with a test of each scenario. Verify with `python -m pytest tests/test_address.py`. Covers: The slug is safe in an address; The address ends with the slug
""",
    'pages/address.py': """
import re


def slug(title):
    return re.sub(r'[\\W_]+', '-', title.lower()).strip('-')


def address(title):
    return f'/pages/{slug(title)}'
""",
    'tests/test_address.py': """
from pages.address import address, slug


def test_sign_in_title():
    assert slug('Rock & Roll!') == 'rock-roll'


def test_underscore():
    assert slug('my_page 2') == 'my-page-2'


def test_address():
    assert address('Blue Door') == '/pages/blue-door'
""",
}

RUNS = [(0, 'python -m pytest tests/test_address.py')]
