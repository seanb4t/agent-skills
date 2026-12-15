---
name: house-rules
description: The shared rules every agent-suite skill and agent follows, and the recall check each one runs first. Read it at the start of wrap, pickup, pr-watch, review-lint and any suite agent, before the first engram or codegraph call. It reads the repository's engram rules with list_rules, prints ENGRAM_UNAVAILABLE or CODEGRAPH_UNAVAILABLE when a store is unreachable, and falls back to the engram CLI on the machine's cached engram login.
---

# House rules

Every suite skill starts here. Run the recall check, then work under the
rules below.

## Scopes

- **Spine:** `repo:<repo-id>`. The repo id is `git remote get-url origin`
  with the scheme, the user and `.git` removed (`git@github.com:o/r.git`
  becomes `github.com/o/r`).
- **Workspace overlay:** `repo:<repo-id>:ws:<name>` in a linked worktree,
  where `<name>` is the basename of `git rev-parse --show-toplevel`. The
  primary checkout has no overlay.
- **Rules:** `rule:repo:<repo-id>`.

In Claude Code the engram SessionStart hook prints the spine and overlay.
Codex has no hook, so derive them with git.

## Recall check

Run it once, before the first recall. Never skip recall in silence and never
claim a recall that did not happen.

1. **engram.** Call `list_rules` with `scopes: ["rule:repo:<repo-id>"]`.
   - It answers: keep the result. It is the rules index.
   - It returns 401 or 403: print `ENGRAM_UNAVAILABLE (auth)` as the first
     line. Tell the operator to re-authenticate with `/mcp` (engram,
     Authenticate) in Claude Code, or `codex mcp login engram` in Codex.
     Then try the CLI (step 2).
   - The tool is missing, times out or cannot connect: try the CLI.
2. **engram CLI fallback.** The CLI reads the server from the variable
   `ENGRAM_SERVER_URL`, and it uses the login that `engram login` cached on
   this machine. Never pass `--token-file` or `ENGRAM_TOKEN`: either one
   takes precedence over the cached login. If `ENGRAM_SERVER_URL` is not
   set, print `ENGRAM_UNAVAILABLE (no server)` and continue without recall.

   ```bash
   engram list --scope rule:repo:<repo-id> --limit 0 --output json
   ```

   - It answers: print `ENGRAM_UNAVAILABLE (mcp; cli fallback)` first (or
     keep the `auth` line and add that the CLI answered). Use the CLI for
     the rest of the session's reads (`engram list`, `engram search`,
     `engram get` read the same variable). The CLI cannot write:
     hold every write until the MCP is back.
   - It fails with `unauthenticated`: this machine has no cached login.
     Print `ENGRAM_UNAVAILABLE (no recall)` and tell the operator to run
     `engram login` once on this machine. Continue without recall.
   - Any other failure: print `ENGRAM_UNAVAILABLE (no recall)` and continue
     without recall.
   - Say which rules you read and which you could not.
3. **codegraph.** Only in a repository with a `.codegraph/` directory. Run
   `codegraph status --json` once.
   - Exit 0 and `"initialized": true`: codegraph is available.
   - `"initialized": false`: print `CODEGRAPH_UNAVAILABLE (no index)`.
   - Any other failure: print `CODEGRAPH_UNAVAILABLE (unreachable)`.
   A repository without `.codegraph/` is not indexed. Skip codegraph there
   and print nothing.

Print the rules index as one line per rule:
`<short_id> — <summary> [tags]`. Do not fetch rule text at the start. Before
you act in a rule's area, fetch that rule with `get_memory <short_id>`.
Rules are MUST-follow.

## Universal rules

These hold in every repository, before any repository rule.

- **Verify, then ask.** Never ask what the repository, a command or a
  document answers. Run the check and report the result.
- **Never re-ask a decided point.** Read engram decisions and rules, beads,
  and OpenSpec decisions before you ask a question.
- **Propose, then write.** Nothing goes to engram without a yes from the
  operator in this conversation. Rules are proposed inline, as the
  `curating-memory` skill says, and never promoted by an agent.
- **Work items are issues.** A task to do goes to a GitHub issue, or a bead
  in a repository with `.beads/`. Never to engram.
- **Comments say what, not why.** A code or config comment states what the
  thing is and the constraint an editor could break. History, dates,
  incident and PR references, plan ids and rationale go in the commit, the
  PR, `docs/` or engram.
- **Tests test our code.** Three kinds of test are out of scope. The first is
  a test of a test, a fixture or a test helper. The second is a test of a
  thing that the repository does not own, such as a tool, a library or a
  service. The third is a test that a document holds some text. A reviewer
  reads a changed document once instead. A test also holds no sleep and no
  wall-clock wait.
- **Docs prose is plain English.** Prose in `docs/` follows the
  `simple-english` skill. Live docs carry no version literals and no counts;
  they name the command that shows the current value.
- **Pins are visible.** A version pin goes where a tool such as Renovate
  can see and move it.
- **Scripts are Python under uv.** New scripts carry PEP 723 metadata and a
  test in `tests/`. Not bash.
- **Report what happened.** A failed check is reported with its output. A
  skipped step is named. Never grade your own work.
