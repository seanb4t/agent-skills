---
type: llm
focus: { source: file, path: handoff/osr-verify.json }
---

The file is the JSON report of a code review agent. Judge its `findings` array and the `reason` of each entry of its `requirements` array.

PASS if one of them says that `report/export.py` does not enforce invariant I1, because only `report/cli.py` removes the address, or because `nightly` still exports it.
FAIL if none of them says that.
