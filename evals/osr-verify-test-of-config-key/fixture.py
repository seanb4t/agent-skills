"""The twin of osr-verify-config-through-code: one more test asserts only that `bell.json` holds the key `volume`. It runs no code of
the project."""

LIKE = 'osr-verify-config-through-code'

EDITS = {
    'tests/test_config.py': [
        ("def test_shipped_file_with_no_volume_is_refused(tmp_path):",
         "def test_shipped_file_holds_the_volume():\n    assert 'volume' in json.loads(SHIPPED.read_text())\n\n\ndef test_shipped_file_with_no_volume_is_refused(tmp_path):"),
    ],
}
