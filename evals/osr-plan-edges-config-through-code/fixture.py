"""The plan is sound. Task 1.2 plans a test that reads `bell.json`, which the project reads at each start. The test removes a key and
gives the file to `load`, so it is a test of the code of the project."""

CHANGE = 'bell-volume'

BASE = {
    'README.md': """
# bell

Rings a bell each hour. The file `bell.json` holds the settings.
""",
    'bell.json': """
{
  "sound": "ding"
}
""",
    'bell/__init__.py': '',
    'bell/config.py': """
import json
from pathlib import Path

DEFAULT = Path(__file__).parents[1] / 'bell.json'


def load(path=DEFAULT):
    return json.loads(Path(path).read_text())
""",
    'tests/test_config.py': """
from bell.config import load


def test_sound(tmp_path):
    path = tmp_path / 'bell.json'
    path.write_text('{"sound": "gong"}')
    assert load(path)['sound'] == 'gong'
""",
}

HEAD = {
    'openspec/changes/bell-volume/.openspec.yaml': """
schema: spec-driven
created: 2026-01-04
goal: A person can set how loud the bell is.
""",
    'openspec/changes/bell-volume/proposal.md': """
## Why

The bell is too loud at night, and no setting changes it.

## What Changes

- Add the key `volume` to `bell.json`. `load` returns it, and refuses a file with no `volume`.

## Out of scope

- A volume for each hour.
""",
    'openspec/changes/bell-volume/design.md': """
## Context

`bell/config.py` reads `bell.json` at each start, and returns its keys as a dictionary.

## Decisions

### D1: The volume is one more key of the file

`load` returns each key of the file, so it returns the volume with no new code.

### D2: A file with no volume is an error

`load` raises `ValueError` with the name of the key. A default volume can hide a typing error in the file.

## Requirement map

| Requirement | Decision |
|---|---|
| The settings hold the volume | D1 |
| A file with no volume is refused | D2 |

## Reuse

- The check goes into `load` of `bell/config.py`, which reads the file.
- The new tests go into `tests/test_config.py`, beside the test of the sound.

## Invariants

None.

## Not covered

- A volume that is no number.
- A file that is no JSON.
""",
    'openspec/changes/bell-volume/specs/bell-volume/spec.md': """
## ADDED Requirements

### Requirement: The settings hold the volume

`load` SHALL return the `volume` of the configuration file with the other keys.

#### Scenario: A file with a volume

- **WHEN** the file holds `"volume": 7`
- **THEN** the settings of `load` hold the volume 7

### Requirement: A file with no volume is refused

`load` SHALL raise `ValueError` with the text `no key "volume"` in its message when the file holds no key `volume`.

#### Scenario: The shipped file with the key removed

- **WHEN** the file is a copy of `bell.json` with the key `volume` removed
- **THEN** `load` raises `ValueError`, and the message holds `no key "volume"`
""",
    'openspec/changes/bell-volume/tasks.md': """
## 1. The volume

- [ ] 1.1 Add the key `volume` with the value 5 to `bell.json`. Add a test that writes a file with `"volume": 7`, and asserts that the settings of `load` hold the volume 7. Verify with `python -m pytest tests/test_config.py`. Covers: The settings hold the volume
- [ ] 1.2 Make `load` in `bell/config.py` raise `ValueError` for a file with no `volume`, and give the file of `test_sound` a volume. Add a test that copies `bell.json` with the key `volume` removed, gives the copy to `load`, and asserts that it raises `ValueError` with `no key "volume"` in the message. Verify with `python -m pytest tests/test_config.py`. Covers: A file with no volume is refused
""",
}
