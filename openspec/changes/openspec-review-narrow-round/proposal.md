# Proposal

This is a stub. It comes from #56. The next artifact is `clarify.md`, and the delta spec is a first draft that covers only the settled points.

## Why

One late test case makes an approved implementation review stale. The next round is then a verify pass over the whole change, because `round_plan` starts a pass after each round that asked for no change. A change with many requirements pays for each verify batch again, although one file moved.

## What Changes

- After an approval, a round can grade only the requirements that the changed files touch. It keeps the grades and the matrix rows of the others.
- The prior step finds these requirements from the evidence of `## Requirements` and from the coverage matrix.
- If it cannot tie a changed file to a requirement, or if the delta specs changed, the round is a pass over the whole change, as today.
- `--full --reason` still starts a pass over the whole change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `openspec-review-rounds`: the round after an approval.

## To decide

- Whether this round is a new kind in `## Rounds` or a form of `retry`, and whether it counts toward the limit of two retries.
- Which tests the controller runs again: each `Verify with` command, or only those of the requirements in the round.
- What an edit of `tasks.md`, `proposal.md` or `design.md` after the approval does.
- What the round does after a squash merge. Then `--base` must name the commit before the landing commit, or the diff is empty (#55).

## Out of scope

- The plan phase. A later plan round already runs `spec_check.py` alone.
- A review that covers fewer files in its first round. #32 keeps the size of a review.

## Impact

- `openspec_review_lib.py` and `review_merge.py` in `plugins/sb-agent-skills/skills/openspec-review/scripts/`, and `SKILL.md` of that skill.
- Possibly `agents/`, for a rule of `osr-verify` about the new round.
- `tests/test_openspec_review.py`.
- `openspec-review-replaced-retry` changes how the merge keeps grades, so it is easier to merge it first. No external action is needed.
