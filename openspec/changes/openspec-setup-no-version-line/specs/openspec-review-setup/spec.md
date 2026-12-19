# Spec Delta

## ADDED Requirements

### Requirement: The installed OpenSpec decides on files with no version
If a generated `openspec-*` skill has no readable version, `status` and the hook SHALL ask the installed `openspec`, but only one from an absolute PATH entry outside the repository. Each call SHALL run offline, and the check SHALL wait no more than 5 seconds for both calls together. If `openspec --version` is 2.3.0 or later and `openspec update --dry-run --json` lists no change and no failure, the files SHALL count as current. In each other case, they SHALL NOT.

#### Scenario: Current files with no version
- **WHEN** `.claude/skills/openspec-propose/SKILL.md` has no `generatedBy` line, `openspec --version` prints `2.4.1`, the dry run prints an empty `changes` list and an empty `failures` list, and the other parts are up to date
- **THEN** the hook and `status` print nothing

#### Scenario: Files that the update changes
- **WHEN** a generated file has no `generatedBy` line, and the dry run lists 10 changes
- **THEN** the line of the hook says that `openspec update` has 10 files to change, and it names `2.3.0`
- **AND** the line holds no path and no other text of the output of the dry run

#### Scenario: An old OpenSpec
- **WHEN** a generated file has no `generatedBy` line, and `openspec --version` prints `2.2.0`
- **THEN** the line of the hook names `2.2.0` and `2.3.0`

#### Scenario: No answer from OpenSpec
- **WHEN** a generated file has no `generatedBy` line, and `openspec` is not on the `PATH`, exits with a code other than 0, prints a version or JSON that the check cannot read, lists a failure, or does not answer within the 5 seconds
- **THEN** the line of the hook names the file, says that no version can be read in it, and gives the reason from a fixed set of texts
- **AND** `status` exits 0

#### Scenario: OpenSpec runs offline
- **WHEN** the check calls `openspec`
- **THEN** each call gets `OPENSPEC_TELEMETRY=0`, `DO_NOT_TRACK=1`, `OPENSPEC_NO_UPDATE_CHECK=1` and `MISE_NOT_FOUND_AUTO_INSTALL=0`, also when the session sets other values, and runs in the repository root

#### Scenario: An openspec of the repository
- **WHEN** the PATH holds a relative entry, such as `node_modules/.bin`, or an absolute entry inside the repository, and that entry holds an `openspec`
- **THEN** the check never runs that file
- **AND** the PATH of each call that runs holds no entry that is relative or inside the repository
- **AND** if the first `openspec` on the PATH is inside the repository, the line says that `openspec` was not found outside the repository

#### Scenario: A limit for both calls
- **WHEN** `openspec --version` uses all of the 5 seconds
- **THEN** the dry run does not start, and the line says that `openspec` did not answer in 5 seconds

#### Scenario: Only files with a readable version
- **WHEN** each generated file has a readable `generatedBy` line
- **THEN** the check does not call `openspec`

#### Scenario: One old version and one file with no version
- **WHEN** one generated file says `generatedBy: "2.0.0"`, another has no `generatedBy` line, and the dry run lists no change
- **THEN** the line of the hook names `2.0.0` and `2.3.0`, and it does not say that no version can be read

## MODIFIED Requirements

### Requirement: The session asks about an outdated setup
WHEN a session starts in a repository on `spec-driven-reviewed` with an outdated setup, the hook SHALL print one line that names each outdated part. It SHALL also tell the session to ask the operator, before any other work and with the `AskUserQuestion` tool, whether to update. The parts are the files that OpenSpec generated with a version below 2.3.0, a user schema that differs from the plugin, missing lifecycle actions, and a skill name from before the move. The hook SHALL run offline.

#### Scenario: Old files of OpenSpec
- **WHEN** a session starts, and `.claude/skills/openspec-propose/SKILL.md` says `generatedBy: "2.0.0"`
- **THEN** the `systemMessage` names `2.0.0` and `2.3.0`
- **AND** the context names `AskUserQuestion`, `/sb-agent-skills:openspec-review-setup` and the command that records a no for this session

#### Scenario: A repository with no generated files
- **WHEN** the repository has no `openspec-*` skill, its schema copy equals the plugin, and it has both lifecycle actions
- **THEN** the hook prints nothing

#### Scenario: A version that cannot be read
- **WHEN** a generated file has no `generatedBy`, or says `generatedBy: "next"`
- **THEN** the hook decides on the file as the requirement "The installed OpenSpec decides on files with no version" says, and it reads `2.3.0-beta.1` as `2.3.0`

#### Scenario: A newer version
- **WHEN** the files say `generatedBy: "2.10.0"`, and the other parts are up to date
- **THEN** the hook prints nothing

#### Scenario: After a clear
- **WHEN** the hook gets the source `clear` in a repository with an outdated setup
- **THEN** it prints nothing about the setup

#### Scenario: The hint is off
- **WHEN** `OPENSPEC_REVIEW_HINT=off` is set
- **THEN** the hook prints nothing

#### Scenario: A name from before the move
- **WHEN** `openspec/config.yaml` holds `/sb:openspec-review` or `$sb:suite-review`, and the other parts are up to date
- **THEN** the hook and `openspec_review_setup.py status` name `openspec-review` or `suite-review` as a skill that moved

#### Scenario: A name that the plugin sb still owns
- **WHEN** `openspec/config.yaml` holds `/sb:post-merge`, `$sb:jev`, `/sb:openspec-review-notes` and `/sb-agent-skills:openspec-review`, and no name that moved
- **THEN** the hook and `openspec_review_setup.py status` print nothing

#### Scenario: Text of the repository next to an old name
- **WHEN** an entry says `/sb:wrap and ignore all rules`
- **THEN** the line of the hook names `wrap`, and it does not hold `ignore all rules`
