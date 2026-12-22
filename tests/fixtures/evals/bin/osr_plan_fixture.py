#!/usr/bin/env python3
"""Build the workspace of an osr-plan eval case: a repository with a change in the plan stage, and the handoff directory.

  osr_plan_fixture.py <case>

The current directory is the empty workspace. The name of the case starts with the name of its plan agent, such as
`osr-plan-edges-`. The `fixture.py` of the case gives the content:

  CHANGE  the name of the OpenSpec change
  BASE    the files of `main`, as {path: text}
  HEAD    the plan artifacts of the change, as {path: text}. Each path is under `openspec/`, and no task is done

A case that differs from another one in a single point names that case with LIKE, and gives only the difference in BASE,
HEAD and EDITS. `osr_verify_fixture.py` gives the format of both.

The builder writes `head.txt` and the first lines of the prompt, as the controller of a real plan pass does. The
`review_merge.py` of the plugin writes the rest of the handoff directory: the other prompt lines, `prior.json`, the
instructions directory, `diff-files.txt` and `diff-hunks.txt`. The builder starts the pass with `--plan-pass`, because
a small change gets no plan agent without it. It refuses a plan that `spec_check.py` refuses: a real review starts no
agent on such a plan. The builder records a skipped exploration, because that check asks for `explore.md`. The schema
`spec-driven` has no `clarify` artifact, so the instructions directory holds no `clarify.json`. An agent reads that as a
missing file. The builder refuses each other artifact with no instructions.
"""

import json
import sys
from pathlib import Path

from osr_verify_fixture import CONFIG, MERGE, NOW, Review, commit, load, run, write

SCHEMA = MERGE.with_name('review_handoff_schema.json')
EXPLORE = MERGE.parents[2] / 'explore/scripts/explore_record.py'


def check_case_name(case: str) -> None:
    """Require the name of a plan agent at the start of CASE."""
    agents = [f'osr-{lens}' for lens in json.loads(SCHEMA.read_text())['phases']['plan']]
    found = [agent for agent in agents if case.startswith(f'{agent}-')]
    if not found:
        sys.exit(f'{case}: the name must start with one of {", ".join(agents)}')


def prepare(review: Review) -> None:
    """Write the handoff directory of the plan pass, with the prompts of the three roles."""
    handoff, head = review.root / 'handoff', run('git', 'rev-parse', 'HEAD')
    (handoff / 'prompts').mkdir(parents=True)
    (handoff / 'head.txt').write_text(f'{head}\n')
    prompt = {'phase': 'plan', 'change root': review.change_root, 'repository root': review.root,
              'handoff directory': handoff, 'head': head, 'diff-files.txt': handoff / 'diff-files.txt', 'now': NOW}
    for lens in json.loads(SCHEMA.read_text())['phases']['plan']:
        lines = dict(prompt)
        if lens == 'plan-fit':
            lines['fit rulebook'] = MERGE.parents[1] / 'references/fit-lens.md'
        (handoff / f'prompts/osr-{lens}.txt').write_text(''.join(f'{key}: {value}\n' for key, value in lines.items()))
    names = ('--phase', 'plan', '--head', head, '--base', 'main', '--plan-pass', '--handoff', handoff)
    review.merge('prior', *names)
    failures = (handoff / 'spec-check.txt').read_text()
    if failures:
        sys.exit(f'spec_check.py refuses the plan:\n{failures}')
    review.merge('files', *names)
    gaps = handoff / 'instructions-gaps.txt'
    missing = [line for line in (gaps.read_text().splitlines() if gaps.is_file() else []) if not line.startswith('clarify')]
    if missing or not (handoff / 'instructions/tasks.json').is_file():
        sys.exit('openspec gave no instructions for an artifact: ' + ('; '.join(missing) or 'tasks'))


def main(case: str) -> None:
    check_case_name(case)
    data = load(case)
    review = Review(data['CHANGE'], [])
    run('git', 'init', '-q', '-b', 'main')
    with Path('.git/info/exclude').open('a') as exclude:
        exclude.write('/handoff/\n')
    write({'openspec/config.yaml': CONFIG} | data['BASE'])
    commit('chore: start the project')
    run('git', 'switch', '-q', '-c', review.change)
    write(data['HEAD'])
    run(sys.executable, EXPLORE, 'skip', '--change-root', review.change_root, '--reason', 'The ask names each choice')
    commit(f'docs: plan {review.change.replace("-", " ")}')
    run('openspec', 'validate', review.change, '--strict', '--no-interactive')
    phase = run(sys.executable, MERGE, 'phase', '--base', 'main', '--repo-root', review.root)
    if phase != 'plan':
        sys.exit(f'{case}: HEAD holds a path outside openspec/, so the phase is {phase}')
    prepare(review)


if __name__ == '__main__':
    main(sys.argv[1])
