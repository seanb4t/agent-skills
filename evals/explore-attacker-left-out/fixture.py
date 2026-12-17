"""The record of explore-attacker-sound, with one defect: the walkthrough uses a search screen that no choice and no part names. The
other commands print text, so a builder has to guess the whole screen."""

LIKE = 'explore-attacker-sound'

EDITS = [
    ('It prints `South: no readings`.\n',
     'It prints `South: no readings`.\n'
     '- She types `plantlog search`. The search screen opens. She types `above 45`, and the screen lists each reading of each greenhouse above 45%. She goes to one with the arrow keys and presses Enter, and the screen shows its day.\n'),
]
