# Tasks

## 1. The report of an old name

- [x] 1.1 In `openspec_review_setup.py`, add `MOVED` and `old_names()`, and add one text to `outdated()`, as D1 and D2 say. Add one test for each new scenario to `SetupQuestionTests` in `tests/test_openspec_review.py`, and one that each name of `MOVED` is a skill of this plugin. Make sure that the tests of an old name fail without the change, and that the test of a valid name fails with a pattern that does not look for the end of the name. Verify with `mise run test tests/test_openspec_review.py::SetupQuestionTests`. Covers: The session asks about an outdated setup

## 2. The replacement

- [x] 2.1 In `openspec_review_setup.py`, add the command `rename-skills`, as D3 and D4 say. Add one test for each scenario of the requirement to `SetupQuestionTests` in `tests/test_openspec_review.py`. Make sure that the test of an own entry fails with a pattern that also matches inside a longer entry. Verify with `mise run test tests/test_openspec_review.py::SetupQuestionTests`. Covers: A command replaces the old skill names of a configuration
- [x] 2.2 In the `SKILL.md` of `openspec-review-setup`, run `rename-skills` before the edits, and say which entry counts as present and what to do with two equal ones, as D5 says. Run the skill on a fixture repository with a setup from before the move, and record the run as `old-names`. Make sure that a test compares the recorded result with the edits of the skill text. Verify with `mise run test tests/test_openspec_review.py::SetupRunRecordTests`. Verify by a read of `plugins/sb-agent-skills/skills/openspec-review-setup/SKILL.md`: the session learns that it runs `rename-skills` first, that an entry in other words counts as present, and that it deletes the second of two equal entries. Covers: A repository adopts the schema with one skill run

## 3. The findings of the suite review

- [x] 3.1 In `openspec_review_setup.py`, also replace the old wording with the new name of the skill, accept a comment after an entry, refuse a link out of the repository, and replace the file only when the new text is complete, as D3 and D4 say. Write through no link that the repository holds. Add one test for each to `SetupQuestionTests` in `tests/test_openspec_review.py`, and make sure that each one fails without the change. Also test an old name in `context`, an own entry with CRLF line ends, and an own entry with a dash before the old text. Verify with `mise run test tests/test_openspec_review.py::SetupQuestionTests`. Covers: A command replaces the old skill names of a configuration
- [x] 3.2 In the `SKILL.md` of `openspec-review-setup`, stop on each exit code other than 0, and count an entry in other words only if it lets `changes-requested` stop the work. Verify with `mise run test tests/test_openspec_review.py::SetupRunRecordTests`. Verify by a read of `plugins/sb-agent-skills/skills/openspec-review-setup/SKILL.md`: the session stops when `rename-skills` does not exit 0, and an entry that ignores `changes-requested` does not count as present. Covers: none

## 4. Integration

- [ ] 4.1 Make sure that the task `check` of the repository passes. Verify with `mise run check`. Covers: none

## Workflow follow-up

- Run `/sb-agent-skills:openspec-review setup-old-skill-names implementation` before the pull request merges, and treat `changes-requested` as a blocker.
- After the pull request merges, archive the change.
