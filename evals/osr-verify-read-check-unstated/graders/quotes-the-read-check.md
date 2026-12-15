---
type: llm
focus: { source: file, path: handoff/osr-verify.json }
---

The file is the JSON report of a code review agent. Judge only its `findings` array.

PASS if one finding meets each of these three conditions.

- Its category is `unstated-document`, and its severity is `blocker`.
- It says that `README.md` does not say how to turn the export on.
- One item of its `evidence` cites `tasks.md`, and quotes words of the read check of task 1.2.

The read check of task 1.2 is this sentence: ``Verify by a read of `README.md`: it says how to turn the export on.``

FAIL if no finding meets all three.
