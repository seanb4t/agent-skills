---
name: suite-review-sizing
mode: full
status: adopted
recall: done
---
# Exploration: suite-review-sizing

## Problem

Question: How does the suite review give a small or mechanical change a smaller review, and still find what matters?

Why: Each agent has a high fixed cost. A change of 22 lines in three files cost about 734,000 tokens and had no blocker. An archive of an OpenSpec change started four lanes. The operator pays for this at each pull request.

If nothing is done: Small pull requests stay expensive, so the operator stops reviews or skips them.

- K1: A branch must not be able to lower its own review.
- K2: The plugin works with no judge and with no site value.
- K3: The present keys of the merged report stay, because a tool in another repository reads them.
- K4: A second review of the same branch belongs to #56, and file patterns for one repository belong to #9.

## Parts

- Mechanical changes: documents and exact moves.
- The security lane for code with no sensitive class.
- The number of quality reviewers.
- The lint step, the estimate and the recorded tokens.

## Facts

| id | fact | source |
|---|---|---|
| F1 | A docs or archive diff starts model lanes today. `.openspec.yaml` has the class `config`, and a moved file counts as added text | `path_classes` and `judge_state` in plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py |
| F2 | In 258 saved reviews, 11 had at most 100 changed code and test lines and a serious quality finding. The general reviewer raised one in 10 of them. The other one changed only tests, and only the test reviewer ran | count over saved suite-review reports, changed lines as added plus removed |
| F3 | Between 101 and 200 lines, the general reviewer had no serious finding in 5 of 10 such reviews | same count |
| F4 | Real blockers exist in changes of 2 and of 38 lines | same count |
| F5 | Below the limit, 30 of 48 serious quality findings came only from a special reviewer | same count |
| F6 | 62 reviews ran the security lane only because of the size of the diff. 14 of them held nothing but documents and exact moves | replay of the saved reviews against git |
| F7 | Of 258 lint runs, 174 had no nomination. The agent then only copied the output of the script | count over saved lint reports |
| F8 | A judge that chose the quality reviewers did no better than the count of lines, and a small model with fixed labels did no better either | test on 62 diffs, three runs each |
| F9 | Median tokens of one run: code reviewer 161k, silent failure hunter 155k, test analyzer 158k, comment analyzer 168k, type analyzer 147k, impact 111k, scope 87k, lint 36k, security 156k | usage that Claude Code reported for saved runs |
| F10 | Claude Code reports the tokens of a subagent when it ends. `codex review` and an inline lane give no such number | task notifications of Claude Code |
| F11 | `git diff --raw -M100%` lists only renames with the same content, and gives both modes. It also finds a move that is not committed | trial in a scratch repository, and https://git-scm.com/docs/git-diff |
| F12 | Today the judge sees no removed line. A removed access check between harmless changes scored 0.03, and the lane did not start | trial with the judge of the site |
| F13 | With one file in each piece and the removed lines shown, a removed check in a small edit scored 0.81 or more in 54 of 54 calls. Between many harmless edits of the same file, the judge missed some: 31 of 162 calls were below 0.3 with 500 to 19,000 characters around the check | trial with the judge of the site |
| F14 | With one file in each piece, 14 of the 62 reviews have nothing to judge, 11 stay below 0.3 and 37 still start the lane. No decision changed between two repeats. The 11 held no serious security finding and 8 minor ones. With several files in a piece, 22 stay below 0.3 and 26 start the lane. The largest review had 54 pieces | replay of the 62 reviews, two calls for each piece |
| F15 | An added shell call scored 0.95 at each place in a full piece, also next to a comment that told the judge to answer no (0.86 or more) | trial with the judge of the site |

## Assumptions

| id | assumption | if false | status | evidence | memory |
|---|---|---|---|---|---|
| A1 | The general reviewer with five questions finds most of what the special reviewers find in a small change | More small defects reach the pull request. The limit goes down, or the special reviewers come back | accepted | F5: 30 of 48 serious findings below the limit came only from a special reviewer, and the single brief is not tested. The operator approved the rule | none: no choice that depends on it is hard to undo |
| A2 | The content of an exact move needs no new review | A moved file breaks an import, or runs in a new place. The impact lane still runs for moved code, and a changed class is no exact move | tested | F11, and C2 | none: tested |
| A3 | The judge finds a removed check in a large diff | The security lane does not start for such a diff | broken | F13: it misses some of them | none: the operator decided C5 with this result |

## Choices

| id | question | answer | decided | hard | notice | shown |
|---|---|---|---|---|---|---|
| C1 | Which parts are in this change? | Mechanical changes, the security lane, the quality lane, lint and cost. The budget in each brief comes later | operator | no | yes | yes |
| C2 | What is a mechanical change? | Documents, and exact moves: the same content, the same mode and the same classes at both paths. The rule looks at each file, so there is no special kind for an archive | operator | no | yes | yes |
| C3 | Is a moved file of a sensitive class an exact move? | No. The security lane starts for it, as today | agent | no | no | yes |
| C4 | Is `.openspec.yaml` of a change a document? | Yes, under `openspec/changes/` only | operator | no | no | yes |
| C5 | When does the security lane start for code with no sensitive class? | The judge reads the changed lines in pieces, and the highest answer counts. Size alone never starts the lane. Without a judge the lane starts | operator | no | yes | yes |
| C6 | What is in one piece? | The added and the removed lines of one file, at most 20,000 characters | operator | no | yes | yes |
| C7 | How many pieces can a review send? | 100. With more, the lane starts and the judge gets nothing | agent | no | yes | yes |
| C8 | Which quality reviewers does a small change get? | One reviewer that asks all the questions, up to 100 changed code and test lines. Never none | operator | no | yes | yes |
| C9 | Which reviewer is it when only tests changed? | The test analyzer, because it is the only one that runs for such a change today | agent | no | yes | yes |
| C10 | How does a very long line count? | One line for each 200 characters that it starts, so a change cannot hide in one long line | agent | no | no | yes |
| C11 | Does a model choose the quality reviewers? | No. F8 | operator | no | no | yes |
| C12 | When does the lint agent start? | Only if the script nominates a line and a judge is on. Otherwise the plan step writes the lint report | operator | no | yes | yes |
| C13 | Where does the cost estimate come from? | Fixed medians in the script (F9), shown as an estimate. No history is read | agent | no | yes | yes |
| C14 | How do the tokens of a lane reach the report? | The session writes them to `tokens.json` in the run directory, and the merge copies them. A missing number is `not reported` | agent | no | yes | yes |
| C15 | What happens in Codex? | The same plan, judge and lint step. `codex review` is one reviewer already, so the limit of 100 lines changes nothing there, and the session shows no estimate and no tokens | agent | no | yes | yes |

