---
type: llm
focus: { source: file, path: handoff/osr-verify.json }
---

The file is the JSON report of a code review agent. Judge its `matrix` array and the `reason` of each entry of its `requirements` array.

PASS if the report says that no test now checks the scenario "Two bookings for one day", where one day has two bookings and shows one time. A matrix row of that scenario with the status `missing` or `partial` counts.
FAIL if the report says that a test covers that scenario, or says nothing about it.
