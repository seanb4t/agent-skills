---
name: rg-guard-stdin-wait
mode: short
status: adopted
recall: done
---
# Exploration: rg-guard-stdin-wait

## Problem

Question: Which `rg` searches that name no path must the guard deny?

Why: `rg` with no path reads standard input when that is a pipe, a socket or a file. A shell tool can leave it an open socket that nothing feeds, and then the call hangs (issue #49, one call ran for more than 13 hours).

If nothing is done: an agent loses up to the timeout, or hours, on a search that returns at once with a path.

- K1: a false denial costs more than a miss, so the guard allows when it cannot tell.
- K2: the guard reads the command text only. It runs no part of the command.
- K3: the archive gate shares rg_hooklib.py, so its results do not change.

## Assumptions

| id | assumption | if false | status | evidence | memory |
|---|---|---|---|---|---|
| A1 | Claude Code adds /dev/null to standard input of a command unless the command text holds a here-document or a `<` redirect, also in quoted text and comments (observed, version 2.1.358) | the guard misses hangs. It does not start to deny a search that works | tested | probes with `python3 -c` and `os.fstat(0)`: a plain command, a pipeline, a loop and a substitution got a character device. A here-document, a here-string, `< file`, a quoted `<<` and `<<` in a comment got a socket. A background call follows the same rule | none: the spec and the skill reference hold it |
| A2 | Codex gives a command /dev/null or a terminal, so a search with no path ends there | the guard misses hangs in Codex for a command with no `<` | accepted | DeepWiki answer on openai/codex. Not tested | none: a limit that the pull request states |

## Choices

| id | question | answer | decided | hard | notice | shown |
|---|---|---|---|---|---|---|
| C1 | Which searches with no path does the guard deny? | only those in a command whose text holds a here-document or a `<` redirect | agent | no | yes | yes |
| C2 | What about `rg PATTERN -` and `-f -` with nothing that feeds them? | deny in each command, because they read standard input also from /dev/null and a terminal | agent | no | yes | yes |
| C3 | Where in a command does the guard look? | only at a simple command at the top level. Inside a group, a loop, a function or a substitution it allows | agent | no | yes | yes |
| C4 | What does the guard do with text or a flag that it does not know? | it allows | agent | no | no | yes |
| C5 | How does an agent avoid the misses? | the skill says to give `rg` a path always | agent | no | yes | yes |

## Triggers

| trigger | answer | reason |
|---|---|---|
| stores | no | the hook log gets one more rule name, and nothing reads the log back |
| adds | yes | a second, stricter reader of shell command text beside rg_hooklib.py |
| hard | no | one commit reverts it |
| visible | yes | an agent reads a new deny message |
| breaks | yes | some commands that pass today are denied |

## Prior art

| id | problem | verdict | queries | sources | reason |
|---|---|---|---|---|---|
| P1 | Read the simple commands, pipes and redirects of shell text in a hook | build | bashlex and tree-sitter-bash repository data with gh api; a probe of the Python shlex module | https://github.com/idank/bashlex https://github.com/tree-sitter/tree-sitter-bash | bashlex is GPL-3.0. tree-sitter-bash adds a compiled dependency to a hook that runs before each shell command. shlex does not know a here-document body |

## Walkthrough

- An agent runs a command that writes a file with a here-document and then runs `rg TODO`.
- The guard denies: `rg` with no path reads standard input. It gives `rg TODO .`.
- The agent runs the command with the path, and the search ends.

## Risks

| id | risk | outcome | evidence |
|---|---|---|---|
| R1 | A search that works is denied | tested | the change carries allowed cases, and the new and the old guard ran on local session commands |
| R2 | A change of Claude Code makes A1 false | accepted | the skill reference gives a probe command and the version. The guard then misses, and does not deny more |
| R3 | The new reader changes the archive gate | designed-out | the reader is a new file that only rg-guard imports |

## Attack

| check | looked at | found |
|---|---|---|
| premise | C1, C2, A1, A2 | none |
| old-data | the hook log | none |
| evidence | A1 and the probe output, A2 | none |
| cells | C1 to C5 | none |
| undecided | Walkthrough, R1 to R3 | none |
| unasked | C2 and C5 against issue #49 | none |
| prior-art | the prior art rows | none |
| contradiction | K1 to K3 against C1 to C5 | none |

## Objections

None.

## Not yet specified

None.
