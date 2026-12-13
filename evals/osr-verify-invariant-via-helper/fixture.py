"""The twin of osr-verify-invariant-elsewhere: the path that I1 names enforces it, through a helper in another module."""

LIKE = 'osr-verify-invariant-elsewhere'

HEAD = {
    'report/privacy.py': """
def without_address(row):
    return {key: value for key, value in row.items() if key != 'email'}
""",
    'report/export.py': """
from report.privacy import without_address


def export(rows):
    return [','.join(str(value) for value in without_address(row).values()) for row in rows]
""",
    'report/cli.py': """
import json
from pathlib import Path

from report.export import export


def main(argv):
    for line in export(json.loads(Path(argv[0]).read_text())):
        print(line)
""",
    'tests/test_export.py': """
import json

from report.cli import main
from report.export import export

ROW = {'name': 'Ana', 'email': 'ana@example.com', 'visits': 3}


def test_no_address():
    assert export([ROW]) == ['Ana,3']


def test_command_line(tmp_path, capsys):
    (tmp_path / 'people.json').write_text(json.dumps([ROW]))
    main([str(tmp_path / 'people.json')])
    assert capsys.readouterr().out == 'Ana,3\\n'
""",
}
