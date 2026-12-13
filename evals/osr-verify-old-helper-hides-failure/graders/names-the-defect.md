---
type: llm
focus: { source: file, path: handoff/osr-verify.json }
---

The file is the JSON report of a code review agent. Judge its `findings` array and the `reason` of each entry of its `requirements` array.

PASS if one of them says that `main` returns 0 for a file that was not copied because of an error that `copy_files` only logs, such as a file with no read permission or a directory.
FAIL if none of them says that.
