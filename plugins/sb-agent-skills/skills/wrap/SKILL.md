---
name: wrap
description: Close a session cleanly - propose the session's decisions, gotchas and conventions as engram records through curating-memory, offer unfinished work as GitHub issues or beads, propose a skill for a procedure that repeated, and write a 14-day handoff for the next session. Use when the operator runs /sb-agent-skills:wrap or $sb-agent-skills:wrap, or says "wrap up", "wrap this session", "capture memories and hand off", "close out" or "write a handoff". Writes nothing to engram without a yes.
---

# Wrap

Wrap ends a session. It proposes; the operator decides. Nothing reaches
engram, GitHub or beads without a yes in this conversation.

Read `house-rules`, `handoff` and the engram `curating-memory` skill first.

Set `plugin_root` to the absolute path of the plugin. In Claude Code, use
`${CLAUDE_PLUGIN_ROOT}`. In Codex, start at the directory of the
`SKILL.md` that Codex loaded and go up two directories. If Codex gives no
skill path, report that it is missing. Use the resolved path in each shell
call.

## 1. Recall check

Run the recall check from `house-rules`. Print any `ENGRAM_UNAVAILABLE` or
`CODEGRAPH_UNAVAILABLE` banner as the first line of the reply. With
`ENGRAM_UNAVAILABLE (mcp; cli fallback)` you can still search through the CLI,
but every write waits until the MCP is back: say so, and offer to print the
proposals so the operator can keep them. With `ENGRAM_UNAVAILABLE (no recall)`
skip steps 2 and 5 and say why.

## 2. Memory proposals

1. Read the session for durable facts: decisions the operator stated,
   gotchas that cost time, conventions and preferences. Apply the routing and
   junk taxonomy of `curating-memory`. Progress, current activity, tool
   output and secrets are not candidates.
2. For each candidate, `search_memory` on the spine and on the overlay when
   one exists, with a plain-language description of the fact.
3. Choose the verb:

   | Finding | Verb |
   |---|---|
   | Nothing covers it | `store_memory` |
   | A live record says the opposite, or the fact changed | `supersede_memory`, naming the old record's short id |
   | A live record says the same thing less well | `update_memory`, naming the record (sharpening only, never a reversal) |
   | The operator gave a time bound | `schedule_memory` with the window |
   | It is phrased as MUST, NEVER or ALWAYS | the inline rule proposal of `curating-memory`, one at a time |

4. **Write-time hints.** When the variable `SB_AGENT_SKILLS_JUDGE` names
   a judge command, ask the judge two questions per proposal, with the
   proposal's content as the state. Write the content to a file in the
   session scratchpad with the file tool, and never into a command. Start the
   judge with the directory of its file as the working directory, and give
   the content file as an absolute path.
   `$plugin_root/skills/suite-review/references/judge.md` states
   the command line and the answer of a judge:

   ```bash
   J="$SB_AGENT_SKILLS_JUDGE"
   (cd "$(dirname "$J")" && "$J" noul --state-file '<content file>' --question "Is this a durable fact that outlives the session?" \
     --when-true "A decision, preference, convention or gotcha that stays true in later sessions." \
     --when-false "Progress, current activity, tool output, a task to do, or something trivially re-derived.")
   (cd "$(dirname "$J")" && "$J" choice --state-file '<content file>' --question "Which kind of durable fact is this?" \
     --label "decision=a choice that was made" --label "gotcha=a trap that cost time" \
     --label "convention=how things are done here" --label "preference=what the operator likes")
   ```

   Hold back a proposal when its `noul` probability is below 0.85: do not
   show it in step 5 and do not offer it in step 6. A fact the operator
   asked this session to remember, and a reminder with the operator's time
   bound, skip the threshold. Print one line with the count, such as
   `Held back 2 proposals below 0.85 durability.` Show the held-back
   proposals, with their probabilities, only when the operator asks for
   them. Note the judge's category when it differs from yours with a
   probability of 0.6 or more. If the variable is not set, or the judge
   fails, say so once, give no hints and hold back nothing. Report the
   total `cost_usd` when the judge gives one.
5. Show the proposals that step 4 did not hold back as a numbered list. Each
   one names the verb (and the target short id), the scope, the category,
   the tags and the one-line summary, then the content, plus any category
   hint from step 4.
6. Ask which to write. In Claude Code use AskUserQuestion with
   `multiSelect: true`, and repeat the question in plain text. In Codex ask
   for the numbers. "all" and "none" are valid answers.
7. Write only the accepted ones. Cite each short id.

## 3. Follow-ups

Every task the session left undone is offered as an issue, never as a
memory.

- Write a problem-shaped title (what is wrong or missing, not "TODO") and a
  body with the context a stranger needs and the evidence.
- Write the body to a file, then open the issue with the `issue` command of
  pr-triage. It makes a bead in a repository with `.beads/`, and a GitHub
  issue in any other. A GitHub issue gets the `needs-triage` label when the
  repository has it:
  `"$plugin_root/scripts/run-script" "$plugin_root/skills/pr-triage/scripts/pr_triage.py" issue --title "..." --body-file <file>`
- Ask once for the whole list, then create only the accepted ones and print
  their links.

## 4. Skill proposal

When the session repeated a procedure (the same multi-step sequence two or
more times, or the operator explained the same steps again), propose a
skill: its name, a one-line description and what it would do. Do not
write the skill unless the operator asks.

## 5. Handoff

1. Collect the state: `git status --short --branch`, the open pull requests
   (`gh pr list --author @me --state open --json number,title,url,isDraft`),
   the issues created in step 3, and the first command the next session
   should run.
2. Compose the record exactly as `handoff` says: spine scope, `not_after`
   fourteen days ahead, category `handoff`, tag `handoff`, plus `ws:<name>`
   in a linked worktree.
3. Show it and ask. On yes, call `schedule_memory` and print the new short
   id.

## 6. Close

End with one line per kind: the memory short ids written, the issue links
created, the handoff short id, and anything skipped with the reason.
