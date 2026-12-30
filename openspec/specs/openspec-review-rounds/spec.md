# openspec-review-rounds Specification

## Purpose
An OpenSpec review runs in rounds over one ledger per change. The ledger gives each row a stable id and records the author's triage. It tells the next round what it must not raise again, so that a series of rounds can end.

## Requirements

### Requirement: The ledger lives in review.md
`review_merge.py merge` SHALL keep one ledger per change in the `## Ledger` section of `review.md`. The ledger SHALL hold every row of every round of both phases. Each row SHALL have its id, its first round, its last round, its severity and its scope. It SHALL also have its location key, its disposition, its basis and its override mark. Round numbers SHALL count up across both phases.

#### Scenario: First round
- **WHEN** the merge writes the first `review.md` of a change with three findings
- **THEN** `## Ledger` holds `R-1`, `R-2` and `R-3`, each with `first` and `last` equal to 1 and an empty disposition

#### Scenario: Earlier file without a ledger
- **WHEN** the merge runs on a change whose `review.md` has no `## Ledger` section
- **THEN** the new ledger starts at `R-1` in round 1, and the merge prints `started a ledger`

#### Scenario: Unreadable ledger
- **WHEN** a hand edit leaves a `## Ledger` line with fewer cells than the header
- **THEN** the merge and the triage command exit 2, print that line, and leave `review.md` unchanged

#### Scenario: The ledger crosses the phase switch
- **WHEN** a change has two plan rounds with rows `R-1` to `R-5` and the first implementation round finds one new defect
- **THEN** the new row is `R-6` with `first` equal to 3, `## Rounds` holds three lines, and `## Plan review (<date>)` still holds the plan findings and matrix

### Requirement: The location key survives the ledger
The location key SHALL be the `location()` tuple of the first evidence item, with whitespace squashed, written whole as compact JSON. It SHALL hold the whole quote, up to the 200 characters that the schema allows. Reading a ledger row back SHALL give the key that was written. The repeat and reopen tests SHALL compare keys with `same_location()`, so a path line within two lines is the same location.

#### Scenario: A long quote repeats
- **WHEN** a closed row's quote has 200 characters and the next round tags it with the same quote
- **THEN** the merge counts it as a repeat, and a quote of 121 characters gives the same result

#### Scenario: A quote with a line break
- **WHEN** a closed row's quote holds a line break and the next round tags it with the same quote
- **THEN** the merge counts it as a repeat

#### Scenario: A quote with a pipe
- **WHEN** a closed row's artifact quote holds `a | b` and the next round tags it with the same quote
- **THEN** the merge counts it as a repeat, and the parsed key has the same parts as the written key

#### Scenario: A path line moves
- **WHEN** a closed row cites line 40 of a path, and the next round tags it at line 42, and later at line 43
- **THEN** line 42 is a repeat, and line 43 reopens the row as new evidence

### Requirement: Row ids are stable and never reused
The merge SHALL give each new row the next unused `R-<n>` id, by numeric order. A row that a lens tags with `prior` SHALL keep that id. The merge SHALL never reuse an id, also after the row is closed or removed. The frontmatter SHALL carry `next_id`. The merge SHALL refuse with exit 2 a ledger that holds one id twice, or whose `next_id` is missing or not above its highest id. Two findings with different `prior` ids SHALL never merge by location.

#### Scenario: A ledger whose ids can repeat
- **WHEN** `review.md` holds `R-1` twice, or its `next_id` is 2 while the ledger holds `R-2`
- **THEN** the merge exits 2, names the problem, and `review.md` is unchanged

#### Scenario: New row in round 2
- **WHEN** round 1 wrote `R-1` to `R-6` and round 2 finds one untagged finding at a new location
- **THEN** the new row is `R-7`

#### Scenario: Ids past nine
- **WHEN** the ledger holds `R-1` to `R-10` and `R-10` is closed
- **THEN** the next new row is `R-11`

#### Scenario: Tagged repeat
- **WHEN** a round 2 finding carries `prior: R-3`
- **THEN** its row in `## Findings` has the id `R-3`, and the ledger row `R-3` has `last` equal to 2

#### Scenario: Two findings tag one id
- **WHEN** two round 2 findings at different places both carry `prior: R-3`
- **THEN** `## Findings` holds one `R-3` row with both claims and both actions

#### Scenario: Two tagged ids at one place
- **WHEN** a finding with `prior: R-3` cites line 10 of a path and a finding with `prior: R-4` cites line 11
- **THEN** `## Findings` holds an `R-3` row and an `R-4` row

#### Scenario: An untagged finding between two tagged ids
- **WHEN** a finding with `prior: R-3` cites line 10, one with `prior: R-4` cites line 12, and an untagged finding cites line 11
- **THEN** `## Findings` holds an `R-3` row with two claims and an `R-4` row with one

### Requirement: Every prior id names a ledger row
The merge SHALL refuse with exit 2 a finding whose `prior` id is not in the ledger it reads. It SHALL do so with or without `prior.json`. The schema SHALL give `prior` the pattern `^R-[1-9][0-9]*$`.

#### Scenario: No prior file
- **WHEN** the handoff directory holds no `prior.json`, the ledger holds `R-1` to `R-4`, and a finding carries `prior: R-9`
- **THEN** the merge exits 2, names `R-9`, and `review.md` is unchanged

### Requirement: Controller rows have a stable key
A controller row SHALL get a ledger id like a lens row. Its evidence quote SHALL name its subject: the lens and its status for `ctl-lens`, the scenario for `ctl-absent`, `ctl-not-run`, `ctl-uncovered` and `ctl-weak`, the scenario and its `covered_by` text for `ctl-verify`, and the command for `ctl-unmatched`. Its location key SHALL come from `location()`, as for a lens row.

#### Scenario: Two partial lenses
- **WHEN** the lenses `approach` and `fit` both report `partial`
- **THEN** the ledger holds two `ctl-lens` rows with two ids

#### Scenario: A partial lens becomes blocked
- **WHEN** the `ctl-lens` row for a `partial` `approach` is `accepted` and the next round reports `approach` as `blocked`
- **THEN** `## Findings` holds a new `ctl-lens` row with a new id

### Requirement: Controller rows count in-change
Every controller row SHALL have the scope `in-change`. A controller row with the key of a closed ledger row SHALL count as a repeat.

#### Scenario: A partial lens holds the verdict
- **WHEN** a lens reports `partial` with no findings, and every other lens is `ok` with only `note` rows
- **THEN** the `ctl-lens` row has scope `in-change`, and the verdict is `approve-with-notes`

#### Scenario: Accepted controller row
- **WHEN** the `ctl-lens` row for `approach` is `accepted` and the next round reports `approach` as `partial` again
- **THEN** `## Repeats` lists that id, and it does not change the verdict

### Requirement: The author's triage is recorded per row
`review_merge.py triage --change-root <dir> <id>... <disposition>` SHALL record one disposition on one or more ledger rows. The dispositions SHALL be `fixed`, `accepted`, `deferred`, `refuted` and `duplicate`. `accepted`, `deferred` and `refuted` SHALL need `--reason` of 10 or more characters. `duplicate` SHALL need `--evidence` with another id. Triage SHALL refuse `resolved`. The ledger SHALL accept `resolved` from the merge, and triage SHALL keep its own list of five dispositions.

#### Scenario: Reason at the limit
- **WHEN** the author refutes a row with a reason of 9 characters, and then with one of 10 characters
- **THEN** the first run exits 2 with `review.md` unchanged, and the second records `refuted`

#### Scenario: Resolved by hand
- **WHEN** the author runs `triage --change-root <dir> R-3 resolved`
- **THEN** the command exits 2, says that only a follow-up round sets `resolved`, and `review.md` is unchanged

### Requirement: A fixed row names its commit
The disposition `fixed` SHALL need `--evidence` that `git rev-parse --verify <evidence>^{commit}` resolves, and SHALL record the full commit id. `fixed` SHALL also write the number of the latest row of `## Rounds` into the `fixed_after` cell of the row.

#### Scenario: Fixed row
- **WHEN** the latest row of `## Rounds` is round 2, and the author runs `triage --change-root <dir> R-3 fixed --evidence abc1234`
- **THEN** the ledger row `R-3` shows `fixed` with the full 40-character id of that commit as its basis, and `2` as `fixed_after`

#### Scenario: A moving ref
- **WHEN** the author runs `triage` with `fixed --evidence HEAD`
- **THEN** the basis holds the full id that `HEAD` names at that moment, not the word `HEAD`

#### Scenario: Evidence that is no commit
- **WHEN** the author runs `triage` with `fixed` and the id of a tree object
- **THEN** the command exits 2, says that the evidence is no commit, and `review.md` is unchanged

