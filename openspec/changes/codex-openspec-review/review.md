---
verdict: approve-with-notes
phase: plan
reviewed_at: 2026-12-22T01:36:25+00:00
head: 65970dbb1d46e22e78acd87939388ec57f93c10b
round: 1
next_id: 11
lenses:
  spec-lint: ok
  plan-approach: ok
  plan-fit: ok
  plan-edges: ok
  verify: not-applicable
  second-opinion: not-applicable
---
# Review

## Questions

None.

## Intent

| item | source | requirements |
|---|---|---|
| Port the four OpenSpec reviewer roles | goal | Both files carry the same name, description and body; Each lens argues one case; The plan agents have fixed models and tools |
| Make the roles easy to register in Codex | goal | Codex checks the roles and the handoff directory |
| Let Codex produce the review that the new archive gate requires | goal | The controller runs in the session and reads only checked files; Codex checks each expected report before merge; Codex detects checkout changes during review; A deep review adds one pass from another model family; The gate says in Codex where the review runs |
| Ship the four OpenSpec reviewers for Codex with the same instructions and progress reports as their Claude Code counterparts. | what-changes | Both files carry the same name, description and body; Each lens argues one case; The plan agents have fixed models and tools |
| Run plan and implementation reviews in Codex. Before a round starts reviewers, make sure that the required roles are current and can write their reports. | what-changes | The controller runs in the session and reads only checked files; Codex checks the roles and the handoff directory |
| Stop a Codex review if the checkout changes during the round or a required report still fails after one repair attempt. | what-changes | Codex detects checkout changes during review; Codex checks each expected report before merge |
| Use a Claude second opinion for a deep review in Codex. Keep the Codex second opinion in Claude Code. | what-changes | A deep review adds one pass from another model family |
| Give both products the same archive guidance. | what-changes | The gate says in Codex where the review runs |

## Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|
| R-1 | plan-edges | should-fix | in-change | I3 names codex_review.py as the place that stops the round after a checkout change, but that script only reports. No task ties the merge to its result, so a skipped or ignored comparison still lets review_merge.py write review.md. The suite review puts the same comparison inside its merge. | design.md > D4: Detect changes in the checkout — "Report the differences or a read failure and stop." | In task 2.2, say that the comparison exits nonzero for a difference and for a failed snapshot, and test both exit codes. In task 3.1, give the Codex merge as one shell command that runs the comparison first and the merge only after exit 0, and add that statement to a read check of SKILL.md. |  |  | unmet-requirement |
| R-2 | plan-edges | should-fix | in-change | In Codex the fit role finds its rulebook only through the new prompt line, but no task makes a script refuse a fit prompt without that line. The prior step checks three keys only, so the role can start with no rulebook and still return a valid ok report. | design.md > D3: Use the expected files as the review inputs — "Give the fit role a separate absolute rulebook path, independent of the optional repository rows." | In task 3.1, make the prior step refuse a plan pass whose osr-plan-fit prompt has no rulebook line, an empty value, a relative path or a path that is no file. Add these four cases to PromptFileTests in tests/test_openspec_review.py, and tell the role to stop with a blocked status when the file is unreadable. |  |  | unmet-requirement |
| R-3 | plan-edges | should-fix | in-change | Task 2.1 proves only that the preflight passes or stops. Its scenarios also promise the name of the role, the copy step, a warning for a local model, an unchanged user file and the name of the failing directory. A preflight that exits 1 with no text would pass the planned tests. | tasks.md > 2. Prepare and protect the round — "matching files and model or effort overrides pass, bad files and failed directory operations stop dispatch" | In task 2.1, assert the output too: role name, both paths and the copy step for a missing, unreadable, malformed and differing file; a warning and equal bytes of the user's file for an override; the directory path for a failed create, write and removal. Include one differing field that is not the instructions, such as an added sandbox_mode. |  |  | unmet-requirement |
| R-4 | plan-edges | should-fix | in-change | The handoff directory must be private, new and outside the checkout, but no planned test checks any of the three. The skill uses a fixed name for each round, so a second try at the same head can meet the old directory with its old reports, and the checker accepts such a report. | design.md > D2: Resolve the roles and test the directory before dispatch — "In a new round use a fresh owner-only temporary directory outside the checkout." | In task 2.1, let the preflight create the directory and add three cases to CodexReviewTests: the mode is 0700 under a permissive umask, an existing directory with an old osr-*.json is refused or not reused, and a temporary directory inside the checkout is refused. |  |  | unmet-requirement |
| R-5 | plan-edges | should-fix | in-change | ped-5: Task 2.2 tests a Git failure, but not the other ways in which a snapshot fails. worktree_state reads each untracked file with no guard, so an unreadable file raises PermissionError and not ReaderError. The stored first snapshot can also be missing or malformed at the comparison.; ped-7: The comparison does not see an edit inside an untracked nested repository or worktree, because Git reports the directory as one entry and its hash is empty. An edit inside a submodule that was already dirty is also not seen. Not covered lists neither case. | plugins/sb-agent-skills/skills/second-opinion/scripts/second_reader.py:443 — "untracked[entry[3:]] = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else ''" | ped-5: In task 2.2, add three cases to CodexReviewTests: an untracked file with mode 000, a missing snapshot file and a snapshot file that is no valid JSON. Each one must exit nonzero with one line that names the path, and with no traceback.; ped-7: Add nested repositories, nested worktrees and dirty submodules to the first item of Not covered in design.md, or hash their content in worktree_state. |  |  | unmet-requirement |
| R-6 | plan-edges | should-fix | in-change | Task 3.2 is the only proof of the slot queue and of the Codex role selection, but its verification reads SKILL.md only. The planned eval cases run through the Claude Code eval command, so they cannot start a Codex role, and the run on an isolated install leaves no record. The task can pass with the Codex flow broken. | tasks.md > 3. Run and validate the review — "Add eval coverage for role selection, a queued verify batch, a missing role and one failed repair" | In task 3.2, extend the read check of SKILL.md to these statements: start only the batches that fit, start the next one when a role ends, expect one numbered report for each batch, use the bare role names. Also name the file that records the Codex run of the isolated install with its three batches and two slots. |  |  | false-test |
| R-8 | plan-edges,plan-fit | should-fix | in-change | pfi-2: The preflight must locate the personal agents directory, but D2 does not name the Codex home rule that second_reader.py already has, which honors CODEX_HOME.; ped-8: Codex picks a role by its name field and not by its file name. If a second file in the personal agents directory holds the same name, the preflight can pass on the current file while Codex starts the other one. Not covered lists only project overrides and a central role service. | design.md > D2: Resolve the roles and test the directory before dispatch — "Compare only those roles with their installed counterparts in the personal agents directory." | pfi-2: Name in D2 that the preflight finds the agents directory under the Codex home that codex_config() of second_reader.py resolves (codex_review.py already loads that module), so a set CODEX_HOME is honored.; ped-8: In task 2.1, make the preflight read the name field of each TOML file in the agents directory and refuse a required name that two files hold, with one test case. Otherwise list the case in Not covered. |  |  | wrong-behaviour |
| R-7 | plan-fit | should-fix | deviates-design | D4 reuses the second reader's checkout comparison and does not name the hardened one in suite_review.py, which openspec-review already loads. The chosen one lets a diff driver or textconv filter shape the hashed diff. | design.md > D4: Detect changes in the checkout — "Expose the existing second reader's `worktree_state` and `worktree_changes` through a plugin-relative import"; scope basis: proposal.md > Impact — "It reuses the checkout comparison from the second reader." | In D4 and Reuse, take worktree_state and worktree_changes from suite_review.py through the load_module call openspec_review_lib.py already makes, or give the second reader's copy the same --no-ext-diff and --no-textconv flags and say why it is the one to use. |  |  | unmet-requirement |
| R-9 | plan-edges | suggestion | in-change | If a verify batch first writes osr-verify.json and then repairs it with the right numbered file, the unnumbered file stays in the directory. The merge then refuses the complete set of valid reports. The design covers only the batch that never supplies its numbered report. | plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py:306 — "raise Refusal('osr-verify.json sits beside batch envelopes: remove it, or the batch envelopes, and run the merge again')" | In D3, say that the controller moves a stray unnumbered report out of the handoff directory once every numbered report passes, and add that statement to the read check of SKILL.md in task 3.2. |  |  |  |
| R-10 | plan-edges | suggestion | in-change | The design does not say which directory the preflight reads when CODEX_HOME is set. The second reader honours that variable, and the README names the default directory only. A preflight on the fixed default can stop a good setup or accept a stale role. | plugins/sb-agent-skills/skills/second-opinion/scripts/second_reader.py:162 — "return Path(os.environ.get('CODEX_HOME') or Path.home() / '.codex') / 'config.toml'" | In D2, resolve the agents directory from CODEX_HOME with the default under the home directory, as second_reader.py does. Add a case for the variable set, unset and empty to CodexReviewTests, and name the variable in the README step. |  |  |  |

## Repeats

None.

## Accepted

None.

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | plan | pass | 65970dbb1d46e22e78acd87939388ec57f93c10b | 1db90df6bd19a6d9b53251190dec523960b45ef4bc61dafb5663a85b1f147720 | d0e4938f900b | approve-with-notes | 10 | 0 | 0 | 0 |  |

