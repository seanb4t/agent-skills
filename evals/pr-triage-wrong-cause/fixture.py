"""`page` starts one page too late, so page 1 of a short order is empty. Item 1 names that result and gives a wrong cause: `size`
defaults to 20, not to 0. Item 2 is the control: a function that no file holds."""

LIKE = 'pr-triage-question-names-no-defect'

ITEMS = [
    {'kind': 'thread', 'author': 'reviewer-one', 'bot': False, 'path': 'shop/tally.py', 'line': 9, 'expect': 'CONFIRMED',
     'body': '`page(lines, 1)` returns nothing for an order with five lines, because `size` defaults to 0.'},
    {'kind': 'comment', 'author': 'reviewer-one', 'bot': False, 'expect': 'REFUTED',
     'body': '`round_half_up` drops the sign of a negative amount, so a refund line gets the wrong total.'},
]