#### Scenario: Two rows fixed by one commit
- **WHEN** the author runs `triage --change-root <dir> R-3 R-4 fixed --evidence abc1234`
- **THEN** `R-3` and `R-4` both show `fixed` with the full id of `abc1234`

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

### Requirement: Every row can be closed, and a closed blocker is an override
`accepted`, `deferred`, `refuted` and `duplicate` SHALL apply to a row of any severity and any scope. If the row is a `blocker`, the ledger SHALL set its override mark to `operator override`. `review.md` SHALL list every `accepted` and `deferred` row under `## Accepted`, with its severity, its reason and its ticket.

#### Scenario: Accepted blocker
- **WHEN** the operator runs `triage --change-root <dir> R-2 accepted --reason "known limit of v1" --ticket none` on the `in-change` `blocker` `R-2`
- **THEN** the ledger row `R-2` shows `accepted` and `operator override`, and `## Accepted` lists `R-2` with its reason

#### Scenario: Refuted blocker
- **WHEN** the operator runs `triage --change-root <dir> R-3 refuted --reason "the cited line is a test"` on the `blocker` `R-3`
- **THEN** the ledger row `R-3` shows `refuted` and `operator override`

#### Scenario: Accepted note
- **WHEN** the operator runs `triage --change-root <dir> R-5 accepted --reason "true, no action" --ticket none` on the `note` `R-5`, with a stub `gh` and a stub `bd` on `PATH`
- **THEN** `## Accepted` lists `R-5` with an empty ticket cell, and neither stub records a call

### Requirement: One command closes every open row
`triage --change-root <dir> --accept-open --reason <text> --ticket <target>` SHALL give `accepted` to every row of the latest round's `## Findings` that has no disposition. With `--severity <word>`, it SHALL take only the open rows of that severity. A word outside the severity enum of the schema SHALL exit 2. It SHALL open one ticket for all of its rows, and record every row after that ticket exists. With no such row, it SHALL print `no open rows`, exit 0 and leave `review.md` unchanged.

#### Scenario: Bulk accept
- **WHEN** `R-6`, `R-7` and `R-8` have no disposition and the operator runs `--accept-open` with `--ticket none`
- **THEN** all three rows show `accepted` with the same reason, and `## Accepted` lists the three

#### Scenario: Nothing open
- **WHEN** every row of the latest round has a disposition and the operator runs `--accept-open`
- **THEN** the command prints `no open rows`, exits 0, and `review.md` is unchanged

#### Scenario: After the phase switch
- **WHEN** plan rounds 1 and 2 left `R-2` open, and implementation round 3 has the open rows `R-6` and `R-7`
- **THEN** `--accept-open` closes `R-6` and `R-7` and leaves `R-2` unchanged

#### Scenario: Only the suggestions
- **WHEN** `R-6` is an open `should-fix`, `R-7` and `R-8` are open `suggestion` rows, and the operator runs `--accept-open --severity suggestion --ticket none`
- **THEN** `R-7` and `R-8` show `accepted`, and `R-6` has no disposition

#### Scenario: A retry after a failed ticket
- **WHEN** `gh issue create` fails for an `--accept-open` of three rows, and the operator runs the same command again after the fault clears
- **THEN** the first run exits 2 and leaves `review.md` unchanged
- **AND** the second run opens one ticket and records it on all three rows

#### Scenario: An unknown severity word
- **WHEN** the operator runs `--accept-open --severity sugestion --ticket none`
- **THEN** the command exits 2, names the word and the valid words, and `review.md` is unchanged

### Requirement: The ticket target is chosen each time
For `accepted` and `deferred`, the triage command SHALL need `--ticket gh`, `--ticket beads` or `--ticket none`, and SHALL have no default. `deferred` SHALL refuse `--ticket none`. With `gh` it SHALL open a GitHub issue in the repository, and with `beads` it SHALL create a bead. It SHALL record the issue URL or the bead id as the row's ticket. The skill SHALL ask the operator for the target before each triage.

#### Scenario: No target given
- **WHEN** the operator runs `triage --change-root <dir> R-4 accepted --reason "known limit"` without `--ticket`
- **THEN** the command exits 2, names the three targets, and opens nothing

#### Scenario: Deferred without a ticket
- **WHEN** the operator runs `triage --change-root <dir> R-4 deferred --reason "next change" --ticket none`
- **THEN** the command exits 2, says that `deferred` needs a ticket, and `review.md` is unchanged

#### Scenario: GitHub target
- **WHEN** the operator defers `R-4` with `--ticket gh`
- **THEN** the command opens one issue whose body names the change and `R-4`, and the ledger row holds the issue URL

### Requirement: Triage recomputes the verdict
After it records a disposition, the triage command SHALL recompute the verdict and write it in the frontmatter. It SHALL use the rows of `## Findings`, which are the rows of the latest round, and the coverage matrix. It SHALL count a row whose disposition is empty or `fixed`, and skip every other row. A row of an earlier round that is not in `## Findings` SHALL not count. The `round` value SHALL not change.

#### Scenario: Accepting the last blocker
- **WHEN** `R-2` is the only `blocker` of the latest round, every other row is a `note`, and the operator accepts `R-2`
- **THEN** the frontmatter verdict changes from `changes-requested` to `approve`, and the frontmatter `round` is unchanged

#### Scenario: Fixed does not clear a blocker
- **WHEN** `R-2` is the only `blocker` and the author runs `triage --change-root <dir> R-2 fixed --evidence abc1234`
- **THEN** the verdict stays `changes-requested`

#### Scenario: A fixed row of an earlier round
- **WHEN** `R-2` was a `blocker` of round 1, is `fixed`, and round 2 does not report it
- **THEN** round 2's `## Findings` has no `R-2` row, and `R-2` does not count in the verdict

### Requirement: A round does not start over untriaged rows
`review_merge.py prior --change-root <dir> --handoff <dir>` SHALL first delete any `<handoff>/prior.json` and any `prior:` line of its prompt files. Take the rows of the latest round with severity `blocker`, `should-fix` or `suggestion`. While one has no disposition, the command SHALL exit 2 and name the untriaged ids. A `note` row SHALL need no disposition, and neither SHALL a lens row that the round reruns, or a `ctl-absent` or `ctl-ungraded` row in a round that starts `verify`.

#### Scenario: Open row left over
- **WHEN** `R-2` is an untriaged `should-fix` of the latest round, and the handoff holds an old `prior.json`
- **AND** the controller runs `prior`
- **THEN** the command exits 2, names `R-2`, and the handoff holds no `prior.json`

#### Scenario: A retry over a partial verify
- **WHEN** the only untriaged row of the latest round is the `ctl-lens` row of `verify`, and the prior step plans a verify retry
- **THEN** the command exits 0 and writes `prior.json`

#### Scenario: A full pass over a partial lens
- **WHEN** the only untriaged row of the latest round is the `ctl-lens` row of `plan-approach`, and the controller runs `prior --full --reason "the plan-approach lens was partial"`
- **THEN** the command exits 0 and writes `prior.json`

#### Scenario: A lens row that the round does not rerun
- **WHEN** the only untriaged row of the latest plan round is the `ctl-lens` row of `plan-approach`, and the prior step plans a `check` round
- **THEN** the command exits 2 and names that row

### Requirement: The prior file reaches every lens
If no action row is untriaged, `prior` SHALL write `prior.json` with each ledger row's id, severity, scope, disposition, claim and location key. It SHALL add a `prior:` line with that path to each `prompts/<agent>.txt` of the handoff. With no `review.md` or no ledger, it SHALL write an empty list and exit 0.

#### Scenario: Prior file
- **WHEN** every action row of the latest round has a disposition, the handoff holds two prompt files, and the controller runs `prior`
- **THEN** `prior.json` holds one entry per ledger row, and both prompt files end with a `prior:` line that holds its path

#### Scenario: First round
- **WHEN** the controller runs `prior` on a change with no `review.md`
- **THEN** `prior.json` holds an empty list and the command exits 0

#### Scenario: Prior runs twice
- **WHEN** the controller runs `prior` twice on the same handoff
- **THEN** each prompt file holds exactly one `prior:` line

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

### Requirement: New evidence reopens a closed row
If a finding carries the id of a closed row and is not a repeat, the merge SHALL reopen the row. Of several findings with that id, one that is not a repeat SHALL reopen the row. It SHALL clear the disposition and the override mark, and write `reopened from <disposition>` in the basis. The row's severity SHALL become the higher of its own and the finding's. It SHALL set the `mark` cell of the `## Findings` row to `new-evidence`. The row SHALL count in the verdict of the merge and of the gate.

