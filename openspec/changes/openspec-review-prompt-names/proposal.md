# Proposal

## Why

The hand-back gate reads the phase, the change root and the head of a review from `prompts/<agent>.txt` in the handoff directory. If that file has another name, such as `prompts/approach.txt` for `osr-plan-approach`, the gate cannot test the envelope of the agent. It then accepts the report, as its spec says, and writes one line to a log that nobody reads during a review.

In December 2026, two plan reviews wrote such names, and the gate left all six reports untested. The agent cannot write the prompt file itself, so the message must reach the session that starts the agents.

## What Changes

- If a round starts an agent that has no prompt file with the right name, the prior step refuses with exit 2. It names the absent file and the other prompt files that it found.
- The prior step refuses in the same way if the prompt file of an agent has no value for its `phase:`, `change root:` or `head:` line, because the gate needs these three values.
- `SKILL.md` of the `openspec-review` skill says what the session does after this refusal.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `openspec-review-rounds`: one new requirement for the prompt files of a round that starts agents.

## Out of scope

- The gate itself. It still accepts a report that it cannot test. A denial reaches only the agent, which cannot correct the fault.
- A command that writes the prompt files. It moves the whole prompt format into the script, and this change does not block it later.

## Impact

- `review_merge.py` and `SKILL.md` in `plugins/sb-agent-skills/skills/openspec-review/`.
- `tests/test_openspec_review.py`.
- In Codex, the script does the same, but the hooks of the plugin do not run the hand-back gate on a review agent there.
- No change must merge first, and no external action is needed. After the merge, an install of the plugin must be updated before a session gets the new behavior.
