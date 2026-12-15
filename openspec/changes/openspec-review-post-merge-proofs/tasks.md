# Tasks

## 1. Proof tasks in tasks.md

- [x] 1.1 Move the task reader and the `Covers:` split to the library, add the post-merge group, and make `spec_check.py` test each proof task, with tests. Make sure that tests cover `## Post-merge` with no number, a later `Post-merge` in a title, and an ordinary group after the proof group. Verify with `mise run test tests/test_spec_check.py`. Covers: A post-merge group holds the proof tasks
- [x] 1.2 Leave the proof command out of the hash of `tasks.md`, with tests. Make sure that a changed `Covers:` line and a changed ordinary command still deny. Verify with `mise run test tests/test_openspec_review.py`. Covers: The gate compares reviewed content, not paths

## 2. The review before the merge

- [x] 2.1 Add the `post-merge` matrix status to the handoff schema, make the merge test each such row and write the proofs table, with tests. Make sure that tests show: a valid row is not `not-run` and approves, a row for an ordinary task or another requirement blocks, a retry keeps the row, and the table has one empty row for each proof task or no section. Verify with `mise run test tests/test_openspec_review.py`. Covers: The merge accepts a post-merge row only for its proof task; The merge lists the proofs that the change owes
- [x] 2.2 Change the agent bodies `osr-verify`, `osr-common` and `osr-plan-edges` and the skill text, run `mise run render`, and add tests of the texts. Make sure that the rendered agent files hold the rules. Verify with `mise run test tests/test_openspec_review.py`. Covers: The verify pass leaves a proof task open; The verify pass checks tasks, decisions and invariants
- [x] 2.3 Change the guidance line in the schema, the setup skill, `openspec/config.yaml` and the test fixtures, and make the schema say to run no proof command before the merge and to write a command that tests for the change itself. Make sure that no file of the plugin names the final task group for the review. Verify with `mise run test tests/test_openspec_review.py`. Covers: The guidance places the review before the merge

## 3. After the merge

- [x] 3.1 Add `review_merge.py proof` and the gate rule for each proof task, with tests of a squash merge. Make sure that tests cover the old change branch after landing, a command with a token option, a command with a pipe and two spaces, and a later run that replaces a failed one. Verify with `mise run test tests/test_openspec_review.py`. Covers: The proof command records a run after the change lands; The gate asks for each proof
- [x] 3.2 Add the step after the merge to the skill text, with the rule that a proof command tests for the change itself, and the record description to the review template. Make sure that the whole check passes. Verify with `mise run check`. Covers: none
