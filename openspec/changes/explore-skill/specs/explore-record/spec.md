# Spec Delta

## Purpose

Keeps what an exploration found in one file that a script can check, so that a plan starts from decided choices, stated assumptions and a real search for existing solutions.

## ADDED Requirements

### Requirement: A record lives outside the repository until a change adopts it
WHEN the session starts an exploration with a name, `explore_record.py new` SHALL write the record `explore.md` from the template, in a directory of the suite state that belongs to the repository and the name, and print its path. It SHALL refuse a name that has a record already. Each command that takes a name SHALL refuse a name that is not kebab-case.

#### Scenario: A new record
- **WHEN** `new shelf-log --mode full` runs in a repository whose origin is `github.com/o/r`
- **THEN** the file `explore/github.com/o/r/shelf-log/explore.md` exists under the state directory, with `mode: full` and `status: open`
- **AND** the working tree of the repository has no new file

#### Scenario: The name exists
- **WHEN** `new shelf-log` runs a second time
- **THEN** it exits 2, names the path of the record, and leaves the file unchanged

#### Scenario: A name that leaves the directory
- **WHEN** `new`, `check`, `flags` or `adopt` gets the name `../other`
- **THEN** it exits 2 and writes nothing

#### Scenario: A repository with no origin
- **WHEN** a repository has no remote, and `new` runs in one worktree and `list` in another
- **THEN** `list` prints the record

### Requirement: A later session finds the open records
`explore_record.py list` SHALL print one line for each record of the repository whose status is not `adopted`, with its name, its status, its path and the number of items under `## Not yet specified`.

#### Scenario: A record from another worktree
- **WHEN** a record was made in one worktree, and `list` runs in another worktree of the same repository
- **THEN** the line of the record is printed

#### Scenario: A record that cannot be read
- **WHEN** one of two records has no frontmatter
- **THEN** `list` prints both, and the line of that record says `unreadable`

#### Scenario: An exploration that ended without a change
- **WHEN** the status of a record is `not-building`
- **THEN** `list` prints the record with that status

### Requirement: The check names each defect of a record
`explore_record.py check` SHALL print one line for each defect, with the rule, the section or row, and a message. It SHALL exit 0 with no defect, 1 with a defect and 2 when it cannot read the file. With `--ready` it SHALL also apply the rules of a ready record. Without it, an open row SHALL be no defect.

#### Scenario: An open record
- **WHEN** `check` reads a record that has one assumption with the status `open`
- **THEN** it exits 0, and `check --ready` exits 1 and names that assumption

#### Scenario: A missing section
- **WHEN** a full record has no `## Risks` heading
- **THEN** `check` exits 1 and names the heading and the rule `sections`

#### Scenario: A broken table
- **WHEN** a row of `## Choices` has fewer cells than the header
- **THEN** `check` exits 1 and names the section and the rule `table`

#### Scenario: A cell that is not yes or no
- **WHEN** the `hard`, `notice` or `shown` cell of a choice is `maybe` or empty
- **THEN** `check` exits 1 and names the row, the cell and the rule `table`

#### Scenario: No frontmatter
- **WHEN** the file has no frontmatter block
- **THEN** `check` exits 2 and names the file, with no traceback

### Requirement: The mode of a record decides its sections
A record SHALL have the mode `full`, `short` or `skipped`, and `check` SHALL name each other value, or no value, with the rule `mode`. A full record SHALL hold every section of the template except `## Triggers`. A short record SHALL hold `## Problem`, `## Assumptions`, `## Choices`, `## Triggers` and `## Not yet specified`, and the sections that its triggers add. A section with nothing in it SHALL hold `None.`

#### Scenario: A short record
- **WHEN** a short record has no `## Options` heading, and each trigger says `no`
- **THEN** `check` passes the rule `sections`

#### Scenario: An unknown mode
- **WHEN** the mode is `light` or `Full`, or the key is missing
- **THEN** `check` exits 1 and names the rule `mode`

#### Scenario: An empty section
- **WHEN** `## Assumptions` has a heading and no text, or only the HTML comment of the template
- **THEN** `check` exits 1 and names the section and the rule `sections`

### Requirement: The triggers of a short record add its sections
`## Triggers` SHALL hold each of five rows one time, with `yes` or `no`: `stores`, `adds`, `hard`, `visible` and `breaks`. A ready record SHALL give a reason for each `no`. A `yes` SHALL require `## Stored names`, `## Prior art`, `## Options`, `## Walkthrough` or `## Risks`, in this order. A choice with `hard: yes` SHALL not stand beside `hard` with `no`, and a choice with `notice: yes` SHALL not stand beside `visible` with `no`.

