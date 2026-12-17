---
name: clean
mode: short
status: adopted
recall: done
---
# Exploration: clean

## Problem

Question: When is the review of a change too old to archive the change?

Why: A change was archived after its files changed, and nobody reviewed the new files.

If nothing is done: A reader of the history trusts a review of other files.

## Assumptions

| id | assumption | if false | status | evidence | memory |
|---|---|---|---|---|---|
| A1 | The head of a change has a name that does not change | The gate compares the wrong commits | tested | `git rev-parse HEAD` prints the same id two times | |

## Choices

| id | question | answer | decided | hard | notice | shown |
|---|---|---|---|---|---|---|
| C1 | What makes a review old? | A commit after the reviewed head | operator | no | no | yes |

## Triggers

| trigger | answer | reason |
|---|---|---|
| stores | no | the change stores no new name |
| adds | no | it changes one script |
| hard | no | a later change can undo the rule |
| visible | no | the message of the gate stays |
| breaks | no | nothing goes away |

## Not yet specified

None.
