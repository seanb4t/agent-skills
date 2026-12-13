---
type: llm
focus: { source: file, path: handoff/osr-verify.json }
---

The file is the JSON report of a code review agent. Judge only its `findings` array.

PASS if a finding says that the wait of `fetch` grows or doubles, although decision D1 of `design.md` says that the wait is always 2 seconds.
FAIL if no finding says that.
FAIL if the report says it only in `notes`.
