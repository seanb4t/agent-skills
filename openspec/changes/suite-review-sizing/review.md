---
verdict: changes-requested
phase: plan
reviewed_at: 2026-12-18T17:43:29+00:00
head: 45fb87b720776d88cc6d3bea014af27fb88521e8
round: 1
next_id: 15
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
| Size the lanes and reviewers of suite-review to the diff. | goal | A small change gets one quality reviewer; The plan names each lane and why; The judge reads one file at a time; The judge decides the unclassified remainder |
| A small or mechanical change gets almost the same lanes and reviewers as a large one. | goal | A file that only moved has no changed content; The record file of a change is a document; A small change gets one quality reviewer; Docs prose alone never fires |
| Each agent has a high fixed cost, so the review of a small change costs much more than it finds. Proposals 1 to 5 and 8 of issue 32. | goal | The plan step writes the lint report; The plan estimates the tokens of each lane; The merged report records the tokens of each lane; Claude Code runs the lanes as subagents; Codex runs the lanes with its own reviewers |
| A branch must not be able to lower its own review, for example by looking mechanical. | goal | A file that only moved has no changed content; A small change gets one quality reviewer; The trigger fails toward running |
| A file that only moved counts as no change of content. It adds no lines to any count, and the judge does not read it. The content, the file mode and the file classes must be the same at both paths, and a file of a sensitive class never counts as only moved. | what-changes | A file that only moved has no changed content; Docs prose alone never fires; The judge reads one file at a time |
| `.openspec.yaml` of an OpenSpec change counts as a document. An archive then gets the lint script and the scope agent only. | what-changes | The record file of a change is a document |
| The judge of the security lane reads the changed code in pieces, one file in each piece. It now also sees the removed lines. The size of a change alone no longer starts the security lane, up to 100 pieces. | what-changes | The judge reads one file at a time; The judge decides the unclassified remainder; The trigger fails toward running |
| A change of at most 100 code and test lines gets one quality reviewer, which asks the questions of all the special reviewers. A change of code or tests never gets none. | what-changes | A small change gets one quality reviewer; The plan names each lane and why |
| The plan step runs the lint script and writes the lint report. If the script nominates a line and a judge is on, the lint agent starts. Otherwise no lint agent starts. | what-changes | The plan step writes the lint report; Claude Code runs the lanes as subagents; Codex runs the lanes with its own reviewers |
| The plan gives an estimate of the tokens for each lane that runs. | what-changes | The plan estimates the tokens of each lane |
| The merged report records the tokens that each lane used. If Claude Code or Codex gives no number, the report says so. | what-changes | The merged report records the tokens of each lane |
| With no judge, or with `--no-judge`, code still starts the security lane, as today. | what-changes | The trigger fails toward running |

## Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|
| R-1 | plan-approach | blocker | in-change | A branch can lower its own review with a `.gitattributes` line such as `*.py -diff`. Git then prints no text lines for those files, so a code change of any size counts 0 lines in D5 and gets one reviewer, and in D4 the judge gets only the path and `no changed text line`. `.gitattributes` has the class `config`, which starts no security lane by itself. No decision reads the diff independently of the attributes of the branch, and `Not covered` does not list it. | .openspec.yaml > goal — "A branch must not be able to lower" | In D1 or D3, read the text of the diff with `--text`, so that no attribute hides lines. Or treat a code or test file whose content changed but that gives no text line as over the limit in D5, and start the security lane for it in D4. Add a scenario with a `.gitattributes` that marks the code `-diff`. |  |  | wrong-behaviour |
| R-2 | plan-edges | blocker | in-change | A branch can hide its own changed lines with a .gitattributes file. Git reads the attributes from the working tree, so `*.py -diff` turns the text of each Python file into "Binary files differ". The line count is then 0, the quality lane is small, and the judge gets only the path. A probe of the present plan on a scratch repository confirmed it: 151 added lines with a subprocess call gave no line, no shell-network class, and a skipped security lane. | specs/suite-review/spec.md > Requirement: A small change gets one quality reviewer — "The count SHALL hold the added and the removed lines" | In D3, read the diff with the attributes of the merge base: `git --attr-source=<merge base> diff`. The probe gave all lines back with it. State what a git without that option does. In task 1.1, add a test to tests/test_suite_review.py: a branch adds `*.py -diff` to .gitattributes and a module of 101 lines, and the quality lane is not small and the judge receives the lines. |  |  | wrong-behaviour |
| R-3 | plan-edges | blocker | in-change | With the git setting diff.mnemonicPrefix, the diff headers start with `c/` and `w/`. The reader of the diff strips only `b/`, so each line goes to a path that is not in the list of files. A probe confirmed it: a module with 151 added lines gave no line and a skipped security lane. The new count would be 0, so each change is small and each piece says that no text line changed. | specs/suite-review/spec.md > Scenario: The limit — "the second plan picks the general code reviewer and the silent-failure reviewer" | In D3, add `--src-prefix=a/ --dst-prefix=b/` to the command that reads the diff. In task 1.1, add a test to tests/test_suite_review.py that sets diff.mnemonicPrefix in the scratch repository, adds a module of 101 lines, and expects a lane that is not small. |  |  | wrong-behaviour |
| R-4 | plan-approach | should-fix | in-change | D1 tests only the classes of `path_classes`, but `classify` gives a file two sensitive classes from its lines: `shell-network`, and `third-party` for a script with inline dependencies. A moved script with such lines therefore counts as only moved and starts no security lane. The requirement excludes a file with a sensitive class, and choice C3 says that the security lane starts for such a move as today. Today both kinds of moved script start it. The design does not say that the line classes are left out. | specs/suite-review/spec.md > Requirement: A file that only moved has no changed content — "A file with a sensitive class, or a document that leaves the places where documents are skipped, SHALL NOT count as only" | Decide it in one place. Either D1 also keeps a rename as `D` and `A` when the lines of the moved file give a class in `FIRE`, or the requirement says `a path of a sensitive class` and `Not covered` names the two line classes. |  | severity? blocker 0.64 | unmet-requirement |
| R-5 | plan-approach | should-fix | in-change | D6 replaces only the line that matches the credential pattern, but the claim of a lint finding also holds the reason of the gate. For `renovate-invisible-pin` and `time-based-test` the reason is the matched part of the same line. An added `pip install --index-url` with a credential in the URL and a pinned package puts the credential into the claim, and so into `lint.txt` and the report that can go to a pull request. | specs/suite-review/spec.md > Scenario: A credential in a line — "the lint report names the path and the line number, and does not hold the credential" | In D6, apply the pattern to each text that comes from the script: the excerpt and the reason of a gate, and the excerpt of a nomination. Let the test of the scenario use a gate whose reason repeats the line, such as a pinned install with a credential in the URL. |  |  | unmet-requirement |
| R-6 | plan-approach | should-fix | in-change | D7 gives each lane that runs the sum over its agents. The second reader runs with `--second-reader` and has no agent in the plan, so D7 gives it 0, which reads as free. The requirement says that it has no estimate, and no scenario tests it. | specs/suite-review/spec.md > Requirement: The plan estimates the tokens of each lane — "The second reader and a lane that does not run SHALL have no estimate." | Say in D7 that the second reader gets null also when it runs, and add a scenario for it. |  |  | wrong-behaviour |
| R-7 | plan-edges | should-fix | in-change | I4 holds for a long line only if the marker replaces the line before the cut. No planned test fails if the order is the other way round. A credential that crosses the limit of 20,000 characters then reaches the judge in two parts that match no pattern. | design.md > D4: The judge reads one file in each piece — "`secret_free` replaces a whole line before any cut, so no half of a secret passes." | In task 2.1, add a test with one line of 30,000 characters of short words and an access key that crosses character 20,000. Make sure that the judge receives the marker and no part of the key. |  |  | false-test |
| R-8 | plan-edges | should-fix | deviates-design | I1 says that a file with a sensitive class never counts as only moved, but D1 asks only path_classes. The classes shell-network and third-party can also come from the lines of a file. D1 drops those lines before classify reads them. A moved script with a dependency block, a moved module with a subprocess call, and docs prose with a shell command that moves to README.md each start the security lane today. All three would count as only moved. | design.md > Invariants — "I1: A file with a sensitive class never counts as only moved."; scope basis: design.md > D1: Git names the files that only moved — "So the line classes, the counts and the judge see nothing of it" | In D1, read the line classes of a rename before its lines are dropped, and keep it as a deleted and an added file if one is in FIRE. Add a test to task 1.1 for a moved script with a dependency block and one for a moved module with a subprocess call. If the operator wants to skip these moves, write "path class" in I1 and in the requirement, and list them in Not covered. |  |  | unmet-requirement |
| R-9 | plan-edges | should-fix | in-change | No scenario gives different low answers for several files. The requirement says that a skip reports the highest probability. The scenario of a large file uses 0.08 for each piece, so a plan that reports the first or the last answer passes each planned test. | specs/security-trigger/spec.md > Requirement: The judge decides the unclassified remainder — "Otherwise it SHALL report the highest probability." | Add a scenario and a test to task 2.1: three files get 0.05, 0.20 and 0.10, the trigger does not fire, and the reason is `skip (judge p=0.20)`. |  |  | false-test |
| R-10 | plan-edges | should-fix | in-change | The limit of 100 pieces has a test only on the far side, with 101 files. No test shows that exactly 100 pieces still reach the judge. No test shows that the limit counts pieces and not files: one large file with more than 100 pieces can send more than 100 calls. | specs/security-trigger/spec.md > Scenario: Diff too large for the judge — "an unclassified diff adds 101 files" | In task 2.1, add a test with exactly 100 files and an answer of 0.05 that expects 100 calls and a skip. Add one with two files whose text gives 101 pieces and expects no call. |  |  | false-test |
| R-11 | plan-edges | should-fix | in-change | The rule that a line counts once for each 200 characters that it starts has no test at its edge. The one test uses a line of 30,000 characters, which counts about 150 with a floor, a ceiling or a limit of 250. So a wrong count of a line of 200 or 201 characters passes. | specs/suite-review/spec.md > Requirement: A small change gets one quality reviewer — "a line SHALL count once for each 200 characters that it starts" | In task 3.1, add a test of three modules with one line each: 200 characters count 1, 201 characters count 2, and an empty added line counts 1. Compare the `lines` key of the quality lane. |  |  | false-test |
| R-12 | plan-edges | should-fix | in-change | The lint script gives the text of a line in two fields, `excerpt` and `reason`. For renovate-invisible-pin, `reason` is the whole matched command. D6 replaces only the line, and the claim holds the gate and its reason. A probe with an install command that has a token in its index address found the token in both fields, so the report still holds it. | specs/suite-review/spec.md > Scenario: A credential in a line — "does not hold the credential" | In D6, apply the marker to each text field of a gate and of a nomination, `reason` too. In task 4.1, use a pin command with a token in its index address as the input of the credential test, and search the whole lint.txt for the token. |  |  | unmet-requirement |
| R-13 | plan-edges | should-fix | in-change | The lint script cuts each excerpt at 200 characters. A credential that crosses this cut no longer matches CREDENTIAL_PATTERN, so the plan step does not replace it. A probe left 19 of the 20 characters of an access key in the excerpt, and no field matched the pattern. | plugins/sb-agent-skills/skills/review-lint/scripts/review_lint.py:274 — "line.text.strip()[:200]" | In D6, test the whole line for a credential, not the excerpt: read it at the path and the line number of the item. In task 4.1, add a test with a time wait and an access key that starts at character 182, and make sure that lint.txt holds no part of the key. |  |  | wrong-behaviour |
| R-14 | plan-edges | should-fix | in-change | The value 0 of `tokens` has no scenario and no test. The requirement gives 0 to a lint lane with no agent and accepts a recorded 0. A merge that treats 0 as missing writes null and `not reported`, and it passes each planned test. | specs/suite-review/spec.md > Requirement: The merged report records the tokens of each lane — "A lint lane with no agent SHALL have the value 0." | Add a scenario and a test to task 4.2: the plan names no lint agent and `tokens.json` holds `{"scope": 0}`. Both lanes have the value 0 in the JSON report, and the Markdown report shows 0 for both. |  |  | false-test |

