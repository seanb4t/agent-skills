# openspec-review-setup Specification

## Purpose
The `spec-driven-reviewed` schema and the steps that let any OpenSpec repository on this machine adopt the review step.

## Requirements

### Requirement: The schema ships in the plugin and resolves from the user directory
The plugin SHALL carry `schemas/spec-driven-reviewed/` with `schema.yaml` and `templates/review.md`. `openspec_review_setup.py install-schema` SHALL make `~/.local/share/openspec/schemas/spec-driven-reviewed` hold a copy of it. `openspec schema which spec-driven-reviewed` SHALL then report `Source: user`.

#### Scenario: Resolves after the install
- **WHEN** `openspec_review_setup.py install-schema` ran on a machine
- **THEN** `openspec schema which spec-driven-reviewed` prints `Source: user`, and `openspec schema validate spec-driven-reviewed` passes

#### Scenario: Review is required before apply
- **WHEN** a change is created with `openspec new change probe --schema spec-driven-reviewed`
- **THEN** `openspec status --change probe --json` lists `review` under `applyRequires`, and the `review` artifact requires `proposal`, `specs`, `design` and `tasks`

### Requirement: The fork tracks the installed package
Every artifact instruction of `spec-driven-reviewed` other than `review` SHALL be byte for byte the text of the installed package's `spec-driven`. The `apply.instruction` SHALL be the package text plus one line about the implementation review.

#### Scenario: Package bump
- **WHEN** a new OpenSpec release changes the package text of `spec-driven`
- **THEN** `tests/test_openspec_review.py` fails on the drifted artifact and names it

#### Scenario: Fork current
- **WHEN** the fork matches the installed package
- **THEN** the same test passes, and it is skipped with a reason on a machine with no `openspec` command

### Requirement: A repository adopts the schema with one skill run
The `openspec-review-setup` skill SHALL set `schema: spec-driven-reviewed` in the repository's `openspec/config.yaml`. It SHALL add `operations.apply.guidance` and `operations.archive.guidance` entries that name the review, the two lifecycle actions of the exploration, and one `context` line about the explore skill. By default it SHALL change no other line, but for the old entries and names. With `--with-context`, it SHALL also add the operator's one-test commands and library rows to `context`.

#### Scenario: Fresh repository
- **WHEN** the operator runs `/sb-agent-skills:openspec-review-setup` in a repository whose `openspec/config.yaml` says `schema: spec-driven`
- **THEN** the file says `schema: spec-driven-reviewed`, `git diff openspec/config.yaml` shows that line, the two guidance entries, the `lifecycle` block and the one `context` line only, and `openspec validate` passes

#### Scenario: Changes in flight keep their schema
- **WHEN** the repository has a change whose `.openspec.yaml` says `schema: spec-driven`
- **THEN** `openspec status --change <it> --json` still reports `schemaName: spec-driven` after the skill runs

#### Scenario: Context on request
- **WHEN** the operator runs `/sb-agent-skills:openspec-review-setup --with-context`, names `uv run --with pytest python -m pytest -q <file>::<test>` as the one-test command and `| grepping/hooks/rg_hooklib.py | shell_stages, command_start | shell command reading |` as the library row
- **THEN** `openspec/config.yaml` gains two more paragraphs in `context`: one holds `pytest: <that command>`, and one holds the row in the skill's form, `shell command reading: grepping/hooks/rg_hooklib.py (shell_stages, command_start)`
- **AND** `openspec validate` passes

#### Scenario: A setup from before the move
- **WHEN** the operator runs `/sb-agent-skills:openspec-review-setup` in a repository whose `openspec/config.yaml` holds the two entries of the old setup, an own entry that names `/sb:suite-review`, and an own entry that names `/sb:post-merge`
- **THEN** the file holds each of the two current entries one time and no entry of the old setup
- **AND** the first own entry differs only in the name `/sb-agent-skills:suite-review`, and the second own entry is unchanged

### Requirement: The install command keeps the user schema equal to the schema of the plugin
`openspec_review_setup.py install-schema` SHALL copy the schema of the plugin to the user schema directory. IF a copy there differs from the schema of the plugin, THEN the command SHALL replace it. IF a link is there, THEN the command SHALL replace the link by a copy, and it SHALL leave the directory that the link names. A run on an equal copy SHALL change nothing. Each of these runs SHALL exit 0. IF a directory with no `schema.yaml` is there, THEN the command SHALL change nothing and exit 1.

#### Scenario: Empty user directory
- **WHEN** `openspec_review_setup.py install-schema` runs with `XDG_DATA_HOME` set to an empty directory
- **THEN** it copies the plugin's `schemas/spec-driven-reviewed` to `$XDG_DATA_HOME/openspec/schemas/spec-driven-reviewed` and prints `installed:`, and a second run changes nothing, prints `present:` and exits 0

#### Scenario: A copy that differs
- **WHEN** the copy in the user directory has a changed file, an extra file or a missing file
- **THEN** the command replaces the copy, prints `replaced:` and exits 0, and the copy then equals the schema of the plugin

