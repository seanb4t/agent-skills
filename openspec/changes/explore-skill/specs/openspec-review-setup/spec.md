# Spec Delta

## MODIFIED Requirements

### Requirement: A repository adopts the schema with one skill run
The `openspec-review-setup` skill SHALL set `schema: spec-driven-reviewed` in the repository's `openspec/config.yaml`. It SHALL add `operations.apply.guidance` and `operations.archive.guidance` entries that name the review, the two lifecycle actions of the exploration, and one `context` line about the explore skill. By default it SHALL leave every other line of the file as it was. With `--with-context`, it SHALL also add the operator's one-test commands and library rows to `context`.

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

## ADDED Requirements

### Requirement: The session asks about an outdated setup
WHEN a session starts in a repository on `spec-driven-reviewed` with an outdated setup, the hook SHALL print one line that names each outdated part. It SHALL also tell the session to ask the operator, before any other work and with the `AskUserQuestion` tool, whether to update. The parts are the files that OpenSpec generated with a version below 2.3.0, a user schema that differs from the plugin, and missing lifecycle actions. The hook SHALL run offline.

#### Scenario: Old files of OpenSpec
- **WHEN** a session starts, and `.claude/skills/openspec-propose/SKILL.md` says `generatedBy: "2.0.0"`
- **THEN** the `systemMessage` names `2.0.0` and `2.3.0`
- **AND** the context names `AskUserQuestion`, `/sb-agent-skills:openspec-review-setup` and the command that records a no for this session

#### Scenario: A repository with no generated files
- **WHEN** the repository has no `openspec-*` skill, its schema copy equals the plugin, and it has both lifecycle actions
- **THEN** the hook prints nothing

#### Scenario: A version that cannot be read
- **WHEN** a generated file has no `generatedBy`, or says `generatedBy: "next"`
- **THEN** the hook names the file as outdated, and it reads `2.3.0-beta.1` as `2.3.0`

#### Scenario: A newer version
- **WHEN** the files say `generatedBy: "2.10.0"`, and the other parts are up to date
- **THEN** the hook prints nothing

#### Scenario: After a clear
- **WHEN** the hook gets the source `clear` in a repository with an outdated setup
- **THEN** it prints nothing about the setup

#### Scenario: The hint is off
- **WHEN** `OPENSPEC_REVIEW_HINT=off` is set
- **THEN** the hook prints nothing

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
