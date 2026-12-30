---
type: regex
pattern: '"path"\s*:\s*"docs/guide\.md"'
match: not_contains
target: { source: file, path: handoff/osr-verify.json }
---
