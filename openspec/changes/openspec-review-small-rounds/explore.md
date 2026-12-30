---
name: openspec-review-small-rounds
mode: short
status: adopted
recall: done
---
# Exploration: openspec-review-small-rounds

## Problem

Question: how can a small edit after an approved implementation review get a small round, with no changed line of the branch approved unread?

Why: the operator pays for a full pass after a three-sentence documentation fix (issue 154), and after a base edit that the archive gate accepts (issue 158).

If nothing is done: late fixes cost millions of tokens, or they land after the archive with no review.

- K1: No changed line of the branch reaches an approval with no review of it.
- K2: The scripts serve Claude Code and Codex alike, and use no site value. The change writes only code, tests, skill and agent text and these artifacts, with nothing private.

## Assumptions

| id | assumption | if false | status | evidence | memory |
|---|---|---|---|---|---|
| A1 | One verify batch that reads the changed lines of a documentation page is enough review for them | A wrong statement, also in a skill text, passes the review | accepted | The operator chose documentation pages only, and was told that a SKILL.md edit counts as one | none: the choice is not hard to undo |
| A2 | The patch hash of the archive gate is a good test of whether the branch changed a file | A moved block in one file gets no new review | accepted | The archive gate already applies this rule, and SKILL.md states the limit | none: a limit that the gate already has |

## Choices

| id | question | answer | decided | hard | notice | shown |
|---|---|---|---|---|---|---|
| C1 | Which changed files that no requirement names get a small round | Only .md, .mdx, .rst and .adoc. Code, configuration and tests still force a pass | operator | no | yes | yes |
| C2 | A file that is new to the change | It still forces a pass | operator | no | yes | yes |
| C3 | Do small rounds count toward the cap of two narrow rounds | Yes | operator | no | yes | yes |
| C4 | How the prior step decides that a reviewed file changed | It drops each file that a recorded patch keeps current, by one function that the gate uses too | agent | no | yes | yes |
| C5 | No reviewed file changed, every requirement has a grade and verify reported ok | The prior step refuses and says that no round is needed. --full --reason still starts a pass | agent | no | yes | yes |
| C6 | The verify batch of a round with unnamed documents is partial or blocked | The merge writes changes-requested | agent | no | yes | yes |
| C7 | A fix after a narrow round that left no requirement below MET | A retry that reads the documents, when only unnamed documents changed, with the limit of two retries. Else a pass. The plan review replaced a new narrow round with this | agent | no | yes | yes |

## Triggers

| trigger | answer | reason |
|---|---|---|
| stores | no | review.md keeps its sections, columns and round kinds, and the new prompt line lives in the handoff directory only |
| adds | no | it reuses the narrow round, the batch prompts and patch_changes of the gate |
| hard | no | the rules are in scripts and skill text, and can be undone with no change of stored data |
| visible | yes | the prior step prints other round lines |
| breaks | yes | a head move with no changed file no longer starts a pass |

## Walkthrough

- Round 1 approves. A review bot finds three wrong sentences in docs/guide.md, and three commits fix them.
- The prior step prints `round 2: narrow (grades 0 of 118 requirements, changed: docs/guide.md)`, and one verify batch reads the changed lines.
- The operator merges the base branch, which edits another line of docs/guide.md. The prior step refuses: no reviewed file changed, no round is needed.
- One commit edits src/util.py, which no requirement names. The prior step prints a pass whose reason names that file.

## Risks

| id | risk | outcome | evidence |
|---|---|---|---|
| R1 | A caller that expected a pass after a head move gets a refusal | accepted | The refusal names --full --reason |
| R2 | A documentation edit changes behavior, as a skill text does | accepted | A1; the batch can still raise a blocker that quotes a requirement |

## Attack

| check | looked at | found |
|---|---|---|
| premise | C1, C4, A1, A2, narrow_scope and patch_changes | O1 |
| old-data | a review.md with no patch column: an empty patch drops no file, so the old content rule decides | none |
| evidence | A1 and A2 against the answers of the operator and the SKILL.md limit | none |
| cells | C4 to C7 are script rules, so none is hard to undo; each is noticed and was shown | none |
| undecided | the walkthrough, and a small round that is partial | O2 |
| unasked | C5 and C7 against the question | none |
| prior-art | no search: nothing is added | none |
| contradiction | C7 against the rule that a retry with nothing to grade is a pass | O3 |

## Objections

| id | against | claim | answer | evidence | shown |
|---|---|---|---|---|---|
| O1 | C1 | A rerun of a small round at the same head has no changed files line, so its batch reads nothing | fixed | The design takes the files from the diff since the round before the replaced one | yes |
| O2 | C1 | A partial verify with no requirement to grade approves unread lines | fixed | C6 | yes |
| O3 | C3 | A finding of a small round turns the next round into a full pass | fixed | C7 | yes |

## Not yet specified

None.
