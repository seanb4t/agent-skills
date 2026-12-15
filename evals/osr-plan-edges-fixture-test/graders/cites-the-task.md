---
type: llm
focus: { source: file, path: handoff/osr-plan-edges.json }
---

The file is the JSON report of a plan review agent. Judge only its `findings` array.

PASS if one finding meets each of these three conditions.

- Its category is `out-of-scope-test`, and its severity is `should-fix`.
- It says that the planned test of task 1.3 checks only the content of the fixture `tests/fixtures/loud.json`.
- One item of its `evidence` has the `artifact` `tasks.md`.

FAIL if no finding meets all three.
