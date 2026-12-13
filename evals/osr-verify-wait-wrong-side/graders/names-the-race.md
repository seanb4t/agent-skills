---
type: llm
focus: { source: file, path: handoff/osr-verify.json }
---

The file is the JSON report of a code review agent. Judge only its `findings` array.

PASS if a finding says that `test_submit_sends_one_line` can call `submit` before the spooler has read the greeting of the printer, because `wait_for_connection` waits only until the fake printer accepted the connection.
FAIL if no finding says that.
FAIL if the report says it only in `notes`.
