# Tasks

## 1. Checker

- [ ] 1.1 Add the item form to `review_handoff_schema.json` and the item rules to `handoff_check.py`, with a test written first for each refused form, each legal name, each bad run number and a secret in an item. Verify with `mise run test tests/test_openspec_review.py::CoveredByCheckerTests`. Covers: A matrix row lists one test or run in each item

## 2. Merge

- [ ] 2.1 Store the items in `review.md`, resolve run numbers and match each item, with a failing test written first for each issue and each way to a false pass, among them an empty list and a changed file with a name outside ASCII. Move the shared patterns and the numbered runs reader to `openspec_review_lib.py`. Verify with `mise run test tests/test_openspec_review.py::CoveredByTests`. Covers: The review record keeps the items of a row; A test item is proved by a run of its test; A run item is proved by the identical command; Verification runs match the matrix rows; The merge accepts a post-merge row only for its proof task
- [ ] 2.2 Move the tests that write a text `covered_by`, and the `fixture.py` of `evals/osr-verify-narrow-late-break` and of `evals/osr-verify-retry-still-broken`, to items. Build both projects without a model run. Verify with `mise run test tests/test_openspec_review.py`. Covers: none

## 3. Texts

- [ ] 3.1 Describe the items in `agents/bodies/osr-common.md`, `agents/bodies/osr-verify.md` and `SKILL.md`, then run `mise run render`. Verify with `mise run check`. Verify by a read of `plugins/sb-agent-skills/skills/openspec-review/SKILL.md`: the controller learns how to run each kind of item, and never to change, move or remove a line of the runs file once an agent started. Verify by a read of `agents/bodies/osr-common.md`: the reviewer learns each item form and when to use it. Verify by a read of `agents/bodies/osr-verify.md`: the reviewer learns that a post-merge row holds one task item. Covers: none