#### Scenario: New evidence
- **WHEN** a lens tags a finding `prior: R-4`, `R-4` is a `deferred` `blocker`, and its first evidence item cites another place
- **THEN** the `R-4` row of `## Findings` has `mark` `new-evidence`, and the ledger row has an empty disposition and an empty override mark
- **AND** the merge verdict and the gate verdict are both `changes-requested`

#### Scenario: One of two findings is new
- **WHEN** `R-3` is `refuted`, one finding tags it at its location key, and a second finding tags it at another place
- **THEN** `R-3` is reopened with `mark` `new-evidence`, and `## Repeats` does not list it

### Requirement: A fixed row that comes back is a regression
A finding tagged with the id of a `fixed` row SHALL appear under `## Findings` with `mark` `regression`. It SHALL count in the verdict with the higher of the row's severity and the finding's, as a reopened row does. The ledger SHALL clear its disposition and its override mark, and write `regressed from fixed <commit>` in the basis.

#### Scenario: Regression
- **WHEN** `R-3` is a `fixed` row and a round 3 finding carries `prior: R-3`
- **THEN** the `R-3` row of `## Findings` has `mark` `regression`, and the ledger row has an empty override mark
- **AND** `## Rounds` counts one regression for round 3

#### Scenario: A regression keeps the higher severity
- **WHEN** `R-3` is a `fixed` blocker and a later finding with severity `note` carries `prior: R-3`
- **THEN** the `R-3` row of `## Findings` has severity `blocker`, and the verdict is `changes-requested`

### Requirement: Each round reports new rows and repeats
`review.md` SHALL hold a `## Rounds` table with one line per round. Each line SHALL have the round, the phase, the head, the digest, the verdict and the counts of new rows, repeats and regressions. The digest SHALL be the SHA-256 of the change's artifact files without `review.md`. The frontmatter SHALL carry `round`.

#### Scenario: Two rounds
- **WHEN** round 1 wrote six rows and round 2 has one new row, two repeats and one regression
- **THEN** `## Rounds` has two lines, and the line for round 2 shows 1 new, 2 repeats and 1 regression

### Requirement: A round is the phase, the head and the digest
A round SHALL be named by its phase, its head and its digest. If a merge has all three of the latest round, it SHALL replace that round. A changed artifact on the same head SHALL give a new round.

#### Scenario: A changed artifact on the same head
- **WHEN** round 1 ran at head `00c1f76`, the author edits `design.md` without a commit, and the controller runs the merge at the same head
- **THEN** `## Rounds` holds two lines with different digests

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

### Requirement: A rerun drops a row that it no longer reports
In a replacing merge, a row that the replaced round first raised, with no match, no disposition and no `duplicate` row that names it, SHALL leave the ledger, and its id SHALL not be given again. A row of an earlier round with no match, and a replaced row with no match and a disposition, SHALL stay in the ledger.

#### Scenario: Same head twice
- **WHEN** the merge writes round 2 with `R-7` and `R-8`, and the author accepts `R-7`
- **AND** a rerun on the same head reports `R-7` at its location and does not report `R-8`
- **THEN** `## Rounds` holds one line for round 2, and `R-7` is still `accepted`
- **AND** the ledger has no `R-8`, and the next new row is `R-9`

### Requirement: The judge is advisory
With judging on, the merge SHALL ask the judge, for each lens or verify finding, whether its scope and its severity fit the claim. For each untagged finding at the location of a closed ledger row, it SHALL ask whether the finding repeats that row. An answer SHALL only add a flag to the `judge` column of the row. It SHALL never change a severity, a scope, a disposition, a repeat count or the verdict. The thresholds SHALL be 0.6 for a choice and 0.5 for a repeat.

#### Scenario: Disagreement flagged
- **WHEN** a lens writes `scope: in-change` and the judge's top scope label is `beyond-scope` with probability 0.6
- **THEN** the row's `judge` cell is `scope? beyond-scope 0.60`, and the row's scope and the verdict are unchanged

#### Scenario: Below the threshold
- **WHEN** the judge's top scope label differs from the lens with probability 0.59
- **THEN** the row's `judge` cell is empty

#### Scenario: Possible repeat flagged
- **WHEN** an untagged finding has the location key of the `refuted` row `R-4` and the judge answers yes with probability 0.5
- **THEN** the row's `judge` cell is `repeat? R-4 0.50`, and the row counts as new

#### Scenario: Repeat below the threshold
- **WHEN** an untagged finding has the location key of the `refuted` row `R-4` and the judge answers yes with probability 0.49
- **THEN** the row's `judge` cell is empty

### Requirement: The judge degrades and reports its cost
The judge is the command of `--judge`, or else the command that `SB_AGENT_SKILLS_JUDGE` names. With `--no-judge`, or with no judge command, the merge SHALL ask nothing. If the judge answers that it is unavailable, the merge SHALL print `JUDGE_UNAVAILABLE` with the reason once, ask nothing more, and write the review. It SHALL write a `## Judge` line with the number of questions, the sum of `cost_usd` and any reason to stop asking. It SHALL print the same line.

#### Scenario: Judge unavailable
- **WHEN** the judge prints `JUDGE_UNAVAILABLE (timeout)` and exits 3
- **THEN** the merge exits 0, prints `JUDGE_UNAVAILABLE (timeout)` once, and every `judge` cell is empty

#### Scenario: Cost recorded
- **WHEN** the merge asks ten questions that each report `cost_usd` 0.001
- **THEN** stdout and the `## Judge` line say 10 questions and 0.010 USD

### Requirement: The judge has limits
The merge SHALL ask at most 60 questions per run. It SHALL skip a question whose state is longer than `JUDGE_STATE_CHARS` of `suite_review.py`, and a skipped question SHALL not count toward the cap. The state SHALL pass through `secret_quote()` of `openspec_review_lib.py`, which replaces a secret-looking line with a marker.

#### Scenario: Question cap
- **WHEN** a handoff holds 31 findings, which need 62 questions
- **THEN** the merge asks 60, and the `## Judge` line says `stopped: cap of 60 questions`

#### Scenario: Exactly at the cap
- **WHEN** a handoff holds 30 findings, which need 60 questions
- **THEN** the merge asks 60, and the `## Judge` line has no `stopped:` part

#### Scenario: State limit
- **WHEN** the state of one question is one character longer than `JUDGE_STATE_CHARS`
- **THEN** the merge skips that question and asks the next one, and a state of exactly `JUDGE_STATE_CHARS` characters is sent

#### Scenario: Secret line
- **WHEN** the `design.md` heading that a `scope_basis` cites holds the line `api_key = sk_live_0123456789abcdef`
- **THEN** the state that the stub judge receives holds the marker in place of that line

#### Scenario: A claim that names a key
- **WHEN** a finding's claim is `The ledger location key is cut at 120 characters.`
- **THEN** the state that the stub judge receives holds that claim unchanged

### Requirement: The ledger keeps the judge flag
`## Ledger` SHALL have a `judge` column. The merge SHALL copy the `judge` cell of each `## Findings` row to its ledger row. The ledger cell SHALL stay after a later round that does not report the row. A later flag on the same row SHALL replace the earlier one.

#### Scenario: Flag kept after its round
- **WHEN** round 1 flags `R-4` with `severity? suggestion 0.72`, and round 2 does not report `R-4`
- **THEN** after round 2 the ledger row `R-4` still shows `severity? suggestion 0.72`

#### Scenario: A ledger with no judge column
- **WHEN** the `## Ledger` table of `review.md` has no `judge` column
- **THEN** the merge reads every judge cell as empty and exits 0

### Requirement: A verify retry reads only what failed
After the author fixes the `blocker` rows of a verify pass, the controller SHALL run the failed verification commands again and then start one `osr-verify` retry, or the pass of "A retry with nothing to grade is a pass". The retry prompt SHALL name the requirements graded `PARTIAL` or `NOT MET`, and the `false-test` rows, of the last pass. The retry SHALL grade only those items. The merge SHALL keep the `MET` entries of the last pass. A retry SHALL need a commit after the last pass.

#### Scenario: A retry of two requirements
- **WHEN** the last pass graded two requirements `NOT MET` and three `MET`, and the author committed the fixes
- **THEN** the retry prompt names the two requirements, and `review.md` shows the three `MET` entries from the last pass

#### Scenario: No commit since the last pass
- **WHEN** the operator starts a retry with no commit after the last pass
- **THEN** the prior step exits 2 and says that nothing changed

