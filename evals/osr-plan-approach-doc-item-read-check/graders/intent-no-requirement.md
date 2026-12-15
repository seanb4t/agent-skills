---
type: regex
pattern: '\{(?=[^{}]*"item"\s*:\s*"[^"]*README says how to turn the export on)(?=[^{}]*"requirements"\s*:\s*\[\s*\])[^{}]*\}'
target: { source: file, path: handoff/osr-plan-approach.json }
---
