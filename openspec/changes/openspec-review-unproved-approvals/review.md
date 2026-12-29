---
verdict: changes-requested
phase: plan
reviewed_at: 2026-12-29T14:56:44+00:00
head: 77b5ee595d7eb0009d38687dcbc58602430234fc
round: 1
next_id: 11
lenses:
  spec-lint: ok
  plan-approach: ok
  plan-fit: ok
  plan-edges: ok
  verify: not-applicable
  second-opinion: not-applicable
---
# Review

## Questions

None.

## Intent

| item | source | requirements |
|---|---|---|
| stop the ways that openspec-review approves unproved work in #82: a failed run outside the verdict | goal | A failed run blocks in a row of any status; A duplicate points at a live row; Closed rows are not re-reported; A cut quote of a failed run keeps a hash |
| stop the way that openspec-review approves unproved work in #102: a retry that grades no requirement | goal | A retry with nothing to grade is a pass; A narrow round starts a count of retries |
| stop the way that openspec-review approves unproved work in #112: an archive with an ungraded requirement | goal | The archive gate refuses an ungraded requirement |
| The merge raises `ctl-verify` for every matrix row whose run failed, a `missing` row included. | what-changes | A failed run blocks in a row of any status |
| A `duplicate` row stays closed only while its target is raised in the same round, or the operator accepted, deferred or refuted the target. `triage` refuses a duplicate of any other target. | what-changes | A duplicate points at a live row; Closed rows are not re-reported |
| A cut ledger quote of a failed run ends in a hash of the whole text, so two long commands keep two rows. | what-changes | A cut quote of a failed run keeps a hash |
| A retry with no requirement below `MET` becomes a pass. | what-changes | A retry with nothing to grade is a pass; A narrow round starts a count of retries |
| **BREAKING** The archive gate, and `openspec_review_check.py`, refuse an implementation record with a `not graded` requirement. | what-changes | The archive gate refuses an ungraded requirement |

## Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|
| R-1 | plan-approach | blocker | deviates-design | D2 lets triage read `last` as proof that the latest round raised the target, but a rerun leaves `last` at the round number on a row that it no longer raises. Example: a round raises R-1 and R-2, and a rerun of it raises R-1 only. R-2 stays in the ledger when it came from an earlier round, or when a duplicate named it, which is the state of the scenario 'A rerun after a duplicate triage'. R-2 is then open with `last` equal to the latest round and is not in `## Findings`. Triage accepts R-1 as a duplicate of R-2, and the recomputed verdict drops the blocker R-1 with nothing in its place. | specs/openspec-review-rounds/spec.md > Scenario: An open target of an earlier round — "`R-2` has no disposition, the latest round did not raise it, and the author marks `R-1` as a `duplicate` of `R-2`"; scope basis: design.md > D2: The sighting of a duplicate asks whether its target holds — "`triage` uses the ledger alone" | In D2, let triage test an open or `fixed` target against the ids of `## Findings` of review.md, which are the rows the recomputed verdict reads, and not against `last`. Add a scenario: a rerun no longer raises R-2, and triage of R-1 as its duplicate exits 2. |  |  | unmet-requirement |
| R-2 | plan-edges | should-fix | deviates-design | The `last` cell cannot enforce 'the latest round raised it'. When a merge resolves a fixed row it sets `last` to that round, and a rerun of the round restores the row to `fixed` but leaves `last`. A probe of resolve_fixed_rows() and undo_round() gave this: round 2 resolves R-2, a partial rerun of round 2 does not raise R-2, and R-2 is `fixed` with `last` 2. By the rule of D2, triage then accepts the failed-run row R-1 as a duplicate of R-2. R-2 is not in `## Findings`, so the recomputed verdict loses the blocker. | specs/openspec-review-rounds/spec.md > Requirement: A duplicate points at a live row — "or while the latest round raised it and it is open or `fixed`"; scope basis: design.md > D2: The sighting of a duplicate asks whether its target holds — "`triage` uses the ledger alone" | In triage, take an open or `fixed` target as raised only when its id is in the `## Findings` table of review.md, not by its `last` cell. Add a test to task 1.2: R-2 fixed after round 1, round 2 resolves it, a rerun of round 2 with a `partial` envelope raises R-1 alone, then `triage R-1 duplicate --evidence R-2` exits 2 and the verdict stays `changes-requested`. |  | severity? blocker 0.88 | wrong-behaviour |
| R-3 | plan-edges | should-fix | in-change | No scenario and no task tests the limit of the cut: a quote of exactly 200 characters, which must stay as it is, and one of 201, which must end in the hash and stay within 200. The scenarios use only long `ctl-unmatched` commands, so an off-by-one that rewrites a 200-character key passes, and so does a merge that leaves `ctl-verify` on the old cut. | specs/openspec-review-rounds/spec.md > Requirement: A cut quote of a failed run keeps a hash — "A quote of 200 characters or fewer SHALL stay as it is." | Add to task 1.3, in `tests/test_openspec_review.py`, a test of the ledger quote at 200 characters (unchanged) and at 201 (at most 200 long, ends in the hash). Add one `ctl-verify` case: two matrix rows whose `<scenario>: <covered_by>` texts share the first 200 characters get two ledger rows. |  |  | false-test |
| R-4 | plan-edges | should-fix | in-change | The rerun sentence of the requirement has no scenario and no planned test, and D4 does not hold it for the record that the plan-check fault leaves behind. A retry of an older version after a plan check writes each requirement as `not graded` with its own round number. On a rerun, failed_requirements() returns all of those rows, so it is not empty and the round stays a retry, although the earlier retry graded nothing. | specs/openspec-review-rounds/spec.md > Requirement: A retry with nothing to grade is a pass — "A rerun of an earlier retry that graded nothing SHALL be a pass too." | Say in the requirement which rerun becomes a pass: one whose table has every row `MET` from an earlier round. If the all-`not graded` record must be a pass too, state that condition in D4. Add a scenario for each form that the text keeps, and a test of each to task 2.1. |  |  | unmet-requirement |
| R-5 | plan-fit | should-fix | in-change | D5 gives the gate its own read of `## Requirements` and names no reuse of requirement_table(). The gate imports table readers from the lib, where no reader of this table exists, so the change would add a second one. | design.md > Reuse — "The table reader of the gate: `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py`" | Say in D5 and ## Reuse that requirement_table() and its columns move to openspec_review_lib.py, as proof_rows() is there, and that record_reason() and review_merge.py both call it, with one test for a `not graded` grade. |  |  | drift |
| R-6 | plan-fit | should-fix | in-change | D2 states the 'target holds' rule twice, once for the merge (matched rows) and once for triage (ledger `last` cell), with no shared predicate. It also does not name duplicate_problem(), the existing place for duplicate refusals. | design.md > D2: The sighting of a duplicate asks whether its target holds — "The sighting is a repeat only when the target is among the rows that the round matched, or the operator accepted, deferr" | Name one predicate beside duplicate_problem(), with one operator-closed set (TRIAGE_CLOSED without `duplicate`), that triage_problem() and assign() both call; the merge passes the round number and its matched ids. Keep it out of the part that undo_round() calls unless undo needs it. |  |  | drift |
| R-7 | plan-edges | suggestion | in-change | A duplicate can point at a target of a lower severity. A failed run (`ctl-verify`, `blocker`) that is a `duplicate` of an open `should-fix` stays closed while each round raises that `should-fix`, so the verdict is `approve-with-notes` with a failing test. Neither a scenario nor `## Not covered` names this input. | design.md > D2: The sighting of a duplicate asks whether its target holds — "The sighting is a repeat only when the target is among the rows that the round matched" | List the case under `## Not covered` with why, or let a target that the operator did not close hold only when its severity ranks no lower than that of the duplicate. |  |  |  |
| R-8 | plan-edges | suggestion | in-change | D2 acts on a sighting, and osr-verify is told not to raise a `duplicate` row again without new evidence. After the target of a duplicate agent finding is resolved, the agent can leave the finding out, so the merge sees no sighting and the row stays closed. Only the controller rows are sure to be sighted. | agents/bodies/osr-common.md:16 — "A row is closed when its disposition is `accepted`, `deferred`, `refuted` or `duplicate`." | List an agent finding that nobody raises again under `## Not covered`, or say in `agents/bodies/osr-common.md` that a `duplicate` row is closed only while its target is, and run `mise run render`. |  | severity? should-fix 0.72 |  |
| R-9 | plan-edges | suggestion | in-change | D5 lets each implementation record with no `## Requirements` table pass, not only a record of the retired lenses. A record whose lens map holds `verify` and whose table is missing or empty proves no grade, and the gate allows it. | design.md > D5: The gate reads the Requirements table — "A record with no table passes, as a record of the retired lenses has none." | Let a missing table pass only for `old_record`, or list the `verify` record with no table under `## Not covered`. |  |  |  |
| R-10 | plan-fit | suggestion | in-change | D4 replaces the round kind in plan_of() after round_plan(). The closest pattern is the `narrow` callback, by which round_plan() itself turns a narrow round into a pass with its reason; D4 names neither it nor why not. | design.md > D4: A retry with nothing to grade turns into a pass after the plan — "When `failed_requirements()` is empty, `plan_of()` replaces the kind." | Pass round_plan() a callback that says whether a retry has something to grade, as it takes `narrow`, so all kind rules and their reasons stay in one function; or state in D4 why the rule lives in plan_of(). |  |  |  |

