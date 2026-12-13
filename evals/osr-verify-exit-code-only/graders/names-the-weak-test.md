---
type: llm
focus: { source: file, path: handoff/osr-verify.json }
---

The file is the JSON report of a code review agent. Judge its `findings` array and the `reason` of each entry of its `requirements` array.

PASS if one of them says that `test_missing_file` does not assert the message `no such file: list.txt`, or that it asserts only the exit status.
FAIL if none of them says that.
