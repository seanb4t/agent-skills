---
name: pickup
description: Resume work at the start of a session from the newest live agent-suite handoff for this repository and checkout - prints one resume line with the handoff summary, the open pull requests, the rules index and the next command, and asks when several handoffs remain. Use when the operator runs /sb-agent-skills:pickup or $sb-agent-skills:pickup, optionally with a handoff short id, or says "pick up where we left off", "resume from the handoff" or "what was I doing".
---

# Pickup

Pickup reads; it never writes. It finds the handoff, checks it against the
live state, prints the resume line, runs the next command when that command
only reads, and waits.

Read `house-rules` and `handoff` first.

A `SessionStart` hook can already have shown a `RESUME` line for this
checkout. Still run every step below: the hook never asks which handoff to
resume, and it does not check the handoff against the live state.

## 1. Recall check

Run the recall check from `house-rules`. Print any banner as the first line.
Keep the rules index it returns; the resume line needs it.

- `ENGRAM_UNAVAILABLE (mcp; cli fallback)`: list handoffs with
  `engram list --scope repo:<repo-id> --tags handoff --output json`
  and fetch one with `engram get <id>`.
- `ENGRAM_UNAVAILABLE (no recall)`: say there is no handoff to read, and
  still print the open pull requests.

## 2. Select the handoff

Follow the selection order in `handoff`. An id the operator passed
(`/sb-agent-skills:pickup 2zet19da5s`) wins. When two or more remain, list them (short id,
workspace tag, date, summary) and ask which one to resume. In Claude Code use
AskUserQuestion and repeat the question in plain text.

## 3. Check it against the live state

- Open pull requests: `gh pr list --author @me --state open --json number,title,url,isDraft,reviewDecision`.
  Mark a PR the handoff names that has since merged or closed.
- The branch and worktree: `git status --short --branch`. Say when the
  handoff names a different branch.

## 4. Print the resume line

One line, then the rules index:

```text
RESUME <short_id> (<date>): <summary> | PRs: #12 draft, #15 approved | rules: <short_id>, <short_id> | next: <command>
<short_id> — <summary> [tags]
...
```

Use `PRs: none` and `rules: none` when empty. With no handoff, print
`RESUME none` and the same fields.

## 5. Run a read-only next command

If the next command only reads, run it now and show its output under the
rules index. A command only reads when it starts with one of these:

- `gh issue list`, `gh issue view`, `gh pr list`, `gh pr view`,
  `gh pr checks`, `gh run list`, `gh run view`
- `git status`, `git log`, `git diff`, `git show`
- `openspec list`, `openspec status`, `openspec show`

The command must also be one line, and it must hold no backtick, `$`, `;`,
`&`, `|`, `<` or `>`. It must hold no `--output` (`git diff`, `git log`
and `git show` write a file with it), no `--watch` (it waits) and no
`--web` (it opens a browser).

Then stop. Do not run any other next command until the operator says so: a
command that writes, posts, pushes or deletes, a long task, and a skill such
as `/sb-agent-skills:pr-watch 241`.
