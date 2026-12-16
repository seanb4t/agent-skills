# Design

## Context

The prior step of `review_merge.py` starts each round. In the plan phase it runs `spec_check.py` and writes the failure lines to `spec-check.txt`. The merge makes each line a `ctl-spec` `blocker`. If there is a line, no plan agent starts.

A round of the plan phase is a pass, which can start the agents, or a check, which runs only `spec_check.py`. The merge of a pass writes `## Intent` from the envelope of `osr-plan-approach`. The merge of a check keeps the rows that `review.md` holds. The requirements cell of a row holds requirement names and `task <number>` entries, joined by `; `.

`handoff_check.py` refuses an intent entry that names a task with no read check, but it reads only an envelope, and a check round has none.

## Goals / Non-Goals

**Goals:**
- A stale row of `## Intent` is a failure line in the same file and the same form as each other plan failure.
- A new plan pass can always start.

**Non-Goals:**
- A change to the form of `## Intent`.

## Decisions

### D1: `spec_check.py` gets the option `--intent <review.md>`

With the option, the script reads `## Intent` of that file and applies the new rule `intent`. Each failure reads `intent tasks.md <number> <message>`. The message quotes the item and names the two ways out: put the read check back, or start a pass with `--full --reason <text>`.

The script already parses `tasks.md`, prints the failure lines and has the tests of such rules. A rule in the prior step itself would need a second writer of failure lines. The script without the option behaves as today, so an author who runs it by hand needs no `review.md`.

### D2: The prior step passes the option only in a check round

`spec_check.py` runs before the agents of a pass too, and one failure line stops them. With the rule in a pass, a stale row would stop the only round that can write the table again. So the prior step passes `--intent` only when the kind of the round is `check` and `review.md` exists.

### D3: A row is checked when its ask still stands

For a row with the source `what-changes`, the script looks for the text of the item in `proposal.md`. It compares both with each run of whitespace as one space. If the text is not there, the script skips the row, as Q1 of `clarify.md` decides. The agent copies the text of such an item from `proposal.md`, so the search finds an item that stands.

A row with the source `goal` is always checked. The agent splits and rewords the goal, so its text proves nothing about what the author dropped, and the goal does not change after the specs.

### D4: The rule `number` replaces the number check of proof tasks

The rule covers each task of `tasks.md`, so the line of the rule `proof` for a repeated number goes away. Otherwise a repeated number of a proof task would give two lines for one fault. The requirement "A post-merge group holds the proof tasks" still holds: the script fails such a proof task and names its number.

The alternative was to make each reader of a task number refuse an ambiguous one. The number is also the key of the tasks in `## Post-merge proofs` and in the `post-merge` matrix rows, so one rule at the source covers each reader.

## Degraded behavior

Both rules read only files of the change. They need no engram, codegraph or GitHub. If `## Intent` holds a table that does not parse, the script prints one `intent` line that says so, and the round fails.

The scripts run the same way under Claude Code and Codex.

## Risks / Trade-offs

- [The agent shortens the text of an item, so the search does not find it] → The script skips the row, and the state is the same as today. The eval runs of `osr-plan-approach` on the count-export fixture copied each item in full.
- [An author renumbers the tasks after the pass] → A row then names the old number, and the round fails if that task holds no read check. The message names both ways out.

## Requirement map

| Requirement | Decision |
|---|---|
| A later plan round checks the tasks of the intent table | D1, D2, D3 |
| Each task has its own number | D4 |

## Reuse

- The rule `intent` follows the rule of the same name in `plugins/sb-agent-skills/skills/openspec-review/scripts/handoff_check.py`, and calls `task_read_checks` of `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py`.
- The read of the table uses `section` and `markdown_table` of `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py`, which undo the escapes that `cell` writes.
- The option goes through `run_spec_check` of `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`.
- The tests follow `test_a_proof_task_that_repeats_a_number` in `tests/test_spec_check.py` and the class `SpecCheckRoundTests` in `tests/test_openspec_review.py`.

## Invariants

- I1: A row of `## Intent` never stops a plan pass. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`. Test: `SpecCheckRoundTests` in `tests/test_openspec_review.py`, with a stale row and `--full --reason`.

## Not covered

- An item that the author rewords in `proposal.md`. The script cannot tell it from a dropped item, so it skips the row.
- A read check whose document or statement changed. The task still holds a read check, and only an agent can judge the statement.
- A renumbering that gives the old number to another task with a read check. The row then names a task that holds a read check for another item.
- A requirement that a row names and that the author removed. The rule `untasked` and the implementation review read the requirements of the delta specs, not the table.
- A removed read check with no later plan round. The table is read again only when a round starts. The record check `openspec_review_check.py` reports that the plan changed after its review.
