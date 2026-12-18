# Proposal

This change does the item "One late test case makes an `openspec-review` approval stale" of #56. The exploration in `explore.md` holds the decisions.

## Why

One late commit makes an approved implementation review stale, and the archive gate then refuses. The next round is a verify pass over the whole change, because `round_plan` starts a pass after each round that asked for no change. A change with many requirements pays for each verify batch again, although one file moved.

## What Changes

- After an approval, a round of the new kind `narrow` grades only the requirements that the changed files touch. It keeps the grades and the matrix rows of the others.
- The prior step finds these requirements from the evidence of `## Requirements` and from the coverage matrix.
- Each `Verify with` command and each test of the matrix runs again in a narrow round, so a kept grade never rests on an old test run.
- If the prior step cannot tie the changed files to requirements, the round is a pass over the whole change, as today. The same holds after a text edit of a file of the change directory, for a new file, for a file list that misses a reviewed file, and after two narrow rounds since the last pass.
- `--full --reason` still starts a pass over the whole change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `openspec-review-rounds`: the round after an approval.
- `openspec-review`: the severity of an ungraded requirement in a narrow round.

## Out of scope

- The plan phase. A later plan round already runs `spec_check.py` alone.
- A review that covers fewer files in its first round. #32 keeps the size of a review.
- A change to the archive gate. It does not read the kind of a round.

## Impact

- `openspec_review_lib.py` and `review_merge.py` in `plugins/sb-agent-skills/skills/openspec-review/scripts/`, and `SKILL.md` of that skill.
- `agents/bodies/osr-verify.md` and `agents/bodies/osr-common.md`, for the rule about a narrow round, and the files that `mise run render` writes.
- The template of `review.md` and `schema.yaml` in `plugins/sb-agent-skills/schemas/spec-driven-reviewed/`, `review_handoff_schema.json` and `agents/agents.yaml`, for text that describes the rounds.
- `tests/test_openspec_review.py` and `tests/test_suite_agents.py`.
- If `review.md` holds a narrow round, a plugin without this change refuses the next review round and names the kind. The archive gate of that plugin still works. An upgrade of the plugin fixes the refusal.
- No change must merge first, because `openspec-review-replaced-retry` merged in #85. No external action is needed.
