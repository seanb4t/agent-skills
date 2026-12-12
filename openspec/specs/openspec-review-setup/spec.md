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
The `openspec-review-setup` skill SHALL set `schema: spec-driven-reviewed` in the repository's `openspec/config.yaml`. It SHALL add `operations.apply.guidance` and `operations.archive.guidance` entries that name the review. By default it SHALL leave every other line of the file as it was. With `--with-context`, it SHALL also add the one-test commands and the library rows that the operator gives to the `context` field.

#### Scenario: Fresh repository
- **WHEN** the operator runs `/sb-agent-skills:openspec-review-setup` in a repository whose `openspec/config.yaml` says `schema: spec-driven`
- **THEN** the file says `schema: spec-driven-reviewed`, `git diff openspec/config.yaml` shows that line and the two guidance entries only, and `openspec validate` passes

#### Scenario: Changes in flight keep their schema
- **WHEN** the repository has a change whose `.openspec.yaml` says `schema: spec-driven`
- **THEN** `openspec status --change <it> --json` still reports `schemaName: spec-driven` after the skill runs

#### Scenario: Context on request
- **WHEN** the operator runs `/sb-agent-skills:openspec-review-setup --with-context`, names `uv run --with pytest python -m pytest -q <file>::<test>` as the one-test command and `| grepping/hooks/rg_hooklib.py | shell_stages, command_start | shell command reading |` as the library row
- **THEN** `openspec/config.yaml` gains two paragraphs in `context`: one holds `pytest: <that command>`, and one holds the row in the skill's form, `shell command reading: grepping/hooks/rg_hooklib.py (shell_stages, command_start)`
- **AND** `openspec validate` passes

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
- **WHEN** a session starts in a repository whose `openspec/config.yaml` says `schema: spec-driven-reviewed`
- **THEN** the hook prints nothing and exits 0

#### Scenario: No OpenSpec root
- **WHEN** a session starts in a directory with no `openspec/config.yaml` up to the git root
- **THEN** the hook prints nothing and exits 0

#### Scenario: Malformed input
- **WHEN** `openspec/config.yaml` is unreadable, or has no top-level `schema:` line with a plain name, or `cwd` is outside any git repository
- **THEN** the hook prints nothing and exits 0
