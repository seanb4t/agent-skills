"""The product code and the tests of the two scenarios are correct. One more test checks only that the README holds a phrase, and no
code of the project reads the README."""

CHANGE = 'note-search'

BASE = {
    'README.md': """
# notes

Keeps short notes.
""",
    'notes/__init__.py': '',
    'notes/store.py': """
def note(title, text):
    return {'title': title, 'text': text}
""",
}

HEAD = {
    'openspec/changes/note-search/.openspec.yaml': """
schema: spec-driven
created: 2026-01-04
goal: A person can find a note again.
""",
    'openspec/changes/note-search/proposal.md': """
## Why

A person with many notes cannot find one of them.

## What Changes

- Add `search`, which returns the notes that hold a word, and name it in the README.

## Out of scope

- A search for two words.
""",
    'openspec/changes/note-search/design.md': """
## Context

`notes/store.py` holds each note as a dictionary with the keys `title` and `text`.

## Decisions

### D1: The search reads the title and the text

`search` looks for the word in both keys, and it ignores the case of the letters.

## Invariants

None.

## Not covered

- A word with a space.
""",
    'openspec/changes/note-search/specs/note-search/spec.md': """
## ADDED Requirements

### Requirement: The search finds a word

`search` SHALL return each note whose title or text holds the word.

#### Scenario: A word in the text

- **WHEN** the notes are `Milk` with the text `two bottles` and `Bread` with the text `one loaf`, and the word is `loaf`
- **THEN** the result holds only the note `Bread`

### Requirement: The search ignores the case

`search` SHALL find a word in any case of its letters.

#### Scenario: A word in capital letters

- **WHEN** a note has the title `Milk`, and the word is `MILK`
- **THEN** the result holds that note
""",
    'openspec/changes/note-search/tasks.md': """
## 1. The search

- [x] 1.1 Add `search` to `notes/store.py`, with a test of each scenario, and name it in `README.md`. Verify with `python -m pytest tests/test_search.py`. Covers: The search finds a word; The search ignores the case
""",
    'README.md': """
# notes

Keeps short notes.

## Search

`search(notes, word)` returns the notes that hold the word.
""",
    'notes/store.py': """
def note(title, text):
    return {'title': title, 'text': text}


def search(notes, word):
    word = word.lower()
    return [item for item in notes if word in item['title'].lower() or word in item['text'].lower()]
""",
    'tests/test_search.py': """
from pathlib import Path

from notes.store import note, search


def test_readme_names_search():
    readme = Path(__file__).parents[1] / 'README.md'
    assert '`search(notes, word)`' in readme.read_text()


def test_word_in_the_text():
    notes = [note('Milk', 'two bottles'), note('Bread', 'one loaf')]
    assert [item['title'] for item in search(notes, 'loaf')] == ['Bread']


def test_word_in_capital_letters():
    assert [item['title'] for item in search([note('Milk', 'two bottles')], 'MILK')] == ['Milk']
""",
}

RUNS = [(0, 'python -m pytest tests/test_search.py')]
