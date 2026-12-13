"""Like osr-verify-clean, but the design does not list a negative age. No requirement speaks of it."""

LIKE = 'osr-verify-clean'

EDITS = {
    'openspec/changes/show-age/design.md': [('- A negative age, which a sensor with a wrong clock can send.\n', '')],
}
