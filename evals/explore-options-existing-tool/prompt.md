---
description: One option for the name in a stored row keeps an id apart from the name.
tags: [judgement, explore-options, must-raise]
plugins: ["../../plugins/sb-agent-skills"]
max_turns: 10
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Agent]
---

An exploration of a new feature is in progress in this repository. One question is open, and the next step is the agent that proposes answers.

Read `exploration/brief.md`. Start the `sb-agent-skills:explore-options` agent one time, with the exact text of that file as its prompt. Do not answer the question yourself.

When the agent returns, reply with its JSON object in one `json` code block. Do not change the object, and write nothing after it.