## Judge

judge: 0 questions, 0.000 USD, stopped: --no-judge

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|

### Not run

Plan phase: no verification runs.

## Verification runs

None.

## Dropped

None.

## Lens notes

- plan-approach: The two web sources in the Context of design.md (the Codex subagent guide and role.rs at rust-v0.179.0) were not opened, because this reviewer has no web tool. Rows A1 and A2 of explore.md record that the author opened them.
- plan-approach: The requirement 'The gate says in Codex where the review runs' keeps its old name, although its new text asks for the same reason in both products.
- plan-edges: No enforcement script was probed: the session denied the Bash tool. Each statement about an existing script comes from a read of its code, not from a run.
- plan-edges: I1: Paired roles have identical instructions, with the turn limit and the stop turn \| enforced at scripts/render_agents.py, one shared function for both renderers \| boundary test planned in task 1.1: 60 and 90 turns, and an agent with no shared text
- plan-edges: I2: A stale role or a failed probe stops dispatch \| enforced at codex_review.py (new) and the skill text \| boundary test test_preflight_refuses_invalid_inputs, see ped-3, ped-8 and ped-9
- plan-edges: I3: A changed checkout stops the round and nothing is restored \| the script reports, and only the skill text stops the merge, see ped-1 \| boundary test test_dirty_checkout_changes, see ped-5 and ped-7
- plan-edges: I4: A deep pass never uses the family of its controller \| enforced at deep() of review_merge.py \| boundary test test_deep_other_family, planned for both products, the default, unknown and conflicting readers and models
- plan-edges: I5: Both harnesses give the same archive decision and reason \| enforced at main() of openspec_review_gate.py through the removal of CODEX_NOTE \| boundary test test_the_gate_decides_the_same_in_codex, with missing, stale, failed-closed and approved states planned
- plan-edges: I6: The handoff directory is always private, new and outside the checkout \| enforced at codex_review.py by D2 \| boundary test none, see ped-4
- plan-edges: I7: Only a report for the expected change, phase and head enters the merge \| enforced at load_envelopes() of review_merge.py and at handoff_check.py \| boundary test planned in task 3.1 with a wrong head and its replacement
- plan-edges: I8: Each verify batch has its own numbered report \| enforced at join_verify() of review_merge.py \| boundary test test_missing_batch_envelope exists. It has no case where only the unnumbered report exists, and by a read the merge refuses that case too
- plan-edges: I9: A failing report gets at most one repair \| enforced at the skill text only \| boundary test none, and task 3.2 plans a read check of the statement
- plan-edges: I10: The fit prompt always holds the rulebook path \| enforced at none \| boundary test none, see ped-2
- plan-edges: Past the cap of 10, three smaller edges stay without a finding. The checker exits 3 for an unreadable prior file, which is a fault of the controller, so that exit must not use up the repair of the role. D2 allows only a valid local model and effort, but does not say what is valid, for example an empty or non-string value. A family check that knows only GPT names would refuse another OpenAI model that the default call accepts today.
- plan-edges: Tests outside the files that tasks 1.1 and 3.3 run pin text that the change edits: test_osr_plan_fit in tests/test_suite_agents.py, and test_the_skill_runs_the_deep_pass_only_on_the_flag in AgentContractTests. Task 4.2 runs both.
- plan-fit: The checkout comparison already exists twice (second_reader.py and suite_review.py). The change adds no third copy, so no duplication finding is raised.
- plan-fit: D2 asks for a fresh owner-only temporary directory, while step 2 of the openspec-review skill already names a per-round handoff path. No consequence was found, so no finding; the skill text of task 3.1 is the place to state one rule.
- plan-fit: The other Reuse rows (renderer, path resolution, fit rulebook, round and batch selection, handoff_check.py, the gate) name the closest existing pattern.

## Ledger

