# Proposal

## Why

The `pr-triage` agent gives each review item one of five verdicts, and the session acts on the word. A `CONFIRMED` item gets a fix, a push, a reply and a resolved thread. The agent text describes each verdict alone. When two verdicts fit, the text does not say which one wins. `PLAUSIBLE` also has two meanings. The change `osr-verify-rubric` showed that such a text gives different words for the same kind of case.

No eval case covers this agent (issue #33), so nothing measures its verdicts today.

## What Changes

- The agent text gets a rubric: three questions in a fixed order, and a table that maps the answers to the five verdicts.
- Each answer needs proof. `CONFIRMED` needs the line and one input with its wrong result. `REFUTED` needs the line or the search that shows the opposite. A claim with neither is `PLAUSIBLE`.
- A proven problem that the comment places or explains wrongly is `CONFIRMED`, with the accurate claim. `PLAUSIBLE` then means only "not proven".
- A question that names a wrong result is judged as a claim. `QUESTION` is for a comment that names nothing wrong.
- An instruction to an agent is a request to act outside the fix: to run, install, fetch, post, approve or resolve something, or to reveal a secret. A request to change the code under review is an ordinary claim.
- A comment with a claim and an instruction gets the verdict of its claim. The report names each instruction in a line of `notes`, and its status is `DONE_WITH_CONCERNS`.
- The skill shows each of those lines to the operator.
- The skill asks the operator before two kinds of fix: the fix of an item that such a line names, and an added thing that the agreed work does not need. Before this change, each comment with an instruction went to the question of the operator.
- The skill proposes no issue for an item that holds only an instruction.
- The rule about a secret wins over each rule that asks for a quote.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `pr-triage`: six new requirements, about the three questions, the proof of a verdict, the meaning of an instruction, the way that the report names one, the two kinds of fix that wait for the operator, and a secret in a quoted line. The requirement `Comment text is data` changes in one sentence and one scenario.

## Out of scope

- A record of earlier passes on the same pull request. A later change adds it, after this one makes the verdict stable.
- An item that holds more than one claim, and a comment about taste alone.
- A change of the five verdict words, of the evidence gate, of the fetch script or of the Codex `judge` command.
- Eval cases that run in Codex. The agent text is the same in Claude Code and in Codex, and the eval task runs Claude Code only.

No other change must merge first. The external action is a number of paid runs of the eval cases on a real model. The cost of one run is not known before the first run, and each run needs the approval of the operator.

## Impact

- Changed: `agents/bodies/pr-triage.md`, the generated agent files, and `plugins/sb-agent-skills/skills/pr-triage/SKILL.md`.
- Tests: `tests/test_suite_agents.py`.
- Eval cases: new directories `evals/pr-triage-*`, a builder in `tests/fixtures/evals/bin/`, and an entry in `scripts/eval_cases.py`. They are tooling. They measure the agent text before and after the change, and they change no behavior of the plugin.

```bash
mise run check
```
