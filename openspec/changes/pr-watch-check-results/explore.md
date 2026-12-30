---
name: pr-watch-check-results
mode: short
status: adopted
recall: done
---
# Exploration: pr-watch-check-results

## Problem

Question: What does pr-watch print about the checks of a pull request, so that the operator never has to look them up?

Why: A passed head prints nothing (issue 88), a check that fails after the merge is lost (issue 122), and a cancelled run prints as a failure (issue 124).

If nothing is done: The session runs its own gh polling loop, reports broken CI that is not broken, and misses a broken default branch.

- K1: The merged line is neither changed nor delayed, because a skill outside this repository starts from it.
- K2: The exit statuses stay as they are.
- K3: checks-passed never prints when a check failed, is pending or could not be read.
- K4: Claude Code and Codex get the same lines, also through --queue-thread.
- K5: No check name reaches a printed line.
- K6: The change pr-watch-journal is not implemented or edited here.

## Assumptions

| id | assumption | if false | status | evidence | memory |
|---|---|---|---|---|---|
| A1 | The check list of GitHub keeps a cancelled run beside a later run of the same check | The supersede rule is never used, and does no harm | tested | Issue 124 reports check-failed for two cancelled runs while a later run of the check passed | none: the design holds it |
| A2 | A check that registers more than one poll after all others passed is rare | checks-passed prints and a later check still runs or fails; a failure still prints check-failed | accepted | The operator chose the two-poll rule, whose option named this limit | none: no choice that depends on it is hard to undo |
| A3 | gh still works after the working directory of the watch is removed by the work after a merge | The watch cannot follow checks after a merge and reports gh errors | tested | gh pr view and gh api with a repository argument ran in a removed directory | none: the design holds it |

## Choices

| id | question | answer | decided | hard | notice | shown |
|---|---|---|---|---|---|---|
| C1 | What prints for a cancelled run with no later passing run | check-cancelled with its id, once no check is pending | operator | no | yes | yes |
| C2 | Does a later passing run replace a failed run of the same name | No. A failed run in the list blocks checks-passed | operator | no | yes | yes |
| C3 | When does checks-passed print | After two successful polls in a row agree on head and checks | operator | no | yes | yes |
| C4 | What prints when the checks pending at a merge all pass | checks-passed with the head | operator | no | yes | yes |
| C5 | How often does checks-passed print, and with no checks | Once per head in one watch, and never without a check | agent | no | yes | yes |
| C6 | What does a merge with pending checks do | Print merged, follow only the checks, and print checks-unfinished with their ids at the deadline. Exit 0, or 2 on repeated gh errors | agent | no | yes | yes |
| C7 | What does a merge with no pending check do | Exit at once, as today | agent | no | yes | yes |
| C8 | Which run replaces a cancelled run | A run of the same workflow and check name that started no earlier and ended in SUCCESS or NEUTRAL | agent | no | yes | yes |
| C9 | What does a check state that the watch does not know do | It blocks checks-passed and prints no line | agent | no | yes | yes |

## Triggers

| trigger | answer | reason |
|---|---|---|
| stores | no | The watch writes no file; each line is printed or queued and then forgotten |
| adds | no | No dependency, component or new pattern; the script gains lines in its poll loop |
| hard | no | Each choice is a rule in one script and can change in a later release |
| visible | yes | |
| breaks | yes | |

## Walkthrough

- The operator says watch the PR, and the session starts pr_watch.py with a deadline of 25 minutes.
- A workflow with a concurrency group cancels an older run. No check-failed line prints for it.
- All checks end. A later run of the cancelled check passed. After a second poll that agrees, checks-passed with the head sha prints, and the session reads the merge state and reports it.
- In another watch auto-merge lands while the lint job still runs. merged prints at once, and the session starts the work after a merge.
- The lint job fails three minutes later. check-failed with its job URL prints, and the session reads the log and reports that the default branch may be broken. The watch then exits 0.
- In a third watch the job still runs at the deadline. checks-unfinished with its job URL prints, and the watch exits 0.

## Risks

| id | risk | outcome | evidence |
|---|---|---|---|
| R1 | A real cancel by a person no longer prints check-failed | designed-out | C1 prints check-cancelled when no later run passed |
| R2 | The watch now lives on after merged, and a session can start a second watch or the work after a merge twice | designed-out | The skill text says that the loop arms no new watch after merged and that a second merged line starts no second run |
| R3 | A re-armed watch prints checks-passed again for the same head | accepted | C5 is per watch; the change pr-watch-journal owns memory across watches |

## Attack

| check | looked at | found |
|---|---|---|
| premise | A1, A2, A3, C1 to C9; nothing is stored | none |
| old-data | The script keeps no data between runs | none |
| evidence | A1 against issue 124, A2 and C1 to C4 against the answers of the operator, A3 against the command | none |
| cells | C1 to C9 are rules of one script, and the printed ones have notice yes | none |
| undecided | Walkthrough and R1 to R3 against C1 to C9 | none |
| unasked | C4 and C9 against the question; C4 was asked and C9 guards K3 | none |
| prior-art | No row, the trigger adds is no | none |
| contradiction | C2 against C8: a later pass replaces a cancelled run and not a failed one, because a cancel is no failure | none |

## Objections

None.

## Not yet specified

None.