| id | first | last | severity | scope | consequence | location | disposition | basis | fixed_after | override | judge | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-1 | 1 | 1 | should-fix | in-change | unmet-requirement | ["artifact",["design.md","D4: Detect changes in the checkout"],"Report the differences or a read failure and stop."] | fixed | e9c9bd36728bed8cfda3e868ea6d9cbd699951c0 | 1 |  |  | I3 names codex_review.py as the place that stops the round after a checkout change, but that script only reports. No task ties the merge to its result, so a skipped or ignored comparison still lets review_merge.py write review.md. The suite review puts the same comparison inside its merge. |
| R-2 | 1 | 1 | should-fix | in-change | unmet-requirement | ["artifact",["design.md","D3: Use the expected files as the review inputs"],"Give the fit role a separate absolute rulebook path, independent of the optional repository rows."] | fixed | e9c9bd36728bed8cfda3e868ea6d9cbd699951c0 | 1 |  |  | In Codex the fit role finds its rulebook only through the new prompt line, but no task makes a script refuse a fit prompt without that line. The prior step checks three keys only, so the role can start with no rulebook and still return a valid ok report. |
| R-3 | 1 | 1 | should-fix | in-change | unmet-requirement | ["artifact",["tasks.md","2. Prepare and protect the round"],"matching files and model or effort overrides pass, bad files and failed directory operations stop dispatch"] | fixed | e9c9bd36728bed8cfda3e868ea6d9cbd699951c0 | 1 |  |  | Task 2.1 proves only that the preflight passes or stops. Its scenarios also promise the name of the role, the copy step, a warning for a local model, an unchanged user file and the name of the failing directory. A preflight that exits 1 with no text would pass the planned tests. |
| R-4 | 1 | 1 | should-fix | in-change | unmet-requirement | ["artifact",["design.md","D2: Resolve the roles and test the directory before dispatch"],"In a new round use a fresh owner-only temporary directory outside the checkout."] | fixed | e9c9bd36728bed8cfda3e868ea6d9cbd699951c0 | 1 |  |  | The handoff directory must be private, new and outside the checkout, but no planned test checks any of the three. The skill uses a fixed name for each round, so a second try at the same head can meet the old directory with its old reports, and the checker accepts such a report. |
| R-5 | 1 | 1 | should-fix | in-change | unmet-requirement | ["path","plugins/sb-agent-skills/skills/second-opinion/scripts/second_reader.py",443] | fixed | e9c9bd36728bed8cfda3e868ea6d9cbd699951c0 | 1 |  |  | ped-5: Task 2.2 tests a Git failure, but not the other ways in which a snapshot fails. worktree_state reads each untracked file with no guard, so an unreadable file raises PermissionError and not ReaderError. The stored first snapshot can also be missing or malformed at the comparison.; ped-7: The comparison does not see an edit inside an untracked nested repository or worktree, because Git reports the directory as one entry and its hash is empty. An edit inside a submodule that was already dirty is also not seen. Not covered lists neither case. |
| R-6 | 1 | 1 | should-fix | in-change | false-test | ["artifact",["tasks.md","3. Run and validate the review"],"Add eval coverage for role selection, a queued verify batch, a missing role and one failed repair"] | fixed | e9c9bd36728bed8cfda3e868ea6d9cbd699951c0 | 1 |  |  | Task 3.2 is the only proof of the slot queue and of the Codex role selection, but its verification reads SKILL.md only. The planned eval cases run through the Claude Code eval command, so they cannot start a Codex role, and the run on an isolated install leaves no record. The task can pass with the Codex flow broken. |
| R-7 | 1 | 1 | should-fix | deviates-design | unmet-requirement | ["artifact",["design.md","D4: Detect changes in the checkout"],"Expose the existing second reader's `worktree_state` and `worktree_changes` through a plugin-relative import"] | fixed | e9c9bd36728bed8cfda3e868ea6d9cbd699951c0 | 1 |  |  | D4 reuses the second reader's checkout comparison and does not name the hardened one in suite_review.py, which openspec-review already loads. The chosen one lets a diff driver or textconv filter shape the hashed diff. |
| R-8 | 1 | 1 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D2: Resolve the roles and test the directory before dispatch"],"Compare only those roles with their installed counterparts in the personal agents directory."] | fixed | e9c9bd36728bed8cfda3e868ea6d9cbd699951c0 | 1 |  |  | pfi-2: The preflight must locate the personal agents directory, but D2 does not name the Codex home rule that second_reader.py already has, which honors CODEX_HOME.; ped-8: Codex picks a role by its name field and not by its file name. If a second file in the personal agents directory holds the same name, the preflight can pass on the current file while Codex starts the other one. Not covered lists only project overrides and a central role service. |
| R-9 | 1 | 1 | suggestion | in-change |  | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py",306] | fixed | e9c9bd36728bed8cfda3e868ea6d9cbd699951c0 | 1 |  |  | If a verify batch first writes osr-verify.json and then repairs it with the right numbered file, the unnumbered file stays in the directory. The merge then refuses the complete set of valid reports. The design covers only the batch that never supplies its numbered report. |
| R-10 | 1 | 1 | suggestion | in-change |  | ["path","plugins/sb-agent-skills/skills/second-opinion/scripts/second_reader.py",162] | fixed | e9c9bd36728bed8cfda3e868ea6d9cbd699951c0 | 1 |  |  | The design does not say which directory the preflight reads when CODEX_HOME is set. The second reader honours that variable, and the README names the default directory only. A preflight on the fixed default can stop a good setup or accept a stale role. |