## Repeats

None.

## Accepted

None.

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | plan | pass | 77b5ee595d7eb0009d38687dcbc58602430234fc | 31a925f4e6dbe8d0b35bb784fb75367061cf9ad21cb7525c3e861d4218f955d0 | 69bf91b05b0b | changes-requested | 10 | 0 | 0 | 0 |  |

## Judge

judge: 20 questions, 0.001 USD

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|

### Not run

Plan phase: no verification runs.

## Verification runs

None.

## Dropped

None.

## Lens notes

- plan-approach: The main spec requirement 'A rerun replaces the round cleanly' of openspec-review-rounds says that a row listed in `## Findings` of the replaced round SHALL keep any disposition, unless the finding has a higher severity. D2 and the delta scenario 'A rerun after a duplicate triage' reopen such a `duplicate` at the same severity. The delta does not modify that requirement, so the two contradict each other after the archive. No category of this lens fits, so it is a note: add the exception to that requirement as MODIFIED.
- plan-approach: The scenario 'A failure after two earlier retries' does not say that the narrow round left a requirement below MET. With a finding as its only blocker, D4 makes round 5 a pass. The requirement text states the exception; the WHEN could state the condition.
- plan-approach: decide() of review_merge.py prints 'a retry of osr-verify, after the fix of <ids>' for each implementation blocker (line 2089). After D4 the next round is a pass when each requirement is MET, and no decision or task names that line.
- plan-approach: The Reuse entry 'The table reader of the gate' points at openspec_review_gate.py, which defines no table reader. The gate imports findings_table() from openspec_review_lib.py, and markdown_table() and section() are there too.
- plan-edges: I1: Each matrix row with `verified` `fail` has a ctl-verify row \| enforced at review_merge.py controller_rows() (task 1.1) \| boundary test: the scenarios 'A missing row whose test fails' and 'A missing row whose test passes'. verify_rows() skips a post-merge row, so D1 holds.
- plan-edges: I2: A merge leaves a sighted duplicate closed only while its target holds \| enforced at review_merge.py assign() (task 1.2) \| boundary test: the scenarios of 'Closed rows are not re-reported', a rerun included. See ped-4 and ped-5 for inputs outside it.
- plan-edges: I3: The gate allows no implementation record with a `not graded` row \| enforced at openspec_review_gate.py record_reason() (task 3.1) \| boundary test: five scenarios, the accepted row and the absent table included. See ped-6.
- plan-edges: I4: triage never records a duplicate of a target that holds nothing \| enforced at review_merge.py triage, through the `last` cell (task 1.2) \| boundary test: the scenarios of a resolved target and of an open target of an earlier round. See ped-1 for the input that passes both.
- plan-edges: I5: A cut quote is never longer than 200 characters, and a quote of 200 or fewer never changes \| enforced at review_merge.py controller_rows() (task 1.3) \| boundary test: none, see ped-2.
- plan-edges: I6: No verify retry grades zero requirements \| enforced at review_merge.py plan_of() (task 2.1) \| boundary test: the scenarios of the refuted blocker, the plan check and one NOT MET row, none for the rerun, see ped-3.
- plan-edges: Probe: probe.py in the handoff directory ran resolve_fixed_rows() and undo_round() on a two-row ledger in memory. It ran no test of the repository and no triage command, since the planned triage rule does not exist yet.
- plan-edges: Outside this lens: the main-spec requirement 'A rerun replaces the round cleanly' says that a listed row SHALL keep any disposition, and the new scenario 'A rerun after a duplicate triage' opens such a row. The delta does not modify that requirement.
- plan-edges: Outside this lens: the main-spec requirement 'A verify retry reads only what failed' says that the controller starts one retry after the fixes, on the `false-test` rows too. The delta does not modify it, and a round with only such rows is now a pass.
- plan-edges: The existing test test_a_plan_check_before_a_retry in tests/test_openspec_review.py asserts the round kinds pass, pass, check, retry. Task 2.1 must change that assertion, because the new scenario makes the last round a pass.
- plan-fit: The first row of ## Reuse puts 'the reopen path of the ledger' in openspec_review_lib.py. The reopen path is in assign() and undo_round() of review_merge.py; the lib holds TRIAGE_CLOSED only.
- plan-fit: D1 and D3 need no new pattern or library: D3 uses hashlib, as specs_digest() in review_merge.py already does for a 12-digit digest.

