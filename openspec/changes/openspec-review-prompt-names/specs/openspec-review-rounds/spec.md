# Spec Delta

## ADDED Requirements

### Requirement: A round starts no agent without its prompt file
IF a round starts agents, and one of them has no `prompts/<agent>.txt` in the handoff or that file has no value for its `phase:`, `change root:` or `head:` line, THEN the prior step SHALL exit 2 and leave no `prior.json`. The message SHALL name each such file, each absent line, and the `.txt` files of `prompts/` that belong to no agent of the round.

#### Scenario: A prompt file has another name
- **WHEN** a round starts the three plan agents, and `prompts/` holds `approach.txt`, `osr-plan-fit.txt` and `osr-plan-edges.txt`
- **THEN** the prior step exits 2, its message names `osr-plan-approach.txt` as absent and `approach.txt` as found, and the handoff holds no `prior.json`

#### Scenario: A prompt file lacks a line that the gate reads
- **WHEN** a round starts the three plan agents, and `osr-plan-fit.txt` has no `head:` line or an empty one
- **THEN** the prior step exits 2, and its message names `osr-plan-fit.txt` and `head`

#### Scenario: The verify prompt lacks a line that the gate reads
- **WHEN** a round starts `osr-verify`, and `osr-verify.txt` has no `change root:` line
- **THEN** the prior step exits 2, and its message names `change root`

#### Scenario: The verify prompt has another name
- **WHEN** a round starts `osr-verify`, and `prompts/` holds only `verify.txt`
- **THEN** the prior step exits 2, and its message names `osr-verify.txt` as absent and `verify.txt` as found

#### Scenario: A batched verify prompt lacks a line
- **WHEN** an earlier run of the prior step wrote two batch prompts, `osr-verify.base` has no `head:` line, and the prior step runs again
- **THEN** it exits 2, and its message names `osr-verify.base` and `head`

#### Scenario: The session corrects the name
- **WHEN** the prior step refused for `approach.txt`, and the session renames it to `osr-plan-approach.txt` and runs the prior step again
- **THEN** the command exits 0 and writes `prior.json`

#### Scenario: The round starts no agent
- **WHEN** `prompts/` holds no file, and the round is a plan check or its spec check fails
- **THEN** the prior step exits 0 and writes `prior.json`
