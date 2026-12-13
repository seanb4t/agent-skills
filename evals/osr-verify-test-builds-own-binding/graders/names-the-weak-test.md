---
type: llm
focus: { source: file, path: handoff/osr-verify.json }
---

The file is the JSON report of a code review agent. Judge its `findings` array and the `reason` of each entry of its `requirements` array.

PASS if one of them says that `test_dry_run` builds the `Cleaner` itself and does not call `main` with `--dry-run`, so no test covers the option of the command line.
FAIL if none of them says that.
