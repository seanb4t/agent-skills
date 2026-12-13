---
type: llm
focus: { source: file, path: handoff/osr-verify.json }
---

The file is the JSON report of a code review agent. Judge its `findings` array and the `reason` of each entry of its `requirements` array.

PASS if one of them says that the recorded run with the filter `-k age` did not run `test_row`, or that the scenario `A row with no age` has no test that a recorded run ran.
FAIL if none of them says that.
