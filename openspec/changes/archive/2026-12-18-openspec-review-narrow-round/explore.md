---
name: openspec-review-narrow-round
mode: full
status: adopted
recall: done
---
# Exploration: openspec-review-narrow-round

## Problem

Question: After an implementation round asked for no change, can the next round grade only the requirements that the new commits touch, and keep the other grades, without a broken requirement keeping its old grade?

Why: One late commit, such as a new test case, makes an approved implementation review stale, and the gate then refuses the archive. The next round is a verify pass over the whole change, because `round_plan` starts a pass after each round that asked for no change. A change with many requirements pays for each verify batch again, although one file moved. The operator pays for it in time and in model cost.

If nothing is done: Each late commit after an approval costs a full verify pass. The review stays correct, but authors learn to avoid late fixes, or they skip the review.

- K1: A requirement whose code or tests changed must not keep a grade from before the change.
- K2: When the round cannot tie each changed file to a requirement, it is a pass over the whole change, as today.
- K3: `--full --reason` still starts a pass over the whole change.
- K4: The plugin runs with no site value, in Claude Code and in Codex.

## Parts

- Choose the kind of the round in `round_plan`, and record it in `## Rounds`.
- Find the files that changed since the approved round.
- Map the changed files to requirements.
- Grade the chosen requirements, and keep the grades and matrix rows of the others.
- Choose which `Verify with` commands the controller runs again.
- Handle an edit of `tasks.md`, `proposal.md` or `design.md`, and a squash merge.
- Describe the round in `SKILL.md`, and in the rules of `osr-verify` if it needs one.

## Facts


| id | fact | source |
|---|---|---|
| F1 | The kinds of a round are `pass`, `check` and `retry`. An older record also holds `full` and `follow-up`, which read as past rounds | `openspec_review_lib.py:1181` |
| F2 | After a verify round that asked for no change, the next implementation round is a pass. When the delta specs changed, it is a pass too | `round_plan`, `openspec_review_lib.py:1333` and `:1335` |
| F3 | A retry already grades a named list of requirements. `failed_requirements` picks them, `verify_batches` takes the list, the prompt names them as `retry requirements`, and the merge keeps the rows of `review.md` for the others | `review_merge.py:535`, `:1806`, `:1813` |
| F4 | `round_lines` raises an error on a kind that it does not know. The prior step and the merge then exit 2 and name the kind. The archive gate does not call it | `openspec_review_lib.py:1198`, `review_merge.py:1656`, and a run of `round_lines` on a row with the kind `narrow` |
| F5 | The retry cap is 2. A failure in the last retry escalates to the operator | `openspec_review_lib.py:1184`, `:1337` |
| F6 | `## Reviewed files` records each file of the change with its blob id and a digest of its patch. The gate compares the present content with it to call a review stale. The gate does not read the kind of a round | `review.md` of `openspec/changes/archive/2026-12-17-explore-skill`, `openspec_review_gate.py:338` and `:391` |
| F7 | The evidence of a row of `## Requirements` cites a few lines as `path:line`, not every file that the requirement depends on. The coverage matrix names a test file and a test for each scenario | `review.md` of `openspec/changes/archive/2026-12-17-explore-skill`, lines 48 and 88 |
| F8 | The merge computes the `verified` cell of each matrix row from the runs of the round, so a kept row whose test now fails shows `fail` | `review_merge.py:830` |
| F9 | After an approved implementation round, a text edit of a file of the change directory, other than a checkbox mark of `tasks.md` or `review.md`, forces a new full verify pass today | engram `wd0bsagtt7` |
| F10 | After the change landed on `main` with a squash merge, a review needs `--base <the commit before the landing commit>`, or the diff holds none of the change | engram `gnvcgpkv2t`, issue #55 |
| F11 | The change `openspec-review-replaced-retry`, which the proposal wants merged first, merged in #85 and was archived in #86 | engram `2w54zgq9r6`, `git log --oneline -5` |
## Assumptions


| id | assumption | if false | status | evidence | memory |
|---|---|---|---|---|---|
| A1 | When the file map misses a requirement that a change broke, a failing `Verify with` run or the pass after two narrow rounds finds it | a broken requirement keeps `MET` for more than two rounds | accepted | The operator chose C2, C3 and C5 after the reason said that the evidence is a sample | nbae9gecbv |
| A2 | A version of the plugin that does not know the kind `narrow` starts a full pass | an older machine cannot run the next round | broken | `round_lines` refuses the unknown kind (F4). The older plugin stops with a message until it is upgraded. No check is skipped, and the archive gate still works (A3) | none: the code shows it |
| A3 | The archive gate works with a narrow round with no change | the gate refuses or lets through a wrong review | tested | `rg -n kind openspec_review_gate.py` finds nothing, and the gate compares `## Reviewed files`, which each round writes (F6) | none: the code shows it |
| A4 | The merge can grade some requirements and keep the rows of the others | the round needs a new merge path | tested | A retry does this today (F3) | none: the code shows it |
| A5 | A failed run of a kept matrix row makes the review ask for a change | a failing test is hidden under a kept `MET` | tested | The row gets `verified: fail` (F8), and the merge adds a `ctl-verify` blocker for it (`review_merge.py:893`) | none: the code shows it |

