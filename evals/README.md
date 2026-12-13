# Eval cases

Each directory here is one case: a prompt for a real model, and the graders of
its answer. The page [Test plugins with evals](https://code.claude.com/docs/en/plugin-evals)
gives the format. The existing cases show the layout.

## Run

- `mise run eval 'pickup-*'` runs the cases that the glob names. A run costs
  money: about $0.25 for one run of an `osr-verify` case, and each case runs
  three times.
- `python3 scripts/eval_cases.py origin/main` names the cases that the commits
  of your branch affect.
- An eval run deletes its transcript. To keep it, add `--keep-temp` to the
  command of the `eval` task.

## Write a case

- A case shows whether the skill or agent is good. If a valid case fails, report
  it and improve the skill. Do not change the case until it passes.
- When you add cases for another skill or agent, add its files to `DEPENDS` in
  `scripts/eval_cases.py`. Until then, each change to the plugin runs them.
- A run starts each shell command in the OS sandbox. There, a command can read
  the repository. It cannot read `/tmp` or write in `.git/`, and on macOS it
  cannot read the home directory. So write a fake command as a POSIX shell
  script in `tests/fixtures/evals/bin/`.
- A `fixture.sh` runs before the model starts, and outside the sandbox.

## The `osr-verify` cases

The `fixture.py` of a case gives the files and the recorded test runs of a small
project. `tests/fixtures/evals/bin/osr_verify_fixture.py` builds the project, and
its docstring gives the format.

Before you pay for a run, make sure that the defect of the fixture is real, and
that each recorded run has the same exit code when you run it.
