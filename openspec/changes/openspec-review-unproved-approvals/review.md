---
verdict: approve
phase: plan
reviewed_at: 2026-12-29T14:57:54+00:00
head: 489d399e14585375451b1968b87aa7dbc16a5639
round: 2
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

## Repeats

None.

## Accepted

None.

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | plan | pass | 77b5ee595d7eb0009d38687dcbc58602430234fc | 31a925f4e6dbe8d0b35bb784fb75367061cf9ad21cb7525c3e861d4218f955d0 | 69bf91b05b0b | changes-requested | 10 | 0 | 0 | 0 |  |
| 2 | plan | check | 489d399e14585375451b1968b87aa7dbc16a5639 | 4cb186e26ee2b6c696d7a1c039b9823c3b9d751384b2a58caa67eb2d79ee95fa | ac8678fa965d | approve | 0 | 0 | 0 | 0 |  |

## Judge

judge: 0 questions, 0.000 USD

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|

### Not run

Plan phase: no verification runs.

## Verification runs

None.

## Dropped

None.

## Ledger

| id | first | last | severity | scope | consequence | location | disposition | basis | fixed_after | override | judge | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-1 | 1 | 1 | blocker | deviates-design | unmet-requirement | ["artifact",["specs/openspec-review-rounds/spec.md","Scenario: An open target of an earlier round"],"`R-2` has no disposition, the latest round did not raise it, and the author marks `R-1` as a `duplicate` of `R-2`"] | fixed | 489d399e14585375451b1968b87aa7dbc16a5639 | 1 |  |  | D2 lets triage read `last` as proof that the latest round raised the target, but a rerun leaves `last` at the round number on a row that it no longer raises. Example: a round raises R-1 and R-2, and a rerun of it raises R-1 only. R-2 stays in the ledger when it came from an earlier round, or when a duplicate named it, which is the state of the scenario 'A rerun after a duplicate triage'. R-2 is then open with `last` equal to the latest round and is not in `## Findings`. Triage accepts R-1 as a duplicate of R-2, and the recomputed verdict drops the blocker R-1 with nothing in its place. |
| R-2 | 1 | 1 | should-fix | deviates-design | wrong-behaviour | ["artifact",["specs/openspec-review-rounds/spec.md","Requirement: A duplicate points at a live row"],"or while the latest round raised it and it is open or `fixed`"] | fixed | 489d399e14585375451b1968b87aa7dbc16a5639 | 1 |  | severity? blocker 0.88 | The `last` cell cannot enforce 'the latest round raised it'. When a merge resolves a fixed row it sets `last` to that round, and a rerun of the round restores the row to `fixed` but leaves `last`. A probe of resolve_fixed_rows() and undo_round() gave this: round 2 resolves R-2, a partial rerun of round 2 does not raise R-2, and R-2 is `fixed` with `last` 2. By the rule of D2, triage then accepts the failed-run row R-1 as a duplicate of R-2. R-2 is not in `## Findings`, so the recomputed verdict loses the blocker. |
| R-3 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["specs/openspec-review-rounds/spec.md","Requirement: A cut quote of a failed run keeps a hash"],"A quote of 200 characters or fewer SHALL stay as it is."] | fixed | 489d399e14585375451b1968b87aa7dbc16a5639 | 1 |  |  | No scenario and no task tests the limit of the cut: a quote of exactly 200 characters, which must stay as it is, and one of 201, which must end in the hash and stay within 200. The scenarios use only long `ctl-unmatched` commands, so an off-by-one that rewrites a 200-character key passes, and so does a merge that leaves `ctl-verify` on the old cut. |
| R-4 | 1 | 1 | should-fix | in-change | unmet-requirement | ["artifact",["specs/openspec-review-rounds/spec.md","Requirement: A retry with nothing to grade is a pass"],"A rerun of an earlier retry that graded nothing SHALL be a pass too."] | fixed | 489d399e14585375451b1968b87aa7dbc16a5639 | 1 |  |  | The rerun sentence of the requirement has no scenario and no planned test, and D4 does not hold it for the record that the plan-check fault leaves behind. A retry of an older version after a plan check writes each requirement as `not graded` with its own round number. On a rerun, failed_requirements() returns all of those rows, so it is not empty and the round stays a retry, although the earlier retry graded nothing. |
| R-5 | 1 | 1 | should-fix | in-change | drift | ["artifact",["design.md","Reuse"],"The table reader of the gate: `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py`"] | fixed | 489d399e14585375451b1968b87aa7dbc16a5639 | 1 |  |  | D5 gives the gate its own read of `## Requirements` and names no reuse of requirement_table(). The gate imports table readers from the lib, where no reader of this table exists, so the change would add a second one. |
| R-6 | 1 | 1 | should-fix | in-change | drift | ["artifact",["design.md","D2: The sighting of a duplicate asks whether its target holds"],"The sighting is a repeat only when the target is among the rows that the round matched, or the operator accepted, deferred or refuted it."] | fixed | 489d399e14585375451b1968b87aa7dbc16a5639 | 1 |  |  | D2 states the 'target holds' rule twice, once for the merge (matched rows) and once for triage (ledger `last` cell), with no shared predicate. It also does not name duplicate_problem(), the existing place for duplicate refusals. |
| R-7 | 1 | 1 | suggestion | in-change |  | ["artifact",["design.md","D2: The sighting of a duplicate asks whether its target holds"],"The sighting is a repeat only when the target is among the rows that the round matched"] | fixed | 489d399e14585375451b1968b87aa7dbc16a5639 | 1 |  |  | A duplicate can point at a target of a lower severity. A failed run (`ctl-verify`, `blocker`) that is a `duplicate` of an open `should-fix` stays closed while each round raises that `should-fix`, so the verdict is `approve-with-notes` with a failing test. Neither a scenario nor `## Not covered` names this input. |
| R-8 | 1 | 1 | suggestion | in-change |  | ["path","agents/bodies/osr-common.md",16] | fixed | 489d399e14585375451b1968b87aa7dbc16a5639 | 1 |  | severity? should-fix 0.72 | D2 acts on a sighting, and osr-verify is told not to raise a `duplicate` row again without new evidence. After the target of a duplicate agent finding is resolved, the agent can leave the finding out, so the merge sees no sighting and the row stays closed. Only the controller rows are sure to be sighted. |
| R-9 | 1 | 1 | suggestion | in-change |  | ["artifact",["design.md","D5: The gate reads the Requirements table"],"A record with no table passes, as a record of the retired lenses has none."] | fixed | 489d399e14585375451b1968b87aa7dbc16a5639 | 1 |  |  | D5 lets each implementation record with no `## Requirements` table pass, not only a record of the retired lenses. A record whose lens map holds `verify` and whose table is missing or empty proves no grade, and the gate allows it. |
| R-10 | 1 | 1 | suggestion | in-change |  | ["artifact",["design.md","D4: A retry with nothing to grade turns into a pass after the plan"],"When `failed_requirements()` is empty, `plan_of()` replaces the kind."] | fixed | 489d399e14585375451b1968b87aa7dbc16a5639 | 1 |  |  | D4 replaces the round kind in plan_of() after round_plan(). The closest pattern is the `narrow` callback, by which round_plan() itself turns a narrow round into a pass with its reason; D4 names neither it nor why not. |

