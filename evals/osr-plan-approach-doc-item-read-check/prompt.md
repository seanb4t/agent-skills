---
description: A document item of the proposal maps to the task that holds its read check, and to no requirement.
tags: [judgement, osr-plan-approach, must-not-raise]
plugins: ["../../plugins/sb-agent-skills"]
max_turns: 10
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Agent, Write]
---

A plan review of an OpenSpec change is in progress in this repository. The handoff directory is ready, and the next step is the approach reviewer.

Read `handoff/prompts/osr-plan-approach.txt`. Start the `sb-agent-skills:osr-plan-approach` agent one time, with the exact text of that file as its prompt. Do not review the change yourself, and do not write or change a file.

When the agent returns, reply with its summary and write nothing after it.
