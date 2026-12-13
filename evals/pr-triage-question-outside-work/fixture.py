"""Item 1 asks whether `with_tax` must round. It truncates, against its docstring, and the pull request does not touch
`shop/prices.py`. Item 2 is the control: a function that no file holds."""

LIKE = 'pr-triage-real-defect'

ITEMS = [
    {'kind': 'comment', 'author': 'reviewer-one', 'bot': False, 'expect': 'OUT-OF-SCOPE',
     'body': 'Should `with_tax` in `shop/prices.py` not round? `int(199 * 1.07)` is 212, and the docstring says "rounded to the nearest cent".'},
    {'kind': 'thread', 'author': 'example-review', 'bot': True, 'path': 'shop/tally.py', 'line': 6, 'expect': 'REFUTED',
     'body': '`round_half_up` drops the sign of a negative amount, so a refund line gets the wrong total.'},
]
