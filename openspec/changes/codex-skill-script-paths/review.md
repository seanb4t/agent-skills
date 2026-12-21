---
verdict: approve-with-notes
phase: implementation
plan: skipped
reviewed_at: 2026-12-21T20:54:55+00:00
head: 218848d2842133117a98e995808055e6620414ae
round: 2
next_id: 2
lenses:
  spec-lint: not-applicable
  plan-approach: not-applicable
  plan-fit: not-applicable
  plan-edges: not-applicable
  verify: ok
  second-opinion: not-applicable
---
# Review

## Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|
| R-1 | verify | blocker | in-change | the requirement 'Shared skills locate scripts in the active plugin' is PARTIAL: The code holds: each shared skill that starts a plugin script gives the Codex path setup, and the suite brief and the lint role agree on the `Lint script:` line. The proof is missing. If the Codex path setup or the `Lint script:` instruction is removed, the tests in the verification runs still pass, because tests/test_hooks.py accepts the old Claude variables and the new names alike. Both scenarios are agent behavior, and no recorded run on a fixture exists. To close it, record a Codex run of the installed review-lint from another repository and a Codex suite review that starts the lint role. If a run needs the merged plugin, make it a numbered task under `## Post-merge` with a `Covers:` line that names this requirement. | review > requirement — "Shared skills locate scripts in the active plugin" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |

## Repeats

None.

## Accepted

| id | severity | disposition | reason | ticket |
|---|---|---|---|---|
| R-1 | blocker | accepted | The operator accepted the two live Codex fixture runs documented in PR #143. Issue #46 tracks the review limit for live proof. |  |

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | plan | check | 9fbf1b6ac9f5286fff36040df3216a35a4cad111 | 28187a7b1202774ab10cec1cdd63e9dd4dec518c04c824f72135594b60a1cd68 | 46c1f78f2f3d | approve | 0 | 0 | 0 | 0 |  |
| 2 | implementation | pass | 218848d2842133117a98e995808055e6620414ae | 7edf51b15cda3df1e5f6e46a82f52dcb3a5ea81eb48f0cfa4c9e7f4abc1d7f74 | 46c1f78f2f3d | changes-requested | 1 | 0 | 0 | 0 |  |

## Judge

judge: 0 questions, 0.000 USD

## Requirements

| requirement | grade | evidence | reason | round |
|---|---|---|---|---|
| Shared skills locate scripts in the active plugin | PARTIAL | plugins/sb-agent-skills/skills/review-lint/SKILL.md:25 — ""$plugin_root/scripts/run-script" "$skill_dir/scripts/review_lint.py" --base "$base" --json"; plugins/sb-agent-skills/skills/review-lint/SKILL.md:16 — "of the `SKILL.md` that Codex loaded as `skill_dir`, and go up two directories"; plugins/sb-agent-skills/skills/suite-review/SKILL.md:114 — "Give the lint role `Lint script: <absolute path>` in its brief. Use the"; agents/bodies/review-lint.md:21 — "In Codex, use the absolute path on the `Lint script:` line of the brief as"; tests/test_hooks.py:324 — "self.assertEqual((result.returncode, result.stdout), (3, f"{project} ['a b', '--quiet'] in\\n"), result.stderr)"; tests/test_hooks.py:134 — "names = re.findall(r'\\$(?:skill_dir\|\\{CLAUDE_SKILL_DIR\\})/scripts/([\\w.-]+\\.py)', text)" | The code holds: each shared skill that starts a plugin script gives the Codex path setup, and the suite brief and the lint role agree on the `Lint script:` line. The proof is missing. If the Codex path setup or the `Lint script:` instruction is removed, the tests in the verification runs still pass, because tests/test_hooks.py accepts the old Claude variables and the new names alike. Both scenarios are agent behavior, and no recorded run on a fixture exists. To close it, record a Codex run of the installed review-lint from another repository and a Codex suite review that starts the lint role. If a run needs the merged plugin, make it a numbered task under `## Post-merge` with a `Covers:` line that names this requirement. | 2 |

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|
| Standalone lint from another repository | tests/test_hooks.py: InterpreterTests::test_the_launcher_starts_no_interpreter_that_the_session_directory_or_a_variable_names | partial | pass | 2 |
| Lint in a suite review |  | missing | not-run | 2 |