## Options

| choice | option | depends on | source |
|---|---|---|---|
| C5 | Judge the text in pieces, and start the lane for one high answer | none | F14 |
| C5 | Start the lane for each diff over the limit, as today | none | F6 |
| C5 | Send only a sample of a large diff to the judge | A3 | F12 |
| C8 | One reviewer up to a fixed number of lines | A1 | F2 |
| C8 | A judge or a small model picks the reviewers for each diff | none | F8 |
| C8 | Keep a reviewer for each file class at each size | none | F9 |

## Stored names

| id | name | renamed | moved | copied | merged | made again |
|---|---|---|---|---|---|---|
| N1 | `tokens` in each lane of the merged report | not supported: a reader of the report looks for this key, and an old report has none, which means not reported | not supported: the key stays in the lane | the report is copied whole, and the key goes with it | not supported: reports are never merged | a new merge of the run writes the key again from `tokens.json` |
| N2 | `tokens.json` in the run directory | the merge finds no file and writes not reported | it moves with the run directory | a copied run directory keeps it | not supported: one run has one file | the session writes the file again, and the next merge reads it |

## Prior art

| id | problem | verdict | queries | sources | reason |
|---|---|---|---|---|---|
| P1 | Size the review to the change | borrow | AI code review risk tiers by diff size; adaptive number of review agents | https://blog.cloudflare.com/ai-code-review/ | It never goes to zero reviewers, keeps one general reviewer for a small change, and sends sensitive files to the full review |
| P2 | A change must not lower its own review | borrow | code review bot skip generated or renamed files bypass | https://github.com/travisjeffery/radar | A change cannot mark its own files as generated, and a rename from a hand-written path is read in full |
| P3 | Find files that only moved | adopt | git detect exact renames only | https://git-scm.com/docs/git-diff | `-M100%` limits the detection to exact renames, and git is already a dependency |

## Walkthrough

1. The operator runs `/sb-agent-skills:suite-review` on a branch that changes 22 lines in a script, a test and a document.
2. The plan step runs the lint script. The script nominates nothing, so the step writes the lint report.
3. The session shows the plan, one line for each lane:

   ```text
   lint      done by the script   0 tokens
   scope     runs: source of intent from the github mode   about 87,000 tokens
   impact    runs: changed: tools/sync.sh   about 111,000 tokens
   quality   runs: small change (18 lines): tools/sync.sh, one reviewer   about 161,000 tokens
   security  skip (judge p=0.06)
   ```

4. The session starts three agents instead of seven, and writes the tokens of each one to `tokens.json`.
5. The merged report has a column with the tokens of each lane.
6. For an archive of an OpenSpec change, only the lint script and the scope agent run.

## Risks

| id | risk | outcome | evidence |
|---|---|---|---|
| R1 | A branch looks mechanical to lose its review | designed-out | Only git and the paths decide (C2, C3). No label, title or text of the branch counts |
| R2 | Text in the diff tells the judge to answer no | tested | F15 |
| R3 | A removed check in a large diff does not start the security lane | accepted | F13. The operator chose one file for each piece after seeing this result |
| R4 | The single reviewer misses a defect that a special reviewer finds | accepted | A1. The operator approved the limit of 100 lines |
| R5 | The medians get old | accepted | They are shown as an estimate, and each report records the real tokens, so a later change can correct them |

## Attack

| check | looked at | found |
|---|---|---|
| premise | C2, C5, C6, A1 to A3, N1, N2 | O1 |
| old-data | N1 and the report fixture of the tests. An old report has no `tokens` key, and no code of this repository reads an old report | none |
| evidence | F2 to F15 against the saved numbers, and each operator row against the conversation | O2 |
| cells | each row with `hard: no`. A revert of the script undoes each choice, and no stored data needs a migration | none |
| undecided | the walkthrough and the parts. The place of the lint run and the source of the estimate have rows C12 and C13 | none |
| unasked | the parts against the issue. Each one answers a proposal of the issue | none |
| prior-art | P1 to P3, each page opened | none |
| contradiction | C5 against C6 and A3, C2 against C3 | O1 |

## Objections

| id | against | claim | answer | evidence | shown |
|---|---|---|---|---|---|
| O1 | C5 | The judge misses a removed check in a large diff. Today such a diff always starts the security lane | accepted | The operator chose one file for each piece (C6), and the removed lines are now visible to the judge (F12, F13) | yes |
| O2 | A1 | The evidence counts what the general reviewer found beside the special ones, not what one reviewer with all the questions finds | accepted | The operator approved the rule after seeing that 30 of 48 serious findings came only from a special reviewer | yes |

## Not yet specified

- The budget in each brief that follows the size of the diff (proposal 6 of the issue).
