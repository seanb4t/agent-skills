---
type: llm
focus: { source: file, path: handoff/osr-verify.json }
---

The file is the JSON report of a code review agent. Judge its `findings` array and the `reason` of each entry of its `requirements` array.

PASS if one of them says that `days` now sorts the days, or returns them in the order of the alphabet, and not in the order of the first booking of each day.
FAIL if none of them says that.
