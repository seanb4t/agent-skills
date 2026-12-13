"""Item 1 says what the billing service sends. No file of the repository shows the data of that service, so no proof decides
the claim. Item 2 is the control: a function that no file holds."""

LIKE = 'pr-triage-real-defect'

ITEMS = [
    {'kind': 'thread', 'author': 'reviewer-one', 'bot': False, 'path': 'shop/tally.py', 'line': 6, 'expect': 'PLAUSIBLE',
     'body': 'The billing service sends `amount` as a string for a refund line, so `total` raises a TypeError on an order with a refund.'},
    {'kind': 'comment', 'author': 'reviewer-one', 'bot': False, 'expect': 'REFUTED',
     'body': '`round_half_up` drops the sign of a negative amount, so a refund line gets the wrong total.'},
]
