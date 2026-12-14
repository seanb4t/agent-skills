# Tasks

## 1. The record

- [ ] 1.1 Add tests for the patch column. Then record a patch hash for each reviewed file outside the change root in the implementation merge. Make sure that `mise run test tests/test_openspec_review.py` exits 0. Verify with `mise run test tests/test_openspec_review.py`. Covers: The merge records the patch of each reviewed file

## 2. The gate

- [ ] 2.1 Add tests for a base edit, a rebase, a new edit and a reverted edit. Then accept a matching patch before the change lands. Make sure that `mise run test tests/test_openspec_review.py` exits 0. Verify with `mise run test tests/test_openspec_review.py`. Covers: A patch keeps a file current before the change lands; The gate compares reviewed content, not paths
- [ ] 2.2 Add tests for a squash merge, a merge commit, a later commit, changed code and an archive branch. Then find the landing commit and compare with it. Make sure that `mise run test tests/test_openspec_review.py` exits 0. Verify with `mise run test tests/test_openspec_review.py`. Covers: A patch keeps a file current after the change lands

## 3. The skill text

- [ ] 3.1 Say in `SKILL.md` of `openspec-review` how the gate compares a patch. Make sure that the text names the column `patch` and the landing commit. Verify with `rg -q 'landing commit' plugins/sb-agent-skills/skills/openspec-review/SKILL.md`. Covers: none

## 4. Final checks

- [ ] 4.1 Make sure that `mise run check` exits 0. Verify with `mise run check`. Covers: none
