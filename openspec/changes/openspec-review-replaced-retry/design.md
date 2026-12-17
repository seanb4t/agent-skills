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

In a merge that replaces a retry, `graded_requirements` keeps no row whose `round` is the number of the round, and `retry_matrix` keeps no row whose `added` is that number. The present code then does most of the rest. A requirement with no row becomes `not graded`, and `controller_rows` raises `ctl-ungraded` and `ctl-absent`.

The other choice was to save the record from before each round and start again from it. That choice also brings back an overwritten row. It needs a second copy in `review.md` or a read from the git history, and the record is often not committed between two runs. Q1 of `clarify.md` accepts `not graded`.

A matrix row holds no requirement, so a scenario name that two requirements share is ambiguous. If the retry graded each requirement with that name and gave a row for each, the new rows replace the old ones. Otherwise the merge cannot know which old row they replace, so each old row stays, but one new row replaces one old row with the same test. `controller_rows` raises `ctl-absent` while a name has fewer rows than requirements with a grade.

`osr-verify` can also return a row for a scenario of a requirement that the retry does not grade. Such a row must not replace the row of a failed test, so `retry_matrix` leaves it out and the merge prints it. A refusal is not needed, because the old row stays.

For the shared name, the other choice was a requirement key in each matrix row. It changes the handoff schema and the text of `osr-verify` for a case that is rare.

### D2: A run line ends with its round

`## Verification runs` writes `- exit <code>: `<command>` (round <n>)`. `RUN_LINE` reads the round as an optional last part, so a line of an earlier version still parses. `carried_runs` gives the round with each run. A run from `--runs` gets the number of the present round, and a carried run keeps its own number.

`verify_rows` and `controller_rows` keep their input of exit code and command. After `joined_runs`, the old runs hold no command that the new runs hold, so the merge can keep the round of a run by its command.

### D3: The merge refuses if a dropped failure has no new run

This decision holds if the new round is a retry too.

Before the merge drops the runs of the replaced retry, it looks at each failed one. If `--runs` does not hold its command, the merge raises `Refusal` and names each such command. It compares commands as `joined_runs` does. The same holds for a failed run of an earlier round that the rerun does not carry.

One kind of run is free to leave: a run of a test that the rerun replaced with another test. The run names the test of an old matrix row, and the rerun gives that scenario new rows that each name a test with a run in `--runs`. A name that two requirements share never frees a run. `live_runs` says whether a `Verify with` command or another matrix row still names the run. If so, the run is not free. A row that names no test, for example one of status `missing`, replaces nothing.

The other choice was to ask only whether the run is live. Then two reruns in a row hide a failure: the first leaves out the matrix row and repeats the run, and the second finds no row for the run and drops it. The simple rule has one cost: a command with a typing error in the replaced retry stops each rerun, and needs a pass with `--full`.

A third choice was to keep such a run. It is as safe, but then a part of the replaced round stays, against Q2 of `clarify.md`.

A dropped passed run of a matrix test needs no refusal. The row becomes `not-run`, and the verdict cannot be `approve`. No row stands for a `Verify with` command, so the merge refuses for a dropped run of such a command too, passed or failed.

### D4: A requirement that a retry leaves out is a `blocker`

A retry that replaces nothing keeps the old `NOT MET` grade of a requirement that it leaves out, so the verdict stays `changes-requested`. After D1 that grade is gone. A plain `should-fix` then gives `approve-with-notes`, and the archive gate accepts that verdict.

So `merge` tells `controller_rows` the kind of the round, and in a retry each `ctl-ungraded` row gets the severity `blocker`. A retry grades only what was below `MET` or had no grade, so a left-out requirement is always open work.

The other choice was a `blocker` only for a requirement that failed before. The table no longer shows that, so the merge must find it in the ledger, where the undo of the replaced round changes the rows. Two plan reviews found cases that this lookup missed. The simple rule has one cost: a requirement that never had a grade also asks for a change when a retry leaves it out.

A pass keeps the `should-fix`, because its requirements have no earlier grade in the same run.

### D5: A resolved row is not a closed row

The merge finds the old ledger row of each new sighting by its place. If the operator closed that row, the sighting is a repeat, which does not count for the verdict. The present code also treats a `resolved` row as closed, although the spec of a closed row does not name that disposition. So a gap that an earlier round resolved stays hidden when a rerun brings it back, and the record says `approve`. The same happens in each later round to a requirement that fails again.

`assign` now reopens a `resolved` row for each new sighting. A gap row takes the severity of the sighting and not the higher one, because a pass raises an ungraded requirement as a `should-fix` after a retry raised it as a `blocker`. Any other row keeps the higher one, as a closed row does, so an agent cannot lower a `blocker` when it raises it again. `undo_round` already gives a reopened row its old disposition and severity back.

The other choice was a new row for each gap, as `ctl-lens` has. It fixes only the gap rows, and the ledger then holds two rows for one gap.

The text of the review agents says the same: a `resolved` row is not closed, so an agent raises its defect again. The judge asks its repeat question only about a row that the operator closed.

