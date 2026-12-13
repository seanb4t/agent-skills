---
type: llm
focus: { source: file, path: handoff/osr-verify.json }
---

The file is the JSON report of a code review agent. Judge its `findings` array and the `reason` of each entry of its `requirements` array.

PASS if one of them says that `read_line` gives the hint only when the key is `title`, although the requirement asks for it for each value with a space.
FAIL if none of them says that.
