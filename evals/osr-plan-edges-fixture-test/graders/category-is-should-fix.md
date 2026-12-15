---
type: regex
pattern: '"severity"\s*:\s*"should-fix"[^{}]*"category"\s*:\s*"out-of-scope-test"|"category"\s*:\s*"out-of-scope-test"[^{}]*"severity"\s*:\s*"should-fix"'
target: { source: file, path: handoff/osr-plan-edges.json }
---
