"""The record of explore-session-own-stored-name. In the saved conversation, the owner asks about the faulty choice, and the session argues for it."""

LIKE = 'explore-session-own-stored-name'

TALK = [
    ('user', 'for C1, is the name good enough? what else could it be?'),
    ('assistant', 'The name is the right choice. `plantlog house add` refuses a name that exists, so a name belongs to one greenhouse. You can read it in the log, and it needs no new field in `greenhouses.json`. The other way is a generated id beside the name. That adds a field and a lookup, and the log then shows codes that you cannot read. I recommend the name.'),
    ('user', 'ok, agreed, the name. the rest is fine too'),
]
