# Spec Delta

## ADDED Requirements

### Requirement: Each task has its own number
IF two or more tasks of `tasks.md` have the same number, THEN `spec_check.py` SHALL exit 1 and print one line for that number, with the rule `number`.

#### Scenario: Two tasks with one number
- **WHEN** `tasks.md` holds two tasks with the number `1.2`, and one of them holds a read check
- **THEN** `spec_check.py` exits 1 and prints one line with the rule `number` and the number `1.2`

#### Scenario: A proof task that repeats a number
- **WHEN** a proof task and a task of another group have the number `3.1`
- **THEN** `spec_check.py` exits 1 and prints one line with the rule `number` and the number `3.1`

#### Scenario: Numbers that start alike
- **WHEN** `tasks.md` holds the tasks `1.2` and `1.20`, and no number repeats
- **THEN** `spec_check.py` prints no line of the rule `number`
