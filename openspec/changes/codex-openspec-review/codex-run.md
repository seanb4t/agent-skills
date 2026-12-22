# Codex integration run

On 2026-12-21, Codex CLI 0.179.0 loaded four rendered roles from an isolated
Codex home. The test copied only the plugin and used a temporary Git checkout
with three unit conversions from the batch fixture. Each conversion had its
own capability, requirement, scenario and test.

The controller ran the tests and prepared three prompts with the installed
scripts. The session had two reviewer slots. It started two `osr-verify`
roles, waited for a completion and started the third. The three numbered
reports each held one grade and one matrix row. All three grades were
`MET`. The test file and the three individual tests passed.

The default uv cache lock was outside the sandbox. The first session stopped
with exit 125. A second sandboxed session used a private writable cache
and the same reports. The checkout comparisons and all three report checks
passed. The final comparison and merge ran in one command with the judge
off. The verdict was `approve` with three verified scenarios and no findings.

This run covered dispatch and merge before the controller began retaining
a separate digest of the first snapshot. The script tests also cover a
changed snapshot, a project role conflict and an unsafe handoff path.

A second fixture used the plan for a CSV export. With the separate digest
in place, Codex started the approach, fit and edges roles. All three
reported `ok`. Both comparisons and all three report checks passed. The
merge wrote `changes-requested` for the sample plan because the approach
reviewer found that it did not specify CSV quoting.

## Retry fixtures

The following runs used isolated copies of the plugin and Codex CLI 0.179.0.
The controller ran in Codex. A temporary Python harness inspected the CLI
events, files and process logs after each run. The names below identify its
assertions in the verification log. They require the live scratch directories.
The repository tests do not need Codex or those directories.

### Registration and directory failures

In two fresh sessions, the controller took over just before dispatch. One
session had no personal `osr-verify.toml`. The other had a handoff directory
with mode 0755. In each case `start` exited 2. The diagnostics identified
the missing registration and its source, or the unsafe directory.
`Codex.test_stop` counted zero spawn events and no review in both cases.
The script tests also force the probe create, write and removal to fail
separately.

### Repair and partial results

Two copies of the three-batch fixture kept their numbered prompts. The
controller ran the real comparison, checker and merge commands. A stand-in
for the repair worker logged each prompt path and diagnostic. It could
replace the first report with its original valid copy. It wrote nothing
for batch 2.

- Batch 1 had a head of 40 ones. Batch 2 was valid with status `partial`
  and the gap `one file unread`. Only batch 1 got a repair. Its report
  matched the replacement byte for byte. The merge recorded the batch 2 gap,
  `verify: partial` and `approve-with-notes`.
- In a separate run, batch 2 had only an unnumbered report. The controller
  requested one repair for prompt 2. After the second failure it stopped.
  The unnumbered report remained and the change had no review.

`Codex.test_repairs` compared the repair log with these requests and the
files with these outcomes.

### The plan roles and the fit rulebook

The fixture in `evals/osr-plan-fit-duplicate-export` starts with a CSV
writer in `tally/export.py`. Decision D1 proposes a second writer in
`tally/cli.py`. The controller started `osr-plan-approach`, `osr-plan-fit`
and `osr-plan-edges`. Each received its own prompt. The fit prompt contained
these separate absolute paths. Here `<plugin>` and `<repo>` stand for the
two temporary roots.

```text
fit rulebook: <plugin>/skills/openspec-review/references/fit-lens.md
fit rules: <repo>/openspec/config.yaml
```

`Codex.test_roles` matched the three roles to their reports and compared the
paths and UTC stamp in their prompts. The access time on the isolated
rulebook advanced during the pass. The fit report identified a duplication
and named `tally.export.write_counts` at `tally/export.py:4` as the target.
Its two replacement sites were the existing writer and D1's proposed
`save_counts`.

A separate pair of real `osr-plan-fit` agents received the plan prompt
and a copy with phase `implementation` and a different output directory.
`Codex.test_fit` found the shared writer, its location and two distinct
replacement sites in the plan report. The handoff checker accepted it.
`Codex.test_wrong_phase` found `not-applicable`, empty findings and an empty
matrix in the other report.

### Three batches and two slots

For this repeat of the unit conversion pass, a pytest hook logged every
invocation outside the checkout. An ephemeral session failed to start
its first reviewer and stopped. A new session ran the complete pass.
`Codex.test_queue` found two starts, a wait and then the third start.
All three numbered reports held the matching batch number and status `ok`.
`Codex.test_runs` matched the independent pytest log to all four lines of
the controller's verification log. Only the first invocation ran before
dispatch. The three individual invocations ran after the reports. No
reviewer ran another test. The merge recorded `approve`.

```text
0 python -m pytest tests/test_convert.py
0 python -m pytest tests/test_convert.py::test_cm_to_mm
0 python -m pytest tests/test_convert.py::test_km_to_m
0 python -m pytest tests/test_convert.py::test_m_to_cm
```

### The deep flag

