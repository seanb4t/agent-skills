# Design

## Context

`review_merge.py` adds the controller rows and keys them in the ledger by their quote. `round_plan()` of `openspec_review_lib.py` plans a round. The archive gate reads `review.md` and never the envelopes.

## Goals / Non-Goals

Goals: each case of #82, #102 and #112 ends in `changes-requested`, a full pass or a denied archive.

Non-Goals: a change to the verdict rule or to the ledger columns.

## Decisions

### D1: `ctl-verify` follows the `verified` cell
The test of the row status goes. `verify_rows()` never writes `verified` for a `post-merge` row, so such a row raises nothing.

### D2: One rule says whether the target of a duplicate holds
`target_holds()`, beside `duplicate_problem()`, answers yes when the target is `accepted`, `deferred` or `refuted`, or is among the ids that the caller raised. `assign()` gives it the ids of the rows that the round matched. `triage` gives it the ids of `## Findings`, which are the rows that the recomputed verdict reads. The `last` cell is not used, because a rerun leaves it on a row that it no longer raises.

For a sighting of a `duplicate`, a target that does not hold sends the row down the existing reopen path: the basis reads `reopened from duplicate: <id>`, which a rerun already undoes. The same test covers a duplicate that the author recorded between two runs of a round. The set of duplicate targets that a rerun must keep in the ledger is read before any row reopens.

Alternative: the verdict rule itself reads every duplicate again. Rejected, because the gate and the merge then need the rows that each round matched, and the verdict of an old approved record can then change.

### D3: The hash is part of the quote
The quote stays at most 200 characters, the limit of an envelope quote: the squashed text is cut and ends in 12 hexadecimal digits of its SHA-256. An older row holds no hash and cannot say which command it recorded, so it does not match, and the failure is raised once more. Alternative: match an older row by its prefix. Rejected, because that keeps the fault for each accepted row of an older record.

### D4: A retry with nothing to grade turns into a pass after the plan
When `failed_requirements()` is empty for a retry, a rerun included, `plan_of()` replaces the kind. Every refusal of `round_plan()` still applies. A callback into `round_plan()`, as `narrow` is, would need the same test on its two ways to a retry. `plan_of()` has both in one place. `decide` then names a verify round, not a retry. A pass starts a new verify run, so the retry limit does not count it. A retry also carries each live failed run, and a plain pass drops them, so this pass carries them too, judged against the old and the new matrix. It carries no passed run, and its merge needs a run of each `Verify with` command, because a plan round erases the runs from `review.md`. Without that, the fixed row of a failed command closes though nobody ran it again. The merge knows the pass without a mark in `review.md`: without `--full`, only this rule gives a pass after a round that asked for a change on the same delta specs. Alternative: a narrow round. Rejected, because a narrow round needs the grades that the plan check dropped. Alternative: keep the grades across a plan round. Rejected, because it does not cover the refuted blocker.

### D5: The gate reads the Requirements table with the reader of the merge
`requirement_table()` and its columns move to `openspec_review_lib.py`, as `proof_rows()` is there, and the merge and the gate both call it. `record_reason()` refuses a `not graded` row in an implementation record, in both its modes. A table that does not parse denies. A record with no table passes, as a record of an earlier version has none.

## Requirement map

| Requirement | Decision |
|---|---|
| A failed run blocks in a row of any status | D1 |
| The archive gate refuses an ungraded requirement | D5 |
| A duplicate points at a live row | D2 |
| Closed rows are not re-reported | D2 |
| A cut quote of a failed run keeps a hash | D3 |
| A retry with nothing to grade is a pass | D4 |
| A narrow round starts a count of retries | D4 |
| A verify retry reads only what failed | D4 |
| A rerun replaces the round cleanly | D2 |

## Reuse

- The reopen path of `assign()` and `undo_round()`, and `duplicate_problem()`: `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`
- `TRIAGE_CLOSED`, and `proof_rows()` as the place of a table reader: `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py`
- `requirement_table()`, which moves to the library, and `failed_requirements()`: `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`

## Invariants

- I1: Each matrix row with `verified` `fail` has a `ctl-verify` row in the merge. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`. Test: `tests/test_openspec_review.py`.
- I2: A merge leaves a sighted `duplicate` closed only while its target holds. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`. Test: `tests/test_openspec_review.py`.
- I3: The gate allows no implementation record with a `not graded` row. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py`. Test: `tests/test_openspec_review.py`.

## Degraded behavior

The changed code calls neither engram nor codegraph nor GitHub. `triage --ticket gh` opens its issue after every check, as before.

## Risks / Trade-offs

- [Fixes of findings alone cost a full pass each, with no escalation] → the operator accepted it (clarify Q2). The limit of the operator on review rounds still holds.
- [A command that left `tasks.md` after it failed stays in the pass that replaces a retry, when a matrix row still names it] → run it again, or use `--full --reason`.
- [A record that was approved with a `not graded` row can no longer archive] → one more verify run grades it.

## Not covered

- The target of a recorded `duplicate` gets another disposition later, and no merge runs: the duplicate stays closed until the next merge.
- A record that an older version approved over a duplicate of a resolved row: the gate does not read duplicates again.
- Two failed commands that the secret filter shows as the same marker: they read as one command.
- Two scenario or requirement names that share their first 200 characters, in the other controller rows.
- A target of a lower severity than its duplicate, such as a `should-fix` for a failed run: it holds. The operator chose that target, and a closed `blocker` shows the override.
- A duplicate agent finding that no agent raises again after its target is resolved: the merge sees no sighting, so it stays closed. The rows that the merge makes itself are raised again while their fault stays.
- A record with a `verify` status and no `## Requirements` table, which only a hand edit can make: the gate does not tell it from an older record, and it reads no hand edit elsewhere either.
- A `--full` pass, or a pass after the delta specs changed, drops the failed runs of earlier rounds, as before this change.
- A failed run of a matrix test, not a `Verify with` command, that a plan round erased: the pass that follows cannot know it. The controller runs each matrix test, and a row with no run is a `ctl-not-run` `should-fix`.
