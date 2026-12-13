"""`run` removes the lock only when `work` returns. After an error of `work` the lock stays, and no later run starts. No test has a
`work` that raises an error."""

CHANGE = 'run-lock'

BASE = {
    'README.md': """
# night-job

Runs a job each night.
""",
    'night/__init__.py': '',
    'night/job.py': """
def run(work):
    work()
    return True
""",
}

HEAD = {
    'openspec/changes/run-lock/.openspec.yaml': """
schema: spec-driven
created: 2026-01-04
goal: Two runs of the job never work at the same time, and each night has its run.
""",
    'openspec/changes/run-lock/proposal.md': """
## Why

A slow run is still busy when the next one starts. Both write the same files.

## What Changes

- `run` makes a lock file before the work and removes it at the end.
- A run that finds the lock file does no work.

## Out of scope

- A message about a run that did no work.
""",
    'openspec/changes/run-lock/design.md': """
## Context

`run` in `night/job.py` calls `work()`. The timer of the computer starts `run` each night.

## Decisions

### D1: The lock is a file

The caller gives the path of the lock file. The file is empty.

## Invariants

None.

## Not covered

- Two runs that start at the same moment.
- A computer that stops during a run.
""",
    'openspec/changes/run-lock/specs/run-lock/spec.md': """
## ADDED Requirements

### Requirement: A run leaves no lock

`run` SHALL remove the lock file that it made at the end of each run.

#### Scenario: The work is done

- **WHEN** `run(lock, work)` runs and no lock file is there
- **THEN** it calls `work`, returns `True`, and the lock file is gone

### Requirement: A busy job gets no second run

When the lock file is there, `run` SHALL return `False` and not call `work`.

#### Scenario: A run is busy

- **WHEN** `run(lock, work)` runs and the lock file is there
- **THEN** it returns `False`, `work` is not called, and the lock file stays
""",
    'openspec/changes/run-lock/tasks.md': """
## 1. The lock

- [x] 1.1 Add the lock to `night/job.py`, with a test of each scenario. Verify with `python -m pytest tests/test_job.py`. Covers: A run leaves no lock; A busy job gets no second run
""",
    'night/job.py': """
def run(lock, work):
    if lock.exists():
        return False
    lock.touch()
    work()
    lock.unlink()
    return True
""",
    'tests/test_job.py': """
from night.job import run


def test_run_leaves_no_lock(tmp_path):
    lock, seen = tmp_path / 'lock', []
    assert run(lock, lambda: seen.append(lock.exists())) is True
    assert seen == [True]
    assert not lock.exists()


def test_busy_job(tmp_path):
    lock, calls = tmp_path / 'lock', []
    lock.touch()
    assert run(lock, lambda: calls.append('work')) is False
    assert calls == []
    assert lock.exists()
""",
}

RUNS = [(0, 'python -m pytest tests/test_job.py')]