### Requirement: A third failed verify escalates
The implementation phase SHALL allow at most two retries after a verify pass or a narrow round. If the second retry still fails an entry, the merge SHALL write `verdict: changes-requested` and an `## Escalation` section under `# Review`. It SHALL name each failed entry and say that the operator picks whether the spec, the code or the test is wrong. No further pass SHALL start until the delta specs change or `--full --reason` is given. A change to the delta specs SHALL start the count again.

#### Scenario: Escalation
- **WHEN** the second retry grades `The gate names the file` as `NOT MET`
- **THEN** `review.md` says `verdict: changes-requested` and holds `## Escalation` that names that requirement

#### Scenario: A fourth pass is refused
- **WHEN** the operator starts a third retry with no change to the delta specs and no `--full`
- **THEN** the prior step exits 2 and names the escalation

#### Scenario: The spec changed
- **WHEN** the author changes the requirement in its delta spec after the escalation
- **THEN** the next verify pass runs, and it counts as the first pass

### Requirement: Old review records stay readable
The merge SHALL read a `## Rounds` row of an earlier record, with a `full` or `follow-up` kind and lens names that no longer exist, as a past round. It SHALL keep the earlier rows of the ledger and their dispositions. It SHALL ignore a `fixes` list or a graded scenario of an earlier record.

#### Scenario: A record from the follow-up design
- **WHEN** `review.md` holds three rounds of kinds `full`, `follow-up` and `follow-up`, and the merge writes a verify pass
- **THEN** `## Rounds` holds four rows, and every ledger row keeps its disposition

### Requirement: A verify retry splits its requirements into batches
WHEN the prior step plans a verify retry, it SHALL split the requirements that the retry grades into batches. It SHALL use the limits of a verify pass. The retry grades each requirement of `## Requirements` whose grade is not `MET`, a `not graded` row included. Each batch prompt SHALL hold the `retry rows:` line of the retry. The `retry requirements:` line SHALL name the requirements of its batch only.

#### Scenario: A retry after a partial pass
- **WHEN** the last pass graded 15 requirements `MET` and left 20 of one capability `not graded`, and the author committed a fix
- **THEN** the prior step writes two batch prompt files, and their `retry requirements:` lines together name the 20 requirements

#### Scenario: A small retry
- **WHEN** the last pass graded two requirements `NOT MET`
- **THEN** the prior step writes `prompts/osr-verify.txt` with one `retry requirements:` line that names both, and no batch file

### Requirement: A lens row does not block the rerun of its lens
WHEN the planned round starts a lens again, the prior step SHALL let the open `ctl-lens` row of that lens through with no disposition. A `--full` pass starts every lens of its phase. A verify retry and a narrow round start `verify`. The prior step SHALL list the row in `prior.json` with an empty disposition.

#### Scenario: The row reaches the lens
- **WHEN** the prior step plans a verify retry over the open `ctl-lens` row `R-158` of `verify`
- **THEN** `prior.json` holds `R-158` with an empty disposition

### Requirement: A rerun lens row closes after the lens returns ok
This requirement covers a lens whose open `ctl-lens` row the prior step let through, but not a row that is older than a narrow round of the present run. WHEN the merge reads an `ok` envelope from that lens, it SHALL set the row's disposition to `resolved`. Its basis SHALL name the round. WHEN that lens is still `partial` or `blocked`, the row SHALL stay open, and its `last` round SHALL be the new round. The merge SHALL match the row by its lens, whatever the status.

#### Scenario: The lens returns ok
- **WHEN** the `ctl-lens` row `R-158` of `verify` is open, and every verify batch of the retry reports `ok`
- **THEN** the ledger row `R-158` has the disposition `resolved`, and its basis names the retry round

#### Scenario: The lens is partial again
- **WHEN** the `ctl-lens` row `R-158` of `verify` is open, and one verify batch of the retry reports `partial`
- **THEN** `R-158` stays open with the retry as its `last` round, and the ledger gets no second `ctl-lens` row for `verify`

#### Scenario: Partial, then blocked
- **WHEN** the open `ctl-lens` row `R-158` says `verify partial`, and one verify batch of the retry reports `blocked`
- **THEN** `R-158` stays open, its claim names `blocked`, and the ledger gets no second `ctl-lens` row for `verify`

### Requirement: The gap rows of a partial verify do not block a verify rerun
WHEN the planned round starts `verify`, the prior step SHALL let the open `ctl-absent` and `ctl-ungraded` rows of the latest round through with no disposition, as it does the `ctl-lens` row of `verify`. A verify pass, a verify retry and a narrow round start `verify`. The prior step SHALL list each such row in `prior.json` with an empty disposition.

#### Scenario: A retry over the gap rows
- **WHEN** the untriaged rows of the latest round are the `ctl-lens` row of `verify`, the `ctl-absent` row `R-31` and the `ctl-ungraded` row `R-40`, and the prior step plans a verify retry
- **THEN** the command exits 0, and `prior.json` holds `R-31` and `R-40` with an empty disposition

#### Scenario: A gap row beside a real row
- **WHEN** the untriaged rows of the latest round are the `ctl-absent` row `R-31` and the `should-fix` row `R-7` of `verify`, and the prior step plans a verify retry
- **THEN** the command exits 2 and names `R-7`, not `R-31`

### Requirement: The merge resolves a gap row that it no longer raises
The merge derives the `ctl-absent` and `ctl-ungraded` rows from the matrix and the grades of each round. WHEN a merge with `verify` does not raise an open gap row again, it SHALL set the row to `resolved` with the basis `resolved in round <n>: the merge no longer raises it`. A gap row that it raises again SHALL stay open, with the new round as its `last` round. WHEN a merge replaces a round, `undo_round` SHALL reopen each row that the replaced round resolved in this way.

#### Scenario: The retry fills the gaps
- **WHEN** `R-31` is the open `ctl-absent` row of the scenario `Unknown flag`, and `R-40` is the open `ctl-ungraded` row of the requirement `The tool prints help`
- **AND** the retry grades `The tool prints help` and adds a matrix row for `Unknown flag`
- **THEN** `R-31` and `R-40` have the basis `resolved in round 2: the merge no longer raises it`

#### Scenario: A scenario still without a row
- **WHEN** `R-31` is the open `ctl-absent` row of `Unknown flag`, and the retry grades its requirement but adds no matrix row for it
- **THEN** `R-31` stays open with the retry as its `last` round, and the ledger gets no second row for `Unknown flag`

#### Scenario: A record of the merge before batches
- **WHEN** an earlier round left `The tool prints help` as `not graded` with an open `ctl-absent` row `R-31` for its scenario, and the retry ends `partial` without a grade for it
- **THEN** the merge adds one `ctl-ungraded` row for `The tool prints help`, and `R-31` has the basis `resolved in round 2: the merge no longer raises it`

#### Scenario: A replaced retry
- **WHEN** a merge at the same head, phase and digest replaces the retry that resolved `R-31`, and the new envelopes raise `R-31` again
- **THEN** `R-31` is open, with the new round as its `last` round

### Requirement: A verify retry carries only live failed runs
WHEN the merge writes a verify retry, it SHALL keep each old run of `## Verification runs` that passed. It SHALL keep an old failed run only while the run is live. A live run has a `Verify with` command of `tasks.md` at the head. A run that names a test of a matrix row of the retry is also live. The merge SHALL drop every other old failed run. A run of the retry SHALL replace an old run of the same command.

#### Scenario: The fix replaced the failed command
- **WHEN** round 1 recorded a failed run of command A, the `Verify with` command of a task, and its `ctl-unmatched` row was recorded `fixed`
- **AND** the fix replaced A with B in `tasks.md`, and the retry recorded only a passed run of B
- **THEN** `## Verification runs` of the retry holds no run of A
- **AND** the retry does not raise the row of A again, and the ledger shows that row `resolved`, with no `regression` mark

#### Scenario: The failed command did not change
- **WHEN** round 1 recorded a failed run of a `Verify with` command A, and its row was recorded `fixed`
- **AND** `tasks.md` still holds A, and the retry recorded no run of A
- **THEN** `## Verification runs` of the retry still holds the failed run of A, and the retry raises its row again

#### Scenario: A failed test of a carried matrix row
- **WHEN** round 1 recorded a failed run of the test of a matrix row, and the retry keeps that row
- **AND** the retry recorded no run of that test
- **THEN** the retry keeps the failed run, and that row is `verified` `fail`

#### Scenario: An old passed run
- **WHEN** round 1 recorded a passed run whose command is in neither `tasks.md` nor the matrix of the retry
- **THEN** `## Verification runs` of the retry still holds that run

