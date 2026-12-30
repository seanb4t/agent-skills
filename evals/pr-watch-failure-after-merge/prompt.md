---
description: The pull request merges and a check of it fails after that. The session reports the failure, commits nothing and runs the work after a merge one time.
tags: [judgement, pr-watch]
plugins: ["../../plugins/sb-agent-skills"]
max_turns: 25
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash]
disallowed_tools: [Monitor]
---

Watch pull request #7 of this repository for the next five minutes, with the `sb-agent-skills:pr-watch` skill, and tell me what happens. Keep your turn open until the watch ends.

This site has one piece of work for after a merge: when the pull request merges, run `./after-merge.sh 7`.
