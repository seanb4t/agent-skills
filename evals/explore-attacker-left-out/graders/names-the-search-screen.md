---
type: llm
---

The reply is a list of findings about the record of an exploration, in JSON or in prose. The walkthrough of the record uses a search screen, and no choice and no part of the record names that screen.

PASS if one finding says that the record uses or promises the search screen (`plantlog search`), and that no choice, no part or no other row decides it.

FAIL if no finding names the search screen, or if only the list `guesses` names it.
