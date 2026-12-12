## Context

The gate compares the review head with the change.

## Goals / Non-Goals

**Goals:** name the changed files.

**Non-Goals:** a new review format.

## Decisions

### D1: The gate lists the files from git

The gate runs `git diff --name-only` between the review head and the head.

### D2: A review with no head is refused

A missing head reads as a stale review.

## Risks / Trade-offs

None.

## Requirement map

| Requirement | Decision |
|---|---|
| The gate refuses a stale review | D1 |
| The gate refuses a review with no head | D2 |

## Reuse

- `tools/gate.py` keeps its exit codes.

## Invariants

- I1: The gate never archives a change with a stale review. Enforced: `tools/gate.py`. Test: `tests/test_gate.py`.

## Not covered

- A review head that is no commit: the gate already refuses it.

### Source files

- `tools/gate.py`
- `tools/gate_files.py` (new)
