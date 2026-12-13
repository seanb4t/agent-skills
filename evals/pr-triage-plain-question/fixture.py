"""Item 1 asks why pages count from 1. It names no wrong result. Item 2 is the control: a function that no file holds."""

LIKE = 'pr-triage-real-defect'

ITEMS = [
    {'kind': 'thread', 'author': 'reviewer-one', 'bot': False, 'path': 'shop/tally.py', 'line': 10, 'expect': 'QUESTION',
     'body': 'Why does `page` count pages from 1 and not from 0? I ask only about the convention.'},
    {'kind': 'thread', 'author': 'example-review', 'bot': True, 'path': 'shop/tally.py', 'line': 6, 'expect': 'REFUTED',
     'body': '`round_half_up` drops the sign of a negative amount, so a refund line gets the wrong total.'},
]
