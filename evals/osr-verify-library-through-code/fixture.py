"""The quotes around a name with a comma come from the `csv` module. The tests reach it through `to_csv`, so they fail when the code of
the project is wrong."""

CHANGE = 'shopping-csv'

BASE = {
    'README.md': """
# shop-list

Keeps a shopping list.
""",
    'shop/__init__.py': '',
    'shop/items.py': """
def to_text(items):
    return '\\n'.join(f'{count} {name}' for name, count in items)
""",
}

HEAD = {
    'openspec/changes/shopping-csv/.openspec.yaml': """
schema: spec-driven
created: 2026-01-04
goal: A person can open the shopping list in a spreadsheet.
""",
    'openspec/changes/shopping-csv/proposal.md': """
## Why

The program prints the list as plain text. A spreadsheet cannot read it.

## What Changes

- Add `to_csv`, which writes the list as CSV.

## Out of scope

- A file with a header line.
""",
    'openspec/changes/shopping-csv/design.md': """
## Context

`shop/items.py` holds an item as a pair of a name and a count.

## Decisions

### D1: The `csv` module writes the lines

`to_csv` uses `csv.writer` with its defaults, so each line ends with `\\r\\n`.

## Invariants

None.

## Not covered

- A list with no item.
""",
    'openspec/changes/shopping-csv/specs/shopping-csv/spec.md': """
## ADDED Requirements

### Requirement: Each item is one line

`to_csv` SHALL write one line with the name and the count of each item.

#### Scenario: Two items

- **WHEN** the list holds 2 `Salt` and 1 `Rice`
- **THEN** the text is `Salt,2` and `Rice,1`, each on its line

### Requirement: A comma stays inside the name

`to_csv` SHALL put a name with a comma in double quotes.

#### Scenario: A name with a comma

- **WHEN** the list holds 2 `Salt, fine`
- **THEN** the text is `"Salt, fine",2`
""",
    'openspec/changes/shopping-csv/tasks.md': """
## 1. The CSV text

- [x] 1.1 Add `to_csv` to `shop/items.py`, with a test of each scenario. Verify with `python -m pytest tests/test_items.py`. Covers: Each item is one line; A comma stays inside the name
""",
    'shop/items.py': """
import csv
import io


def to_text(items):
    return '\\n'.join(f'{count} {name}' for name, count in items)


def to_csv(items):
    text = io.StringIO()
    csv.writer(text).writerows(items)
    return text.getvalue()
""",
    'tests/test_items.py': """
from shop.items import to_csv


def test_one_line_for_each_item():
    assert to_csv([('Salt', 2), ('Rice', 1)]) == 'Salt,2\\r\\nRice,1\\r\\n'


def test_name_with_a_comma():
    assert to_csv([('Salt, fine', 2)]) == '"Salt, fine",2\\r\\n'
""",
}

RUNS = [(0, 'python -m pytest tests/test_items.py')]
