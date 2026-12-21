---
verdict: approve
phase: implementation
plan: skipped
reviewed_at: 2026-12-21T23:02:08+00:00
head: 99290d65d1aa73b158b37ae283a4a386b2364f53
round: 2
next_id: 1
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

## Repeats

None.

## Accepted

None.

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | plan | check | f3ef82aa88cf701d2374046e565717834ddc146d | 1a4eee6f72b3ffe25f43cdbaebc7d302c67d84bd36b8d751b6cc7567593f04b5 | 5687ab7ab6ee | approve | 0 | 0 | 0 | 0 |  |
| 2 | implementation | pass | 99290d65d1aa73b158b37ae283a4a386b2364f53 | f515f8f952c9903f2ee2ee26ae6c4fd796f768458458e097646fe6f04e8aa807 | b658e8c8ea8c | approve | 0 | 0 | 0 | 0 |  |

## Judge

judge: 0 questions, 0.000 USD

## Requirements

| requirement | grade | evidence | reason | round |
|---|---|---|---|---|
| The rg guard runs before each shell command in Claude Code and in Codex | MET | plugins/sb-agent-skills/hooks/codex.json:27 — ""matcher": "^Bash$","; plugins/sb-agent-skills/hooks/codex.json:31 — "--script \\"${CLAUDE_PLUGIN_ROOT}/skills/grepping/hooks/rg-guard\\"""; plugins/sb-agent-skills/hooks/claude.json:47 — "--script \\"${CLAUDE_PLUGIN_ROOT}/skills/grepping/hooks/rg-guard\\"""; plugins/sb-agent-skills/skills/grepping/hooks/rg-guard:93 — ""permissionDecision": "deny","; plugins/sb-agent-skills/skills/grepping/hooks/rg-guard:117 — ""additionalContext": " ".join(dict.fromkeys(warnings)),"; plugins/sb-agent-skills/skills/grepping/hooks/rg-guard:112 — "if not warnings:"; tests/test_hooks.py:39 — "('PreToolUse', '^Bash$', [f'{SKILLS}/grepping/hooks/rg-guard', f'{REVIEW_GATE} --harness codex']),"; tests/test_hooks.py:132 — "self.assertEqual(codex[0], claude[0])"; tests/test_grepping_rg_guard.py:100 — "self.assertEqual(set(output), {"hookEventName"} \| keys)"; tests/test_grepping_rg_guard.py:109 — "self.assertEqual((result.returncode, result.stdout), (0, ""), result.stderr)" |  | 2 |
| The archive gate runs from the plugin hooks and allows outside its scope | MET | plugins/sb-agent-skills/hooks/codex.json:27 — ""matcher": "^Bash$","; plugins/sb-agent-skills/hooks/codex.json:36 — "/skills/openspec-review/scripts/openspec_review_gate.py\\" --harness codex""; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:566 — "parser.add_argument('--harness', choices=('claude', 'codex'), required=True)"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:581 — "reason = decide(command, cwd, dict(os.environ))"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:332 — "if change_schema(root, change) != SCHEMA_NAME:"; tests/test_hooks.py:39 — "('PreToolUse', '^Bash$', [f'{SKILLS}/grepping/hooks/rg-guard', f'{REVIEW_GATE} --harness codex']),"; tests/test_hooks.py:130 — "self.assertNotRegex('BashOutput', matcher)"; tests/test_openspec_review.py:7008 — "self.assertIn('review.md is missing', self.decision('openspec archive alpha', harness='codex'))"; tests/test_openspec_review.py:7012 — "self.assertIsNone(self.decision('openspec archive alpha', harness='codex'))"; tests/test_openspec_review.py:7035 — "self.assertEqual(set(output), {'hookEventName', 'permissionDecision', 'permissionDecisionReason'})"; tests/test_openspec_review.py:8115 — "self.assertIsNone(self.decision('openspec archive alpha', cwd=self.tmp))"; tests/test_openspec_review.py:8124 — "self.assertIsNone(self.decision('openspec archive alpha', OPENSPEC_REVIEW_GATE='off'))" |  | 2 |
| The gate says in Codex where the review runs | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:66 — "CODEX_NOTE = ' The review runs in Claude Code only.'"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py:582 — "if reason and args.harness == 'codex' and REVIEW_COMMAND in reason:"; tests/test_openspec_review.py:7020 — "self.assertIn('/sb-agent-skills:openspec-review', claude)"; tests/test_openspec_review.py:7021 — "self.assertEqual(codex, f'{claude} The review runs in Claude Code only.')"; tests/test_openspec_review.py:7027 — "self.assertEqual(codex, claude)"; tests/test_openspec_review.py:8077 — "self.assertEqual(codex.stdout, lib_broken.stdout, codex.stderr)" |  | 2 |

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|
| The Codex hooks | tests/test_hooks.py: test_the_shell_hooks_of_codex_are_the_shell_hooks_of_claude_code | covered | pass | 2 |
| A denied call | tests/test_grepping_rg_guard.py: test_each_answer_holds_only_the_keys_that_both_read | covered | pass | 2 |
| An advice | tests/test_grepping_rg_guard.py: test_each_answer_holds_only_the_keys_that_both_read | covered | pass | 2 |
| A command with nothing to say | tests/test_grepping_rg_guard.py: test_a_command_with_nothing_to_say_prints_nothing | covered | pass | 2 |
| Other repositories | tests/test_openspec_review.py: test_other_repositories_and_schemas_are_allowed | covered | pass | 2 |
| Escape variable | tests/test_openspec_review.py: test_the_escape_variable_disables_the_gate | covered | pass | 2 |
| The Codex hooks | tests/test_hooks.py: test_each_hook_file_holds_the_expected_commands_and_matchers | covered | pass | 2 |
| The same decision in Codex | tests/test_openspec_review.py: test_the_gate_decides_the_same_in_codex | covered | pass | 2 |
| An answer that both read | tests/test_openspec_review.py: test_a_deny_answer_holds_only_the_keys_that_both_read | covered | pass | 2 |
| A missing review in Codex | tests/test_openspec_review.py: test_a_reason_with_the_review_command_says_in_codex_where_the_review_runs | covered | pass | 2 |
| A missing review in Claude Code | tests/test_openspec_review.py: test_a_reason_with_the_review_command_says_in_codex_where_the_review_runs | covered | pass | 2 |
| A reason with no review command | tests/test_openspec_review.py: test_a_broken_schema_beside_the_gate_denies | covered | pass | 2 |

