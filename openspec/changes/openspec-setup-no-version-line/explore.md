---
name: openspec-setup-no-version-line
mode: short
status: adopted
recall: done
---
# Exploration: openspec-setup-no-version-line

## Problem

Question: If the OpenSpec skill files carry no `generatedBy` line, how does the setup check tell current files from old ones?

Why: The check of `openspec_review_setup.py` reads the version of each generated `openspec-*` skill from its `generatedBy` line, and it reports a file with no readable version as outdated. OpenSpec 2.1.0 and later remove that line on purpose, so every repository with current files gets the setup question at each session start, and the setup then has nothing to do (issue #94).

If nothing is done: Each session in a repository with current files asks the operator to update a setup that is up to date. The operator learns to answer no, and then a real outdated setup goes unnoticed too.

- K1: The hook must run offline (the requirement "The session asks about an outdated setup" of `openspec/specs/openspec-review-setup/spec.md`).
- K2: The hook must never fail a session start, and it has a timeout of 10 seconds (`plugins/sb-agent-skills/hooks/claude.json`).
- K3: The plugin runs with no site value, in Claude Code and in Codex.
- K4: The exploration needs the files of OpenSpec 2.3.0 or later (`NEEDED` in `openspec_review_setup.py`).

## Assumptions

| id | assumption | if false | status | evidence | memory |
|---|---|---|---|---|---|
| A1 | OpenSpec 2.0.0 and older write a `generatedBy` line into each generated skill, and 2.1.0 and later write none, so a missing line can mean 2.1.x, 2.2.0 or a current release | the version line still tells the versions apart, and no CLI call is needed | tested | `stripVolatileFrontmatter` in `dist/core/shared/skill-generation.js` removes the line, and `dist/core/skill-installer.js:17` calls it. The npm package 2.0.0 has no such function, and 2.1.0, 2.2.0 and 2.3.0 have it. A project set up by 2.2.0 and one set up by 2.4.1 have no `generatedBy` line in `.agents/skills` | none: not a hard choice |
| A2 | If the files match the installed CLI, `openspec update --dry-run --json` prints an empty `changes` list. If not, it lists the files | an empty list does not prove that the files are current | tested | A 2.4.1 dry run over files of 2.4.1 printed `"changes": []`, and over files of 2.2.0 it listed 10 changes | none: not a hard choice |
| A3 | With `OPENSPEC_TELEMETRY=0`, `DO_NOT_TRACK=1` and `OPENSPEC_NO_UPDATE_CHECK=1`, the dry run and `openspec --version` make no network call | the hook is not offline (K1) | tested | The only network calls of the CLI are in `dist/telemetry/index.js` and `dist/core/version-check.js`. The dry run returns before the registry check (`dist/cli/index.js:305`), and `version-check.js:66` and `:74` skip the check with these variables | none: not a hard choice |
| A4 | The two CLI calls fit in the hook timeout | the hook times out and says nothing | tested | `openspec update --dry-run --json` took 0.29 s and `openspec --version` 0.04 s on this machine, against a timeout of 10 s | none: not a hard choice |
| A5 | `openspec --version` prints the bare version, as `2.3.0` | the check cannot read the version of the CLI | tested | `openspec --version` printed `2.3.0`, and the setup skill reads the same output (`skills/openspec-review-setup/SKILL.md:40`) | none: not a hard choice |

## Choices

| id | question | answer | decided | hard | notice | shown |
|---|---|---|---|---|---|---|
| C1 | When a file has no readable version, how does the check decide? | It asks the installed CLI: `openspec --version` must be 2.3.0 or later, and `openspec update --dry-run --json` must list no change and no failure. Then the files are current | operator | no | yes | yes |
| C2 | If the CLI is missing, fails, prints what the check cannot read, or does not answer in 5 seconds, what does the check say? | The line of today, `no version can be read in <files>`, so an unknown state stays visible | operator | no | yes | yes |
| C3 | Does the check report files that are older than a newer CLI, for example files of 2.3.0 with the CLI 2.4.1? | Yes. With no version line, files of 2.3.0 and of 2.2.0 look the same, so a listed change counts as outdated, and the setup runs the update | operator | no | yes | yes |
| C4 | Which files make the check ask the CLI? | Each `openspec-*` file whose version cannot be read: no line, `next`, or no value. A file with a readable version keeps the test of today | agent | no | no | no |
| C5 | What does the line say in the outdated case of C1? | `openspec update would change <n> files, and the exploration needs 2.3.0`, and for a CLI older than 2.3.0, `OpenSpec <version> is installed, and the exploration needs 2.3.0` | agent | no | yes | yes |
| C6 | Does Codex behave differently? | No. Its hook runs the same script (`hooks/codex.json`), and the change is only in that script. No part is only for Claude Code | agent | no | no | no |
| C7 | What does the change do with no site value? | It reads no site value. It finds `openspec` on the `PATH` of the session, and it works with none (C2) | agent | no | no | no |
| C8 | What does the change write to the public repository? | The script, its tests, a fake `openspec` command under `tests/fixtures/` and the spec. Nothing private | agent | no | no | no |
| C9 | How long does the check wait for the CLI? | 5 seconds for each call, so the hook stays within its timeout of 10 seconds | agent | no | no | yes |

## Triggers

| trigger | answer | reason |
|---|---|---|
| stores | no | The change reads files and the output of the CLI. It stores no name, key or format |
| adds | no | Other scripts of the plugin already run `openspec` as a command, and the tests already have a fake `openspec` (`tests/fixtures/spec_check/bin/openspec`) |
| hard | no | The check runs at each session start and keeps no state, so the next release can change it with no data to convert |
| visible | yes | The setup question stops in a repository with current files, and the line of an outdated setup changes its text |
| breaks | yes | It replaces the behavior of the scenario "A version that cannot be read", and the hook now starts a command |

## Walkthrough

1. The operator starts a session in a repository whose `.claude/skills/openspec-*` files came from OpenSpec 2.4.1 and have no `generatedBy` line. The installed CLI is 2.4.1. The hook runs `openspec --version` and the dry run. `changes` is empty, so the hook prints nothing, and the session starts with no question.
2. The operator starts a session in a repository whose files came from OpenSpec 2.2.0. The installed CLI is 2.4.1, and the dry run lists 10 changes. The session shows:

   ```text
   The OpenSpec setup of this repository is outdated: openspec update would change 10 files, and the exploration needs 2.3.0. /sb-agent-skills:openspec-review-setup updates it.
   ```

   The session asks with `AskUserQuestion`, as today. On "Update now", the setup runs `openspec update`, and the next session asks nothing.
3. On a machine with no `openspec` on the `PATH`, the session shows the line of today: `no version can be read in .claude/skills/openspec-propose/SKILL.md, and the exploration needs 2.3.0`.

## Risks

| id | risk | outcome | evidence |
|---|---|---|---|
| R1 | Each session start in a repository with no version line is slower | tested | The two calls took 0.33 s together (A4) |
| R2 | The CLI hangs, and the hook loses its whole run | designed-out | Each call has a timeout of 5 seconds, and a timeout gives the line of C2 (C9) |
| R3 | The CLI sends telemetry or asks the npm registry, and the hook is not offline | designed-out | The hook sets the three variables of A3 for each call |
| R4 | The `openspec` on the `PATH` of the hook is not the version that the repository pins, so the answer is about another version | accepted | The setup skill runs the same `openspec` from the same `PATH`, so the question and the update agree (C3) |

## Attack

| check | looked at | found |
|---|---|---|
| premise | C1, C3, A1, A2, the dry-run path of `dist/cli/index.js` | O1 |
| old-data | the decline records of `decline`, A1 | none |
| evidence | A1 to A5 and the commands that tested them, the three answers of the operator | none |
| cells | C1 to C9, the `hard` trigger | none |
| undecided | the walkthrough, R1 to R4, C4, C5 | O2 |
| unasked | the problem, C5, C8 | none |
| prior-art | the `adds` trigger says no, so the record has no prior art | none |
| contradiction | C2 against C1, R4 against C3, K1 against C1 | none |

## Objections

| id | against | claim | answer | evidence | shown |
|---|---|---|---|---|---|
| O1 | C1 | The dry run also lists changes outside the `openspec-*` skills, such as commands or paths under `~`, so the check can report outdated files that the exploration does not need | accepted | The setup runs the same dry run and updates the same files (`skills/openspec-review-setup/SKILL.md:43`), so a listed change is work that the setup does anyway, and the question stops after it. The operator accepted listed changes as outdated in C3 | yes |
| O2 | C5 | The walkthrough has no case where some files have a readable old version and others have none | fixed | C4 keeps the test of today for a readable version, so the line names the old version and adds the answer of the CLI for the other files | no |

## Not yet specified

- The spec scenario "A version that cannot be read" changes, and the requirement needs a new scenario for each answer of the CLI: current, changes, older than 2.3.0, and no answer.
