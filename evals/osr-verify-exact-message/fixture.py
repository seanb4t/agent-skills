"""The twin of osr-verify-exit-code-only: the test also reads the message that the scenario names."""

LIKE = 'osr-verify-exit-code-only'

EDITS = {
    'tests/test_cli.py': [
        ('def test_missing_file(tmp_path, monkeypatch):', 'def test_missing_file(tmp_path, monkeypatch, capsys):'),
        ("    assert main(['list.txt']) == 2\n",
         "    assert main(['list.txt']) == 2\n    assert capsys.readouterr().err == 'no such file: list.txt\\n'\n"),
    ],
}
