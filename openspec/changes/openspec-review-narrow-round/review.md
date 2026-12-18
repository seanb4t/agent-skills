---
verdict: changes-requested
phase: plan
reviewed_at: 2026-12-18T15:24:03+00:00
head: 92f0cf3c92592a9122979eade500547e01cb73ad
round: 1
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
| A smaller round can grade only the requirements whose covering files changed. | goal | A round after an approval grades what changed; A round that cannot be narrow is a pass; A narrow round keeps no old result of what it grades |
| After an approval, a round of the new kind `narrow` grades only the requirements that the changed files touch. It keeps the grades and the matrix rows of the others. | what-changes | A round after an approval grades what changed; A narrow round keeps no old result of what it grades; A narrow round starts a count of retries; A rerun of a narrow round grades the same requirements; An ungraded requirement adds one row |
| The prior step finds these requirements from the evidence of `## Requirements` and from the coverage matrix. | what-changes | A round after an approval grades what changed |
| Each `Verify with` command and each test of the matrix runs again in a narrow round, so a kept grade never rests on an old test run. | what-changes | A narrow round rests on new test runs |
| If the prior step cannot tie the changed files to requirements, the round is a pass over the whole change, as today. The same holds after a text edit of a file of the change directory, for a new file, for a file list that misses a reviewed file, and after two narrow rounds since the last pass. | what-changes | A round that cannot be narrow is a pass; Two narrow rounds lead to a pass |
| `--full --reason` still starts a pass over the whole change. | what-changes | none |

## Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|
| R-1 | plan-approach | blocker | in-change | No requirement, scenario or read check carries the item that --full --reason still starts a pass after an approval, and the new requirement states narrow for that case with no exception. | proposal.md > What Changes — "`--full --reason` still starts a pass over the whole change." | Add a scenario to 'A round that cannot be narrow is a pass': after an approval and one commit to a file that a requirement names, the prior step with --full --reason gives a pass. Name --full in that requirement's sentence. |  |  | unmet-requirement |
| R-2 | plan-edges | should-fix | in-change | No scenario has two changed files of which a requirement names only one. Rule 8 of D3 can be read as "no changed file is named", and that reading gives a narrow round here, against I3. | design.md > D3: The rules run in one order, and each one gives a reason — "No requirement names a changed file." | Word rule 8 as "a changed file is named by no requirement". Add a scenario and a NarrowTests test in task 1.2: one commit changes a named file and an unnamed file, and the round is a pass that names the unnamed file. Repeat it with a `not graded` requirement, which already makes the list of the round non-empty. |  |  | wrong-behaviour |
| R-3 | plan-edges | should-fix | in-change | No scenario proves that a second narrow round is allowed. The three scenarios of the limit start with two narrow rounds or with none since the pass, so a limit of one passes each test. | specs/openspec-review-rounds/spec.md > Scenario: A third late commit — "round 1 is a pass, rounds 2 and 3 are narrow, each one approved" | Add a scenario "A second late commit" to "Two narrow rounds lead to a pass": round 1 is a pass, round 2 is narrow and approved, one commit changes a named file, and round 3 is narrow. Test it in RoundKindTests in task 1.1. |  |  | false-test |
| R-4 | plan-edges | should-fix | in-change | D4 repeats the shared-name rule until it adds nothing, but the one scenario needs a single step. A single-step build passes it, and then a requirement outside the round shares a scenario name with one inside it. | design.md > D4: What a narrow round grades — "The last rule repeats until it adds nothing." | Add a scenario and a NarrowTests test in task 1.2: A shares a name with B, B shares another name with C, and a changed file belongs to A. The round grades A, B and C. Order the requirements C, B, A in the spec, so that one loop in spec order does not pass by chance. |  |  | wrong-behaviour |
| R-5 | plan-edges | should-fix | in-change | D4 sets a whole-path match, and no scenario or task tests a near miss. D4 says that a chance match only adds a requirement, but it also defeats rule 8: an unnamed `a/b.py` beside a named `x/a/b.py` gives a narrow round and not a pass. | design.md > D4: What a narrow round grades — "So `a/b.py` does not match in `x/a/b.py`." | In task 1.2, add NarrowTests cases where the one changed file is `a/b.py` and the cells name only `x/a/b.py`, and only `a/b.pyi`: each gives a pass. Add the match cases `a/b.py:12` in an evidence cell and `a/b.py: Class.test` as the second item of a `covered by` cell. Correct the sentence of D4. |  |  | wrong-behaviour |
| R-6 | plan-edges | should-fix | in-change | round_plan lists the kinds that refuse a rerun at the same head after a row was triaged fixed. Neither the design nor a task adds narrow there, so a failed narrow round with a fix that is not committed runs again as a rerun, where a pass or a retry says to commit first. | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:1312 — "if replaced and fixed and phase == 'implementation' and replaced['kind'] in (PASS, RETRY)" | Name this rule in D1 and task 1.1. Add a test to RoundKindTests: a narrow round at the present head asked for a change and a row is fixed after it, and round_plan raises RoundRefused with "commit the fixes first". |  |  | wrong-behaviour |
| R-7 | plan-edges | should-fix | in-change | Task 3.1 adds the tests of the prompt lines to NarrowTests, but its Verify command runs tests/test_suite_agents.py only, so the task passes with those tests red. It also asks for no test that `changed files:` is absent in a rerun. | tasks.md > 3. The agent and the skill — "Add tests of the prompt lines, with one batch and with two, to `NarrowTests`." | Add `mise run test tests/test_openspec_review.py::NarrowTests` to the Verify commands of task 3.1. Add `changed files` to PROMPT_KEYS in the task, and a test that runs prior again in the same handoff directory, as a rerun, and finds no `changed files:` line. |  |  | false-test |
| R-8 | plan-edges | suggestion | in-change | With openspec/ in a subdirectory of the git repository, `## Reviewed files` holds paths from the git top, while evidence holds paths from the repository root of the review. The whole-path match then never holds, so each round after an approval is a pass. | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py:920 — """"The paths that differ between two commits, from the top of the repository, a moved file as its old and its new" | Say in D4 that the compare uses the path from the repository root of the review, and add one NarrowTests case with the root in a subdirectory. Or list the layout in `## Not covered`, because it falls back to a pass. |  |  |  |
| R-9 | plan-edges | suggestion | in-change | After a retry approved, the recorded content is that of the retry. A file that the fix commit changed and that a kept MET requirement names then counts as unchanged, so the narrow round keeps a grade from before that change. Today the next pass reads it again. | specs/openspec-review-rounds/spec.md > Scenario: The approval came from a retry — "the retry in round 2 approved, and one commit then changes a file that one requirement names" | List this input in `## Not covered` with its bound, the pass after two narrow rounds. |  | scope? deviates-design 0.66 |  |
| R-10 | plan-edges | suggestion | in-change | The merge reads each run through a secret filter. A `Verify with` command that looks like a secret becomes a marker, so the new refusal of D6 finds no run of it although --runs holds one, and the narrow round can never merge. | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:741 — "runs.append((int(code), filtered(command.strip()) if secrets else command.strip()))" | Compare the commands with the same filter on both sides, or read the runs with secrets=False for this check and print the filtered command. Test it with a command that sets a variable whose name ends in TOKEN, or list the input in `## Not covered`. |  | severity? blocker 0.60 |  |
| R-11 | plan-edges | suggestion | in-change | The scenario "A wrong base" gives a pass for any recorded file outside the change directory that the base list misses. `openspec/review.json` is in each table and mostly not in that list, so the scenario as written makes each round a pass. Only D2 leaves the file out. | specs/openspec-review-rounds/spec.md > Scenario: A wrong base — "misses a file of `## Reviewed files` that is outside the change directory" | Add "other than `openspec/review.json`" to the WHEN step of the scenario. |  |  |  |
| R-12 | plan-fit | suggestion | in-change | Reuse omits the retry merge functions that the narrow round varies on purpose. Name them and the parameter, or a parallel copy of the retry branches can grow. | design.md > Reuse — "The list of requirements, the batches and the prompt lines follow the retry in `plugins/sb-agent-skills/skills/openspec-" | Name failed_requirements, graded_requirements, retry_matrix and joined_runs in Reuse. State that a narrow round passes its list of requirements to them and differs only in D5 (drop old results) and D6 (carry no runs), so that no second set of branches is written. |  | severity? should-fix 0.65 |  |

## Repeats

None.

## Accepted

None.

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | plan | pass | 92f0cf3c92592a9122979eade500547e01cb73ad | 162148285a161f180223f183730243d7365cabcdf98ac89a766852a64c83a936 | c564b789bb6f | changes-requested | 12 | 0 | 0 | 0 |  |

## Judge

judge: 24 questions, 0.001 USD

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

- plan-approach: The code at head already returns a pass for --full before any other rule of round_plan, so pap-1 needs a scenario and a test, and no new design decision.
- plan-approach: Two scenarios say that the prior step prints `narrow` and names the requirement. The example line of D3 prints a count and the changed files, and the batch line prints counts only. The name stands only in the `retry requirements:` prompt line of D7, so the author should test it there or add it to the printed line.
- plan-approach: agents/bodies/osr-common.md also describes the kinds of a round: it says that the `kind:` line is pass, check or retry, and that a later implementation round is a retry. Task 3.1 and the Impact section name only agents/bodies/osr-verify.md, so the rendered osr-verify text would hold both statements.
- plan-approach: clarify.md says that the goal is in the words of issue #32, while proposal.md takes the item from #56 and gives #32 another subject. GitHub was not read, so which number is right is not checked.
- plan-approach: D7 does not say whether a narrow round judges again a read check of tasks.md whose document changed. When only a read check names the document, rule 8 of D3 gives a pass. When a requirement names it too, the round is narrow.
- plan-edges: I1: A requirement that a narrow round must grade never shows a grade of an earlier round \| enforced at plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py (task 2.1) \| boundary test "A requirement that the agent leaves out"
- plan-edges: I2: A narrow round never approves with a covered row whose test did not run \| enforced at plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py (task 2.2) \| boundary test "A kept requirement whose test did not run". The runs file holds no head, so the script cannot prove "at its head": the controller writes the file for each round
- plan-edges: I3: A new, missing or unnamed changed file never gives a narrow round \| enforced at plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py (task 1.2) \| boundary tests of "A round that cannot be narrow is a pass", without the mixed case (ped-1) and the near path (ped-4)
- plan-edges: I4: At most two narrow rounds run since the latest pass \| enforced at plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py round_plan (task 1.1) \| boundary test at two only, none at one (ped-2)
- plan-edges: I5: The round is closed under shared scenario names \| enforced at plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py (task 1.2) \| boundary test for one step only (ped-3)
- plan-edges: I6: A narrow round carries no earlier run, and each Verify with command outside proof tasks has a new run \| enforced at plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py (task 2.2) \| boundary tests "A task command that did not run" and "The command of a proof task"
- plan-edges: I7: A retry before a narrow round never counts after it \| enforced at plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py verify_run (task 1.1) \| boundary test "A failure after two earlier retries"
- plan-edges: I8: A rerun of a narrow round grades the same requirements \| enforced at plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py (task 2.1) \| boundary test "A second merge at the same head"
- plan-edges: Probe: read_runs turned a command that sets a variable whose name ends in TOKEN into the marker for a dropped line, while verify_commands_of returned the command itself. round_lines refused the kind narrow and named it, as D1 says.
- plan-edges: No property-candidate finding: the repository has no property-test library. An example chain of three requirements is enough for I5.
- plan-fit: Every other component reuses an existing helper: content_changes, covered_files, content_id, comparable_tasks, uncommitted, round_plan, verify_run, KNOWN_KINDS.
- plan-fit gap: Spec files of the change were not read.

## Ledger

| id | first | last | severity | scope | consequence | location | disposition | basis | fixed_after | override | judge | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-1 | 1 | 1 | blocker | in-change | unmet-requirement | ["artifact",["proposal.md","What Changes"],"`--full --reason` still starts a pass over the whole change."] |  |  |  |  |  | No requirement, scenario or read check carries the item that --full --reason still starts a pass after an approval, and the new requirement states narrow for that case with no exception. |
| R-2 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D3: The rules run in one order, and each one gives a reason"],"No requirement names a changed file."] |  |  |  |  |  | No scenario has two changed files of which a requirement names only one. Rule 8 of D3 can be read as "no changed file is named", and that reading gives a narrow round here, against I3. |
| R-3 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["specs/openspec-review-rounds/spec.md","Scenario: A third late commit"],"round 1 is a pass, rounds 2 and 3 are narrow, each one approved"] |  |  |  |  |  | No scenario proves that a second narrow round is allowed. The three scenarios of the limit start with two narrow rounds or with none since the pass, so a limit of one passes each test. |
| R-4 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D4: What a narrow round grades"],"The last rule repeats until it adds nothing."] |  |  |  |  |  | D4 repeats the shared-name rule until it adds nothing, but the one scenario needs a single step. A single-step build passes it, and then a requirement outside the round shares a scenario name with one inside it. |
| R-5 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D4: What a narrow round grades"],"So `a/b.py` does not match in `x/a/b.py`."] |  |  |  |  |  | D4 sets a whole-path match, and no scenario or task tests a near miss. D4 says that a chance match only adds a requirement, but it also defeats rule 8: an unnamed `a/b.py` beside a named `x/a/b.py` gives a narrow round and not a pass. |
| R-6 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py",1312] |  |  |  |  |  | round_plan lists the kinds that refuse a rerun at the same head after a row was triaged fixed. Neither the design nor a task adds narrow there, so a failed narrow round with a fix that is not committed runs again as a rerun, where a pass or a retry says to commit first. |
| R-7 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["tasks.md","3. The agent and the skill"],"Add tests of the prompt lines, with one batch and with two, to `NarrowTests`."] |  |  |  |  |  | Task 3.1 adds the tests of the prompt lines to NarrowTests, but its Verify command runs tests/test_suite_agents.py only, so the task passes with those tests red. It also asks for no test that `changed files:` is absent in a rerun. |
| R-8 | 1 | 1 | suggestion | in-change |  | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py",920] |  |  |  |  |  | With openspec/ in a subdirectory of the git repository, `## Reviewed files` holds paths from the git top, while evidence holds paths from the repository root of the review. The whole-path match then never holds, so each round after an approval is a pass. |
| R-9 | 1 | 1 | suggestion | in-change |  | ["artifact",["specs/openspec-review-rounds/spec.md","Scenario: The approval came from a retry"],"the retry in round 2 approved, and one commit then changes a file that one requirement names"] |  |  |  |  | scope? deviates-design 0.66 | After a retry approved, the recorded content is that of the retry. A file that the fix commit changed and that a kept MET requirement names then counts as unchanged, so the narrow round keeps a grade from before that change. Today the next pass reads it again. |
| R-10 | 1 | 1 | suggestion | in-change |  | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py",741] |  |  |  |  | severity? blocker 0.60 | The merge reads each run through a secret filter. A `Verify with` command that looks like a secret becomes a marker, so the new refusal of D6 finds no run of it although --runs holds one, and the narrow round can never merge. |
| R-11 | 1 | 1 | suggestion | in-change |  | ["artifact",["specs/openspec-review-rounds/spec.md","Scenario: A wrong base"],"misses a file of `## Reviewed files` that is outside the change directory"] |  |  |  |  |  | The scenario "A wrong base" gives a pass for any recorded file outside the change directory that the base list misses. `openspec/review.json` is in each table and mostly not in that list, so the scenario as written makes each round a pass. Only D2 leaves the file out. |
| R-12 | 1 | 1 | suggestion | in-change |  | ["artifact",["design.md","Reuse"],"The list of requirements, the batches and the prompt lines follow the retry in `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`."] |  |  |  |  | severity? should-fix 0.65 | Reuse omits the retry merge functions that the narrow round varies on purpose. Name them and the parameter, or a parallel copy of the retry branches can grow. |

## Reviewed files

| path | content | patch |
|---|---|---|
| openspec/changes/openspec-review-narrow-round/.openspec.yaml | 5d4fdefeb5fd1197008e471735dc135e87224866 |  |
| openspec/changes/openspec-review-narrow-round/clarify.md | 3168a78f1016a7f5f31cbf0165048c32cf707197 |  |
| openspec/changes/openspec-review-narrow-round/design.md | cc1f7802ef815e193618da69dba2a4b8cd190e9d |  |
| openspec/changes/openspec-review-narrow-round/explore.md | afa310ecd0c1f502b6adac2a140ca2e913806046 |  |
| openspec/changes/openspec-review-narrow-round/proposal.md | 51a95bbbfd6bc90ea3f205e47ac79a207d72bfaf |  |
| openspec/changes/openspec-review-narrow-round/specs/openspec-review-rounds/spec.md | 6209808544ae65d93fdda8e5a8cd4ad15d97a091 |  |
| openspec/changes/openspec-review-narrow-round/specs/openspec-review/spec.md | 10428f61a7dd5f3bead25f91fcdd16558c904c68 |  |
| openspec/changes/openspec-review-narrow-round/tasks.md | sha256:0273d2d4e8b46d5216f27abc4e17c9cea1fbd22d8e6107ebf77f97f7c4e32608 |  |
