# Proposal

## Why

In a repository that uses this plugin, agents write three kinds of test that prove nothing about the product. The first is a test of a test. The second is a test of a thing that the repository does not own. The third is a test that a static document holds some text.

The plugin does not stop them, and in part it asks for them. The texts that reach an agent while it writes specs, tasks and code say nothing about the scope of a test. The plan review asks for a requirement for each item of the proposal, and for a test for each scenario. The implementation review grades a scenario with no test as `PARTIAL`. So a change that edits a document can pass only with a test that reads the document. That test stays in the repository, and it fails each time a person rewords the document.

The review has one category for such tests, `not-our-code`. It is a `should-fix`, it does not cover document text, and it has an exception.

This repository uses the plugin too, and it shows the result. Of about 1190 tests, about 50 assert that a prose file holds a phrase. No script reads those files.

## What Changes

- A change to the text of a document gets a read check, and no test. A read check is a line of a task: `Verify by a read of`, the path of the document, and the statement that the document must make. `spec_check.py` accepts a read check as the verification of a task.
- `osr-verify` reads the document of each read check once, in the implementation review. If the document does not make the statement, it reports the new category `unstated-document`, a `blocker`. The check is a judgement of meaning, not a search for a phrase.
- `osr-plan-approach` maps an item of the proposal that only changes a document to the tasks that hold its read checks. Such an item no longer needs a requirement.
- The `sb additions` of the schema `spec-driven-reviewed` carry the rule to the agent that writes each artifact. The `proposal` and `specs` additions say that a requirement states a behavior of the product, and never what a document says. The `tasks` and `design` additions say which tests are out of scope, and the `tasks` addition gives the form of a read check. The `apply` addition says both to the agent that writes the code. A repository gets these texts with the schema, with no edit of its `openspec/config.yaml`.
- The house rule `Tests test our code` names the three kinds.
- `osr-plan-edges` reports a plan that asks for an out-of-scope test, with the new category `out-of-scope-test`. The category covers three things. One is a scenario that only a read of a document can decide. One is a planned test of a fixture or a helper. One is a planned test of a tool that the repository does not own. Its findings no longer ask for a test of such a scenario.
- `osr-verify` is the one reviewer that fails a test that landed. Its category `not-our-code` also covers a test of document text, and it becomes a `blocker`. **BREAKING**: the exception for a test that pins outside behavior goes away.
- `review_lint.py` adds two nominations, `test-of-test` and `doc-text-test`, beside `third-party-behaviour`. They change no exit status. They cover a branch that has no OpenSpec change, for tests in Python, Go, Rust, JavaScript, TypeScript and bats.
- Eval cases cover the new judgement of `osr-verify`, of `osr-plan-edges` and of `osr-plan-approach`. For each new category, one case holds a thing that the agent must raise, and one holds a thing that it must not raise.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `spec-contract`: the read check as a verification of a task.
- `openspec-review`: the read of each read check and the wider `not-our-code` category in the implementation phase. In the plan phase, the `out-of-scope-test` category and the intent entry of a document item.
- `review-lint`: two new nominations.

The schema texts and the house rule get no requirement. They are document items of this change, and the tasks that write them hold read checks.

## Out of scope

- This repository's own tests, main specs and `openspec/config.yaml`. They break the new rule in places, and a later change moves them.
- A deterministic gate in `review_lint.py` for any of the three kinds. A pattern cannot tell a test of document text from a test of a file that the product reads. So the three checks stay nominations.
- A check in `review-scope`, `review-impact` or `osr-plan-fit`.
- A read check outside an OpenSpec change. A branch with no change has no `tasks.md`, so the suite review checks no document statement.
- A table in `review.md` of each read check that holds. `osr-verify` reports only a read check that fails.
- A lasting check of a document. After the change is archived, nothing reads the document again.
- A new entry that `openspec-review-setup` writes into `openspec/config.yaml`. The schema carries the rule.
- A record of what a repository owns. A reviewer infers it from the code and from the dependency files.
- A rule for an agent that writes code with no OpenSpec change and no suite skill. Nothing of the plugin reaches that agent before it writes. The lint and the suite review catch its tests afterward.

## Dependencies

No change must merge first. No external action is needed. After the merge, each machine installs the schema again with `openspec_review_setup.py install-schema`, as after each change to the schema.

## Impact

- Changed schema: `plugins/sb-agent-skills/schemas/spec-driven-reviewed/schema.yaml`. The `proposal` instruction gets its first `sb additions:` line. The other four change below that line only.
- Changed scripts: `spec_check.py`, `handoff_check.py`, `review_merge.py` and `review_handoff_schema.json` of the skill `openspec-review`, and `review_lint.py` of the skill `review-lint`.
- Changed skill texts: `plugins/sb-agent-skills/skills/house-rules/SKILL.md` and `skills/review-lint/SKILL.md`.
- Changed agent sources: `agents/bodies/osr-plan-approach.md`, `agents/bodies/osr-plan-edges.md` and `agents/bodies/osr-verify.md`, then `mise run render`.
- Eval cases: `evals/osr-verify-pinned-outside-behavior` changes its expected result. `evals/osr-verify-test-of-fake` and `evals/osr-verify-test-of-library` expect a `blocker` in place of a `should-fix`. New cases join the `osr-verify-` group. The first cases of `osr-plan-edges` and of `osr-plan-approach` need entries in `DEPENDS` of `scripts/eval_cases.py`.
- Tests: `tests/test_spec_check.py`, `tests/test_openspec_review.py` and `tests/test_review_lint.py`.
- A change in flight: a task with a read check fails the `spec_check.py` of an older plugin. Update the plugin before you write one.
