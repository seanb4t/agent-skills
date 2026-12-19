# Design

## Context

`old_files()` in `openspec_review_setup.py` reads the `generatedBy` line of each `openspec-*` skill under `.claude/skills/` and `.agents/skills/`. It returns one text for the versions below 2.3.0 and one for the files with no readable version. `outdated()` adds the texts of the other parts, and `status` and the hook print them. See proposal.md for the reason of the change, and explore.md for the facts about OpenSpec.

The facts about OpenSpec come from the npm package `@fission-ai/openspec`. In 2.1.0 and later, the function `stripVolatileFrontmatter` of dist/core/shared/skill-generation.js removes the `generatedBy` line, and dist/core/skill-installer.js calls it for each skill file. In 2.4.1, dist/telemetry/index.js sends telemetry unless `OPENSPEC_TELEMETRY=0` or `DO_NOT_TRACK=1` is set, and dist/core/version-check.js asks the npm registry unless `OPENSPEC_NO_UPDATE_CHECK` is set or telemetry is off. The dry run of `openspec update` returns before the registry check in dist/cli/index.js.

## Goals / Non-Goals

**Goals:**

- A repository with current files gets no question at the session start.
- A repository with files older than the installed OpenSpec still gets one.

**Non-Goals:**

- A list of the versions of OpenSpec that removed the line. The check asks the installed command instead.

## Decisions

### D1: Ask OpenSpec only for files with no readable version

`old_files()` keeps the test of today for a readable version. Only if one file or more has no readable version does it call `openspec_answer()`, one time for the whole repository. If OpenSpec gives an answer, it replaces the text `no version can be read`.

The other choice was to ask OpenSpec in each repository. It costs time at each session start with no gain, because a readable version already answers.

### D2: The version first, then the dry run

`openspec_answer()` runs `openspec --version` first. If the version is below 2.3.0, it returns that version and runs no dry run, because the setup stops in that case too. Otherwise it runs `openspec update --dry-run --json` and returns the number of entries of `changes`. An empty `changes` list with an empty `failures` list means current.

The version must be three numbers at the start of the output, as `GENERATED_BY` reads them. The JSON must be an object whose `changes` and `failures` are lists.

### D3: Offline, in the root, and within 5 seconds

Each call runs in the repository root with `stdin` closed, in a process group of its own. `OPENSPEC_TELEMETRY=0`, `DO_NOT_TRACK=1`, `OPENSPEC_NO_UPDATE_CHECK=1` and `MISE_NOT_FOUND_AUTO_INSTALL=0` replace the values of the session, because a mise shim installs a missing pinned tool over the network. The two calls share one limit of 5 seconds (`OPENSPEC_SECONDS`), so the hook keeps half of its timeout of 10 seconds. The second call gets the time that the first one left. On a timeout, the check kills the whole process group, so a child of a wrapper does not outlive the hook.

A missing command, a timeout, an exit code other than 0, output that D2 cannot read, or an entry in `failures` gives no answer. Then the line of today stays, with one reason from a fixed set of texts: no version can be read in the named files. The reason tells the operator why a question comes back.

### D6: Only an openspec outside the repository runs

The hook runs before the operator agrees to anything in the repository. A bare name resolves through the PATH, and a relative entry such as `node_modules/.bin` resolves in the working directory, which is the repository root. On Windows, the current directory comes first. So `find_openspec()` walks the PATH itself. A relative entry never counts, so the walk skips it. The walk takes the first absolute entry that holds an executable `openspec`, and the check runs that file by its absolute path. If that entry is inside the repository, or the file resolves into the repository, the check runs nothing and gives the reason. The repository is the nearest directory above the root of OpenSpec that holds `.git`, so a root of OpenSpec in a subdirectory protects the whole repository. The call gets a PATH with only the absolute entries outside the repository, so the `node` lookup of the launcher cannot land in the repository either.

The other choice was `shutil.which()`. On Windows it can put the current directory first, and it does not say which entry it used.

### D4: The line holds a number and a version, and no other text

The output of OpenSpec comes from a command that the repository can change, for example with a file on the `PATH`. So the line holds only the number of changes, as an integer, and the version, as three integers. It holds no path and no other text of the output. The texts are `openspec update has <n> files to change, and the exploration needs 2.3.0` and `OpenSpec <version> is installed, and the exploration needs 2.3.0`.