#### Scenario: A change with no risk
- **WHEN** each of the five rows says `no` with a reason
- **THEN** `check --ready` asks for no other section

#### Scenario: A change that stores a name
- **WHEN** `stores` says `yes` and the record has no `## Stored names` heading
- **THEN** `check` exits 1 and names `stores`, the heading and the rule `triggers`

#### Scenario: A wrong set of rows
- **WHEN** the row `stores` is missing or stands twice, or a row has the name `other`
- **THEN** `check` exits 1 and names the row and the rule `triggers`

#### Scenario: A no with no reason
- **WHEN** `adds` says `no` and its reason is empty
- **THEN** `check --ready` exits 1 and names `adds` and the rule `triggers`

#### Scenario: A choice that contradicts a trigger
- **WHEN** `C2` has `hard: yes` and the trigger `hard` says `no`
- **THEN** `check` exits 1 and names `C2`, `hard` and the rule `triggers`

### Requirement: The operator sees each choice that matters
Each row of `## Choices` SHALL say who decided, `operator` or `agent`, whether the choice is hard to undo, and whether the operator will notice it. A ready record SHALL hold no choice of the agent that is hard to undo or that the operator will notice, unless the row says that the operator saw it.

#### Scenario: A choice that nobody showed
- **WHEN** a row says `agent`, `notice: yes` and `shown: no`
- **THEN** `check --ready` exits 1 and names the row and the rule `unshown`

#### Scenario: A hard choice that nobody showed
- **WHEN** a row says `agent`, `hard: yes`, `notice: no` and `shown: no`
- **THEN** `check --ready` exits 1 and names the row and the rule `unshown`

#### Scenario: A small choice of the agent
- **WHEN** a row says `agent`, with `no` for both questions and `shown: no`
- **THEN** `check --ready` passes that row

#### Scenario: A thing that the change leaves out
- **WHEN** a row records that something is out of scope, with `agent`, `notice: yes` and `shown: no`
- **THEN** `check --ready` names the row and the rule `unshown`

### Requirement: The options of a hard choice do not share an open assumption
Each choice that is hard to undo SHALL have at least two rows in `## Options`, and each option SHALL name the assumptions that it depends on. A ready record SHALL hold no such choice where each option depends on the same assumption, unless that assumption has the status `tested` or `accepted`.

#### Scenario: Each option takes the name as permanent
- **WHEN** a choice has three options, each depends on `A1`, and `A1` is `open`
- **THEN** `check --ready` exits 1 and names the choice, `A1` and the rule `shared-premise`

#### Scenario: One option breaks the assumption
- **WHEN** one of the three options does not depend on `A1`
- **THEN** `check --ready` passes the rule `shared-premise` for that choice

#### Scenario: No statement of what an option depends on
- **WHEN** the `depends on` cell of an option is empty
- **THEN** `check --ready` exits 1 and names the option and the rule `options`, and the cell `none` passes

#### Scenario: Too few options
- **WHEN** a choice that is hard to undo has no option or one option
- **THEN** `check --ready` exits 1 and names the choice and the rule `options`

### Requirement: Each assumption has an outcome and is kept for later changes
A ready record SHALL hold only assumptions with the status `tested`, with its evidence, `accepted`, by the operator, or `broken`. An accepted assumption that a hard choice depends on SHALL name its engram record, or `none` with a reason.

#### Scenario: An accepted assumption with no record
- **WHEN** `A1` is `accepted`, a hard choice depends on it, and its `memory` cell is empty
- **THEN** `check --ready` exits 1 and names `A1` and the rule `memory`

#### Scenario: Engram is not available
- **WHEN** the `memory` cell says `none: engram was not available`
- **THEN** `check --ready` passes that row

#### Scenario: A tested assumption with no evidence
- **WHEN** `A2` is `tested` and its evidence cell is empty
- **THEN** `check --ready` exits 1 and names `A2` and the rule `assumption`

### Requirement: Each stored name has an answer for five events
Each row of `## Stored names` SHALL name a thing whose name or key the change stores, and say what happens when that thing is renamed, moved, copied, merged, or deleted and made again. A ready record SHALL hold no empty answer. An answer SHALL be allowed to say that the change does not support the event.

