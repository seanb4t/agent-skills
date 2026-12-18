# Tasks

## 1. The refusal

- [x] 1.1 In `review_merge.py`, refuse in `prior` as D1, D2 and D3 say, and describe the refusal in the help text. Add the class `PromptFileTests` to `tests/test_openspec_review.py` with one test for each scenario. Give the prompt files of the present tests the right names and the three lines. Make sure that each test of a refusal fails without the change. Verify with `mise run test tests/test_openspec_review.py`. Covers: A round starts no agent without its prompt file
- [x] 1.2 In `plugins/sb-agent-skills/skills/openspec-review/SKILL.md`, say what the session does after the refusal. Make sure that the lint steps pass. Verify with `mise run lint`. Verify by a read of `plugins/sb-agent-skills/skills/openspec-review/SKILL.md`: if a prompt file has another name or lacks one of the three lines, the prior step refuses, and the session corrects the file and runs the step again before it starts an agent. Covers: none

## 2. Integration

- [x] 2.1 Make sure that the task `check` of the repository passes. Verify with `mise run check`. Covers: none

## Workflow follow-up

- Run `/sb-agent-skills:openspec-review openspec-review-prompt-names implementation` before the pull request merges, and treat `changes-requested` as a blocker.
- After the pull request merges, archive the change.
