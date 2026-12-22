# Tasks

## 1. Generate and register the reviewers

- [ ] 1.1 Add the four Codex entries in `agents/agents.yaml`. Share the final turn sentence in `scripts/render_agents.py`. Adapt the common body and fit instructions for both products, then run `mise run render`. Update the inventory and paired output tests in `tests/test_agent_definitions.py`. Make sure that the four names, models, effort, body equality, limits of 60 and 90, missing Codex sandbox override and unchanged output for agents without shared text pass. Verify with `mise run test tests/test_agent_definitions.py`. Covers: Both files carry the same name, description and body; Each lens argues one case; The plan agents have fixed models and tools
- [ ] 1.2 Document registration and refresh of just the four roles. Make sure that a user can locate the installed files, preserve local edits, copy the roles and start a fresh session. Verify by a read of `README.md`: the user can register the four roles, run a review from Codex and tell which skill still needs Claude Code. Covers: none

## 2. Prepare and protect the round

- [ ] 2.1 Add the preflight in `codex_review.py` beside `review_merge.py` as D2 describes. Add `CodexReviewTests` in `tests/test_openspec_review.py` with temporary role directories. Include `test_preflight_refuses_invalid_inputs`. Make sure that matching files and model or effort overrides pass, bad files and failed directory operations stop dispatch, a path with spaces works, the probe leaves no file on success and a check needs no roles. Verify with `mise run test tests/test_openspec_review.py::CodexReviewTests`. Covers: Codex checks the roles and the handoff directory
- [ ] 2.2 Reuse the second reader's comparison from the Codex helper before and after each group of reviewers, including repairs. Add `test_dirty_checkout_changes` and cases for a moved head, Git failure and unchanged dirty files. Make sure that a tracked edit or a changed untracked file stops the round even when status stays the same and that no file is restored. Verify with `mise run test tests/test_openspec_review.py::CodexReviewTests`. Covers: Codex detects checkout changes during review

## 3. Run and validate the review

- [ ] 3.1 Update the controller for installed paths, bare Codex names, private handoff directories, limited slots, the fit rulebook and report repair. Keep Claude Code's hand-back hook and the existing test and merge sequence. Add cases for prompt paths, wrong head and replacement, missing numbered reports and valid partial reports with the script fixtures in `tests/test_openspec_review.py`. Make sure that the checker and merge accept only valid reports for the expected round. Verify with `mise run test tests/test_openspec_review.py`. Covers: Codex checks each expected report before merge; The controller runs in the session and reads only checked files
- [ ] 3.2 Read `evals/README.md` first. Add eval coverage for role selection, a queued verify batch, a missing role and one failed repair without making a real model a dependency of CI. Exercise the workflow on an isolated install when reviewing the implementation. Make sure that the controller stops on a failed prerequisite, retains partial work and never substitutes a transcript. Verify by a read of `plugins/sb-agent-skills/skills/openspec-review/SKILL.md`: the controller can run both phases, limit concurrency, compare the checkout and send back an invalid report only once. Covers: Codex checks each expected report before merge; The controller runs in the session and reads only checked files
- [ ] 3.3 Add the harness argument and family check to the deep converter in `review_merge.py`. Update the skill's reader selection and retire the obsolete Claude-only expectation in the existing coverage. Extend `DeepTests` for both products, the default, unknown and conflicting readers and models, and an incomplete cycle. Make sure that only a completed cycle from the other family produces an envelope. Verify with `mise run test tests/test_openspec_review.py::DeepTests`. Covers: A deep review adds one pass from another model family
- [ ] 3.4 Remove the Codex suffix in `openspec_review_gate.py` and update `GateTests`. Make sure that missing and stale reviews give identical reasons, errors still fail closed and approved reviews still pass in both products. Verify with `mise run test tests/test_openspec_review.py::GateTests`. Covers: The gate says in Codex where the review runs

## 4. Integration

- [ ] 4.1 Run `/sb-agent-skills:fable-security-review` on the changes that read registrations and write temporary files outside the checkout. Make sure that the review accounts for inherited access, path handling and file ownership. Verify by a read of `plugins/sb-agent-skills/skills/openspec-review/scripts/codex_review.py`: the helper never replaces a user's role file and keeps temporary state private. Covers: none
- [ ] 4.2 Make sure that generated files match their sources and the full repository checks pass. Verify with `mise run check`. Covers: none

## Workflow follow-up

- Run the implementation review before merge. Resolve any blocking findings.
- Archive the change after merge and sync both specs.
