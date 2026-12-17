# Proposal

This is a stub. It comes from #56. The next artifact is `clarify.md`, and the delta spec is a first draft that covers only the settled points.

## Why

A later plan round runs `spec_check.py` alone, and the merge copies the `## Intent` table of the round before. If a fix changed `proposal.md`, the approved record can quote an item that the proposal no longer holds. A reader then takes an old promise for the present plan.

## What Changes

- If a kept row of `## Intent` quotes an item that `proposal.md` no longer holds, the table says so.
- The section names the round that wrote the table.
- The check that #76 added keeps its present behavior: it skips such a row, so a dropped item costs nothing.

A check round cannot write the table again. The map from an item to its requirements is a judgment of `osr-plan-approach`, and a check round starts no agent.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `openspec-review`: the `## Intent` table of a later plan round.

## To decide

- Whether a new item of `## What Changes` that no row quotes also gets a line. No agent mapped such an item to a requirement.
- Whether an old row stays in the table with a mark, as the draft says, or leaves it.
- Whether a row of the goal gets the same test against `.openspec.yaml`.

## Out of scope

- A new agent pass in a check round.
- A failure line for a reworded item. This change only labels the record.

## Impact

- `review_merge.py` in `plugins/sb-agent-skills/skills/openspec-review/scripts/`. `spec_check.py` reads the same table, so it must still parse.
- The template of `review.md` in `plugins/sb-agent-skills/schemas/spec-driven-reviewed/`.
- `tests/test_openspec_review.py`.
- No change must merge first, and no external action is needed.
