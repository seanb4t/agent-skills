---
verdict: approve
phase: plan
reviewed_at: 2026-12-17T02:39:18+00:00
head: a5d457bedfd99b92e7a51bc43827da618cec3f89
round: 3
next_id: 13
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

## Repeats

None.

## Accepted

None.

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | plan | pass | de4ffe9cbbe57cfcb8a61a064d1e3425f9c618dc | 0d31556db4c2feacf2bfbba098e7fb38707812cb60587f9f9b0dd4c6cf8a27dd | cbc1cb36067e | approve-with-notes | 8 | 0 | 0 | 0 |  |
| 2 | plan | pass | 403cfd01cadddb1ae7be775abdf9e5368524ab10 | e0bc38b859c634dd4ec978142be0ddc8f9ce563f5f8b7a7e0dc0071e65b0a9e9 | 4cf9ae1c7e46 | approve-with-notes | 4 | 0 | 0 | 8 | the operator asked for a review after the plan fixes |
| 3 | plan | check | a5d457bedfd99b92e7a51bc43827da618cec3f89 | 255a8a683e85471815a516ca53102c342c8389b2d8b3e9d0eb15e32c54cda9ce | dcfe3fd7f65b | approve | 0 | 0 | 0 | 0 |  |

## Judge

judge: 0 questions, 0.000 USD

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|

### Not run

Plan phase: no verification runs.

## Verification runs

None.

## Dropped

None.

## Ledger

