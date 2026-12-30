# Tasks

## 1. One rule for a current file

- [ ] 1.1 Add tests that fail first for the base edit, the branch edit on top of a base edit, the removed line, the file with no patch and the landed change. Move `patch_changes()` to the library and call it from `narrow_scope()`. Verify with `mise run test tests/test_openspec_review.py`. Covers: The prior step and the gate keep a file current by one rule; A round after an approval grades what changed

## 2. Unnamed documents

- [ ] 2.1 Add tests that fail first for each scenario of the narrow round with unnamed documents, for code and new files that still give a pass, for the rerun and for the `partial` envelope. Add `DOCUMENT_SUFFIXES`, the `unnamed files:` line and the `blocker`. Verify with `mise run test tests/test_openspec_review.py`. Covers: A narrow round reads an unnamed document; A round that cannot be narrow is a pass; A rerun of a narrow round grades the same requirements; An unread document is a blocker
- [ ] 2.2 Add tests that fail first for the refusal when nothing changed, and for the fix of a narrow round, then add both rules. Verify with `mise run test tests/test_openspec_review.py`. Covers: No round is needed when nothing changed; A retry with nothing to grade is no retry; A fix of a narrow round gets a narrow round; A narrow round starts a count of retries

## 3. Skill and agent text, and checks

- [ ] 3.1 Say the new rules in the skill text. Verify by a read of `plugins/sb-agent-skills/skills/openspec-review/SKILL.md`: an unnamed documentation page gets a narrow round, code and new files give a pass, a base edit that the gate accepts is no change, and no round is needed when nothing changed. Covers: none
- [ ] 3.2 Say in the agent body what `verify` does with the unnamed files, and run `mise run render`. Verify by a read of `agents/bodies/osr-verify.md`: in a narrow round, batch 1 reads the lines of each file of `unnamed files:` and raises a defect for a wrong statement. Covers: none
- [ ] 3.3 Run the full check. Verify with `mise run check`. Covers: none
