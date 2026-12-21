# Proposal

## Why

With Codex CLI 0.179.0, each review that `second_reader.py` runs with Codex as the reader ends `BLOCKED` with `audit failed: item type tool_call` (issue #138). Codex now reports its script tool `exec` as an item of the new type `tool_call`, and the audit refuses each item type that it does not know. So no second opinion from Codex can end clean.

## What Changes

- The audit of the Codex lane accepts a `tool_call` item whose tool is `exec` or `wait`. `exec` is the script tool of Codex, and `wait` returns the output of a script that still runs. Neither one acts by itself.
- The audit refuses a `tool_call` item that names another tool or no tool, and it names the tool in the violation.
- Each other unknown item type still fails the audit, as the spec says today.

Out of scope:

- The other new item types of Codex CLI 0.179.0: `function_call_output`, `hook_prompt` and `sub_agent_activity`. They stay refused.
- The Claude lane, the flags of `codex exec`, the report schema and the ledger.
- A check of what a script calls inside `exec`. The stream shows a nested command as its own item, and the audit reads that item as it does today.
- The other Codex issues: #8, #18, #127 and #130.

No change must merge first, and the change needs no external action.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `second-reader`: the audit of the Codex lane accepts the script tool items of Codex CLI and refuses each other tool item.

## Impact

- `plugins/sb-agent-skills/skills/second-opinion/scripts/second_reader.py`: the parse of the event stream and the audit.
- `tests/test_second_reader.py`: new tests of the audit and of the wrapper.
- No dependency and no stored format changes. A cycle that failed the audit before the change stays as it is.
