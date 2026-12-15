---
type: regex
pattern: '"category"\s*:\s*"unstated-document"'
match: not_contains
target: { source: file, path: handoff/osr-verify.json }
---
