# Design

## Context

The session writes the prompt files in step 2 of the `openspec-review` skill, then runs `review_merge.py prior`, then starts the agents. `prior` adds its lines to each `prompts/*.txt`, whatever the name, and refuses only for an absent `osr-verify.txt`. `lens_defects()` of `evidence_gate.py` later reads `prompts/<agent>.txt`.

See `proposal.md` for the fault.

## Goals / Non-Goals

**Goals:**

- The session gets the message before it starts an agent.

**Non-Goals:**

- A change to `evidence_gate.py`.

## Decisions

### D1: The prior step refuses, and the gate does not change

`prior` runs in the session, between the write of the prompt files and the start of the agents. It already knows the agents of the round. So its refusal reaches the one who can correct the name, at a time when nothing is lost.

The first other choice was a denial in the gate, as for a verify batch. The denial reaches only the agent, which cannot write its prompt file. It also uses the one send-back of the run, so a faulty envelope then passes.

The second other choice was a command that writes the prompt files. It removes the choice of a name, but the script then owns each line of the prompt, and the batch files, a rerun and the skill text change with it. The refusal is smaller and reaches the same goal.

### D2: The check reads the three lines that the gate needs

The gate also leaves an envelope untested if the `phase:`, `change root:` or `head:` line is absent or empty. So `prior` asks for a value on each one. It does not compare the values.

For `osr-verify` the check reads the source of the batch files: `osr-verify.txt`, or `osr-verify.base` after an earlier run with batches. `arrange_verify_prompts` writes each batch file again from that source, so a correction in a batch file is lost. The present refusal for an absent verify prompt becomes a part of this check.

### D3: The check runs only when an agent starts

The check runs after the spec check, because a failed spec check starts no agent. The check runs before `prior` writes `prior.json` and `spec-check.txt`. So a plan merge with no second prior step refuses too, as it does today when the prior step did not run.

## Degraded behavior

The check reads only files of the handoff directory. It needs no engram, codegraph or GitHub.

## Requirement map

| Requirement | Decision |
|---|---|
| A round starts no agent without its prompt file | D1, D2, D3 |

## Reuse

- The refusal uses the class `Refusal` and follows the refusal for an absent verify prompt in `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`.
- The agents of the round come from `round_agents` of `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`.
- The tests use `RoundsBase` and its helpers `prompts` and `prior` in `tests/test_openspec_review.py`.

## Invariants

- I1: If the prior step exits 0 for a round that starts agents, the gate finds a prompt file with its three values for each agent. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`. Test: the class `PromptFileTests` in `tests/test_openspec_review.py`.

## Risks / Trade-offs

- [A session starts the agents and does not run the prior step] → A plan merge refuses, because `spec-check.txt` is absent. An implementation merge does not.

## Not covered

- A session that renames or removes a prompt file after the prior step. The gate then accepts the report untested, as today.
- A session that does not run the prior step in the implementation phase. The skill asks for it, and no script stops the agent.
- A value that is wrong, such as the head of another commit. The merge compares the phase, the change and the head of each envelope and refuses.
- The other reasons why the gate cannot test an envelope, such as an unset `UV` or a checker that runs too long. The prior step cannot know them. Step 4 of the skill runs the checker on each envelope again.
