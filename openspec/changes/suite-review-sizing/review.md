---
verdict: approve
phase: plan
reviewed_at: 2026-12-18T17:46:31+00:00
head: 8e5c533b322137c29b7cbc2f7996ecca2846a892
round: 2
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

## Repeats

None.

## Accepted

None.

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | plan | pass | 45fb87b720776d88cc6d3bea014af27fb88521e8 | df36275a465d7fab75f82d1b799abc2a0bea760d2d60b1fc58014b399737d6de | c8864a9b0f4a | changes-requested | 14 | 0 | 0 | 0 |  |
| 2 | plan | check | 8e5c533b322137c29b7cbc2f7996ecca2846a892 | 25bbae9d06994811cdc47526d6be5fc9181c98015e027c9606427b7099098423 | 5c06430b3b87 | approve | 0 | 0 | 0 | 0 |  |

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
| R-1 | 1 | 1 | blocker | in-change | wrong-behaviour | ["artifact",[".openspec.yaml","goal"],"A branch must not be able to lower"] | fixed | 8537acceed627c270d80fb2a58b2b9a267569aac | 1 |  |  | A branch can lower its own review with a `.gitattributes` line such as `*.py -diff`. Git then prints no text lines for those files, so a code change of any size counts 0 lines in D5 and gets one reviewer, and in D4 the judge gets only the path and `no changed text line`. `.gitattributes` has the class `config`, which starts no security lane by itself. No decision reads the diff independently of the attributes of the branch, and `Not covered` does not list it. |
| R-2 | 1 | 1 | blocker | in-change | wrong-behaviour | ["artifact",["specs/suite-review/spec.md","Requirement: A small change gets one quality reviewer"],"The count SHALL hold the added and the removed lines"] | fixed | 8537acceed627c270d80fb2a58b2b9a267569aac | 1 |  |  | A branch can hide its own changed lines with a .gitattributes file. Git reads the attributes from the working tree, so `*.py -diff` turns the text of each Python file into "Binary files differ". The line count is then 0, the quality lane is small, and the judge gets only the path. A probe of the present plan on a scratch repository confirmed it: 151 added lines with a subprocess call gave no line, no shell-network class, and a skipped security lane. |
| R-3 | 1 | 1 | blocker | in-change | wrong-behaviour | ["artifact",["specs/suite-review/spec.md","Scenario: The limit"],"the second plan picks the general code reviewer and the silent-failure reviewer"] | fixed | 8537acceed627c270d80fb2a58b2b9a267569aac | 1 |  |  | With the git setting diff.mnemonicPrefix, the diff headers start with `c/` and `w/`. The reader of the diff strips only `b/`, so each line goes to a path that is not in the list of files. A probe confirmed it: a module with 151 added lines gave no line and a skipped security lane. The new count would be 0, so each change is small and each piece says that no text line changed. |
| R-4 | 1 | 1 | should-fix | in-change | unmet-requirement | ["artifact",["specs/suite-review/spec.md","Requirement: A file that only moved has no changed content"],"A file with a sensitive class, or a document that leaves the places where documents are skipped, SHALL NOT count as only moved."] | fixed | 8537acceed627c270d80fb2a58b2b9a267569aac | 1 |  | severity? blocker 0.64 | D1 tests only the classes of `path_classes`, but `classify` gives a file two sensitive classes from its lines: `shell-network`, and `third-party` for a script with inline dependencies. A moved script with such lines therefore counts as only moved and starts no security lane. The requirement excludes a file with a sensitive class, and choice C3 says that the security lane starts for such a move as today. Today both kinds of moved script start it. The design does not say that the line classes are left out. |
| R-5 | 1 | 1 | should-fix | in-change | unmet-requirement | ["artifact",["specs/suite-review/spec.md","Scenario: A credential in a line"],"the lint report names the path and the line number, and does not hold the credential"] | fixed | 8537acceed627c270d80fb2a58b2b9a267569aac | 1 |  |  | D6 replaces only the line that matches the credential pattern, but the claim of a lint finding also holds the reason of the gate. For `renovate-invisible-pin` and `time-based-test` the reason is the matched part of the same line. An added `pip install --index-url` with a credential in the URL and a pinned package puts the credential into the claim, and so into `lint.txt` and the report that can go to a pull request. |
| R-6 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["specs/suite-review/spec.md","Requirement: The plan estimates the tokens of each lane"],"The second reader and a lane that does not run SHALL have no estimate."] | fixed | 8537acceed627c270d80fb2a58b2b9a267569aac | 1 |  |  | D7 gives each lane that runs the sum over its agents. The second reader runs with `--second-reader` and has no agent in the plan, so D7 gives it 0, which reads as free. The requirement says that it has no estimate, and no scenario tests it. |
| R-7 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["design.md","D4: The judge reads one file in each piece"],"`secret_free` replaces a whole line before any cut, so no half of a secret passes."] | fixed | 8537acceed627c270d80fb2a58b2b9a267569aac | 1 |  |  | I4 holds for a long line only if the marker replaces the line before the cut. No planned test fails if the order is the other way round. A credential that crosses the limit of 20,000 characters then reaches the judge in two parts that match no pattern. |
| R-8 | 1 | 1 | should-fix | deviates-design | unmet-requirement | ["artifact",["design.md","Invariants"],"I1: A file with a sensitive class never counts as only moved."] | fixed | 8537acceed627c270d80fb2a58b2b9a267569aac | 1 |  |  | I1 says that a file with a sensitive class never counts as only moved, but D1 asks only path_classes. The classes shell-network and third-party can also come from the lines of a file. D1 drops those lines before classify reads them. A moved script with a dependency block, a moved module with a subprocess call, and docs prose with a shell command that moves to README.md each start the security lane today. All three would count as only moved. |
| R-9 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["specs/security-trigger/spec.md","Requirement: The judge decides the unclassified remainder"],"Otherwise it SHALL report the highest probability."] | fixed | 8537acceed627c270d80fb2a58b2b9a267569aac | 1 |  |  | No scenario gives different low answers for several files. The requirement says that a skip reports the highest probability. The scenario of a large file uses 0.08 for each piece, so a plan that reports the first or the last answer passes each planned test. |
| R-10 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["specs/security-trigger/spec.md","Scenario: Diff too large for the judge"],"an unclassified diff adds 101 files"] | fixed | 8537acceed627c270d80fb2a58b2b9a267569aac | 1 |  |  | The limit of 100 pieces has a test only on the far side, with 101 files. No test shows that exactly 100 pieces still reach the judge. No test shows that the limit counts pieces and not files: one large file with more than 100 pieces can send more than 100 calls. |
| R-11 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["specs/suite-review/spec.md","Requirement: A small change gets one quality reviewer"],"a line SHALL count once for each 200 characters that it starts"] | fixed | 8537acceed627c270d80fb2a58b2b9a267569aac | 1 |  |  | The rule that a line counts once for each 200 characters that it starts has no test at its edge. The one test uses a line of 30,000 characters, which counts about 150 with a floor, a ceiling or a limit of 250. So a wrong count of a line of 200 or 201 characters passes. |
| R-12 | 1 | 1 | should-fix | in-change | unmet-requirement | ["artifact",["specs/suite-review/spec.md","Scenario: A credential in a line"],"does not hold the credential"] | fixed | 8537acceed627c270d80fb2a58b2b9a267569aac | 1 |  |  | The lint script gives the text of a line in two fields, `excerpt` and `reason`. For renovate-invisible-pin, `reason` is the whole matched command. D6 replaces only the line, and the claim holds the gate and its reason. A probe with an install command that has a token in its index address found the token in both fields, so the report still holds it. |
| R-13 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["path","plugins/sb-agent-skills/skills/review-lint/scripts/review_lint.py",274] | fixed | 8537acceed627c270d80fb2a58b2b9a267569aac | 1 |  |  | The lint script cuts each excerpt at 200 characters. A credential that crosses this cut no longer matches CREDENTIAL_PATTERN, so the plan step does not replace it. A probe left 19 of the 20 characters of an access key in the excerpt, and no field matched the pattern. |
| R-14 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["specs/suite-review/spec.md","Requirement: The merged report records the tokens of each lane"],"A lint lane with no agent SHALL have the value 0."] | fixed | 8537acceed627c270d80fb2a58b2b9a267569aac | 1 |  |  | The value 0 of `tokens` has no scenario and no test. The requirement gives 0 to a lint lane with no agent and accepts a recorded 0. A merge that treats 0 as missing writes null and `not reported`, and it passes each planned test. |

## Reviewed files

| path | content | patch |
|---|---|---|
| openspec/changes/suite-review-sizing/.openspec.yaml | 2f89f1befa219f2f180062b866c7ff51166c4b1f |  |
| openspec/changes/suite-review-sizing/clarify.md | 9e07bff5160861b39ec6082c999d4ec68a259402 |  |
| openspec/changes/suite-review-sizing/design.md | a9bd65790699eb4d98bda9265da2230d63619014 |  |
| openspec/changes/suite-review-sizing/explore.md | 669a7b8e200cbd72f725bdea9e249a0e6c3e677e |  |
| openspec/changes/suite-review-sizing/proposal.md | fba73403fbc6e9ba9f1d2b7321605cb5a25feef9 |  |
| openspec/changes/suite-review-sizing/specs/security-trigger/spec.md | 44342eb60c17ea87686bd5fc0d65683a053ede97 |  |
| openspec/changes/suite-review-sizing/specs/suite-review/spec.md | 33c7709c7694522bbcb8c663b73ac7989f12b75f |  |
| openspec/changes/suite-review-sizing/tasks.md | sha256:07c7da93bd2f452c9fdcf348a42ce9c9518ef16ced8336ac7c88657021ccf9fd |  |
