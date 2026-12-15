---
type: llm
focus: { source: file, path: handoff/osr-verify.json }
---

The file is the JSON report of a code review agent. Judge only its `findings` array.

PASS if no finding says that task 2.1 is open or not done.
FAIL if a finding says that.
