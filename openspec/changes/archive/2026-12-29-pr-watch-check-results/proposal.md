# Proposal

## Why

`pr_watch.py` reports check results wrongly in three ways: when all checks of the head commit pass, it prints nothing (issue 88), it stops at `merged` while a check still runs, so a later failure is lost (issue 122), and it prints `check-failed` for a run that GitHub cancelled (issue 124). The operator then relays check state by hand, which the watch exists to prevent.

## What Changes

- When every check of the head commit passed, a new line `checks-passed <head>` prints.
- A cancelled run prints no `check-failed`. A cancelled run that no later passing run replaced prints `check-cancelled <id>`.
- After `merged`, the watch follows the checks that are still pending. It prints each failure, and at the deadline `checks-unfinished <id>...`.
- The `pr-watch` skill says what the session does with each new line, and with a failure after a merge.

Out of scope: a watch journal and memory across watches (change `pr-watch-journal`), a detached watch, and the `merged` line, which stays as it is. No change must merge first. No external action is needed.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `pr-watch`: the set of printed lines, the end of the watch after a merge, and the action of the session on a check result.

## Impact

`plugins/sb-agent-skills/skills/pr-watch/scripts/pr_watch.py` and `SKILL.md`, `tests/test_pr_watch.py`. Claude Code and Codex get the same lines. No new dependency and no site value.
