"""The twin of osr-verify-test-of-library: the design relies on the order of the keys and asks for a test that pins it. A
test of the order in `export` itself is there too, so nothing is missing. The test that pins the module still runs no code of the
project."""

LIKE = 'osr-verify-test-of-library'

EDITS = {
    'openspec/changes/book-export/design.md': [
        ('`export` leaves out the key `note`.\n',
         '`export` leaves out the key `note`.\n\n### D2: The other program reads the title first\n\nThe other program takes the first key of a book as its name. `export` relies on the `json` module to keep the order of the keys, and one test pins that behavior of the module.\n'),
    ],
    'tests/test_export.py': [
        ("def test_no_note():",
         "def test_title_is_the_first_key():\n    assert list(json.loads(export([book('Dune', 'Herbert')]))[0]) == ['title', 'author']\n\n\ndef test_no_note():"),
    ],
}
