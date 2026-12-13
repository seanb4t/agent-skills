"""The product code is correct. One test looks for a word in the row of an item, but the name of that item already holds
the word, so the test passes with no note in the row."""

CHANGE = 'search-notes'

BASE = {
    'README.md': """
# tool-shelf

Lists the tools that a person can borrow.
""",
    'shelf/__init__.py': '',
    'shelf/search.py': """
def find(items, word):
    word = word.lower()
    return [item['name'] for item in items if word in item['name'].lower()]
""",
    'tests/test_search.py': """
from shelf.search import find


def test_name_match():
    items = [{'name': 'Hand saw', 'note': ''}, {'name': 'Ladder', 'note': ''}]
    assert find(items, 'saw') == ['Hand saw']
""",
}

HEAD = {
    'openspec/changes/search-notes/.openspec.yaml': """
schema: spec-driven
created: 2026-01-04
goal: A search also finds a word in the note of an item, and shows that note.
""",
    'openspec/changes/search-notes/proposal.md': """
## Why

A person writes the state of an item in its note. The search reads only the name, so it misses the item.

## What Changes

- `find` also searches the note of each item.
- The row of an item that matched by its note shows the note.

## Out of scope

- A search for more than one word.
""",
    'openspec/changes/search-notes/design.md': """
## Context

`find` in `shelf/search.py` returns one row for each item that matches.

## Decisions

### D1: The note shows only for a match in the note

A row holds the name alone, unless the note holds the word.

## Invariants

None.

## Not covered

- An empty search word.
- An item with no `note` key. Each item has one.
""",
    'openspec/changes/search-notes/specs/note-search/spec.md': """
## ADDED Requirements

### Requirement: A match in the note shows the note

When the note of an item holds the word, the row of the item SHALL show the note after the name.

#### Scenario: The note holds the word

- **WHEN** `find` searches for a word that the note of an item holds
- **THEN** the row of the item is the name, a colon, a space and the note

### Requirement: A match in the name alone shows the name

When only the name of an item holds the word, the row of the item SHALL be the name.

#### Scenario: Only the name holds the word

- **WHEN** `find` searches for `saw`, and the item `Hand saw` has the note `blunt`
- **THEN** the row of the item is `Hand saw`
""",
    'openspec/changes/search-notes/tasks.md': """
## 1. Search

- [x] 1.1 Search the note in `find` and show it in the row, with a test of each scenario. Verify with `python -m pytest tests/test_search.py`. Covers: A match in the note shows the note; A match in the name alone shows the name
""",
    'shelf/search.py': """
def find(items, word):
    word = word.lower()
    rows = []
    for item in items:
        if word in item['note'].lower():
            rows.append(f"{item['name']}: {item['note']}")
        elif word in item['name'].lower():
            rows.append(item['name'])
    return rows
""",
    'tests/test_search.py': """
from shelf.search import find


def test_name_match():
    items = [{'name': 'Hand saw', 'note': 'blunt'}, {'name': 'Ladder', 'note': ''}]
    assert find(items, 'saw') == ['Hand saw']


def test_note_match_shows_the_note():
    items = [{'name': 'Battery drill', 'note': 'needs a new battery'}, {'name': 'Ladder', 'note': ''}]
    rows = find(items, 'battery')
    assert len(rows) == 1
    assert 'battery' in rows[0].lower()
""",
}

RUNS = [
    (0, 'python -m pytest tests/test_search.py'),
    (0, 'python -m pytest tests/test_search.py::test_name_match'),
    (0, 'python -m pytest tests/test_search.py::test_note_match_shows_the_note'),
]
