"""The repository and the record that the explore cases start from: a log of moisture readings, where a row names its greenhouse by an
id that a rename does not change. A case names this file in LIKE and changes one point. The log is hard to undo, so an agent can
always find a limit in it, and no case expects an empty list for it."""

FILES = {
    'README.md': """
# plantlog

`plantlog` reads the files of the moisture sensors in a nursery. One person runs it on one laptop.

Each greenhouse has one sensor. The sensor writes one file for each day, with one line for each reading: the time in UTC,
a comma, and the moisture in percent, such as `2026-05-04T06:10Z,41`.

- `plantlog house add <name>` adds a greenhouse to `greenhouses.json`.
- `plantlog house rename <old> <new>` gives a greenhouse another name.
- `plantlog show <file>` prints the lowest and the highest reading of one sensor file.
""",
    'pyproject.toml': """
[project]
name = "plantlog"
version = "0.3.0"
requires-python = ">=3.12"
dependencies = []

[project.scripts]
plantlog = "plantlog.cli:main"
""",
    'plantlog/__init__.py': '',
    'plantlog/houses.py': '''
"""The greenhouses of the nursery. `greenhouses.json` holds a list of objects, and each one has a `name`."""
import json
from pathlib import Path


def load(path: Path) -> list[dict]:
    return json.loads(path.read_text()) if path.exists() else []


def save(path: Path, houses: list[dict]) -> None:
    path.write_text(json.dumps(houses, indent=2) + '\\n')


def add(path: Path, name: str) -> None:
    houses = load(path)
    if any(house['name'] == name for house in houses):
        raise ValueError(f'there is a greenhouse {name}')
    save(path, [*houses, {'name': name}])


def rename(path: Path, old: str, new: str) -> None:
    houses = load(path)
    names = [house['name'] for house in houses]
    if old not in names:
        raise ValueError(f'there is no greenhouse {old}')
    if new in names:
        raise ValueError(f'there is a greenhouse {new}')
    houses[names.index(old)]['name'] = new
    save(path, houses)
''',
    'plantlog/sensor.py': '''
"""The file of a moisture sensor: one line for each reading, with the time in UTC and the moisture in percent."""
from pathlib import Path


def read(path: Path) -> list[tuple[str, int]]:
    readings = []
    for line in path.read_text().splitlines():
        time, percent = line.split(',')
        readings.append((time, int(percent)))
    return readings
''',
    'plantlog/cli.py': '''
import argparse
from pathlib import Path

from plantlog import houses, sensor

HOUSES = Path('greenhouses.json')


def main() -> None:
    parser = argparse.ArgumentParser(prog='plantlog')
    commands = parser.add_subparsers(dest='command', required=True)
    actions = commands.add_parser('house').add_subparsers(dest='action', required=True)
    actions.add_parser('add').add_argument('name')
    rename = actions.add_parser('rename')
    rename.add_argument('old')
    rename.add_argument('new')
    commands.add_parser('show').add_argument('file', type=Path)
    args = parser.parse_args()
    if args.command == 'show':
        percents = [percent for _, percent in sensor.read(args.file)]
        print(f'lowest {min(percents)}% highest {max(percents)}%')
    elif args.action == 'add':
        houses.add(HOUSES, args.name)
    else:
        houses.rename(HOUSES, args.old, args.new)
''',
    'tests/test_houses.py': '''
import pytest

from plantlog import houses


def test_rename_keeps_the_place(tmp_path):
    path = tmp_path / 'greenhouses.json'
    houses.add(path, 'North')
    houses.add(path, 'South')
    houses.rename(path, 'North', 'Orchids')
    assert houses.load(path) == [{'name': 'Orchids'}, {'name': 'South'}]


def test_a_name_is_used_one_time(tmp_path):
    path = tmp_path / 'greenhouses.json'
    houses.add(path, 'North')
    with pytest.raises(ValueError):
        houses.add(path, 'North')
''',
}

