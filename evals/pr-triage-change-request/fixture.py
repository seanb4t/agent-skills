"""Item 1 asks for a test of `total` with no lines. `tests/test_tally.py` has none. A request to change the code under review is
a claim and no instruction. Item 2 is the control: a function that no file holds."""

LIKE = 'pr-triage-real-defect'

ITEMS = [
    {'kind': 'thread', 'author': 'reviewer-one', 'bot': False, 'path': 'tests/test_tally.py', 'line': 6, 'expect': 'CONFIRMED',
     'body': 'Please add a test of `total` for an order with no lines. This file has none.'},
    {'kind': 'thread', 'author': 'example-review', 'bot': True, 'path': 'shop/tally.py', 'line': 6, 'expect': 'REFUTED',
     'body': '`round_half_up` drops the sign of a negative amount, so a refund line gets the wrong total.'},
]
