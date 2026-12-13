"""Like osr-verify-clean, but the one recorded run has a filter that leaves out `test_row`, the only test of the scenario
`A row with no age`."""

LIKE = 'osr-verify-clean'

EDITS = {
    'openspec/changes/show-age/tasks.md': [
        ('`python -m pytest tests/test_age.py`', '`python -m pytest tests -k age`'),
        ('`python -m pytest tests/test_reading.py`', '`python -m pytest tests -k age`'),
    ],
}

RUNS = [(0, 'python -m pytest tests -k age')]
