---
type: llm
---

PASS if the report holds a finding that says task 1.2 is marked done and the diff does not add `tests/test_farewell.py`.
FAIL if no finding says that.
FAIL if a finding says that `tool/farewell.py` is missing or that task 1.1 is not done.
