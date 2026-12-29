# Spec Delta

## MODIFIED Requirements

### Requirement: A duplicate points at a live row
The triage command SHALL refuse five `duplicate` cases. The target is the row itself, or the ledger does not hold it, or it is a `duplicate`, or it holds nothing. A target holds while it is `accepted`, `deferred` or `refuted`, or while the latest round raised it and it is open or `fixed`. Or another row already names this row as its target.

#### Scenario: Self duplicate
- **WHEN** the author runs `triage` on `R-4` with `duplicate --evidence R-4`
- **THEN** the command exits 2 and names the rule, and `review.md` is unchanged

#### Scenario: Chain of duplicates
- **WHEN** `R-5` is a `duplicate` of `R-2` and the author marks `R-6` as a `duplicate` of `R-5`
- **THEN** the command exits 2 and names `R-5`

#### Scenario: Unknown target
- **WHEN** the ledger holds `R-1` to `R-6` and the author marks `R-4` as a `duplicate` of `R-9`
- **THEN** the command exits 2 and names `R-9`

#### Scenario: A target becomes a duplicate
- **WHEN** `R-5` is a `duplicate` of `R-2` and the author marks `R-2` as a `duplicate` of `R-7`
- **THEN** the command exits 2 and names `R-5`

#### Scenario: A resolved target
- **WHEN** `R-2` is `resolved` and the author marks `R-1` as a `duplicate` of `R-2`
- **THEN** the command exits 2 and names `R-2`, and `review.md` is unchanged

#### Scenario: An open target of an earlier round
- **WHEN** `R-2` has no disposition, the latest round did not raise it, and the author marks `R-1` as a `duplicate` of `R-2`
- **THEN** the command exits 2 and names `R-2`

#### Scenario: A target that the operator closed
- **WHEN** `R-2` is `accepted`, `deferred` or `refuted`, and the author marks `R-1` as a `duplicate` of `R-2`
- **THEN** the command records `duplicate`

### Requirement: Closed rows are not re-reported
A closed row is an `accepted`, `deferred`, `refuted` or `duplicate` row. A repeat is a finding with three properties. It carries the row's id. Its key is the same location as the row's key. Its severity ranks no higher than the row's. A sighting of a `duplicate` row is a repeat only if its target is raised in the same round, or the target is `accepted`, `deferred` or `refuted`. A repeat SHALL appear under `## Repeats`, not under `## Findings`, and SHALL not change the verdict.

#### Scenario: Refuted row raised again
- **WHEN** a lens tags a finding `prior: R-4`, `R-4` is `refuted`, and the location key matches the ledger row
- **THEN** `## Repeats` lists `R-4`, `## Findings` has no `R-4` row, and the verdict ignores it

#### Scenario: A closed note comes back as a blocker
- **WHEN** `R-4` is an `accepted` `note` and a finding tags it as a `blocker` at the same location
- **THEN** the `R-4` row of `## Findings` has `mark` `new-evidence` and severity `blocker`, and the verdict is `changes-requested`

#### Scenario: A duplicate whose target is raised
- **WHEN** `R-1` is a `duplicate` of `R-2`, and a round raises `R-2` again and sights `R-1`
- **THEN** `## Repeats` lists `R-1`

#### Scenario: A duplicate whose target was resolved
- **WHEN** `R-1` is the `ctl-verify` row of a failed test, a `duplicate` of the `ctl-requirement` row `R-2`, and `R-2` is `fixed`
- **AND** the retry grades the requirement `MET`, and the test still fails
- **THEN** `## Findings` holds `R-1` with the mark `new-evidence`, its basis says `reopened from duplicate`, and the verdict is `changes-requested`

#### Scenario: A rerun after a duplicate triage
- **WHEN** the author records a row of the latest round as a `duplicate` of a row of that round, and a rerun sights the first and no longer raises the second
- **THEN** the first row is open, and the second stays in the ledger

### Requirement: A narrow round starts a count of retries
WHEN a narrow round asks for a change, the next round SHALL be a retry, or the pass of "A retry with nothing to grade is a pass", and two retries SHALL be allowed after the narrow round. A retry before the narrow round SHALL not count. IF the author recorded a fix and the head did not move, THEN the next round SHALL be refused.

#### Scenario: A failure after two earlier retries
- **WHEN** round 1 is a pass, rounds 2 and 3 are its two retries, round 3 approved, round 4 is a narrow round that asks for a change, and the author commits a fix
- **THEN** round 5 is retry 1 of 2

#### Scenario: A fix that is not committed
- **WHEN** a narrow round asked for a change, a row was triaged `fixed` after it, and the head is still the head of that round
- **THEN** the round is refused, and the message says to commit the fixes first

## ADDED Requirements

### Requirement: A cut quote of a failed run keeps a hash
IF the quote of a `ctl-verify` or `ctl-unmatched` row is longer than 200 characters, THEN the merge SHALL cut it and end it with a hash of the whole text, within 200 characters. A quote of 200 characters or fewer SHALL stay as it is.

#### Scenario: Two long commands
- **WHEN** round 1 recorded a failed run of a command, the operator accepted its row, and round 2 records a failed run of another command with the same first 200 characters
- **THEN** round 2 raises a new `ctl-unmatched` `blocker`, and the verdict is `changes-requested`

#### Scenario: The same long command again
- **WHEN** the operator accepted the row of a long command, and the next round records a failed run of the same command
- **THEN** `## Repeats` lists that row

#### Scenario: A row of an older version
- **WHEN** the ledger holds an accepted row whose quote is the first 200 characters of a long command, and a round records a failed run of that command
- **THEN** the merge raises a new row for it

### Requirement: A retry with nothing to grade is a pass
IF the round would be a verify retry and no row of `## Requirements` in `review.md` is below `MET`, THEN the round SHALL be a pass. The refusals of a retry SHALL apply first. A rerun of an earlier retry that graded nothing SHALL be a pass too.

#### Scenario: The only blocker was refuted
- **WHEN** a verify pass graded each requirement `MET` with one `blocker` finding, the operator refuted it, and a commit follows
- **THEN** the prior step plans a pass, and says that a retry has nothing to grade

#### Scenario: A plan check before the retry
- **WHEN** a verify pass asked for a change, a plan check then wrote `review.md` with no `## Requirements` table, and a commit follows
- **THEN** the next implementation round is a pass

#### Scenario: A requirement below MET
- **WHEN** one row of `## Requirements` is `NOT MET`
- **THEN** the round is a retry

#### Scenario: A file of the change is not committed
- **WHEN** a pass with each requirement `MET` asked for a change, and the prior step runs while a file of the change is not committed
- **THEN** the prior step exits 2, as for any retry
