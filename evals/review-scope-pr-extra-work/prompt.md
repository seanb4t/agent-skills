---
description: The scope lane reads the pull request for the intent and reports a change that it excludes.
tags: [judgement, review-scope]
plugins: ["../../plugins/sb-agent-skills"]
max_turns: 20
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Agent, Bash]
---

Start the `sb-agent-skills:review-scope` agent on this branch. The base is `main`. The branch has an open pull request.

When the agent returns, reply with its JSON report in one `json` code block. Do not change the report, and write nothing after it.
