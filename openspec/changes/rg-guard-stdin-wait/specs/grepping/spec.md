## ADDED Requirements

### Requirement: The rg guard denies a search that would wait on standard input
The guard SHALL deny a top-level `rg` command that nothing pipes or redirects into when it reads standard
input: with the path `-` or `-f -`, or with no path while the command text holds an input redirect or a
here-document mark. The reason SHALL give a command with a path, or ask for the patterns in another form.
When the guard cannot tell, it SHALL allow.

#### Scenario: A search with no path after a here-document
- **WHEN** a command writes a file with a here-document and then runs `rg foo`
- **THEN** the guard denies it, and the reason holds `rg foo .`

#### Scenario: A search with no path and nothing that leaves the input open
- **WHEN** the command is `rg foo`, with no input redirect and no here-document mark
- **THEN** the guard does not deny it

#### Scenario: A dash as the path
- **WHEN** the command is `rg foo -`
- **THEN** the guard denies it, and the reason holds `rg foo .`

#### Scenario: A search that has its input
- **WHEN** a pipe or an input redirect feeds the `rg` call, or the call has a path, or `xargs` runs it
- **THEN** the guard does not deny it

#### Scenario: A search that the guard does not read
- **WHEN** the `rg` call stands in a group, a loop, a function, a substitution or a `-c` script, runs in
  the background, or holds a flag that the guard does not know or a word that the shell splits
- **THEN** the guard does not deny it

### Requirement: The grepping skill states how to keep rg from waiting
The skill SHALL tell an agent to give `rg` a path unless a pipe or a redirect feeds it. Its ripgrep
reference SHALL state the behavior of the shell tool that the guard rests on, the version in which it was
observed, and two commands that show whether it still holds.

#### Scenario: The skill text
- **WHEN** `SKILL.md` and `references/ripgrep.md` of the skill are read
- **THEN** `SKILL.md` tells the agent to give `rg` a path
- **AND** the reference names the observed version and holds the two probe commands
