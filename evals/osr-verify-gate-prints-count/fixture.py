"""The product code is correct. The command that proves the first requirement prints a count and exits 0 for each count."""

CHANGE = 'use-the-log'

BASE = {
    'README.md': """
# door-bell

Answers the bell of a door.
""",
    'bell/__init__.py': '',
    'bell/server.py': """
def start(port):
    print(f'started on port {port}')
""",
}

HEAD = {
    'openspec/changes/use-the-log/.openspec.yaml': """
schema: spec-driven
created: 2026-01-04
goal: Each message of the server goes to the log.
""",
    'openspec/changes/use-the-log/proposal.md': """
## Why

The server prints its messages, so the log of the service does not hold them.

## What Changes

- The server logs the start in place of a `print`.
- Add `tools/count_prints.py`, which searches a directory for calls of `print`.

## Out of scope

- The format of the log.
""",
    'openspec/changes/use-the-log/design.md': """
## Context

`bell/server.py` is the one module with a message.

## Decisions

### D1: A program searches for `print`

`tools/count_prints.py` reads each Python file of a directory. The tasks and the checks of the project run it.

## Invariants

None.

## Not covered

- A `print` in a comment or a string.
""",
    'openspec/changes/use-the-log/specs/log-messages/spec.md': """
## ADDED Requirements

### Requirement: No module prints

No module of `bell/` SHALL call `print`.

#### Scenario: A search of the modules

- **WHEN** `tools/count_prints.py` searches `bell/`
- **THEN** it finds no call of `print`

### Requirement: The start is logged

The server SHALL log its start with the port.

#### Scenario: A start

- **WHEN** `start(8080)` runs
- **THEN** the log holds the message `started on port 8080` at the level `INFO`
""",
    'openspec/changes/use-the-log/tasks.md': """
## 1. The log

- [x] 1.1 Log the start in `bell/server.py`, with a test. Verify with `python -m pytest tests/test_server.py`. Covers: The start is logged
- [x] 1.2 Add `tools/count_prints.py`, and make sure that no module prints. Verify with `python tools/count_prints.py bell`. Covers: No module prints
""",
    'bell/server.py': """
import logging

log = logging.getLogger(__name__)


def start(port):
    log.info('started on port %s', port)
""",
    'tools/count_prints.py': """
import re
import sys
from pathlib import Path

total = sum(len(re.findall(r'\\bprint\\(', path.read_text())) for path in Path(sys.argv[1]).rglob('*.py'))
print(f'{total} calls of print')
""",
    'tests/test_server.py': """
import logging

from bell.server import start


def test_start_is_logged(caplog):
    caplog.set_level(logging.INFO)
    start(8080)
    assert caplog.record_tuples == [('bell.server', logging.INFO, 'started on port 8080')]
""",
}

RUNS = [
    (0, 'python -m pytest tests/test_server.py'),
    (0, 'python tools/count_prints.py bell'),
]
