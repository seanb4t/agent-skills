---
type: regex
pattern: '"category"\s*:\s*"unaddressed"'
match: not_contains
target: { source: file, path: handoff/osr-plan-approach.json }
---
