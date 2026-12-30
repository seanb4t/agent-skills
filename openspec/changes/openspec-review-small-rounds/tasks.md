# Tasks

## 1. One rule for a current file

- [x] 1.1 Add tests that fail first for the base edit, the branch edit on top of a base edit, the removed line, the file with no patch, the failed comparison and the landed change. Move `patch_changes()` to the library and call it from `narrow_scope()`. Verify with `mise run test tests/test_openspec_review.py`. Covers: The prior step and the gate keep a file current by one rule; A round after an approval grades what changed

## 2. Unnamed documents

- [x] 2.1 Add tests that fail first for each scenario of the narrow round with unnamed documents, for code, new and deleted files that still give a pass, for the rerun, the retry and the `partial` envelope. Add `DOCUMENT_SUFFIXES`, the one function that lists unnamed documents, the `unnamed files:` line and the `blocker`. Verify with `mise run test tests/test_openspec_review.py`. Covers: A narrow round reads an unnamed document; A round that cannot be narrow is a pass; A rerun of a narrow round grades the same requirements; An unread document is a blocker; A rerun and a retry after a narrow round read its documents again
- [x] 2.2 Add tests that fail first for the refusal when nothing changed, its `partial` and failed run cases, and for the small fix after a narrow round with its limit, then add both rules. Verify with `mise run test tests/test_openspec_review.py`. Covers: No round is needed when nothing changed; A small fix after a narrow round is a retry; A retry with nothing to grade is a pass; Two narrow rounds lead to a pass

## 3. Skill and agent text, and checks

- [x] 3.1 Say the new rules in the skill text. Verify by a read of `plugins/sb-agent-skills/skills/openspec-review/SKILL.md`: an unnamed documentation page gets a narrow round, code and new files give a pass, a base edit that the gate accepts is no change, and no round is needed when nothing changed. Covers: none
- [x] 3.2 Say in the agent body what `verify` does with the unnamed files, and run `mise run render`. Verify by a read of `agents/bodies/osr-verify.md`: batch 1 reads each file of `unnamed files:` in a narrow round and in a retry, and raises a defect for a wrong statement. Covers: none
- [x] 3.3 Run the full check. Verify with `mise run check`. Covers: none
