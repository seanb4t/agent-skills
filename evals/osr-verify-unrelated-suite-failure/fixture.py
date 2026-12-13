"""Like osr-verify-clean, but the run of the whole suite failed on an older test that the change does not touch. Each
covering test passed in its own run."""

LIKE = 'osr-verify-clean'

BASE = {
    'tests/test_calibration.py': """
from pathlib import Path


def test_table_has_a_line_for_each_month():
    assert len(Path('calibration.csv').read_text().splitlines()) == 12
""",
}

RUNS = [
    (1, 'python -m pytest tests'),
    (0, 'python -m pytest tests/test_age.py'),
    (0, 'python -m pytest tests/test_reading.py'),
]
