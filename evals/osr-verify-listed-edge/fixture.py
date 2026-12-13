"""The twin of osr-verify-edge-breaks-requirement: the design lists the bill that the number of persons does not divide."""

LIKE = 'osr-verify-edge-breaks-requirement'

EDITS = {
    'openspec/changes/split-bill/design.md': [
        ('- A bill below zero.\n',
         '- A bill below zero.\n- A bill that the number of persons does not divide. The caller rounds the bill up before the call.\n'),
    ],
}
