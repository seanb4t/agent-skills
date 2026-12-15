# Spec Delta

## ADDED Requirements

### Requirement: A read check is a verification of a task
`spec_check.py` SHALL accept a read check as the verification of a task. A read check is the words `Verify by a read of`, a path in backticks, a colon and a statement that the document at that path must make. A task MAY hold a verification command and one or more read checks. `spec_check.py` SHALL refuse a read check with no statement, and a read check whose path is outside the repository.

#### Scenario: A task with a read check alone
- **WHEN** a task ends with ``Verify by a read of `README.md`: it says how to turn the export on.`` and `Covers: none`, and holds no `Verify with` command
- **THEN** `spec_check.py` passes that task

#### Scenario: A task with a command and a read check
- **WHEN** a task holds a `Verify with` command and a read check of `docs/export.md`
- **THEN** `spec_check.py` passes that task

#### Scenario: A read check with no statement
- **WHEN** a task holds ``Verify by a read of `README.md`.`` with no colon and no statement, and no `Verify with` command
- **THEN** `spec_check.py` exits 1 and names the task number and the rule `verify`

#### Scenario: A statement that is only the Covers line
- **WHEN** a task holds ``Verify by a read of `README.md`: Covers: none`` and no `Verify with` command
- **THEN** `spec_check.py` exits 1 and names the task number and the rule `verify`

#### Scenario: A read check on a continuation line
- **WHEN** a task holds its read check on an indented line below its first line, and holds no `Verify with` command
- **THEN** `spec_check.py` passes that task

#### Scenario: A read check of a path outside the repository
- **WHEN** a task holds ``Verify by a read of `../notes.md`: it names the flag.``
- **THEN** `spec_check.py` exits 1 and names the task number and the rule `verify`

#### Scenario: A statement that holds the words of a verification
- **WHEN** the statement of a read check is ``it tells the reader to verify with `make check` first.``, and the task holds no `Verify with` command
- **THEN** `spec_check.py` passes that task
- **AND** `make check` is no verification command of the task

#### Scenario: The phrase in a code span
- **WHEN** a task names ``the phrase `Verify by a read of` `` in a code span, and holds a `Verify with` command and no read check
- **THEN** `spec_check.py` passes that task

## MODIFIED Requirements

### Requirement: Each task names the requirements it covers and its verification
The `tasks` instruction SHALL tell the author to end each task with a `Covers:` line and a verification. The `Covers:` line SHALL name one or more requirements of the change's delta specs by their exact names, or `none` for a task that changes no behaviour, such as a doc or a cleanup. `spec_check.py` SHALL refuse a task with no `Covers:` line, a `Covers:` name that is no requirement of the change, a task with no verification, and a `Verify with` that holds no command beside a read check.

#### Scenario: A task traces to a requirement
- **WHEN** a task line ends with `Covers: The plan pass runs three reviewers once` and a `Verify with` command, and that requirement is in the change's delta specs
- **THEN** `spec_check.py` passes that task

#### Scenario: An unknown requirement name
- **WHEN** a task's `Covers:` line names `The plan pass runs twice`, and no delta spec of the change holds that requirement
- **THEN** `spec_check.py` exits 1 and names the task number and the name

#### Scenario: A task with no verification
- **WHEN** a task names its requirements and holds no verification command and no read check
- **THEN** `spec_check.py` exits 1 and names the task number and the rule `verify`

#### Scenario: A Verify with that holds no command beside a read check
- **WHEN** a task holds `Verify with pytest.` with no backticked command, and a read check with a path and a statement
- **THEN** `spec_check.py` exits 1 and names the task number and the rule `verify`