## Reviewed files

| path | content | patch |
|---|---|---|
| openspec/changes/openspec-review-unproved-approvals/.openspec.yaml | 0423e6f674060024ac5674f45e55bd3fb33a6715 |  |
| openspec/changes/openspec-review-unproved-approvals/clarify.md | b1c59045f82dee360edce8174952a5262dc0ee63 |  |
| openspec/changes/openspec-review-unproved-approvals/design.md | 4aba140c58f28abb7f11935d60ccff7cc504a2db |  |
| openspec/changes/openspec-review-unproved-approvals/explore.md | edd77a5793a3627d1b1142881c18959e1c678481 |  |
| openspec/changes/openspec-review-unproved-approvals/proposal.md | 6bb8c77ad804bf11983ce46f6303d883c46a5826 |  |
| openspec/changes/openspec-review-unproved-approvals/specs/openspec-review-rounds/spec.md | 52a14488799b4a0b15270be0df2de8d74de445dc |  |
| openspec/changes/openspec-review-unproved-approvals/specs/openspec-review/spec.md | b329f8a2feced0fc5275665b608c9e5656335ad2 |  |
| openspec/changes/openspec-review-unproved-approvals/tasks.md | sha256:82fe4c3577d403126064a9d106246f66d6a8a05e639d411b6dde3a1bb869562c |  |
