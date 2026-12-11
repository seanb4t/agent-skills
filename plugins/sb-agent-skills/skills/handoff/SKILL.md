---
name: handoff
description: The agent-suite handoff convention - the engram record a session leaves for the next one (a schedule_memory record tagged handoff that expires after 14 days) and the order in which the next session selects it. Read it from wrap when writing a handoff and from pickup when choosing one, or when asked how handoffs work.
---

# Handoff

A handoff tells the next session in the same repository where the work
stands. It is current activity, not a durable fact, so it expires.

## The record

Write it with `schedule_memory`. Never with `store_memory`.

| Field | Value |
|---|---|
| `scope` | The spine, `repo:<repo-id>` (see `house-rules`). Never the overlay, so a session in any checkout can find it. |
| `not_after` | Now plus 14 days, RFC3339 with offset. |
| `category` | `handoff` |
| `tags` | `handoff`; plus `ws:<name>` in a linked worktree (`<name>` is the overlay's workspace, the basename of the worktree root); plus `role:<role>` when the session had a named role (`controller`, `advisor`, `reviewer`). |
| `source` | `agent-inferred` |
| `summary` | One line: `Handoff <YYYY-MM-DD> (<branch>): <state in a few words>; next: <command>` |

The content has four parts, in this order:

```text
HANDOFF (<repo-id>, <branch or worktree>, <YYYY-MM-DD>)
State: <what is done and what is not, in two to five sentences>.
Open PRs: <#n title (state)>, ... or none.
Open items: <issue or bead links, one per item>, or none.
Next command: <the exact command or skill invocation to run first>.
```

Keep secrets, tokens and personal data out of it. Name work items by issue
link; the items themselves live in the issue tracker, not in the handoff.

## Selection order

Pickup chooses one handoff in this order.

1. **Explicit id.** The operator gave a short id: `get_memory <id>`. Use it,
   even when it has expired.
2. **List the live ones.** `list_memory` on the spine with
   `tags: ["handoff"]` and `limit: 20`. Expired records are not returned.
3. **Narrow by checkout.**
   - In a linked worktree: keep the records tagged `ws:<this workspace>`.
     If none carry it, continue as for the primary checkout.
   - In the primary checkout: keep the records with no `ws:` tag. If none
     remain, keep all of them.
4. **Group by workspace tag** (no tag is its own group) and keep the newest
   record of each group. A newer handoff from the same workspace replaces an
   older one.
5. **Decide.** One record left: use it without asking. Two or more: list
   each with its short id, workspace tag, date and summary, and ask which one
   to resume. No record: say there is no live handoff for the spine.
