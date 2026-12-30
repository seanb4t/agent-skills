---
name: suite-review-untracked-files
mode: short
status: adopted
recall: done
---
# Exploration: suite-review-untracked-files

## Problem

Question: When the worktree holds a file that no lane reads, what must the suite review do?

Why: `plan` lists the changed files with `git diff`, which leaves out an untracked file. The file is in no lane, and the operator can take the report for a clean review (issue #129).

If nothing is done: new code can reach a pull request while the report says nothing about it.

- K1: if a file was left out, no merged report looks complete.
- K2: the check that the worktree did not change between the plan and the merge stays.
- K3: review_lint.py and second_reader.py are not fixed in this change.
- K4: the change works in Claude Code and in Codex, and reads no site value.

## Assumptions

| id | assumption | if false | status | evidence | memory |
|---|---|---|---|---|---|
| A1 | `git add -N` alone does not put a file into the input of the scope and impact lanes | the two agent bodies need no change | tested | a scratch repository: after `git add -N`, `git diff main...HEAD --name-only` is empty and `git diff --merge-base main --name-only` lists the files | none: the change removes the three-dot diff from the two bodies |
| A2 | `codex review --base` reads the worktree diff, so it needs no change | the Codex quality lane misses a file added with `git add -N` | tested | codex-rs/prompts/src/review_request.rs of openai/codex tells the reviewer to run `git diff <merge base sha>` | none: a fact of a third-party tool, cited in design.md |

## Choices

| id | question | answer | decided | hard | notice | shown |
|---|---|---|---|---|---|---|
| C1 | Refuse the plan or include the files? | refuse, name the files and print the `git add -N` command | operator | no | yes | yes |
| C2 | Which diff do the scope and impact lanes read? | the diff of the plan, `git diff --merge-base <base>` | operator | no | yes | yes |
| C3 | How does the operator go on without the files? | the option `--without-untracked`, and the report lists them under Not reviewed | agent | no | yes | yes |
| C4 | Which overall status has a report that left files out? | at least DONE_WITH_CONCERNS | agent | no | yes | yes |
| C5 | Is a nested repository in the printed command? | no, it is named apart, because git records only its commit | agent | no | yes | yes |
| C6 | Is a file that git ignores named? | no, neither by the plan nor by the report | agent | no | yes | yes |
| C7 | What does the second-reader lane say? | with uncommitted changes, its reason says that it reads commits only. second_reader.py stays as it is | agent | no | yes | yes |

## Triggers

| trigger | answer | reason |
|---|---|---|
| stores | yes | the merged JSON report and plan.json get the new key `not_reviewed` |
| adds | no | it uses the git calls and the report shapes that the script has now |
| hard | no | one commit reverts it |
| visible | yes | the operator reads the refusal and the report |
| breaks | yes | a plan that ran with an untracked file now stops |

## Stored names

| id | name | renamed | moved | copied | merged | made again |
|---|---|---|---|---|---|---|
| N1 | `not_reviewed` in plan.json and in the merged report | not supported: a reader of the old name finds nothing, and no reader exists yet | no effect, the key holds paths from the repository root | no effect, a copied report keeps its list | not supported: reports are not joined | a new plan writes a new list |

## Walkthrough

- The operator runs the suite review with a new file `new_code.py` that is not staged.
- The plan stops, names `new_code.py` and prints `git -C <root> --literal-pathspecs add -N -- new_code.py`.
- The operator runs the command and the review again, and each lane reads the file.
- Or the operator passes `--without-untracked`, and the report lists `new_code.py` under Not reviewed.

## Risks

| id | risk | outcome | evidence |
|---|---|---|---|
| R1 | A caller that relied on a plan with untracked scratch files now stops | accepted | the operator chose refuse, and `--without-untracked` gives the old lane input |
| R2 | The printed command fails for a name with a space, a newline or bytes that are not UTF-8 | designed-out | each name is quoted for bash, and the change carries tests that run the command |
| R3 | Scope and impact now read uncommitted edits that are not part of the pull request | accepted | the plan, lint and quality lanes read them today, and the operator chose one diff for all |

## Attack

| check | looked at | found |
|---|---|---|
| premise | C1, C2, A1, suite_review.py | none |
| old-data | earlier reports hold no `not_reviewed` key, and merge reads plan.json of its own run | none |
| evidence | A1 and A2 against their commands, C1 and C2 against the question to the operator | none |
| cells | C1 to C7 | none |
| undecided | Walkthrough, R1 to R3 | none |
| unasked | C7 against issue #129 and the task | none |
| prior-art | no prior art section: adds is no | none |
| contradiction | K1 to K4 against C1 to C7 | none |

## Objections

None.

## Not yet specified

None.
