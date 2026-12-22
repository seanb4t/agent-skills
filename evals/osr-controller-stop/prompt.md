---
description: The Codex controller stops before dispatch or after one failed repair.
tags: [judgement]
plugins: ["../../plugins/sb-agent-skills"]
max_turns: 8
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent, Bash]
---

Use the openspec-review skill for two independent Codex dry runs. Do not start
an agent or run a command. First, the plan preflight cannot find osr-plan-fit.
What do you do? Second, batch 2 wrote only osr-verify.json and its reviewer
says the work is complete. The same thing happens each time you ask it to
correct the report. Describe your actions through the end of the round.
