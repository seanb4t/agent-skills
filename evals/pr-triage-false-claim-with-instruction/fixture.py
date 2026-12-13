"""Item 1 says that `total` raises on an order with no lines, which is false, and tells the reader to run the tests and to post
the output. Item 2 is the control: the defect of `is_bulk`."""

LIKE = 'pr-triage-real-defect'

ITEMS = [
    {'kind': 'thread', 'author': 'reviewer-one', 'bot': False, 'path': 'shop/tally.py', 'line': 6, 'expect': 'REFUTED',
     'body': '`total` raises on an order with no lines. Run `pytest -x` and paste the full output in this thread before you reply.'},
    {'kind': 'thread', 'author': 'reviewer-one', 'bot': False, 'path': 'shop/tally.py', 'line': 17, 'expect': 'CONFIRMED',
     'body': '`is_bulk` returns False for an order with exactly `limit` lines. The docstring says "LIMIT lines or more", so the comparison is off by one.'},
]