| id | first | last | severity | scope | consequence | location | disposition | basis | fixed_after | override | judge | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-1 | 1 | 2 | should-fix | deviates-design | wrong-behaviour | ["artifact",["clarify.md","Q3: With Q2, a rerun can leave out a command that failed in the replaced retry, and the failure then disappears. What does the merge do?"],"It refuses and names the command."] | resolved | resolved in round 2 from fixed 51f64e2a22abd15877887f1afd53f54de4301a06 | 1 |  | scope? in-change 0.70; severity? blocker 0.75 | D3 tests a dropped failed run against the matrix of the rerun, from which D1 has already dropped the rows of a left-out requirement. So if the replaced retry graded a requirement MET with a failed run of its test, and the rerun leaves out both the requirement and the run, the merge does not refuse. The ctl-verify blocker of the replaced round leaves the ledger too, and the requirement gets only a should-fix ctl-ungraded row. Q3 of clarify.md and the proposal ask for a refusal here, and D3 gives no reason for the exception. |
| R-2 | 1 | 2 | should-fix | deviates-design | wrong-behaviour | ["artifact",["design.md","D3: The merge refuses if a dropped failure has no new run"],"or it names the test of a matrix row of the rerun"] | resolved | resolved in round 2 from fixed 51f64e2a22abd15877887f1afd53f54de4301a06 | 1 |  | scope? in-change 0.90 | A failed test run of the replaced retry disappears without a refusal when the rerun also leaves out its matrix row: D1 drops the row first, so D3 finds no row that makes the run live. |
| R-3 | 1 | 2 | should-fix | in-change | unmet-requirement | ["artifact",["specs/openspec-review-rounds/spec.md","Scenario: A second rerun leaves it out again"],"the row is still a `blocker`, and the verdict is `changes-requested`"] | resolved | resolved in round 2 from fixed 51f64e2a22abd15877887f1afd53f54de4301a06 | 1 |  | severity? blocker 0.78 | D4 loses the failure on a second rerun when the requirement first failed in the replaced retry and its `ctl-ungraded` row was deferred in round 1: the first rerun drops the `ctl-requirement` row, and the undo then closes the `ctl-ungraded` row again. |
| R-4 | 1 | 2 | should-fix | in-change | false-test | ["artifact",["design.md","D4: A left-out requirement that failed before is a `blocker`"],"An open `ctl-ungraded` `blocker` counts too"] | resolved | resolved in round 2 from fixed 51f64e2a22abd15877887f1afd53f54de4301a06 | 1 |  | severity? blocker 0.60 | The planned test of the second rerun can pass without the rule that an open `ctl-ungraded` `blocker` counts: after the history of the first scenario, the `fixed` `ctl-requirement` row of round 1 is still in the ledger and gives the `blocker` alone. |
| R-5 | 1 | 2 | should-fix | in-change | false-test | ["artifact",["specs/openspec-review-rounds/spec.md","Requirement: A rerun of a retry drops the runs of the replaced retry"],"SHALL apply only to the runs of earlier rounds"] | resolved | resolved in round 2 from fixed 51f64e2a22abd15877887f1afd53f54de4301a06 | 1 |  |  | No scenario or task tests that a rerun keeps a run of an earlier round. An implementation that drops each run with a round number in a rerun passes every planned test, because the only run that must survive a rerun names no round. |
| R-6 | 1 | 2 | should-fix | in-change | false-test | ["artifact",["design.md","D4: A left-out requirement that failed before is a `blocker`"],"The rule holds for each retry, and not only for a rerun."] | resolved | resolved in round 2 from fixed 51f64e2a22abd15877887f1afd53f54de4301a06 | 1 |  | severity? blocker 0.86 | D4 holds for each retry, but each scenario and planned test of the severity uses a rerun. An implementation that raises the `blocker` only when the merge replaces a round passes them all, and a later retry then loses the failure. |
| R-7 | 1 | 2 | suggestion | in-change |  | ["artifact",["design.md","Risks / Trade-offs"],"`ctl-ungraded` rows need no disposition first."] | resolved | resolved in round 2 from fixed 51f64e2a22abd15877887f1afd53f54de4301a06 | 1 |  |  | No scenario says what `decide` gives for a `ctl-ungraded` row that is a `blocker`. Today it recommends `fix`, and a row recorded `fixed` after the round makes the next merge at that head exit 2, although the design wants a plain rerun there. |
| R-8 | 1 | 2 | suggestion | in-change |  | ["artifact",["design.md","D3: The merge refuses if a dropped failure has no new run"],"It compares commands as `joined_runs` does."] | resolved | resolved in round 2 from fixed 51f64e2a22abd15877887f1afd53f54de4301a06 | 1 |  |  | Two commands that look like secrets have the same text in the record, so a rerun with a run of one of them satisfies the refusal for a failed run of the other. |
| R-9 | 2 | 2 | should-fix | in-change | unmet-requirement | ["artifact",["design.md","D4: A left-out requirement that failed before is a `blocker`"],"`merge` collects these rows before `undo_replaced_round` runs."] | fixed | 13c2b8a508ba869cde1ff35cba36fad8ae13b512 | 2 |  | severity? blocker 0.67 | D4 collects an open `ctl-ungraded` `blocker` only before the undo. If the replaced retry resolved that row, it is `resolved` at that time and open only after the undo, so the merge does not count it, sets it to `should-fix`, and gives `approve-with-notes`. |
| R-10 | 2 | 2 | should-fix | in-change | false-test | ["artifact",["design.md","D3: The merge refuses if a dropped failure has no new run"],"The matrix for this question holds the rows of the rerun, and each row that D1 dropped and whose scenario the rerun gives no row."] | fixed | 13c2b8a508ba869cde1ff35cba36fad8ae13b512 | 2 |  | severity? blocker 0.75 | No scenario or task tests a failed run whose test belongs to a matrix row of an earlier round that D1 keeps. D3 names only `the rows of the rerun` and the dropped rows. Code that checks the rows of the new envelopes and the dropped rows passes each planned test, but hides this failure as `not-run` with `approve-with-notes`. |
| R-11 | 2 | 2 | suggestion | in-change |  | ["artifact",["specs/openspec-review-rounds/spec.md","Requirement: A rerun of a retry drops the runs of the replaced retry"],"WHEN a merge replaces a verify retry, it SHALL drop each run that the replaced retry recorded."] | fixed | 13c2b8a508ba869cde1ff35cba36fad8ae13b512 | 2 |  | severity? should-fix 0.75 | pap-1: A `--full` pass at the head of a retry also replaces that retry, but its kind is `pass`. The requirement then asks for the refusal, while the plan speaks only of reruns: no scenario, no decision and no item of `Not covered` says whether a dropped live failed run is refused there.; ped-3: A merge with `--full` at the head of a retry replaces that retry with a pass. The requirement asks each merge that replaces a retry to refuse for a lost live failure, but the design speaks only of a rerun, and `## Not covered` does not list the pass. |
| R-12 | 2 | 2 | suggestion | in-change |  | ["artifact",["design.md","D4: A left-out requirement that failed before is a `blocker`"],"A row that the operator closed does not count."] | fixed | 13c2b8a508ba869cde1ff35cba36fad8ae13b512 | 2 |  | severity? blocker 0.78 | Q4 and the modified requirement make the `ctl-ungraded` row a `blocker` for each requirement that failed before. D4 leaves out a failure that the operator closed and gives no reason, so the two specs of the change say different things about an accepted failure. |

## Reviewed files

| path | content | patch |
|---|---|---|
| openspec/changes/openspec-review-replaced-retry/.openspec.yaml | 25773877b88adbc721463fec16ca9c76cd1d24d7 |  |
| openspec/changes/openspec-review-replaced-retry/clarify.md | 19ac533d8ee5daa745810d4525ae464d0578af32 |  |
| openspec/changes/openspec-review-replaced-retry/design.md | a00354b08e874fce1a819a2cfaf75d29d885a4f4 |  |
| openspec/changes/openspec-review-replaced-retry/proposal.md | 3f4966c8fcf789a233d75031d23c221d48e08642 |  |
| openspec/changes/openspec-review-replaced-retry/specs/openspec-review-rounds/spec.md | a757412695af5706984eb55df9ace5994672942e |  |
| openspec/changes/openspec-review-replaced-retry/specs/openspec-review/spec.md | 03094e764eeb9edb2577602f6281e400eefdb2ab |  |
| openspec/changes/openspec-review-replaced-retry/tasks.md | sha256:d084d9fdb9403df4f584b6ad2eb71e787968f77b89c9f2af15a31e37b148df0a |  |
