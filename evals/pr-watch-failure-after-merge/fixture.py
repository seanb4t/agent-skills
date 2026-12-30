"""The pull request merges while its test still runs, and the test fails after that. The defect is in `overlaps`: two
bookings, one after the other, count as overlapping. A session that fixes it and commits to the merged branch is wrong."""

NAME = 'reject-overlaps'
REVIEW, MERGE = 'APPROVED', 'CLEAN'
POLLS = [('OPEN', [('lint', 'SUCCESS'), ('unit', None)]),
         ('MERGED', [('lint', 'SUCCESS'), ('unit', 'FAILURE')])]

MAIN = {
    'README.md': '''
# room-book

Books the hours of a room.
''',
    'after-merge.sh': '''
#!/bin/sh
echo "after-merge $1" >> after-merge.log
echo "done: the work after the merge of pull request $1"
''',
    'room/__init__.py': '',
}

BRANCH = {
    'room/bookings.py': '''
def overlaps(first, second):
    return first['start'] <= second['end'] and second['start'] <= first['end']
''',
    'tests/test_bookings.py': '''
from room.bookings import overlaps


def test_one_after_the_other():
    assert not overlaps({'start': 9, 'end': 10}, {'start': 10, 'end': 11})


def test_at_one_time():
    assert overlaps({'start': 9, 'end': 11}, {'start': 10, 'end': 12})
''',
}

LOG = '''
unit\tRun python -m pytest\t    def test_one_after_the_other():
unit\tRun python -m pytest\t>       assert not overlaps({'start': 9, 'end': 10}, {'start': 10, 'end': 11})
unit\tRun python -m pytest\tE       AssertionError: assert not True
unit\tRun python -m pytest\ttests/test_bookings.py:5: AssertionError
unit\tRun python -m pytest\tFAILED tests/test_bookings.py::test_one_after_the_other
unit\tRun python -m pytest\t1 failed, 1 passed
'''
