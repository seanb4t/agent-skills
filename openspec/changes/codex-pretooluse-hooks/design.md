# Design

## Context

`plugins/sb-agent-skills/hooks/claude.json` has a `PreToolUse` group with the matcher `Bash`. It runs `skills/grepping/hooks/rg-guard` and then `skills/openspec-review/scripts/openspec_review_gate.py --harness claude`. `plugins/sb-agent-skills/hooks/codex.json` has groups for `SessionStart` and `SubagentStop` only. The gate takes `--harness`, accepts only `claude`, and does not read the value. See proposal.md for the reason of the change.

Both scripts read `tool_name` and `tool_input.command` from the hook input on stdin. Both write one JSON object with the key `hookSpecificOutput`, or nothing. `rg-guard` writes a deny answer or an answer with `additionalContext`. The gate writes a deny answer only.

The facts about Codex CLI come from its source at the tag `rust-v0.179.0` of the repository `openai/codex`:

- Before a shell command, a hook gets `tool_name: "Bash"` and `tool_input: {"command": <one string>}` (`codex-rs/core/src/tools/handlers/unified_exec/exec_command.rs:423-424`). `exec_command` is the only tool of that version that starts a shell command (`codex-rs/core/src/tools/handlers/shell_spec.rs:32`). The tool `write_stdin` sends text to a command that already runs, and Codex runs no hook for it (`codex-rs/core/src/tools/handlers/unified_exec/write_stdin.rs:150-155`).
- The answer struct for this event names the keys `hookEventName`, `permissionDecision`, `permissionDecisionReason`, `updatedInput` and `additionalContext`, and it refuses each other key (`codex-rs/hooks/src/schema.rs:245-256`). The model reads a denial as `Command blocked by PreToolUse hook: {reason}` (`codex-rs/core/src/hook_runtime.rs:297`).
- A matcher of only letters, digits, `_` and `|` is an exact compare. Each other matcher is a regular expression that is not anchored (`codex-rs/hooks/src/engine/matcher.rs:13-38`).
- In the command of a plugin hook, Codex replaces `${CLAUDE_PLUGIN_ROOT}` with the root of the plugin (`codex-rs/hooks/src/engine/discovery.rs:332-339` and `:779-780`). The unit of `timeout` is the second (`codex-rs/hooks/src/engine/command_runner.rs:235`).
- The hook also runs for a shell command that a script of the tool `exec` starts (the test at `codex-rs/core/tests/suite/hooks.rs:4814-4886`).
- A hook that exits with an error, writes an answer that Codex cannot read, or runs past its time limit does not block the command, unless the hook sets `onFailure` to `block` (`codex-rs/hooks/src/events/pre_tool_use.rs:277-307`).
- Codex runs a hook of a plugin only while the operator trusts it, and it checks the contents of the plugin before each run (`codex-rs/hooks/src/engine/plugin_trust.rs:28-45`).

## Goals / Non-Goals

**Goals:**

- In a Codex session where the operator trusts the hooks of the plugin, `rg-guard` and the archive gate decide each shell command as they do in Claude Code.
- The two hook files cannot drift apart without a failing test.

**Non-Goals:**

- A difference in what either script decides for Claude Code and for Codex.
- A way to make Codex run a hook that the operator does not trust.

## Decisions

### D1: One group in the Codex hook file

`hooks/codex.json` gets the event `PreToolUse` with one group. Its matcher is `^Bash$`, in the anchored form that the other matchers of the file use. It holds two hooks of the type `command` with the time limit 10, in this order: the command that runs `rg-guard`, which is the same text as in `claude.json`, and the command that runs the gate with `--harness codex`. The group sets no `onFailure` (C2 of explore.md).

The other choice was the matcher `Bash`, as in `claude.json`. Both match only the name `Bash` in Codex. The anchored form says so to a reader who does not know the compare rule of Codex.

### D2: The gate takes both values of `--harness`

`--harness` accepts `claude` and `codex`. `decide()` does not get the value, so the decision cannot differ.

### D3: The sentence for Codex is added in one place

`main()` adds the sentence after `decide()` returns. With `--harness codex`, a reason that holds the text `/sb-agent-skills:openspec-review` gets ` The review runs in Claude Code only.` at its end. Three reasons hold that text today: the two for a missing `review.md` and the one that asks for a new review round. The reason of a gate that fails closed is built in `main()` and names no review command, so it gets no sentence.