### D5: A fake OpenSpec for the tests

The tests put a fake `openspec` on the `PATH`. Environment variables of the test decide its version, the number of its changes, a failure, an exit code, output that is not JSON, and a run that does not end. It writes each call with its arguments, its working directory and the three variables to a log file, so a test can check D3. A run that does not end waits for a signal and never sleeps. Its test loads the script as a module and sets `OPENSPEC_SECONDS` to a short limit.

## Degraded behavior

The change needs no engram, codegraph or GitHub, and no site value. With no `openspec` on the `PATH`, the line stays as it is today, with its reason. Only Claude Code runs the script from a SessionStart hook. Codex has no such hook, and it gets the same check through the `status` command that the explore skill runs in both harnesses.

## Risks / Trade-offs

- [The `openspec` on the `PATH` of the hook is not the version that the repository pins] → The setup skill runs the same command, so the question and the update agree.
- [The dry run lists a file that the exploration does not need] → The setup updates the same files, and after that the question stops.
- [A session start is slower in a repository with no version line] → Two calls took 0.33 seconds together on a current machine.

## Migration Plan

None. The check keeps no state. An update of the plugin brings the new behavior, and a rollback brings back the old one.

## Requirement map

| Requirement | Decision |
|---|---|
| The installed OpenSpec decides on files with no version | D1, D2, D3, D4, D6 |
| The session asks about an outdated setup | D1 |

## Reuse

- `openspec_answer()` reads the version with the pattern of `GENERATED_BY` in `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py`.
- The call of a command with a limit follows `run()` of `plugins/sb-agent-skills/skills/pr-triage/scripts/worktrees.py`, with a process group of its own.
- The fake command follows `tests/fixtures/spec_check/bin/openspec`, and it is `tests/fixtures/openspec-review/setup-bin/openspec` (new).
- The tests use the class `SetupQuestionTests` of `tests/test_openspec_review.py`.

## Invariants

- I1: The line of the hook holds no text of the output of OpenSpec other than a number and a version of three numbers. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py`. Test: `test_the_output_of_openspec_is_not_in_the_message` in `tests/test_openspec_review.py`.
- I2: Each call of OpenSpec gets the three variables that turn off its network use. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py`. Test: `test_openspec_runs_offline_in_the_root` in `tests/test_openspec_review.py`.
- I3: No answer of OpenSpec fails the hook or `status`, and each one without a verdict gives the text of today with a fixed reason. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py`. Test: `test_no_answer_from_openspec` in `tests/test_openspec_review.py`.

- I4: No `openspec` from a relative PATH entry or from inside the repository runs. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py`. Test: `test_an_openspec_of_the_repository_never_runs` in `tests/test_openspec_review.py`.
- I5: On a timeout, no process of the call outlives the hook. Enforced: `plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py`. Test: none: a test would have to wait for the death of a grandchild, and that wait depends on timing.

## Not covered

- A repository whose generated files come from another tool that also writes no version line. The dry run then decides, as for files of OpenSpec.
- An `openspec` on the `PATH` that is not OpenSpec but prints a valid version and valid JSON. The check cannot tell, and the setup skill runs the same command.
- A machine so slow that the two calls need more than 5 seconds. The line then stays as it is today.
- A CLI that is 2.3.0 or later but older than the files. The dry run lists a downgrade, and the line reports the setup as outdated, although its files are new enough. The setup runs the same command, so the two agree.
- A dry run that lists a path outside the repository, such as the global configuration of OpenSpec. It counts as a change, as decision C3 of explore.md says.
- The `asks` field of the dry run. OpenSpec 2.3.0 does not print it, and the setup skill handles it before an update.
- The size of the output of `openspec`. Only a hostile command can make it large, and such a command already runs code.
- A version-manager shim that reads the pin files of the repository to choose a runtime. The check runs it with the offline variables, and `MISE_NOT_FOUND_AUTO_INSTALL=0` stops the install of mise. Other version managers are not checked. The call runs in the root of OpenSpec, because a shim chooses the version of `openspec` from the pin files there, and the setup skill runs `openspec update` in the same place. A run from another directory can pick another version, and then the check and the update disagree.
