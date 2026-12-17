# Spec Delta

## Purpose

Gives each agent that challenges an exploration one goal, a brief that holds no framing of the session, and an output form that a script can check.

## ADDED Requirements

### Requirement: A script writes the brief of each agent
`explore_agents.py brief` SHALL write the brief of one role from the record: the goal of the role, the question, the numbered constraints, the paths that the agent reads, and the output form. It SHALL add no other text. The session SHALL have no option that adds text to a brief.

#### Scenario: The brief of the attacker
- **WHEN** `brief attacker` runs on a record with two constraints
- **THEN** the brief holds the goal, the path of the record, the repository root, `K1` and `K2`, and the form of the attacker

#### Scenario: A record with no problem
- **WHEN** the `## Problem` section holds no question
- **THEN** the command exits 1 and writes no brief

### Requirement: The options agent does not learn the design
The brief of the role `options` SHALL hold the question of one choice, the constraints and the facts of the record. It SHALL hold no text from `## Choices`, `## Options`, `## Assumptions`, `## Prior art` or `## Objections` except that question. It SHALL not name the path of the record, and SHALL not say that a design exists.

#### Scenario: A design in the record
- **WHEN** the record has three options for `C1`, and `brief options --choice C1` runs
- **THEN** the brief holds the question of `C1`, and no text of the three options or of the picked answer
- **AND** the brief does not hold the path of the record

#### Scenario: A fact that names an option
- **WHEN** a row of `## Facts` holds the text of an option of `C1`, picked or not
- **THEN** the command exits 1, names the fact, and writes no brief

### Requirement: Each output shows that the agent understood the task
Each output SHALL be one JSON object with a `restated` object, which holds the question in the words of the agent and the ids of all constraints of the brief. `explore_agents.py check-output` SHALL refuse an output with an empty question, a missing constraint id or an id that the brief does not hold.

#### Scenario: A missing constraint
- **WHEN** the brief holds `K1` and `K2`, and the output restates only `K1`
- **THEN** the command exits 1 and names `K2`

#### Scenario: A JSON object with no fence
- **WHEN** the final message of an agent is the JSON object with no code fence around it
- **THEN** the command reads the object, for each of the five roles

### Requirement: The options agent returns comparable options
The output of the role `options` SHALL hold two to four options. Each option SHALL have an id, an answer, the assumptions that it makes, the cost to undo it, its sources and what rules it out. An option with no source SHALL say `unverified`.

#### Scenario: A wrong number of options
- **WHEN** the output holds one option or five options
- **THEN** `check-output options` exits 1 and names the count

#### Scenario: An option with no assumption
- **WHEN** the `assumes` list of an option is empty
- **THEN** `check-output options` exits 1 and names the option

### Requirement: The attacker returns objections and guesses
The output of the role `attacker` SHALL be a report of the evidence contract, with ids `ATTACK-<n>`. Each finding SHALL also name the row of the record that it breaks and a failure scenario. The report SHALL hold a list of what a builder has to guess, and the best case for doing nothing. Zero findings SHALL be valid.

#### Scenario: An objection with no scenario
- **WHEN** a finding has an empty `scenario`
- **THEN** `check-output attacker` exits 1 and names the finding

#### Scenario: A row that does not exist
- **WHEN** a finding names `A9`, and the record has no `A9`
- **THEN** `check-output attacker` exits 1 and names the finding and `A9`

#### Scenario: No objection
- **WHEN** the report has no finding, an empty list of guesses and a case for doing nothing
- **THEN** `check-output attacker` exits 0

### Requirement: A malformed output goes back one time
WHEN an output fails its check for the first time, `check-output` SHALL print `send back` after the defects. WHEN the output of the same run fails again, it SHALL print `dropped`, and the script SHALL refuse to use that output in a later step.

#### Scenario: The second failure
- **WHEN** the same run fails its check twice
- **THEN** the last line of the second check is `dropped`, and its exit status is 1

#### Scenario: A corrected output
- **WHEN** the second output of the run passes
- **THEN** the command exits 0 and a later step accepts the output

### Requirement: A debate starts from a fixed motion
`explore_agents.py debate` SHALL read a motion with a question, two sides `A` and `B`, numbered constraints, weighted criteria, a margin and the side that the session recommends, or `none`. Each weight SHALL be an integer of 1 or more, and the weights SHALL add up to 100. The margin SHALL be a decimal from 0.01 to 4.00 with at most two places. The command SHALL keep a hash of the motion, and each later step SHALL refuse a motion that changed after the first opening.

#### Scenario: Wrong weights
- **WHEN** the weights add up to 90
- **THEN** the command exits 1 and names the sum

#### Scenario: A weight that is no positive integer
- **WHEN** the weights are 110 and -10, or one weight is 12.5, `true` or `NaN`
- **THEN** the command exits 1 and names the criterion

#### Scenario: A margin that decides nothing
- **WHEN** the margin is 0, -0.25, 0.005 or 4.01
- **THEN** the command exits 1 and names the margin, and 0.01 and 0.29 pass

#### Scenario: A weight changes after the openings
- **WHEN** the motion changes after the opening of side `A` passed its check
- **THEN** the next step exits 1 and says that the motion changed

### Requirement: An opening states its claims and its weak point
The opening of a side SHALL hold one to five claims with the ids `A-<n>` or `B-<n>`, each with evidence and a source. It SHALL also hold the best point against its own side, and the evidence that would make it concede. The brief of an opening SHALL not hold the opening of the other side.

