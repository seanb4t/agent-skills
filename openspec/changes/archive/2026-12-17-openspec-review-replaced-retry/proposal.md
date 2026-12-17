# Proposal

## Why

A merge at the same phase, head and digest replaces the latest round. If that round was a verify retry, the merge starts from the `review.md` that the replaced retry wrote. So if the new run leaves out a grade or a matrix row, the one of the replaced retry stays.

This can hide missing work. In a trial on 2026-12-16, a retry graded each requirement `MET`. A rerun at the same head then ended `partial`, with no grade and no matrix row for one requirement. The record still showed that requirement as `MET` in round 2, held no open gap row, and got the verdict `approve-with-notes`.

## What Changes

- A merge that replaces a verify retry drops the grades and the matrix rows that the replaced retry wrote. The new envelopes add them again.
- If the new run leaves out a requirement or a scenario, the merge raises its gap row, as it does in a round that replaces nothing.
- If a retry leaves out a requirement that it must grade, the `ctl-ungraded` row is a `blocker`, so the verdict is `changes-requested`. In a pass the row stays a `should-fix`.
- Each line of `## Verification runs` names the round that recorded the run.
- A merge that replaces a verify retry also drops the runs that the replaced retry recorded. If a dropped run failed and the rerun did not run that command again, the merge refuses and names the command.
- The merge refuses in the same way for a failed run of an earlier round that a dropped matrix row kept in the record.
- If a ledger row that the merge resolved comes back, the row opens again and counts in the verdict. Until now it went to `## Repeats`, so a failure that came back got the verdict `approve`.
- If a last retry only leaves requirements ungraded, it does not escalate to the operator. A rerun of an escalated round drops the old escalation from `## Rounds`.
- The merge refuses in the same way for a run of a `Verify with` command that the rerun leaves out, also if it passed.
- A retry ignores a matrix row of a requirement that it does not grade.
- If two requirements share a scenario name, a retry of one of them keeps the matrix row of the other.
- A rerun resolves a `fixed` row or a `ctl-lens` row under the same conditions as a first run.
- The shared text of the review agents says that a `resolved` row is not closed.
- `SKILL.md` of the `openspec-review` skill says which runs a rerun needs.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `openspec-review-rounds`: nine new requirements. They cover the grades and the matrix rows, a row of another requirement, a shared scenario name, the round of a run, the runs of a replaced retry, the refusal, a resolved row that comes back, the rows that a rerun resolves, and the escalation.
- `openspec-review`: the severity of the `ctl-ungraded` row in a retry.

## Out of scope

- The undo of the ledger rows of a replaced round. `undo_replaced_round` already handles it.
- A rerun of a verify pass. A pass takes each grade, each matrix row and each run from its own input.
- The grade, the matrix row or the run that the replaced retry itself wrote over. `review.md` no longer holds it.

## Impact

- `review_merge.py` and `SKILL.md` in `plugins/sb-agent-skills/skills/openspec-review/`.
- The template of `review.md` in `plugins/sb-agent-skills/schemas/spec-driven-reviewed/`.
- `openspec_review_lib.py` in the same skill, and `agents/bodies/osr-common.md` with the agent files rendered from it.
- `tests/test_openspec_review.py` and `tests/test_suite_agents.py`.
- A record of an earlier version names no round in `## Verification runs`. Such a run counts as a run of an earlier round, as today.
- No change must merge first, and no external action is needed. After the merge, an install of the plugin must be updated before a session gets the new behavior.