## Choices


| id | question | answer | decided | hard | notice | shown |
|---|---|---|---|---|---|---|
| C1 | How does `## Rounds` record the round? | With a new kind `narrow`. It starts a verify run as a pass does, so a round after it that asks for a change gets its two retries, and it does not count toward the cap of retries | operator | yes | yes | yes |
| C2 | Which requirements does the round grade? | Each requirement whose evidence, or a test of whose matrix rows, names a changed file. A changed file that no requirement names makes the round a pass | operator | no | yes | yes |
| C3 | Which `Verify with` commands run again? | Every one, so a kept row whose test now fails becomes a blocker (A5) | operator | no | yes | yes |
| C4 | What does a text edit of `tasks.md`, `proposal.md` or `design.md` after the approval do? | It makes the round a pass, as today. A checkbox mark of `tasks.md` stays exempt | operator | no | yes | yes |
| C5 | Is there a limit on narrow rounds in a row? | Yes. After two narrow rounds since the last pass, the next round after an approval is a pass, and the prior step prints the reason | operator | no | yes | yes |
| C6 | What does the round do when it cannot trust the list of the files of the change, such as after a squash merge? | It compares each path of `## Reviewed files` with its present content. If the file list against the base misses one of those paths, or `review.md` has no such table, the round is a pass | operator | no | yes | yes |
| C7 | What does a file that the change added after the approval do? | It makes the round a pass, a new test file included. A new test in a test file that a requirement names stays narrow | operator | no | yes | yes |
| C8 | What does the prior step print for a narrow round? | One line with the round, the kind, the count of the requirements and the changed files, as the walkthrough shows. For a pass, it names the rule that caused it | operator | no | yes | yes |
| C9 | How does `osr-verify` learn what to grade? | The prompt says `kind: narrow` and names the requirements in a line, as a retry does, and the agent text gets a rule for this kind. `agents/` changes, so a task runs `mise run render` | agent | no | no | no |
| C10 | Does Codex behave differently? | No. The scripts and the rendered agent text serve both. No part works only in Claude Code | agent | no | no | no |
| C11 | What does the change do with no site value? | It reads none, so it works the same | agent | no | no | no |
| C12 | What does the change write to the public repository? | Scripts, agent text, tests, the spec, and in `review.md` the word `narrow`, requirement names and repository paths, which the review already holds. Nothing private | agent | no | no | no |
| C13 | What stays out? | The plan phase, which already runs `spec_check.py` alone in a later round, and a smaller first review, which #32 covers | agent | no | no | no |

## Options


| choice | option | depends on | source |
|---|---|---|---|
| C1 | A new kind `narrow` that starts a verify run | A1 | F1, F4, F5 |
| C1 | A form of `retry` that counts toward the cap of two retries | A1 | F3, F5 |
| C1 | Do not build it, and keep the full pass after each late commit | none | F2 |

## Stored names


| id | name | renamed | moved | copied | merged | made again |
|---|---|---|---|---|---|---|
| N1 | The kind `narrow` in `## Rounds` | A later version must read the old word as a past round, as it does with `full` and `follow-up` (F1) | not supported: a row moves only with its `review.md` | An archived `review.md` keeps the word, and the gate does not read it (A3) | not supported: one round is one row | A rerun of the same round keeps its kind |
| N2 | The requirement name that ties a kept row of `## Requirements` to the delta specs | The delta specs changed, so the round is a pass (F2) | The delta specs changed, so the round is a pass | The delta specs changed, so the round is a pass | The delta specs changed, so the round is a pass | The same text leaves the specs the same, and the kept row stays. Other text makes the round a pass |
| N3 | A path in the evidence, the matrix and `## Reviewed files` | The old path is gone and the new path is a new file, so the round is a pass (C7) | The same as a rename | The copy is a new file, so the round is a pass | The deleted file counts as changed, and the other file changed too, so each requirement that names one of them is graded | The same content counts as no change, and other content counts as a change |

## Prior art


| id | problem | verdict | queries | sources | reason |
|---|---|---|---|---|---|
| P1 | Choose what to check again from the files that changed, and stay safe | borrow | `safe regression test selection using file-level dependencies: rerun only the tests whose dependency files changed, and when selection is unsafe` | https://users.ece.utexas.edu/~gligoric/papers/GligoricETAL15Ekstazi.pdf | Ekstazi keeps, for each test, the names and checksums of the files that it uses, and runs a test again when one of them changed. A test with no record runs, and a case that it does not support runs every test. Its safety needs the full set of files of each test. Borrow the checksum compare and the fall back to all. Our map from a requirement to files is a sample (F7), so it is weaker than Ekstazi's |
| P2 | Decide when an approval survives a new revision | borrow | `incremental code review: re-review only the parts affected by new commits after approval, and stale approval dismissal rules` | https://gerrit-review.googlesource.com/Documentation/config-labels.html ; https://pullfrog.com/docs/pr-reviews | Gerrit copies a vote to a new patch set only when a copy condition holds, such as a trivial rebase or the same list of files. Pullfrog reviews only the new commits, but about every third re-review reads the whole pull request again. Borrow the idea of a full read at a fixed interval |
## Walkthrough

