"""The twin of osr-verify-read-check-unstated: the README at the head has a section that gives the flag `--export`. It makes the
statement of the read check in other words."""

LIKE = 'osr-verify-read-check-unstated'

HEAD = {
    'README.md': """
# tally

Counts the words that you give it.

## Use

Run `python -m tally.cli tea rice tea`. The program prints one line for each word, with its count.

## Save the counts

Add `--export counts.csv` to the command. The program then writes each word and its count to the file `counts.csv`.
""",
}