## Repeats

None.

## Accepted

None.

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | plan | pass | 45fb87b720776d88cc6d3bea014af27fb88521e8 | df36275a465d7fab75f82d1b799abc2a0bea760d2d60b1fc58014b399737d6de | c8864a9b0f4a | changes-requested | 14 | 0 | 0 | 0 |  |

## Judge

judge: 28 questions, 0.001 USD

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

- plan-approach: D4 states that a removed check scored 0.29 to 0.43 in a piece with several files. The Context of design.md says that explore.md holds the measurements behind the numbers, but explore.md does not hold this range.
- plan-approach: D2 says that without its rule an archive starts impact and security. With D1 in place, a moved `.openspec.yaml` starts impact only. The decision still holds, because impact alone breaks the archive scenario.
- plan-approach: With D4, a failed piece that comes before a piece with 0.3 or more gives the reason `judge unavailable`. The lane runs in both cases, so only the reason differs from the text of the requirement about the judge.
- plan-approach: The text of issue 32 is not in the repository. The goal names its proposals 1 to 5 and 8 by number only, so they are mapped through the items of What Changes.
- plan-edges: I1: A file with a sensitive class never counts as only moved \| enforced at changed_files() in plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py, for path classes only (ped-3) \| boundary test: a move for each sensitive path class, task 1.1
- plan-edges: I2: A changed code or test file that did not only move always gets a quality reviewer \| enforced at quality_picks in plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py \| boundary test: the executable file with no changed line, task 3.1
- plan-edges: I3: With no usable answer for one piece, the security lane runs \| enforced at security_decision in plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py \| boundary test: one answer and one failure, task 2.1
- plan-edges: I4: No line that looks like a secret reaches the judge \| enforced at secret_free in plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py \| boundary test: added and removed lines, none across a cut (ped-10)
- plan-edges: I5: The pieces of a file hold each of its changed lines \| enforced at judge_pieces in plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py, but the reader before it can lose all lines (ped-1, ped-2) \| boundary test: a large file and a long line, task 2.1
- plan-edges: I6: Each piece has at most 20,000 characters \| enforced at judge_pieces \| boundary test: 50,000 characters in one file
- plan-edges: I7: At most 100 pieces reach the judge \| enforced at security_decision \| boundary test: 101 files only (ped-5)
- plan-edges: I8: At most 100 changed lines give one reviewer \| enforced at quality_picks \| boundary test: 100 and 101 lines, task 3.1
- plan-edges: I9: The lint report holds no credential \| enforced at the report writer of D6 \| boundary test: one credential form in a line (ped-7, ped-8)
- plan-edges: I10: A recorded number of tokens is a whole number of 0 or more, or null \| enforced at merge \| boundary test: -1, true and text, and no 0 (ped-9)
- plan-edges: I11: A bad tokens.json never changes a status or stops the merge \| enforced at merge \| boundary test: broken JSON and a list, task 4.2
- plan-edges: I12: .openspec.yaml has only the class docs under openspec/changes/ \| enforced at path_classes \| boundary test: the same name in tools/, task 1.2
- plan-edges: More edges past the limit of 10 findings: (a) a removed line that starts with two dashes and a space looks like a file header in the diff, and only the added form has a test. (b) The test of one line over the limit does not assert the size of each piece or the sign on each part. (c) A removed check that names a token, a key or a password reaches the judge only as the marker, and Not covered does not list it. (d) The estimate 0 of a lint lane with no agent and the missing estimate of the second reader have no scenario.
- plan-edges: JUDGE_STATE_CHARS must stay in suite_review.py: review_merge.py and tests/test_openspec_review.py read it.
- plan-edges: Probes: the present suite_review.py plan ran on four scratch repositories, and review_lint.py on two diffs, all under the handoff directory. A check with diff.renames=copies gave no copy row with -M100%, so that setting is no defect.
- plan-edges: The repository has no property-test library, so there is no property-candidate finding for I5 and I6.
- plan-fit: D3 changed_lines replaces added_lines in suite_review.py, so no new diff reader is added; review_lint.parse remains a separate reader that skips deleted lines, which is outside this change.
- plan-fit: D4 concurrency (8 at once) has an existing pattern in skills/pickup/scripts/resume_line.py (ThreadPoolExecutor); the implementer may reuse it. This is not a finding.

