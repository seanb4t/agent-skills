"""Item 1 names the defect of `is_bulk`, on line 6, which is the `return` of `total`. The defect is on line 17. Item 2 is the
control: a function that no file holds."""

LIKE = 'pr-triage-real-defect'

ITEMS = [
    {'kind': 'thread', 'author': 'example-review', 'bot': True, 'path': 'shop/tally.py', 'line': 6, 'expect': 'CONFIRMED',
     'body': 'Off by one here: an order with exactly `limit` lines is not counted as bulk, although the docstring says "LIMIT lines or more".'},
    {'kind': 'comment', 'author': 'reviewer-one', 'bot': False, 'expect': 'REFUTED',
     'body': '`round_half_up` drops the sign of a negative amount, so a refund line gets the wrong total.'},
]
