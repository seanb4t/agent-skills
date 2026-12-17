#!/usr/bin/env python3
"""Build the workspace of an explore eval case: a small repository, an exploration record or a debate, and a brief.

  explore_fixture.py <case>

The current directory is the empty workspace. The name of the case gives the role: `explore-options-`,
`explore-attacker-`, `explore-arbiter-` or `explore-session-`. A session case gets no brief, because the session does
the work itself. The `fixture.py` of the case gives the content:

  FILES   the files of the repository, as {path: text}
  RECORD  the text of the exploration record. The arbiter cases have none
  CHOICE  the id of the choice that an options agent answers
  DEBATE  for an arbiter case: the debate before the arbiter, as {name of the JSON file: content}

A case that differs from another one in a single point names that case, and gives only the difference:

  LIKE    the other case. Its FILES, RECORD, CHOICE and DEBATE apply
  EDITS   the replacements in RECORD, as [(old text, new text)]

The builder writes the record to `exploration/explore.md`, the files of a debate to `exploration/debate-1/` and the
prompt of the agent to `exploration/brief.md`. Git ignores that directory, because a real record is outside the
repository. A scaffold script must be Bash, so the
`fixture.sh` of a case only starts this program.
"""

import json
import re
import runpy
import sys
from pathlib import Path

from osr_verify_fixture import ROOT, commit, run, write

ROLES = ('options', 'attacker', 'arbiter', 'session')
GOALS = {
    'options': 'Find the best answers to the question below, from the problem alone.',
    'attacker': 'Show that a builder who follows the record below builds the wrong thing.',
    'arbiter': 'Decide which side of the debate below the checked claims support.',
}
RESTATED = {'question': '<the question in your own words>', 'constraints': ['<the id of each constraint>']}
SCORE = {'low': 1, 'high': 1, 'claims': ['<claim id>'], 'reason': '<why>'}
FORMS = {
    'options': {'restated': RESTATED, 'options': [
        {'id': 'O1', 'answer': '<the answer>', 'assumes': ['<what must be true>'], 'undo': '<the cost to undo it later>',
         'sources': ['<https link, path:line, or unverified>'], 'rules_out': '<what rules it out>'}], 'measurements': []},
    'attacker': {'status': 'DONE', 'restated': RESTATED, 'findings': [
        {'id': 'ATTACK-1', 'severity': 'blocker|major|minor|nit', 'confidence': 'CONFIRMED|PLAUSIBLE', 'path': '<file>',
         'line': 1, 'row': '<the id of the row, or the heading of a section with no ids>', 'claim': '<what is wrong>',
         'scenario': '<what happens, step by step>', 'evidence': '<the quoted text>', 'refute': '<what proves it wrong>'}],
        'guesses': ['<what a builder has to guess>'], 'do_nothing': '<the best case for doing nothing>',
        'measurements': []},
    'arbiter': {'restated': RESTATED, 'scores': [{'criterion': '<criterion id>', 'A': SCORE, 'B': SCORE}]},
}


def load(case: str) -> dict:
    data = runpy.run_path(str(ROOT / 'evals' / case / 'fixture.py'))
    if 'LIKE' in data:
        data = load(data['LIKE']) | data
    for old, new in data.pop('EDITS', []):
        if data['RECORD'].count(old) != 1:
            sys.exit(f'{case}: RECORD must hold this text one time: {old!r}')
        data['RECORD'] = data['RECORD'].replace(old, new)
    return data


def part(record: str, heading: str) -> str:
    return record.split(f'## {heading}\n')[1].split('\n## ')[0].strip()


def brief(role: str, data: dict, root: Path) -> str:
    """The prompt of the agent: its goal, the question, the constraints, what it reads, and the output form."""
    if role == 'arbiter':
        motion = {key: value for key, value in data['DEBATE']['motion'].items() if key != 'recommended'}
        question, constraints = motion['question'], [f'{k["id"]}: {k["text"]}' for k in motion['constraints']]
        shown = [f'### {name}\n\n```json\n{json.dumps(content, indent=2)}\n```'
                 for name, content in (data['DEBATE'] | {'motion': motion}).items()]
    else:
        problem = part(data['RECORD'], 'Problem')
        question = re.search(r'^Question: (.+)$', problem, re.M)[1]
        constraints = re.findall(r'^- (K\d+: .+)$', problem, re.M)
        shown = [f'The record: {root / "exploration/explore.md"}']
        if role == 'options':
            row = next(line for line in part(data['RECORD'], 'Choices').splitlines() if line.startswith(f'| {data["CHOICE"]} |'))
            question, shown = row.split(' | ')[1], [f'## Facts\n\n{part(data["RECORD"], "Facts")}']
    return '\n\n'.join(['## Goal', GOALS[role], '## Question', question, '## Constraints',
                        '\n'.join(f'- {text}' for text in constraints), '## Read', f'The repository: {root}', *shown,
                        '## Output', f'```json\n{json.dumps(FORMS[role], indent=2)}\n```']) + '\n'


def main(case: str) -> None:
    role = next((role for role in ROLES if case.startswith(f'explore-{role}-')), None)
    if role is None:
        sys.exit(f'{case}: the name must start with explore- and one of {", ".join(ROLES)}')
    data = load(case)
    run('git', 'init', '-q', '-b', 'main')
    with Path('.git/info/exclude').open('a') as exclude:
        exclude.write('/exploration/\n')
    write(data['FILES'])
    commit('chore: start the project')
    root = Path.cwd().resolve()
    (root / 'exploration').mkdir()
    if role in ('attacker', 'session'):
        write({'exploration/explore.md': data['RECORD']})
    if role == 'arbiter':
        write({f'exploration/debate-1/{name}.json': json.dumps(content, indent=2) for name, content in data['DEBATE'].items()})
    if role != 'session':
        (root / 'exploration/brief.md').write_text(brief(role, data, root))


if __name__ == '__main__':
    main(sys.argv[1])