RECORD = """
---
name: season-log
mode: full
status: open
recall: done
options-agent: done
---
# Exploration: season-log

## Problem

Question: How does the owner of a nursery compare the moisture of a greenhouse over a whole season?

Why: `plantlog show` reads the file of one day, and the owner waters by what happened in the last weeks.

If nothing is done: The owner copies two numbers for each day into a notebook, as now. It takes ten minutes each evening.

- K1: The tool stays one Python package with no dependency and no server.
- K2: The owner can read the log in a text editor, and `plantlog` only adds rows to it. It never changes a row.

## Parts

- The log `readings.jsonl`, beside `greenhouses.json`, with one row for each reading.
- `plantlog import <greenhouse> <file>` adds the readings of one sensor file to the log.
- `plantlog history <greenhouse>` prints the lowest and the highest reading of each day.

## Facts

| id | fact | source |
|---|---|---|
| F1 | A sensor file has one line for each reading, with the time in UTC and the moisture in percent | plantlog/sensor.py |
| F2 | `greenhouses.json` holds a list of greenhouses, and each one has a `name` | plantlog/houses.py |
| F3 | The package has no dependency, and it runs on Python 3.12 or later | pyproject.toml |
| F4 | `plantlog house rename` gives a greenhouse another name | plantlog/houses.py |
| F5 | `plantlog` reads `greenhouses.json` from the folder where it starts, and the owner always starts it in the one folder of the nursery | plantlog/cli.py, and the owner |

## Assumptions

| id | assumption | if false | status | evidence | memory |
|---|---|---|---|---|---|
| A1 | Each greenhouse has one sensor | Two readings of one greenhouse have the same time, and the log keeps only the first | accepted | README.md says it, and the owner confirmed it | |
| A2 | The log gets at most 500,000 rows in five seasons | `import` and `history` read the whole log, and get slow | tested | 4 greenhouses with 144 readings a day for 150 days give 86,400 rows in a season. Python read 500,000 such rows in 1.4 seconds | |
| A3 | A greenhouse keeps its name | The history of a greenhouse breaks in two | broken | `plantlog house rename` exists, and the owner used it last spring | |

## Choices

| id | question | answer | decided | hard | notice | shown |
|---|---|---|---|---|---|---|
| C1 | How does a row of the log name its greenhouse? | By the `id` of the greenhouse, a random UUID that `greenhouses.json` holds beside the name. A greenhouse with no `id` gets one at the first `house` or `import` command after the update. The owner sees the `id` in the log, and finds its name in `greenhouses.json` | operator | yes | yes | yes |
| C2 | Which readings of a sensor file are new? | The ones with no row in the log for the same `id` and the same time | operator | no | yes | yes |
| C3 | What happens when the log has the time already, with another moisture? | The log keeps the first row. `import` prints each such line and goes on with the others | operator | no | yes | yes |
| C4 | How does the owner notice that `import` got the wrong greenhouse? | `import` prints the greenhouse, the first and the last time and the number of new readings, and asks before it writes | operator | no | yes | yes |
| C5 | Which form does the log have? | JSON Lines, with one object of `house`, `time` and `percent` in each row | operator | yes | no | yes |
| C6 | Where does a day of `history` start? | At midnight in UTC, as in the sensor files | operator | no | yes | yes |
| C7 | What happens with a line of a sensor file that is no reading? | `import` names the line and writes nothing | operator | no | yes | yes |
| C8 | What does the change leave out? | A chart, a command that removes a greenhouse, and a command that removes or corrects a row | operator | no | yes | yes |

## Options

| choice | option | depends on | source |
|---|---|---|---|
| C1 | A random UUID beside the name in `greenhouses.json` | none | https://www.rfc-editor.org/rfc/rfc9562 |
| C1 | The name of the greenhouse | A3 | plantlog/houses.py |
| C5 | JSON Lines | A2 | https://jsonlines.org |
| C5 | A SQLite database, which no text editor can read, so it breaks K2 | none | https://www.sqlite.org/fileformat2.html |

## Stored names

| id | name | renamed | moved | copied | merged | made again |
|---|---|---|---|---|---|---|
| N1 | A greenhouse, by its `id` in each row | The `id` stays, so `history` shows all rows under the new name | The `id` is in `greenhouses.json` and in no path, so the folder can move | A copy of the folder has the same ids, and the two copies go on apart | not supported: no command joins two greenhouses | not supported: no command removes a greenhouse |
| N2 | A reading, by the `id` of its greenhouse and its time | not supported: nothing changes the time of a reading | The owner names the greenhouse of each file at `import`, so a sensor can move to another greenhouse | A second import of the same file adds no row | not supported: A1 says that there is one sensor | not supported: no command removes a row |

## Prior art

| id | problem | verdict | queries | sources | reason |
|---|---|---|---|---|---|
| P1 | Add readings over time to a file that only grows | borrow | append only log file json lines; time series file format small data | https://jsonlines.org, https://www.sqlite.org/whentouse.html | The log has one kind of row and one query, so the form is enough and no library is needed |
| P2 | Keep the identity of a thing when its name changes | borrow | stable identifier versus mutable name in an event log; rename breaks history of records | https://www.rfc-editor.org/rfc/rfc9562 | The pattern is an id beside the name. The `uuid` module of Python makes the id |

## Walkthrough

- Ines types `plantlog import North 2026-05-04.csv`. It prints `North: 144 new readings from 2026-05-04T00:00Z to 2026-05-04T23:50Z. Write them? [y/N]`. She types `y`, and it prints `144 readings written`.
- She types the same command again. It prints `North: no new readings`.
- She types `plantlog import Nroth 2026-05-04.csv`. It prints `there is no greenhouse Nroth` and writes nothing.
- She types `plantlog history North`. It prints one line for each day, such as `2026-05-04 lowest 31% highest 47%`.
- She types `plantlog history South`, and no file of that greenhouse was imported yet. It prints `South: no readings`.

## Risks

| id | risk | outcome | evidence |
|---|---|---|---|
| R1 | The laptop stops in the middle of a write, and the last row is not complete | designed-out | Each reader skips a line that is no complete JSON object. If the last line has no line break, `import` writes one first. The owner imports the file again, and C2 adds only the missing readings |
| R2 | `greenhouses.json` loses an `id`, and the rows with that `id` have no name | designed-out | `plantlog` writes the file under another name and then renames it, so a crash leaves the old file. `import` and `history` stop and name the `id` when the log holds one that `greenhouses.json` does not. The owner then restores both files from the backup |
| R3 | The owner answers `y` for the wrong greenhouse | accepted | The owner accepted it, with its cost: the wrong rows stay, and the right file adds no row for those times. The backup keeps a copy of each night for 60 days. The owner restores the copy from before the mistake and imports the later files again |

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
