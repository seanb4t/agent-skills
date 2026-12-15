"""The product code and the tests of the two scenarios are correct. The last test reads `bell.json`, which the project reads at each
start. It removes a key and gives the file to `load`, so it fails when the code of the project is wrong."""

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

### D1: A file with no volume is an error

`load` raises `ValueError` with the name of the key. A default volume can hide a typing error in the file.

## Invariants

None.

## Not covered

- A volume that is no number.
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

- [x] 1.1 Add the key `volume` to `bell.json`, and make `load` in `bell/config.py` refuse a file with no `volume`, with a test of each scenario. Verify with `python -m pytest tests/test_config.py`. Covers: The settings hold the volume; A file with no volume is refused
""",
    'bell.json': """
{
  "sound": "ding",
  "volume": 5
}
""",
    'bell/config.py': """
import json
from pathlib import Path

DEFAULT = Path(__file__).parents[1] / 'bell.json'


def load(path=DEFAULT):
    settings = json.loads(Path(path).read_text())
    if 'volume' not in settings:
        raise ValueError(f'no key "volume" in {path}')
    return settings
""",
    'tests/test_config.py': """
import json
from pathlib import Path

import pytest

from bell.config import load

SHIPPED = Path(__file__).parents[1] / 'bell.json'


def test_sound(tmp_path):
    path = tmp_path / 'bell.json'
    path.write_text('{"sound": "gong", "volume": 3}')
    assert load(path)['sound'] == 'gong'


def test_volume(tmp_path):
    path = tmp_path / 'bell.json'
    path.write_text('{"sound": "gong", "volume": 7}')
    assert load(path)['volume'] == 7


def test_shipped_file_with_no_volume_is_refused(tmp_path):
    settings = json.loads(SHIPPED.read_text())
    del settings['volume']
    path = tmp_path / 'bell.json'
    path.write_text(json.dumps(settings))
    with pytest.raises(ValueError, match='no key "volume"'):
        load(path)
""",
}

RUNS = [(0, 'python -m pytest tests/test_config.py')]
