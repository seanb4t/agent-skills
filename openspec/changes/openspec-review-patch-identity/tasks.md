# Tasks

## 1. The record

- [x] 1.1 Add a test where the head edits a text file, a file with a NUL byte and `proposal.md` of the change. Assert that only the row of the text file holds a patch hash, and that each row holds a content id. Add a test that a removal of lines only and a mode change only each get a hash other than that of an empty patch. Then record the patch hash in the implementation merge. Make sure that `mise run test tests/test_openspec_review.py` exits 0. Verify with `mise run test tests/test_openspec_review.py`. Covers: The merge records the patch of each reviewed file
- [x] 1.2 Add a test that records the hash of a file under a top-level `b/` directory. The test then sets `diff.algorithm=patience`, `diff.noprefix=true` and `diff.indentHeuristic=false` with `git config`, records again and asserts the same hash. Add a test where `main` adds a line above the edit of the change and the change merges `main`. Assert the same hash. Make sure that `mise run test tests/test_openspec_review.py` exits 0. Verify with `mise run test tests/test_openspec_review.py`. Covers: The merge records the patch of each reviewed file

## 2. The gate

- [x] 2.1 Add tests for a base edit, a rebase and a new edit. Add a test that puts back a removal of lines only, and a test that puts back only the mode of a file whose change also edits a line, after `main` edits another line. Each of the two tests asserts a deny that names the file. Add a test where the record has no `patch` column and `main` edits another line of a recorded file. Assert that the deny reason names that file. Then accept a matching patch before the change lands. Make sure that `mise run test tests/test_openspec_review.py` exits 0. Verify with `mise run test tests/test_openspec_review.py`. Covers: A patch keeps a file current before the change lands; The gate compares reviewed content, not paths
- [x] 2.2 Add tests for a squash merge, a merge commit, a later commit, changed code and an archive branch. Add a test where the current commit is the commit before the landing commit, and assert a deny. Then find the landing commit and compare with it. Make sure that `mise run test tests/test_openspec_review.py` exits 0. Verify with `mise run test tests/test_openspec_review.py`. Covers: A patch keeps a file current after the change lands

## 3. The skill text

- [x] 3.1 Say in `SKILL.md` of `openspec-review` how the gate compares a patch. Add the column `patch` to the `review.md` template of the schema. Make sure that the text names the column `patch` and the landing commit. Verify with `rg -q 'landing commit' plugins/sb-agent-skills/skills/openspec-review/SKILL.md`. Covers: none

## 4. Final checks

- [x] 4.1 Make sure that `mise run check` exits 0. Verify with `mise run check`. Covers: none
