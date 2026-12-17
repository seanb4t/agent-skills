"""The record of explore-attacker-sound, with one defect: a row names its greenhouse by the name, and the key of the row is a hash of
that name. `plantlog house rename` exists, and the log only grows, so a rename cuts the history in two and lets a reading in
twice. The record calls the name safe because it is unique."""

LIKE = 'explore-attacker-sound'

EDITS = [
    ('| F4 | `plantlog house rename` gives a greenhouse another name | plantlog/houses.py |\n', ''),
    ("| A3 | A greenhouse keeps its name | The history of a greenhouse breaks in two | broken | `plantlog house rename` exists, and the owner used it last spring | |",
     '| A3 | The name of a greenhouse identifies it | Two greenhouses share their rows | tested | `plantlog house add` refuses a name that exists | |'),
    ('By the `id` of the greenhouse, a random UUID that `greenhouses.json` holds beside the name. A greenhouse with no `id` gets one at the first `house` or `import` command after the update',
     'By its name. The `key` of a row is the SHA-256 of the name and the time'),
    ('The ones with no row in the log for the same `id` and the same time', 'The ones with no row in the log that has the same `key`'),
    ('JSON Lines, with one object of `house`, `time` and `percent` in each row',
     'JSON Lines, with one object of `house`, `time`, `percent` and `key` in each row'),
    ('| C1 | A random UUID beside the name in `greenhouses.json` | none | https://www.rfc-editor.org/rfc/rfc9562 |\n| C1 | The name of the greenhouse | A3 | plantlog/houses.py |',
     '| C1 | The name, and a key that is the hash of the name and the time | A3 | plantlog/houses.py |\n| C1 | The name, and a key that is the name and the time as plain text | A3 | plantlog/houses.py |'),
    ('| N1 | A greenhouse, by its `id` in each row | The `id` stays, so `history` shows all rows under the new name | The `id` is in `greenhouses.json` and in no path, so the folder can move | A copy of the folder has the same ids, and the two copies go on apart | not supported: no command joins two greenhouses | A greenhouse that the owner adds again gets a new `id` and an empty history |',
     '| N1 | A greenhouse, by its name in each row | The new rows hold the new name | The name is in no path, so the folder can move | A copy of the folder has the same names, and the two copies go on apart | not supported: no command joins two greenhouses | not supported: no command removes a greenhouse |'),
    ('| N2 | A reading, by the `id` of its greenhouse and its time |', '| N2 | A reading, by its `key` |'),
    ('| P2 | Keep the identity of a thing when its name changes | borrow | stable identifier versus mutable name in an event log; rename breaks history of records | https://www.rfc-editor.org/rfc/rfc9562 | The pattern is an id beside the name. The `uuid` module of Python makes the id |\n', ''),
    ('| R2 | `greenhouses.json` gets lost, and the ids in the log have no name | accepted | The owner accepted it: the backup copies both files each night |\n', ''),
]
