---
verdict: approve
phase: plan
reviewed_at: 2026-12-15T01:45:00+00:00
head: abbd74adec66bc6a30608f9cd1e203df95b9a3ed
round: 2
next_id: 17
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
| an open issue around how reviews are handled with regards to squash merges, and beign smart about re-reviwing code/plans/etc | goal | The proof command records a run after the change lands; The gate asks for each proof; The gate compares reviewed content, not paths |
| Record proofs: tasks.md marks post-merge tasks. | goal | A post-merge group holds the proof tasks |
| The review before the merge treats them as pending. | goal | The verify pass leaves a proof task open; The merge accepts a post-merge row only for its proof task; The verify pass checks tasks, decisions and invariants |
| After the merge, a command writes each proof and its exit code into review.md, with no new agent round. | goal | The merge lists the proofs that the change owes; The proof command records a run after the change lands |
| A `## Post-merge` group of `tasks.md` holds proof tasks. Each one names one command and the requirements that it proves. | what-changes | A post-merge group holds the proof tasks |
| The verify pass grades the code of such a requirement before the merge. The proof task stands in for the missing test. | what-changes | The verify pass leaves a proof task open; The merge accepts a post-merge row only for its proof task; The verify pass checks tasks, decisions and invariants |
| The implementation merge writes each proof task into a `## Post-merge proofs` table of `review.md`. | what-changes | The merge lists the proofs that the change owes |
| A new `review_merge.py proof` command records, after the change lands, the command that ran, its exit code and the commit. | what-changes | The proof command records a run after the change lands |
| The archive gate denies until each proof task has a passing proof. | what-changes | The gate asks for each proof |
| A corrected proof command does not make the review stale. The record keeps the reviewed command and the command that ran. | what-changes | The gate compares reviewed content, not paths; The proof command records a run after the change lands |
| The guidance places the implementation review after the last task outside the post-merge group (#38). | what-changes | The guidance places the review before the merge |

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
| 1 | plan | pass | a76704e4e111d1f1f621be4127474ac815f190e2 | b7171a88ed62122c4fb7cf7b232d1d42c0a1e21f7a51786ce581813252f8a8d9 | a268c74337f2 | changes-requested | 16 | 0 | 0 | 0 |  |
| 2 | plan | check | abbd74adec66bc6a30608f9cd1e203df95b9a3ed | 82996386f39ee6573897220fae764930a38a2eabcf7d7e4b3df6d38c5cc924a1 | d8d3fc9d7c08 | approve | 0 | 0 | 0 | 0 |  |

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
| R-1 | 1 | 1 | blocker | in-change | unmet-requirement | ["artifact",[".openspec.yaml","goal"],"The review before the merge treats them as pending."] | fixed | abbd74adec66bc6a30608f9cd1e203df95b9a3ed | 1 |  |  | No requirement or decision lets a requirement whose only missing test is a proof task get a grade above PARTIAL. The merge makes each PARTIAL a blocker, so the review before the merge does not treat the proof as pending. |
| R-2 | 1 | 1 | blocker | in-change | wrong-behaviour | ["artifact",["specs/openspec-review/spec.md","Requirement: The proof command records a run after the change lands"],"For each proof task whose command of `tasks.md` has a line, it SHALL record that command, the exit code and the current commit."] | fixed | abbd74adec66bc6a30608f9cd1e203df95b9a3ed | 1 |  |  | proof reuses read_runs, which replaces a secret-shaped command line with a marker, so a proof task whose command passes a token option, an authorization header or a 32-hex digest never matches its task: proof exits 2 and the gate denies forever. |
| R-3 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["design.md","Invariants"],"I3: No proof is recorded before the change lands."] | fixed | abbd74adec66bc6a30608f9cd1e203df95b9a3ed | 1 |  |  | I3 is tested only with no landing commit on the default branch; the likeliest misuse, proof on the change branch after the squash landed (landing exists, current commit does not descend from it), has no test. |
| R-4 | 1 | 1 | should-fix | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Scenario: A row for its proof task"],"the merge adds no row for it, and the row does not count as `not-run`"] | fixed | abbd74adec66bc6a30608f9cd1e203df95b9a3ed | 1 |  |  | Task 2.1 checks only that a row for an ordinary task blocks; the THEN of 'A row for its proof task' says the row does not count as not-run, and verify_rows marks every unmatched implementation row not-run today, which turns approve into approve-with-notes. |
| R-5 | 1 | 1 | should-fix | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Scenario: A row for another requirement"],"the verdict is `changes-requested`, and a finding names the scenario"] | fixed | abbd74adec66bc6a30608f9cd1e203df95b9a3ed | 1 |  | severity? blocker 0.69 | No step of task 2.1 proves 'A row for another requirement': a post-merge row naming a real proof task whose Covers: lacks the scenario's requirement. |
| R-6 | 1 | 1 | should-fix | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Requirement: The merge accepts a post-merge row only for its proof task"],"A retry SHALL keep the status of a row that it does not grade again."] | fixed | abbd74adec66bc6a30608f9cd1e203df95b9a3ed | 1 |  |  | The retry clause has no scenario and no task step: carried_matrix keeps the status but drops verified, so a carried post-merge row goes through verify_rows and the post-merge check again in each retry. |
| R-7 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["specs/openspec-review/spec.md","Requirement: A post-merge group holds the proof tasks"],"A task under a `##` heading of `tasks.md` whose title begins `Post-merge`, after an optional group number, is a proof task."] | fixed | abbd74adec66bc6a30608f9cd1e203df95b9a3ed | 1 |  |  | The proof-group heading rule has an optional number and a 'begins' test, but the only scenario uses `## 3. Post-merge`; no test covers `## Post-merge` with no number, a heading with Post-merge later in its title, or an ordinary group after the proof group. |
| R-8 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["specs/openspec-review/spec.md","Requirement: The gate asks for each proof"],"a row with exit code 0, the command that the task holds now"] | fixed | abbd74adec66bc6a30608f9cd1e203df95b9a3ed | 1 |  |  | The proofs table writes commands into a markdown cell and the gate reads them back to compare with the task's command; a proof command with a pipe (`... \| grep -q x`) is likely, and no task tests that round trip. |
| R-9 | 1 | 1 | should-fix | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Scenario: No proof task"],"`review.md` has no `## Post-merge proofs` section"] | fixed | abbd74adec66bc6a30608f9cd1e203df95b9a3ed | 1 |  |  | Task 2.1 names no check for the proofs table: neither the two rows with commands and empty results nor the absent section when tasks.md has no post-merge group. |
| R-10 | 1 | 1 | should-fix | in-change | drift | ["artifact",["design.md","D1: A group heading marks proof tasks"],"One parser in `openspec_review_lib.py` reads tasks for `spec_check.py`, the merge and the gate."] | fixed | abbd74adec66bc6a30608f9cd1e203df95b9a3ed | 1 |  | severity? blocker 0.64 | Reuse moves tasks_of but omits task_verify_commands, the library's second task and `Verify with` reader, which skips continuation lines. |
| R-11 | 1 | 1 | should-fix | in-change | drift | ["artifact",["design.md","D3: The record holds one table of proofs"],"The merge writes it from `tasks.md`, and `proof` fills the last three columns."] | fixed | abbd74adec66bc6a30608f9cd1e203df95b9a3ed | 1 |  |  | The merge needs each proof task's requirements, but the only `Covers:` split rule is inline in spec_check.task_rules, and the plan does not move it. |
| R-12 | 1 | 1 | should-fix | in-change | drift | ["artifact",["specs/openspec-review/spec.md","Requirement: The proof command records a run after the change lands"],"unless the current commit descends from the landing commit on the default branch."] | fixed | abbd74adec66bc6a30608f9cd1e203df95b9a3ed | 1 |  | severity? suggestion 0.74 | The proof command (D4) and the gate (D5) each test a commit against the landing commit, and the plan shares only landing_commit(). |
| R-13 | 1 | 1 | suggestion | in-change |  | ["artifact",["design.md","Risks / Trade-offs"],"The command must test for the change itself. The gate cannot know."] | fixed | abbd74adec66bc6a30608f9cd1e203df95b9a3ed | 1 |  | severity? should-fix 0.64 | The mitigation of the risk that a proof runs against a system without the change asks the command to test for the change itself, but no task puts that rule in the skill text or the tasks instruction. |
| R-14 | 1 | 1 | suggestion | in-change |  | ["artifact",["design.md","D4: The proof command records runs, and runs nothing"],"A run belongs to a task when its command equals the command of that task, with white space joined."] | fixed | abbd74adec66bc6a30608f9cd1e203df95b9a3ed | 1 |  | severity? should-fix 0.69 | D4 joins white space when it matches a run to a task, but the gate rule compares the ran command with the task's command now with no stated normalisation, so a command with two spaces or a wrapped task line can record and still deny. |
| R-15 | 1 | 1 | suggestion | in-change |  | ["artifact",["specs/openspec-review/spec.md","Scenario: A failed run"],"its row holds exit code 1"] | fixed | abbd74adec66bc6a30608f9cd1e203df95b9a3ed | 1 |  | severity? should-fix 0.65 | A rerun of a failed proof is unspecified: a second proof call after exit 1, or a --runs file with exit 1 then exit 0 for one command; which result the row keeps decides whether the gate ever allows. |
| R-16 | 1 | 1 | suggestion | in-change |  | ["artifact",["design.md","D3: The record holds one table of proofs"],"`## Post-merge proofs` in `review.md` holds `task \| requirements \| reviewed \| ran \| exit \| commit`."] | fixed | abbd74adec66bc6a30608f9cd1e203df95b9a3ed | 1 |  | severity? should-fix 0.69 | Reuse has no row for the new proofs table, which the merge writes, proof rewrites and the gate reads. |

## Reviewed files

| path | content | patch |
|---|---|---|
| openspec/changes/openspec-review-post-merge-proofs/.openspec.yaml | 36de8950e27972234824797eeefdfb3bd0dbf53a |  |
| openspec/changes/openspec-review-post-merge-proofs/clarify.md | 3159c126324ad246133f74f753534cbd7e48dea1 |  |
| openspec/changes/openspec-review-post-merge-proofs/design.md | 378da505d1d0a13f691c1c48f816bec9470fb45f |  |
| openspec/changes/openspec-review-post-merge-proofs/proposal.md | 9e569640a9f3481139937952ac5aa2ea69ebd9a2 |  |
| openspec/changes/openspec-review-post-merge-proofs/specs/openspec-review/spec.md | cbe890877b0055b270c1cef5a764add9b3a5ed2d |  |
| openspec/changes/openspec-review-post-merge-proofs/tasks.md | sha256:5ef455857d9abb0cda9fb4f3cc8289224269e764c815802d46ab5d1179140ae4 |  |
