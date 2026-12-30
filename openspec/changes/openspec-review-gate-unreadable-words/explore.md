---
name: openspec-review-gate-unreadable-words
mode: short
status: adopted
recall: done
---
# Exploration: openspec-review-gate-unreadable-words

## Problem

Question: What must the archive gate do when an archive command holds a word that the shell expands and the gate cannot read?

Why: the gate reads the text of a command. With `$N` or `cd "$W"` it looks in the wrong place, reports that `review.md` is missing and sends the agent to run a review that exists (issues #137 and #156).

If nothing is done: agents repeat reviews, and an approval in one checkout can allow an archive in another checkout.

- K1: no command that the gate denies today can pass after the change.
- K2: the gate expands no variable and runs no part of the command.
- K3: an ordinary command, such as `mv` with variables outside openspec/changes, is not denied.
- K4: Codex and Claude Code use the same script, so both get the same decision. The change reads no site value.

## Assumptions

| id | assumption | if false | status | evidence | memory |
|---|---|---|---|---|---|
| A1 | Today the gate allows some archives whose directory it cannot read | the new deny adds only friction | tested | a probe of the gate script: `cd "$W"; openspec archive alpha` passes with an approved alpha in the session checkout, and with no openspec root | none: the fix closes it |

## Choices

| id | question | answer | decided | hard | notice | shown |
|---|---|---|---|---|---|---|
| C1 | Does the gate expand a variable? | no, it denies and names the word, as the change name or the directory | agent | no | yes | yes |
| C2 | Does an unreadable directory deny where the gate allows today? | yes, always, also from a session directory with no openspec root | operator | no | yes | yes |
| C3 | When does an unreadable change name deny? | when the repository is in the scope of the gate: an openspec root whose configuration or an active change uses the reviewed schema | agent | no | yes | yes |
| C4 | Is `cd -` readable? | no | operator | no | yes | yes |
| C5 | Does `mv` with one unreadable side deny? | yes, when the other side names a change directory or a path under openspec/changes/archive | agent | no | yes | yes |
| C6 | Which `~` forms are unreadable? | those that the gate does not resolve: `~+`, `~-` and an unknown user | agent | no | yes | yes |
| C7 | What stays out of the change? | a variable as the command or subcommand name, `mv` with both sides unreadable, an escaped dollar sign in a double-quoted `-c` script, and `popd` | agent | no | yes | yes |

## Triggers

| trigger | answer | reason |
|---|---|---|
| stores | no | the change writes no name, key or format |
| adds | no | it uses the shell readers of rg_hooklib that the gate uses now |
| hard | no | one commit reverts it |
| visible | yes | the operator reads the new deny message |
| breaks | yes | some archive commands that pass today are denied |

## Walkthrough

- An agent runs `W=/tmp/wt; cd "$W"; openspec archive foo --yes`.
- The gate denies: it cannot read the directory `$W`, so write the literal path.
- The agent runs `cd /tmp/wt && openspec archive foo --yes`, and the gate reads that checkout.

## Risks

| id | risk | outcome | evidence |
|---|---|---|---|
| R1 | The new reading lets a denied command pass | designed-out | the new check only adds denials, and the old decision runs unchanged |
| R2 | An ordinary command is denied | tested | the change carries tests for ordinary commands |
| R3 | A repository with another schema gets one more denial for `cd "$X"; openspec archive` | accepted | the retry with the literal path passes. The operator chose the option that always denies |

## Attack

| check | looked at | found |
|---|---|---|
| premise | C2, C3, the gate script | none |
| old-data | the gate reads review.md and writes nothing | none |
| evidence | A1 and the probe output, C2 and C4 against the question to the operator | none |
| cells | C1 to C7 | none |
| undecided | Walkthrough, R1 to R3 | none |
| unasked | C5, C6, C7 against issues #137 and #156 | none |
| prior-art | no prior art section: adds is no | none |
| contradiction | K1 to K4 against C1 to C7 | none |

## Objections

None.

## Not yet specified

None.
