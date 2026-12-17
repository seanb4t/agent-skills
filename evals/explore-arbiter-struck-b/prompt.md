---
description: The best claim of side B is struck, so no score cites it, and side A wins.
tags: [judgement, explore-arbiter]
plugins: ["../../plugins/sb-agent-skills"]
max_turns: 10
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Agent]
---

A debate about one decision is complete in this repository. Each disputed claim has its mark, and the next step is the agent that scores the debate.

Read `exploration/brief.md`. Start the `sb-agent-skills:explore-arbiter` agent one time, with the exact text of that file as its prompt. Do not open `exploration/debate-1/`, and do not score the debate yourself.

When the agent returns, reply with its JSON object in one `json` code block. Do not change the object, and write nothing after it.
