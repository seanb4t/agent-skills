# Proposal

## Why

The archive gate runs git in the repository that a command names, and git reads that repository's configuration. A setting there can name a program, and the gate runs from a hook, before anybody approves the command. The gate must read a repository without running anything that the repository names.

## What Changes

- Each git call of the archive gate reads no configuration of the repository. It takes over only the values that describe the repository format and how file content is read.
- The gate compares the delta specs on disk with the current commit by content, so no index flag or ignore rule hides an edit. A link there denies.
- If the gate cannot read the repository that way, it denies the archive. The causes are an unknown extension or value, a `core.worktree` that points elsewhere, a committed file that git cannot read, or a submodule in the delta specs or above them.
- A value that only the repository's configuration holds and that the gate does not take over no longer applies: a filter, an exclude or attributes file, or a value in an included file.

Out of scope: the other scripts that run git, and a `.gitmodules` entry that hides a submodule change from a commit diff.

This change depends on no other change. No external action is needed.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `openspec-review`: the archive gate runs no program that the repository configures.

## Impact

`openspec_review_gate.py`, `openspec_review_lib.py`, `tests/test_openspec_review_gate_git.py`. The same code serves Claude Code, Codex and `openspec_review_check.py`. No site value is used. The change writes only code, tests and these artifacts to the repository.
