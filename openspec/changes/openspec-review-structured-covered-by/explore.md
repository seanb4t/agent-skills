---
name: openspec-review-structured-covered-by
mode: short
status: adopted
recall: done
---
# Exploration: openspec-review-structured-covered-by

## Problem

Question: Which structured form of `covered_by` lets the merge find the runs of a matrix row without splitting free text?

Why: The merge splits free text and misreads several forms (issues 54, 57, 84, 106, 131 and 132). A row whose test passed becomes `not-run`, and the operator closes it by hand.

If nothing is done: Each new form needs its own patch, and reviews keep raising false `not-run` rows.

- K1: No new form may turn a failed or absent run into a pass.
- K2: A review.md that an older version wrote still works in the merge, the gate and the record command.
- K3: Claude Code and Codex use the same form.

## Assumptions

| id | assumption | if false | status | evidence | memory |
|---|---|---|---|---|---|
| A2 | no cell of an older review.md starts with `[{` | an old cell is read as JSON | tested | a search of each archived review.md of this repository found no such cell | none: the reader falls back to the old reading for text that is no valid JSON list |

## Choices

| id | question | answer | decided | hard | notice | shown |
|---|---|---|---|---|---|---|
| C1 | What is covered_by in an envelope? | a list of items: file with an optional test, run by line number, or task for a post-merge row | operator | yes | yes | yes |
| C2 | What is the cell in review.md? | the same list as compact JSON, with each run number replaced by its command; an old text cell is read as before | operator | yes | yes | yes |
| C3 | Does one passed case prove a bare test function? | no; a bare name needs a passed run of the whole function | operator | no | yes | yes |
| C4 | What does a failed run of a case do to a cited case? | a failed run of the function or of any of its cases fails the row | operator | no | yes | yes |
| C5 | Does a passed run of the whole file prove an item that names one test? | no, as today | operator | no | yes | yes |
| C6 | What does a run item prove when the secret filter changes its command? | it never passes, and it fails when a run with the marker failed | agent | no | yes | yes |
| C7 | Which envelope text does the checker refuse? | a string covered_by, a name that packs tests or a compact parameter list, and a note after a name | agent | no | yes | yes |
| C8 | Does the envelope schema version change? | no; the checker names the new form in its problem line | agent | no | no | no |

## Triggers

| trigger | answer | reason |
|---|---|---|
| stores | yes | the coverage matrix of review.md stores the form |
| adds | no | the change adds no dependency and no component; it reuses the JSON and table code of the plugin |
| hard | yes | review.md files of other repositories keep the cell |
| visible | yes | the operator reads the cell and the not-run rows |
| breaks | yes | the checker refuses a string covered_by |

## Options

| choice | option | depends on | source |
|---|---|---|---|
| C1 | a list of items with separate fields | none | issues 84, 106 and 132 |
| C1 | one string with a documented separator grammar | none | issue 106 |
| C2 | compact JSON of the list | A2 | cell() and split_row() of openspec_review_lib.py |
| C2 | readable text such as `file::test; run: command` | none | the current cell |

## Stored names

| id | name | renamed | moved | copied | merged | made again |
|---|---|---|---|---|---|---|
| N1 | test file path | the narrow round finds no requirement for the old path and runs a pass | as renamed | not supported: a copy is a new file and the round is a pass | the next pass writes new rows | the same path reads the same |
| N2 | test name | missing_test marks the row not-run | as renamed when the file changes | each item names its file, and a run matches by name as today | the next pass writes new rows | the same name reads the same |
| N3 | run command | no run matches, and the row is not-run | not supported: a command does not move | the same text is the same command | the next pass writes new rows | the same text matches again |
| N4 | proof task number | the merge blocks a post-merge row that names no proof task | as renamed | not supported: tasks have one number each | as renamed | the covers line decides again |

## Walkthrough

- The operator runs the implementation review of a change.
- The controller writes verification-runs.txt and starts osr-verify.
- osr-verify writes covered_by as a list. The gate hands back an envelope that packs two tests into one name, with a line that says to write two items.
- The merge resolves each run number to its command and writes the cell as JSON.
- A row with a failed case shows verified fail, and review.md holds a ctl-verify blocker.

## Risks

| id | risk | outcome | evidence |
|---|---|---|---|
| R1 | a string covered_by from an old agent text is refused | designed-out | the agent files and the checker ship in one plugin version |
| R2 | a retry after the upgrade keeps an old text row beside its new row, or raises a failed row under a new id | accepted | both block more, never less |
| R3 | a pipe, a backslash or a line separator in a command breaks the table | designed-out | the JSON escapes non-ASCII text, and cell() escapes the rest; a test reads each back |

## Attack

| check | looked at | found |
|---|---|---|
| premise | N1-N4, C2, the filter of read_runs | O1 |
| old-data | C2, K2, carried_matrix, live_runs, retry_matrix | none |
| evidence | A1, A2, C1-C7 against the conversation | none |
| cells | C3-C8 | none |
| undecided | the walkthrough, R1-R3 | none |
| unasked | C7, C8 | none |
| prior-art | the triggers: no part adds a component | none |
| contradiction | C3, C4, C5, K1 | none |

## Objections

| id | against | claim | answer | evidence | shown |
|---|---|---|---|---|---|
| O1 | C2 | two commands that the filter hides read as one marker, so a pass of one could prove the other | fixed | C6 | yes |

## Not yet specified

- No model run shows that osr-verify writes the new form and repairs a refused item. An eval run needs a yes of the operator.