### Not run

None.

## Verification runs

- exit 0: `mise run check` (round 2)
- exit 0: `mise run test tests/test_grepping_rg_guard.py` (round 2)
- exit 0: `mise run test tests/test_hooks.py` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py` (round 2)
- exit 0: `mise run test tests/test_hooks.py::HookFileTests::test_each_hook_file_holds_the_expected_commands_and_matchers` (round 2)
- exit 0: `mise run test tests/test_hooks.py::HookFileTests::test_the_shell_hooks_of_codex_are_the_shell_hooks_of_claude_code` (round 2)
- exit 0: `mise run test tests/test_grepping_rg_guard.py::RgGuardTest::test_a_command_with_nothing_to_say_prints_nothing` (round 2)
- exit 0: `mise run test tests/test_grepping_rg_guard.py::RgGuardTest::test_each_answer_holds_only_the_keys_that_both_read` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_deny_answer_holds_only_the_keys_that_both_read` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_broken_schema_beside_the_gate_denies` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_the_escape_variable_disables_the_gate` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_other_repositories_and_schemas_are_allowed` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_a_reason_with_the_review_command_says_in_codex_where_the_review_runs` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::GateTests::test_the_gate_decides_the_same_in_codex` (round 2)

## Dropped

None.

## Lens notes

- verify: The read check of task 3.1 holds: lines 26-34 of the grepping SKILL.md name rg-guard for Claude Code and Codex, nudge-rg-failure for Claude Code only, and the trust that Codex needs.
- verify: The new tests of tests/test_hooks.py read the hook files, which are the code this change ships: a removed group, another order or another command makes them fail. InterpreterTests also runs the rg-guard command of the hook files and asserts the denial.
- verify: unlisted-edge: a command with the prefix RG_GUARD_OK=1 gets no answer, also with an rg call that is always wrong or a leading grep. SKILL.md documents this escape and an existing test covers it, but the new grepping spec does not name it.
- verify: unlisted-edge: an ssh command that runs a correct rg call on the remote host gets an advice. An existing test covers it, but the new grepping spec names only the advice for a leading grep-family tool.
- verify: The scenario 'The Codex hooks' is tested by reading hooks/codex.json. I did not count this as not-our-code: the file is shipped wiring of the plugin, and removing or changing the group makes the tests fail. InterpreterTests of tests/test_hooks.py also starts each command of the file, but asserts no gate decision there.
- verify: unlisted-edge: the gate resolves an archive against the `cwd` of the hook event. If a Codex shell call names its own working directory apart from the session's, the hook input that design.md describes (`tool_input` with `command` only) does not carry it, so the gate looks at the session directory. No scenario states a result for it. I did not check this in the Codex source.

## Ledger

| id | first | last | severity | scope | consequence | location | disposition | basis | fixed_after | override | judge | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|

## Reviewed files

| path | content | patch |
|---|---|---|
| openspec/changes/codex-pretooluse-hooks/.openspec.yaml | 6bdcc95c9312e034e8484f9d0c74bce65d97019b |  |
| openspec/changes/codex-pretooluse-hooks/clarify.md | c3828e2cc57e7e029acc58512bbbd7dafec03399 |  |
| openspec/changes/codex-pretooluse-hooks/design.md | d9e46a0b299173a395186bef1da7b4ee12d1fc64 |  |
| openspec/changes/codex-pretooluse-hooks/explore.md | b417af62b4636d2a2b6af6fe27be0f70641552cc |  |
| openspec/changes/codex-pretooluse-hooks/proposal.md | e29198b45cce4649658219cdf83498e7e8bc1f37 |  |
| openspec/changes/codex-pretooluse-hooks/specs/grepping/spec.md | 30459826c0c920a73edd96e54a0b110c630880d4 |  |
| openspec/changes/codex-pretooluse-hooks/specs/openspec-review/spec.md | 64a12d135ebad2b875612e8fad39377c10139875 |  |
| openspec/changes/codex-pretooluse-hooks/tasks.md | sha256:a551ae96bfef5695b597975fcbde4f3fffa738e994580e598297a2e9c963ad3a |  |
| openspec/review.json | absent |  |
| plugins/sb-agent-skills/hooks/codex.json | 7d6820758c72452cc05ab768d0a9b0812c1098d4 | sha256:439e0ddd8375a61b5b11af0ac2da8114e4230ef8f0108e4ae94ade33e10f1eba |
| plugins/sb-agent-skills/skills/grepping/SKILL.md | e0d49dfb0e7c2bd2c56f99e9cdd030879453e867 | sha256:5b33af1665e4fae8aa1d879ba771eba5c008357207c9ac5f6238ae7015abc1ce |
| plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py | 9858f29278b46668b5b5c413195b86109fea84b5 | sha256:293ba2dbb1b6a2c66850b45bfcb5fb3d533557ac64b27b388ab95698585f19e5 |
| tests/test_grepping_rg_guard.py | e7b23eb05e117dd63f7370fdfe237c382a4e6876 | sha256:387d8a3010049d593795ae2594a1ea29c338a07b555259a650de0cae8fead7aa |
| tests/test_hooks.py | 8b68bf62da835a764bcd4128399c7772a5ad1ca7 | sha256:d285670ee8901d8c61e6336508223ea0c24fbeea88a4bbcac53b1fe2a34aa80b |
| tests/test_openspec_review.py | 505f5ebfc0a89c09936874d2a697847cfceb95c5 | sha256:73b09fec498d6cdff53e92596b7a41cd2db595482568d94433cf1b188f6a39a2 |

## Plan review (2026-12-21)

Verdict approve at head f3ef82aa88cf701d2374046e565717834ddc146d.

### Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|

### Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|

### Not run

Plan phase: no verification runs.
