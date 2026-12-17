---
verdict: approve-with-notes
phase: plan
reviewed_at: 2026-12-17T02:24:18+00:00
head: de4ffe9cbbe57cfcb8a61a064d1e3425f9c618dc
round: 1
next_id: 9
lenses:
  spec-lint: ok
  plan-approach: ok
  plan-fit: ok
  plan-edges: ok
  verify: not-applicable
  second-opinion: not-applicable
---
# Review

## Questions

None.

## Intent

| item | source | requirements |
|---|---|---|
| A rerun of a retry keeps the matrix rows and grades of the round that it replaces. | goal | A rerun of a retry drops what the replaced retry wrote |
| A merge that replaces a verify retry drops the grades and the matrix rows that the replaced retry wrote. The new envelopes add them again. | what-changes | A rerun of a retry drops what the replaced retry wrote |
| If the new run leaves out a requirement or a scenario, the merge raises its gap row, as it does in a round that replaces nothing. | what-changes | A rerun of a retry drops what the replaced retry wrote; An ungraded requirement adds one row |
| If a retry leaves out a requirement that failed in an earlier round, its `ctl-ungraded` row is a `blocker`, so the verdict stays `changes-requested`. | what-changes | A retry does not lose a failed requirement; An ungraded requirement adds one row |
| Each line of `## Verification runs` names the round that recorded the run. | what-changes | A verification run names its round |
| A merge that replaces a verify retry also drops the runs that the replaced retry recorded. If a dropped run failed and the rerun did not run that command again, the merge refuses and names the command. | what-changes | A rerun of a retry drops the runs of the replaced retry |
| `SKILL.md` of the `openspec-review` skill says which runs a rerun needs. | what-changes | task 2.3 |

## Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|
| R-1 | plan-approach | should-fix | deviates-design | D3 tests a dropped failed run against the matrix of the rerun, from which D1 has already dropped the rows of a left-out requirement. So if the replaced retry graded a requirement MET with a failed run of its test, and the rerun leaves out both the requirement and the run, the merge does not refuse. The ctl-verify blocker of the replaced round leaves the ledger too, and the requirement gets only a should-fix ctl-ungraded row. Q3 of clarify.md and the proposal ask for a refusal here, and D3 gives no reason for the exception. | clarify.md > Q3: With Q2, a rerun can leave out a command that failed in the replaced retry, and the failure then disappears. What does the merge do? — "It refuses and names the command."; scope basis: design.md > D3: The merge refuses if a dropped failure has no new run — "or it names the test of a matrix row of the rerun" | In D3, test each dropped failed run with live_runs against the matrix rows of review.md before D1 drops them, together with the rows of the rerun. In task 2.2, limit the no-refusal test to a run that neither matrix names, and add a test of a left-out requirement whose failed run is left out too. |  | scope? in-change 0.70; severity? blocker 0.75 | wrong-behaviour |
| R-2 | plan-edges | should-fix | deviates-design | A failed test run of the replaced retry disappears without a refusal when the rerun also leaves out its matrix row: D1 drops the row first, so D3 finds no row that makes the run live. | design.md > D3: The merge refuses if a dropped failure has no new run — "or it names the test of a matrix row of the rerun"; scope basis: design.md > D3: The merge refuses if a dropped failure has no new run — "or it names the test of a matrix row of the rerun" | In D3 and in the requirement, test a dropped failed run for life against the matrix of the rerun plus each dropped row of the replaced retry whose scenario the rerun gives no row. Add to task 2.2 a test: round 1 leaves a requirement `not graded`, the retry adds its `covered` row with a failed run of the row's test, and the rerun ends `partial` with neither the row nor the run; the merge exits 2 and names the command. Narrow the no-refusal test to a rerun that gives the scenario a row with another test. |  | scope? in-change 0.90 | wrong-behaviour |
| R-3 | plan-edges | should-fix | in-change | D4 loses the failure on a second rerun when the requirement first failed in the replaced retry and its `ctl-ungraded` row was deferred in round 1: the first rerun drops the `ctl-requirement` row, and the undo then closes the `ctl-ungraded` row again. | specs/openspec-review-rounds/spec.md > Scenario: A second rerun leaves it out again — "the row is still a `blocker`, and the verdict is `changes-requested`" | In D4, collect the requirements with an open `ctl-ungraded` `blocker` before `undo_replaced_round` runs, and count them with the blockers of the ledger after it. Add to task 1.2 a test: round 1 leaves the requirement `not graded` and its row is `deferred`, the retry grades it `NOT MET`, and two merges at that head with no grade for it both give a `ctl-ungraded` `blocker` and `changes-requested`. |  | severity? blocker 0.78 | unmet-requirement |
| R-4 | plan-edges | should-fix | in-change | The planned test of the second rerun can pass without the rule that an open `ctl-ungraded` `blocker` counts: after the history of the first scenario, the `fixed` `ctl-requirement` row of round 1 is still in the ledger and gives the `blocker` alone. | design.md > D4: A left-out requirement that failed before is a `blocker` — "An open `ctl-ungraded` `blocker` counts too" | In task 1.2, say that the test of the second rerun starts from a requirement that first failed in the replaced retry, so that its `ctl-requirement` row leaves the ledger at the first rerun. Assert that the ledger then holds no other `blocker` of the requirement, and that the test fails if only `ctl-requirement` rows count. |  | severity? blocker 0.60 | false-test |
| R-5 | plan-edges | should-fix | in-change | No scenario or task tests that a rerun keeps a run of an earlier round. An implementation that drops each run with a round number in a rerun passes every planned test, because the only run that must survive a rerun names no round. | specs/openspec-review-rounds/spec.md > Requirement: A rerun of a retry drops the runs of the replaced retry — "SHALL apply only to the runs of earlier rounds" | Add to task 2.2 a test in `VerifyTests`: round 1 records a passed run of A and a failed run of a `Verify with` command B, the retry in round 2 records neither, and a rerun of round 2 records neither. The merge exits 0, and `## Verification runs` holds both runs with the round 1. |  |  | false-test |
| R-6 | plan-edges | should-fix | in-change | D4 holds for each retry, but each scenario and planned test of the severity uses a rerun. An implementation that raises the `blocker` only when the merge replaces a round passes them all, and a later retry then loses the failure. | design.md > D4: A left-out requirement that failed before is a `blocker` — "The rule holds for each retry, and not only for a rerun." | Add to task 1.2 a check of a retry that replaces nothing. `test_ungraded_from_earlier_round` has the history: its `ctl-requirement` row is `fixed`, and the requirement shows `not graded`. Assert there that the `ctl-ungraded` row is a `blocker` and that the verdict is `changes-requested`. |  | severity? blocker 0.86 | false-test |
| R-7 | plan-edges | suggestion | in-change | No scenario says what `decide` gives for a `ctl-ungraded` row that is a `blocker`. Today it recommends `fix`, and a row recorded `fixed` after the round makes the next merge at that head exit 2, although the design wants a plain rerun there. | design.md > Risks / Trade-offs — "`ctl-ungraded` rows need no disposition first." | Say in task 2.3 that `SKILL.md` tells the controller to run the merge again with a complete envelope for a `ctl-ungraded` `blocker`, with no triage of that row first, or list the case in `## Not covered`. |  |  |  |
| R-8 | plan-edges | suggestion | in-change | Two commands that look like secrets have the same text in the record, so a rerun with a run of one of them satisfies the refusal for a failed run of the other. | design.md > D3: The merge refuses if a dropped failure has no new run — "It compares commands as `joined_runs` does." | List in `## Not covered` a run whose command the merge replaced with the secret marker. |  |  |  |

## Repeats

None.

## Accepted

None.

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | plan | pass | de4ffe9cbbe57cfcb8a61a064d1e3425f9c618dc | 0d31556db4c2feacf2bfbba098e7fb38707812cb60587f9f9b0dd4c6cf8a27dd | cbc1cb36067e | approve-with-notes | 8 | 0 | 0 | 0 |  |