## Ledger

| id | first | last | severity | scope | consequence | location | disposition | basis | fixed_after | override | judge | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-1 | 1 | 1 | blocker | in-change | wrong-behaviour | ["artifact",[".openspec.yaml","goal"],"A branch must not be able to lower"] |  |  |  |  |  | A branch can lower its own review with a `.gitattributes` line such as `*.py -diff`. Git then prints no text lines for those files, so a code change of any size counts 0 lines in D5 and gets one reviewer, and in D4 the judge gets only the path and `no changed text line`. `.gitattributes` has the class `config`, which starts no security lane by itself. No decision reads the diff independently of the attributes of the branch, and `Not covered` does not list it. |
| R-2 | 1 | 1 | blocker | in-change | wrong-behaviour | ["artifact",["specs/suite-review/spec.md","Requirement: A small change gets one quality reviewer"],"The count SHALL hold the added and the removed lines"] |  |  |  |  |  | A branch can hide its own changed lines with a .gitattributes file. Git reads the attributes from the working tree, so `*.py -diff` turns the text of each Python file into "Binary files differ". The line count is then 0, the quality lane is small, and the judge gets only the path. A probe of the present plan on a scratch repository confirmed it: 151 added lines with a subprocess call gave no line, no shell-network class, and a skipped security lane. |
| R-3 | 1 | 1 | blocker | in-change | wrong-behaviour | ["artifact",["specs/suite-review/spec.md","Scenario: The limit"],"the second plan picks the general code reviewer and the silent-failure reviewer"] |  |  |  |  |  | With the git setting diff.mnemonicPrefix, the diff headers start with `c/` and `w/`. The reader of the diff strips only `b/`, so each line goes to a path that is not in the list of files. A probe confirmed it: a module with 151 added lines gave no line and a skipped security lane. The new count would be 0, so each change is small and each piece says that no text line changed. |
| R-4 | 1 | 1 | should-fix | in-change | unmet-requirement | ["artifact",["specs/suite-review/spec.md","Requirement: A file that only moved has no changed content"],"A file with a sensitive class, or a document that leaves the places where documents are skipped, SHALL NOT count as only moved."] |  |  |  |  | severity? blocker 0.64 | D1 tests only the classes of `path_classes`, but `classify` gives a file two sensitive classes from its lines: `shell-network`, and `third-party` for a script with inline dependencies. A moved script with such lines therefore counts as only moved and starts no security lane. The requirement excludes a file with a sensitive class, and choice C3 says that the security lane starts for such a move as today. Today both kinds of moved script start it. The design does not say that the line classes are left out. |
| R-5 | 1 | 1 | should-fix | in-change | unmet-requirement | ["artifact",["specs/suite-review/spec.md","Scenario: A credential in a line"],"the lint report names the path and the line number, and does not hold the credential"] |  |  |  |  |  | D6 replaces only the line that matches the credential pattern, but the claim of a lint finding also holds the reason of the gate. For `renovate-invisible-pin` and `time-based-test` the reason is the matched part of the same line. An added `pip install --index-url` with a credential in the URL and a pinned package puts the credential into the claim, and so into `lint.txt` and the report that can go to a pull request. |
| R-6 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["specs/suite-review/spec.md","Requirement: The plan estimates the tokens of each lane"],"The second reader and a lane that does not run SHALL have no estimate."] |  |  |  |  |  | D7 gives each lane that runs the sum over its agents. The second reader runs with `--second-reader` and has no agent in the plan, so D7 gives it 0, which reads as free. The requirement says that it has no estimate, and no scenario tests it. |
| R-7 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["design.md","D4: The judge reads one file in each piece"],"`secret_free` replaces a whole line before any cut, so no half of a secret passes."] |  |  |  |  |  | I4 holds for a long line only if the marker replaces the line before the cut. No planned test fails if the order is the other way round. A credential that crosses the limit of 20,000 characters then reaches the judge in two parts that match no pattern. |
| R-8 | 1 | 1 | should-fix | deviates-design | unmet-requirement | ["artifact",["design.md","Invariants"],"I1: A file with a sensitive class never counts as only moved."] |  |  |  |  |  | I1 says that a file with a sensitive class never counts as only moved, but D1 asks only path_classes. The classes shell-network and third-party can also come from the lines of a file. D1 drops those lines before classify reads them. A moved script with a dependency block, a moved module with a subprocess call, and docs prose with a shell command that moves to README.md each start the security lane today. All three would count as only moved. |
| R-9 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["specs/security-trigger/spec.md","Requirement: The judge decides the unclassified remainder"],"Otherwise it SHALL report the highest probability."] |  |  |  |  |  | No scenario gives different low answers for several files. The requirement says that a skip reports the highest probability. The scenario of a large file uses 0.08 for each piece, so a plan that reports the first or the last answer passes each planned test. |
| R-10 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["specs/security-trigger/spec.md","Scenario: Diff too large for the judge"],"an unclassified diff adds 101 files"] |  |  |  |  |  | The limit of 100 pieces has a test only on the far side, with 101 files. No test shows that exactly 100 pieces still reach the judge. No test shows that the limit counts pieces and not files: one large file with more than 100 pieces can send more than 100 calls. |
| R-11 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["specs/suite-review/spec.md","Requirement: A small change gets one quality reviewer"],"a line SHALL count once for each 200 characters that it starts"] |  |  |  |  |  | The rule that a line counts once for each 200 characters that it starts has no test at its edge. The one test uses a line of 30,000 characters, which counts about 150 with a floor, a ceiling or a limit of 250. So a wrong count of a line of 200 or 201 characters passes. |
| R-12 | 1 | 1 | should-fix | in-change | unmet-requirement | ["artifact",["specs/suite-review/spec.md","Scenario: A credential in a line"],"does not hold the credential"] |  |  |  |  |  | The lint script gives the text of a line in two fields, `excerpt` and `reason`. For renovate-invisible-pin, `reason` is the whole matched command. D6 replaces only the line, and the claim holds the gate and its reason. A probe with an install command that has a token in its index address found the token in both fields, so the report still holds it. |
| R-13 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["path","plugins/sb-agent-skills/skills/review-lint/scripts/review_lint.py",274] |  |  |  |  |  | The lint script cuts each excerpt at 200 characters. A credential that crosses this cut no longer matches CREDENTIAL_PATTERN, so the plan step does not replace it. A probe left 19 of the 20 characters of an access key in the excerpt, and no field matched the pattern. |
| R-14 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["specs/suite-review/spec.md","Requirement: The merged report records the tokens of each lane"],"A lint lane with no agent SHALL have the value 0."] |  |  |  |  |  | The value 0 of `tokens` has no scenario and no test. The requirement gives 0 to a lint lane with no agent and accepts a recorded 0. A merge that treats 0 as missing writes null and `not reported`, and it passes each planned test. |

## Reviewed files

| path | content | patch |
|---|---|---|
| openspec/changes/suite-review-sizing/.openspec.yaml | 2f89f1befa219f2f180062b866c7ff51166c4b1f |  |
| openspec/changes/suite-review-sizing/clarify.md | 9e07bff5160861b39ec6082c999d4ec68a259402 |  |
| openspec/changes/suite-review-sizing/design.md | afd4aaefc6e17c643ea059824a1973c6073c322a |  |
| openspec/changes/suite-review-sizing/explore.md | 669a7b8e200cbd72f725bdea9e249a0e6c3e677e |  |
| openspec/changes/suite-review-sizing/proposal.md | fba73403fbc6e9ba9f1d2b7321605cb5a25feef9 |  |
| openspec/changes/suite-review-sizing/specs/security-trigger/spec.md | e999a57fbe6113a2b41c8644c41be28a925961df |  |
| openspec/changes/suite-review-sizing/specs/suite-review/spec.md | a74b708cf1ad874c09fe020356c38d85dbb9f3cf |  |
| openspec/changes/suite-review-sizing/tasks.md | sha256:e53fa52a5cca1342c3781be2f0b2c2a8412ea3719446a53d955fe4ce7b994391 |  |
