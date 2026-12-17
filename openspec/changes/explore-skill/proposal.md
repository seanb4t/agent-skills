# Proposal

## Why

A plan can pass each review and still build the wrong thing, because the plan review compares a plan with what was asked. It does not ask whether the ask rests on a wrong assumption. The sessions of another project of the operator show the cost. A name went into an append-only log as the identity of its rows, and each option that the agent offered later took that name as permanent. The fix needed a new file format, a migration and a backup feature. In the same project, 26 of 64 planning runs looked up nothing outside the repository, although a rule of that project asks for reuse.

OpenSpec has an explore step, but it is a free conversation. It leaves no record that a later step can read, and nothing notices when it did not happen.

## What Changes

- A new skill, `sb-agent-skills:explore`, runs the conversation before a proposal. It settles the reason first, finds facts itself, and asks the operator only for decisions, in small rounds with a recommendation.
- A record, `explore.md`, holds what the exploration found: the choices and who made them, the assumptions, the stored names, the search for existing solutions, the risks, the objections and what is still open. A session can stop and a later one can go on from the record.
- A script checks the record. It refuses a record that is not ready, for example one with a choice that the operator never saw, or one where each option rests on the same open assumption.
- The search for existing solutions is a real search. The record names the queries and the opened sources, and it says `not-searched` when no search ran.
- The session attacks its own record before the record is ready. The record holds a fixed list of checks, and the script refuses a record with a check that nobody answered.
- For a close choice that is costly to undo, two read-only agents debate in a fresh context, each with one goal and one output form. One argues a side of the debate, and one scores the debate.
- A script writes the brief of each agent, checks each output, and computes the ruling of a debate from the scores.
- The optional judge orders the disputed claims of a debate, so that the weakest evidence is checked first. It can never remove a claim.
- The skill reads earlier decisions and assumptions from engram, and proposes the new ones for engram, so that a change months later meets them again.
- **BREAKING**: `spec_check.py` refuses a change with no `explore.md`. The file is an adopted record, or a short note that the exploration was skipped and why.
- The schema `spec-driven-reviewed` gets a first artifact, `explore`, and `proposal` requires it. OpenSpec then shows the proposal as blocked until `explore.md` exists, and the propose command of OpenSpec meets the `explore` instruction first. That instruction runs the short form of the skill when a change has no record.
- The short form is light. It holds the problem, the choices, the assumptions and five yes-or-no questions about risk. Only a yes adds sections, and the short form starts no agent.
- `openspec-review-setup` adds two lifecycle actions of OpenSpec to a repository. The first runs the exploration before a change is created, and the second puts the record into the new change.
- When the OpenSpec setup of a repository is out of date, the session asks the operator at its start, with the question tool, whether to update it. A no is recorded, and that session does not ask again.
- A repository can add its own explore rules under `rules.explore` of `openspec/config.yaml`, for example a question that each exploration of that product must answer. This repository adds its rules.
- The `clarify` instruction tells the author to read the record first.
- `openspec-review-setup` adds one line about the skill to the `context` of a repository, because the explore command of OpenSpec reads that field and has no guidance field of its own.

## Capabilities

### New Capabilities

- `explore-record`: the record of an exploration, where it lives, when it is ready, and how a change adopts it.
- `explore-agents`: the briefs, the output forms and the debate of the agents that challenge an exploration.

### Modified Capabilities

- `openspec-review`: the lifecycle of a change starts with the exploration.
- `openspec-review-setup`: the setup adds the lifecycle actions and updates the files of OpenSpec, and the session asks about a setup that is out of date.
- `spec-contract`: the schema has an `explore` artifact before the proposal, and the plan check reads `explore.md`.

## Out of scope

- A change to the files that `openspec update` writes, such as the `openspec-explore` skill. They belong to OpenSpec.
- Codex. The skill text starts scripts, and Codex does not replace the script paths in a skill text (#8). `openspec-review` has the same limit. A request for a second model stays with `second-opinion`.
- The adoption of third-party code. The skill gives a verdict, and `fable-security-review` still comes before an install.
- A search index of its own. The skill uses the search tools that the session has.
- A second, lighter schema. The archive gate covers changes on `spec-driven-reviewed` only, so a change on another schema has no gate.
- A question that forces an answer. A hook cannot open the question itself, so it tells the session to ask.
- A score of how clear the problem is. An agent that grades its own understanding breaks the evidence contract.

No other change must merge first. `openspec-review-narrow-round`, `openspec-review-intent-refresh` and `openspec-review-replaced-retry` change other scripts of the review, so a merge conflict in `SKILL.md` of `openspec-review` is possible and small.

The external actions are paid runs of the eval cases, calls to the judge of the site for one measurement, and one run of `openspec_review_setup.py install-schema` on each machine after the merge. Each paid run needs the approval of the operator.

## Impact

- New: `plugins/sb-agent-skills/skills/explore/` with its text and two scripts, the template `explore.md` of the schema, and two entries in `agents/agents.yaml` with their bodies and generated files.
- Changed: `spec_check.py`, `schema.yaml` of `spec-driven-reviewed`, `openspec_review_setup.py`, the texts of `openspec-review` and `openspec-review-setup`, `README.md` and `openspec/config.yaml`.
- Tests: the new files `tests/test_explore_record.py` and `tests/test_explore_agents.py`, and changes to `tests/test_spec_check.py`, `tests/test_suite_agents.py` and `tests/test_openspec_review.py`.
- Eval cases: new directories `evals/explore-*`, a builder in `tests/fixtures/evals/bin/`, and an entry in `scripts/eval_cases.py`.
- The lifecycle actions need the files of OpenSpec 2.3.0 or later in a repository. With older files, only the schema and the plan check ask for the record.
- A change in flight that has no `explore.md` fails its next plan round, and `openspec status` shows `explore` as open. Its apply and its archive still work. A change whose plan review is done does not run the plan check again.