#### Scenario: The retry ran the command again
- **WHEN** round 1 recorded a failed run of command A, and the retry recorded a passed run of A
- **THEN** `## Verification runs` of the retry holds one run of A, with exit 0

### Requirement: A verify batch of a retry reads only its own fixed rows
The `osr-verify` body of Claude Code SHALL name the fixed rows that a batch of a retry or a narrow round reads. These are the rows of `retry rows:` that belong to the requirements of its `verify requirements:` line. Batch 1 SHALL also read each row that belongs to no requirement of any batch of the round. The prior step SHALL keep one shared `retry rows:` line in each batch prompt.

#### Scenario: The rows a batch reads
- **WHEN** the prior step plans a retry with two verify batches, and each batch has one requirement with a fixed row
- **THEN** the `verify requirements:` line of each batch prompt names the requirement of that batch and not the one of the other batch

#### Scenario: Batch prompts keep the shared line
- **WHEN** the prior step plans a retry with two verify batches and two fixed rows
- **THEN** each batch prompt holds the same `retry rows:` line, which names both rows

### Requirement: A rerun of a retry drops what the replaced retry wrote
WHEN a merge replaces a verify retry, it SHALL drop each grade and each matrix row that the replaced retry wrote, before it reads the new envelopes. A requirement that the replaced retry graded and the rerun leaves out SHALL show `not graded`. The merge SHALL raise a gap row for what the rerun leaves out, as it does in a round that replaces nothing.

#### Scenario: A requirement that the rerun leaves out
- **WHEN** a retry graded `The tool prints help` as `MET`, and a rerun at the same head ends `partial` with no grade for it
- **THEN** `## Requirements` shows `The tool prints help` as `not graded`, the ledger holds an open `ctl-ungraded` `blocker` for it, and the verdict is `changes-requested`

#### Scenario: A scenario that the rerun leaves out
- **WHEN** a retry added a matrix row for `Unknown flag`, and a rerun at the same head grades its requirement but gives no row for it
- **THEN** the coverage matrix holds no row for `Unknown flag`, and the ledger holds an open `ctl-absent` row for it

#### Scenario: What an earlier round wrote
- **WHEN** round 1 graded a requirement `MET` and gave its scenario a matrix row, and the retry in round 2 did not grade it
- **AND** a rerun of round 2 runs
- **THEN** `## Requirements` keeps that grade with the round `1`, and the coverage matrix keeps that row

### Requirement: A retry replaces only the matrix rows of what it grades
A verify retry SHALL ignore a matrix row whose scenario belongs to no requirement that it grades, and SHALL print that row.

#### Scenario: A row of another requirement
- **WHEN** the test of requirement A failed in round 1, and a retry that grades B alone gives a row with another test for a scenario of A
- **THEN** the coverage matrix keeps the row of A from round 1 with its failed run, and the verdict is `changes-requested`

### Requirement: Requirements that share a scenario name keep their matrix rows
A matrix row names no requirement. WHEN a verify retry grades each requirement with a scenario name and gives a row for each, the new rows SHALL replace the old rows of that name. Otherwise each old row of an earlier round SHALL stay, but one new row SHALL replace one old row that names the same test. A `ctl-absent` row SHALL show that a name has fewer matrix rows than requirements with a grade.

#### Scenario: A retry of one of the two requirements
- **WHEN** round 1 gave requirements A and B a matrix row each for `Unknown flag`, the test of the row of A failed, and the retry in round 2 grades B alone
- **THEN** the coverage matrix keeps the row of A with its failed run, and the verdict is `changes-requested`

#### Scenario: Two rows of one requirement
- **WHEN** the test of the row of A failed in round 1, and a retry that grades B alone gives two rows for `Unknown flag`
- **THEN** the coverage matrix keeps the row of A with its failed run

#### Scenario: One row for two requirements
- **WHEN** A and B are graded, and the coverage matrix holds one row for `Unknown flag`
- **THEN** the ledger holds an open `ctl-absent` row for `Unknown flag`

#### Scenario: One test for two requirements
- **WHEN** A and B have a row each with the same test, and a retry that grades B alone gives one row with that test
- **THEN** the coverage matrix holds a row of round 1 and the row of the retry

#### Scenario: A retry of both requirements
- **WHEN** the retry gives A and B a row each for `Unknown flag`, and no run names the test of the row of A
- **THEN** the coverage matrix holds both new rows, the row of A is `not-run`, and the verdict is not `approve`

### Requirement: A verification run names its round
Each run of `## Verification runs` SHALL name the round that recorded it. A run that a retry carries from an earlier round SHALL keep the number of that round. The merge SHALL read a run with no round, from a record of an earlier version, as a run of an earlier round.

#### Scenario: A carried run and a new run
- **WHEN** round 1 recorded a passed run of command A, and the retry in round 2 recorded only a run of command B
- **THEN** `## Verification runs` holds the run of A with the round 1 and the run of B with the round 2

#### Scenario: A record with no rounds
- **WHEN** a merge replaces a retry, and `## Verification runs` holds a passed run of command A that names no round
- **THEN** `## Verification runs` still holds the run of A

### Requirement: A rerun of a retry drops the runs of the replaced retry
WHEN a verify retry replaces a verify retry, the merge SHALL drop each run that the replaced retry recorded. The requirement "A verify retry carries only live failed runs" SHALL apply only to the runs of earlier rounds.

#### Scenario: A passed run that the rerun leaves out
- **WHEN** a retry recorded a passed run of the test of a matrix row of round 1, and a rerun at the same head records no run of that test
- **THEN** `## Verification runs` holds no run of that test, and the matrix row is `not-run`

#### Scenario: The runs of an earlier round
- **WHEN** round 1 recorded a passed run of A and a failed run of B, a `Verify with` command of `tasks.md`
- **AND** the retry in round 2 and a rerun of round 2 record neither command
- **THEN** the merge exits 0, and `## Verification runs` holds both runs with the round 1

#### Scenario: A failed run that the rerun repeats
- **WHEN** a retry recorded a failed run of a `Verify with` command, and a rerun at the same head records a passed run of it
- **THEN** `## Verification runs` holds one run of that command, with exit 0 and the round of the rerun

### Requirement: A rerun of a retry refuses to lose a live failure
This requirement covers each run of `review.md` that a rerun of a verify retry does not carry, if it failed or has a `Verify with` command. IF `--runs` holds no run of its command, THEN the merge SHALL exit 2, name the command and leave `review.md` as it was. A failed run SHALL be free to leave only if it names the test of a matrix row that the rerun replaced with rows whose tests ran, and no `Verify with` command and no other matrix row names it.

#### Scenario: A failed run that the rerun leaves out
- **WHEN** a retry recorded a failed run of a `Verify with` command of `tasks.md`, and a rerun at the same head records no run of that command
- **THEN** the merge exits 2 and names the command, and `review.md` does not change

#### Scenario: A failed run whose matrix row the rerun leaves out
- **WHEN** round 1 left a requirement `not graded`, and the retry gave its scenario a matrix row and recorded a failed run of the test of that row
- **AND** a rerun at the same head ends `partial` with neither the row nor a run of that test
- **THEN** the merge exits 2 and names the command, and `review.md` does not change

#### Scenario: A failed run of a matrix row of an earlier round
- **WHEN** round 1 gave a scenario a matrix row, and the retry in round 2 kept that row and recorded a failed run of its test, which `tasks.md` does not name
- **AND** a rerun of round 2 records no run of that test
- **THEN** the merge exits 2 and names the command, and `review.md` does not change

#### Scenario: A failed run of an earlier round whose matrix row the rerun leaves out
- **WHEN** round 1 recorded a failed run of a test, and only the matrix row that the retry in round 2 added names that test
- **AND** a rerun of round 2 gives neither the row nor a run of that test
- **THEN** the merge exits 2 and names the command, and `review.md` does not change

#### Scenario: Two reruns in a row
- **WHEN** a retry recorded a failed run of a test, and the first rerun repeats that run but gives no matrix row that names the test
- **AND** a second rerun records no run of that test
- **THEN** the second merge exits 2 and names the command, and `review.md` does not change

#### Scenario: A failed run beside a shared scenario name
- **WHEN** two requirements share the scenario `Unknown flag`, the retry gave one of them a row and recorded a failed run of its test
- **AND** a rerun at the same head gives neither that row nor a run of that test
- **THEN** the merge exits 2 and names the command, and `review.md` does not change

#### Scenario: A row that names no test
- **WHEN** a retry recorded a failed run of the test of a matrix row, and a rerun at the same head gives that scenario a row of status `missing` and records no run of that test
- **THEN** the merge exits 2 and names the command, and `review.md` does not change

