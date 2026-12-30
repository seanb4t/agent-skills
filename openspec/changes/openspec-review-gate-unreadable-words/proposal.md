# Proposal

## Why

The archive gate reads the text of a Bash command and expands nothing. With `cd "$W"` or `openspec archive "$N"` it looks in the wrong place, reports a missing `review.md` and sends the agent to run a review that exists (issues #137 and #156). The same wrong reading allows some archives: an approved change of the session checkout can stand for the change of another checkout.

## What Changes

- The gate denies an archive whose directory or change name it cannot read. The reason names the word, says which of the two it is, and asks for the literal value.
- **BREAKING**: some commands that pass today are denied: an archive in a directory that the gate cannot read, also after `cd -`, and an `mv` from a change directory to an unreadable place, or into the archive from an unreadable source.
- No command that the gate denies today passes after the change.

Out of scope:

- expanding variables
- a command or subcommand name that is itself a variable, such as `"$OS" archive`
- an `mv` whose sides name neither a change directory nor the archive, such as `mv "$S" "$D"`
- an escaped dollar sign in a double-quoted `-c` script
- `popd`

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `openspec-review`: the archive gate gets rules for words that the shell expands and it cannot read.

## Impact

`openspec_review_gate.py` and `rg_hooklib.py` (the quote walk of `shell_stages` and `resolve_dir`), which `rg-guard` also uses. No change merges first, and no external action is needed. Claude Code and Codex run the same script.
