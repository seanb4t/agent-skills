# Tasks

## 1. The gate in Codex

- [ ] 1.1 In `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py`, let `--harness` take `codex`, and add the sentence for Codex in `main()`, as D2 and D3 say. In `tests/test_openspec_review.py`, give `run_gate()` a parameter for the value of `--harness`, and add one test for each of these scenarios: The same decision in Codex, An answer that both read, A missing review in Codex, A missing review in Claude Code, A reason with no review command. Make sure that the tests of the sentence fail before the change to `main()`, and that each test passes after it. Verify with `mise run test tests/test_openspec_review.py`. Covers: The archive gate runs from the plugin hooks and allows outside its scope; The gate says in Codex where the review runs

## 2. The Codex hook group

- [ ] 2.1 Add the `PreToolUse` group to `plugins/sb-agent-skills/hooks/codex.json`, as D1 says. In `tests/test_hooks.py`, add the group to `EXPECTED`, and add tests that the matcher matches `Bash` and not `BashOutput`, that the command of `rg-guard` is the same text in both hook files, and that `rg-guard` comes before the gate in both. Make sure that the new tests fail before the change to `codex.json`, and that each test of the file passes after it. Verify with `mise run test tests/test_hooks.py`. Covers: The archive gate runs from the plugin hooks and allows outside its scope; The rg guard runs before each shell command in Claude Code and in Codex
- [ ] 2.2 In `tests/test_grepping_rg_guard.py`, add one test for each of these scenarios: A denied call, An advice, A command with nothing to say. `rg-guard` does not change (D4). Make sure that the test of the keys fails when a line of the test adds a key to the answer that it compares, and remove that line again. Verify with `mise run test tests/test_grepping_rg_guard.py`. Covers: The rg guard runs before each shell command in Claude Code and in Codex

## 3. The skill text

- [ ] 3.1 Change the paragraph about the hooks in `plugins/sb-agent-skills/skills/grepping/SKILL.md`, as D5 says. Make sure that the paragraph names each of the two hooks one time. Verify by a read of `plugins/sb-agent-skills/skills/grepping/SKILL.md`: the reader learns which hook runs in Claude Code and in Codex, which hook runs in Claude Code only, and that Codex runs a hook of a plugin only while the operator trusts it. Covers: none

## 4. Integration

- [ ] 4.1 Make sure that the task `check` of the repository passes. Verify with `mise run check`. Covers: none

## Workflow follow-up

- Run `/sb-agent-skills:openspec-review codex-pretooluse-hooks implementation` before the pull request merges, and treat `changes-requested` as a blocker.
- After the pull request merges, archive the change, and close issue #18. Issue #127 stays open for the review agents.
- After the operator updates the plugin, Codex asks for trust in the hooks of the plugin.
