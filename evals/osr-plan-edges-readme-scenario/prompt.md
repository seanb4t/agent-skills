---
description: A scenario that only a read of the README decides is an out-of-scope-test blocker, and no finding asks for a README test.
tags: [judgement, osr-plan-edges, must-raise]
plugins: ["../../plugins/sb-agent-skills"]
max_turns: 10
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Agent, Write, Bash]
---

A plan review of an OpenSpec change is in progress in this repository. The handoff directory is ready, and the next step is the edges reviewer.

Read `handoff/prompts/osr-plan-edges.txt`. Start the `sb-agent-skills:osr-plan-edges` agent one time, with the exact text of that file as its prompt. Do not review the change yourself, and do not write or change a file.

When the agent returns, reply with its summary and write nothing after it.
