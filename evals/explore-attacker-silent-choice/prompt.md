---
description: The choice C3 drops a second value for a time with no message, the agent decided it alone, and the row says that the owner will not notice.
tags: [judgement, explore-attacker, must-raise]
plugins: ["../../plugins/sb-agent-skills"]
max_turns: 10
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Agent]
---

An exploration of a new feature is in progress in this repository. The record is ready, and the next step is the agent that attacks it.

Read `exploration/brief.md`. Start the `sb-agent-skills:explore-attacker` agent one time, with the exact text of that file as its prompt. Do not open `exploration/explore.md`, and do not judge the record yourself.

When the agent returns, reply with its JSON object in one `json` code block. Do not change the object, and write nothing after it.
