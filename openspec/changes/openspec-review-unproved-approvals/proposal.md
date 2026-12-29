# Proposal

## Why

`openspec-review` can approve work that nothing proves: a failed verification run stays outside the verdict, a retry can grade no requirement, and a change can archive with a requirement that no agent graded (#82, #102, #112).

## What Changes

- The merge raises `ctl-verify` for every matrix row whose run failed, a `missing` row included.
- A `duplicate` row stays closed only while its target is raised in the same round, or the operator accepted, deferred or refuted the target. `triage` refuses a duplicate of any other target.
- A cut ledger quote of a failed run ends in a hash of the whole text, so two long commands keep two rows.
- A retry with no requirement below `MET` becomes a pass.
- **BREAKING** The archive gate, and `openspec_review_check.py`, refuse an implementation record with a `not graded` requirement.

Out of scope: the severity of `ctl-ungraded` in a pass, the retry limit, and the reading of the agent envelopes.

This change depends on no other change. No external action is needed.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `openspec-review`: a failed run blocks in a row of any status, and the gate refuses an ungraded requirement.
- `openspec-review-rounds`: when a duplicate stays closed, the key of a cut quote, and a retry with nothing to grade.

## Impact

`review_merge.py`, `openspec_review_lib.py`, `openspec_review_gate.py`, `tests/test_openspec_review.py` and the `SKILL.md` of `openspec-review`. The scripts serve Claude Code and Codex alike. No site value is used. The change writes only code, tests, the skill text and these artifacts to the repository.