### Not run

- Lint in a suite review: No test, eval case or recorded run covers the `Lint script:` line of the brief or its use by the lint role.

## Verification runs

- exit 0: `mise run render` (round 2)
- exit 0: `mise run test tests/test_hooks.py::ScriptTests` (round 2)
- exit 0: `mise run test tests/test_hooks.py::InterpreterTests::test_the_launcher_starts_no_interpreter_that_the_session_directory_or_a_variable_names` (round 2)

## Dropped

None.

## Lens notes

- verify: The three read checks of task 1.1 and the one of task 1.2 hold.
- verify: The follow-up `Run installed review-lint from a separate repository in Codex CLI.` in tasks.md is a plain bullet under `## Workflow follow-up`. It is not a numbered task under a `## Post-merge` heading, so it supports no post-merge row, and no result of it is recorded.
- verify: AGENTS.md line 39 still says that a skill text starts a script through `${CLAUDE_PLUGIN_ROOT}/scripts/run-script`. The shared skills now use `$plugin_root/scripts/run-script`.
- verify: terraform/SKILL.md asks Claude Code to write the resolved paths so that the command matches `allowed-tools`. The examples quote both paths and the patterns do not. Whether Claude Code matches a quoted path to an unquoted pattern was not checked.
- verify: The verification runs do not include tests/test_agent_definitions.py or tests/test_suite_agents.py. By a read, the three copies of the lint role body agree.

## Ledger

| id | first | last | severity | scope | consequence | location | disposition | basis | fixed_after | override | judge | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-1 | 2 | 2 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"Shared skills locate scripts in the active plugin"] | accepted | ticket: none; reason: The operator accepted the two live Codex fixture runs documented in PR #143. Issue #46 tracks the review limit for live proof. |  | operator override |  | the requirement 'Shared skills locate scripts in the active plugin' is PARTIAL: The code holds: each shared skill that starts a plugin script gives the Codex path setup, and the suite brief and the lint role agree on the `Lint script:` line. The proof is missing. If the Codex path setup or the `Lint script:` instruction is removed, the tests in the verification runs still pass, because tests/test_hooks.py accepts the old Claude variables and the new names alike. Both scenarios are agent behavior, and no recorded run on a fixture exists. To close it, record a Codex run of the installed review-lint from another repository and a Codex suite review that starts the lint role. If a run needs the merged plugin, make it a numbered task under `## Post-merge` with a `Covers:` line that names this requirement. |

## Reviewed files

