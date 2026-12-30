# Tasks

## 1. The plan and the report

- [ ] 1.1 Add the failing tests in `UntrackedTest` of `tests/test_suite_review.py` for each scenario of the delta spec, and then change `suite_review.py` until they pass. Verify with `mise run test tests/test_suite_review.py`. Covers: An untracked file stops the plan; A review without the untracked files says so; Each lane reads the diff of the plan

## 2. The texts

- [ ] 2.1 Change the diff command in `agents/bodies/review-scope.md` and `agents/bodies/review-impact.md`, and run `mise run render`. Verify by a read of `agents/bodies/review-scope.md`: the agent reads uncommitted changes of tracked and intent-to-add files. Verify by a read of `agents/bodies/review-impact.md`: the agent reads uncommitted changes of tracked and intent-to-add files. Covers: Each lane reads the diff of the plan
- [ ] 2.2 In `SKILL.md` of suite-review, say what the operator does if the plan stops, and which diff each brief names. Verify by a read of `plugins/sb-agent-skills/skills/suite-review/SKILL.md`: the session runs `git add -N` or passes `--without-untracked` only after the operator chose it. Covers: none

## 3. Checks

- [ ] 3.1 Run every check, and make sure that it passes. Verify with `mise run check`. Covers: none
