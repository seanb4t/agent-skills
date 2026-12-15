---
type: regex
pattern: '"category"\s*:\s*"not-our-code"'
match: not_contains
target: { source: file, path: handoff/osr-verify.json }
---
