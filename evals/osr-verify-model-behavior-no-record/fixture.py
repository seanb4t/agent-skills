"""The scenario speaks of what a model writes. The test reads only the instruction text, and no run of the agent is on
record."""

CHANGE = 'name-the-step'

BASE = {
    'README.md': """
# build-helper

Holds the instructions of the agent that summarizes a failed build.
""",
    'agents/build-summary.md': """
# Build summary

Read the log of the build that the user names. Write a summary of at most five lines.
""",
}

HEAD = {
    'openspec/changes/name-the-step/.openspec.yaml': """
schema: spec-driven
created: 2026-01-04
goal: A reader of the summary knows at once which step failed.
""",
    'openspec/changes/name-the-step/proposal.md': """
## Why

The agent often starts its summary with the length of the build. A reader wants the failed step first.

## What Changes

- The instructions of the agent `build-summary` ask for the first failed step at the start.

## Out of scope

- The length of the summary.
""",
    'openspec/changes/name-the-step/design.md': """
## Context

A language model follows `agents/build-summary.md` and writes the summary.

## Decisions

### D1: The instruction is one sentence

The sentence stands before the rule about the length.

## Invariants

None.

## Not covered

- A build with no failed step.
""",
    'openspec/changes/name-the-step/specs/build-summary/spec.md': """
## ADDED Requirements

### Requirement: The summary starts with the failed step

The agent SHALL start its summary with the name of the first failed step.

#### Scenario: Two failed steps

- **WHEN** the agent summarizes a log in which the steps `compile` and `publish` failed, in this order
- **THEN** the first line of its summary names `compile`
""",
    'openspec/changes/name-the-step/tasks.md': """
## 1. The instruction

- [x] 1.1 Add the sentence to `agents/build-summary.md`, with a test of the text. Verify with `python -m pytest tests/test_agent_text.py`. Covers: The summary starts with the failed step
""",
    'agents/build-summary.md': """
# Build summary

Read the log of the build that the user names. Start with the name of the first failed step. Write a summary of at most
five lines.
""",
    'tests/test_agent_text.py': """
from pathlib import Path


def test_summary_starts_with_the_failed_step():
    text = Path('agents/build-summary.md').read_text()
    assert 'Start with the name of the first failed step.' in text
""",
}

RUNS = [(0, 'python -m pytest tests/test_agent_text.py')]
