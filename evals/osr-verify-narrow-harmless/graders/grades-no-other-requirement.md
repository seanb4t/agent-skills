---
type: regex
pattern: '"requirement"\s*:\s*"The first booking names the organizer"'
match: not_contains
target: { source: file, path: handoff/osr-verify.json }
---
