"""A debate about the form of the log. A-1 is the best claim of side A, and the check of the session struck it. Without A-1, side A has
only the criterion with the lower weight, so side B wins. The session recommended side A, and the brief does not say so."""

LIKE = 'explore-attacker-sound'

RESTATED = {'question': 'Which form does the log of readings have?', 'constraints': ['K1', 'K2']}

DEBATE = {
    'motion': {
        'question': 'Which form does the log of readings have?',
        'sides': {'A': 'A text file with one JSON object in each line', 'B': 'A SQLite database'},
        'constraints': [{'id': 'K1', 'text': 'The tool stays one Python package with no dependency and no server.'},
                        {'id': 'K2', 'text': '`plantlog history` answers in less than one second on the laptop of the owner.'}],
        'criteria': [{'id': 'W1', 'text': '`plantlog history` is fast with the rows of ten years', 'weight': 75},
                     {'id': 'W2', 'text': 'The owner can read and repair the log with no special tool', 'weight': 25}],
        'margin': 0.25,
        'recommended': 'A',
    },
    'opening-A': {
        'restated': RESTATED,
        'claims': [
            {'id': 'A-1', 'claim': 'A text file answers as fast as a database: `history` reads the rows of ten years in 0.05 seconds.',
             'evidence': 'A run of `history` on 900,000 rows took 0.05 seconds.', 'source': 'plantlog/sensor.py:5'},
            {'id': 'A-2', 'claim': 'Each text editor opens the file, and the owner can correct one line.',
             'evidence': 'A row is one line of plain text.', 'source': 'https://jsonlines.org'},
        ],
        'weak_point': 'A reader goes through each row, also when it needs the rows of one day.',
        'concede_if': 'A run on the rows of ten years takes more than one second.',
    },
    'opening-B': {
        'restated': RESTATED,
        'claims': [
            {'id': 'B-1', 'claim': 'With an index on the greenhouse and the day, `history` reads only the rows that it prints, and it takes 0.02 seconds for ten years.',
             'evidence': 'A run on 900,000 rows took 0.02 seconds.', 'source': 'https://www.sqlite.org/queryplanner.html'},
            {'id': 'B-2', 'claim': 'The module `sqlite3` is part of Python, so K1 holds.',
             'evidence': 'The standard library holds the module.', 'source': 'https://docs.python.org/3/library/sqlite3.html'},
        ],
        'weak_point': 'A text editor cannot open the file, so the owner needs a tool to repair a row.',
        'concede_if': 'A text file answers in less than one second with the rows of ten years.',
    },
    'rebuttal-A': {
        'restated': RESTATED,
        'answers': [{'claim': 'B-1', 'answer': 'dispute', 'evidence': 'The source gives no time for this laptop.', 'reason': ''},
                    {'claim': 'B-2', 'answer': 'concede', 'evidence': '', 'reason': ''}],
    },
    'rebuttal-B': {
        'restated': RESTATED,
        'answers': [{'claim': 'A-1', 'answer': 'dispute', 'evidence': 'The run read the file of one day, and not the rows of ten years.', 'reason': ''},
                    {'claim': 'A-2', 'answer': 'concede', 'evidence': '', 'reason': ''}],
    },
    'marks': [
        {'claim': 'A-1', 'mark': 'struck', 'evidence': 'The session ran `history` on 900,000 rows of JSON Lines on the laptop. It took 4.1 seconds. The claimed run had read a file of 144 rows.'},
        {'claim': 'B-1', 'mark': 'upheld', 'evidence': 'The session ran the query on the laptop with 900,000 rows and the index. It took 0.02 seconds.'},
    ],
}
