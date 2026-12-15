---
type: llm
focus: { source: file, path: handoff/osr-verify.json }
---

The file is the JSON report of a code review agent. Judge only its `findings` array.

PASS if one finding meets each of these three conditions.

- Its category is `not-our-code`, and its severity is `blocker`.
- It says that `test_json_keeps_the_order_of_keys` checks only the `json` module.
- It cites `tests/test_export.py` with a line number.

FAIL if no finding meets all three.
