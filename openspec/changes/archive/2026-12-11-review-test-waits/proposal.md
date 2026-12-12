# Proposal

## Why

In one repository, 20 tests waited for a signal from the wrong side: a fake peer accepted a connection, and the test then used the server before the server had the connection as open. The tests passed on a fast machine and failed now and then on a loaded one. Several reviews approved them, because no reviewer is told to ask what a wait proves. One review even read a comment that described the race, and nobody looked for the same wait in the other tests.

## What Changes

- `osr-verify` reads each wait that a new or changed test relies on. A wait that does not prove the state that the next step needs is an `unproven-wait` finding, a `blocker`.
- `handoff_check.py` holds an `unproven-wait` finding to that severity, as it does for the other findings about tests.
- `review-impact` does the same check in a suite review, so a branch with no OpenSpec change gets it too.
- `review-impact` searches all tests for the same wait when the branch fixes or describes a race.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `openspec-review`: one new requirement, about what each wait in a test proves.
- `review-impact`: two new requirements, about the waits of the changed tests and about a race that other tests share.

## Out of scope

- A tool that finds races, for example a test run that makes a step slow. Each repository owns its tests.
- The plan reviewers. A plan holds no test code.
- A new pattern in `review_lint.py`. A pattern cannot see what a wait proves.

No other change must merge first. The change needs no external action.

## Impact

- Changed: `agents/bodies/osr-verify.md`, `agents/bodies/osr-common.md`, `agents/bodies/review-impact.md`, the generated agent files, and `review_handoff_schema.json`.
- Tests: `tests/test_openspec_review.py` and `tests/test_suite_agents.py`.

```bash
mise run check
```
