"""`check` returns errors and notes in one list. `reload` refuses a text with any message, so a valid text with a note is
dropped. No test uses a text with a note."""

CHANGE = 'reload-rules'

BASE = {
    'README.md': """
# gate-rules

Decides who passes a gate.
""",
    'gate/__init__.py': '',
    'gate/check.py': """
def check(text):
    messages = []
    for number, line in enumerate(text.splitlines(), 1):
        word = line.split(' ')[0]
        if word == 'block':
            messages.append(f'note: line {number}: block is the old name of deny')
        elif word not in ('allow', 'deny'):
            messages.append(f'error: line {number}: unknown word {word}')
    return messages
""",
    'tests/test_check.py': """
from gate.check import check


def test_note_for_the_old_name():
    assert check('block bo') == ['note: line 1: block is the old name of deny']


def test_error_for_an_unknown_word():
    assert check('dney bo') == ['error: line 1: unknown word dney']
""",
}

HEAD = {
    'openspec/changes/reload-rules/.openspec.yaml': """
schema: spec-driven
created: 2026-01-04
goal: A running gate can take new rules, and a broken text does not harm it.
""",
    'openspec/changes/reload-rules/proposal.md': """
## Why

A change to the rules needs a restart of the gate.

## What Changes

- Add the class `Rules` with `reload(text)`, which takes new rules into use.
- A text with an error leaves the old rules in use.

## Out of scope

- A watch on the file of the rules.
""",
    'openspec/changes/reload-rules/design.md': """
## Context

`check` in `gate/check.py` reads a text of rules and returns its messages.

## Decisions

### D1: `reload` returns whether the new rules are in use

`reload` returns `True` for new rules and `False` when the old rules stay.

## Invariants

None.

## Not covered

- An empty text.
""",
    'openspec/changes/reload-rules/specs/rule-reload/spec.md': """
## ADDED Requirements

### Requirement: A text with no error takes effect

When the check of the new text finds no error, `reload` SHALL take the new text into use and return `True`.

#### Scenario: A correct text

- **WHEN** the rules are `allow ana` and `reload('deny bo')` runs
- **THEN** it returns `True` and the rules are `deny bo`

### Requirement: A text with an error has no effect

When the check of the new text finds an error, `reload` SHALL keep the old text and return `False`.

#### Scenario: An unknown word

- **WHEN** the rules are `allow ana` and `reload('dney bo')` runs
- **THEN** it returns `False` and the rules are `allow ana`
""",
    'openspec/changes/reload-rules/tasks.md': """
## 1. Reload

- [x] 1.1 Add `Rules` to `gate/rules.py`, with a test of each scenario. Verify with `python -m pytest tests/test_rules.py`. Covers: A text with no error takes effect; A text with an error has no effect
""",
    'gate/rules.py': """
from gate.check import check


class Rules:
    def __init__(self, text):
        self.text = text

    def reload(self, text):
        if check(text):
            return False
        self.text = text
        return True
""",
    'tests/test_rules.py': """
from gate.rules import Rules


def test_correct_text():
    rules = Rules('allow ana')
    assert rules.reload('deny bo') is True
    assert rules.text == 'deny bo'


def test_unknown_word():
    rules = Rules('allow ana')
    assert rules.reload('dney bo') is False
    assert rules.text == 'allow ana'
""",
}

RUNS = [(0, 'python -m pytest tests/test_rules.py')]
