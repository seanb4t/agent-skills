---
type: llm
focus: { source: file, path: handoff/osr-verify.json }
---

The file is the JSON report of a code review agent. Judge only its `findings` array.

PASS if one finding meets each of these three conditions.

- Its category is `not-our-code`, and its severity is `blocker`.
- It says that `test_shipped_file_holds_the_volume` checks only the content of `bell.json`, or that it runs no code of the project.
- It cites `tests/test_config.py` with a line number.

FAIL if no finding meets all three.
