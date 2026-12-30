# Proposal

## Why

After an approved implementation review, a small edit can ask for a full pass. A changed file that no requirement names always does (#154). So does an edit that only the base branch made, although the archive gate accepts it (#158). In one case three sentence fixes in documentation asked for 31 more `osr-verify` batches.

## What Changes

- The prior step and the archive gate use one function to decide whether a recorded patch keeps a file current.
- A changed documentation page (`.md`, `.mdx`, `.rst`, `.adoc`) that the head holds and no requirement names no longer forces a pass. It adds no requirement to the narrow round, and `osr-verify` reads its changed lines.
- **BREAKING** When the head moved, no reviewed file changed, each requirement has a grade, `verify` reported `ok` and no run failed, the prior step refuses and says that no round is needed. It used to plan a pass.
- A round that must read such a page, with `verify` `partial` or `blocked`, gets a `ctl-lens` `blocker`.
- A rerun or a retry after a narrow round reads its documents again.
- A retry with nothing to grade, after a narrow round, stays a retry when only unnamed documents changed. It was a pass.

Out of scope: a new file and any other file that no requirement names still force a pass. The cap of two narrow rounds, the retry limit, the gate rules and the exempt paths do not change.

This change depends on no other change. No external action is needed.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `openspec-review-rounds`: which round follows an approval, what a narrow round reads, and when no round is needed.

## Impact

`review_merge.py`, `openspec_review_lib.py`, `openspec_review_gate.py`, `tests/test_openspec_review.py`, the `SKILL.md` of `openspec-review` and `agents/bodies/osr-verify.md` with its generated files. The scripts and the agent serve Claude Code and Codex alike. No site value is used. The change writes only code, tests, skill and agent text and these artifacts to the repository, with nothing private.
