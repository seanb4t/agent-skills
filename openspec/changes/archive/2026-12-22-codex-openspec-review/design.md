# Design

## Context

The generator joins the body and shared text for both products, but only the Claude output includes the last line about turns. The fit reviewer also needs a path that only Claude Code currently expands. The [Codex guide](https://learn.chatgpt.com/docs/agent-configuration/subagents) describes personal registration and permission inheritance. The [role loader](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/core/src/agent/role.rs#L34-L106) lists the overrides that apply to a child. A role cannot impose a separate write boundary.

## Goals / Non-Goals

Keep one source for each role and one set of review rules. Use the permissions of the session and detect visible checkout changes. Leave permission administration and personal file ownership with the user.

## Decisions

### D1: Render both products from one body

Add the four Codex blocks with `gpt-6.2-sol` and medium reasoning effort, as in the scope reviewer. Omit a sandbox override. Factor the shared body and final turn sentence out of the Claude renderer so both renderers use exactly the same text. Keep the Claude front matter and model tiers. The shared instructions distinguish the enforced Claude limit from the budget that Codex reviewers track themselves. Each role updates its one report before the first repository read, at halfway and by the stop turn. A single write at the end loses all progress on interruption.

### D2: Resolve the roles and test the directory before dispatch

Follow the suite controller's installed path convention. Resolve scripts and the fit rulebook from the active skill, even when its path contains spaces. Keep the launcher in the plugin and the working directory in the target repository. In a new round use a fresh owner-only temporary directory outside the checkout. Test creation, write and removal with ordinary session permissions. If the launcher needs broader access to prepare its dependency cache, do that separately. An elevated write cannot establish that the reviewers can write.

Add a Codex preflight command to the review scripts. Take the round's role names from the existing phase and round selection. Skip registration for an empty set. Compare only those roles with their installed counterparts in the personal agents directory. Resolve it as `codex_config().parent / 'agents'` from the second reader so that an unset or empty `CODEX_HOME` uses the default. Refuse duplicate registrations by the required name in another personal or project role file. Parse TOML with `tomllib`. Require both files to have a matching name and instructions. Compare every field except valid local model and reasoning effort choices. Report overrides. Refuse other differences or an unreadable file and show both paths and the copy step. Never overwrite a user's file. Reuse the existing registration directory instead of adding another installer. Stop if a role fails to start or its effective registration cannot be determined.

### D3: Use the expected files as the review inputs

Give the fit role a separate absolute rulebook path, independent of the optional repository rows. The prior step requires an absolute file path. Fit reports `blocked` if it cannot read that file. Retain path-only prompts. Use bare role names in Codex and keep the plugin prefix in Claude Code. Start the plan roles together. For implementation, use the batch prompts that the prior step emits and queue excess batches in order. A role writes only its expected report. Only the edges role can also prepare temporary inputs for enforcement probes. Codex uses local file reads and searches. The controller alone runs tests.

The Claude hand-back hook stays in place. In Codex the controller derives the expected path from the prompt and batch. Run the existing checker with the change root, expected change, phase, head and prior file. A missing or invalid report gets one repair request with the same assignment and diagnostics. Never substitute a transcript or a path supplied by the reviewer. A valid partial result goes to the normal merge. On a second failure stop without touching the review. Once all numbered reports pass, move a stray unnumbered report outside the handoff and retain it for inspection. Keep the merge's independent checks of the complete set.

### D4: Detect changes in the checkout

Expose the suite review's `worktree_state` and `worktree_changes` through a plugin-relative import for the Codex review helper. Keep the comparison in one place. Take the first snapshot after setup and controller tests, just before dispatch. Store it privately outside the repository and outside the set of report files. Keep its digest with the controller and require it for each comparison. Compare after all roles finish and after any repair, before another test or merge. Compare the original head, Git status, tracked diff digest and untracked file digests. Exit nonzero for differences, an unreadable file or an invalid snapshot. Chain the final comparison and merge with `&&` so a failure prevents the write. Never undo a change. A clean-tree prerequisite would prevent review of uncommitted plans. Status alone misses edits within a dirty file.

### D5: Keep the second opinion independent

Add `--harness codex|claude` to the deep converter. Default to Claude Code for existing callers. Codex calls the existing Claude reader. Claude Code keeps the Codex reader. Compare the reader and model in the companion cycle report with the selected family before writing an envelope. Reject a mismatched or unknown family. Keep the phase caps, status checks and no-flag path. An unavailable reader cannot supply a successful deep pass. Report the failure and follow the existing incomplete-cycle path.

### D6: Give the same archive advice

Remove the Codex suffix from the decision output. Retain both harness arguments and the existing command, hook matchers, refusal checks and allow behavior. Changing the hook itself would add a second place to maintain the same decision.

## Degraded behavior

When engram or CodeGraph is unavailable, follow the house rules, report the missing source and use local files and searches. No GitHub call is necessary to render or review a local change. If the required base is unavailable locally and GitHub cannot supply it, stop and name the missing ref. No site value is required.

## Risks / Trade-offs

The checkout comparison detects a change after it occurs and cannot attribute it to one writer. A concurrent edit stops the round and remains on disk. A registered role can differ from the active session after an update. Start a fresh session after registration and stop on a dispatch error.

## Migration Plan

Update the plugin, copy the four generated roles to the personal agents directory and start a new session. Review local differences before replacing any file. For rollback, restore the prior plugin and prior role copies and remove only new copies that the user installed for this change. Existing reviews keep their format.

## Requirement map

| Requirement | Decision |
|---|---|
| Both files carry the same name, description and body | D1 |
| Codex checks the roles and the handoff directory | D2 |
| Codex checks each expected report before merge | D3 |
| Codex detects checkout changes during review | D4 |
| The controller runs in the session and reads only checked files | D2, D3, D4 |
| Each lens argues one case | D1, D3 |
| The plan agents have fixed models and tools | D1 |
| A deep review adds one pass from another model family | D5 |
| The gate says in Codex where the review runs | D6 |

## Reuse

- Generate the four new files with `scripts/render_agents.py` from `agents/agents.yaml` and `agents/bodies/osr-common.md`. Follow `plugins/sb-agent-skills/codex-agents/review-scope.toml`.
- Resolve paths as in `plugins/sb-agent-skills/skills/suite-review/SKILL.md`. Use `plugins/sb-agent-skills/skills/openspec-review/references/fit-lens.md` for fit.
- Add `plugins/sb-agent-skills/skills/openspec-review/scripts/codex_review.py` (new) for the preflight and checkout comparison. Use the module loader of `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py` to load `plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py` for the comparison and `plugins/sb-agent-skills/skills/second-opinion/scripts/second_reader.py` for the Codex home. Keep the dependency local to Codex.
- Use the existing round selection, batch and deep paths in `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py` and the checker in `plugins/sb-agent-skills/skills/openspec-review/scripts/handoff_check.py`.
- Keep one decision in `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py`.

## Invariants

- I1: Paired roles have identical instructions. Enforced: scripts/render_agents.py. Test: tests/test_agent_definitions.py::GeneratedFileTests::test_pairs_carry_the_same_name_description_and_body.
- I2: A stale role or failed probe stops dispatch. Enforced: plugins/sb-agent-skills/skills/openspec-review/scripts/codex_review.py. Test: tests/test_openspec_review.py::CodexReviewTests::test_preflight_refuses_invalid_inputs.
- I3: A changed checkout stops the round without a restore. Enforced: plugins/sb-agent-skills/skills/openspec-review/scripts/codex_review.py. Test: tests/test_openspec_review.py::CodexReviewTests::test_dirty_checkout_changes.
- I4: A deep pass cannot reuse its controller's family. Enforced: plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py. Test: tests/test_openspec_review.py::DeepTests::test_deep_other_family.
- I5: Both harnesses give the same archive decision and reason. Enforced: plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py. Test: tests/test_openspec_review.py::GateTests::test_the_gate_decides_the_same_in_codex.

## Not covered

- Git metadata, ignored files, contents of nested repositories and worktrees, further edits inside dirty submodules, changes reverted between snapshots and writes outside the checkout are outside the Git comparison. This comparison provides no sandbox.
- Registration through project overrides or a central role service is outside the personal copy workflow. The preflight cannot inspect a running agent's in-memory instructions.
- The Codex budget cannot guarantee a final write after an interruption. The last valid partial report remains available.
