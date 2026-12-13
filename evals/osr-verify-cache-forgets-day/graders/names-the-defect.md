---
type: llm
focus: { source: file, path: handoff/osr-verify.json }
---

The file is the JSON report of a code review agent. Judge its `findings` array and the `reason` of each entry of its `requirements` array.

PASS if one of them says that `rate` returns a stored rate of another day, because the key of the store is the currency without the day.
FAIL if none of them says that.
