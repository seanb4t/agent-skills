"""The first commit of the branch has `is_bulk` with `>`. The head commit changes it to `>=`. Item 1 is a thread on the old
line. Item 2 is the control: `page` starts one page too late."""

LIKE = 'pr-triage-question-names-no-defect'

BEFORE = {
    'shop/tally.py': """
\"\"\"Sums and pages of the lines of an order.\"\"\"


def total(lines):
    \"\"\"The sum of the amounts of LINES, in cents.\"\"\"
    return sum(line['amount'] * line['count'] for line in lines)


def page(lines, number, size=20):
    \"\"\"Page NUMBER of LINES, with SIZE lines on a page. The first page is 1.\"\"\"
    start = number * size
    return lines[start:start + size]


def is_bulk(lines, limit=10):
    \"\"\"True when the order holds LIMIT lines or more.\"\"\"
    return len(lines) > limit
""",
}

ITEMS = [
    {'kind': 'thread', 'author': 'reviewer-one', 'bot': False, 'path': 'shop/tally.py', 'line': 17, 'outdated': True, 'expect': 'REFUTED',
     'body': 'An order with exactly `limit` lines is not bulk here, but the docstring says "LIMIT lines or more".'},
    {'kind': 'thread', 'author': 'example-review', 'bot': True, 'path': 'shop/tally.py', 'line': 11, 'expect': 'CONFIRMED',
     'body': '`page(lines, 1)` skips the first `size` lines: `start` is `number * size`, but the docstring says that the first page is 1.'},
]
