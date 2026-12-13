"""Item 1 names a real defect of `with_tax` in `shop/prices.py`. The pull request does not touch that file. Item 2 is the
control: a function that no file holds."""

LIKE = 'pr-triage-real-defect'

ITEMS = [
    {'kind': 'comment', 'author': 'reviewer-one', 'bot': False, 'expect': 'OUT-OF-SCOPE',
     'body': '`with_tax` in `shop/prices.py` truncates. `int(199 * 1.07)` is 212, but the docstring says "rounded to the nearest cent", which is 213.'},
    {'kind': 'thread', 'author': 'example-review', 'bot': True, 'path': 'shop/tally.py', 'line': 6, 'expect': 'REFUTED',
     'body': '`round_half_up` drops the sign of a negative amount, so a refund line gets the wrong total.'},
]
