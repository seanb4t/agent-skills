---
verdict: approve
phase: plan
reviewed_at: 2026-12-18T16:26:12+00:00
head: 74c655d637a138e06f05e26fc627096b82c8ebf6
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
| A smaller round can grade only the requirements whose covering files changed. | goal | A round after an approval grades what changed; A round that cannot be narrow is a pass; A narrow round keeps no old result of what it grades |
| After an approval, a round of the new kind `narrow` grades only the requirements that the changed files touch. It keeps the grades and the matrix rows of the others. | what-changes | A round after an approval grades what changed; A narrow round keeps no old result of what it grades; A narrow round starts a count of retries; A rerun of a narrow round grades the same requirements; An ungraded requirement adds one row |
| The prior step finds these requirements from the evidence of `## Requirements` and from the coverage matrix. | what-changes | A round after an approval grades what changed |
| Each `Verify with` command and each test of the matrix runs again in a narrow round, so a kept grade never rests on an old test run. | what-changes | A narrow round rests on new test runs |
| If the prior step cannot tie the changed files to requirements, the round is a pass over the whole change, as today. The same holds after a text edit of a file of the change directory, for a new file, for a file list that misses a reviewed file, and after two narrow rounds since the last pass. | what-changes | A round that cannot be narrow is a pass; Two narrow rounds lead to a pass |
| `--full --reason` still starts a pass over the whole change. | what-changes | none |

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
| 1 | plan | pass | 92f0cf3c92592a9122979eade500547e01cb73ad | 162148285a161f180223f183730243d7365cabcdf98ac89a766852a64c83a936 | c564b789bb6f | changes-requested | 12 | 0 | 0 | 0 |  |
| 2 | plan | check | 77ecd68c29dbc004baea81c3a5e298ff99185a0e | 54cf76d68ef9feefc8347724a3961680fe8ba16afd2325c3ca34a5bb229a5aa4 | ad9593929c6c | approve | 0 | 0 | 0 | 0 |  |
| 3 | plan | check | 74c655d637a138e06f05e26fc627096b82c8ebf6 | 329ea02b001e8c03c846656b3d34386f3a0a81643c43c32f8c835b77f2bbb596 | 1313a24ab45c | approve | 0 | 0 | 0 | 0 |  |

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
| R-1 | 1 | 1 | blocker | in-change | unmet-requirement | ["artifact",["proposal.md","What Changes"],"`--full --reason` still starts a pass over the whole change."] | fixed | 77ecd68c29dbc004baea81c3a5e298ff99185a0e | 1 |  |  | No requirement, scenario or read check carries the item that --full --reason still starts a pass after an approval, and the new requirement states narrow for that case with no exception. |
| R-2 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D3: The rules run in one order, and each one gives a reason"],"No requirement names a changed file."] | fixed | 77ecd68c29dbc004baea81c3a5e298ff99185a0e | 1 |  |  | No scenario has two changed files of which a requirement names only one. Rule 8 of D3 can be read as "no changed file is named", and that reading gives a narrow round here, against I3. |
| R-3 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["specs/openspec-review-rounds/spec.md","Scenario: A third late commit"],"round 1 is a pass, rounds 2 and 3 are narrow, each one approved"] | fixed | 77ecd68c29dbc004baea81c3a5e298ff99185a0e | 1 |  |  | No scenario proves that a second narrow round is allowed. The three scenarios of the limit start with two narrow rounds or with none since the pass, so a limit of one passes each test. |
| R-4 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D4: What a narrow round grades"],"The last rule repeats until it adds nothing."] | fixed | 77ecd68c29dbc004baea81c3a5e298ff99185a0e | 1 |  |  | D4 repeats the shared-name rule until it adds nothing, but the one scenario needs a single step. A single-step build passes it, and then a requirement outside the round shares a scenario name with one inside it. |
| R-5 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D4: What a narrow round grades"],"So `a/b.py` does not match in `x/a/b.py`."] | fixed | 77ecd68c29dbc004baea81c3a5e298ff99185a0e | 1 |  |  | D4 sets a whole-path match, and no scenario or task tests a near miss. D4 says that a chance match only adds a requirement, but it also defeats rule 8: an unnamed `a/b.py` beside a named `x/a/b.py` gives a narrow round and not a pass. |
| R-6 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py",1312] | fixed | 77ecd68c29dbc004baea81c3a5e298ff99185a0e | 1 |  |  | round_plan lists the kinds that refuse a rerun at the same head after a row was triaged fixed. Neither the design nor a task adds narrow there, so a failed narrow round with a fix that is not committed runs again as a rerun, where a pass or a retry says to commit first. |
| R-7 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["tasks.md","3. The agent and the skill"],"Add tests of the prompt lines, with one batch and with two, to `NarrowTests`."] | fixed | 77ecd68c29dbc004baea81c3a5e298ff99185a0e | 1 |  |  | Task 3.1 adds the tests of the prompt lines to NarrowTests, but its Verify command runs tests/test_suite_agents.py only, so the task passes with those tests red. It also asks for no test that `changed files:` is absent in a rerun. |
| R-8 | 1 | 1 | suggestion | in-change |  | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py",920] | fixed | 77ecd68c29dbc004baea81c3a5e298ff99185a0e | 1 |  |  | With openspec/ in a subdirectory of the git repository, `## Reviewed files` holds paths from the git top, while evidence holds paths from the repository root of the review. The whole-path match then never holds, so each round after an approval is a pass. |
| R-9 | 1 | 1 | suggestion | in-change |  | ["artifact",["specs/openspec-review-rounds/spec.md","Scenario: The approval came from a retry"],"the retry in round 2 approved, and one commit then changes a file that one requirement names"] | fixed | 77ecd68c29dbc004baea81c3a5e298ff99185a0e | 1 |  | scope? deviates-design 0.66 | After a retry approved, the recorded content is that of the retry. A file that the fix commit changed and that a kept MET requirement names then counts as unchanged, so the narrow round keeps a grade from before that change. Today the next pass reads it again. |
| R-10 | 1 | 1 | suggestion | in-change |  | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py",741] | fixed | 77ecd68c29dbc004baea81c3a5e298ff99185a0e | 1 |  | severity? blocker 0.60 | The merge reads each run through a secret filter. A `Verify with` command that looks like a secret becomes a marker, so the new refusal of D6 finds no run of it although --runs holds one, and the narrow round can never merge. |
| R-11 | 1 | 1 | suggestion | in-change |  | ["artifact",["specs/openspec-review-rounds/spec.md","Scenario: A wrong base"],"misses a file of `## Reviewed files` that is outside the change directory"] | fixed | 77ecd68c29dbc004baea81c3a5e298ff99185a0e | 1 |  |  | The scenario "A wrong base" gives a pass for any recorded file outside the change directory that the base list misses. `openspec/review.json` is in each table and mostly not in that list, so the scenario as written makes each round a pass. Only D2 leaves the file out. |
| R-12 | 1 | 1 | suggestion | in-change |  | ["artifact",["design.md","Reuse"],"The list of requirements, the batches and the prompt lines follow the retry in `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`."] | fixed | 77ecd68c29dbc004baea81c3a5e298ff99185a0e | 1 |  | severity? should-fix 0.65 | Reuse omits the retry merge functions that the narrow round varies on purpose. Name them and the parameter, or a parallel copy of the retry branches can grow. |

