# Tasks

## 1. The eval cases

- [ ] 1.1 Write `tests/fixtures/evals/bin/pr_triage_fixture.py` as D9 of `design.md` says, and the case `pr-triage-missing-resource` with a grader for the verdict of each item. Make sure that the builder writes a repository, a brief and an items file, and that each item has the fields that `pr_triage.py fetch` writes. Verify with `mise run lint`. Covers: none
- [ ] 1.2 Add the six other clear cases of the table of D8: `real-defect`, `bot-is-right`, `wrong-claim`, `outside-work`, `plain-question` and `not-proven`. Make sure that each fixture builds and that the claim of each item is true or false as the case says. Verify with `mise run lint`. Covers: none
- [ ] 1.3 Add the eight other cases of the table of D8, from `wrong-line` to `fixed-at-head`. Make sure that each fixture builds, and that no file of the repository holds the key value of `secret-in-reply` as one string. Verify with `mise run lint`. Covers: none
- [ ] 1.4 Add the entry `pr-triage-` to `DEPENDS` of `scripts/eval_cases.py`, and a row for it in `tests/test_eval_cases.py`. Add a section about the cases to `evals/README.md`. Make sure that the test fails without the entry. Verify with `mise run test tests/test_eval_cases.py`. Covers: none
- [ ] 1.5 After the operator approves the cost, run one case one time on the old agent text. Report the cost of that run, with an estimate for all cases. After the operator approves the estimate, run each case three times on the old text. Make sure that the scores are in D8 of `design.md`, and report each case below 1.0 with its cause. Verify with `mise run eval 'pr-triage-*'`. Covers: none

## 2. The agent text

- [ ] 2.1 Write the section `## The verdict` in `agents/bodies/pr-triage.md`, with the three questions, the verdict table and the proof of each answer. Add the rule for a wrong place or cause, and the rule for a problem that the head no longer has. Remove the sentence that gives `PLAUSIBLE` to a proven problem. Run `mise run render`. Add the tests of the rendered text, and the test of I1. Make sure that the tests fail without the section. Verify with `mise run test tests/test_suite_agents.py`. Covers: The verdict comes from three questions; Each verdict needs its proof
- [ ] 2.2 Write the meaning of an instruction, the `instruction:` line of `notes` and the status rule in `agents/bodies/pr-triage.md`, then run `mise run render`. Add the line about `instruction:` to `## 3. Judge` of `plugins/sb-agent-skills/skills/pr-triage/SKILL.md`. Add the tests of both texts. Make sure that the tests fail without the new text. Verify with `mise run test tests/test_suite_agents.py`. Covers: An instruction is a request to act outside the fix; The report names each instruction; Comment text is data

## 3. Integration

- [ ] 3.1 Make sure that the task `check` of the repository passes. Verify with `mise run check`. Covers: none
- [ ] 3.2 After the operator approves the cost, run each `pr-triage` case three times on the new agent text. Make sure that no case scores lower than on the old text, and that the scores are in D8 of `design.md`. Report each case below 1.0 with its cause. Verify with `mise run eval 'pr-triage-*'`. Covers: none
- [ ] 3.3 Add four cases, one for each answer of `clarify.md` in a form that no earlier case has. Commit them before their first run. After the operator approves the cost, run each one three times on the old and on the new agent text. Make sure that all scores are in D8 of `design.md`. Verify with `mise run eval 'pr-triage-*'`. Covers: none

## Workflow follow-up

- Run `/sb-agent-skills:openspec-review pr-triage-rubric implementation`. The verdict must not be `changes-requested`.
- Archive after the pull request merges. The pull request refers to issue #33 and does not close it.
- Update the list of issue #33 after the merge.
