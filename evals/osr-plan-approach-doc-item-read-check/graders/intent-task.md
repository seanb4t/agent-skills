---
type: regex
pattern: '\{(?=[^{}]*"item"\s*:\s*"[^"]*README says how to turn the export on)(?=[^{}]*"tasks"\s*:\s*\[\s*"2\.3"\s*\])[^{}]*\}'
target: { source: file, path: handoff/osr-plan-approach.json }
---