## Ledger

| id | first | last | severity | scope | consequence | location | disposition | basis | fixed_after | override | judge | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-1 | 1 | 1 | blocker | deviates-design | unmet-requirement | ["artifact",["specs/openspec-review-rounds/spec.md","Scenario: An open target of an earlier round"],"`R-2` has no disposition, the latest round did not raise it, and the author marks `R-1` as a `duplicate` of `R-2`"] |  |  |  |  |  | D2 lets triage read `last` as proof that the latest round raised the target, but a rerun leaves `last` at the round number on a row that it no longer raises. Example: a round raises R-1 and R-2, and a rerun of it raises R-1 only. R-2 stays in the ledger when it came from an earlier round, or when a duplicate named it, which is the state of the scenario 'A rerun after a duplicate triage'. R-2 is then open with `last` equal to the latest round and is not in `## Findings`. Triage accepts R-1 as a duplicate of R-2, and the recomputed verdict drops the blocker R-1 with nothing in its place. |
| R-2 | 1 | 1 | should-fix | deviates-design | wrong-behaviour | ["artifact",["specs/openspec-review-rounds/spec.md","Requirement: A duplicate points at a live row"],"or while the latest round raised it and it is open or `fixed`"] |  |  |  |  | severity? blocker 0.88 | The `last` cell cannot enforce 'the latest round raised it'. When a merge resolves a fixed row it sets `last` to that round, and a rerun of the round restores the row to `fixed` but leaves `last`. A probe of resolve_fixed_rows() and undo_round() gave this: round 2 resolves R-2, a partial rerun of round 2 does not raise R-2, and R-2 is `fixed` with `last` 2. By the rule of D2, triage then accepts the failed-run row R-1 as a duplicate of R-2. R-2 is not in `## Findings`, so the recomputed verdict loses the blocker. |
| R-3 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["specs/openspec-review-rounds/spec.md","Requirement: A cut quote of a failed run keeps a hash"],"A quote of 200 characters or fewer SHALL stay as it is."] |  |  |  |  |  | No scenario and no task tests the limit of the cut: a quote of exactly 200 characters, which must stay as it is, and one of 201, which must end in the hash and stay within 200. The scenarios use only long `ctl-unmatched` commands, so an off-by-one that rewrites a 200-character key passes, and so does a merge that leaves `ctl-verify` on the old cut. |
| R-4 | 1 | 1 | should-fix | in-change | unmet-requirement | ["artifact",["specs/openspec-review-rounds/spec.md","Requirement: A retry with nothing to grade is a pass"],"A rerun of an earlier retry that graded nothing SHALL be a pass too."] |  |  |  |  |  | The rerun sentence of the requirement has no scenario and no planned test, and D4 does not hold it for the record that the plan-check fault leaves behind. A retry of an older version after a plan check writes each requirement as `not graded` with its own round number. On a rerun, failed_requirements() returns all of those rows, so it is not empty and the round stays a retry, although the earlier retry graded nothing. |
| R-5 | 1 | 1 | should-fix | in-change | drift | ["artifact",["design.md","Reuse"],"The table reader of the gate: `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py`"] |  |  |  |  |  | D5 gives the gate its own read of `## Requirements` and names no reuse of requirement_table(). The gate imports table readers from the lib, where no reader of this table exists, so the change would add a second one. |
| R-6 | 1 | 1 | should-fix | in-change | drift | ["artifact",["design.md","D2: The sighting of a duplicate asks whether its target holds"],"The sighting is a repeat only when the target is among the rows that the round matched, or the operator accepted, deferred or refuted it."] |  |  |  |  |  | D2 states the 'target holds' rule twice, once for the merge (matched rows) and once for triage (ledger `last` cell), with no shared predicate. It also does not name duplicate_problem(), the existing place for duplicate refusals. |
| R-7 | 1 | 1 | suggestion | in-change |  | ["artifact",["design.md","D2: The sighting of a duplicate asks whether its target holds"],"The sighting is a repeat only when the target is among the rows that the round matched"] |  |  |  |  |  | A duplicate can point at a target of a lower severity. A failed run (`ctl-verify`, `blocker`) that is a `duplicate` of an open `should-fix` stays closed while each round raises that `should-fix`, so the verdict is `approve-with-notes` with a failing test. Neither a scenario nor `## Not covered` names this input. |
| R-8 | 1 | 1 | suggestion | in-change |  | ["path","agents/bodies/osr-common.md",16] |  |  |  |  | severity? should-fix 0.72 | D2 acts on a sighting, and osr-verify is told not to raise a `duplicate` row again without new evidence. After the target of a duplicate agent finding is resolved, the agent can leave the finding out, so the merge sees no sighting and the row stays closed. Only the controller rows are sure to be sighted. |
| R-9 | 1 | 1 | suggestion | in-change |  | ["artifact",["design.md","D5: The gate reads the Requirements table"],"A record with no table passes, as a record of the retired lenses has none."] |  |  |  |  |  | D5 lets each implementation record with no `## Requirements` table pass, not only a record of the retired lenses. A record whose lens map holds `verify` and whose table is missing or empty proves no grade, and the gate allows it. |
| R-10 | 1 | 1 | suggestion | in-change |  | ["artifact",["design.md","D4: A retry with nothing to grade turns into a pass after the plan"],"When `failed_requirements()` is empty, `plan_of()` replaces the kind."] |  |  |  |  |  | D4 replaces the round kind in plan_of() after round_plan(). The closest pattern is the `narrow` callback, by which round_plan() itself turns a narrow round into a pass with its reason; D4 names neither it nor why not. |

