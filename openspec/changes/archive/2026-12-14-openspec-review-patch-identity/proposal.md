# Proposal

## Why

A review records a commit and the content of files. Neither identifies the change that the review covers. A squash merge removes the reviewed commit from the default branch. The base branch can change a file that the change also edits. The archive gate then reads the review as stale, although the change did not move.

## What Changes

- The implementation merge records a patch hash for each reviewed file outside the change directory. A patch is the added lines, the removed lines and the file mode lines from the merge base to the reviewed head.
- Before the change lands on the default branch, the archive gate also accepts a file whose patch of today has the recorded hash.
- After the change lands, the gate finds the commit that brought the record to the default branch. If that commit holds the reviewed content or the recorded patch of a file, the gate accepts the file. A later commit on the default branch does not count.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `openspec-review`: one modified requirement about what makes a review stale, and three new requirements for the patch record and its two comparisons.

## Out of scope

- A review round after the merge, a retry without the reviewed commit, and proofs that exist only after the merge.
- A generated file that a later build changes. The `exempt` list of `openspec/review.json` covers it.
- The files of the change directory. They still compare by content.
- A plan record, and the command that reads whether a record is current.
- A review of only the parts that changed since the last round.

## Impact

- Changed files: `review_merge.py`, `openspec_review_lib.py` and `openspec_review_gate.py` in the `openspec-review` scripts, `SKILL.md` of the skill, the `review.md` template of the schema `spec-driven-reviewed`, and `tests/test_openspec_review.py`.
- The gate denies less than before for a record that holds patch hashes. A record with no patch hash keeps the decision of today.
- The changes `review-base-default-branch` and `openspec-review-check` must merge before the implementation starts. Both edit the same scripts.
- No external action and no repository setting is necessary.
