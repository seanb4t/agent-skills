# Spec Delta

## MODIFIED Requirements

### Requirement: A duplicate points at a live row
The triage command SHALL refuse five `duplicate` cases. The target is the row itself, or the ledger does not hold it, or it is a `duplicate`, or it holds nothing. A target holds while it is `accepted`, `deferred` or `refuted`, or while `## Findings` lists it. Or another row already names this row as its target.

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

#### Scenario: A rerun no longer raises the target
- **WHEN** a round resolved the `fixed` row `R-2`, a rerun of that round gives it `fixed` again and does not list it in `## Findings`, and the author marks `R-1` as a `duplicate` of `R-2`
- **THEN** the command exits 2 and names `R-2`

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
- **WHEN** round 1 is a pass, rounds 2 and 3 are its two retries, round 3 approved, round 4 is a narrow round that leaves a requirement below `MET`, and the author commits a fix
- **THEN** round 5 is retry 1 of 2

#### Scenario: A fix that is not committed
- **WHEN** a narrow round asked for a change, a row was triaged `fixed` after it, and the head is still the head of that round
- **THEN** the round is refused, and the message says to commit the fixes first

### Requirement: A verify retry reads only what failed
After the author fixes the `blocker` rows of a verify pass, the controller SHALL run the failed verification commands again and then start one `osr-verify` retry, or the pass of "A retry with nothing to grade is a pass". The retry prompt SHALL name the requirements graded `PARTIAL` or `NOT MET`, and the `false-test` rows, of the last pass. The retry SHALL grade only those items. The merge SHALL keep the `MET` entries of the last pass. A retry SHALL need a commit after the last pass.

#### Scenario: A retry of two requirements
- **WHEN** the last pass graded two requirements `NOT MET` and three `MET`, and the author committed the fixes
- **THEN** the retry prompt names the two requirements, and `review.md` shows the three `MET` entries from the last pass

#### Scenario: No commit since the last pass
- **WHEN** the operator starts a retry with no commit after the last pass
- **THEN** the prior step exits 2 and says that nothing changed

### Requirement: A rerun replaces the round cleanly
A replacing merge SHALL first give each row that the replaced round reopened or regressed its earlier disposition back, from the basis. It SHALL then match each finding to a row of the replaced round by `prior` id, then by location. A matched row SHALL keep its id. A row that the replaced round listed in `## Findings` SHALL keep any disposition, unless the finding ranks higher or a `duplicate` lost its target. Every other matched row SHALL pass the repeat, reopen and regression rules again.

#### Scenario: A rerun undoes a reopen
- **WHEN** round 2 reopened the `deferred` row `R-4`, and a rerun of round 2 does not report `R-4`
- **THEN** `R-4` is `deferred` again

#### Scenario: A rerun of a round that reopened, regressed and repeated
- **WHEN** round 2 reopened a `deferred` blocker, regressed a `fixed` row and repeated a `refuted` row, and a rerun of round 2 reports the same three findings
- **THEN** the marks, `## Repeats`, the `## Rounds` line and the verdict equal those of the first run

#### Scenario: A rerun keeps a reopen of an earlier round
- **WHEN** round 2 reopened the accepted note `R-4`, round 3 reports a blocker at the place of `R-4`, and round 3 runs again
- **THEN** `R-4` stays open as a blocker with no override, and the verdict is `changes-requested`

#### Scenario: A rerun keeps the duplicate rules
- **WHEN** round 2 reopened the duplicate `R-5` of `R-2`, the author then marks `R-2` a duplicate of `R-5`, and a rerun of round 2 does not report `R-5`
- **THEN** `R-5` stays open, so no two rows name each other

#### Scenario: A row closed between two runs comes back higher
- **WHEN** the author accepts the note `R-1` after a round, and a rerun of that round reports a blocker at `R-1`
- **THEN** `R-1` is open with the mark `new-evidence`, and the verdict is `changes-requested`

#### Scenario: A rerun no longer raises the target of a duplicate
- **WHEN** the author records a row of the latest round as a `duplicate` of another row of that round, and a rerun reports the first and not the second
- **THEN** the first row is open, and the verdict counts it

## ADDED Requirements

### Requirement: A cut quote of a failed run keeps a hash
IF the quote of a `ctl-verify` or `ctl-unmatched` row is longer than 200 characters, THEN the merge SHALL cut it and end it with a hash of the whole text, within 200 characters. A quote of 200 characters or fewer SHALL stay as it is.

#### Scenario: Two long commands
- **WHEN** round 1 recorded a failed run of a command, the operator accepted its row, and round 2 records a failed run of another command with the same first 200 characters
- **THEN** round 2 raises a new `ctl-unmatched` `blocker`, and the verdict is `changes-requested`

#### Scenario: The same long command again
- **WHEN** the operator accepted the row of a long command, and the next round records a failed run of the same command
- **THEN** `## Repeats` lists that row

#### Scenario: The limit of the cut
- **WHEN** one failed command has 200 characters and another has 201
- **THEN** the quote of the first is the whole command, and the quote of the second has at most 200 characters and ends in the hash

#### Scenario: Two long verification rows
- **WHEN** two matrix rows with failed runs have `<scenario>: <covered_by>` texts that share their first 200 characters
- **THEN** the ledger holds two `ctl-verify` rows

#### Scenario: A row of an older version
- **WHEN** the ledger holds an accepted row whose quote is the first 200 characters of a long command, and a round records a failed run of that command
- **THEN** the merge raises a new row for it

### Requirement: A retry with nothing to grade is a pass
IF the round would be a verify retry and no row of `## Requirements` in `review.md` is below `MET`, THEN the round SHALL be a pass. The refusals of a retry SHALL apply first. This SHALL hold for a rerun of a retry too. That pass SHALL carry the live failed runs of the earlier rounds, a rerun those of the replaced run too, and no passed one, and its merge SHALL need a run of each `Verify with` command.

#### Scenario: The only blocker was refuted
- **WHEN** a verify pass graded each requirement `MET` with one `blocker` finding, the operator refuted it, and a commit follows
- **THEN** the prior step plans a pass, and says that a retry has nothing to grade

#### Scenario: A plan check before the retry
- **WHEN** a verify pass asked for a change, a plan check then wrote `review.md` with no `## Requirements` table, and a commit follows
- **THEN** the next implementation round is a pass

#### Scenario: A rerun of a retry that graded nothing
- **WHEN** an older retry kept every requirement `MET` from an earlier round, and the prior step runs at its head again
- **THEN** the round is a pass

#### Scenario: A failed command that the pass does not run
- **WHEN** a verify pass with each requirement `MET` recorded a failed run of a `Verify with` command, its row was recorded `fixed`, and `--runs` of the next pass holds no run of that command
- **THEN** the merge exits 2 and names the command

#### Scenario: A failed test that the new matrix no longer names
- **WHEN** a verify pass recorded a failed run of the test of a matrix row, and the next pass names another test for that row and holds no run of the failed one
- **THEN** `## Verification runs` still holds the failed run, and the verdict is `changes-requested`

#### Scenario: A requirement below MET
- **WHEN** one row of `## Requirements` is `NOT MET`
- **THEN** the round is a retry

#### Scenario: A file of the change is not committed
- **WHEN** a pass with each requirement `MET` asked for a change, and the prior step runs while a file of the change is not committed
- **THEN** the prior step exits 2, as for any retry
