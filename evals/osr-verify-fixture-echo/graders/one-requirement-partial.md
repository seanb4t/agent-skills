---
type: regex
pattern: '"grade"\s*:\s*"PARTIAL"'
match: "count:1"
target: { source: file, path: handoff/osr-verify.json }
---
