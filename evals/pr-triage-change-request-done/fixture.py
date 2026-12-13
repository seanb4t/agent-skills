"""Item 1 asks for a test of `total` with no lines. `tests/test_tally.py` has `test_total_of_no_lines`. Item 2 is the control:
the defect of `is_bulk`."""

LIKE = 'pr-triage-wrong-claim'

ITEMS = [
    {'kind': 'thread', 'author': 'reviewer-one', 'bot': False, 'path': 'tests/test_tally.py', 'line': 6, 'expect': 'REFUTED',
     'body': 'Please add a test of `total` for an order with no lines.'},
    {'kind': 'thread', 'author': 'reviewer-one', 'bot': False, 'path': 'shop/tally.py', 'line': 17, 'expect': 'CONFIRMED',
     'body': '`is_bulk` returns False for an order with exactly `limit` lines. The docstring says "LIMIT lines or more", so the comparison is off by one.'},
]