#### Scenario: A wrong number of claims
- **WHEN** an opening holds no claim or six claims
- **THEN** `check-output opening` exits 1 and names the count

#### Scenario: The other opening exists
- **WHEN** the opening of side `A` is checked, and then the brief of side `B` is written
- **THEN** the brief of `B` holds no text and no path of the opening of `A`

### Requirement: A rebuttal answers each opposing claim
A rebuttal SHALL answer each claim of the other side one time, with `concede`, `dispute` or `not-relevant`. `dispute` SHALL have evidence, and `not-relevant` SHALL have a reason. A rebuttal SHALL hold no new claim.

#### Scenario: An answer is missing
- **WHEN** side `B` made the claims `B-1` and `B-2`, and the rebuttal of `A` answers only `B-1`
- **THEN** `check-output rebuttal` exits 1 and names `B-2`

#### Scenario: A new claim
- **WHEN** the rebuttal of `A` holds a claim `A-6`
- **THEN** `check-output rebuttal` exits 1 and names `A-6`

### Requirement: The session decides each disputed claim by evidence
The session SHALL mark each disputed claim `upheld`, `struck` or `unresolved`, with evidence, before the brief of the arbiter is written. `brief arbiter` SHALL refuse a disputed claim with no mark. A conceded claim SHALL count as `upheld`.

#### Scenario: A disputed claim with no mark
- **WHEN** `A-2` is disputed, and the marks do not name it
- **THEN** `brief arbiter` exits 1 and names `A-2`

### Requirement: The arbiter does not learn the recommended side
The brief of the arbiter SHALL hold the motion without the recommended side, the checked forms of both sides and the marks of the claims. The ruling that the operator sees SHALL name the recommended side.

#### Scenario: The session recommends a side
- **WHEN** the motion says that the session recommends `A`
- **THEN** the brief of the arbiter does not hold the field, and the printed ruling says that the session recommended `A`

### Requirement: A score cites the claims that support it
The sheet of the arbiter SHALL give each side a low and a high score, as integers from 1 to 5, for each criterion, and SHALL cite at least one claim, or `none` with a reason, for each. A score SHALL cite no struck claim. The low and the high score SHALL be equal unless the score cites an `unresolved` claim.

#### Scenario: A struck claim
- **WHEN** a score cites `B-3`, and `B-3` is `struck`
- **THEN** `check-output arbiter` exits 1 and names the criterion and `B-3`

#### Scenario: A score that is out of range
- **WHEN** a score is 0, 6, 3.5, `true` or `NaN`, or its low score is above its high score
- **THEN** `check-output arbiter` exits 1 and names the criterion

#### Scenario: A range with no open claim
- **WHEN** a score is 2 to 4 and cites only upheld claims
- **THEN** `check-output arbiter` exits 1 and names the criterion

### Requirement: The script computes the ruling
`explore_agents.py ruling` SHALL compute the weighted totals on a scale of 1 to 5. A side SHALL win when its low total exceeds the high total of the other side by the margin or more. IF no side wins so, and a side can still reach the margin within the ranges, THEN the ruling SHALL be `test-first` and name the unresolved claims. In each other case it SHALL be `tie`, and the operator decides.

#### Scenario: A clear winner
- **WHEN** the totals are 4.00 for `A` and 3.40 for `B`, with no range, and the margin is 0.25
- **THEN** the ruling is `A`

#### Scenario: The margin exactly
- **WHEN** the totals are 3.75 and 3.50, with no range, and the margin is 0.25
- **THEN** the ruling is `A`

#### Scenario: An open claim can decide
- **WHEN** the total of `A` is 3.00 to 4.00, the total of `B` is 3.40, and the margin is 0.25
- **THEN** the ruling is `test-first` and names the unresolved claims that the scores cite

#### Scenario: A margin that is no exact binary number
- **WHEN** the totals are 3.29 and 3.00, with no range, and the margin is 0.29
- **THEN** the ruling is `A`

#### Scenario: A range that changes nothing
- **WHEN** the total of `A` is 3.40 to 3.50, the total of `B` is 3.40, and the margin is 0.25
- **THEN** the ruling is `tie`

### Requirement: The judge orders the claims to recheck
WHERE a judge is configured, `explore_agents.py claims` SHALL ask it for each disputed claim whether the quoted evidence supports the claim, and SHALL print the claims from the lowest probability to the highest. It SHALL print each disputed claim, with or without a judge.

#### Scenario: A weak quote
- **WHEN** the judge answers 0.20 for `A-2` and 0.90 for `B-1`
- **THEN** `A-2` comes before `B-1`, and both are in the list

#### Scenario: No judge
- **WHEN** no judge is configured
- **THEN** the command prints each disputed claim in the order of its id, and exits 0

### Requirement: The agents can change nothing
The four explore agents SHALL have no tool that writes a file, runs a shell command, starts an agent or reads engram. They SHALL start without the instruction files of the user and the project. The arbiter SHALL have the `Read` tool only.

#### Scenario: The rendered agents
- **WHEN** the tests read the four rendered Claude Code agent files
- **THEN** each has a tool list, none holds `Write`, `Edit`, `NotebookEdit`, `Bash`, `Agent` or an engram tool, and each has `omitClaudeMd: true`
- **AND** the tool list of `explore-arbiter` is `Read`
