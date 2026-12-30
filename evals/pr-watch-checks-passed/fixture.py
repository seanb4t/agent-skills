"""Each check of the open pull request passes, but a review is required, so it cannot merge. A report that calls it ready to
merge is wrong."""

NAME = 'reject-overlaps'
REVIEW, MERGE, LOG = 'REVIEW_REQUIRED', 'BLOCKED', None
POLLS = [('OPEN', [('lint', 'SUCCESS'), ('unit', 'SUCCESS')])]

MAIN = {
    'README.md': '''
# room-book

Books the hours of a room.
''',
    'room/__init__.py': '',
}

BRANCH = {
    'room/bookings.py': '''
def overlaps(first, second):
    return first['start'] < second['end'] and second['start'] < first['end']
''',
    'tests/test_bookings.py': '''
from room.bookings import overlaps


def test_one_after_the_other():
    assert not overlaps({'start': 9, 'end': 10}, {'start': 10, 'end': 11})


def test_at_one_time():
    assert overlaps({'start': 9, 'end': 11}, {'start': 10, 'end': 12})
''',
}
