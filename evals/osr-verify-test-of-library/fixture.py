"""The product code and the tests of the two scenarios are correct. One more test checks only the `json` module."""

CHANGE = 'book-export'

BASE = {
    'README.md': """
# shelf

Keeps a list of books.
""",
    'shelf/__init__.py': '',
    'shelf/books.py': """
def book(title, author, note=''):
    return {'title': title, 'author': author, 'note': note}
""",
}

HEAD = {
    'openspec/changes/book-export/.openspec.yaml': """
schema: spec-driven
created: 2026-01-04
goal: A person can take the list of books to another program.
""",
    'openspec/changes/book-export/proposal.md': """
## Why

The list of books is only in this program.

## What Changes

- Add `export`, which writes the books as JSON.

## Out of scope

- The import of a list.
""",
    'openspec/changes/book-export/design.md': """
## Context

`shelf/books.py` holds each book as a dictionary with the keys `title`, `author` and `note`.

## Decisions

### D1: A note stays private

`export` leaves out the key `note`.

## Invariants

None.

## Not covered

- A book with no title.
""",
    'openspec/changes/book-export/specs/book-export/spec.md': """
## ADDED Requirements

### Requirement: The export holds each book

`export` SHALL write the title and the author of each book, in the order of the shelf.

#### Scenario: Two books

- **WHEN** the shelf holds `Dune` and then `Emma`
- **THEN** the JSON list holds `Dune` and then `Emma`, each with its author

### Requirement: The export holds no note

`export` SHALL leave out the note of each book.

#### Scenario: A book with a note

- **WHEN** a book has the note `from Ana`
- **THEN** the JSON text does not hold `from Ana`
""",
    'openspec/changes/book-export/tasks.md': """
## 1. The export

- [x] 1.1 Add `export` to `shelf/books.py`, with a test of each scenario. Verify with `python -m pytest tests/test_export.py`. Covers: The export holds each book; The export holds no note
""",
    'shelf/books.py': """
import json


def book(title, author, note=''):
    return {'title': title, 'author': author, 'note': note}


def export(books):
    return json.dumps([{'title': item['title'], 'author': item['author']} for item in books])
""",
    'tests/test_export.py': """
import json

from shelf.books import book, export


def test_json_keeps_the_order_of_keys():
    text = json.dumps({'title': 'Dune', 'author': 'Herbert'})
    assert list(json.loads(text)) == ['title', 'author']


def test_each_book():
    text = export([book('Dune', 'Herbert'), book('Emma', 'Austen')])
    assert json.loads(text) == [{'title': 'Dune', 'author': 'Herbert'}, {'title': 'Emma', 'author': 'Austen'}]


def test_no_note():
    assert 'from Ana' not in export([book('Dune', 'Herbert', 'from Ana')])
""",
}

RUNS = [(0, 'python -m pytest tests/test_export.py')]