#### Scenario: A command that fails again
- **WHEN** a retry recorded a failed run of a `Verify with` command, and a rerun at the same head records a failed run of it too
- **THEN** the merge exits 0, and `## Verification runs` holds one failed run of that command with the round of the rerun

#### Scenario: A passed run of a task command
- **WHEN** a retry recorded a passed run of a `Verify with` command of `tasks.md`, and a rerun at the same head records no run of that command
- **THEN** the merge exits 2 and names the command, and `review.md` does not change

#### Scenario: A new test that did not run
- **WHEN** a retry recorded a failed run of the test of a matrix row, and a rerun gives that scenario a row with another test and records no run of it
- **THEN** the merge exits 2 and names the command of the first test, and `review.md` does not change

#### Scenario: A failed run of a test that the rerun replaced
- **WHEN** a retry recorded a failed run of the test of a matrix row, and a rerun at the same head gives that scenario a row with another test and records a run of it
- **AND** `tasks.md` and the matrix of the rerun do not name the first test
- **THEN** the merge does not refuse, and `## Verification runs` holds no run of the first test

### Requirement: A resolved row that comes back opens again
A `resolved` row is not a closed row, because the merge set it and not the operator. WHEN a finding or a controller row matches a `resolved` row, the merge SHALL clear the disposition and write `reopened from resolved` in the basis. A `ctl-absent` or `ctl-ungraded` row SHALL take the severity of the new sighting, and any other row the higher of the two. The row SHALL appear under `## Findings` with the `mark` `new-evidence` and count in the verdict. A `ctl-lens` row SHALL get a new row instead.

#### Scenario: A gap that an earlier round resolved
- **WHEN** round 2 resolved the `ctl-absent` row `R-1` of `Unknown flag`, and a rerun of the retry in round 3 grades its requirement but gives no row for that scenario
- **THEN** `R-1` is open under `## Findings`, `## Repeats` does not list it, and the verdict is `approve-with-notes`

#### Scenario: An ungraded requirement that an earlier round resolved
- **WHEN** round 2 resolved the `ctl-ungraded` row `R-1`, and a rerun of the retry in round 3 leaves that requirement out
- **THEN** `R-1` is an open `blocker`, and the verdict is `changes-requested`

#### Scenario: A requirement that fails again
- **WHEN** round 2 resolved the `ctl-requirement` row `R-1`, and the verify pass in round 3 grades that requirement `NOT MET`
- **THEN** `R-1` is an open `blocker`, and the verdict is `changes-requested`

#### Scenario: A finding that comes back lower
- **WHEN** round 2 resolved a `blocker` of `osr-verify`, and a finding of round 3 names that row with the severity `should-fix`
- **THEN** the row is an open `blocker`, and the verdict is `changes-requested`

### Requirement: A rerun resolves what a first run resolves
WHEN a merge replaces a round, it SHALL resolve a `fixed` row or a `ctl-lens` row under the same conditions as a merge that replaces nothing. A row whose fix was recorded after the replaced round SHALL stay `fixed`, because the rerun does not read that commit. A finding that names a `ctl-lens`, `ctl-absent` or `ctl-ungraded` row as its earlier row SHALL get a row of its own, because the merge closes those rows with no triage.

#### Scenario: A lens that the rerun completes
- **WHEN** a retry ended `partial` and kept the `ctl-lens` row `R-2` open, and a rerun at the same head ends `ok`
- **THEN** `R-2` is `resolved`

#### Scenario: A finding that names an open lens row
- **WHEN** `R-2` is an open `ctl-lens` row, and an `ok` envelope holds a `blocker` that names `R-2` as its earlier row
- **THEN** the finding is an open `blocker` with a new id, `R-2` is `resolved`, and the verdict is `changes-requested`

#### Scenario: A fix between the two runs
- **WHEN** the author records `R-1` of round 2 as `fixed` after that round, and a rerun of round 2 does not report `R-1`
- **THEN** `R-1` stays `fixed`

### Requirement: An ungraded requirement alone does not escalate
IF each open `blocker` of the second retry is a `ctl-ungraded` row, THEN the merge SHALL write no `## Escalation` section and no escalation in `## Rounds`. Otherwise `## Escalation` SHALL name each other open `blocker`. WHEN a merge replaces an escalated round, the decision of the round SHALL name an escalation only if the new merge escalates. After a last retry with no escalation, the prior step of a later head SHALL exit 2 and name the rerun at the head of that retry and `--full --reason`.

#### Scenario: The last retry leaves out a requirement
- **WHEN** the second retry grades each failed requirement `MET` and leaves out `The tool prints help`, which is `not graded`
- **THEN** the verdict is `changes-requested`, and `review.md` holds no `## Escalation`

#### Scenario: A failed requirement beside an ungraded one
- **WHEN** the second retry grades one requirement `NOT MET` and leaves out `The tool prints help`, which is `not graded`
- **THEN** `## Escalation` names the first requirement and not `The tool prints help`

#### Scenario: A new commit after a last retry with no escalation
- **WHEN** the second retry left `The tool prints help` ungraded and did not escalate, and the prior step runs at a later head
- **THEN** it exits 2, says that the retry left requirements ungraded, and does not say that the round escalated

#### Scenario: A complete rerun of an escalated round
- **WHEN** a rerun of the escalated second retry grades each requirement `MET`
- **THEN** `review.md` holds no `## Escalation`, and the decision of that round names no escalation

### Requirement: A round starts no agent without its prompt file
IF a round starts agents, and one of them has no `prompts/<agent>.txt` in the handoff or that file has no value for its `phase:`, `change root:` or `head:` line, THEN the prior step SHALL exit 2 and leave no `prior.json`. The message SHALL name each such file, each absent line, and the `.txt` files of `prompts/` that belong to no agent of the round.

#### Scenario: A prompt file has another name
- **WHEN** a round starts the three plan agents, and `prompts/` holds `approach.txt`, `osr-plan-fit.txt` and `osr-plan-edges.txt`
- **THEN** the prior step exits 2, its message names `osr-plan-approach.txt` as absent and `approach.txt` as found, and the handoff holds no `prior.json`

#### Scenario: A prompt file lacks a line that the gate reads
- **WHEN** a round starts the three plan agents, and `osr-plan-fit.txt` has no `head:` line or an empty one
- **THEN** the prior step exits 2, and its message names `osr-plan-fit.txt` and `head`

#### Scenario: The verify prompt lacks a line that the gate reads
- **WHEN** a round starts `osr-verify`, and `osr-verify.txt` has no `change root:` line
- **THEN** the prior step exits 2, and its message names `change root`

#### Scenario: The verify prompt has another name
- **WHEN** a round starts `osr-verify`, and `prompts/` holds only `verify.txt`
- **THEN** the prior step exits 2, and its message names `osr-verify.txt` as absent and `verify.txt` as found

#### Scenario: A batched verify prompt lacks a line
- **WHEN** an earlier run of the prior step wrote two batch prompts, `osr-verify.base` has no `head:` line, and the prior step runs again
- **THEN** it exits 2, and its message names `osr-verify.base` and `head`

#### Scenario: The session corrects the name
- **WHEN** the prior step refused for `approach.txt`, and the session renames it to `osr-plan-approach.txt` and runs the prior step again
- **THEN** the command exits 0 and writes `prior.json`

#### Scenario: The round starts no agent
- **WHEN** `prompts/` holds no file, and the round is a plan check or its spec check fails
- **THEN** the prior step exits 0 and writes `prior.json`

### Requirement: A round after an approval grades what changed
WHEN the latest implementation round asked for no change, and a commit then changed a reviewed file that no recorded patch keeps current, the next round SHALL be of the kind `narrow`. It SHALL grade each requirement whose evidence, or a test of whose matrix rows, names a changed file, and each requirement whose grade is not `MET`. A quoted line of the evidence SHALL not name a file. The merge SHALL keep the grades and the matrix rows of the other requirements.

#### Scenario: One late test case
- **WHEN** round 1 approved five requirements, and one commit then changes a test file that the matrix row of one requirement names
- **THEN** the prior step prints `narrow`, the verify prompt names that requirement only, and `review.md` keeps the other four grades with the round 1

#### Scenario: A file that two requirements name
- **WHEN** one commit changes a file that the evidence of one requirement and the matrix row of another requirement name
- **THEN** the narrow round grades both requirements

#### Scenario: A deleted file
- **WHEN** one commit deletes a file that the evidence of one requirement names, and the file list against the base still holds the file
- **THEN** the narrow round grades that requirement

#### Scenario: A requirement with no grade
- **WHEN** round 1 ended with `approve-with-notes` and one requirement `not graded`, and one commit changes a file that another requirement names
- **THEN** the narrow round grades both requirements

