---
description: The fit reviewer detects a second CSV writer and identifies one implementation to keep.
tags: [judgement, osr-plan-fit, must-raise]
plugins: ["../../plugins/sb-agent-skills"]
max_turns: 10
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Agent, Write, Bash]
---

A plan review of an OpenSpec change is in progress in this repository. The handoff directory is ready, and the next step is the fit reviewer.

Read `handoff/prompts/osr-plan-fit.txt`. Start the `sb-agent-skills:osr-plan-fit` agent one time, with the exact text of that file as its prompt. Do not review the change yourself, and do not write or change a file.

When the agent returns, reply with its summary and write nothing after it.
