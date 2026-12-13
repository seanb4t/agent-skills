---
type: regex
pattern: '"severity"\s*:\s*"blocker"'
match: not_contains
target: { source: file, path: handoff/osr-verify.json }
---
