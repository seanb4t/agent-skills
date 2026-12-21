# Proposal

## Why

Codex finds the installed skills, but the script paths in their text use variables that Claude Code expands. This prevents a clean Codex install from running script-backed skills as written.

## What Changes

- Give each shared skill a way to find scripts in the active plugin and run them from the target repository.
- Give the Codex suite lint agent the script path in its brief.
- Update the install notes.

## Capabilities

### New Capabilities

- `skill-script-paths`: Locate scripts in the active plugin from a skill or a review brief.

### Modified Capabilities

None.

## Impact

The shared skills, the lint agent and the install notes change. Hook commands, automatic role installation, and the Claude Code workflows for exploration and OpenSpec review are outside scope. No change must merge first. An existing install needs a plugin refresh to pick up the change.