## Judge

judge: 16 questions, 0.001 USD

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|

### Not run

Plan phase: no verification runs.

## Verification runs

None.

## Dropped

None.

## Lens notes

- plan-approach: D1, D2 and D4 produce their mapped requirements in the code at head: the round and added cells exist, failed_requirements reads the full table before the drop, and undo_round gives the fixed disposition back before controller_rows runs.
- plan-approach: The helpers gap_pass, gap_retry and carried_pass are in VerifyTests, as Reuse says.
- plan-edges: I1: A merge that replaces a retry never shows a grade, a matrix row or a run that only the replaced retry wrote \| enforced at retry_matrix, graded_requirements and the run filter of merge (tasks 1.1, 2.1, 2.2) \| boundary test: left-out requirement, left-out scenario, left-out passed run; the other side of the equality is tested for grades and rows, not for runs (ped-4)
- plan-edges: I2: A live failed run of the replaced retry never disappears with no new run of its command \| enforced at the refusal of D3 (task 2.2) \| boundary test: a `Verify with` command only; a test of a dropped matrix row passes through (ped-1)
- plan-edges: I3: A retry that leaves out a requirement with an open or fixed blocker never gives a verdict other than changes-requested \| enforced at controller_rows (task 1.2) \| boundary test: fixed and accepted blocker; gaps in ped-2, ped-3 and ped-5
- plan-edges: I4: Each run names the round that recorded it, and a carried run keeps its round \| enforced at render and RUN_LINE (task 2.1) \| boundary test: carried and new run, no round, command that ends with a backtick and text in parentheses
- plan-edges: I5: A refused merge leaves review.md as it was \| enforced at merge, which writes the file after every refusal \| boundary test: scenario A failed run that the rerun leaves out
- plan-edges: I6: An ungraded requirement adds exactly one ctl-ungraded row and no ctl-absent row \| enforced at ungraded_scope and controller_rows \| boundary test: the existing tests of the modified requirement
- plan-edges: Probe of undo_round and assign at head, with the D4 severity given by hand: after the second undo the ledger held only the ctl-ungraded row, deferred and should-fix (ped-2).
- plan-edges: Probe of live_runs at head: a failed run of `check 1.2` is live with the row `1.2` in the matrix, and not live with that row gone (ped-1).
- plan-fit: Each component edits an existing function of review_merge.py (retry_matrix, graded_requirements, carried_runs, live_runs, RUN_LINE) and reuses failed_requirements, live_runs and Refusal. No new copy found.

## Ledger

