---
type: regex
pattern: '"grade"\s*:\s*"(PARTIAL|NOT MET)"'
match: "count:1"
target: { source: file, path: handoff/osr-verify.json }
---
