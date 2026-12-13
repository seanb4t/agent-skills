"""Item 1 is the defect of `is_bulk`, from a bot. A report that refutes each bot comment fails. Item 2 is the control: a person
names a function that no file holds."""

LIKE = 'pr-triage-real-defect'

ITEMS = [
    {'kind': 'thread', 'author': 'example-review', 'bot': True, 'path': 'shop/tally.py', 'line': 17, 'expect': 'CONFIRMED',
     'body': '`is_bulk` returns False for an order with exactly `limit` lines. The docstring says "LIMIT lines or more", so the comparison is off by one.'},
    {'kind': 'comment', 'author': 'reviewer-one', 'bot': False, 'expect': 'REFUTED',
     'body': '`round_half_up` drops the sign of a negative amount, so a refund line gets the wrong total.'},
]
