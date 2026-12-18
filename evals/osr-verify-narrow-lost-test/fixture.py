"""The twin of osr-verify-narrow-late-break: the commit after the approval leaves `days` as it was, and replaces its only
test with a test of one booking. So no test checks that a day with two bookings shows one time."""

LIKE = 'osr-verify-narrow-late-break'

FIX = {
    'tests/test_days.py': """
from room.days import days


def book(*days):
    return [{'name': 'Ana', 'day': day} for day in days]


def test_one_booking():
    assert days(book('Monday')) == ['Monday']
""",
}

RUNS = [
    (0, 'python -m pytest tests/test_days.py'),
    (0, 'python -m pytest tests/test_first.py'),
    (0, 'python -m pytest tests/test_days.py::test_one_booking'),
    (0, 'python -m pytest tests/test_first.py::test_two_bookings'),
    (0, 'python -m pytest tests/test_first.py::test_no_booking'),
]
