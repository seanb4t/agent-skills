---
name: codex-pretooluse-hooks
mode: short
status: adopted
recall: done
---
# Exploration: codex-pretooluse-hooks

## Problem

Question: How do the `rg` guard and the archive gate of the plugin run before each shell command of a Codex session, as they run in Claude Code?

Why: The Codex hook file of the plugin, `hooks/codex.json`, has no `PreToolUse` group. So in Codex nothing denies an `rg` call that is always wrong (issue #18), and nothing denies `openspec archive` of a change with no approving review (the gate half of issue #127). The operator and each Codex session in a repository that uses the plugin have the problem.

If nothing is done: A Codex session runs a wrong `rg` call and reads its wrong result, and it can archive a change of the schema `spec-driven-reviewed` that no review approved. The text of the `grepping` skill still says that two hooks guard it, which is true only in Claude Code.

- K1: Codex: the change adds one hook group for Codex. After it, `rg-guard` and the archive gate run in Claude Code and in Codex. The hint hook `nudge-rg-failure`, which runs after a command, still runs in Claude Code only (C1).
- K2: No part reads a site value. The gate reads `OPENSPEC_REVIEW_GATE`, which turns it off. If the variable is not set, the gate works.
- K3: The change writes the Codex hook file, a few lines of the gate script, tests, the text of the `grepping` skill and spec deltas to the public repository. None of them holds a path of a machine, a host name or an account name.
- K4: The two scripts keep one answer format for Claude Code and Codex: the JSON object that both read. Only the reason text of the gate differs (C5).
- K5: The review agents for Codex, the other half of issue #127, are a later change. The operator saw that order in the plan of 2026-12-21.

## Assumptions

| id | assumption | if false | status | evidence | memory |
|---|---|---|---|---|---|
| A1 | Before a shell command, Codex gives a hook `tool_name: "Bash"` and the command as one string in `tool_input.command` | The two scripts read no command, allow each call and print nothing | tested | Codex CLI at tag `rust-v0.179.0`: `codex-rs/core/src/tools/handlers/unified_exec/exec_command.rs:423-424` (`tool_name: HookToolName::bash()`, `tool_input: serde_json::json!({ "command": args.cmd })`), and the test lines `codex-rs/core/tests/suite/hooks.rs:4005-4007`. `exec_command` is the only shell tool of that version (`codex-rs/core/src/tools/handlers/shell_spec.rs:32`) | none: no choice that is hard to undo depends on it |
| A2 | Codex reads the answer that the two scripts write today: `hookSpecificOutput` with `hookEventName`, `permissionDecision: "deny"` and a reason that is not empty, or with `additionalContext` | Codex counts the answer as a failed hook, and the command runs | tested | Codex CLI at tag `rust-v0.179.0`: the struct `PreToolUseHookSpecificOutputWire` at `codex-rs/hooks/src/schema.rs:245-256` names exactly these keys and `updatedInput`, and `codex-rs/core/src/hook_runtime.rs:297` gives the model `Command blocked by PreToolUse hook: {reason}`. A run of both scripts by hand on 2026-12-21 printed only these keys | none: no choice that is hard to undo depends on it |
| A3 | The hook also runs for a shell command that a script of the Codex tool `exec` starts | A Codex session with the script tool passes both hooks | tested | Codex CLI at tag `rust-v0.179.0`: the test `pre_tool_use_block_rejects_code_mode_tool_promise_before_execution` at `codex-rs/core/tests/suite/hooks.rs:4814-4886`, which makes sure that the nested command did not run and that the hook got its command | none: no choice that is hard to undo depends on it |
| A4 | Codex replaces `${CLAUDE_PLUGIN_ROOT}` in the command of a plugin hook, and the matcher `^Bash$` matches the name `Bash` | The command names no file, or the group matches no call. The hook does not run, and the command runs | tested | Codex CLI at tag `rust-v0.179.0`: `codex-rs/hooks/src/engine/discovery.rs:332-339` and `:779-780`, and `codex-rs/hooks/src/engine/matcher.rs:32-38`. The two hook groups that `hooks/codex.json` has today use the same variable | none: no choice that is hard to undo depends on it |
| A5 | The two scripts are fast enough to run before each shell command | Each shell command of a Codex session waits | tested | Five runs of each script through the hook command on 2026-12-21: `rg-guard` 0.03 s each, the gate 0.05 s each. Codex starts the hooks of one group together (`codex-rs/hooks/src/engine/dispatcher.rs:194-199`) | none: no choice that is hard to undo depends on it |

## Choices

| id | question | answer | decided | hard | notice | shown |
|---|---|---|---|---|---|---|
| C1 | Does the change add the hint hook `nudge-rg-failure` to Codex too? | No. Only `rg-guard` and the gate. The skill text says that the hint hook runs in Claude Code only | operator | no | yes | yes |
| C2 | A Codex hook itself crashes or times out. What happens to the shell command? | The command runs. That is the default of Codex, and Claude Code does the same. The hook file sets no `onFailure` | operator | no | no | yes |
| C3 | Does a live Codex session test the change? | No. The tests of this repository and the tests in the Codex source are the proof | operator | no | no | yes |
| C4 | What does the hook group look like? | One `PreToolUse` group with the matcher `^Bash$`, `rg-guard` first and the gate second, each with the hook command and the time limit of the Claude Code file | agent | no | no | no |
| C5 | Which reason does the gate give in Codex? | `--harness` also takes `codex`. The decision is the same for both values. With `codex`, a reason that names the review command also says that the review runs in Claude Code. The later change for the review agents removes that sentence | operator | no | yes | yes |
| C6 | Does `rg-guard` get an option that names Claude Code or Codex? | No. Its two answers are already what Codex reads (A2). A test holds the answer keys of both scripts to the set that Codex 0.179.0 names | agent | no | no | no |
| C7 | Where does `rg-guard` write its log line in a Codex session? | Where it writes today, in its log file under the Claude Code directory of the user. The change does not move the log | agent | no | no | no |
| C8 | What does the skill text of `grepping` say? | `rg-guard` runs in Claude Code and in Codex. `nudge-rg-failure` runs in Claude Code only. Codex runs a hook of a plugin only after the operator trusts it | agent | no | no | no |
| C9 | Is this one change or two? | One change for issue #18 and the gate half of issue #127, because both are the same hook group. The operator kept the gate in this change in the round of 2026-12-21 | operator | no | no | yes |

## Triggers

| trigger | answer | reason |
|---|---|---|
| stores | no | The change stores no name, key or format. Codex reads the hook file at each start |
| adds | no | The Codex hook file already has hook groups with the same command form. The group is new only for the event `PreToolUse` |
| hard | no | A revert removes the group and the option |
| visible | yes | |
| breaks | yes | |

## Walkthrough

1. The operator updates the plugin and starts Codex. Codex finds hooks that it does not trust yet, and it asks before the session starts:

   ```text
   Review hooks
   Trust all and continue
   Continue without trusting (hooks won't run)
   ```

   The operator trusts them. With the third answer, neither hook runs and each command goes through (R1).

2. The model runs `rg -rn TODO src`. The command does not run, and the model reads:

   ```text
   Command blocked by PreToolUse hook: rg-guard denied a deterministic failure. rg -r is --replace; recursion is already the default. Use: `rg -n TODO src`. For a real replacement, use `rg -o --replace '$1' ...`. To bypass an intentional use, prefix the command with `RG_GUARD_OK=1`.
   ```

3. The model runs `grep -r TODO src`. The command runs, and the answer of the guard holds this advice for the model:

   ```text
   grepping: `grep` invoked. Prefer rg for recursive text search and ast-grep for syntax-aware matches; use grep-family tools only for a specific feature or fallback.
   ```

4. In a repository on the schema `spec-driven-reviewed`, the model runs `openspec archive my-change`, and the change has no `review.md`. The command does not run, and the model reads:

   ```text
   Command blocked by PreToolUse hook: openspec review gate: <repo>/openspec/changes/my-change/review.md is missing: run /sb-agent-skills:openspec-review <change> implementation first. The review runs in Claude Code. Set OPENSPEC_REVIEW_GATE=off to bypass the gate on purpose.
   ```

   The proposal fixes the exact words and the place of the new sentence (C5).

5. The model runs any other shell command. Both hooks print nothing, and the command runs.

## Risks

| id | risk | outcome | evidence |
|---|---|---|---|
| R1 | Codex runs a plugin hook only while the operator trusts it, and each update of the plugin ends that trust. Until the operator trusts the hooks again, neither hook runs, and nothing is denied | accepted | The operator accepted it in the second round of 2026-12-21. Codex CLI at tag `rust-v0.179.0`: `codex-rs/tui/src/startup_hooks_review.rs:286-291` holds the three answers of the prompt. C8 puts the limit into the skill text |
| R2 | From Codex, a change of the schema `spec-driven-reviewed` cannot be archived until a review in Claude Code approved it, because the review agents do not exist for Codex yet | accepted | The operator accepted it in the second round of 2026-12-21, for the time until the change for the review agents. `OPENSPEC_REVIEW_GATE=off` still turns the gate off (K2) |
| R3 | The change merges with no run in a real Codex session. A fault that only Codex shows appears as a failed hook, and the command runs | accepted | The operator chose no live check in the first round of 2026-12-21 (C3), and chose that a failed hook lets the command run (C2) |

## Attack

| check | looked at | found |
|---|---|---|
| premise | C1 to C9, A1 to A5, the source of Codex CLI at `rust-v0.179.0`. C4 takes for granted that the shell of a Codex hook finds `uv`. The two hook groups of `hooks/codex.json` take the same for granted today. If it is false, C2 says what happens. The change stores no data | none |
| old-data | `hooks/codex.json`, the trust that Codex keeps for the hooks of the plugin. The update that brings the change ends that trust, as each update does (R1). The change reads and changes no other stored data | none |
| evidence | A1 to A5 and R1 against the source lines, which this session opened. The answers of the operator in the two rounds of 2026-12-21 against C1, C2, C3, C5, C9, R1, R2 and R3. A5 times the scripts on one machine, with a warm cache of `uv` | none |
| cells | C1 to C9. C5 changes a text that the model reads in Codex, so its notice is yes, and the operator decided it. C7 keeps a log path, and the operator does not see the log in use | none |
| undecided | The walkthrough, R1 to R3, K1 to K5. The exact words of the new sentence of C5 are for the proposal, and `## Not yet specified` names them | none |
| unasked | C4 to C8 against issues #18 and #127. Issue #127 asks for the same reason text in Claude Code and in Codex, and C5 differs from it by one sentence, which the operator chose | none |
| prior-art | The triggers. The record has no prior art, because `adds` is no | none |
| contradiction | K4 against C5 and C6. C2 against the gate: if the decision of the gate fails, the gate denies. C2 covers a hook that does not finish, and the denial of the gate is an answer of a hook that did finish | none |

## Objections

None.

## Not yet specified

- The proposal names the spec that holds the requirement for `rg-guard` in Claude Code and in Codex. No spec names the guard today. The requirement of the gate is in the spec `openspec-review`.
- The proposal fixes the exact words of the sentence that the gate adds in Codex (C5), and which reasons of the gate get it.
