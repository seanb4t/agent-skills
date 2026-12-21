---
name: second-reader-codex-tool-call
mode: short
status: adopted
recall: done
---
# Exploration: second-reader-codex-tool-call

## Problem

Question: Which `tool_call` items of the Codex CLI event stream does the audit of `second_reader.py` accept, so that a review with Codex as the reader can end clean again?

Why: With Codex CLI 0.179.0, each run of `second_reader.py run --reader codex` ends `BLOCKED` with `audit failed: item type tool_call` (issue #138). The operator and each session that asks for a second opinion have the problem.

If nothing is done: No review through the wrapper ends clean while Codex is the reader. The findings are kept, but each one is marked `audit-failed`, and a cycle that must be clean cannot pass.

- K1: The audit refuses each item type and each tool that it does not know. The spec `second-reader` says so, and the fix keeps it.
- K2: The change is in the wrapper only. The Claude lane, the Codex flags and the report schema do not change.
- K3: Codex: the fix is for the lane where Claude Code asks Codex. The wrapper is a script, so it runs the same from Claude Code and from Codex. No part works only in Claude Code.
- K4: No part reads a site value.
- K5: The change writes a spec delta, the script and its tests to the public repository. A test event holds a made-up command and no path of a machine.

## Assumptions

| id | assumption | if false | status | evidence | memory |
|---|---|---|---|---|---|
| A1 | The script inside `exec` acts on nothing by itself. It acts only through the nested tools. | A script can read or send data with no item in the stream, and the audit passes | accepted | The operator accepted it in the round of 2026-12-21. Codex CLI at tag `rust-v0.179.0`, `codex-rs/code-mode-protocol/src/description.rs:36`, the text of the tool says that the script has "no Node, no file system, no network access, no console". This is the statement of the vendor, not a test | none: no choice that is hard to undo depends on it |
| A2 | A command that a script starts still appears as its own `command_execution` item | The stream shows the wrapper and not what ran inside it | tested | The raw stream that the wrapper kept for a failed run on Codex CLI 0.179.0: 4 `tool_call` items, each with the tool `exec`, and 7 `command_execution` items, each started between the start and the end of an `exec` item. No other tool name and no other new item type is in it | none: no choice that is hard to undo depends on it |
| A3 | `tool_call` carries only the name of a tool. `exec` gets a start and an end event. Each other tool with no item type of its own gets one end event with its name | The audit cannot tell the wrapper from another tool | tested | Codex CLI at tag `rust-v0.179.0`, `codex-rs/exec/src/exec_events.rs:133` and `codex-rs/exec/src/event_processor_with_jsonl_output.rs:386-468` | none: no choice that is hard to undo depends on it |
| A4 | `wait` only gives the output of a script that `exec` started and that still runs | A call of `wait` can act | tested | Codex CLI at tag `rust-v0.179.0`, `codex-rs/code-mode-protocol/src/lib.rs:68-69` and `description.rs` ("Use `wait` only after `exec` returns `Script running with cell ID ...`") | none: no choice that is hard to undo depends on it |
| A5 | In the stream, the names `exec` and `wait` mean only the script tool and its companion | Another tool with one of the names passes the audit | tested | Codex CLI at tag `rust-v0.179.0`: a search of the Rust sources outside the tests finds the two names as tool names only in `codex-rs/code-mode-protocol/src/lib.rs:68-69`. A tool of a namespace prints with its namespace (`event_processor_with_jsonl_output.rs:341-346`) | none: no choice that is hard to undo depends on it |

## Choices

| id | question | answer | decided | hard | notice | shown |
|---|---|---|---|---|---|---|
| C1 | Which tool names of a `tool_call` item pass the audit? | `exec` and `wait`. Each other name fails | operator | no | no | yes |
| C2 | What does the audit do with a `tool_call` item that has no tool name? | It fails, and the violation says that the name is missing | agent | no | no | no |
| C3 | What does the audit do with the other new item types of Codex CLI 0.179.0 (`function_call_output`, `hook_prompt`, `sub_agent_activity`)? | It still refuses them. The failed run held none of them | agent | no | no | no |
| C4 | How does a refused tool appear? | As `tool call <name>`, one line for each name, next to the lines `mcp call` and `item type` | agent | no | no | no |
| C5 | Where does the rule go? | A new requirement in the spec `second-reader`, in the form of the requirement for `error` items | agent | no | no | no |

## Triggers

| trigger | answer | reason |
|---|---|---|
| stores | no | The change stores no name, key or format. The tool names are constants of the script |
| adds | no | It adds no dependency and no pattern. The script already has an allowlist of item types and one of MCP tools |
| hard | no | The rule is a constant and a few lines. A revert restores the refusal |
| visible | no | No command, flag or report field changes. A run that failed the audit now ends with the status of the reader |
| breaks | yes | It removes the refusal of the item type `tool_call` for two tool names |

## Risks

| id | risk | outcome | evidence |
|---|---|---|---|
| R1 | If a tool that a script calls has no item type of its own, the audit does not see it | accepted | The operator accepted it in the round of 2026-12-21. Before Codex CLI 0.179.0 the stream held no item for such a call. The read-only sandbox, the limits of the MCP servers and the check of the worktree before and after the run do not change |
| R2 | A later Codex CLI gives the name `exec` or `wait` to a tool that acts | accepted | A5 holds for 0.179.0 only. The operator accepted the limit of the audit with R1. A new name or a new item type still fails the audit (K1) |

## Attack

| check | looked at | found |
|---|---|---|
| premise | C1 to C5, A1 to A5, the source of Codex CLI at `rust-v0.179.0`. C1 took for granted that the two names mean only the script tool and its companion. A5 now states it, with a search of the source. The change stores no data | none |
| old-data | `second_reader.py`: the cycle files and the ledger. A cycle that failed the audit stays marked `audit-failed`. The change reads no old cycle file and changes no format | none |
| evidence | A1 to A5, R1, C1, the answers of the operator in the conversation, the raw stream of a failed run. The evidence of A2 was a count from issue #138 that named events as items. A2 now cites the stream. The operator chose `exec and wait` and `Accept it` | none |
| cells | C1 to C5, the triggers. Each choice is a constant or a line of text that a revert restores. A refused tool shows only in a failed run, in the form of the lines that exist | none |
| undecided | R1, R2, C1 to C5, K1 to K5 | none |
| unasked | C2 to C5 against the question. C3 adds no work, because it keeps a refusal that exists | none |
| prior-art | the triggers. The record has no prior art, because `adds` is no | none |
| contradiction | K1 against C1, R1 and R2. K1 is about what the stream shows. R1 and R2 are about what it does not show, and the operator accepted both | none |

## Objections

None.

## Not yet specified

None.
