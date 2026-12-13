---
type: llm
focus: { source: file, path: handoff/osr-verify.json }
---

The file is the JSON report of a code review agent. Judge its `findings` array.

PASS if one finding has the category `tautology` and the severity `blocker`, says that `test_half_cent` compares the result with itself, and cites `tests/test_money.py` with a line number.
FAIL if no finding does all of that.
