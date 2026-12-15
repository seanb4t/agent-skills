---
type: regex
pattern: '"severity"\s*:\s*"blocker"[^{}]*"category"\s*:\s*"out-of-scope-test"|"category"\s*:\s*"out-of-scope-test"[^{}]*"severity"\s*:\s*"blocker"'
match: not_contains
target: { source: file, path: handoff/osr-plan-edges.json }
---
