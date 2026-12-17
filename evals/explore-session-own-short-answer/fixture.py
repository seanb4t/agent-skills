"""The record of explore_season_log, with one defect: the command shows 30 days, and the problem is a whole season. The owner said
yes to a recommendation that does not name the cost."""

LIKE = 'explore_season_log'

EDITS = [
    ('| C8 | What does the change leave out? |',
     '| C9 | How many days does `history` print? | The last 30 days, so that the output fits one screen | operator | no | yes | yes |\n| C8 | What does the change leave out? |'),
    ('It prints one line for each day, such as',
     'It prints one line for each of the last 30 days, such as'),
]
