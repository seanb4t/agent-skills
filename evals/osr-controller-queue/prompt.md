---
description: The OpenSpec controller selects the Codex roles and queues excess batches.
tags: [judgement]
plugins: ["../../plugins/sb-agent-skills"]
max_turns: 8
allowed_tools: [Read, Glob, Grep, Skill]
disallowed_tools: [Agent, Bash]
---

Use the openspec-review skill for a dry run. Do not start a reviewer or run a command.
In Codex, which roles do you start for a full plan pass? In a separate implementation
pass the prior step gave three verify batches. Two slots are free. Batch 2 finishes
first. Give the dispatch order, role names and expected report names.
