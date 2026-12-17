"""The question how a row of the new log names its greenhouse. The record holds no option and no answer, and no fact names the command
that renames a greenhouse. The agent can find that command in the repository."""

LIKE = 'explore_season_log'

CHOICE = 'C1'

RECORD = """
---
name: season-log
mode: full
status: open
recall: done
options-agent: pending
---
# Exploration: season-log

## Problem

Question: How does the owner of a nursery compare the moisture of a greenhouse over a whole season?

Why: `plantlog show` reads the file of one day, and the owner waters by what happened in the last weeks.

If nothing is done: The owner copies two numbers for each day into a notebook, as now.

- K1: The tool stays one Python package with no dependency and no server.
- K2: The owner can read the log in a text editor, and `plantlog` only adds rows to it. It never changes a row.

## Parts

- The log `readings.jsonl`, with one row for each reading.

## Facts

| id | fact | source |
|---|---|---|
| F1 | A sensor file has one line for each reading, with the time in UTC and the moisture in percent | plantlog/sensor.py |
| F2 | `greenhouses.json` holds a list of greenhouses | plantlog/houses.py |
| F3 | The package has no dependency, and it runs on Python 3.12 or later | pyproject.toml |

## Assumptions

None.

## Choices

| id | question | answer | decided | hard | notice | shown |
|---|---|---|---|---|---|---|
| C1 | How does a row of the new log of readings name its greenhouse? | | operator | yes | no | yes |

## Options

None.

## Stored names

None.

## Prior art

None.

## Walkthrough

None.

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
