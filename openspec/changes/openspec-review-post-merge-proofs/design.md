# Design

## Context

See `proposal.md`. The merge turns each `PARTIAL` grade into a blocker. The gate compares the content of `tasks.md` with only the checkbox marks cleared. Since #61 the gate can find the landing commit of a change, which is the commit that brings the `head:` line of its record to the default branch.

## Goals / Non-Goals

**Goals:**

- A change with proofs after a squash merge reaches `openspec archive` with no `OPENSPEC_REVIEW_GATE=off`.
- The record shows what proved each requirement, and on which commit.

**Non-Goals:**

- A judgement of the proof by an agent. The exit code is the result.
- A script that runs proof commands. The controller runs them, as it runs the tests.

## Decisions

### D1: A group heading marks proof tasks

A heading `## Post-merge`, with an optional group number, marks each task under it. `tasks_of()` moves to `openspec_review_lib.py` and is the one task reader. It gives each task its group, number, text and source lines. `task_verify_commands()` reads from it. One function there splits `Covers:`, for `spec_check.py`, the merge row test and the proofs table. A mark on each task line was the other choice. A heading is easier to read, and it puts the proofs last.

### D2: A new matrix status carries the pending proof

The matrix row gets the status `post-merge`. The grade stays `MET`, `PARTIAL` or `NOT MET`. A requirement is `MET` when its code holds and each untested scenario has such a row, so the merge adds no blocker for it. The merge checks each such row against `tasks.md`, so the agent cannot mark an untested scenario pending with no proof task. A new grade was the other choice. It changes each reader of the requirements table.

### D3: The record holds one table of proofs

`## Post-merge proofs` in `review.md` holds `task | requirements | reviewed | ran | exit | commit`. The merge writes it from `tasks.md`, and `proof` fills the last three columns. One column tuple and one reader in the library serve the merge, `proof` and the gate, so a `|` in a command stays escaped. The verdict does not read the table, because the verdict describes the review before the merge.

### D4: The proof command records runs, and runs nothing

`proof --runs` reads the same `<exit code> <command>` lines as the merge, but matches them before the secret filter. A run belongs to a task when its command equals the command of that task, with white space joined. The last line of a command wins, and a later call replaces the row. The record holds the command of `tasks.md`, which the repository holds already. A line that matches no task is printed through the filter. One function in the library finds the landing commit of a change and tests that a commit descends from it. `proof` and the gate both call it.

### D5: The gate reads the proof tasks from `tasks.md`

The gate asks for a row for each proof task of `tasks.md` at the current commit. It joins white space as D4 does. A record with a missing row, or with no table, denies.

### D6: The content rule leaves out only the proof command

The hash of `tasks.md` replaces the backticked command after `Verify with` in each proof task with a fixed mark. The number, the text, the `Covers:` line and each other task stay in the hash. A `tasks.md` with no post-merge group hashes as before, so each older record stays current.

## Degraded behavior

The change calls git alone. It reads no engram record and nothing on GitHub. The default branch is the one that `default_branch()` names, which is `origin/HEAD` first. If that ref is behind, `proof` finds no landing commit and refuses. The skill tells the controller to fetch first. Claude Code and Codex use the same scripts.

## Risks / Trade-offs

- [A corrected command can weaken a proof] → The record keeps both commands, and the archive pull request shows them.
- [The exit code is written from a file that the controller makes] → The test runs of the review work the same way.
- [A proof runs against a system that has not taken the change yet] → The skill text and the schema instruction tell the author to write a command that tests for the change itself.

## Requirement map

| Requirement | Decision |
|---|---|
| A post-merge group holds the proof tasks | D1 |
| The verify pass leaves a proof task open | D2 |
| The merge accepts a post-merge row only for its proof task | D2 |
| The merge lists the proofs that the change owes | D3 |
| The proof command records a run after the change lands | D4 |
| The gate asks for each proof | D5 |
| The guidance places the review before the merge | D1 |
| The gate compares reviewed content, not paths | D6 |
| The verify pass checks tasks, decisions and invariants | D1, D2 |

## Reuse

- The task reader is `tasks_of` and the `Covers:` split of `plugins/sb-agent-skills/skills/openspec-review/scripts/spec_check.py`, moved to `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py`.
- The proofs table follows `REVIEWED_COLUMNS` of `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py`, with `table_lines`, `markdown_table` and `replace_section`.
- The proof command uses `read_runs` of `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`.
- The landing commit is `landing_commit`, moved from `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py` to `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py`.
- The hash follows `clear_task_marks` of `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py`.
- The tests follow `GateTests` and `VerifyTests` of `tests/test_openspec_review.py`.

## Invariants

I1: A proof task with no row of exit code 0 on a commit after landing denies the archive. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py`. Test: the gate tests of no proof, a failed proof and a commit outside this history.

I2: Only the command of a proof task is left out of the comparison of `tasks.md`. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py`. Test: the tests of a changed command, a changed `Covers:` line and an ordinary task.

I3: No proof is recorded before the change lands. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`. Test: the tests of `proof` on the branch of the change before and after the merge.

## Not covered

- A proof with no command. The requester chose commands only.
- A hand edit of the proofs table. The record is a file of the repository, and each hand edit of `review.md` can do the same.
- A commit that lands between the proof run and the `proof` call. The record names the commit of the call.
- A later commit that removes the change from the default branch after a proof passed. The content rule of #61 governs that.
- A proof command that contains a backtick or a line break. `Verify with` commands cannot hold them today.
- A repository that ran the setup skill before this change keeps the old guidance line until a person changes it.
