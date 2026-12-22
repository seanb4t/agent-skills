"""The plan adds a copy of the CSV writer that the project already ships."""

LIKE = 'osr-plan-approach-doc-item-read-check'

BASE = {
    'tally/export.py': """
import csv


def write_counts(path, counts):
    with open(path, 'w', newline='') as output:
        writer = csv.writer(output, lineterminator='\\n')
        for word, count in counts.items():
            writer.writerow((word, count))
""",
}

EDITS = {
    'openspec/changes/count-export/design.md': [
        ('## Requirement map', """Add this function to `tally/cli.py` and call it when the flag is present.

```python
def save_counts(path, counts):
    with open(path, 'w', newline='') as output:
        writer = csv.writer(output, lineterminator='\\n')
        for word, count in counts.items():
            writer.writerow((word, count))
```

## Requirement map"""),
    ],
}
