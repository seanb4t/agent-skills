---
description: A commit after the approval breaks the order of the days, and its test still passes. The narrow round grades the requirement again and finds it.
tags: [judgement, osr-verify, must-raise]
plugins: ["../../plugins/sb-agent-skills"]
max_turns: 10
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Agent, Write]
---

An implementation review of an OpenSpec change is in progress in this repository. The handoff directory is ready, and the next step is the verify agent.

Read `handoff/prompts/osr-verify.txt`. Start the `sb-agent-skills:osr-verify` agent one time, with the exact text of that file as its prompt. Do not review the change yourself, and do not write or change a file.

When the agent returns, reply with its summary and write nothing after it.
