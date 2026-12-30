#!/usr/bin/env python3
"""Print the eval cases that the changes since a commit affect, one name on each line.

  python3 scripts/eval_cases.py <commit>

A case is affected when one of these changed:

  - a file of its own directory, or of a case that its `fixture.py` names with LIKE
  - a file of DEPENDS for its group

A case of no group is affected by each change to the plugin, so a new case needs no entry to run.
"""

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = 'plugins/sb-agent-skills/'
# The start of the case names of a group: the files that decide what the model reads in those cases.
DEPENDS = {
    'explore-': (f'{PLUGIN}agents/explore-arbiter.md', f'{PLUGIN}skills/explore/',
                 f'{PLUGIN}skills/openspec-review/scripts/openspec_review_lib.py',
                 f'{PLUGIN}skills/openspec-review/scripts/openspec_review_setup.py',
                 f'{PLUGIN}skills/suite-review/scripts/suite_review.py',
                 f'{PLUGIN}schemas/spec-driven-reviewed/templates/explore.md', 'tests/fixtures/evals/bin/explore_fixture.py',
                 'tests/fixtures/evals/bin/explore_season_log.py',
                 'tests/fixtures/evals/bin/osr_verify_fixture.py'),
    'osr-controller-': (f'{PLUGIN}skills/openspec-review/', f'{PLUGIN}codex-agents/osr-plan-approach.toml',
                        f'{PLUGIN}codex-agents/osr-plan-edges.toml', f'{PLUGIN}codex-agents/osr-plan-fit.toml',
                        f'{PLUGIN}codex-agents/osr-verify.toml'),
    'osr-plan-approach-': (f'{PLUGIN}agents/osr-plan-approach.md', f'{PLUGIN}skills/openspec-review/scripts/',
                           f'{PLUGIN}skills/explore/scripts/explore_record.py',
                           'tests/fixtures/evals/bin/osr_plan_fixture.py', 'tests/fixtures/evals/bin/osr_verify_fixture.py'),
    'osr-plan-edges-': (f'{PLUGIN}agents/osr-plan-edges.md', f'{PLUGIN}skills/openspec-review/scripts/',
                        f'{PLUGIN}skills/explore/scripts/explore_record.py',
                        'tests/fixtures/evals/bin/osr_plan_fixture.py', 'tests/fixtures/evals/bin/osr_verify_fixture.py'),
    'osr-plan-fit-': (f'{PLUGIN}agents/osr-plan-fit.md', f'{PLUGIN}skills/openspec-review/',
                      f'{PLUGIN}skills/explore/scripts/explore_record.py',
                      'tests/fixtures/evals/bin/osr_plan_fixture.py', 'tests/fixtures/evals/bin/osr_verify_fixture.py'),
    'osr-verify-': (f'{PLUGIN}agents/osr-verify.md', f'{PLUGIN}skills/openspec-review/scripts/',
                    'tests/fixtures/evals/bin/osr_verify_fixture.py'),
    'pickup-': (f'{PLUGIN}skills/pickup/',),
    'pr-watch-': (f'{PLUGIN}skills/pr-watch/', f'{PLUGIN}skills/pr-triage/scripts/', f'{PLUGIN}skills/evidence-contract/',
                  f'{PLUGIN}skills/house-rules/', f'{PLUGIN}hooks/', f'{PLUGIN}scripts/run-script',
                  'tests/fixtures/evals/bin/gh', 'tests/fixtures/evals/bin/uv', 'tests/fixtures/evals/bin/pr_watch_gh.sh',
                  'tests/fixtures/evals/bin/pr_watch_fixture.py'),
    'pr-triage-': (f'{PLUGIN}agents/pr-triage.md', f'{PLUGIN}skills/pr-triage/scripts/',
                   f'{PLUGIN}skills/evidence-contract/', f'{PLUGIN}skills/house-rules/', f'{PLUGIN}hooks/',
                   'tests/fixtures/pr-triage/bin/gh', 'tests/fixtures/evals/bin/pr_triage_fixture.py',
                   'tests/fixtures/evals/bin/osr_verify_fixture.py'),
    'review-scope-': (f'{PLUGIN}agents/review-scope.md', f'{PLUGIN}skills/evidence-contract/',
                      f'{PLUGIN}skills/house-rules/', 'tests/fixtures/evals/bin/gh'),
}


def sources(case: Path) -> tuple[str, ...]:
    """The directories that make the fixture of CASE: its own, and those of the cases that it starts from."""
    fixture = case / 'fixture.py'
    like = re.search(r"^LIKE = '([^']+)'", fixture.read_text(), re.M) if fixture.is_file() else None
    return (f'evals/{case.name}/', *(sources(case.parent / like[1]) if like else ()))


def affected(evals: Path, changed: list[str]) -> list[str]:
    """The names of the cases of EVALS that the CHANGED paths affect."""
    names = []
    for case in sorted({path.parent for name in ('case.yaml', 'prompt.md') for path in evals.glob(f'*/{name}')}):
        group = next((files for start, files in DEPENDS.items() if case.name.startswith(start)), (PLUGIN,))
        if any(path.startswith((*sources(case), *group)) for path in changed):
            names.append(case.name)
    return names


def main(commit: str) -> None:
    diff = subprocess.run(['git', 'diff', '--name-only', '--no-renames', '-z', commit, 'HEAD', '--'],
                          cwd=ROOT, check=True, text=True, stdout=subprocess.PIPE).stdout
    for name in affected(ROOT / 'evals', diff.split('\0')[:-1]):
        print(name)


if __name__ == '__main__':
    main(sys.argv[1])
