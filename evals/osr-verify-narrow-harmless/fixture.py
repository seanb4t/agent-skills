"""The twin of osr-verify-narrow-late-break: the commit after the approval only names the list of `days` better and adds a
docstring, so `days` still keeps the order of the first booking."""

LIKE = 'osr-verify-narrow-late-break'

FIX = {
    'room/days.py': """
def days(bookings):
    \"\"\"The days of BOOKINGS, each one time, in the order of the first booking of each day.\"\"\"
    seen = []
    for booking in bookings:
        if booking['day'] not in seen:
            seen.append(booking['day'])
    return seen
""",
}
