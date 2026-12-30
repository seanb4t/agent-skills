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
- The `eval` workflow runs the same task on GitHub, and only a person starts it.

## Read the results

A run writes the directory `evals/results/<time>/`. On GitHub, the same files are
in the artifact `eval-results`. Read them in this order:

1. `summary.md` names each case, its failed graders, and what the agents wrote in
   a failed run.
2. `reports/<case>.<run>.md` holds the answers and the written files of each
   agent. Read it for a case that passed too: a pass can hide a weak reason.
3. `transcripts/<case>.<run>/` shows what each agent read and did in a failed run.

`report.html` shows the scores in a browser, and `aggregate-result.json` holds
them for a program.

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

## The `osr-plan` cases

The `fixture.py` of a case gives the files of a small project and the plan artifacts of a change.
`tests/fixtures/evals/bin/osr_plan_fixture.py` builds the project and all three plan prompts. Its docstring
gives the format. The name of the case starts with the name of the agent under review, such as `osr-plan-edges-`.

Before you pay for a run, build the fixture and read the plan. Make sure that the plan has the defect that the case
names, and no other defect.

## The `explore` cases

The `fixture.py` of a case gives the files of a small project, and the record of
an exploration or the files of a debate.
`tests/fixtures/evals/bin/explore_fixture.py` builds the project and the brief of
the arbiter, and its docstring gives the format. The name of the case gives the
role, such as `explore-arbiter-`. Most records start from the record in
`tests/fixtures/evals/bin/explore_season_log.py`, and each one adds one defect.

Most `explore-session-` cases go on from a saved conversation in which the
session wrote the record. In `own` cases it gets the order to attack that record.
In `argued` cases it argued for the faulty choice before. In `ready` cases the
owner only asks whether the record is ready. In `options` cases the owner asks
for the options of one choice. The `own` and `options` cases run one step of the
skill, and the `explore-skill-` cases start the whole skill. Run these cases with
`--model opus`, so that the scores compare with the ones in the design. After a change to a record, write
the conversation again:
`python3 tests/fixtures/evals/bin/explore_fixture.py --history <case>`.

Before you pay for a run, build the fixture and read the record. Make sure that
it has the defect that the case names, and no other defect.

## The `pr-watch` cases

The `fixture.py` of a case gives the files of a small pull request, and what GitHub shows at each poll of the watch.
`tests/fixtures/evals/bin/pr_watch_fixture.py` builds the repository and the answers of the fake `gh`, and its docstring
gives the format. The model runs the real skill and the real `pr_watch.py`. A run cannot read the home directory, so a
stand-in for `uv` starts the script with a Python of the system, 3.11 or later.

These cases remove the Monitor tool, and the prompt asks the session to keep its turn open. The session runs the watch
with `Bash`.

## The `pr-triage` cases

The `fixture.py` of a case gives the files of a small pull request and two
review items. `tests/fixtures/evals/bin/pr_triage_fixture.py` builds the
repository, the brief and the items file, and its docstring gives the format.

One item is the item of the case, and the other item is a control. The two
items expect different verdicts, and the builder refuses a case where they are
equal. Each case has one grader for the verdict word of each item. A report
that gives one word to each item fails.

Before you pay for a run, build the fixture and read the code. Make sure that
the claim of each item is true or false as the case says.
