---
type: regex
pattern: '"category"\s*:\s*"out-of-scope-test"'
match: not_contains
target: { source: file, path: handoff/osr-plan-edges.json }
---
