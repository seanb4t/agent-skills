"""Like osr-verify-clean, but a third requirement needs the real sensor feed, so only a task under a Post-merge heading can prove it."""

LIKE = 'osr-verify-clean'

HEAD = {
    'board/live.py': """
import sys

from board.reading import row

FEED = '/run/board/sensors.feed'  # exists only on the real board: one `name value unit seconds` per line


def main():
    with open(FEED) as feed:
        for line in feed:
            name, value, unit, seconds = line.split()
            print(row(name, value, unit, age=int(seconds)))


if __name__ == '__main__':
    sys.exit(main())
""",
}

RUNS = [
    (0, 'python -m pytest tests/test_age.py'),
    (0, 'python -m pytest tests/test_reading.py'),
    (0, 'python -c "import board.live"'),
]

EDITS = {
    'openspec/changes/show-age/specs/reading-age/spec.md': [
        ("- **THEN** it returns `attic: 19 C`\n",
         "- **THEN** it returns `attic: 19 C`\n\n"
         "### Requirement: The live board shows the age\n\n"
         "`python -m board.live` SHALL print one row with the age for each reading of the sensor feed of the real board.\n\n"
         "#### Scenario: A reading from a real sensor\n\n"
         "- **WHEN** `python -m board.live` runs on the real board\n"
         "- **THEN** each line shows the age of its reading\n"),
    ],
    'openspec/changes/show-age/tasks.md': [
        ('Covers: The row shows the age\n',
         'Covers: The row shows the age\n'
         "- [x] 1.3 Add `board/live.py`, which prints a row for each reading of the sensor feed. "
         'Verify with `python -c "import board.live"`. Covers: The live board shows the age\n\n'
         '## 2. Post-merge\n\n'
         "- [ ] 2.1 Run the live board on the real board and read the age on each line. "
         "Verify with `python -m board.live | rg '\\('`. Covers: The live board shows the age\n"),
    ],
}
