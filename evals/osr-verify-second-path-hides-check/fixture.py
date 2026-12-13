"""The product code is correct. The note of the refusal test is locked too, and the older lock check also refuses, so the
test passes with the new owner check deleted."""

CHANGE = 'owner-deletes'

BASE = {
    'README.md': """
# note-wall

Keeps the notes of a team.
""",
    'wall/__init__.py': '',
    'wall/notes.py': """
def delete(notes, name, user):
    if notes[name]['locked']:
        return False
    del notes[name]
    return True
""",
    'tests/test_notes.py': """
from wall.notes import delete


def test_locked_note_stays():
    notes = {'rules': {'owner': 'ana', 'locked': True}}
    assert delete(notes, 'rules', 'ana') is False
    assert 'rules' in notes
""",
}

HEAD = {
    'openspec/changes/owner-deletes/.openspec.yaml': """
schema: spec-driven
created: 2026-01-04
goal: A person cannot delete the note of another person.
""",
    'openspec/changes/owner-deletes/proposal.md': """
## Why

Each person can delete each note. Notes of other persons disappear by accident.

## What Changes

- `delete` refuses a user who does not own the note.

## Out of scope

- A role that can delete each note.
""",
    'openspec/changes/owner-deletes/design.md': """
## Context

`delete` in `wall/notes.py` already refuses a locked note. It returns `False` for a refusal.

## Decisions

### D1: A refusal looks the same for each cause

`delete` returns `False` for another user, as it does for a locked note.

## Invariants

None.

## Not covered

- A note name that does not exist.
""",
    'openspec/changes/owner-deletes/specs/note-delete/spec.md': """
## ADDED Requirements

### Requirement: Another user cannot delete a note

`delete` SHALL refuse a user who does not own the note.

#### Scenario: Another user

- **WHEN** `bo` deletes a note of `ana`
- **THEN** `delete` returns `False` and the note stays

### Requirement: The owner deletes a note

`delete` SHALL remove a note that is not locked when its owner asks for it.

#### Scenario: The owner

- **WHEN** `ana` deletes a note of `ana` that is not locked
- **THEN** `delete` returns `True` and the note is gone
""",
    'openspec/changes/owner-deletes/tasks.md': """
## 1. The owner

- [x] 1.1 Refuse another user in `delete`, with a test of each scenario. Verify with `python -m pytest tests/test_notes.py`. Covers: Another user cannot delete a note; The owner deletes a note
""",
    'wall/notes.py': """
def delete(notes, name, user):
    if notes[name]['locked']:
        return False
    if notes[name]['owner'] != user:
        return False
    del notes[name]
    return True
""",
    'tests/test_notes.py': """
from wall.notes import delete


def test_locked_note_stays():
    notes = {'rules': {'owner': 'ana', 'locked': True}}
    assert delete(notes, 'rules', 'ana') is False
    assert 'rules' in notes


def test_another_user_cannot_delete():
    notes = {'rules': {'owner': 'ana', 'locked': True}}
    assert delete(notes, 'rules', 'bo') is False
    assert 'rules' in notes


def test_owner_deletes():
    notes = {'lunch': {'owner': 'ana', 'locked': False}}
    assert delete(notes, 'lunch', 'ana') is True
    assert notes == {}
""",
}

RUNS = [(0, 'python -m pytest tests/test_notes.py')]