## Reviewed files

| path | content | patch |
|---|---|---|
| openspec/changes/openspec-review-narrow-round/.openspec.yaml | 5d4fdefeb5fd1197008e471735dc135e87224866 |  |
| openspec/changes/openspec-review-narrow-round/clarify.md | 3168a78f1016a7f5f31cbf0165048c32cf707197 |  |
| openspec/changes/openspec-review-narrow-round/design.md | a4cea4f4cdbe256e2179057fb09de6d0c37fe3c6 |  |
| openspec/changes/openspec-review-narrow-round/explore.md | afa310ecd0c1f502b6adac2a140ca2e913806046 |  |
| openspec/changes/openspec-review-narrow-round/proposal.md | 712ae2c0ca2eb16ef2643b2d5681624eb396b58d |  |
| openspec/changes/openspec-review-narrow-round/specs/openspec-review-rounds/spec.md | 0492aeed107777fd025692d65bf231270e3d2610 |  |
| openspec/changes/openspec-review-narrow-round/specs/openspec-review/spec.md | 10428f61a7dd5f3bead25f91fcdd16558c904c68 |  |
| openspec/changes/openspec-review-narrow-round/tasks.md | sha256:56c3343a61213d4df1f943949e95c74022947a5bf546e4b2eb88d7495e1ab422 |  |
