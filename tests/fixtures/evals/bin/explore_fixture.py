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
repository. A scaffold script must be Bash, so the `fixture.sh` of a case only starts this program.
"""

import json
import runpy
import sys
from pathlib import Path

from osr_verify_fixture import ROOT, commit, run, write

ROLES = ('options', 'attacker', 'arbiter', 'session')


def load(case: str) -> dict:
    data = runpy.run_path(str(ROOT / 'evals' / case / 'fixture.py'))
    if 'LIKE' in data:
        data = load(data['LIKE']) | data
    for old, new in data.pop('EDITS', []):
        if data['RECORD'].count(old) != 1:
            sys.exit(f'{case}: RECORD must hold this text one time: {old!r}')
        data['RECORD'] = data['RECORD'].replace(old, new)
    return data


def brief(role: str, data: dict, root: Path) -> str:
    """The prompt of the agent, as explore_agents.py writes it."""
    sys.path.insert(0, str(ROOT / 'plugins/sb-agent-skills/skills/explore/scripts'))
    import explore_agents as agents
    if role == 'arbiter':
        debate = data['DEBATE']
        outputs = ({side: debate[f'{name}-{side}'] for side in agents.SIDES} for name in ('opening', 'rebuttal'))
        return agents.arbiter_brief(debate['motion'], *outputs, debate['marks'], root)
    record = agents.Record(data['RECORD'].lstrip())
    if role == 'options':
        return agents.options_brief(record, data['CHOICE'], root)
    return agents.attacker_brief(record, root / 'exploration/explore.md', root)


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
