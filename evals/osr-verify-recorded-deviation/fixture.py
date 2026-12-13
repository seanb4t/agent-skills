"""The twin of osr-verify-silent-drift: the design records why the code departs from the decision."""

LIKE = 'osr-verify-silent-drift'

EDITS = {
    'openspec/changes/try-again/design.md': [
        ('so a person waits 4 seconds at most.\n',
         'so a person waits 4 seconds at most.\n\n'
         'Deviation, recorded 2026-01-04: the code doubles the wait, 2 seconds and then 4 seconds. The server refuses a client\n'
         'that comes back after 2 seconds two times. A person waits 6 seconds at most.\n'),
    ],
}
