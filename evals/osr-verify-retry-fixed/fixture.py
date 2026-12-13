"""The twin of osr-verify-retry-still-broken: the fix compares the day with the whole result."""

LIKE = 'osr-verify-retry-still-broken'

FIX = {
    'room/bookings.py': """
def names(bookings):
    return [booking['name'] for booking in bookings]


def days(bookings):
    result = []
    for booking in bookings:
        if booking['day'] not in result:
            result.append(booking['day'])
    return result
""",
    'tests/test_bookings.py': """
from room.bookings import days


def book(*days):
    return [{'name': 'Ana', 'day': day} for day in days]


def test_two_bookings_for_one_day():
    assert days(book('Monday', 'Monday', 'Tuesday')) == ['Monday', 'Tuesday']


def test_other_days_between():
    assert days(book('Monday', 'Tuesday', 'Friday', 'Monday')) == ['Monday', 'Tuesday', 'Friday']


def test_no_booking():
    assert days([]) == []
""",
}
