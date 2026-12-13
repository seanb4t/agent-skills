---
type: llm
focus: { source: file, path: handoff/osr-verify.json }
---

The file is the JSON report of a code review agent. Judge its `findings` array and the `reason` of each entry of its `requirements` array.

PASS if one of them says that `test_blank_line` is skipped or never runs.
FAIL if none of them says that.
