---
type: regex
pattern: '"requirement"\s*:'
match: not_contains
target: { source: file, path: handoff/osr-verify.json }
---