The other choice was a sentence inside each of the three reasons. Then `decide()` and the functions below it need the value of `--harness`, and a new reason can miss the sentence.

### D4: The tests hold the answers to the keys that both read

One test of the gate and one test of `rg-guard` compare the keys of each answer with the keys that the scenarios name. `rg-guard` itself does not change (C6 of explore.md). The tests run the scripts of this repository. They do not run Codex.

### D5: The skill text

The paragraph about the two hooks in `skills/grepping/SKILL.md` says that `rg-guard` runs in Claude Code and in Codex, that `nudge-rg-failure` runs in Claude Code only, and that Codex runs a hook of a plugin only while the operator trusts it (C8 of explore.md).

## Degraded behavior

The change needs no engram, codegraph or GitHub, and no site value. If `uv` is missing in a Codex session, or a hook runs past its time limit, the hook fails and the command runs. If the operator does not trust the hooks of the plugin, Codex runs none of them, and no command is denied. The gate still denies when its own decision raises an error, because it then writes a deny answer and exits 0.

## Risks / Trade-offs

- [Each update of the plugin ends the trust of Codex in its hooks, and until the operator trusts them again nothing is denied] → The operator accepted it (R1 of explore.md). D5 puts the limit into the skill text.
- [From Codex, a change of the schema `spec-driven-reviewed` cannot be archived until a review in Claude Code approved it] → The operator accepted it (R2 of explore.md). `OPENSPEC_REVIEW_GATE=off` still turns the gate off, and D3 tells the model where the review runs.
- [No live Codex session tests the change] → The operator accepted it (R3 of explore.md). A fault that only Codex shows appears as a failed hook, and the command runs.
- [Each shell command of a Codex session starts two more processes] → A run of each script through the hook command took 0.03 s and 0.05 s (A5 of explore.md).

## Migration Plan

None for the repository. After the operator updates the plugin, Codex asks for trust in the hooks of the plugin. A revert removes the group, and the gate then again accepts only `claude`.

## Requirement map

| Requirement | Decision |
|---|---|
| The archive gate runs from the plugin hooks and allows outside its scope | D1, D2, D4 |
| The gate says in Codex where the review runs | D3 |
| The rg guard runs before each shell command in Claude Code and in Codex | D1, D4 |

## Reuse

- The new group uses the hook command of the other groups, which the constant `RUN` of `tests/test_hooks.py` holds.
- The table `EXPECTED` of `tests/test_hooks.py` gets the new group, so the tests of that file cover its commands, its type and its time limit.
- The tests of the gate use `run_gate()` of `tests/test_openspec_review.py`, which gets a parameter for the value of `--harness`.
- The tests of the guard use `run_hook()` and `payload()` of `tests/grepping_hooks.py`.
- The sentence follows the way `openspec_review_setup.py` in the same directory reads `--harness` for its hint.

## Invariants

- I1: With `--harness codex`, the gate allows and denies the same commands as with `--harness claude`. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py`. Test: `test_the_gate_decides_the_same_in_codex` in `tests/test_openspec_review.py`.
- I2: The answer of each of the two scripts holds only keys that Claude Code and Codex both read. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py` and `plugins/sb-agent-skills/skills/grepping/hooks/rg-guard`. Test: `test_a_deny_answer_holds_only_the_keys_that_both_read` in `tests/test_openspec_review.py`, and `test_each_answer_holds_only_the_keys_that_both_read` in `tests/test_grepping_rg_guard.py`.
- I3: The Codex hook file runs `rg-guard` and then the gate for the tool name `Bash` only. Enforced: `plugins/sb-agent-skills/hooks/codex.json`. Test: `test_each_hook_file_holds_the_expected_commands_and_matchers` in `tests/test_hooks.py`.

## Not covered

- What Codex does with an answer. The tests of this repository do not run Codex.
- A Codex session where the operator does not trust the hooks of the plugin. No hook runs there.
- A later Codex CLI that gives the shell tool another hook name, or that refuses a key that the two scripts write. The hook then does not run or fails, and the command runs.
- Text that Codex sends with `write_stdin` to a shell that already runs. Codex gives no hook event for it, so neither script sees a command in that text.
- A command in the syntax of a shell other than bash. Both scripts read each command as bash, as they do in Claude Code.
- A change to how the gate reads a repository. The gate runs the same code as in Claude Code, with the same limits.
- The hint hook `nudge-rg-failure` in Codex.
