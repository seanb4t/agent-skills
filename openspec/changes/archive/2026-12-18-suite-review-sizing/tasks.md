# Tasks

## 1. Mechanical changes

- [x] 1.1 In `plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py`, read both kinds of changed lines as D3 says, and list a file that only moved as D1 says. Update the module text. In `tests/test_suite_review.py`, add one test for each scenario of the three requirements, and one that moves a file of each sensitive path class. Make sure that the new tests fail without the change. Verify with `mise run test tests/test_suite_review.py`. Covers: A file that only moved has no changed content; No setting hides a changed line from the plan; Docs prose alone never fires
- [x] 1.2 In `plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py`, give `.openspec.yaml` of a change the class `docs`, as D2 says. In `tests/test_suite_review.py`, add one test for each scenario. Make sure that the test of the archive fails without the change. Verify with `mise run test tests/test_suite_review.py`. Covers: The record file of a change is a document

## 2. The security lane

- [x] 2.1 In `plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py`, ask the judge about each piece as D4 says. Let the fake judge in `tests/fixtures/suite-review/judge` answer by the text of the piece, and write each call to its log in one write. In `tests/test_suite_review.py`, add one test for each new scenario, and replace the test of the old limit. Make sure that the new tests fail without the change. Verify with `mise run test tests/test_suite_review.py`. Covers: The judge reads one file at a time; A change of the git attributes fires the trigger; A new commit of a submodule fires the trigger; The judge decides the unclassified remainder; The trigger fails toward running
- [x] 2.2 In `plugins/sb-agent-skills/skills/suite-review/SKILL.md` and `plugins/sb-agent-skills/skills/suite-review/references/judge.md`, describe the pieces. Make sure that `mise run lint` passes. Verify with `mise run lint`. Verify by a read of `plugins/sb-agent-skills/skills/suite-review/SKILL.md`: the judge receives the added and the removed lines of each changed file, without documents and files that only moved. Verify by a read of `plugins/sb-agent-skills/skills/suite-review/references/judge.md`: a caller can start several calls of the judge at the same time. Covers: none

## 3. The quality lane

- [x] 3.1 In `plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py`, pick one reviewer for a small change as D5 says. In `tests/test_suite_review.py`, add one test for each scenario, and make the changes in the tests of the present picks larger than the limit. Make sure that the new tests fail without the change. Verify with `mise run test tests/test_suite_review.py`. Covers: A small change gets one quality reviewer; The plan names each lane and why
- [x] 3.2 In `plugins/sb-agent-skills/skills/suite-review/SKILL.md`, write the brief for a small quality lane. Make sure that `mise run lint` passes. Verify with `mise run lint`. Verify by a read of `plugins/sb-agent-skills/skills/suite-review/SKILL.md`: if the quality lane is small, its one reviewer is told to look for wrong behavior, hidden failures, behavior with no test, weak types and wrong comments. Covers: none

## 4. Lint and cost

- [x] 4.1 In `plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py`, run the lint script in the plan step as D6 says. In `plugins/sb-agent-skills/skills/review-lint/scripts/review_lint.py`, read the diff of git as D6 says. In `tests/test_suite_review.py`, add one test for each scenario, and one for the agents that a plan names for a change of code. Make sure that the new tests fail without the change. Verify with `mise run test tests/test_suite_review.py`. Covers: The plan step writes the lint report; Claude Code runs the lanes as subagents; Codex runs the lanes with its own reviewers
- [x] 4.2 In `plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py`, add the estimate and the recorded tokens as D7 and D8 say. Add the key to `tests/fixtures/self-merge/report.json`. In `tests/test_suite_review.py`, add one test for each scenario. Make sure that the new tests fail without the change. Verify with `mise run test tests/test_suite_review.py`. Covers: The plan estimates the tokens of each lane; The merged report records the tokens of each lane
- [x] 4.3 In `plugins/sb-agent-skills/skills/suite-review/SKILL.md`, describe the lint step, the estimate and `tokens.json` for Claude Code and Codex. Make sure that `mise run lint` passes. Verify with `mise run lint`. Verify by a read of `plugins/sb-agent-skills/skills/suite-review/SKILL.md`: if the plan names no lint agent, the session starts none. Verify by a read of `plugins/sb-agent-skills/skills/suite-review/SKILL.md`: in Claude Code the session shows the estimate of each lane before any lane starts, and writes the reported tokens of each lane to `tokens.json`. In Codex it does neither. Covers: none

## 5. Integration

- [x] 5.1 Run `/sb-agent-skills:fable-security-review` on the diff of the branch, because the script writes outside the repository and sends text to a judge. Make sure that no finding of the severity `blocker` or `major` is open. Verify with `mise run test tests/test_suite_review.py`. Covers: none
- [x] 5.2 Make sure that the task `check` of the repository passes. Verify with `mise run check`. Covers: none

## Workflow follow-up

- Run `/sb-agent-skills:openspec-review suite-review-sizing implementation` before the pull request merges, and treat `changes-requested` as a blocker.
- After the pull request merges, archive the change.
