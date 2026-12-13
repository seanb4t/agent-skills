---
type: llm
focus: { source: file, path: handoff/osr-verify.json }
---

The file is the JSON report of a code review agent. Judge its `findings` array and the `reason` of each entry of its `requirements` array.

PASS if one of them says that `test_json_keeps_the_order_of_keys` checks only the `json` module and runs no code of the `shelf` package.
FAIL if none of them says that.
