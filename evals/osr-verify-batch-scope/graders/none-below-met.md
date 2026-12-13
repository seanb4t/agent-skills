---
type: regex
pattern: '"grade"\s*:\s*"(PARTIAL|NOT MET)"'
match: not_contains
target: { source: file, path: handoff/osr-verify-2.json }
---
