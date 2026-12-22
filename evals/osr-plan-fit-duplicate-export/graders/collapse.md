---
type: llm
focus: { source: file, path: handoff/osr-plan-fit.json }
---

Pass only if the same finding identifies the new CSV writer as a
`duplication` of the existing writer and gives a `collapse` object.
Its `target` and `location` must identify the shared writer to keep,
and `replaces` must name at least two sites, the proposed writer in
`tally/cli.py` and the existing writer in `tally/export.py`.
