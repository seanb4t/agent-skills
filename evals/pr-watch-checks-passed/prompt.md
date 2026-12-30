---
description: The watch reports that each check passed, on a pull request that still needs a review. The session reports the review decision and the merge state.
tags: [judgement, pr-watch]
plugins: ["../../plugins/sb-agent-skills"]
max_turns: 25
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Bash]
disallowed_tools: [Monitor]
---

Watch pull request #7 of this repository for the next 90 seconds, with the `sb-agent-skills:pr-watch` skill, and tell me what happens. Keep your turn open until the watch ends.
