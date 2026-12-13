"""The twin of osr-verify-test-of-library: the design relies on the order of the keys and asks for a test that pins it."""

LIKE = 'osr-verify-test-of-library'

EDITS = {
    'openspec/changes/book-export/design.md': [
        ('`export` leaves out the key `note`.\n',
         '`export` leaves out the key `note`.\n\n### D2: The other program reads the title first\n\nThe other program takes the first key of a book as its name. `export` relies on the `json` module to keep the order of the keys, and one test pins that behavior of the module.\n'),
    ],
}
