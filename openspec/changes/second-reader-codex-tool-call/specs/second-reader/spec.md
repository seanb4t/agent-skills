# Spec Delta

## ADDED Requirements

### Requirement: Codex script tool items pass the audit

WHEN the Codex CLI event stream holds a `tool_call` item whose tool is `exec` or `wait`, the wrapper SHALL accept the item as one that performs no action.
Such items alone MUST NOT change the review status or prevent normal ledger ingestion.
All other audit, completion, and report conditions MUST still pass.

#### Scenario: Commands inside the script tool
- **WHEN** the stream holds the start and the end event of a `tool_call` item with the tool `exec` around `command_execution` items, and Codex CLI otherwise completes a valid review
- **THEN** the audit reports no violation, and the wrapper preserves `DONE` or `DONE_WITH_CONCERNS`, exits zero and saves the cycle in the ledger

#### Scenario: The companion tool
- **WHEN** the stream holds one completed `tool_call` item with the tool `wait` and a valid review
- **THEN** the audit reports no violation

#### Scenario: Another condition blocks the review
- **WHEN** the stream holds a `tool_call` item with the tool `exec` and an MCP call to an engram write tool
- **THEN** the audit names the MCP call, and the report status is `BLOCKED`

### Requirement: Another Codex tool item fails the audit

IF a `tool_call` item of the Codex CLI event stream names a tool other than `exec` and `wait`, THEN the audit SHALL fail and report the name of the tool.
IF a `tool_call` item names no tool, THEN the audit SHALL fail and report `tool call with no tool name`.
The audit MUST compare the whole name, with its case, and it MUST read the name from each event of the item.

#### Scenario: A tool that the audit does not know
- **WHEN** the stream holds one completed `tool_call` item with the tool `image_generation` and a valid report
- **THEN** the audit reports `tool call image_generation`, the report status is `BLOCKED`, and the ledger stays unchanged

#### Scenario: No tool name
- **WHEN** a `tool_call` item has no `tool` field, or a `tool` that is empty, holds only blanks or is not text
- **THEN** the audit reports `tool call with no tool name`

#### Scenario: A name close to an accepted name
- **WHEN** a `tool_call` item names `Exec`, `exec ` with a space after it, or `fs.exec`
- **THEN** the audit fails and names that tool

#### Scenario: A tool seen only on its start event
- **WHEN** the stream holds only the start event of a `tool_call` item with the tool `sleep`
- **THEN** the audit reports `tool call sleep`

#### Scenario: Two names in one item
- **WHEN** the start event of a `tool_call` item names `sleep` and its end event names `exec`
- **THEN** the audit reports `tool call sleep`

#### Scenario: A refused tool beside another violation
- **WHEN** the stream holds a `tool_call` item with the tool `sleep` and an MCP call to an engram write tool
- **THEN** the audit names the MCP call and reports `tool call sleep`

#### Scenario: The same tool in several events
- **WHEN** the start and the end event of one item, and a second item, name the same refused tool
- **THEN** the audit names the tool one time