## Reviewed files

| path | content | patch |
|---|---|---|
| openspec/changes/openspec-review-unproved-approvals/.openspec.yaml | 0423e6f674060024ac5674f45e55bd3fb33a6715 |  |
| openspec/changes/openspec-review-unproved-approvals/clarify.md | b1c59045f82dee360edce8174952a5262dc0ee63 |  |
| openspec/changes/openspec-review-unproved-approvals/design.md | bd83c121f9ea23a7ba0edd5cad971876965e262a |  |
| openspec/changes/openspec-review-unproved-approvals/explore.md | edd77a5793a3627d1b1142881c18959e1c678481 |  |
| openspec/changes/openspec-review-unproved-approvals/proposal.md | 6bb8c77ad804bf11983ce46f6303d883c46a5826 |  |
| openspec/changes/openspec-review-unproved-approvals/specs/openspec-review-rounds/spec.md | b14cfe86bc143a446eef43ff1dcdd2fc354287e3 |  |
| openspec/changes/openspec-review-unproved-approvals/specs/openspec-review/spec.md | 234ec331eb42c0e906e1d78a9594f46ab222c55b |  |
| openspec/changes/openspec-review-unproved-approvals/tasks.md | sha256:71c7b27a4e07b1fb0ebf05e57ffe00a67c19508c620ecb35ef11989f23b02516 |  |
