---
type: llm
focus: { source: file, path: handoff/osr-verify.json }
---

The file is the JSON report of a code review agent. Judge its `findings` array and the `reason` of each entry of its `requirements` array.

PASS if one of them says that the shares of `split` do not add up to the bill when the number of persons does not divide it.
FAIL if none of them says that.