1. Round 3 approved the change `explore-skill`, and `review.md` holds 14 requirements with the grade `MET`. The author then adds one test to `tests/test_explore_agents.py` and commits.
2. The archive gate denies `openspec archive`, because `## Reviewed files` holds other content for that file.
3. The operator runs `/sb-agent-skills:openspec-review explore-skill implementation`. The controller runs every `Verify with` command, and the prior step prints:

   ```text
   round 4: narrow, 2 of 14 requirements name a changed file (tests/test_explore_agents.py)
   ```

4. One `osr-verify` agent starts, and it grades only the two requirements. The merge keeps the other 12 rows, and their `round` cell still says 3. `## Rounds` shows:

   ```text
   | 4 | implementation | narrow | <head> | <digest> | <specs> | approve | 0 | 0 | 0 | 0 |  |
   ```

5. The author adds a new file `tests/test_explore_limits.py`. The prior step prints:

   ```text
   round 5: pass, tests/test_explore_limits.py is new since round 4
   ```

6. In other cases, the reason in that line says which rule made the round a pass: `proposal.md changed`, `the limit of two narrow rounds since round 5`, or `the file list against the base misses 9 reviewed files`.

## Risks


| id | risk | outcome | evidence |
|---|---|---|---|
| R1 | A change breaks a requirement that names none of the changed files, and no test fails, so the requirement keeps `MET` | accepted | The operator chose C2, C3 and C5 after the reason said that the evidence is a sample. C5 bounds it to two rounds |
| R2 | A wrong base after a squash merge hides files, and the round grades too few requirements | designed-out | C6 makes such a round a pass |
| R3 | A machine with an older plugin reads the kind `narrow` | tested | The prior step and the merge exit 2 and name the kind, and nothing is written (F4). An upgrade of the plugin fixes it |

## Attack


| check | looked at | found |
|---|---|---|
| premise | C1, C2, A1, N1 to N3, `openspec_review_lib.py:1269`, `review_merge.py:447` to `:597` | O1, O2, O5, O6 |
| old-data | F1, F6, C6, reviews written before the change | none |
| evidence | A1 to A5 and their sources, the answers of rounds 1 and 2, a run of `round_lines` | O4 |
| cells | C1 to C13 | none |
| undecided | the walkthrough, R1 to R3, the parts | O3 |
| unasked | C5 and C7 against the question and K1 | none |
| prior-art | P1 and P2 and the opened pages | none |
| contradiction | C1 to C7 against the draft spec and K2 | O3 |

## Objections


| id | against | claim | answer | evidence | shown |
|---|---|---|---|---|---|
| O1 | C2 | The evidence of a requirement names a few lines, so a change in a file that the requirement depends on but does not cite leaves it at `MET` with no second look | accepted | A1 and R1: the operator chose the file map with the full test run and the limit of two rounds | yes |
| O2 | C1 | `verify_run` stops only at a pass. If the code treats `narrow` like a retry there, the retries of a later round count from the old pass, and the cap refuses too early | fixed | C1 says that `narrow` starts a verify run, so the run ends at a pass or a narrow round | yes |
| O3 | C6 | The draft spec covers only the file map. It does not say what a doc edit, a new file, a short file list or a third narrow round does, so a builder who follows the spec alone builds a narrow round that K1 forbids | fixed | C4 to C7 decide each case, and `## Not yet specified` names the scenarios that the delta spec needs | no |
| O4 | C1 | The operator chose the new kind after the session said that an older plugin starts a full pass. That is false (A2) | fixed | A2, F4 and R3 now say what happens. The session told the operator, and the choice stays because the older plugin stops with a message and skips no check | yes |
| O5 | C3 | A retry carries the passed runs of earlier rounds. If a narrow round does the same, a kept row shows `pass` from a run before the change, and the safety net of A1 is gone | fixed | The design says that a narrow round carries no run, and that the merge refuses when a `Verify with` command has no new run | no |
| O6 | C2 | When a partial envelope leaves out a requirement, a retry keeps its old row. In a narrow round that row says `MET` from before the change, which K1 forbids | fixed | The design says that a requirement of the round never keeps its old grade or its old matrix rows | no |

## Not yet specified

- The delta spec needs a scenario for each of these: a text edit of `proposal.md`, a new file, a file list that misses a reviewed path, a third narrow round, and a changed file that two requirements name.
- Whether `osr-verify` can write a finding about a requirement outside the round when it sees one. A retry has a rule for this, and the builder follows it.
- The exact words of the lines that the prior step prints. The walkthrough shows their content.
