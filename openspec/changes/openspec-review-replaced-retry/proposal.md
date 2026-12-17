# Proposal

This is a stub. It comes from #56. The next artifact is `clarify.md`, and the delta spec is a first draft that covers only the settled points.

## Why

A merge at the same phase, head and digest replaces the latest round. If that round was a verify retry, the merge starts from the `review.md` that the replaced retry wrote. So if the new run leaves out a grade or a matrix row, the one of the replaced retry stays.

This can hide missing work. In a trial on 2026-12-16, a retry graded each requirement `MET`. A rerun at the same head then ended `partial`, with no grade and no matrix row for one requirement. The record still showed that requirement as `MET` in round 2, held no open gap row, and got the verdict `approve-with-notes`.

## What Changes

- A merge that replaces a retry drops the grades and the matrix rows that the replaced retry wrote. The new envelopes add them again.
- If the new run leaves out a requirement or a scenario, the merge raises its gap row, as it does in a round that replaces nothing.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `openspec-review-rounds`: the merge that replaces a retry.

## To decide

- Whether a requirement that the rerun leaves out shows `not graded`, as the draft says, or the grade from before the replaced retry. `review.md` no longer holds that grade.
- Whether the runs that the replaced retry recorded in `## Verification runs` also leave.

## Out of scope

- The ledger rows of a replaced round. `undo_replaced_round` already handles them.
- A rerun of a verify pass. A pass takes each grade and each row from its own envelopes.

## Impact

- `retry_matrix` and `graded_requirements` of `review_merge.py` in `plugins/sb-agent-skills/skills/openspec-review/scripts/`.
- `tests/test_openspec_review.py`.
- No change must merge first, and no external action is needed.