#### Scenario: A link
- **WHEN** a link is at the place of the copy, to another directory or to no directory
- **THEN** the command puts a copy at that place, and the directory that the link named is unchanged

#### Scenario: A directory that is no schema
- **WHEN** a directory with no `schema.yaml` is at the place of the copy
- **THEN** the command changes nothing, names the directory on stderr and exits 1

### Requirement: The session line offers the step once per session
If a Claude Code CLI session starts in a repository whose `openspec/config.yaml` names another schema, the session SHALL print one line that names `/sb-agent-skills:openspec-review-setup`. The hook SHALL run offline and exit 0 in every case. It SHALL print nothing in other directories. `OPENSPEC_REVIEW_HINT=off` SHALL silence it.

#### Scenario: Unforked repository
- **WHEN** a session starts in a repository whose `openspec/config.yaml` says `schema: spec-driven`
- **THEN** the hook prints one `systemMessage` line that names `/sb-agent-skills:openspec-review-setup`

#### Scenario: Adopted repository
- **WHEN** a session starts in a repository whose `openspec/config.yaml` says `schema: spec-driven-reviewed`, and whose setup is up to date
- **THEN** the hook prints nothing and exits 0

#### Scenario: No OpenSpec root
- **WHEN** a session starts in a directory with no `openspec/config.yaml` up to the git root
- **THEN** the hook prints nothing and exits 0

#### Scenario: Malformed input
- **WHEN** `openspec/config.yaml` is unreadable, or has no top-level `schema:` line with a plain name, or `cwd` is outside any git repository
- **THEN** the hook prints nothing and exits 0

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

### Requirement: A no holds for the session
WHEN the operator declines, the session SHALL run `openspec_review_setup.py decline` with the id of the session, which records the no under the state directory. While that record exists, the hook and `openspec_review_setup.py status` SHALL report no outdated setup for that session. Another session SHALL get the question again. The command SHALL refuse an id that holds a character other than a letter, a digit, `-` or `_`.

#### Scenario: The same session
- **WHEN** `decline --session abc123` ran, and the hook gets the session id `abc123`
- **THEN** the hook prints nothing

#### Scenario: The next session
- **WHEN** the hook gets the session id `def456` in the same repository
- **THEN** it prints the line and the instruction to ask

#### Scenario: An old record
- **WHEN** `decline` runs, and the state directory holds a record of 31 days and one of 29 days
- **THEN** it deletes the first and keeps the second

#### Scenario: An id that is a path
- **WHEN** `decline` gets the id `../x` or an empty id
- **THEN** it exits 2 and writes nothing

### Requirement: A command replaces the old skill names of a configuration
`openspec_review_setup.py rename-skills` SHALL replace each entry that an older setup wrote in `openspec/config.yaml`, in a form that the first scenario names, by the current entry. In all other text it SHALL change only the name of a skill that moved, from `/sb:<name>` to `/sb-agent-skills:<name>` and from `$sb:<name>` to `$sb-agent-skills:<name>`. It SHALL leave each other byte of the file as it was, and it SHALL print what it replaced.

#### Scenario: The forms of an old entry
- **WHEN** the file holds the old entry for the implementation review on one line, over several lines, in quotes, or as a block text with the header `>`, `|`, `>-` or `|-`, with or without a comment after it
- **THEN** the command puts the current entry in its place, and the file is valid YAML with the same number of entries

#### Scenario: The old wording with the new name
- **WHEN** an entry holds the old wording with the name `/sb-agent-skills:openspec-review`
- **THEN** the command puts the current entry in its place

#### Scenario: An entry that the repository wrote
- **WHEN** an entry holds the text of the old entry and one more sentence, or names `$sb:pr-watch` in a text of its own
- **THEN** only the name of the skill in that entry changes

#### Scenario: A name that did not move
- **WHEN** the file holds `/sb:post-merge`, `/sb:workspace` and `/sb:openspec-review-notes`
- **THEN** the command leaves them as they are

#### Scenario: A second run
- **WHEN** the command runs on a file with no old name and no old entry
- **THEN** it does not write the file, prints `present:` and exits 0

#### Scenario: No configuration
- **WHEN** the command runs in a directory with no `openspec/config.yaml` up to the git root, or the file cannot be read as text
- **THEN** it changes nothing, says so on stderr and exits 1

#### Scenario: A link out of the repository
- **WHEN** `openspec/config.yaml` is a link to a file outside the repository that holds `/sb:wrap`
- **THEN** the command changes neither the link nor the file, says so on stderr and exits 1

#### Scenario: A link inside the repository
- **WHEN** `openspec/` is in a directory below the git root, and its `config.yaml` is a link to another file of the repository that holds `/sb:wrap`
- **THEN** the command replaces the name in that file, and the link stays

#### Scenario: A planted link next to the configuration
- **WHEN** the directory `openspec/` holds a link `.config.yaml.new` to a file outside the repository
- **THEN** the command replaces the names in the configuration, and it changes neither the link nor the file outside

#### Scenario: A write that fails
- **WHEN** the new text cannot be written
- **THEN** the file holds its old text, and the command says so on stderr and exits 1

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