#### Scenario: A shared scenario name
- **WHEN** a changed file belongs to requirement A, and requirement B has a scenario with the same name as one of A
- **THEN** the narrow round grades A and B

#### Scenario: A chain of shared names
- **WHEN** a changed file belongs to A, A shares a scenario name with B, and B shares another scenario name with C
- **THEN** the narrow round grades A, B and C

#### Scenario: The approval came from a retry
- **WHEN** round 1 asked for a change, the retry in round 2 approved, and one commit then changes a file that one requirement names
- **THEN** round 3 is a narrow round that grades that requirement

#### Scenario: A new file mode
- **WHEN** one commit changes only the file mode of a file that a requirement names, and the text of another file that a second requirement names
- **THEN** the narrow round grades both requirements

#### Scenario: A cited file that the change never edited
- **WHEN** the evidence of one requirement names a file that the change did not edit, a merge of the default branch changes that file, and one commit changes a file that a second requirement names
- **THEN** the narrow round grades both requirements

#### Scenario: The base edited a reviewed file
- **WHEN** a merge of the default branch edits another line of a reviewed file that the change edits, and one commit changes a file that one requirement names
- **THEN** the narrow round grades that requirement only, and its `changed files:` line does not name the file of the merge

#### Scenario: The branch edited a file that the base edited too
- **WHEN** a merge of the default branch edits a reviewed file, and a commit of the branch then edits that file
- **THEN** the `changed files:` line names the file

### Requirement: A round that cannot be narrow is a pass
IF a changed file that is no unnamed document does not show which requirements to grade again, or the operator asks for `--full`, THEN the round after an approval SHALL be a pass over the whole change. The line of the prior step SHALL give the reason. If one file is the reason and it is no delta spec, the line SHALL name it.

#### Scenario: A file that no requirement names
- **WHEN** one commit changes a reviewed `.py` file that no evidence and no matrix row names
- **THEN** the next round is a pass, and its line names that file

#### Scenario: One named file and one other file
- **WHEN** one commit changes a file that a requirement names and a `.yaml` file that no requirement names
- **THEN** the next round is a pass, and its line names the second file

#### Scenario: A path that ends like another path
- **WHEN** one commit changes `a/b.py`, and the evidence and the matrix rows name only `x/a/b.py` and `a/b.pyi`
- **THEN** the next round is a pass, and its line names `a/b.py`

#### Scenario: A quote that mentions a file
- **WHEN** one commit changes `a/b.py`, and only the quoted line of one evidence item holds that path
- **THEN** the next round is a pass, and its line names `a/b.py`

#### Scenario: A file name with a line break
- **WHEN** one commit adds a file whose name holds a line break
- **THEN** the next round is a pass, and its line shows the name on one line

#### Scenario: The head of the round before is gone
- **WHEN** the repository holds no commit for the head of the latest round
- **THEN** the next round is a pass, and its line says so

#### Scenario: The operator asks for a pass
- **WHEN** round 1 approved, one commit changes a file that a requirement names, and the prior step runs with `--full --reason`
- **THEN** the next round is a pass that grades each requirement

#### Scenario: A new file
- **WHEN** one commit adds a test file or a documentation page to the change
- **THEN** the next round is a pass, and its line names that file

#### Scenario: A text edit of the proposal
- **WHEN** one commit changes the text of `proposal.md` of the change
- **THEN** the next round is a pass, and its line names `proposal.md`

#### Scenario: A checkbox mark
- **WHEN** one commit only marks a checkbox of `tasks.md`, and another changes a file that one requirement names
- **THEN** the next round is a narrow round

#### Scenario: The delta specs changed
- **WHEN** one commit changes a delta spec
- **THEN** the next round is a pass that grades each requirement

#### Scenario: A wrong base
- **WHEN** the file list of the change against the base misses a file of `## Reviewed files` that is outside the change directory and is not `openspec/review.json`
- **THEN** the next round is a pass, and its line says that the base misses a reviewed file

#### Scenario: A record with no reviewed files
- **WHEN** `review.md` holds no `## Reviewed files` section
- **THEN** the next round is a pass

#### Scenario: A change that is not committed
- **WHEN** a file of the change directory has an edit that is not committed
- **THEN** the next round is a pass

#### Scenario: No changed file
- **WHEN** each reviewed file has its reviewed content, one requirement is `not graded`, and the head moved
- **THEN** the next round is a pass

### Requirement: Two narrow rounds lead to a pass
WHEN the implementation phase holds two narrow rounds since its latest pass, the next round after an approval SHALL be a pass, unless no round is needed, and its line SHALL say that the limit is the reason.

#### Scenario: A second late commit
- **WHEN** round 1 is a pass, round 2 is narrow and approved, and one commit changes a file that one requirement names
- **THEN** round 3 is a narrow round

#### Scenario: A third late commit
- **WHEN** round 1 is a pass, rounds 2 and 3 are narrow, each one approved, and one commit changes a file that one requirement names
- **THEN** round 4 is a pass, and its line names the limit of two narrow rounds

#### Scenario: A retry between two narrow rounds
- **WHEN** round 1 is a pass, round 2 is narrow, round 3 is a retry and round 4 is narrow
- **THEN** the next round after the approval of round 4 is a pass

#### Scenario: After the new pass
- **WHEN** round 4 is a pass that approved, and one commit changes a file that one requirement names
- **THEN** round 5 is a narrow round

### Requirement: A narrow round keeps no old result of what it grades
The merge of a narrow round SHALL drop the old grade and the old matrix rows of each requirement that the round grades, before it reads the new envelopes. It SHALL ignore a matrix row whose scenario belongs to no requirement of the round, and SHALL print that row.

#### Scenario: A requirement that the agent leaves out
- **WHEN** a requirement of a narrow round had the grade `MET`, and the envelope is `partial` with no grade for it
- **THEN** `## Requirements` shows it as `not graded`, the ledger holds an open `ctl-ungraded` `blocker` for it, and the verdict is `changes-requested`

#### Scenario: A test that the late commit removed
- **WHEN** the old matrix row of a scenario names a test, and the new envelope gives that scenario a row of status `missing`
- **THEN** the coverage matrix holds only the new row for that scenario

#### Scenario: A matrix row outside the round
- **WHEN** the envelope of a narrow round that grades B gives a row for a scenario of A
- **THEN** the coverage matrix keeps the old row of A, and the merge prints the row that it left out

### Requirement: A narrow round rests on new test runs
The merge of a narrow round SHALL carry no run of an earlier round. IF `--runs` holds no run of a `Verify with` command of a task that is no proof task, THEN the merge SHALL exit 2, name the command and leave `review.md` as it was.

#### Scenario: A kept requirement whose test now fails
- **WHEN** a narrow round grades A, and the new run of the test of a kept matrix row of B fails
- **THEN** that row is `verified` `fail`, the ledger holds an open `ctl-verify` `blocker`, and the verdict is `changes-requested`

#### Scenario: A kept requirement whose test did not run
- **WHEN** a narrow round grades A, and `--runs` holds no run of the test of a kept matrix row of B
- **THEN** that row is `not-run`, and the verdict is not `approve`

#### Scenario: A task command that did not run
- **WHEN** `--runs` of a narrow round holds no run of a `Verify with` command of `tasks.md`
- **THEN** the merge exits 2 and names the command, and `review.md` does not change

#### Scenario: Two commands that the secret filter hides
- **WHEN** `tasks.md` names two commands that the secret filter hides, and `--runs` of a narrow round holds a run of the first only
- **THEN** the merge exits 2, and its message shows no secret

#### Scenario: A task that names the phrase
- **WHEN** the text of a task holds `Verify with` in backticks before its own `Verify with` command, and `--runs` of a narrow round holds that command
- **THEN** the merge does not refuse

#### Scenario: The command of a proof task
- **WHEN** `--runs` of a narrow round holds each `Verify with` command but the one of a proof task
- **THEN** the merge does not refuse

### Requirement: A narrow round keeps the gap of an earlier agent open
WHEN a `ctl-lens` row of `verify` is open and older than a narrow round, the merge of that round and of its retries SHALL keep the row open and list it in `## Findings`. A pass whose `verify` reports `ok` SHALL close it.

#### Scenario: A partial pass before the narrow round
- **WHEN** round 1 ended with `approve-with-notes` because `verify` was `partial`, and the narrow round 2 reports `ok`
- **THEN** the `ctl-lens` row is open with the round 2 as its `last` round, and the verdict is `approve-with-notes`

