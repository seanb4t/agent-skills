---
name: openspec-review-unproved-approvals
mode: short
status: adopted
recall: done
---
# Exploration: openspec-review-unproved-approvals

## Problem

Question: How does openspec-review stop approving a change in the cases of issues #82, #102 and #112?

Why: a failed verification run or an ungraded requirement can end in an approval, and the archive gate then lets the change into the main specs.

If nothing is done: the gate keeps allowing archives of work that no run and no grade proves.

- K1: One OpenSpec change covers the three issues.
- K2: The severity of ctl-ungraded in a pass stays should-fix, because the spec sets it on purpose.

## Assumptions

| id | assumption | if false | status | evidence | memory |
|---|---|---|---|---|---|
| A1 | A ledger row that an older version wrote with a cut quote cannot tell which command it recorded | the old row can match its command, and no repeat row is needed | tested | review_merge.py controller_rows keeps quote[:200] only | none: a fact of the code |
| A2 | A retry whose Requirements table has no row below MET grades no requirement | the round grades something, and its kind can stay | tested | review_merge.py failed_requirements | none: a fact of the code |
| A3 | A target that the merge resolved, or a fixed target that the round did not raise, holds no copy of the defect in the verdict | a duplicate could stay closed safely | tested | openspec_review_lib.py verdict_of reads the Findings rows only | none: a fact of the code |

## Choices

| id | question | answer | decided | hard | notice | shown |
|---|---|---|---|---|---|---|
| C1 | Which matrix rows raise ctl-verify? | Each row whose verified cell is fail, a missing row too | agent | no | yes | yes |
| C2 | When does a duplicate row stay closed? | Only while its target is raised in the same round, or the operator accepted, deferred or refuted the target. Else the next sighting reopens it | agent | no | yes | yes |
| C3 | What does triage do with a duplicate of a target that holds nothing? | It refuses, so the recomputed verdict cannot drop the row | agent | no | yes | yes |
| C4 | How does the ledger tell two long commands apart? | A cut ctl-verify or ctl-unmatched quote ends in a short hash of the whole text, within 200 characters. An older cut row does not match, so its failure is raised once more | agent | no | yes | yes |
| C5 | What does a round with nothing to grade do? | A retry with no requirement below MET becomes a pass. The retry limit does not count that pass, so fixes of findings alone cost a full verify pass each | agent | no | yes | yes |
| C6 | What does the archive gate do with a not graded row? | It refuses and names the requirements. No disposition of a row changes that | agent | no | yes | yes |

## Triggers

| trigger | answer | reason |
|---|---|---|
| stores | yes | the location key of a ledger row gets a new form for a long quote |
| adds | no | no new dependency, component or pattern |
| hard | no | each choice is a few lines of code to revert, and a reverted key form costs one repeated row |
| visible | yes | a new gate refusal, a new triage refusal and a changed round kind |
| breaks | yes | an archive or a duplicate triage that passed before can now be refused |

## Stored names

| id | name | renamed | moved | copied | merged | made again |
|---|---|---|---|---|---|---|
| N1 | quote of a failed run | a changed command is a new row | the key holds no path of review.md | a copied review.md keeps its keys | two branches merge review.md by hand, as before | the same command gives the same key |

## Walkthrough

1. The author archives a change whose verify pass stopped early. The gate says: `review.md grades no requirement 'X': run the review again`.
2. R-2 is resolved. The operator runs `triage R-1 duplicate --evidence R-2`. Triage says that R-2 holds nothing and names what to do.
3. The author commits a fix for a finding alone. The prior step prints a pass, with the reason that a retry has nothing to grade.

## Risks

| id | risk | outcome | evidence |
|---|---|---|---|
| R1 | An open change with an older long failed command gets one new blocker | accepted | it is the safe direction, and triage closes it |
| R2 | A change already approved with a not graded row can no longer archive | accepted | another verify run grades it, and OPENSPEC_REVIEW_GATE=off stays |

## Attack

| check | looked at | found |
|---|---|---|
| premise | A1 A2 A3 | none |
| old-data | C4 C6 and the Stored names row | none |
| evidence | A1 A2 A3 | none |
| cells | C1 to C6 | none |
| undecided | Walkthrough and Risks | none |
| unasked | C3 | none |
| prior-art | no verdict in a short record | none |
| contradiction | C2 C3, C5 C6 | none |

## Objections

None.

## Not yet specified

None.
