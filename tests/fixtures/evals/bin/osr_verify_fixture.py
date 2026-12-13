#!/usr/bin/env python3
"""Build the workspace of an osr-verify eval case: a repository with a change under review, and the handoff directory.

  osr_verify_fixture.py <case>

The current directory is the empty workspace. The `fixture.py` of the case gives the content:

  CHANGE  the name of the OpenSpec change
  BASE    the files of `main`, as {path: text}
  HEAD    the files that the change adds or replaces. The value None removes a file
  RUNS    the test runs that the controller recorded, as [(exit code, command)]

The `review_merge.py` of the plugin writes the handoff directory, so the agent reads the same input as in a real review.
A scaffold script must be Bash, so the `fixture.sh` of a case only starts this program. The `eval` task puts this
directory, Python and jsonschema on the path.
"""

import os
import runpy
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
MERGE = ROOT / 'plugins/sb-agent-skills/skills/openspec-review/scripts/review_merge.py'
NOW = '2026-01-05T10:00:00Z'
GIT_ENV = {f'GIT_{who}_{key}': value for who in ('AUTHOR', 'COMMITTER')
           for key, value in (('NAME', 'Eval Fixture'), ('EMAIL', 'noreply@github.com'), ('DATE', '2026-01-05T09:00:00Z'))}
ENV = os.environ | GIT_ENV | {'OPENSPEC_TELEMETRY': '0', 'PYTHONDONTWRITEBYTECODE': '1'}
CONFIG = """
schema: spec-driven
context: |
  One-test commands: `python -m pytest <file>::<test>`
"""


def run(*command) -> str:
    result = subprocess.run([str(part) for part in command], env=ENV, text=True, capture_output=True)
    if result.returncode:
        sys.exit(f'{command} failed: {result.stdout}{result.stderr}')
    return result.stdout.strip()


def write(files: dict) -> None:
    for name, text in files.items():
        path = Path(name)
        if text is None:
            path.unlink()
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text.lstrip('\n'))


def commit(message: str) -> None:
    run('git', 'add', '-A')
    run('git', 'commit', '-q', '-m', message)


def main(case: str) -> None:
    data = runpy.run_path(str(ROOT / 'evals' / case / 'fixture.py'))
    change = data['CHANGE']
    root = Path.cwd().resolve()
    change_root, handoff = root / 'openspec/changes' / change, root / 'handoff'
    run('git', 'init', '-q', '-b', 'main')
    with (root / '.git/info/exclude').open('a') as exclude:
        exclude.write('/handoff/\n')
    write({'openspec/config.yaml': CONFIG} | data['BASE'])
    commit('chore: start the project')
    run('git', 'switch', '-q', '-c', change)
    write(data['HEAD'])
    commit(f'feat: {change.replace("-", " ")}')
    run('openspec', 'validate', change, '--strict', '--no-interactive')

    head = run('git', 'rev-parse', 'HEAD')
    runs = handoff / 'verification-runs.txt'
    (handoff / 'prompts').mkdir(parents=True)
    (handoff / 'head.txt').write_text(f'{head}\n')
    runs.write_text(''.join(f'{code} {command}\n' for code, command in data['RUNS']))
    prompt = {'phase': 'implementation', 'change root': change_root, 'repository root': root,
              'handoff directory': handoff, 'head': head, 'diff-files.txt': handoff / 'diff-files.txt', 'now': NOW}
    (handoff / 'prompts/osr-verify.txt').write_text(''.join(f'{key}: {value}\n' for key, value in prompt.items()))
    common = ('--change-root', change_root, '--handoff', handoff, '--phase', 'implementation', '--head', head,
              '--repo-root', root, '--base', 'main')
    run(sys.executable, MERGE, 'prior', *common, '--runs', runs)
    run(sys.executable, MERGE, 'files', *common)
    if not (handoff / 'instructions/apply.json').is_file():
        sys.exit('openspec gave no apply instructions')


if __name__ == '__main__':
    main(sys.argv[1])
