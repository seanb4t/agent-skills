---
name: openspec-review-prompt-names
mode: short
status: adopted
recall: done
---
# Exploration

## Problem

Question: How does the session learn, during a review, that the hand-back gate cannot test the envelope of a review agent because the prompt file of the agent has another name?

Why: The gate reads the phase, the change root and the head from `prompts/<agent>.txt`. If that file has another name, the gate accepts the report untested and writes one line to a log that nobody reads during a review. In December 2026, two plan reviews wrote such names, and the gate left all six reports untested (issue 87).

If nothing is done: A faulty envelope is no longer sent back to its agent at hand-back. The session finds the fault only after the agent ended, and must start the agent again.

- K1: The agent cannot write its prompt file, so a refusal that only the agent sees is not enough.
- K2: A test fails before the fix.

## Facts

| id | fact | source |
|---|---|---|
| F1 | The spec says that the gate lets a hand-back through, and writes one log line, if the prompt file is absent or lacks a `phase:`, `change root:` or `head:` line | `openspec/specs/openspec-review/spec.md`, requirement "The gate passes a lens it cannot test" |
| F2 | The session runs `review_merge.py prior` after it wrote the prompt files and before it starts an agent | `plugins/sb-agent-skills/skills/openspec-review/SKILL.md`, step 2 |
| F3 | The prior step adds its lines to each `prompts/*.txt`, whatever the name, and refuses only for an absent `osr-verify.txt` | `prior()` in `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py` |
| F4 | The prior step knows which agents the round starts, and whether the spec check stops them | `round_agents()` and `prior()` in `review_merge.py` |
| F5 | The plan merge refuses when the prior step did not run, because `spec-check.txt` is absent | `spec_check_lines()` in `review_merge.py` |
| F6 | The gate denies a hand-back at most one time for each agent run | `send_back_once()` in `plugins/sb-agent-skills/skills/evidence-contract/scripts/evidence_gate.py` |

## Assumptions

| id | assumption | if false | status | evidence | memory |
|---|---|---|---|---|---|
| A1 | The session sees a refusal of the prior step before it starts an agent | The fault stays silent | tested | F2. The command exits 2 and prints the reason on the standard error, as each other refusal of `review_merge.py` | none: no choice that is hard to undo depends on it |

## Choices

| id | question | answer | decided | hard | notice | shown |
|---|---|---|---|---|---|---|
| C1 | Which part reports the wrong name? | The prior step. It exits 2 and names the absent file when the round starts an agent that has no prompt file. The session gets the message before an agent runs, and it can correct the name | agent | no | no | no |
| C2 | Does the gate deny the hand-back as well? | No. The agent cannot correct the fault (K1), and the denial uses the one send-back of the run (F6) | agent | no | no | no |
| C3 | Does a command write the prompt files? | No. It also removes the fault, but it moves the whole prompt format into the script and changes more requirements. C1 does not block it later | agent | no | no | no |
| C4 | Does the prior step look inside the file? | Yes, for a value on the `phase:`, `change root:` and `head:` lines, because the gate leaves an envelope untested without them too (F1) | agent | no | no | no |
| C5 | Does a round that starts no agent need prompt files? | No. The gate reads no envelope in that round | agent | no | no | no |

## Triggers

| trigger | answer | reason |
|---|---|---|
| stores | no | The names and the lines of the prompt files stay as they are |
| adds | no | The prior step already refuses for an absent `osr-verify.txt` (F3), and the change extends that refusal |
| hard | no | A revert of one commit removes the refusal, and no stored data changes |
| visible | no | The session corrects the file name and runs the step again. The operator decides nothing |
| breaks | no | Each handoff that follows step 2 of the skill passes as before |

## Not yet specified

None.
