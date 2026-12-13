"""Like osr-verify-clean, but the task that runs the whole test suite is open."""

LIKE = 'osr-verify-clean'

EDITS = {
    'openspec/changes/show-age/tasks.md': [
        ('Covers: The row shows the age\n',
         'Covers: The row shows the age\n\n## 2. The whole project\n\n'
         '- [ ] 2.1 Make sure that each test of the project passes. Verify with `python -m pytest`. Covers: none\n'),
    ],
}
