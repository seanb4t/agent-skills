---
name: setup-old-skill-names
mode: short
status: adopted
recall: done
---
# Exploration: setup-old-skill-names

## Problem

Question: How does the setup of the review step find and replace the old skill names in the `openspec/config.yaml` of a repository?

Why: Fifteen skills moved from the plugin `sb` to this plugin. A repository that adopted the review step before the move still tells an agent to run `/sb:openspec-review`, which the plugin `sb` no longer has.

If nothing is done: The agent of such a repository gets a command that does not exist, and a new run of the setup skill can add the new entry next to the old one.

- K1: The plugin `sb` still exists and still owns skills, so the prefix `sb:` alone is no fault.
- K2: No text of the configuration reaches the message of the hook, because the repository can belong to another person.
- K3: Issue #94 changes the same script, so this change leaves `old_files` as it is.

## Assumptions

| id | assumption | if false | status | evidence | memory |
|---|---|---|---|---|---|
| A1 | Fifteen skills moved, and the plugin `sb` has none of them now. `explore` is new here and never had the old prefix | A name that did not move is reported, or an old one is missed | tested | The commit that removed the skills from the source of the plugin `sb` deletes fifteen `SKILL.md` files. Each one has a directory under `plugins/sb-agent-skills/skills/` | none: the commit history shows it |
| A2 | The old setup skill wrote two entries, one for apply and one for archive, and each had one wording only | An old entry with another wording gets only its name changed | tested | The history of the old `SKILL.md` holds one version of each entry | none: the commit history shows it |
| A3 | Repositories hold the old entries on one line, over several lines, and as a block text | The replacement misses a form | tested | A read of four configurations that still have the old name | none: a test covers each form |

## Choices

| id | question | answer | decided | hard | notice | shown |
|---|---|---|---|---|---|---|
| C1 | Who reports an old name? | `status` and the hook of the session start, as one more outdated part | operator | no | yes | yes |
| C2 | Which names count? | Only the names that moved, as `/sb:<name>` and `$sb:<name>` | operator | no | yes | yes |
| C3 | What happens to an entry that the repository wrote itself? | Only the name changes | operator | no | yes | yes |
| C4 | What happens to an entry that the old setup wrote? | The current entry takes its place, and the file gets no second one | operator | no | yes | yes |
| C5 | Does the old archive entry count too? | Yes. It says that the gate is in the plugin `sb`, and a setup run adds the current entry next to it in the same way | agent | no | yes | yes |
| C6 | Who makes the replacement? | A new command `rename-skills` of the setup script, which the setup skill runs. A test can then prove each form | agent | no | yes | yes |
| C7 | Which part of the file is searched? | The whole text, with `context` and the comments, because an agent reads all of it | agent | no | yes | yes |
| C8 | What stays out? | Issue #94, and an edit of any other repository | operator | no | no | yes |

## Triggers

| trigger | answer | reason |
|---|---|---|
| stores | no | The command writes the names that the setup skill already writes, and no new format |
| adds | no | One more function and one more command in a script that exists, with the standard library |
| hard | no | The configuration is in git, and the operator reads the diff before the commit |
| visible | yes | A session in a repository with an old name now asks about the setup |
| breaks | no | Nothing is removed |

## Walkthrough

- The operator starts a session in a repository whose configuration says `/sb:openspec-review` and `/sb:suite-review`.
- The session prints: `The OpenSpec setup of this repository is outdated: openspec/config.yaml names skills that moved to the plugin sb-agent-skills: openspec-review, suite-review. /sb-agent-skills:openspec-review-setup updates it.` It then asks whether to update.
- The operator says yes, and the setup skill runs `rename-skills`. It prints one `replaced:` line for each old entry and one for the name `suite-review`.
- `git diff openspec/config.yaml` shows the current entries in the place of the two old entries. In the own entry of the repository, only the name differs.
- The next session asks nothing about old names.

## Attack

| check | looked at | found |
|---|---|---|
| premise | C2, C4, A1, A2 | none |
| old-data | A3, C4, the four configurations | O1 |
| evidence | A1, A2, A3, the request | none |
| cells | C1 to C8 | none |
| undecided | the walkthrough, step 3 of the setup skill | O2 |
| unasked | C5, C6, C7 | none |
| prior-art | no search ran, because no trigger asks for one | none |
| contradiction | C3 against C4, K2 against the walkthrough | none |

## Objections

| id | against | claim | answer | evidence | shown |
|---|---|---|---|---|---|
| O1 | C4 | A repository where the setup ran after the move holds the old entry and the new one. A replacement then makes two equal entries | fixed | The setup skill deletes the second of two equal entries | no |
| O2 | C3 | An own entry that runs the implementation review keeps its wording, so the setup skill can take it for a missing entry and add the current one | fixed | The setup skill counts each entry that runs the implementation review as the entry | no |

## Not yet specified

None.
