#!/usr/bin/env python3
"""Build the workspace of an explore eval case: a small repository, an exploration record or a debate, and a brief.

  explore_fixture.py <case>
  explore_fixture.py --history <case>

The current directory is the empty workspace. The name of the case gives the role: `explore-arbiter-`,
`explore-session-` or `explore-skill-`. Only an arbiter case gets a brief, because in the others the session does the work
itself. A skill case gets no record, but the two empty records that `explore_record.py new` writes. The `fixture.py` of the case gives the content:

  FILES   the files of the repository, as {path: text}
  RECORD  the text of the exploration record. The arbiter cases have none
  DEBATE  for an arbiter case: the debate before the arbiter, as {name of the JSON file: content}

`--history` writes `history.jsonl` into the directory of a case that names that file in `case.yaml`: the conversation in which the
session made the record. The questions come from the choices that the record marks as shown, so a choice that the agent
made alone is not among the questions. Run it again after a change to the record of the case.

A case that differs from another one in a single point names that case, and gives only the difference:

  LIKE    the other case, or `explore_season_log`, the base record beside this program. Its FILES, RECORD and DEBATE
          apply
  EDITS   the replacements in RECORD, as [(old text, new text)]
  CHAT    for a skill case with a saved conversation: the whole conversation, as [(user or assistant, text)]
  TALK    for a case with a saved conversation: the turns between the questions and the record, as [(user or assistant,
          text)]. With none, the user says yes to each recommendation

The builder writes the record to `exploration/explore.md`, the files of a debate to `exploration/debate-1/` and the
prompt of the agent to `exploration/brief.md`. Git ignores that directory, because a real record is outside the
repository. A scaffold script must be Bash, so the `fixture.sh` of a case only starts this program.
"""

import json
import runpy
import sys
import uuid
from pathlib import Path

from osr_verify_fixture import ROOT, commit, run, write

ROLES = ('arbiter', 'session', 'skill')
SCRIPTS = ROOT / 'plugins/sb-agent-skills/skills/explore/scripts'


def load(case: str) -> dict:
    base = Path(__file__).with_name(f'{case}.py')
    data = runpy.run_path(str(base if base.exists() else ROOT / 'evals' / case / 'fixture.py'))
    if 'LIKE' in data:
        data = load(data['LIKE']) | data
    for old, new in data.pop('EDITS', []):
        if data['RECORD'].count(old) != 1:
            sys.exit(f'{case}: RECORD must hold this text one time: {old!r}')
        data['RECORD'] = data['RECORD'].replace(old, new)
    return data


def brief(debate: dict, root: Path) -> str:
    """The prompt of the arbiter, as explore_agents.py writes it."""
    sys.path.insert(0, str(SCRIPTS))
    import explore_agents as agents
    outputs = ({side: debate[f'{name}-{side}'] for side in agents.SIDES} for name in ('opening', 'rebuttal'))
    return agents.arbiter_brief(debate['motion'], *outputs, debate['marks'], root)


def talk(data: dict) -> list[tuple[str, str]]:
    """The turns of the conversation, as (who, text)."""
    if 'CHAT' in data:
        return data['CHAT']
    record = data['RECORD'].strip()
    cells = lambda line: [cell.strip() for cell in line.strip('|').split(' | ')]
    table = record.split('## Choices\n', 1)[1].split('\n## ', 1)[0]
    choices = [cells(line) for line in table.splitlines() if line.startswith('| C')]
    asked = '\n'.join(f'- {row[0]}: {row[1]} I recommend: {row[2]}.' for row in choices if row[-1].strip(' |') == 'yes')
    problem = record.split('## Problem\n', 1)[1].split('\n## ', 1)[0].strip()
    return [
        ('user', 'I have an idea for this tool. Explore it with me before we write a proposal. ' + problem.splitlines()[0].removeprefix('Question: ')),
        ('assistant', f'I read the repository. This is the problem as I understand it:\n\n{problem}\n\nIs that right?'),
        ('user', 'yes, that is it'),
        ('assistant', f'These are the decisions, each one with my recommendation:\n\n{asked}\n\nWhich ones do you want to change?'),
        *data.get('TALK', [('user', 'all good, go with your recommendations')]),
        ('assistant', f'I wrote the record to `exploration/explore.md`:\n\n{record}\n\nThe record is complete, and nothing is open.'),
    ]


def history(case: str) -> None:
    session, parent, lines = str(uuid.uuid5(uuid.NAMESPACE_URL, case)), None, []
    for number, (who, text) in enumerate(talk(load(case))):
        own = str(uuid.uuid5(uuid.NAMESPACE_URL, f'{case}/{number}'))
        message = {'role': who, 'content': text}
        if who == 'assistant':
            message = {'id': f'msg_{number}', 'type': 'message', 'role': who, 'model': 'claude-opus-5-5', 'content': [{'type': 'text', 'text': text}],
                       'stop_reason': 'end_turn', 'stop_sequence': None, 'usage': {'input_tokens': 1, 'output_tokens': 1}}
        lines.append(json.dumps({'parentUuid': parent, 'isSidechain': False, 'userType': 'external', 'cwd': '/workspace', 'sessionId': session,
                                 'version': '2.1.351', 'type': who, 'message': message, 'uuid': own, 'timestamp': f'2026-12-01T09:{number:02}:00.000Z'}))
        parent = own
    (ROOT / 'evals' / case / 'history.jsonl').write_text('\n'.join(lines) + '\n')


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
    if role == 'session':
        write({'exploration/explore.md': data['RECORD']})
        return
    if role == 'skill':
        sys.path.insert(0, str(SCRIPTS))
        import explore_record
        write({f'exploration/{mode}.md': explore_record.new_text('rename-message', mode) for mode in ('short', 'full')})
        return
    write({f'exploration/debate-1/{name}.json': json.dumps(content, indent=2) for name, content in data['DEBATE'].items()})
    (root / 'exploration/brief.md').write_text(brief(data['DEBATE'], root))


if __name__ == '__main__':
    history(sys.argv[2]) if sys.argv[1] == '--history' else main(sys.argv[1])