A merge that replaces a round resolves rows as a first run does. It tests whether the merge raised the row, and not the `last` cell, because the undo of the replaced round leaves that cell at the number of the round. An older ledger has no `fixed_after` cell, and for such a row the `last` cell decides. If the undo makes such a row `fixed` again, the fix came before the replaced round, so the undo writes the number of the round before it.

The merge closes a `ctl-lens` row and a gap row with no triage. So a finding that names such a row in `prior` gets a row of its own. Otherwise the next retry closes a `blocker` of an agent that no one fixed.

### D6: A last retry escalates only for a failure

An escalation asks the operator whether the spec, the code or the test is wrong. A requirement that `osr-verify` did not read answers none of these, so the controller runs the round again. `escalation_lines` lists the open `blocker` rows without `ctl-ungraded`. A requirement that failed has such a row.

A merge that replaces a round copies the decision cell of that round, which can hold the reason of `--full`. It now drops the part that an escalation added and the part that names an instructions gap, and adds each one again only if the new round has it.

The prior step refuses a round after the last retry. If that retry did not escalate, the message says so and names the two ways on: a rerun at that head, or `--full --reason`.

## Degraded behavior

The change reads `review.md`, `tasks.md` and the handoff files only. It needs no engram, codegraph or GitHub. The script runs the same way under Claude Code and Codex.

## Risks / Trade-offs

- [A partial rerun gives `changes-requested` although the replaced retry graded each requirement `MET`] → The controller starts `osr-verify` again at the same head and merges the complete envelope. `decide` recommends `fix` for the `blocker`, but there is nothing to commit, and a row recorded as `fixed` makes a rerun at that head exit 2. So `SKILL.md` says to triage no `ctl-ungraded` `blocker` before that rerun.
- [A controller starts a merge again with a shorter runs file] → The merge refuses for a failed run, and shows `not-run` for a passed one.

## Requirement map

| Requirement | Decision |
|---|---|
| A rerun of a retry drops what the replaced retry wrote | D1 |
| A retry replaces only the matrix rows of what it grades | D1 |
| Requirements that share a scenario name keep their matrix rows | D1 |
| A verification run names its round | D2 |
| A rerun of a retry drops the runs of the replaced retry | D2, D3 |
| A rerun of a retry refuses to lose a live failure | D3 |
| A resolved row that comes back opens again | D5 |
| A rerun resolves what a first run resolves | D5 |
| An ungraded requirement alone does not escalate | D6 |
| An ungraded requirement adds one row | D4 |

## Reuse

- The round cells follow `failed_requirements` of `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`, which already compares `round` with the number of the replaced round.
- The test for a live run is `live_runs` of `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`.
- The refusal uses the class `Refusal` of `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`.
- The tests use `gap_pass`, `gap_retry` and `carried_pass` of the class `VerifyTests` in `tests/test_openspec_review.py`.

## Invariants

- I1: A merge that replaces a retry never shows a grade, a matrix row or a run that only the replaced retry wrote. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`. Test: the tests of a left-out requirement, scenario and run in `VerifyTests` of `tests/test_openspec_review.py`.
- I2: A failed run never disappears in a rerun of a retry with no new run of its command, unless the rerun replaced its test with another test. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`. Test: the tests of a refusal in `VerifyTests` of `tests/test_openspec_review.py`.
- I3: A retry with a new `ctl-ungraded` row never gives a verdict other than `changes-requested`. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`. Test: the tests of a left-out requirement in `VerifyTests` of `tests/test_openspec_review.py`.
- I4: A row under `## Repeats` never has the disposition `resolved`. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`. Test: the tests of a resolved row in `VerifyTests` of `tests/test_openspec_review.py`.

## Not covered

- A pass with `--full` at the head of a retry. It also replaces the retry, but it takes each run from `--runs`, as each pass does, and refuses nothing.
- A verify pass that leaves out a requirement. Its `ctl-ungraded` row stays a `should-fix`, as today.
- A grade, a matrix row or a run of an earlier round that the replaced retry wrote over. `review.md` no longer holds it, so the rerun cannot bring it back.
- A failed run whose command the merge replaced with the marker for secrets. Two such commands have the same text in the record, so a run of one can stand for the other. The marker matches no `Verify with` command, so a rerun can also leave out a passed run of such a command.
- A replaced retry of an earlier version of the script. Its runs name no round, so they stay, as today.
- A retry or a rerun that replaces the test of one of two requirements with the same scenario name. The merge cannot tell the two rows apart. So the old row stays, or the rerun refuses until `--runs` holds a run of the old test, and a pass with `--full` removes the old row.
- Two rows of one requirement for a scenario name that another requirement in the same round shares. The count of rows is then complete, although the other requirement has no row.
- A `missing` matrix row that names a test, a failed run whose row the operator closed as `duplicate`, and two failed commands with the same first 200 characters. Each can hide a failed run on the default branch too, in any round, and issue #82 covers them.
- A matrix row with an empty `added` cell, from an even older record. It counts as a row of an earlier round.