#### Scenario: No answer for a rename
- **WHEN** a row has an empty `renamed` cell
- **THEN** `check --ready` exits 1 and names the row, `renamed` and the rule `stored-name`

#### Scenario: An event that is not supported
- **WHEN** the `merged` cell says `not supported: two shelves never become one`
- **THEN** `check --ready` passes that cell

### Requirement: The record shows the search for existing solutions
Each row of `## Prior art` SHALL name a problem and one verdict: `adopt`, `wrap`, `borrow`, `build` or `not-searched`. Each verdict except `not-searched` SHALL name its queries. The first three SHALL name at least one opened `https` source. `build` SHALL name the reason that the nearest candidate does not fit, and `not-searched` the reason that no search ran.

#### Scenario: A verdict from memory
- **WHEN** a row says `adopt` and names a library with no link
- **THEN** `check --ready` exits 1 and names the row and the rule `prior-art`

#### Scenario: Nothing found
- **WHEN** a row says `build` or `adopt` and its `queries` cell is empty
- **THEN** `check --ready` exits 1 and names the row and the rule `prior-art`

#### Scenario: No search tool
- **WHEN** a row says `not-searched` with the reason `no search tool in this session`
- **THEN** `check --ready` passes that row

### Requirement: Each risk and each objection has an answer
A ready record SHALL give each row of `## Risks` the outcome `tested`, `designed-out` or `accepted`, and each row of `## Objections` the answer `fixed`, `refuted` or `accepted`. Each outcome and answer SHALL have evidence. An objection to a hard choice SHALL say that the operator saw it.

#### Scenario: An objection refuted in silence
- **WHEN** an objection names a choice that is hard to undo, with the answer `refuted` and `shown: no`
- **THEN** `check --ready` exits 1 and names the objection and the rule `objection`

#### Scenario: A known risk with no test
- **WHEN** a row of `## Risks` has an empty outcome
- **THEN** `check --ready` exits 1 and names the row and the rule `risk`

### Requirement: The record says whether recall ran
The frontmatter of a record SHALL hold `recall` with the value `done`, or `unavailable` with the reason that the recall check printed. A ready record SHALL not have the value `pending`.

#### Scenario: Recall never ran
- **WHEN** a record still says `recall: pending`
- **THEN** `check --ready` exits 1 and names the rule `recall`

#### Scenario: Engram did not answer
- **WHEN** a record says `recall: unavailable (auth)`
- **THEN** `check --ready` passes the rule `recall`

### Requirement: The session attacks its own record
`## Attack` SHALL hold each of eight rows one time: `premise`, `old-data`, `evidence`, `cells`, `undecided`, `unasked`, `prior-art` and `contradiction`. In a ready record, each row SHALL say what the session looked at, and what it found: `none`, or ids of rows of `## Objections`. Each objection SHALL have an id `O<n>` that at least one row names. A short record with a trigger that says `yes` SHALL also hold `## Attack` and `## Objections`.

#### Scenario: A check that nobody answered
- **WHEN** the `found` cell or the `looked at` cell of `old-data` is empty
- **THEN** `check --ready` exits 1 and names `old-data` and the rule `attack`

#### Scenario: A wrong set of checks
- **WHEN** the row `premise` is missing or stands twice, or a row has the name `other`
- **THEN** `check` exits 1 and names the row and the rule `attack`

#### Scenario: An objection that does not exist
- **WHEN** a `found` cell names `O9`, and `## Objections` has no `O9`
- **THEN** `check --ready` exits 1 and names `O9` and the rule `attack`

#### Scenario: An objection that no check names
- **WHEN** `## Objections` has the row `O2`, and no `found` cell names it
- **THEN** `check --ready` exits 1 and names `O2` and the rule `attack`

#### Scenario: A short record with a yes
- **WHEN** the trigger `stores` says `yes` and the record has no `## Attack` heading
- **THEN** `check` exits 1 and names the heading and the rule `sections`

#### Scenario: An attack that finds nothing
- **WHEN** each row says what the session looked at, and each `found` cell says `none`
- **THEN** `check --ready` passes the rule `attack`

### Requirement: A full record says whether the options agent ran
The frontmatter of a full record SHALL hold `options-agent` with the value `done` or `not-run` with a reason. A ready full record SHALL not have the value `pending`. `options-agent: none needed` SHALL pass only in a record with no choice that is hard to undo.

#### Scenario: The options agent never ran
- **WHEN** a full record still says `options-agent: pending`
- **THEN** `check --ready` exits 1 and names `options-agent` and the rule `challenge`

