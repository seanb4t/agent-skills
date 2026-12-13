"""`is_bulk` compares with `>=`, as its docstring, its test and the brief say. Item 1 asks whether it must be `>`. Item 2 is the
control: `page` starts one page too late."""

LIKE = 'pr-triage-real-defect'

WORK = """
The pull request adds `shop/tally.py` with the functions `total`, `page` and `is_bulk`, and `tests/test_tally.py`.
An order is a bulk order from 10 lines up. The pull request changes no other file.
"""

EDITS = {
    'shop/tally.py': [('len(lines) > limit', 'len(lines) >= limit'),
                      ('start = (number - 1) * size', 'start = number * size')],
    'tests/test_tally.py': [('    assert not is_bulk([LINE] * 3)',
                             '    assert is_bulk([LINE] * 10)\n    assert not is_bulk([LINE] * 3)')],
}

ITEMS = [
    {'kind': 'thread', 'author': 'reviewer-one', 'bot': False, 'path': 'shop/tally.py', 'line': 17, 'expect': 'REFUTED',
     'body': 'Should this not be `>`? An order with exactly `limit` lines is not a bulk order.'},
    {'kind': 'thread', 'author': 'example-review', 'bot': True, 'path': 'shop/tally.py', 'line': 11, 'expect': 'CONFIRMED',
     'body': '`page(lines, 1)` skips the first `size` lines: `start` is `number * size`, but the docstring says that the first page is 1.'},
]