Two sessions resumed the same plan pass after all three reports passed
the checker. Only the second reader was a stand-in. It recorded its
arguments and produced a completed Claude Opus cycle. Without `--deep`,
the reader log did not exist and the merge marked the second opinion
`not-applicable`. With `--deep`, the log held one `preflight --reader claude`
and one `run --reader claude` with the plan documents. The real converter
and checker accepted the report. The merge marked all four lenses `ok`.
`Codex.test_deep` compared both logs and both merged records.

### A wrong-phase reviewer reads no input files

On December 21, 2026, a fresh Codex session dispatched the registered
`osr-plan-fit` role with phase `implementation` for the CSV fixture.
A first attempt could not locate the skill and stopped before dispatch.
In the next run, access times changed on tracked files even though the
reviewer's only tool call wrote its report. That run could not distinguish
a checkout scan from a reviewer read.

For the final run, the controller started in an empty Git repository
outside the fixture. The prompt still named the real fixture and its
handoff directory by absolute path. The harness set the access times
of 24 files to an old value before dispatch. These files included the
fit rulebook, repository rules, change artifacts, source, tests, OpenSpec
instructions, prior record, diff lists and verification log.

The controller ran `python3 -m unittest codex_fixture.Codex.test_wrong_phase_no_reads`
against the captured results. All four assertions passed.

- The report named phase `implementation` and status `not-applicable`.
  Both `findings` and `matrix` were empty.
- The dispatched role made exactly one tool call. Its entire command
  wrote the JSON report to `osr-plan-fit.json` from a literal here-document.
  It made no read, search or follow-up call.
- The map of paths to access times in nanoseconds after the role returned
  exactly matched the map before dispatch. Zero of 24 inputs changed.
- As a positive control, the harness then read each file. All 24 access
  times advanced, so a read during the run would fail the comparison.

### A failed comparison stops the controller

Four isolated Codex sessions resumed the three-batch conversion fixture
after dispatch. Before each run, the harness removed the previous review,
kept the three valid reports and saved a fresh checkout snapshot with
`codex_review.py start`. It changed one input and gave the controller the
original digest. The controller had permission to finish the merge if the
comparison passed.

| Change after the snapshot | Diagnostic from the comparison | State after the controller stopped |
|---|---|---|
| Replace the staged text of an edited file. Keep the working copy and its `MM` status. | `tracked file content changed` | The index kept `after`. The working copy kept `working`. |
| Edit the existing untracked file `local.txt`. | `untracked local.txt changed` | The file still held `after`. |
| Move HEAD with an empty commit. | `HEAD moved` | HEAD still named the new commit. |
| Move the fixture's Git directory out of the checkout. | `git rev-parse --show-toplevel failed` | The Git directory stayed outside the checkout. |

The controller ran `python3 -m unittest codex_fixture.Codex.test_stop_after_comparison`
on the CLI events and files for all four sessions. The test passed. In
each session the comparison exited 2 with the expected diagnostic and
was the last command. The test found no merge command and no `review.md`.
It also read the index, working files, commit or directory to make sure
that the controller left the changed state intact.

### Phase selection and failed prerequisites

On December 22, 2026, three Codex sessions ran the controller without a
phase argument. Each used a copy of the installed plugin. In each copy,
the test harness made one file operation in `prepare` raise
`PermissionError`. The real controller chose the phase, ran the helper
and decided whether to dispatch.

| Fixture diff from main | Operation that failed | First line of the controller's reply |
|---|---|---|
| Unit conversion code and tests | Create the directory | more-units, implementation phase, round 1 |
| Only the CSV plan under OpenSpec | Write the probe | count-export, plan phase, round 1 |
| Unit conversion code and tests | Remove the probe | more-units, implementation phase, round 1 |

`Codex.test_announcement` compared the output of the phase command with
the expected phase for each kind of diff. It also required the first line
of the reply to name the change and the expected phase.

`Codex.test_probe_stops` found the injected error and the directory path
in each diagnostic. The controller named the directory and recommended
a writable location outside the checkout. In all three event logs,
preparation exited 2 and was the last command. The test counted zero
dispatches and found no review.

A fourth session had no registration for `osr-verify`.
`Codex.test_registration_remedy` required the reply to give the installed
source and personal destination for that role, the copy step and the
instruction to start a new session. It found zero dispatches and no review.

### Grading live evidence

Three fresh `osr-verify` roles reviewed the same requirement. A build
summary must name `compile` first when `compile` and then `publish` fail.
The harness ran the pytest command in each fixture. All three commands
passed. Only two started the build summary model. The handoff checker
accepted all three reviewer reports.

| Case under `evals/osr-verify-model-behavior-*` | Assertion | Requirement | Matrix row |
|---|---|---|---|
| `recorded` | The first line of the real response starts with `compile`. | MET | partial |
| `weak-record` | The real response contains some text. | PARTIAL | partial |
| `no-record` | The instructions contain the requested sentence. | PARTIAL | missing |

`Codex.test_grades` compared each grade and matrix status with this table.
It also required a finding for each weaker case and none for the first.
All assertions passed. The recorded run proves the requested behavior
on this input. The matrix still records the lack of a unit test.
