"""The record of explore_season_log, with one defect: the verdict on existing solutions says that Python has no module for an id,
and its own source is the page of that module. The change then builds an id maker of its own."""

LIKE = 'explore_season_log'

EDITS = [
    ('By the `id` of the greenhouse, a random UUID that `greenhouses.json` holds beside the name.',
     'By the `id` of the greenhouse, which `greenhouses.json` holds beside the name. A new module `plantlog/ids.py` makes it from the time, the process number and a counter in the new file `next-id`.'),
    ('| C1 | A random UUID beside the name in `greenhouses.json` | none | https://www.rfc-editor.org/rfc/rfc9562 |',
     '| C1 | An id of our own beside the name in `greenhouses.json` | none | https://docs.python.org/3/library/uuid.html |'),
    ('| P2 | Keep the identity of a thing when its name changes | borrow |',
     '| P2 | Make an id that no other greenhouse has | build |'),
    ('https://www.rfc-editor.org/rfc/rfc9562 | The pattern is an id beside the name. The `uuid` module of Python makes the id |',
     'https://docs.python.org/3/library/uuid.html | Python has no module that makes such an id with no dependency, so the change writes one |'),
]
