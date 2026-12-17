# Design

## Context

A verify retry grades only what failed. `merge` takes the rest from the `review.md` on disk: `retry_matrix` starts from the old matrix, `graded_requirements` starts from the old `## Requirements` table, and `live_runs` picks from the old `## Verification runs`. If the merge replaces a retry, the file on disk is the output of that same retry, so its rows count as old rows.

Two of the three parts already name their round. A row of `## Requirements` has the cell `round`, and a matrix row has the cell `added`. A run names no round.

A rerun already asks for the right requirements. `failed_requirements` adds each row that the replaced round graded.

## Goals / Non-Goals

**Goals:**

- After a rerun of a retry, the record holds only what earlier rounds and the rerun wrote.
- A gap of the rerun is visible in the record.

**Non-Goals:**

- A copy of the record from before each round. The rerun does not bring back what the replaced retry wrote over.

## Decisions

### D1: The merge drops the rows of the replaced round by their round cell

In a merge that replaces a retry, `graded_requirements` keeps no row whose `round` is the number of the round, and `retry_matrix` keeps no row whose `added` is that number. The present code then does the rest. A requirement with no row becomes `not graded`, and `controller_rows` raises `ctl-ungraded` and `ctl-absent`.

The other choice was to save the record from before each round and start again from it. That choice also brings back an overwritten row. It needs a second copy in `review.md` or a read from the git history, and the record is often not committed between two runs. Q1 of `clarify.md` accepts `not graded`.

### D2: A run line ends with its round

`## Verification runs` writes `- exit <code>: `<command>` (round <n>)`. `RUN_LINE` reads the round as an optional last part, so a line of an earlier version still parses. `carried_runs` gives the round with each run. A run from `--runs` gets the number of the present round, and a carried run keeps its own number.

`verify_rows` and `controller_rows` keep their input of exit code and command. After `joined_runs`, the old runs hold no command that the new runs hold, so the merge can keep the round of a run by its command.

### D3: The merge refuses if a dropped failure has no new run

Before the merge drops the runs of the replaced retry, it looks at each failed one. `live_runs` says whether that run still counts: its command is a `Verify with` command of `tasks.md`, or it names the test of a matrix row. The matrix for this question holds the rows of the rerun, and each row that D1 dropped and whose scenario the rerun gives no row. Without the dropped rows, a rerun that leaves out both the row and the run hides the failure. If it counts and `--runs` does not hold the command, the merge raises `Refusal` and names each such command. It compares commands as `joined_runs` does.

If the rerun gives the scenario a row with another test, the dropped row does not count. Otherwise a wrong test name in the replaced retry stops each later rerun, because a run of that name always fails.

The other choice was to keep such a run. It is as safe, but then a part of the replaced round stays, against Q2 of `clarify.md`.

A dropped passed run needs no refusal. If a matrix row needs it, the row becomes `not-run`, and the verdict cannot be `approve`.

### D4: A left-out requirement that failed before is a `blocker`

A retry that replaces nothing keeps the old `NOT MET` grade of a requirement that it leaves out, so the verdict stays `changes-requested`. After D1 that grade is gone. A plain `should-fix` then gives `approve-with-notes`, and the archive gate accepts that verdict.

The ledger still knows about the failure. `undo_round` gives the `ctl-requirement` row of an earlier round its `fixed` disposition back. So in a retry, `merge` looks in the ledger for a `blocker` of the requirement that is open or `fixed`, and `controller_rows` gives the `ctl-ungraded` row the severity `blocker`. A row that the operator closed does not count.

An open `ctl-ungraded` `blocker` counts too, so a second rerun gives the same result. `merge` collects these rows before `undo_replaced_round` runs. If the replaced retry found the failure first, its `ctl-requirement` row leaves the ledger at the first rerun. The undo can then give the `ctl-ungraded` row its old disposition back, for example `deferred`, and no trace of the failure is left.

The rule holds for each retry, and not only for a rerun. A later retry can leave out a requirement that already shows `not graded`, and the failure must not disappear there either.

## Degraded behavior

The change reads `review.md`, `tasks.md` and the handoff files only. It needs no engram, codegraph or GitHub. The script runs the same way under Claude Code and Codex.

## Risks / Trade-offs

- [A partial rerun gives `changes-requested` although the replaced retry graded each requirement `MET`] → The controller starts `osr-verify` again at the same head and merges the complete envelope. `decide` recommends `fix` for the `blocker`, but there is nothing to commit, and a row recorded as `fixed` makes a rerun at that head exit 2. So `SKILL.md` says to triage no `ctl-ungraded` `blocker` before that rerun.
- [A controller starts a merge again with a shorter runs file] → The merge refuses for a failed run, and shows `not-run` for a passed one.

## Requirement map

| Requirement | Decision |
|---|---|
| A rerun of a retry drops what the replaced retry wrote | D1 |
| A verification run names its round | D2 |
| A rerun of a retry drops the runs of the replaced retry | D2, D3 |
| A retry does not lose a failed requirement | D4 |
| An ungraded requirement adds one row | D4 |

## Reuse

- The round cells follow `failed_requirements` of `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`, which already compares `round` with the number of the replaced round.
- The test for a live run is `live_runs` of `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`.
- The refusal uses the class `Refusal` of `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`.
- The tests use `gap_pass`, `gap_retry` and `carried_pass` of the class `VerifyTests` in `tests/test_openspec_review.py`.

## Invariants

- I1: A merge that replaces a retry never shows a grade, a matrix row or a run that only the replaced retry wrote. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`. Test: the tests of a left-out requirement, scenario and run in `VerifyTests` of `tests/test_openspec_review.py`.
- I2: A live failed run of the replaced retry never disappears with no new run of its command. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`. Test: the tests of the two refusals in `VerifyTests` of `tests/test_openspec_review.py`.
- I3: A retry that leaves out a requirement with an open or `fixed` `blocker` never gives a verdict other than `changes-requested`. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`. Test: the test of a left-out requirement that failed before in `VerifyTests` of `tests/test_openspec_review.py`.

## Not covered

- A verify pass that leaves out a requirement that failed in an earlier pass. Its `ctl-ungraded` row stays a `should-fix`, as today.
- A grade, a matrix row or a run of an earlier round that the replaced retry wrote over. `review.md` no longer holds it, so the rerun cannot bring it back.
- A failed run whose command the merge replaced with the marker for secrets. Two such commands have the same text in the record, so a run of one can stand for the other.
- A replaced retry of an earlier version of the script. Its runs name no round, so they stay, as today.
- A matrix row with an empty `added` cell, from an even older record. It counts as a row of an earlier round.
