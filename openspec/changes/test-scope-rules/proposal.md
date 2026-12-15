# Proposal

## Why

In a repository that uses this plugin, agents write three kinds of test that prove nothing about the product. The first is a test of a test. The second is a test of a thing that the repository does not own. The third is a test that a static document holds some text.

The plugin does not stop them, and in part it asks for them. The texts that reach an agent while it writes specs, tasks and code say nothing about the scope of a test. The plan review asks for a test for each scenario. The implementation review grades a scenario with no test as `PARTIAL`. So a requirement that a document says something can pass only with a test that reads the document. The review has one category for such tests, `not-our-code`. It is a `should-fix`, it does not cover document text, and it has an exception.

This repository uses the plugin too, and it shows the result. Of about 1190 tests, about 50 assert that a prose file holds a phrase. No script reads those files.

## What Changes

- The `sb additions` of the schema `spec-driven-reviewed` carry the rule to the agent that writes each artifact. The `specs` addition says that a requirement states a behavior of the product, and never what a document says. The `tasks` and `design` additions say which tests are out of scope. The `apply` addition says it to the agent that writes the code. A repository gets these texts with the schema, with no edit of its `openspec/config.yaml`.
- A change to a document is a task with `Covers: none`. Its verification is a command, as for each task today, and no test.
- The house rule `Tests test our code` names the three kinds. The review texts cite it.
- `osr-plan-edges` reports a plan that asks for an out-of-scope test, with the new category `out-of-scope-test`. The category covers three things. One is a scenario that only a read of a document can decide. One is a planned test of a fixture or a helper. One is a planned test of a tool that the repository does not own. Its findings no longer ask for a test of such a scenario.
- `osr-verify` is the one reviewer that fails a test that landed. Its category `not-our-code` also covers a test of document text, and it becomes a `blocker`. **BREAKING**: the exception for a test that pins outside behavior goes away.
- `review_lint.py` adds two nominations, `test-of-test` and `doc-text-test`, beside `third-party-behaviour`. They change no exit status. They cover a branch that has no OpenSpec change, in each language that the script already reads.
- Eval cases cover the new judgement of `osr-verify` and of `osr-plan-edges`. One case holds a test of document text, which the agent must raise. One case holds a test of a file that the product reads at run time, which the agent must not raise.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `openspec-review`: the `out-of-scope-test` category of the plan phase, and the wider `not-our-code` category of the implementation phase.
- `review-lint`: two new nominations.

The schema texts and the house rule get no requirement. A requirement that a text holds a sentence is the kind of requirement that this change ends.

## Out of scope

- This repository's own tests, main specs and `openspec/config.yaml`. They break the new rule in places, and a later change moves them.
- A deterministic gate in `review_lint.py` for any of the three kinds. A pattern cannot tell a test of document text from a test of a file that the product reads. So the three checks stay nominations.
- A check in `review-scope`, `review-impact`, `osr-plan-approach` or `osr-plan-fit`.
- A new entry that `openspec-review-setup` writes into `openspec/config.yaml`. The schema carries the rule.
- A record of what a repository owns. A reviewer infers it from the code and from the dependency files.
- A rule for an agent that writes code with no OpenSpec change and no suite skill. Nothing of the plugin reaches that agent before it writes. The lint and the suite review catch its tests afterward.
- A new kind of proof in the coverage matrix, such as a row that a read decides.

## Dependencies

No change must merge first. No external action is needed. After the merge, each machine installs the schema again with `openspec_review_setup.py install-schema`, as after each change to the schema.

## Impact

- Changed schema: `plugins/sb-agent-skills/schemas/spec-driven-reviewed/schema.yaml`, below each `sb additions:` line only.
- Changed skill texts: `plugins/sb-agent-skills/skills/house-rules/SKILL.md` and `skills/review-lint/SKILL.md`.
- Changed agent sources: `agents/bodies/osr-plan-edges.md` and `agents/bodies/osr-verify.md`, then `mise run render`.
- Changed script: `skills/review-lint/scripts/review_lint.py`.
- Eval cases: `evals/osr-verify-pinned-outside-behavior` changes its expected result. `evals/osr-verify-test-of-fake` and `evals/osr-verify-test-of-library` expect a `blocker` in place of a `should-fix`. New cases join the `osr-verify-` group. The first cases of `osr-plan-edges` need an entry in `DEPENDS` of `scripts/eval_cases.py`.
- Tests: `tests/test_review_lint.py`.