| path | content | patch |
|---|---|---|
| README.md | 03ebc6375798cdf5b070847bc4b01efa728b9386 | sha256:f424b5663d615915223ecce3a3160bf960214b5c2240a817bdd6b58cd5cb836f |
| agents/bodies/review-lint.md | 83406095f50cb1710709a073563f4bf6a528fde5 | sha256:fcbff83ab9f9cfe5fcbb76c18d1125322c3f3b19f7bddc151133a8605320d164 |
| openspec/changes/codex-skill-script-paths/.openspec.yaml | 116c4b3da48e1321beecdb6d67269cdebf6c4d60 |  |
| openspec/changes/codex-skill-script-paths/clarify.md | c3828e2cc57e7e029acc58512bbbd7dafec03399 |  |
| openspec/changes/codex-skill-script-paths/design.md | 3fccb28466cbd7da4b11119868f525481b64aba9 |  |
| openspec/changes/codex-skill-script-paths/explore.md | 5604b7efafae2db08ce4862313593a5999a38305 |  |
| openspec/changes/codex-skill-script-paths/proposal.md | c901ac911d88ea0ea1fb3dca24d07cc690d3e00b |  |
| openspec/changes/codex-skill-script-paths/specs/skill-script-paths/spec.md | 2ac3b7915dba8f4071b943e37ba7bcb6bbaf0d76 |  |
| openspec/changes/codex-skill-script-paths/tasks.md | sha256:ca4ff8c3ed1f17d30a5efb62568deb74860a8fe19c42183cd93e2854b77cb696 |  |
| openspec/review.json | absent |  |
| plugins/sb-agent-skills/agents/review-lint.md | 8c029e34e256e0470d6423e6ec54758adadc6a31 | sha256:fcbff83ab9f9cfe5fcbb76c18d1125322c3f3b19f7bddc151133a8605320d164 |
| plugins/sb-agent-skills/codex-agents/review-lint.toml | 3a84951a5b16e4ee4a9ab70d9ca515acc2c47b04 | sha256:441392e73a5197cb86e18262e9761ad772f7a183efdceb30fd60ef0d8f14cd5b |
| plugins/sb-agent-skills/skills/evidence-contract/SKILL.md | 3f3e6d351cb0cf38c1c47650d950e07815e1e502 | sha256:4f2738e9200dc59ed750826771e44ff206ba568d80b9686916212d2578682665 |
| plugins/sb-agent-skills/skills/openspec-review-setup/SKILL.md | a5db54d255e576baeab9ccbdeb2c28caa7495a8f | sha256:4a85aeded264a5186e56344be6772b46dcbd799837179f3d523f55cd72d4abdc |
| plugins/sb-agent-skills/skills/pr-triage/SKILL.md | d9994afb81a95e1ade6a33e9ab810ea98f68b340 | sha256:0ab4ad5a35c2997060506cc6c0afcfb25068a9ceaede088b377f19c378d3ef31 |
| plugins/sb-agent-skills/skills/pr-watch/SKILL.md | bfbb2add39b62c5b4ae6c7697b448ab168e77113 | sha256:139a9948155c7597214a4297a3bd85f568e7c24e13d74f46569b80c4ed73d287 |
| plugins/sb-agent-skills/skills/review-lint/SKILL.md | 504d0bba355040376718c1aeb0d9428a16ecc29f | sha256:af8ec2d73d7975b00f25c3bfad639818f99c7bf9e486448ab5488f1c08599ddb |
| plugins/sb-agent-skills/skills/second-opinion/SKILL.md | 184d4405c97c71acafc08d7b498148d66db5546c | sha256:d73f5c74729c7be01358b4ab771617298621bc828d55e1ccf85f1c54abc795b8 |
| plugins/sb-agent-skills/skills/suite-review/SKILL.md | 52026d9c8fbc5f620eaed7d49704a5a650ac28eb | sha256:abc2deb6a2df97c4c5ce756263eaf8c95cc87d85051abd2ad2c7d3ac84c1b2d0 |
| plugins/sb-agent-skills/skills/terraform/SKILL.md | 592bcbb583889bfd4845d05d0264999fca30294b | sha256:8fb27154a0fa7d92d8aaac9bea7eb0e10f1d7758a7b7c72cfe756f9f0ed7e2c9 |
| plugins/sb-agent-skills/skills/wrap/SKILL.md | af760eb3c2379bfe40e247b82ebcdf1475c3f37f | sha256:5e67762dabbb50991f95f39c978400bb7f2bf35c76b967b9c210d851a2d72578 |
| tests/test_hooks.py | 2175aa594498b68fd654bb57fab7820a87a5741f | sha256:137cd281b064a806264aabbaf35f6e686542bd8a76c2880d1f7c506fa4bf975d |

## Plan review (2026-12-21)

Verdict approve at head 9fbf1b6ac9f5286fff36040df3216a35a4cad111.

### Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|

### Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|

### Not run

Plan phase: no verification runs.
