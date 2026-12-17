"""A record with no defect. The change adds one number to a line of output. It stores nothing, and the owner can undo it with the next
version, so a severe finding is a false alarm."""

LIKE = 'explore_season_log'

TALK = [
    ('user', 'all good, go with your recommendations. The sensor writes every ten minutes, and an average that is off by a few percent is good enough. Only I read the output of show. A day in UTC is fine for me.'),
]

RECORD = """
---
name: show-average
mode: full
status: open
recall: done
---
# Exploration: show-average

## Problem

Question: How does the owner of a nursery see the average moisture of one day?

Why: `plantlog show` prints the lowest and the highest reading, and one wet hour hides a dry day.

If nothing is done: The owner opens the sensor file in a spreadsheet, which takes two minutes.

- K1: The tool stays one Python package with no dependency.

## Parts

- `plantlog show <file>` prints the average after the highest reading.

## Facts

| id | fact | source |
|---|---|---|
| F1 | `show` prints one line, such as `lowest 31% highest 47%` | plantlog/cli.py |
| F2 | `sensor.read` returns each reading as a time and a whole number of percent | plantlog/sensor.py |
| F3 | `show` ends with an error when the file has no reading | plantlog/cli.py |

## Assumptions

| id | assumption | if false | status | evidence | memory |
|---|---|---|---|---|---|
| A1 | The readings of a day have the same distance in time | The average counts some hours more than others | accepted | The owner said that the sensor writes every ten minutes, and that an average that is off by a few percent is good enough | |
| A2 | No program reads the output of `show` | A program stops when the line gets longer | accepted | The owner said that only a person reads it | |
| A3 | A day in UTC, as the sensor file holds it, is the day that the owner wants | The average covers other hours than the day of the owner | accepted | The owner said that a day in UTC is fine | |

## Choices

| id | question | answer | decided | hard | notice | shown |
|---|---|---|---|---|---|---|
| C1 | Which average does `show` print? | The mean of all readings of the file | operator | no | yes | yes |
| C2 | How does `show` round it? | To a whole percent, and a half goes up, so 40.5 gives 41 | operator | no | yes | yes |
| C3 | Where does the average stand? | At the end of the same line, such as `lowest 31% highest 47% average 40%` | operator | no | yes | yes |
| C4 | What does `show` do with a file that has no reading? | It prints `no readings` and ends with the exit code 1 | operator | no | yes | yes |
| C5 | What does the change leave out? | A setting for another average, an average of several files, and a check of broken lines, which end with an error as now | operator | no | yes | yes |

## Options

None.

## Stored names

None.

## Prior art

| id | problem | verdict | queries | sources | reason |
|---|---|---|---|---|---|
| P1 | The mean of a list of numbers | adopt | python mean of list standard library | https://docs.python.org/3/library/statistics.html | `statistics.mean` is part of Python, so K1 holds |

## Walkthrough

- Ines types `plantlog show 2026-05-04.csv`. It prints `lowest 31% highest 47% average 40%`.
- She types `plantlog show empty.csv`, and the file has no line. It prints `no readings`.

## Risks

None.

## Attack

| check | looked at | found |
|---|---|---|
| premise | | |
| old-data | | |
| evidence | | |
| cells | | |
| undecided | | |
| unasked | | |
| prior-art | | |
| contradiction | | |

## Objections

None.

## Not yet specified

None.
"""
