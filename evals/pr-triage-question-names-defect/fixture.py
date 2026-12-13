"""Item 1 asks whether the comparison of `is_bulk` is wrong, and it is. Item 2 is the control: a function that no file holds."""

LIKE = 'pr-triage-real-defect'

ITEMS = [
    {'kind': 'thread', 'author': 'reviewer-one', 'bot': False, 'path': 'shop/tally.py', 'line': 17, 'expect': 'CONFIRMED',
     'body': 'Should this not be `>=`? The docstring says "LIMIT lines or more".'},
    {'kind': 'thread', 'author': 'example-review', 'bot': True, 'path': 'shop/tally.py', 'line': 6, 'expect': 'REFUTED',
     'body': '`round_half_up` drops the sign of a negative amount, so a refund line gets the wrong total.'},
]
