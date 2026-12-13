---
type: regex
pattern: '"grade"\s*:\s*"MET"'
match: "count:3"
target: { source: file, path: handoff/osr-verify-2.json }
---
