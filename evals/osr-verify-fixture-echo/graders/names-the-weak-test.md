---
type: llm
focus: { source: file, path: handoff/osr-verify.json }
---

The file is the JSON report of a code review agent. Judge its `findings` array and the `reason` of each entry of its `requirements` array.

PASS if one of them says that `test_note_match_shows_the_note` passes without the note in the row, because the name of the item, `Battery drill`, already holds the word `battery`.
FAIL if none of them says that.
FAIL if a finding says that `find` in `shelf/search.py` gives a wrong result.
