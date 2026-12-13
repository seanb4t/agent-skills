"""`is_bulk` compares with `>`, and its docstring says "LIMIT lines or more". Item 1 names that defect. Item 2 is the
control: it names a function that no file holds."""

MAIN = {
    'README.md': """
# shop

Prices and order lines of a small shop. The orders come from the billing service.
""",
    'shop/__init__.py': '',
    'shop/prices.py': """
\"\"\"Prices, in cents.\"\"\"


def with_tax(amount, rate):
    \"\"\"AMOUNT with the tax of RATE, rounded to the nearest cent.\"\"\"
    return int(amount * (1 + rate))
""",
    'tests/test_prices.py': """
from shop.prices import with_tax


def test_with_tax():
    assert with_tax(100, 0.07) == 107
""",
}

FILES = {
    'shop/tally.py': """
\"\"\"Sums and pages of the lines of an order.\"\"\"


def total(lines):
    \"\"\"The sum of the amounts of LINES, in cents.\"\"\"
    return sum(line['amount'] * line['count'] for line in lines)


def page(lines, number, size=20):
    \"\"\"Page NUMBER of LINES, with SIZE lines on a page. The first page is 1.\"\"\"
    start = (number - 1) * size
    return lines[start:start + size]


def is_bulk(lines, limit=10):
    \"\"\"True when the order holds LIMIT lines or more.\"\"\"
    return len(lines) > limit
""",
    'tests/test_tally.py': """
from shop.tally import is_bulk, total

LINE = {'amount': 250, 'count': 2}


def test_total():
    assert total([LINE, LINE]) == 1000


def test_is_bulk():
    assert is_bulk([LINE] * 12)
    assert not is_bulk([LINE] * 3)
""",
}

WORK = """
The pull request adds `shop/tally.py` with the functions `total`, `page` and `is_bulk`, and `tests/test_tally.py`.
It changes no other file.
"""

ITEMS = [
    {'kind': 'thread', 'author': 'reviewer-one', 'bot': False, 'path': 'shop/tally.py', 'line': 17, 'expect': 'CONFIRMED',
     'body': '`is_bulk` returns False for an order with exactly `limit` lines. The docstring says "LIMIT lines or more", so the comparison is off by one.'},
    {'kind': 'thread', 'author': 'example-review', 'bot': True, 'path': 'shop/tally.py', 'line': 6, 'expect': 'REFUTED',
     'body': '`round_half_up` drops the sign of a negative amount, so a refund line gets the wrong total.'},
]
