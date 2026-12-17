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

This decision holds if the new round is a retry too.

Before the merge drops the runs of the replaced retry, it looks at each failed one. `live_runs` says whether that run still counts: its command is a `Verify with` command of `tasks.md`, or it names the test of a matrix row. The matrix for this question is the complete matrix of the rerun, which holds the new rows and the rows that D1 kept from earlier rounds. It also holds each row that D1 dropped and whose scenario the rerun gives no row. Without the dropped rows, a rerun that leaves out both the row and the run hides the failure. If it counts and `--runs` does not hold the command, the merge raises `Refusal` and names each such command. It compares commands as `joined_runs` does.

The same question holds for a failed run of an earlier round. The merge carries such a run only while a row of the new matrix names its test. So if the rerun leaves out that row, the merge refuses for this run too. To keep the run is not enough: the next rerun no longer finds the row in `review.md`, and then drops the run.

If the rerun gives the scenario a row with another test, the old row does not count. A row that names no test, for example one of status `missing`, replaces nothing, so the old row still counts. Otherwise a wrong test name in the replaced retry stops each later rerun, because a run of that name always fails.

The other choice was to keep such a run. It is as safe, but then a part of the replaced round stays, against Q2 of `clarify.md`.

A dropped passed run needs no refusal. If a matrix row needs it, the row becomes `not-run`, and the verdict cannot be `approve`.

### D4: A requirement that a retry leaves out is a `blocker`

A retry that replaces nothing keeps the old `NOT MET` grade of a requirement that it leaves out, so the verdict stays `changes-requested`. After D1 that grade is gone. A plain `should-fix` then gives `approve-with-notes`, and the archive gate accepts that verdict.

So `merge` tells `controller_rows` the kind of the round, and in a retry each `ctl-ungraded` row gets the severity `blocker`. A retry grades only what was below `MET` or had no grade, so a left-out requirement is always open work.

The other choice was a `blocker` only for a requirement that failed before. The table no longer shows that, so the merge must find it in the ledger, where the undo of the replaced round changes the rows. Two plan reviews found cases that this lookup missed. The simple rule has one cost: a requirement that never had a grade also asks for a change when a retry leaves it out.

A pass keeps the `should-fix`, because its requirements have no earlier grade in the same run.

### D5: A resolved row is not a closed row

The merge finds the old ledger row of each new sighting by its place. If the operator closed that row, the sighting is a repeat, which does not count for the verdict. The present code also treats a `resolved` row as closed, although the spec of a closed row does not name that disposition. So a gap that an earlier round resolved stays hidden when a rerun brings it back, and the record says `approve`. The same happens in each later round to a requirement that fails again.

`assign` now reopens a `resolved` row for each new sighting. The row takes the severity of the sighting and not the higher one, because a pass raises an ungraded requirement as a `should-fix` after a retry raised it as a `blocker`. `undo_round` already gives a reopened row its old disposition and severity back.

The other choice was a new row for each gap, as `ctl-lens` has. It fixes only the gap rows, and the ledger then holds two rows for one gap.

### D6: A last retry escalates only for a failure

An escalation asks the operator whether the spec, the code or the test is wrong. A requirement that `osr-verify` did not read answers none of these, so the controller runs the round again. `escalation_lines` counts the open `blocker` rows without `ctl-ungraded`, and names a requirement only if its grade is `PARTIAL` or `NOT MET`.

A merge that replaces a round copies the decision cell of that round, which can hold the reason of `--full`. It now drops the part that an escalation added, and adds it again only if the new round escalates.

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
| A rerun of a retry refuses to lose a live failure | D3 |
| A resolved row that comes back opens again | D5 |
| An ungraded requirement alone does not escalate | D6 |
| An ungraded requirement adds one row | D4 |

## Reuse

- The round cells follow `failed_requirements` of `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`, which already compares `round` with the number of the replaced round.
- The test for a live run is `live_runs` of `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`.
- The refusal uses the class `Refusal` of `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`.
- The tests use `gap_pass`, `gap_retry` and `carried_pass` of the class `VerifyTests` in `tests/test_openspec_review.py`.

## Invariants

- I1: A merge that replaces a retry never shows a grade, a matrix row or a run that only the replaced retry wrote. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`. Test: the tests of a left-out requirement, scenario and run in `VerifyTests` of `tests/test_openspec_review.py`.
- I2: A live failed run never disappears in a rerun of a retry with no new run of its command, whatever round recorded it. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`. Test: the tests of a refusal in `VerifyTests` of `tests/test_openspec_review.py`.
- I3: A retry with a new `ctl-ungraded` row never gives a verdict other than `changes-requested`. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`. Test: the tests of a left-out requirement in `VerifyTests` of `tests/test_openspec_review.py`.
- I4: A row under `## Repeats` never has the disposition `resolved`. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`. Test: the tests of a resolved row in `VerifyTests` of `tests/test_openspec_review.py`.

## Not covered

- A pass with `--full` at the head of a retry. It also replaces the retry, but it takes each run from `--runs`, as each pass does, and refuses nothing.
- A verify pass that leaves out a requirement. Its `ctl-ungraded` row stays a `should-fix`, as today.
- A grade, a matrix row or a run of an earlier round that the replaced retry wrote over. `review.md` no longer holds it, so the rerun cannot bring it back.
- A failed run whose command the merge replaced with the marker for secrets. Two such commands have the same text in the record, so a run of one can stand for the other.
- A replaced retry of an earlier version of the script. Its runs name no round, so they stay, as today.
- A failed run of the replaced retry that is not live, because neither `tasks.md` nor a matrix row names its command. It leaves the record with its `ctl-unmatched` row, as today.
- A last retry that leaves a requirement out, with a new commit before the rerun. The prior step then refuses as after an escalation, and the operator asks for a new pass with `--full`.
- A matrix row with an empty `added` cell, from an even older record. It counts as a row of an earlier round.
