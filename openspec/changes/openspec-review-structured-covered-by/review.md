---
verdict: approve
phase: plan
reviewed_at: 2026-12-29T19:52:43+00:00
head: f3a5f84c39cddc9c32f447730bdb3e4dfd4e7690
round: 2
next_id: 18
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
| give `covered_by` a structured form in openspec-review (#54, #57, #84, #106, #131, #132) | goal | A matrix row lists one test or run in each item; The review record keeps the items of a row; A test item is proved by a run of its test; A run item is proved by the identical command; Verification runs match the matrix rows; The merge accepts a post-merge row only for its proof task |
| **BREAKING** In an envelope, `covered_by` is a list. Each item is one test, with its file and its name in separate fields, one recorded run, named by its line number, or, in a `post-merge` row, one proof task. | what-changes | A matrix row lists one test or run in each item; A run item is proved by the identical command; The merge accepts a post-merge row only for its proof task |
| The checker refuses a text `covered_by` and an item that packs several tests or a compact parameter list into one name. Its problem line says what to write. | what-changes | A matrix row lists one test or run in each item |
| The merge replaces each run number by its command and stores the list in `review.md` as compact JSON. | what-changes | The review record keeps the items of a row; A run item is proved by the identical command |
| A passed run of a whole test function proves a cited case of it. A failed run of the function or of any case blocks. One passed case no longer proves a bare function. | what-changes | A test item is proved by a run of its test; Verification runs match the matrix rows |
| A `review.md` with text cells still works in the merge, the gate and the record command. | what-changes | The review record keeps the items of a row; Verification runs match the matrix rows; The merge accepts a post-merge row only for its proof task |
| The agent texts and the skill text of `openspec-review` describe the new form, for Claude Code and for Codex. | what-changes | task 3.1 |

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
| 1 | plan | pass | 401102121540651eb6c2e54a0c7e545f3b948f56 | 8b74243f0add55161a5e593ba599595d757b9f1592271a7bb5d1503e2c1e277f | 344eeb8e8180 | changes-requested | 17 | 0 | 0 | 0 |  |
| 2 | plan | check | f3a5f84c39cddc9c32f447730bdb3e4dfd4e7690 | d058110801cda5b0611ef50b7de55614e22b0751545d2bccdc71ba95e021f2c9 | 24ede82c6fb3 | approve | 0 | 0 | 0 | 0 |  |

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
| R-1 | 1 | 1 | blocker | in-change | unmet-requirement | ["artifact",["specs/openspec-review/spec.md","Scenario: A compact parameter list"],"the `test` of an item is `test_a[failed,missing]` or `test_a[failed\|missing]`"] | fixed | 18a61e955cb930e4f58e762c90a54df68df05fed | 1 |  | severity? should-fix 0.66 | The name rule of D1 accepts names that the specs refuse. It splits only outside brackets, so a compact parameter list such as test_a[failed,missing] passes, and it refuses only packed names, so a note after a name and `run 20` pass too. |
| R-2 | 1 | 1 | blocker | in-change | unmet-requirement | ["artifact",["proposal.md","What Changes"],"The agent texts and the skill text of `openspec-review` describe the new form, for Claude Code and for Codex."] | fixed | 18a61e955cb930e4f58e762c90a54df68df05fed | 1 |  |  | No requirement and no read check carries the agent texts. The one read check of task 3.1 reads SKILL.md and states how the controller runs an item, not that osr-verify learns to write one. An agent text that still teaches a text cell would pass each check of the task, and the checker would refuse each envelope. |
| R-3 | 1 | 1 | blocker | in-change | wrong-behaviour | ["artifact",["specs/openspec-review/spec.md","Requirement: A test item is proved by a run of its test"],"`not-run` if an item has no run that proves it, and else `pass`"] | fixed | 18a61e955cb930e4f58e762c90a54df68df05fed | 1 |  | severity? should-fix 0.67 | A `covered` row with an empty `covered_by` list has no failed run and no unproved item, so the verdict rule of the requirement reads it as `pass`. Today such a row is `not-run`. The checker rules do not refuse the empty list, and I2 speaks only of a row with an item. |
| R-4 | 1 | 1 | should-fix | deviates-design | wrong-behaviour | ["artifact",["design.md","D4: Matching by item"],"The file of a test item does not have to stand in the command, as today, because some runners name no file."] | fixed | 18a61e955cb930e4f58e762c90a54df68df05fed | 1 |  |  | D4 says that the file does not have to stand in the command `as today`. That is so only for a cell with a `: ` prefix. A cell that holds a full pytest id has the whole id as its one key, so today only a run of that file proves it. The new form drops the check, and a passed test with the same name in another file proves the row. |
| R-5 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D3: A run number is resolved in the merge"],"The controller only appends lines, so the number that the agent read stays right until the merge."] | fixed | 18a61e955cb930e4f58e762c90a54df68df05fed | 1 |  | severity? blocker 0.63 | pap-4: D3 rests on a rule that no text states: that the controller only appends to the runs file. SKILL.md says to write every run there and never forbids to reorder, replace or remove a line between the agent and the merge. A moved line makes a run number name another command, and a passed one then proves the row.; ped-7: A run number is right only while no line of the runs file is removed, reordered or inserted between the read of the agent and the merge. D3 states this as a fact of the controller. `SKILL.md` never says it, `## Invariants` does not list it, and the read check of task 3.1 does not cover it. A shifted line makes a row pass on the run of another command. |
| R-6 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D2: The cell is compact JSON"],"before any reader of rows runs, so the other code keeps one string per row"] | fixed | 18a61e955cb930e4f58e762c90a54df68df05fed | 1 |  | severity? blocker 0.66 | D2 says that the other code keeps one string per row, but the checker reads the envelope before the merge makes that string. Its rule for secret-looking text reads covered_by through text(), which gives an empty string for a list. So the rule stops to cover the file and the test of an item, and the merge writes them to review.md. |
| R-7 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["proposal.md","Impact"],"the `osr-verify` agent sources under `agents/`, `SKILL.md`, and the tests"] | fixed | 18a61e955cb930e4f58e762c90a54df68df05fed | 1 |  |  | The Impact list misses two eval fixtures that write a text covered_by into an envelope. The fixture script merges that report with review_merge.py, which refuses an envelope that fails the checker, so both osr-verify eval cases stop before the model runs. The command of task 2.2 runs only the pytest file and does not show it. |
| R-8 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["proposal.md","What Changes"],"The checker refuses a text `covered_by`"] | fixed | 18a61e955cb930e4f58e762c90a54df68df05fed | 1 |  |  | Two eval fixtures write a text `covered_by` in the report that `osr_verify_fixture.py` passes through `review_merge.py`, and other cases reuse them through `LIKE`. The merge refuses that text after this change, so each of these cases stops before the model starts. Task 2.2 speaks of tests and fixtures, and its command runs one pytest file, which does not build an eval case. |
| R-9 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/handoff_check.py",382] | fixed | 18a61e955cb930e4f58e762c90a54df68df05fed | 1 |  |  | The secret rule of the checker reads `covered_by` only as a string. A list reads as empty text, so a secret in `file` or `test` passes the checker and the merge writes it to `review.md`. The current spec says that the checker rejects a secret-looking string, and no task moves the rule to the items. |
| R-10 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["specs/openspec-review/spec.md","Requirement: The review record keeps the items of a row"],"IF a run number names no line of the runs file, THEN the row SHALL be `not-run`."] | fixed | 18a61e955cb930e4f58e762c90a54df68df05fed | 1 |  |  | The scenario says that a run number with no line gives a `not-run` row. The merge runs the checker on each envelope and refuses on any problem line, and the runs file lies in the handoff directory in a real round. So the merge exits 2 and writes no row. The existing merge tests keep the runs file outside the handoff directory, so a test would pass on a path that no review takes. |
| R-11 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D4: Matching by item"],"A bare name is proved only where no `[` follows it"] | fixed | 18a61e955cb930e4f58e762c90a54df68df05fed | 1 |  |  | D4 stops a bare name from being proved only when `[` follows it. An item that names the class `ToolTests` is proved by a passed run of `ToolTests::test_version`, and an item `TestParse` by a passed run of the Go subtest `TestParse/empty`. A probe of the whole-word rule matched both, so a part of the tests proves the whole. |
| R-12 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["specs/openspec-review/spec.md","Requirement: The review record keeps the items of a row"],"a row names run 9, and the runs file has 2 lines"] | fixed | 18a61e955cb930e4f58e762c90a54df68df05fed | 1 |  |  | The only planned run numbers with no line are far past the end. Nothing states or tests 0, a negative number, one past the last line, or the number of a blank line, which the reader counts and skips. An index `n - 1` turns 0 into the last line, so a passed last run would prove the row. |
| R-13 | 1 | 1 | should-fix | in-change | unmet-requirement | ["artifact",["design.md","D4: Matching by item"],"A test item uses the whole-word rule of today on its name, in the `.` and the `::` spelling."] | fixed | 18a61e955cb930e4f58e762c90a54df68df05fed | 1 |  |  | The spelling rule of D4 also rewrites the text in the brackets of a case. `ToolTests.test_a[1.5]` becomes `ToolTests::test_a[1::5]`, and a `/` or a file suffix in the brackets drops the `::` spelling. A probe found no match with the run `ToolTests::test_a[1.5]`, so a passed case stays `not-run`. The name check likewise reads a `test_` word in the brackets as a function to look for. |
| R-14 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D2: The cell is compact JSON"],"The merge turns each envelope list into one ASCII JSON text at once"] | fixed | 18a61e955cb930e4f58e762c90a54df68df05fed | 1 |  |  | The cell escapes non-ASCII text, and the narrow round searches the raw cell for the path of a changed file. A probe found that a path with a letter such as `\\u00e9` no longer matches its own cell, while the text cell of today matches. If the evidence of another requirement names the file, the round skips the requirement of this row and keeps its old grade. |
| R-15 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D1: A list of items in the envelope"],"refuses the name only if each part starts like a test identifier, so a test title of another runner stays legal"] | fixed | 18a61e955cb930e4f58e762c90a54df68df05fed | 1 |  |  | D1 promises that a test title of another runner stays legal, and every planned checker case is a refusal of a name. No scenario passes the near side of a rule: `login and logout`, `parse (empty input)`, a pytest id with a comma or a path in its brackets, or the Go subtest `TestParse/empty`. The words `starts like a test identifier` and `holds a file path` do not decide them. A refused legal name blocks an honest envelope. |
| R-16 | 1 | 1 | should-fix | in-change | drift | ["artifact",["design.md","D1: A list of items in the envelope"],"refuses the name only if each part starts like a test identifier"] | fixed | 18a61e955cb930e4f58e762c90a54df68df05fed | 1 |  |  | D1 has the checker decide what is a test file or test identifier, but the merge already holds those patterns in review_merge.py. The plan neither shares nor moves them, so handoff_check.py gets a second copy. |
| R-17 | 1 | 1 | should-fix | in-change | drift | ["artifact",["design.md","D3: A run number is resolved in the merge"],"The number is the line number of `verification-runs.txt`, counted as `read_runs` counts it."] | fixed | 18a61e955cb930e4f58e762c90a54df68df05fed | 1 |  |  | The checker must count the lines of verification-runs.txt, but the only reader, read_runs, is in review_merge.py. D3 plans no shared reader, so handoff_check.py gets a second line-counting rule. |

## Reviewed files

| path | content | patch |
|---|---|---|
| openspec/changes/openspec-review-structured-covered-by/.openspec.yaml | 1e4b4ff2e45a9c2f9f4e0c1cb9e512645ae914cc |  |
| openspec/changes/openspec-review-structured-covered-by/clarify.md | 59a6b1d70e3f03d8006e0f76ae0a7ead68b3dc3c |  |
| openspec/changes/openspec-review-structured-covered-by/design.md | 7c2352eee94d9ce6e80242e96579e6ffeeba790b |  |
| openspec/changes/openspec-review-structured-covered-by/explore.md | 0a89d529a4079ba535f69696cf8c441a17e4d169 |  |
| openspec/changes/openspec-review-structured-covered-by/proposal.md | 790e207bfd581ca7861702414dcf58f9778d718d |  |
| openspec/changes/openspec-review-structured-covered-by/specs/openspec-review/spec.md | 86af0b0c3a91906350b0e7b17ff203f825a4d906 |  |
| openspec/changes/openspec-review-structured-covered-by/tasks.md | sha256:f67659cec429f50d535acc6162f7bddf3ee0aba4c6cad31c1342e81bcbe96c54 |  |
