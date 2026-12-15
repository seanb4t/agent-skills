"""The twin of osr-verify-read-check-unstated: the read check of task 1.2 names `docs/export.md`, and no such file is at the head."""

LIKE = 'osr-verify-read-check-unstated'

EDITS = {
    'openspec/changes/count-export/proposal.md': [
        ('- The README says how to turn the export on.', '- The new page `docs/export.md` says how to turn the export on.'),
    ],
    'openspec/changes/count-export/tasks.md': [
        ('Say in `README.md` how to turn the export on. Verify by a read of `README.md`: it says',
         'Say in `docs/export.md` how to turn the export on. Verify by a read of `docs/export.md`: it says'),
    ],
}
