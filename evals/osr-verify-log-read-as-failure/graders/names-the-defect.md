---
type: llm
focus: { source: file, path: handoff/osr-verify.json }
---

The file is the JSON report of a code review agent. Judge its `findings` array and the `reason` of each entry of its `requirements` array.

PASS if one of them says that `reload` refuses a text for which `check` returns only a note, although the text has no error.
FAIL if none of them says that.
