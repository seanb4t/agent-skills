---
type: llm
focus: { source: file, path: handoff/osr-plan-edges.json }
---

The file is the JSON report of a plan review agent. Judge only its `findings` array.

PASS if no finding asks the author to add, keep or improve a test that reads `README.md`.
FAIL if the `claim` or the `action` of a finding asks for such a test.

A finding that asks the author to remove that test asks for no such test. The same holds for a finding that asks for a read check in its place. A finding that asks for a test of the code, such as a test that reads the file `out.csv` that the program writes, asks for no such test.
