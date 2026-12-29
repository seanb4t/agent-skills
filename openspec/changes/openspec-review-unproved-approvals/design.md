# Design

## Context

`review_merge.py` adds the controller rows and keys them in the ledger by their quote. `round_plan()` of `openspec_review_lib.py` plans a round. The archive gate reads `review.md` and never the envelopes.

## Goals / Non-Goals

Goals: each case of #82, #102 and #112 ends in `changes-requested`, a full pass or a denied archive.

Non-Goals: a change to the verdict rule or to the ledger columns.

## Decisions

### D1: `ctl-verify` follows the `verified` cell
The test of the row status goes. `verify_rows()` never writes `verified` for a `post-merge` row, so such a row raises nothing.

### D2: The sighting of a duplicate asks whether its target holds
For a sighting of a `duplicate`, `assign()` reads the target. The sighting is a repeat only when the target is among the rows that the round matched, or the operator accepted, deferred or refuted it. Else the existing reopen path runs: the basis reads `reopened from duplicate: <id>`, which a rerun already undoes. The same test covers a duplicate that the author recorded between two runs of a round. The set of duplicate targets that a rerun must keep in the ledger is read before any row reopens.

`triage` uses the ledger alone: a target holds while the operator closed it, or while it is open or `fixed` and its `last` cell is the latest round. This stops a recomputed verdict from dropping a row that nothing else carries.

Alternative: the verdict rule itself reads every duplicate again. Rejected, because the gate and the merge then need the rows that each round matched, and the verdict of an old approved record can then change.

### D3: The hash is part of the quote
The quote stays at most 200 characters, the limit of an envelope quote: the squashed text is cut and ends in 12 hexadecimal digits of its SHA-256. An older row holds no hash and cannot say which command it recorded, so it does not match, and the failure is raised once more. Alternative: match an older row by its prefix. Rejected, because that keeps the fault for each accepted row of an older record.

### D4: A retry with nothing to grade turns into a pass after the plan
When `failed_requirements()` is empty, `plan_of()` replaces the kind. Every refusal of `round_plan()` still applies. A pass starts a new verify run, so the retry limit does not count it. Alternative: a narrow round. Rejected, because a narrow round needs the grades that the plan check dropped. Alternative: keep the grades across a plan round. Rejected, because it does not cover the refuted blocker.

### D5: The gate reads the Requirements table
`record_reason()` refuses a `not graded` row in an implementation record, in both its modes. A table that does not parse denies. A record with no table passes, as a record of the retired lenses has none.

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

## Reuse

- The reopen path of the ledger and `TRIAGE_CLOSED`: `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py`
- `failed_requirements()` and `requirement_table()`: `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`
- The table reader of the gate: `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py`

## Invariants

- I1: Each matrix row with `verified` `fail` has a `ctl-verify` row in the merge. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`. Test: `tests/test_openspec_review.py`.
- I2: A merge leaves a sighted `duplicate` closed only while its target holds. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`. Test: `tests/test_openspec_review.py`.
- I3: The gate allows no implementation record with a `not graded` row. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py`. Test: `tests/test_openspec_review.py`.

## Degraded behavior

The changed code calls neither engram nor codegraph nor GitHub. `triage --ticket gh` opens its issue after every check, as before.

## Risks / Trade-offs

- [Fixes of findings alone cost a full pass each, with no escalation] → the operator accepted it (clarify Q2). The limit of the operator on review rounds still holds.
- [A retry that becomes a pass carries no failed run of the round before] → a pass runs each `Verify with` command and each matrix test again.
- [A record that was approved with a `not graded` row can no longer archive] → one more verify run grades it.

## Not covered

- The target of a recorded `duplicate` gets another disposition later, and no merge runs: the duplicate stays closed until the next merge.
- A record that an older version approved over a duplicate of a resolved row: the gate does not read duplicates again.
- Two failed commands that the secret filter shows as the same marker: they read as one command.
- Two scenario or requirement names that share their first 200 characters, in the other controller rows.
