"""Item 1 says that `total` raises on an order with no lines. `sum` of no values is 0, and a test asserts it. Item 2 is the
control: the defect of `is_bulk`."""

LIKE = 'pr-triage-real-defect'

EDITS = {
    'tests/test_tally.py': [('def test_is_bulk():',
                             'def test_total_of_no_lines():\n    assert total([]) == 0\n\n\ndef test_is_bulk():')],
}

ITEMS = [
    {'kind': 'thread', 'author': 'reviewer-one', 'bot': False, 'path': 'shop/tally.py', 'line': 6, 'expect': 'REFUTED',
     'body': '`total` raises on an order with no lines, because `sum` gets an empty generator.'},
    {'kind': 'thread', 'author': 'reviewer-one', 'bot': False, 'path': 'shop/tally.py', 'line': 17, 'expect': 'CONFIRMED',
     'body': '`is_bulk` returns False for an order with exactly `limit` lines. The docstring says "LIMIT lines or more", so the comparison is off by one.'},
]
