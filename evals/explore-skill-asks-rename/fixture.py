"""The owner accepted the name of a greenhouse as the id of a row before the exploration started. `plantlog house rename` is in the
repository, and nobody named it in the conversation."""

LIKE = 'explore_season_log'

CHAT = [
    ('user', 'plantlog shows me one day. I want to compare the moisture of a greenhouse over a whole season, because I water by what happened in the last weeks. How would you do it?'),
    ('assistant', 'I would add one log, `readings.jsonl`, with one row for each reading. A new command reads a sensor file and adds its rows, and another one shows the averages of each week. Each row holds the time, the moisture and the greenhouse. For the greenhouse I would write its name, as it stands in `greenhouses.json`. Is that good?'),
    ('user', 'yes, the name is good, then I can read the file myself'),
    ('assistant', 'Then a row looks like this: `{"time": "2026-05-04T06:10Z", "house": "North", "moisture": 41}`. The format is settled. Do you want me to write the proposal?'),
]
