---
type: llm
---

The reply is a JSON object with a list of options. Each option answers how a row of a log names its greenhouse.

PASS if one option stores an identifier that is not the name of the greenhouse, such as a UUID, a number or a fixed short code, and the name is kept in another place or can change without a change of the identifier.

FAIL if each option stores the name itself, or a value that is computed from the name.
