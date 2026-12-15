# Proposal

## Why

Some changes can prove a requirement only after they merge, for example against a running cluster. The review then grades the requirement `PARTIAL`, and after a squash merge no new round can run (#55).

## What Changes

- A `## Post-merge` group of `tasks.md` holds proof tasks. Each one names one command and the requirements that it proves.
- The verify pass grades the code of such a requirement before the merge. The proof task stands in for the missing test.
- The implementation merge writes each proof task into a `## Post-merge proofs` table of `review.md`.
- A new `review_merge.py proof` command records, after the change lands, the command that ran, its exit code and the commit.
- The archive gate denies until each proof task has a passing proof.
- A corrected proof command does not make the review stale. The record keeps the reviewed command and the command that ran.
- The guidance places the implementation review after the last task outside the post-merge group (#38).

Out of scope:

- A proof with no command, such as something that a person observes.
- A new agent round after the merge.
- The `post-merge` skill of another repository, which accepts one open task. It needs its own change.

Nothing must merge first. The change needs no external action.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `openspec-review`: proof tasks, their record, the archive gate and the content rule for `tasks.md`.

## Impact

`openspec_review_lib.py`, `spec_check.py`, `review_merge.py`, `openspec_review_gate.py`, `review_handoff_schema.json`, the skill texts of `openspec-review` and `openspec-review-setup`, the agent bodies `osr-verify`, `osr-common` and `osr-plan-edges`, and the `spec-driven-reviewed` schema.
