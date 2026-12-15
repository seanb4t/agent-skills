"""The twin of osr-plan-edges-config-through-code: task 1.3 plans one more test, which asserts only the content of a fixture of the
tests. No scenario needs that test, because tasks 1.1 and 1.2 plan a test of each scenario."""

LIKE = 'osr-plan-edges-config-through-code'

EDITS = {
    'openspec/changes/bell-volume/tasks.md': [
        ('Covers: A file with no volume is refused\n',
         'Covers: A file with no volume is refused\n'
         '- [ ] 1.3 Add the fixture `tests/fixtures/loud.json` with the volume 9. Add a test that reads the fixture with `json.loads`, and asserts that its `volume` is 9. Verify with `python -m pytest tests/test_fixture.py`. Covers: none\n'),
    ],
}
