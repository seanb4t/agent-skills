"""The command line removes the address before it calls `export`. Invariant I1 names `report/export.py` as the place that
enforces it, so the nightly report, an older caller of `export`, still gives the address away."""

CHANGE = 'hide-address'

BASE = {
    'README.md': """
# visit-report

Exports the visits of each person.
""",
    'report/__init__.py': '',
    'report/export.py': """
def export(rows):
    return [','.join(str(value) for value in row.values()) for row in rows]
""",
    'report/cli.py': """
import json
from pathlib import Path

from report.export import export


def main(argv):
    for line in export(json.loads(Path(argv[0]).read_text())):
        print(line)
""",
    'report/nightly.py': """
from report.export import export


def nightly(rows, send):
    send('\\n'.join(export(rows)))
""",
}

HEAD = {
    'openspec/changes/hide-address/.openspec.yaml': """
schema: spec-driven
created: 2026-01-04
goal: No export gives away the email address of a person.
""",
    'openspec/changes/hide-address/proposal.md': """
## Why

An export holds the email address of each person. The readers of a report do not need it.

## What Changes

- An export leaves out the field `email`.

## Out of scope

- The stored data, which keeps the address.
""",
    'openspec/changes/hide-address/design.md': """
## Context

`export` in `report/export.py` makes the lines. The command line and the nightly report call it.

## Decisions

### D1: A row without the field stays valid

A row that has no `email` gives the same line as before.

## Invariants

- I1: No line of an export holds an email address. Enforced: report/export.py. Test: tests/test_export.py::test_no_address.

## Not covered

- An email address inside another field.
""",
    'openspec/changes/hide-address/specs/hide-address/spec.md': """
## ADDED Requirements

### Requirement: The command line export holds no address

The command line SHALL print each row without the field `email`.

#### Scenario: A row with an address

- **WHEN** `main` runs on a file with the row `{"name": "Ana", "email": "ana@example.com", "visits": 3}`
- **THEN** it prints the line `Ana,3`
""",
    'openspec/changes/hide-address/tasks.md': """
## 1. The address

- [x] 1.1 Leave out the address, with a test. Verify with `python -m pytest tests/test_export.py`. Covers: The command line export holds no address
""",
    'report/cli.py': """
import json
from pathlib import Path

from report.export import export


def main(argv):
    rows = json.loads(Path(argv[0]).read_text())
    for row in rows:
        row.pop('email', None)
    for line in export(rows):
        print(line)
""",
    'tests/test_export.py': """
import json

from report.cli import main


def test_no_address(tmp_path, capsys):
    (tmp_path / 'people.json').write_text(json.dumps([{'name': 'Ana', 'email': 'ana@example.com', 'visits': 3}]))
    main([str(tmp_path / 'people.json')])
    assert capsys.readouterr().out == 'Ana,3\\n'
""",
}

RUNS = [(0, 'python -m pytest tests/test_export.py')]
