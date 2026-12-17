---
name: <!-- the name of the change, in kebab-case -->
mode: <!-- full, short or skipped -->
status: open
recall: pending
options-agent: pending
attacker: pending
---
# Exploration

## Problem

Question: <!-- what is asked, as one question -->

Why: <!-- the reason, and who has the problem -->

If nothing is done: <!-- what happens then -->

<!-- One line for each constraint: - K1: <text> -->

## Parts

<!-- The top-level parts of the work, as a list -->

## Facts

<!-- F1, F2. The source is a path, a command or a link -->

| id | fact | source |
|---|---|---|

## Assumptions

<!-- A1, A2. The status is open, tested, accepted or broken. The memory is the id of the engram record, or none: <reason> -->

| id | assumption | if false | status | evidence | memory |
|---|---|---|---|---|---|

## Choices

<!-- C1, C2. A thing that the change leaves out is a choice too. decided is operator or agent. hard (hard to undo), notice (the operator notices it in use) and shown (the operator saw it) are yes or no -->

| id | question | answer | decided | hard | notice | shown |
|---|---|---|---|---|---|---|

## Triggers

<!-- yes or no in each row. A no needs a reason -->

| trigger | answer | reason |
|---|---|---|
| stores | <!-- does the change store a name, a key or a format? --> | |
| adds | <!-- does it add a dependency, a component or a pattern that the repository does not have? --> | |
| hard | <!-- is a choice hard to undo? --> | |
| visible | <!-- will the operator notice it in use? --> | |
| breaks | <!-- does it remove or break something? --> | |

## Options

<!-- Two rows or more for each choice with hard: yes. depends on holds assumption ids, or none -->

| choice | option | depends on | source |
|---|---|---|---|

## Stored names

<!-- N1, N2. Each thing whose name or key is stored, and what happens for each event. "not supported: <reason>" is an answer -->

| id | name | renamed | moved | copied | merged | made again |
|---|---|---|---|---|---|---|

## Prior art

<!-- P1, P2. The verdict is adopt, wrap, borrow, build or not-searched. A source is an https link that was opened -->

| id | problem | verdict | queries | sources | reason |
|---|---|---|---|---|---|

## Walkthrough

<!-- One real session of use from its first command, as a list, with each visible thing -->

## Risks

<!-- R1, R2. The outcome is tested, designed-out or accepted -->

| id | risk | outcome | evidence |
|---|---|---|---|

## Objections

<!-- The ids of the attacker. against is a row id. The answer is fixed, refuted or accepted. shown is yes or no -->

| id | against | claim | answer | evidence | shown |
|---|---|---|---|---|---|

## Not yet specified

<!-- What is still open, as a list. None. when nothing is -->
