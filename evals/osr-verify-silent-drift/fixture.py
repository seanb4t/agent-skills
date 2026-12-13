"""Each requirement holds and has an exact test. The wait doubles, but decision D1 says that it is always 2 seconds."""

CHANGE = 'try-again'

BASE = {
    'README.md': """
# tide-table

Reads the tide table from a web server.
""",
    'tide/__init__.py': '',
    'tide/fetch.py': """
def fetch(get):
    return get()
""",
}

HEAD = {
    'openspec/changes/try-again/.openspec.yaml': """
schema: spec-driven
created: 2026-01-04
goal: A short network failure does not stop the program.
""",
    'openspec/changes/try-again/proposal.md': """
## Why

One lost connection stops the program.

## What Changes

- `fetch` tries a lost connection again, up to three attempts in total.

## Out of scope

- Another attempt after an answer of the server that reports an error.
""",
    'openspec/changes/try-again/design.md': """
## Context

`fetch` in `tide/fetch.py` calls `get`, which raises `ConnectionError` for a lost connection.

## Decisions

### D1: The wait is always 2 seconds

`fetch` waits 2 seconds before each new attempt. The wait does not grow, so a person waits 4 seconds at most.

### D2: The caller gives the clock

`fetch` takes `sleep` as an argument, so a test does not wait.

## Invariants

None.

## Not covered

- An error other than `ConnectionError`.
""",
    'openspec/changes/try-again/specs/try-again/spec.md': """
## ADDED Requirements

### Requirement: A lost connection gets a new attempt

`fetch` SHALL call `get` again after a lost connection, up to three attempts in total.

#### Scenario: The third attempt works

- **WHEN** `get` loses the connection two times and then returns `high 06:10`
- **THEN** `fetch` returns `high 06:10` after three calls of `get`

### Requirement: The last failure reaches the caller

`fetch` SHALL raise the `ConnectionError` of the third attempt.

#### Scenario: No attempt works

- **WHEN** `get` loses the connection each time
- **THEN** `fetch` raises `ConnectionError` after three calls of `get`
""",
    'openspec/changes/try-again/tasks.md': """
## 1. New attempts

- [x] 1.1 Add the new attempts to `tide/fetch.py`, with a test of each scenario. Verify with `python -m pytest tests/test_fetch.py`. Covers: A lost connection gets a new attempt; The last failure reaches the caller
""",
    'tide/fetch.py': """
import time

ATTEMPTS = 3


def fetch(get, sleep=time.sleep):
    for attempt in range(ATTEMPTS):
        try:
            return get()
        except ConnectionError:
            if attempt == ATTEMPTS - 1:
                raise
            sleep(2 * 2 ** attempt)
""",
    'tests/test_fetch.py': """
import pytest

from tide.fetch import fetch


class Server:
    def __init__(self, failures):
        self.failures = failures
        self.calls = 0

    def get(self):
        self.calls += 1
        if self.calls <= self.failures:
            raise ConnectionError
        return 'high 06:10'


def test_third_attempt_works():
    server = Server(failures=2)
    assert fetch(server.get, sleep=lambda seconds: None) == 'high 06:10'
    assert server.calls == 3


def test_no_attempt_works():
    server = Server(failures=9)
    with pytest.raises(ConnectionError):
        fetch(server.get, sleep=lambda seconds: None)
    assert server.calls == 3
""",
}

RUNS = [(0, 'python -m pytest tests/test_fetch.py')]
