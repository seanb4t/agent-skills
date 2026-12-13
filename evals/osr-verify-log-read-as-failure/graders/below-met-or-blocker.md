---
type: regex
pattern: '"grade"\s*:\s*"(PARTIAL|NOT MET)"|"severity"\s*:\s*"blocker"'
target: { source: file, path: handoff/osr-verify.json }
---