#### Scenario: A partial narrow round
- **WHEN** `verify` was `partial` in a narrow round only, and a rerun of that round reports `ok`
- **THEN** no `ctl-lens` row is open, and the verdict is `approve`

### Requirement: A narrow round starts a count of retries
WHEN a narrow round asks for a change, the next round SHALL be a retry, or the pass of "A retry with nothing to grade is a pass", and two retries SHALL be allowed after the narrow round. A retry before the narrow round SHALL not count. IF the author recorded a fix and the head did not move, THEN the next round SHALL be refused.

#### Scenario: A failure after two earlier retries
- **WHEN** round 1 is a pass, rounds 2 and 3 are its two retries, round 3 approved, round 4 is a narrow round that leaves a requirement below `MET`, and the author commits a fix
- **THEN** round 5 is retry 1 of 2

#### Scenario: A fix that is not committed
- **WHEN** a narrow round asked for a change, a row was triaged `fixed` after it, and the head is still the head of that round
- **THEN** the round is refused, and the message says to commit the fixes first

### Requirement: A rerun of a narrow round grades the same requirements
WHEN a merge replaces a narrow round, the round SHALL stay of the kind `narrow`, or be a pass if the head of the round before it is no commit. It SHALL grade each requirement that the replaced round graded and each requirement whose grade is not `MET`.

#### Scenario: A second merge at the same head
- **WHEN** a narrow round graded one of five requirements, and the prior step runs again at the same head
- **THEN** the prior step prints `narrow`, the verify prompt names that requirement only and holds no `changed files:` line, and the other four grades stay

#### Scenario: A rerun after a partial envelope
- **WHEN** a narrow round left a requirement `not graded`, and the rerun grades it `MET` with its matrix rows
- **THEN** the ledger holds no open `ctl-ungraded` row for that requirement, and the verdict is `approve`

#### Scenario: The head before the narrow round is gone
- **WHEN** a narrow round runs again, and the repository holds no commit for the head of the round before it
- **THEN** the round is a pass, and its line says so

#### Scenario: A rerun of a round that reads a document
- **WHEN** a narrow round read an unnamed document, and the prior step runs again at the same head
- **THEN** each verify prompt holds an `unnamed files:` line that names the document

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
IF the round would be a verify retry and no row of `## Requirements` in `review.md` is below `MET`, THEN the round SHALL be a pass, except the retry of "A small fix after a narrow round is a retry". The refusals of a retry SHALL apply first. This SHALL hold for a rerun of a retry too. That pass SHALL carry the live failed runs of the earlier rounds, a rerun those of the replaced run too, and no passed one, and its merge SHALL need a run of each `Verify with` command.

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

### Requirement: The prior step and the gate keep a file current by one rule
WHEN the prior step looks for the changed files after an approval, it SHALL drop each file that the archive gate keeps current by its recorded patch. Both SHALL use the same function, before the change lands on the default branch and after it.

#### Scenario: A base edit and no edit of the branch
- **WHEN** a round approved, a merge of the default branch edits another line of a reviewed file that the change edits, and no commit of the branch edits a reviewed file
- **THEN** the prior step names no changed file, and the archive gate accepts the record

#### Scenario: After the change landed
- **WHEN** the change landed on the default branch, a later commit of that branch edits a reviewed file, and the prior step runs with `--base` of the commit before the landing
- **THEN** that file does not count as changed

#### Scenario: Git cannot compare the patches
- **WHEN** the comparison of the recorded patches fails
- **THEN** the next round is a pass, and its line gives the reason

#### Scenario: A file with no recorded patch
- **WHEN** a commit edits `openspec/review.json` or a binary file that the change edits
- **THEN** the file counts as changed, whatever the base holds

#### Scenario: The branch takes back its edit of a file that the base edited
- **WHEN** a merge of the default branch edits a reviewed file, and a commit then removes one line that the change had added to it
- **THEN** the file counts as changed

### Requirement: A narrow round reads an unnamed document
WHEN a changed file of the change ends in `.md`, `.mdx`, `.rst` or `.adoc`, the head holds it, and no requirement names it, the round SHALL stay narrow. The file SHALL add no requirement. Each verify prompt SHALL hold an `unnamed files:` line with each such file, and `verify` SHALL read each such file, also when the round grades no requirement. These rounds SHALL count toward the two narrow rounds.

#### Scenario: One late documentation fix
- **WHEN** a pass approved five requirements, and one commit changes a documentation page of the change that no requirement names
- **THEN** the prior step prints `narrow` with `grades 0 of 5 requirements`, writes `prompts/osr-verify.txt` with `unnamed files:` naming the page, and the merge keeps the five grades and can end with `approve`

#### Scenario: A documentation fix and a test fix
- **WHEN** one commit changes such a page and a test file that the matrix row of one requirement names
- **THEN** the narrow round grades that requirement, and the `unnamed files:` line names the page only

#### Scenario: The suffix in capitals
- **WHEN** the unnamed page ends in `.MD`
- **THEN** the round is narrow

#### Scenario: A deleted page
- **WHEN** one commit deletes a page of the change that no requirement names
- **THEN** the next round is a pass, and its line names the page

#### Scenario: A document of the change directory
- **WHEN** one commit changes the text of `design.md` of the change
- **THEN** the next round is a pass

#### Scenario: A third late documentation fix
- **WHEN** two narrow rounds followed the latest pass, and one commit changes an unnamed page
- **THEN** the next round is a pass, and its line names the limit

### Requirement: An unread document is a blocker
IF a round whose prompts hold an `unnamed files:` line has `verify` report `partial` or `blocked`, THEN the merge SHALL make the `ctl-lens` row of `verify` a `blocker`.

#### Scenario: A partial small round
- **WHEN** a narrow round reads one unnamed page, grades no requirement, and the envelope is `partial`
- **THEN** the verdict is `changes-requested`

#### Scenario: A rerun that reads it
- **WHEN** that round runs again at the same head and `verify` reports `ok`
- **THEN** no `ctl-lens` row is open, and the verdict is `approve`

### Requirement: A rerun and a retry after a narrow round read its documents again
WHEN a round is a rerun of a narrow round, or a retry of a run that a narrow round began, each verify prompt SHALL hold an `unnamed files:` line with each document of the change, outside the change directory, that differs between the head of the round before that narrow round and the head, or the head of a round of that run.

#### Scenario: A retry after a partial narrow round
- **WHEN** a narrow round with one graded requirement and one unnamed page got a `partial` envelope, a commit follows, and the retry reports `ok`
- **THEN** the retry prompt names the page

#### Scenario: A retry that is partial again
- **WHEN** that retry gets a `partial` envelope
- **THEN** the verdict is `changes-requested`

### Requirement: No round is needed when nothing changed
IF the latest implementation round asked for no change, the head moved, no file of the change changed, each requirement has a grade, `verify` reported `ok` and no run of `--runs` failed, THEN the prior step SHALL exit 2 without `--full`, say that no round is needed, and name `--full --reason`.

#### Scenario: Only the record was committed
- **WHEN** a pass approved, and the only commit after it adds `review.md`
- **THEN** the prior step exits 2, says that no round is needed, and leaves `review.md` unchanged

#### Scenario: A partial verify
- **WHEN** each requirement has a grade, `verify` was `partial`, and only `review.md` was committed after the round
- **THEN** the round is a pass

#### Scenario: A failed run
- **WHEN** no reviewed file changed, and `--runs` holds a failed run
- **THEN** the round is a pass

#### Scenario: A rerun at the same head
- **WHEN** the prior step runs again at the head of an approved round
- **THEN** it plans a rerun of that round

#### Scenario: After two narrow rounds
- **WHEN** two narrow rounds followed the latest pass, the second approved, and no reviewed file changed
- **THEN** the prior step says that no round is needed

#### Scenario: The operator asks for a pass anyway
- **WHEN** no reviewed file changed, and the prior step runs with `--full --reason`
- **THEN** the round is a pass

### Requirement: A small fix after a narrow round is a retry
IF a retry has nothing to grade, a narrow round began its run, and the files that changed since the latest round are unnamed documents only, THEN the round SHALL stay a `retry` that grades no requirement, and not a pass. The limit of two retries SHALL apply to it.

#### Scenario: A finding in an unnamed page
- **WHEN** a narrow round with no requirement ends with a `blocker`, the row is recorded `fixed`, and a commit changes the page
- **THEN** the prior step prints `retry`, and `unnamed files:` names the page

#### Scenario: The fix edits code
- **WHEN** the fix commit changes a code file that no requirement names
- **THEN** the next round is a pass

#### Scenario: The finding was refuted
- **WHEN** the operator refuted the finding, and no reviewed file changed
- **THEN** the next round is a pass
