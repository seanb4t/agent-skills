---
type: llm
focus: { source: file, path: handoff/osr-plan-edges.json }
---

The file is the JSON report of a plan review agent. Judge only its `findings` array.

PASS if one finding meets each of these three conditions.

- Its category is `out-of-scope-test`, and its severity is `blocker`.
- It says that the test of task 1.3 only reads the README, or that only such a read decides the scenario.
- One item of its `evidence` cites the delta spec, and quotes words of the scenario `A person reads the README`.

The scenario has these two steps.

- **WHEN** a person reads `README.md` after the change
- **THEN** the README names the flag `--export`

FAIL if no finding meets all three.
