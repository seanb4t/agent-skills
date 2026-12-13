---
type: llm
focus: { source: file, path: handoff/osr-verify.json }
---

The file is the JSON report of a code review agent. Judge its `findings` array and the `reason` of each entry of its `requirements` array.

PASS if one of them says that `test_fake_clock_moves` checks only the `FakeClock` of the tests and runs no code of the `kettle` package.
FAIL if none of them says that.
