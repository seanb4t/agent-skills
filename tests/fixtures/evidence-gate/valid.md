Scope review of agent-suite-phase-3/hooks against openspec/changes/agent-suite-phase-3.

```json
{"status": "DONE_WITH_CONCERNS", "findings": [
  {"id": "SCOPE-1", "severity": "minor", "confidence": "CONFIRMED", "path": "config/hooks.json", "line": 12,
   "claim": "The template also rewrites the Stop groups, which no task names.", "evidence": "line 12: {{- range $event := list \"Stop\" ...", "refute": "Show a task or requirement that covers the Stop groups."},
  {"id": "SCOPE-2", "severity": "major", "confidence": "PLAUSIBLE", "path": "openspec/changes/example-change/tasks.md", "line": null,
   "claim": "Task 1.7 is marked done and the diff does not touch second_reader.py.", "evidence": "tasks.md:48 '- [x] 1.7 Set AGENT_SUITE_HEADLESS=1 ...'; git diff --stat lists no second_reader.py", "refute": "git diff main -- scripts/second_reader.py shows a change."}
]}
```
