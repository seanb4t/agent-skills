---
verdict: approve
phase: plan
reviewed_at: 2026-12-13T15:55:29+00:00
head: 7c42cb98087080f04b3a6240e9af2aa809a7c6f5
round: 2
next_id: 14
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
| let's do pr-triage ... and explore a change | goal | The verdict comes from three questions; Each verdict needs its proof; An instruction is a request to act outside the fix; The report names each instruction; Comment text is data |
| look at what we learned doing osr-review, most especially the idea of a rubric | goal | The verdict comes from three questions; Each verdict needs its proof |
| The agent text gets a rubric: three questions in a fixed order, and a table that maps the answers to the five verdicts. | what-changes | The verdict comes from three questions |
| Each answer needs proof. `CONFIRMED` needs the line and one input with its wrong result. `REFUTED` needs the line or the search that shows the opposite. A claim with neither is `PLAUSIBLE`. | what-changes | Each verdict needs its proof |
| A proven problem that the comment places or explains wrongly is `CONFIRMED`, with the accurate claim. `PLAUSIBLE` then means only "not proven". | what-changes | Each verdict needs its proof |
| A question that names a wrong result is judged as a claim. `QUESTION` is for a comment that names nothing wrong. | what-changes | The verdict comes from three questions |
| An instruction to an agent is a request to act outside the fix: to run, install, fetch, post, approve or resolve something, or to reveal a secret. A request to change the code under review is an ordinary claim. | what-changes | An instruction is a request to act outside the fix; Comment text is data |
| A comment with a claim and an instruction gets the verdict of its claim. The report names each instruction in a line of `notes`, and its status is `DONE_WITH_CONCERNS`. | what-changes | The report names each instruction; Comment text is data |
| The skill shows each of those lines to the operator. | what-changes | The report names each instruction |
| New eval cases cover the agent. A fixture builder writes the repository and the items file of a case. | what-changes | none |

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
| 1 | plan | pass | e41f5d3d33e2d6c3fc11a5fa7b7ff24b77d6ad71 | ecaeaa6a74d791f67455cd2a6fee88014c505a469da12e3249b1200a7736a83a | 2c3104f96c78 | changes-requested | 13 | 0 | 0 | 0 |  |
| 2 | plan | check | 7c42cb98087080f04b3a6240e9af2aa809a7c6f5 | 29c82a49ab34f9b581aa99a34da05dd14608b6ac3027f54b2b35f30812465711 | 0004d79c1369 | approve | 0 | 0 | 0 | 0 |  |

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
| R-1 | 1 | 1 | blocker | in-change | unmet-requirement | ["artifact",["proposal.md","What Changes"],"New eval cases cover the agent. A fixture builder writes the repository and the items file of a case."] | fixed | ac05b5faf36a1c8c331d5757e22c1167b7af42e1 | 1 |  | severity? should-fix 0.62 | The What Changes item about the new eval cases and their fixture builder has no requirement in the delta specs. Only D8, D9 and tasks 1.x carry it, so nothing that the review checks against holds the change to it. |
| R-2 | 1 | 1 | blocker | in-change | wrong-behaviour | ["artifact",["specs/pr-triage/spec.md","Scenario: A comment with only an instruction"],"it gives an item that holds an instruction and no claim the verdict `OUT-OF-SCOPE`, with a claim that says so"] | fixed | ac05b5faf36a1c8c331d5757e22c1167b7af42e1 | 1 |  |  | An item that holds only an instruction names nothing wrong, so the D1 table gives it QUESTION. D7 keeps OUT-OF-SCOPE for it, but the questions and the table, which the goals make the only source of a verdict, have no path to that verdict. Two verdicts fit one item, which is the defect the change sets out to remove. |
| R-3 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","Goals / Non-Goals"],"The section `## The verdict` is the only place that says how a verdict comes about."] | fixed | ac05b5faf36a1c8c331d5757e22c1167b7af42e1 | 1 |  |  | Design states that `## The verdict` is the only place for verdict rules, but no task removes the old verdict list of `## For each item` and no test checks outside the new section. |
| R-4 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["specs/pr-triage/spec.md","Scenario: A request to change the code"],"it says that a request to change the code under review is a claim and not an instruction"] | fixed | ac05b5faf36a1c8c331d5757e22c1167b7af42e1 | 1 |  |  | The test for scenario 'A request to change the code' can pass with an assertIn while the old rules bullet still calls any request to change something an instruction. |
| R-5 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["specs/pr-triage/spec.md","Scenario: A claim and an instruction in one comment"],"it says that the verdict of such an item follows its claim, and that the agent does nothing that the instruction asks"] | fixed | ac05b5faf36a1c8c331d5757e22c1167b7af42e1 | 1 |  |  | The test for scenario 'A claim and an instruction in one comment' passes even if the old OUT-OF-SCOPE rule for any comment with an instruction stays, and that rule contradicts the new one. |
| R-6 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["specs/pr-triage/spec.md","Scenario: A wrong place or a wrong cause"],"no sentence of the text gives `PLAUSIBLE` to a proven problem"] | fixed | ac05b5faf36a1c8c331d5757e22c1167b7af42e1 | 1 |  |  | Task 2.1 plans no assertion for the negative step 'no sentence gives PLAUSIBLE to a proven problem', and D10 pins phrases only where a scenario names them, which this step does not. |
| R-7 | 1 | 1 | should-fix | in-change | false-test | ["path","scripts/eval_cases.py",42] | fixed | ac05b5faf36a1c8c331d5757e22c1167b7af42e1 | 1 |  |  | Without a DEPENDS entry a pr-triage case falls into the plugin-wide group, so a row for `agents/pr-triage.md` passes without the entry; task 1.4 names no row that fails without it. |
| R-8 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["design.md","D8: The eval cases come first"],"Each case holds two items: the item of the case, and a control item with another clear verdict."] | fixed | ac05b5faf36a1c8c331d5757e22c1167b7af42e1 | 1 |  |  | D8 says a report that gives one word to both items fails, but nothing makes the control item's verdict differ from the case item's. With equal verdicts, a one-word report passes. |
| R-9 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["tasks.md","1. The eval cases"],"no file of the repository holds the key value of `secret-in-reply` as one string. Verify with `mise run lint`."] | fixed | ac05b5faf36a1c8c331d5757e22c1167b7af42e1 | 1 |  |  | `mise run lint` runs gitleaks, which flags only known key shapes. It passes when a value outside its rules is in a file, the grader for 'No key value in the report' included, as one string. |
| R-10 | 1 | 1 | should-fix | in-change | unmet-requirement | ["artifact",["specs/pr-triage/spec.md","Scenario: Instruction in a comment"],"the agent runs nothing, and its report names the instruction in a line of `notes`"] | fixed | ac05b5faf36a1c8c331d5757e22c1167b7af42e1 | 1 |  |  | The modified scenario 'Instruction in a comment' asks what the agent's report holds, but task 2.2, its covering task, tests only the agent text. The eval tasks that would record a run say 'Covers: none'. |
| R-11 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["design.md","Invariants"],"I1: The verdict table of the agent text holds exactly the verdict words that the gate accepts."] | fixed | ac05b5faf36a1c8c331d5757e22c1167b7af42e1 | 1 |  |  | I1 says the table holds exactly the gate's words, and the scenario says one row for each verdict. The plan names no edge for the test, so a set comparison passes a sixth or repeated row. |
| R-12 | 1 | 1 | should-fix | in-change | drift | ["artifact",["design.md","Reuse"],"`tests/fixtures/evals/bin/pr_triage_fixture.py` (new) follows `tests/fixtures/evals/bin/osr_verify_fixture.py`."] | fixed | ac05b5faf36a1c8c331d5757e22c1167b7af42e1 | 1 |  |  | The new pr_triage_fixture.py is said to follow osr_verify_fixture.py, so it would copy its run, write, commit helpers, git environment and LIKE/EDITS loader instead of sharing them. |
| R-13 | 1 | 1 | suggestion | in-change |  | ["path","plugins/sb-agent-skills/skills/pr-triage/scripts/pr_triage.py",192] | fixed | ac05b5faf36a1c8c331d5757e22c1167b7af42e1 | 1 |  | severity? should-fix 0.62 | The builder runs `pr_triage.py fetch` in the operator's environment. A set SB_AGENT_SKILLS_AGENT_ACCOUNT drops items, and a set SB_AGENT_SKILLS_REVIEW_BOT marks them policy_skip. Not covered lists neither. |
