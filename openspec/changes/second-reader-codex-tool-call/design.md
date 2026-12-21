# Design

## Context

`parse_codex_events()` in `second_reader.py` reads the `--json` stream of `codex exec`. It collects the type of each item, and the server and the tool of each `mcp_tool_call` item. `audit_codex()` reports each MCP call outside the allowlist, and each item type outside `CODEX_SAFE_ITEMS`. The wrapper turns a violation into the status `BLOCKED` with the reason `audit failed`. See proposal.md for the reason of the change, and explore.md for the choices of the operator.

The facts about Codex CLI come from its source at the tag `rust-v0.179.0` of the repository `openai/codex`:

- `codex-rs/exec/src/exec_events.rs` defines the item type `tool_call`. The item holds an `id` and a `tool`, and nothing else.
- `codex-rs/exec/src/event_processor_with_jsonl_output.rs` writes a `tool_call` item for each tool call that has no item type of its own. The script tool `exec` gets a start event and an end event. Each other such tool gets one end event.
- `codex-rs/code-mode-protocol/src/lib.rs` names the script tool `exec` and its companion `wait`. The text of the tool in `description.rs` of the same directory says that a script has no file system and no network access, and that it reaches the other tools through the object `tools`.
- A command that a script starts still appears as its own `command_execution` item. The raw stream of a failed run on 0.179.0 shows it: 4 `exec` items, and 7 `command_execution` items between their start and end events.

A Codex CLI before 0.179.0 writes no `tool_call` item, so the change does nothing there.

## Goals / Non-Goals

**Goals:**

- A review with Codex CLI 0.179.0 as the reader ends with the status of the reader.
- A tool item that the audit does not know still fails the audit, with the name of the tool.

**Non-Goals:**

- A check of the start and the end event of an `exec` item as a pair.
- A list of each tool of Codex CLI. The audit accepts two names and refuses the rest.

## Decisions

### D1: Two tool names pass

A new constant `CODEX_SAFE_TOOLS` holds `exec` and `wait`. The operator chose both names (C1 of explore.md). `wait` only returns the output of a script that `exec` started, so a review with a long script passes too.

The other choice was `exec` alone. Then a run where Codex calls `wait` ends `BLOCKED` for a call that acts on nothing.

### D2: The parse collects the tool names

`parse_codex_events()` adds the key `tools` to its result: the `tool` of each `tool_call` item, from each `item.*` event. A `tool` that is missing, is empty, holds only blanks or is not text counts as `None`. The type `tool_call` still goes into `items`, as each type does.

### D3: The audit compares the whole name

`audit_codex()` reports `tool call <name>` for each name of `tools` outside `CODEX_SAFE_TOOLS`, one time for each name and in sorted order, and `tool call with no tool name` for `None`. The compare is exact, so `Exec` and `fs.exec` fail. The audit leaves `tool_call` out of the unknown item types, as it does for `mcp_tool_call`, because the tool names decide.

The lines stand next to the `mcp call` and `item type` lines, so the reason of the wrapper reads `audit failed: tool call <name>`.

### D4: An accepted item hides nothing

The audit adds its lines to one list. An accepted `tool_call` item removes no line of an MCP call, of an item type, of an unreadable line or of a missing `turn.completed` event.

## Degraded behavior

The change needs no engram, codegraph or GitHub, and no site value. The audit reads only the stream that the wrapper saved. The wrapper is a script, so it works the same from Claude Code and from Codex.

## Risks / Trade-offs

- [A tool that a script calls, and that has no item type of its own, leaves no item in the stream] → The operator accepted it (R1 of explore.md). The read-only sandbox, the limits of the MCP servers and the check of the worktree before and after the run do not change.
- [A later Codex CLI gives the name `exec` or `wait` to a tool that acts] → The operator accepted it (R2 of explore.md). A new name or a new item type still fails the audit.

## Migration Plan

None. The audit keeps no state. A cycle that failed the audit before the change stays marked `audit-failed`.

## Requirement map

| Requirement | Decision |
|---|---|
| Codex script tool items pass the audit | D1, D2, D4 |
| Another Codex tool item fails the audit | D2, D3 |

## Reuse

- `CODEX_SAFE_TOOLS` follows `CODEX_SAFE_ITEMS` in `plugins/sb-agent-skills/skills/second-opinion/scripts/second_reader.py`.
- The key `tools` follows the key `calls` of `parse_codex_events()` in the same file.
- The tests of the audit go into the class `AuditTest` of `tests/test_second_reader.py`, and the tests of the whole wrapper into the classes that use `WrapperHarness` there.

## Invariants

- I1: A `tool_call` item passes the audit only if its tool is exactly `exec` or `wait`. Enforced: `plugins/sb-agent-skills/skills/second-opinion/scripts/second_reader.py`. Test: `test_another_tool_item_fails_the_audit` in `tests/test_second_reader.py`.
- I2: An accepted `tool_call` item removes no other violation. Enforced: `plugins/sb-agent-skills/skills/second-opinion/scripts/second_reader.py`. Test: `test_a_script_tool_item_hides_no_other_violation` in `tests/test_second_reader.py`.

## Not covered

- A tool that a script calls and that has no item type of its own. The stream holds no item for it, so the audit cannot see it.
- A later Codex CLI that uses the name `exec` or `wait` for another tool. The stream gives only the name.
- An `exec` item with a start event and no end event. The audit reads names, not pairs. A run that stops early has no `turn.completed` event, and that fails the audit.
- A `tool_call` item in the stream of the Claude lane. Only the Codex lane has this item type.
