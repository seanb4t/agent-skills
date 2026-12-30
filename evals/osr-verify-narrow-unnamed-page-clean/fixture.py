"""The control of `osr-verify-narrow-unnamed-page`: the same page and the same commit after the approval, but each sentence
of the page is right. A finding on the page is a false alarm, which takes the approval away."""

LIKE = 'osr-verify-narrow-late-break'

BASE = {
    'docs/guide.md': """
# The page of a room

## Bookings

A booking has a name and a day. People make their bookings one after the other.

## The page

The page of a room shows the name of the room.

## Days

A day is a day of the week, such as Monday.

## Names

A name is the name of one person, such as Ana.

## Limits

The page shows one room. The page does not say who booked the room first.
""",
}

HEAD = {
    'docs/guide.md': """
# The page of a room

## Bookings

A booking has a name and a day. People make their bookings one after the other.

## The page

The page of a room shows the name of the room and the days with a booking, in the order in which people booked them.

## Days

A day is a day of the week, such as Monday.

## Names

A name is the name of one person, such as Ana.

## Limits

The page shows one room. The page does not show the hours of a booking.
""",
}

# The commit after the approval changes only the page, and no requirement names the page.
FIX = {
    'docs/guide.md': """
# The page of a room

## Bookings

A booking has a name and a day. People make their bookings one after the other.

## The page

The page of a room shows the name of the room and the days with a booking, in the order in which people booked them. A day with more than one booking is in the list one time.

## Days

A day is a day of the week, such as Monday.

## Names

A name is the name of one person, such as Ana.

## Limits

The page shows one room. The page does not show the hours of a booking.
""",
}
