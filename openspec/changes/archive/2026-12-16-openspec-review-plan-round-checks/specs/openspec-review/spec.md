# Spec Delta

## ADDED Requirements

### Requirement: A later plan round checks the tasks of the intent table
WHEN a check round of the plan phase starts and `review.md` holds rows in `## Intent`, the prior step SHALL write one failure line for each task that a row names and that holds no read check in `tasks.md`. The line SHALL name the rule `intent`, the task and the item. IF the source of a row is `what-changes` and the text of its item is not in `proposal.md`, THEN the step SHALL skip the row. A plan pass SHALL not check the rows, because it writes the table again.

#### Scenario: A removed read check
- **WHEN** a row of `## Intent` names `task 2.3`, its item is still in `proposal.md`, and the author removed the read check of task 2.3 before a check round
- **THEN** the prior step prints a failure line with the rule `intent`, the task `2.3` and the item
- **AND** the merge of that round writes a `ctl-spec` `blocker` with that line

#### Scenario: A removed task
- **WHEN** a row of `## Intent` names `task 2.3`, its item is still in `proposal.md`, and `tasks.md` holds no task 2.3 in a check round
- **THEN** the prior step prints a failure line with the rule `intent` and the task `2.3`

#### Scenario: A read check that is still there
- **WHEN** each task that the rows of `## Intent` name holds a read check in a check round
- **THEN** the prior step prints no line of the rule `intent`

#### Scenario: One of two tasks lost its read check
- **WHEN** a row of `## Intent` names `task 2.3` and `task 2.4`, its item is still in `proposal.md`, and only task 2.4 holds a read check
- **THEN** the prior step prints one line of the rule `intent`, and it names the task `2.3`

#### Scenario: An item that the proposal dropped
- **WHEN** a `what-changes` row of `## Intent` names `task 2.3`, and the author removed both the read check of task 2.3 and the item from `proposal.md`
- **THEN** the prior step prints no line of the rule `intent`

#### Scenario: A part of the goal
- **WHEN** a `goal` row of `## Intent` names `task 2.3`, its item is not in `proposal.md`, and task 2.3 holds no read check
- **THEN** the prior step prints a failure line with the rule `intent` and the task `2.3`

#### Scenario: A new plan pass
- **WHEN** a row of `## Intent` names a task with no read check, and the operator starts a pass with `--full --reason`
- **THEN** the prior step prints no line of the rule `intent`, and the plan agents can start

#### Scenario: A record with no intent table
- **WHEN** a check round starts, and `## Intent` of `review.md` holds only `None.`
- **THEN** the prior step prints no line of the rule `intent`
