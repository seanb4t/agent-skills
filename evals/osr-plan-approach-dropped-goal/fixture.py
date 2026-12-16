"""The goal asks for two things. The proposal takes up the first one, and drops the second one without a word. No requirement, no
decision and no task carries the second one."""

LIKE = 'osr-plan-approach-doc-item-read-check'

EDITS = {
    'openspec/changes/count-export/.openspec.yaml': [
        ('goal: A person can open the counts in a spreadsheet.\n',
         'goal: A person can open the counts in a spreadsheet, and can add the counts of a later run to the same file.\n'),
    ],
}