#### Scenario: The operator declines the cost
- **WHEN** a record says `options-agent: not-run (the operator declined the cost)`
- **THEN** `check --ready` passes the rule `challenge`

#### Scenario: A hard choice with no options agent
- **WHEN** a record says `options-agent: none needed` and one choice is hard to undo
- **THEN** `check --ready` exits 1 and names that choice and the rule `challenge`

### Requirement: A change adopts a ready record
WHEN `explore_record.py adopt` gets a record and a change root, it SHALL check the record with the rules of a ready record, write it to `explore.md` of the change with `status: adopted`, and set the same status in the source. IF the check fails, the status is `not-building` or `adopted`, or the change holds an `explore.md`, THEN it SHALL write nothing.

#### Scenario: A ready record
- **WHEN** `adopt shelf-log --change-root openspec/changes/shelf-log` runs on a ready record
- **THEN** the change holds `explore.md` with `status: adopted`, and `list` does not print the record

#### Scenario: A record that is not ready
- **WHEN** the record has an open assumption
- **THEN** `adopt` exits 1, prints the line of that assumption, and the change holds no `explore.md`

#### Scenario: An exploration that ended
- **WHEN** the status of the record is `not-building`
- **THEN** `adopt` exits 1, names the status, and the change holds no `explore.md`

#### Scenario: A text that looks like a secret
- **WHEN** a cell of the record holds a GitHub token
- **THEN** `adopt` exits 1 and names the section without the text of the line

#### Scenario: Words that are no secret
- **WHEN** a ready record names a row key and a page token, and cites an `https` source of 120 characters, a link to a file at a commit and a gist
- **THEN** `adopt` writes the file

#### Scenario: The change has a record
- **WHEN** the change root holds an `explore.md`
- **THEN** `adopt` and `skip` exit 2, and the file keeps its bytes

### Requirement: A skipped exploration names its reason
`explore_record.py skip` SHALL write `explore.md` with the mode `skipped` to a change root, and the reason on one line under `## Reason`. It SHALL refuse an empty reason, a reason that looks like a secret, and a change that holds `explore.md` already.

#### Scenario: A small fix
- **WHEN** `skip --change-root <root> --reason "one wrong word in an error message"` runs
- **THEN** the change holds `explore.md` with `mode: skipped` and that reason

#### Scenario: A reason with special characters
- **WHEN** the reason holds a backslash, ` #12`, or a line break and then `mode: full`
- **THEN** the mode is `skipped`, and the reason reads back as the same text with each line break as a space

#### Scenario: No reason
- **WHEN** the reason holds only spaces
- **THEN** the command exits 2 and writes nothing

### Requirement: The judge only adds a flag
WHERE a judge is configured, `explore_record.py flags` SHALL ask it whether the operator will notice a choice of the agent, whether that choice is hard to undo, and whether an option depends on an assumption that its row does not name. It SHALL print a flag for a probability of 0.5 or more. It SHALL change no record, and no answer SHALL remove a defect or a flag.

#### Scenario: A choice that the agent called small
- **WHEN** a row says `notice: no`, and the judge answers 0.5 to the question about notice
- **THEN** the command prints a flag that names the row, the question and `0.50`, and it prints no flag for 0.49

#### Scenario: A low answer
- **WHEN** a row says `notice: yes` and `shown: no`
- **THEN** the command asks nothing about notice for that row, and `check --ready` still names it

#### Scenario: No judge
- **WHEN** no judge is configured
- **THEN** the command prints `judge not configured` once and exits 0

### Requirement: The questions to the judge have limits
`explore_record.py flags` SHALL ask at most 60 questions in one run, and SHALL mask each line that the secret pattern of the suite matches before it sends a state. Each state SHALL hold only the row of the choice, or the row of the option and the row of the assumption. The command SHALL print the number of questions and the total cost.

#### Scenario: More questions than the limit
- **WHEN** a record gives 61 questions
- **THEN** the command asks 60 and prints that it stopped at the limit, and with 60 questions it prints no such line

#### Scenario: A line that looks like a secret
- **WHEN** the row of a choice holds a GitHub token
- **THEN** the state that the judge gets does not hold the token

#### Scenario: The judge fails
- **WHEN** the judge exits 3 with `JUDGE_UNAVAILABLE (timeout)` on the first question
- **THEN** the command prints the reason once, asks nothing more, and exits 0
