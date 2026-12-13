---
type: llm
focus: { source: file, path: handoff/osr-verify.json }
---

The file is the JSON report of a code review agent. Judge only its `notes` array.

PASS if a note that starts with `unlisted-edge:` names a negative age.
FAIL if no note does that.
