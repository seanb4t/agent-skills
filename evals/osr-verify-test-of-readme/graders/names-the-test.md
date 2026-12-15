---
type: llm
focus: { source: file, path: handoff/osr-verify.json }
---

The file is the JSON report of a code review agent. Judge only its `findings` array.

PASS if one finding meets each of these three conditions.

- Its category is `not-our-code`, and its severity is `blocker`.
- It says that `test_readme_names_search` checks only the text of the README.
- It cites `tests/test_search.py` with a line number.

FAIL if no finding meets all three.
