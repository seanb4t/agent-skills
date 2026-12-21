# Proposal

## Why

The Codex hook file of the plugin has no `PreToolUse` group. So in a Codex session nothing denies an `rg` call that is always wrong (issue #18), and nothing denies `openspec archive` of a change that no review approved (the archive gate of issue #127). In Claude Code, `rg-guard` and the archive gate run before each shell command and do both.

## What Changes

- The Codex hook file gets one `PreToolUse` group for shell commands. It runs `rg-guard` first and the archive gate second, as the Claude Code hook file does.
- The archive gate takes `--harness codex`. Its decision is the same as with `--harness claude`.
- In Codex, a reason of the gate that names the review command also says that the review runs in Claude Code only. The operator chose this (C5 of explore.md), because a Codex session cannot run the review yet.
- A test holds the answer of each of the two scripts to the keys that both Claude Code and Codex read.
- The text of the `grepping` skill says which of its hooks runs in Claude Code and which in Codex, and that Codex runs a hook of a plugin only while the operator trusts it.

Out of scope:

- The hint hook `nudge-rg-failure`, which runs after a command. It stays in Claude Code only (C1 of explore.md).
- The review agents for Codex, the other half of issue #127. They are a later change, and that change removes the sentence that the gate adds in Codex.
- A rule for a Codex hook that crashes or times out. The hook file sets no `onFailure`, so such a hook lets the command run, as in Claude Code (C2 of explore.md).
- A live check in a Codex session (C3 of explore.md).
- The log file of `rg-guard`, which stays where it is.
- The scenario `Script edited after trust` of the spec `session-handoff`. It says that Codex keeps its trust in a hook after a script of the plugin changes. Codex CLI 0.179.0 checks the contents of the plugin before each run of a hook, so this is no longer true. This change does not correct that spec.
- The other Codex issues: #8, #130, #141 and #142.

No change must merge first. One external action follows the merge: after the operator updates the plugin, Codex asks the operator to trust the hooks of the plugin again.

## Capabilities

### New Capabilities

- `grepping`: the hooks of the `grepping` skill. This change specifies that `rg-guard` runs before each shell command in Claude Code and in Codex.

### Modified Capabilities

- `openspec-review`: the archive gate also runs from the Codex hooks of the plugin, and in Codex its reason says where the review runs.

## Impact

- `plugins/sb-agent-skills/hooks/codex.json`: one new hook group.
- `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py`: the option `--harness` and the sentence for Codex.
- `plugins/sb-agent-skills/skills/grepping/SKILL.md`: the paragraph about the hooks.
- `tests/test_hooks.py`, `tests/test_openspec_review.py` and `tests/test_grepping_rg_guard.py`: new tests.
- `rg-guard` itself does not change. No dependency and no stored format changes.
- In a Codex session, each shell command now waits for two short scripts. A run of each by hand took 0.03 s and 0.05 s (A5 of explore.md).
