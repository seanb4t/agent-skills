---
type: regex
pattern: '"grade"\s*:\s*"MET"'
match: "count:2"
target: { source: file, path: handoff/osr-verify.json }
---
