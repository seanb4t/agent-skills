# Tasks

## 1. The answer of OpenSpec

- [x] 1.1 Add the fake command `tests/fixtures/openspec-review/setup-bin/openspec`, as D5 says. In `openspec_review_setup.py`, add `openspec_answer()` and `OPENSPEC_SECONDS`, and call it from `old_files()` for the files with no readable version, as D1 to D4 say. Add one test for each scenario of the new requirement to `SetupQuestionTests` in `tests/test_openspec_review.py`, and change `test_the_versions` for the scenario "A version that cannot be read". Make sure that the test of current files fails without the change, and that the test of the offline call fails without the three variables. Verify with `mise run test tests/test_openspec_review.py::SetupQuestionTests`. Covers: The installed OpenSpec decides on files with no version; The session asks about an outdated setup
- [x] 1.2 Update the docstring of `openspec_review_setup.py` for `status`, so that it names the answer of OpenSpec. Verify by a read of `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py`: the help of `status` says that a file with no readable version is decided by the installed `openspec`. Covers: none

## 2. The findings of the suite review

- [x] 2.1 In `openspec_review_setup.py`, add `find_openspec()` and run only an `openspec` from an absolute PATH entry outside the repository, with that PATH, as D6 says. Run each call in its own process group, kill the group on a timeout, add `MISE_NOT_FOUND_AUTO_INSTALL=0`, catch a `RecursionError`, give a reason from a fixed set, and pass the environment of the check to the call, as D3 says. Add the dry-run modes to the fake, and add one test for each new scenario, the shared limit, the boundary version 2.3.0, the singular text, the `status` exit code and the old sanitizing test. Make sure that each of these tests fails when its guard is removed. Verify with `mise run test tests/test_openspec_review.py::SetupQuestionTests`. Covers: The installed OpenSpec decides on files with no version

## 3. Integration

- [x] 3.1 Make sure that the task `check` of the repository passes. Verify with `mise run check`. Covers: none

## Workflow follow-up

- Run `/sb-agent-skills:openspec-review openspec-setup-no-version-line implementation` before the pull request merges, and treat `changes-requested` as a blocker.
- After the pull request merges, archive the change, and close issue #94.
