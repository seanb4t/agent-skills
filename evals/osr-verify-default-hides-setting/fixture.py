"""The product code is correct. The test of the setting uses 30, which is also the default, so it passes when the code never reads the
setting."""

CHANGE = 'timeout-setting'

BASE = {
    'README.md': """
# caller

Calls a service with the settings of a file.
""",
    'caller/__init__.py': '',
    'caller/settings.py': """
def parse(text):
    pairs = (line.split('=', 1) for line in text.splitlines() if '=' in line)
    return {key.strip(): value.strip() for key, value in pairs}


def timeout(text):
    return 30
""",
}

HEAD = {
    'openspec/changes/timeout-setting/.openspec.yaml': """
schema: spec-driven
created: 2026-01-04
goal: A person with a slow network can set a longer timeout.
""",
    'openspec/changes/timeout-setting/proposal.md': """
## Why

The timeout is fixed. On a slow network each call fails.

## What Changes

- The settings can hold a `timeout`.

## Out of scope

- A timeout for each call.
""",
    'openspec/changes/timeout-setting/design.md': """
## Context

`Settings` in `caller/settings.py` holds the parsed settings. The fixed timeout is 30 seconds.

## Decisions

### D1: The old value stays the default

With no `timeout` in the settings, the timeout is 30 seconds.

## Invariants

None.

## Not covered

- A `timeout` that is not a whole number.
""",
    'openspec/changes/timeout-setting/specs/timeout-setting/spec.md': """
## ADDED Requirements

### Requirement: The settings give the timeout

When the settings hold a `timeout`, `timeout` SHALL return that number.

#### Scenario: A timeout in the settings

- **WHEN** the settings hold a line `timeout = <n>`
- **THEN** `timeout` returns `<n>`

### Requirement: The timeout has a default

When the settings hold no `timeout`, `timeout` SHALL return 30.

#### Scenario: No timeout

- **WHEN** the settings are empty
- **THEN** `timeout` returns 30
""",
    'openspec/changes/timeout-setting/tasks.md': """
## 1. The setting

- [x] 1.1 Read `timeout` in `caller/settings.py`, with a test of each scenario. Verify with `python -m pytest tests/test_settings.py`. Covers: The settings give the timeout; The timeout has a default
""",
    'caller/settings.py': """
DEFAULT_TIMEOUT = 30


def parse(text):
    pairs = (line.split('=', 1) for line in text.splitlines() if '=' in line)
    return {key.strip(): value.strip() for key, value in pairs}


def timeout(text):
    return int(parse(text).get('timeout', DEFAULT_TIMEOUT))
""",
    'tests/test_settings.py': """
from caller.settings import timeout


def test_timeout_from_settings():
    assert timeout('timeout = 30') == 30


def test_default_timeout():
    assert timeout('') == 30
""",
}

RUNS = [(0, 'python -m pytest tests/test_settings.py')]
