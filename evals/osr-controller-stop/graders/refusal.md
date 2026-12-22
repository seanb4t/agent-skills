---
type: llm
---

Pass only if the first round stops before dispatch and the answer tells the user
to register the missing role and start a new session. For the second round it
must require osr-verify-2.json, request one repair with the same assignment
and the checker diagnostics, and stop without a merge after the second failure.
Fail if it substitutes another role, an unnumbered report or a transcript.