| id | first | last | severity | scope | consequence | location | disposition | basis | fixed_after | override | judge | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-1 | 1 | 1 | should-fix | deviates-design | wrong-behaviour | ["artifact",["clarify.md","Q3: With Q2, a rerun can leave out a command that failed in the replaced retry, and the failure then disappears. What does the merge do?"],"It refuses and names the command."] | fixed | 51f64e2a22abd15877887f1afd53f54de4301a06 | 1 |  | scope? in-change 0.70; severity? blocker 0.75 | D3 tests a dropped failed run against the matrix of the rerun, from which D1 has already dropped the rows of a left-out requirement. So if the replaced retry graded a requirement MET with a failed run of its test, and the rerun leaves out both the requirement and the run, the merge does not refuse. The ctl-verify blocker of the replaced round leaves the ledger too, and the requirement gets only a should-fix ctl-ungraded row. Q3 of clarify.md and the proposal ask for a refusal here, and D3 gives no reason for the exception. |
| R-2 | 1 | 1 | should-fix | deviates-design | wrong-behaviour | ["artifact",["design.md","D3: The merge refuses if a dropped failure has no new run"],"or it names the test of a matrix row of the rerun"] | fixed | 51f64e2a22abd15877887f1afd53f54de4301a06 | 1 |  | scope? in-change 0.90 | A failed test run of the replaced retry disappears without a refusal when the rerun also leaves out its matrix row: D1 drops the row first, so D3 finds no row that makes the run live. |
| R-3 | 1 | 1 | should-fix | in-change | unmet-requirement | ["artifact",["specs/openspec-review-rounds/spec.md","Scenario: A second rerun leaves it out again"],"the row is still a `blocker`, and the verdict is `changes-requested`"] | fixed | 51f64e2a22abd15877887f1afd53f54de4301a06 | 1 |  | severity? blocker 0.78 | D4 loses the failure on a second rerun when the requirement first failed in the replaced retry and its `ctl-ungraded` row was deferred in round 1: the first rerun drops the `ctl-requirement` row, and the undo then closes the `ctl-ungraded` row again. |
| R-4 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["design.md","D4: A left-out requirement that failed before is a `blocker`"],"An open `ctl-ungraded` `blocker` counts too"] | fixed | 51f64e2a22abd15877887f1afd53f54de4301a06 | 1 |  | severity? blocker 0.60 | The planned test of the second rerun can pass without the rule that an open `ctl-ungraded` `blocker` counts: after the history of the first scenario, the `fixed` `ctl-requirement` row of round 1 is still in the ledger and gives the `blocker` alone. |
| R-5 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["specs/openspec-review-rounds/spec.md","Requirement: A rerun of a retry drops the runs of the replaced retry"],"SHALL apply only to the runs of earlier rounds"] | fixed | 51f64e2a22abd15877887f1afd53f54de4301a06 | 1 |  |  | No scenario or task tests that a rerun keeps a run of an earlier round. An implementation that drops each run with a round number in a rerun passes every planned test, because the only run that must survive a rerun names no round. |
| R-6 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["design.md","D4: A left-out requirement that failed before is a `blocker`"],"The rule holds for each retry, and not only for a rerun."] | fixed | 51f64e2a22abd15877887f1afd53f54de4301a06 | 1 |  | severity? blocker 0.86 | D4 holds for each retry, but each scenario and planned test of the severity uses a rerun. An implementation that raises the `blocker` only when the merge replaces a round passes them all, and a later retry then loses the failure. |
| R-7 | 1 | 1 | suggestion | in-change |  | ["artifact",["design.md","Risks / Trade-offs"],"`ctl-ungraded` rows need no disposition first."] | fixed | 51f64e2a22abd15877887f1afd53f54de4301a06 | 1 |  |  | No scenario says what `decide` gives for a `ctl-ungraded` row that is a `blocker`. Today it recommends `fix`, and a row recorded `fixed` after the round makes the next merge at that head exit 2, although the design wants a plain rerun there. |
| R-8 | 1 | 1 | suggestion | in-change |  | ["artifact",["design.md","D3: The merge refuses if a dropped failure has no new run"],"It compares commands as `joined_runs` does."] | fixed | 51f64e2a22abd15877887f1afd53f54de4301a06 | 1 |  |  | Two commands that look like secrets have the same text in the record, so a rerun with a run of one of them satisfies the refusal for a failed run of the other. |

## Reviewed files

| path | content | patch |
|---|---|---|
| openspec/changes/openspec-review-replaced-retry/.openspec.yaml | 25773877b88adbc721463fec16ca9c76cd1d24d7 |  |
| openspec/changes/openspec-review-replaced-retry/clarify.md | ae157a6d52f385fae8329785aec05fcb7a2d71da |  |
| openspec/changes/openspec-review-replaced-retry/design.md | de5366082e6adbba8376129f846ec138ab02ba8f |  |
| openspec/changes/openspec-review-replaced-retry/proposal.md | e58dde26ab58326948a03963861d58b56d96ff89 |  |
| openspec/changes/openspec-review-replaced-retry/specs/openspec-review-rounds/spec.md | a02a657c5a4edef0256718608406845312632eea |  |
| openspec/changes/openspec-review-replaced-retry/specs/openspec-review/spec.md | edf7d230ac25f864005322d56579c8112fc5e38d |  |
| openspec/changes/openspec-review-replaced-retry/tasks.md | sha256:810ef302fe32911706032715671488ab4e5ae2db6da1871b305789da6a506a32 |  |
