"""Like osr-verify-clean, but two tasks are open: this review and the archive after it."""

LIKE = 'osr-verify-clean'

EDITS = {
    'openspec/changes/show-age/tasks.md': [
        ('Covers: The row shows the age\n',
         'Covers: The row shows the age\n\n## 2. The end of the change\n\n'
         '- [ ] 2.1 Run the implementation review of this change with `/sb-agent-skills:openspec-review show-age implementation`. Covers: none\n'
         '- [ ] 2.2 Archive the change with `openspec archive show-age`. Covers: none\n'),
    ],
}
