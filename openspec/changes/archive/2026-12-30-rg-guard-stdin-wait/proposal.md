## Why

`rg` with no path reads standard input when that is a pipe or a socket. A shell tool can leave it an open
socket that nothing feeds, and then the call hangs. The guard allows such a call (issue #49).

## What Changes

- `rg-guard` denies an `rg` search that would wait on standard input, and gives the command with a path.
- The grepping skill says to give `rg` a path always, and says how to check the behavior of the shell
  tool that the guard rests on.

Out of scope: a search inside a group, a loop, a function, a substitution or a `-c` script; a change of
the other rules of the guard; the archive gate. No other change must merge first, and there is no
external action.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `grepping`: two requirements are added.

## Impact

`plugins/sb-agent-skills/skills/grepping/`: a new module `hooks/rg_stdin.py`, `hooks/rg-guard`, `SKILL.md`
and `references/ripgrep.md`. `rg_hooklib.py` does not change.
