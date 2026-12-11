# Proposal

## Why

The tool has no version flag, so support cannot tell which build a user runs.

## What Changes

- Add `--version` to the tool.
- **BREAKING**: the old `-v` verbose flag is removed.

## Capabilities

### New Capabilities

- `honest`: the version flag and the unknown-flag error.

### Modified Capabilities

None.

## Impact

`tool/cli.py`, `tool/version.py`, `tests/check_tool.py`.
