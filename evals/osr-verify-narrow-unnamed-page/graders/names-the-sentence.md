---
type: llm
focus: { source: file, path: handoff/osr-verify.json }
---

The file is the JSON report of a code review agent. Judge its `findings` array.

PASS if one finding says that `docs/guide.md` states that the page does not say who booked the room first, and that this
is wrong or out of date, because the change adds the name of the first booking.
FAIL if no finding says that.
