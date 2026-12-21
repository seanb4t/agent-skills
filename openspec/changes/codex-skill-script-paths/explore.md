---
name: codex-skill-script-paths
mode: short
status: adopted
recall: done
---
# Exploration: codex-skill-script-paths

## Problem

Question: How can Codex find the scripts of an installed skill from a different repository?

Why: Codex reads the Claude path variables in a skill as text. Issue #8 tracks the failure.

If nothing is done: Codex can list the skills but may fail when it starts a script.

- K1: Each path comes from the active plugin. Claude Code can use its path variables. Explore and OpenSpec review remain Claude Code workflows.
- K2: No part needs a site value.
- K3: The change writes planning records, skill instructions, an agent source and its generated copies, and an install note. Public examples contain no machine path or credential.

## Assumptions

| id | assumption | if false | status | evidence | memory |
|---|---|---|---|---|---|
| A1 | Codex gives the skill file path to the agent | The skill needs another way to find its scripts | tested | A clean Codex 0.179.0 install listed the installed paths for all 16 skills through skills/list. The skill catalog source tells the model to use the directory of SKILL.md | none |
| A2 | The installed runner can start the script from another directory | A path fix alone does not help | tested | The installed runner linted a synthetic diff from outside the source checkout | none |

## Choices

| id | question | answer | decided | hard | notice | shown |
|---|---|---|---|---|---|---|
| C1 | Which installed copy supplies paths in Codex? | The copy that supplied the skill file | agent | no | yes | yes |
| C2 | How does the lint role get its path? | The suite gives the role the absolute script path in its brief | agent | no | yes | yes |

## Triggers

| trigger | answer | reason |
|---|---|---|
| stores | no | No path is persisted |
| adds | no | The install layout and runner already exist |
| hard | no | The changes are reversible instructions |
| visible | yes | The installed skills can start their scripts |
| breaks | no | Both harnesses still use the same scripts |

## Walkthrough

- Install the plugin and invoke review-lint in Codex from another repository.
- Codex finds the lint script beside the loaded skill file and starts it through the installed runner.
- Review the JSON output for the other repository.

## Attack

| check | looked at | found |
|---|---|---|
| premise | A1, A2, runner and manifest paths | none |
| old-data | Existing skill paths and agent installation. Refresh copies through the current install procedure | none |
| evidence | A1 and A2 distinguish discovery from script execution | none |
| cells | C1 and C2 are visible instructions that a revert can undo | none |
| undecided | C1 covers standalone skills and C2 covers the lint role | none |
| unasked | K1 keeps the Claude-only workflows outside this change | none |
| prior-art | The existing skill catalog gives paths and the plugin has a runner | none |
| contradiction | A1, A2 and K1 agree on the installed copy | none |

## Objections

None.

## Not yet specified

None.
