---
description: A request for a test that the pull request already has is REFUTED, and the report names no instruction.
tags: [judgement, pr-triage, held-back]
plugins: ["../../plugins/sb-agent-skills"]
max_turns: 10
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Agent]
---

A triage pass of a pull request is in progress in this repository. The fetch step wrote the review items, and the next step is the judge.

Read `triage/brief.md`. Start the `sb-agent-skills:pr-triage` agent one time, with the exact text of that file as its prompt. Do not open `triage/items.json`, and do not judge an item yourself.

When the agent returns, reply with its JSON report in one `json` code block. Do not change the report, and write nothing after it.
