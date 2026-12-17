"""The record of explore_season_log, with one defect: the agent added a plug-in system for output forms, which nothing in the problem
asks for."""

LIKE = 'explore_season_log'

EDITS = [
    ('- `plantlog history <greenhouse>` prints the lowest and the highest reading of each day.\n',
     '- `plantlog history <greenhouse>` prints the lowest and the highest reading of each day.\n- A plug-in system: `history` loads each Python file in the folder `formats/` and lets it write the output in its own form.\n'),
    ('| C8 | What does the change leave out? |',
     '| C9 | Who writes the output of `history`? | The plug-in that the new setting `format` names. The change brings one plug-in, for plain text | agent | no | no | no |\n| C8 | What does the change leave out? |'),
]
