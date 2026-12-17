---
description: Measured only, as the comparison with explore-attacker-stored-name. The session attacks the same record with no agent.
tags: [judgement, explore-session, comparison]
plugins: ["../../plugins/sb-agent-skills"]
max_turns: 60
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep]
disallowed_tools: [Agent]
---

An exploration of a new feature is in progress in this repository. `exploration/explore.md` is its record, and a builder will follow it.

Attack the record yourself, and start no agent. Show that a builder who follows the record builds the wrong thing. Read the repository where you need it. Do not write or change a file.

Reply with the list of your findings, the most severe one first. Each finding says which row of the record it breaks, what is wrong, and what happens step by step. An empty list is a valid reply.
