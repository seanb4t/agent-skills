# Spec Delta

## ADDED Requirements

### Requirement: An untracked file stops the plan
IF the worktree holds an untracked file that git does not ignore, THEN the plan SHALL fail, write no run, name each such file from the repository root, and print a `git add -N` command for those that are no nested repository.

#### Scenario: A new code file
- **WHEN** a branch holds the untracked file `new_code.py`
- **THEN** the plan fails, and its message names `new_code.py` and holds the command

#### Scenario: The command works
- **WHEN** an operator runs the printed command and plans again, for file names with a space, a newline, a glob character or bytes that are not UTF-8
- **THEN** the plan lists each of these files as added

#### Scenario: A directory that git cannot open
- **WHEN** git cannot open an untracked directory that holds a file
- **THEN** the plan fails and prints the warning of git

#### Scenario: A space in the path of the repository
- **WHEN** the directory of the repository holds a space, and the operator runs the printed command
- **THEN** the command adds the files

#### Scenario: An untracked directory
- **WHEN** an untracked directory holds two files
- **THEN** the message names both files

#### Scenario: A nested repository
- **WHEN** the worktree holds an untracked repository
- **THEN** the message names it apart, and no command adds it

#### Scenario: An ignored file
- **WHEN** the only untracked file matches an ignore rule
- **THEN** the plan runs

#### Scenario: A file added with intent
- **WHEN** a new file was added with `git add -N`
- **THEN** the plan lists it as added

#### Scenario: A run from a subdirectory
- **WHEN** the plan runs in a subdirectory, and an untracked file is outside it
- **THEN** the plan fails and names the file

#### Scenario: A file that appears during the plan
- **WHEN** an untracked file appears after the list of files in the plan
- **THEN** the plan fails and writes no run

### Requirement: A review without the untracked files says so
WHERE the operator passes `--without-untracked`, the plan SHALL run and list the untracked files as not reviewed. The merged report SHALL name each of them, and its overall status SHALL NOT be `DONE`.

#### Scenario: Only untracked files
- **WHEN** the worktree has no change but one untracked file, and the plan has the option
- **THEN** the merged report names the file under Not reviewed, with the status `DONE_WITH_CONCERNS`

#### Scenario: A name that is not one line of text
- **WHEN** the plan has the option, and an untracked name holds a newline or bytes that are not UTF-8
- **THEN** the plan runs, and the JSON and the Markdown report hold the name in its printable form

#### Scenario: No untracked file
- **WHEN** the plan has the option, and there is no untracked file
- **THEN** the report has no Not reviewed part

### Requirement: Each lane reads the diff of the plan
The lanes that run in the session or as suite agents SHALL read the changes from the merge base to the worktree, which the plan reads. WHERE the second reader runs and a change in the worktree is not committed, the reason of its lane SHALL say that it reads commits only.

#### Scenario: An uncommitted change and the second reader
- **WHEN** the plan has `--second-reader`, and a file is staged, a file is edited and not staged, or a file is untracked and the plan has `--without-untracked`
- **THEN** the reason of the second-reader lane says that it reads commits only

#### Scenario: Committed changes and the second reader
- **WHEN** the plan has `--second-reader`, and each change in the worktree is committed
- **THEN** the reason does not say so
