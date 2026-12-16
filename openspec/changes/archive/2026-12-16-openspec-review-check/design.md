# Design

## Context

See `proposal.md`, *Why*, for the motivation. Three facts of the code shape the approach.

- `review_reason` of `openspec_review_gate.py` holds each rule of a record: the phase, the verdict, the lens map, the findings rows, the computed verdict and the stale test. It is a plain function of a repository root and a change name. Only `decide` and `main` of that file read the hook event.
- The stale test compares content. A file's reviewed content is its row in `## Reviewed files`, else its content at the recorded head. Only the implementation merge writes that table.
- `exempt_paths` of `openspec_review_lib.py` exempts the change's own `proposal.md` and `design.md` in the implementation phase. The gate asks whether the code is the code that was reviewed, so that rule fits the gate.

## Goals / Non-Goals

**Goals:**

- One command that a CI job or a person runs for one change, with an exit code and one line.
- One copy of the record rules, used by the gate and by the command.
- A plan record that stays current after a rebase or a squash with no edit.

**Non-Goals:**

- A change to a decision of the archive gate.
- A workflow file, a hook or a Codex form of the gate.

## Decisions

### D1: The gate function takes a parameter, and the command imports it

`review_reason`, `stale_reason` and `content_changes` of `openspec_review_gate.py` get the parameter `check`, with the default `False`. With the default, each function does what it does today. The new script imports `review_reason` and calls it with `check=True`.

The alternative was to move the three functions into `openspec_review_lib.py`. The library has no function that returns a reason for a caller, and the move touches each test of the gate. A second alternative was a copy of the rules in the new script. Two copies drift, and the gate and the command then disagree about one record.

The import of the gate module runs no hook code. The module loads `rg_hooklib.py` only inside the functions that read a command.

### D2: With `check`, four rules differ

- The phase. The record can name each phase of `phases` in `review_handoff_schema.json`. The gate accepts only `implementation`.
- The lens map. The map must hold each lens of the phase that the record names. A plan lens can be `not-applicable`, because a small change skips the plan pass and the merge then writes that word. For an implementation record, the rule of the gate holds with no change.
- The covered files. They are the files under the change root at the current commit and at the recorded head. The rows of `## Reviewed files` under the change root count too. No exempt path applies. The `review.md` of the change does not count, and `tasks.md` compares with its marks cleared.
- The delta specs on disk. The gate denies an edit of a delta spec that is not committed, because the archive merges the files on disk. The command reads commits only, so this rule does not run.

The reason text of a missing record and of a stale record names the change and the phase to run. For a missing record, the phase is `plan`.

### D3: The command line

```text
openspec_review_check.py <change> [--repo-root <dir>]
```

`--repo-root` is the directory that holds `openspec/`. Without it, the script walks up from the working directory with `find_root`, as the gate does.

The script prints one line on stdout, in the form `openspec review check: <change>: <text>`. It exits 0 for a current record and for a change of another schema. It exits 1 in every other case: a refused record, a name that is no change, a directory with no `openspec/config.yaml`, and each exception. A usage error exits 2, as `argparse` does.

The script uses the standard library only, as the gate does. It needs no lock file.

### D4: The plan merge reads the tree of the head

A new function `change_dir_files` of the library lists the files under the change root at each commit that it gets. The plan merge writes one row for each file at the head, with `content_id`. It needs no merge base, so it needs no `--base`.

The merge writes no table in two cases. In the first, `uncommitted` reports a file of the change that differs from the head. The reviewers then read the working tree, and the head does not hold what they read. In the second, git cannot list the tree of the head. The merge prints one line on stderr in each case and goes on, as the implementation merge does with no base.

With no table, a reader compares with the recorded head. The record is then current only while that commit exists.

### D5: The gate does not read the new table

The gate refuses a plan record before it reads a table. The implementation merge keeps only `## Findings` and `## Coverage matrix` of the plan record, under `## Plan review`. So the table of a plan record never reaches an implementation record.

## Degraded behavior

The command and the plan merge use no engram, no codegraph and no GitHub. Both read git only.

- If git fails inside the command, the command exits 1, and the line holds the error text.
- If git cannot list the files at the head, the plan merge writes no table and prints the cause on stderr. The round is still recorded.

## Risks / Trade-offs

- An older plan record has no table. After a squash, the command refuses it. → The line says which review to run again, and the new round writes the table.
- The parameter `check` adds branches to the gate file. → Each test of the gate runs with no edit, which shows that the default path did not change.
- If a caller tests only for exit 1, it reads exit 2 as a pass. → `SKILL.md` says that each exit code other than 0 is a failure.

## Requirement map

| Requirement | Decision |
|---|---|
| A command reports whether a review record is current | D1, D2, D3 |
| The command covers each file of the change directory | D2 |
| The plan merge records the files of the change | D4, D5 |

## Reuse

- `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_check.py` (new) follows the command line of `plugins/sb-agent-skills/skills/openspec-review/scripts/spec_check.py`: one change, lines on stdout, exit 1 for a failure.
- The record rules are `review_reason` of `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py`.
- The file list and the hashes use `tracked_files`, `content_id` and `change_paths` of `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py`.
- The plan merge writes the table with `reviewed_files_table`, in `render` of `plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py`, as the implementation merge does.
- The tests follow `GateTests` and `RoundsBase` of `tests/test_openspec_review.py`.

## Invariants

I1: The command exits 1 for each exception inside its decision. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_check.py`. Test: `test_a_record_that_does_not_parse_fails` in `tests/test_openspec_review.py`.

I2: No exempt path removes a file of the change directory from the covered files of the command. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py`. Test: `test_an_exempt_path_does_not_hide_a_plan_file` in `tests/test_openspec_review.py`.

I3: With the default of `check`, the gate gives the decision that it gave before this change. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_gate.py`. Test: `test_denied_archive_names_the_condition_and_the_escape` in `tests/test_openspec_review.py`.

## Not covered

- A record that an author writes by hand. The command reads the file. It cannot tell that review agents ran.
- An edit in the working tree that is not committed. The command compares commits.
- The implementation files outside the change root. The archive gate covers them.
- A pull request that changes the schema of a change. The command reads the schema at the current commit only.
- A symbolic link or a submodule under the change root. The command compares the blob that git holds for the path.
