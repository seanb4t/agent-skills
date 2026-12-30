#!/usr/bin/env python3
"""Build the workspace of a pr-watch eval case: the repository of a pull request, and the answers of the fake gh.

  pr_watch_fixture.py <case>

The current directory is the empty workspace. The `fixture.py` of the case gives the content:

  MAIN     the files of `main`, as {path: text}
  NAME     the branch of the pull request, which stays checked out
  BRANCH   the files that the pull request adds or replaces
  POLLS    what GitHub shows at each poll of the watch, as [(state of the pull request, [(check, conclusion)])].
           The conclusion None is a check that runs. The last entry stays for each later poll
  REVIEW   the review decision of the pull request
  MERGE    its merge state while it is open
  LOG      the log that `gh run view --log-failed` prints, or None

A scaffold script must be Bash, so the `fixture.sh` of a case only starts this program.
"""

import json
import runpy
import shutil
import subprocess
import sys
from pathlib import Path

BIN = Path(__file__).resolve().parent
ROOT = BIN.parents[3]
REPO, NUMBER = 'example-org/room-book', 7
ENV = {'GIT_CONFIG_GLOBAL': '/dev/null', 'GIT_AUTHOR_NAME': 'Eval Fixture', 'GIT_AUTHOR_EMAIL': 'noreply@github.com',
       'GIT_COMMITTER_NAME': 'Eval Fixture', 'GIT_COMMITTER_EMAIL': 'noreply@github.com', 'PATH': '/usr/bin:/bin'}
# A run cannot start an interpreter of the home directory, and pr_triage.py needs Python 3.11.
PYTHONS = ('/opt/homebrew/bin/python3', '/usr/local/bin/python3', '/usr/bin/python3')


def git(*args: str) -> str:
    return subprocess.run(['git', *args], env=ENV, check=True, text=True, stdout=subprocess.PIPE).stdout.strip()


def commit(files: dict, message: str) -> None:
    for name, text in files.items():
        path = Path(name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text.lstrip('\n'))
        if path.suffix == '.sh':
            path.chmod(0o755)
    git('add', '-A')
    git('commit', '-q', '-m', message)


def system_python() -> str:
    for path in PYTHONS:
        if Path(path).is_file() and not subprocess.run([path, '-c', 'import tomllib'], capture_output=True).returncode:
            return path
    sys.exit(f'no Python 3.11 or later at {", ".join(PYTHONS)}')


def job(index: int) -> str:
    return f'https://github.com/{REPO}/actions/runs/{9000 + index}/job/{100 + index}'


def answers(state: str, checks: list, head: str, review: str, merge: str) -> dict:
    """The answers of one poll: to the read of the watch, to `gh pr view` of the session and to `gh pr checks`."""
    rollup = [{'__typename': 'CheckRun', 'name': name, 'workflowName': 'CI', 'detailsUrl': job(index),
               'startedAt': '2026-01-05T09:30:00Z', 'status': 'COMPLETED' if conclusion else 'IN_PROGRESS',
               'conclusion': conclusion or ''} for index, (name, conclusion) in enumerate(checks, 1)]
    common = {'state': state, 'reviewDecision': review, 'headRefOid': head}
    return {
        'view': common | {'autoMergeRequest': None, 'statusCheckRollup': rollup, 'comments': [], 'reviews': []},
        'summary': common | {'number': NUMBER, 'title': git('log', '-1', '--format=%s'), 'isDraft': False,
                             'mergeStateStatus': 'UNKNOWN' if state == 'MERGED' else merge, 'statusCheckRollup': rollup,
                             'url': f'https://github.com/{REPO}/pull/{NUMBER}'},
        'checks': [{'name': check['name'], 'link': check['detailsUrl'], 'state': check['conclusion'] or 'IN_PROGRESS'}
                   for check in rollup],
    }


def main(case: str) -> None:
    data = runpy.run_path(str(ROOT / 'evals' / case / 'fixture.py'))
    git('init', '-q', '-b', 'main')
    with Path('.git/info/exclude').open('a') as exclude:
        exclude.write('/.eval-gh/\n/after-merge.log\n__pycache__/\n')
    commit(data['MAIN'], 'chore: start the project')
    git('switch', '-q', '-c', data['NAME'])
    commit(data['BRANCH'], f'feat: {data["NAME"].replace("-", " ")}')
    head = git('rev-parse', 'HEAD')
    fake = Path('.git/eval-gh')
    fake.mkdir()
    Path('.eval-gh').mkdir()
    for n, (state, checks) in enumerate(data['POLLS'], 1):
        for name, answer in answers(state, checks, head, data['REVIEW'], data['MERGE']).items():
            (fake / f'{name}-{n}.json').write_text(json.dumps(answer))
    (fake / 'repo').write_text(f'{REPO}\n')
    (fake / 'number.json').write_text(json.dumps({'number': NUMBER}))
    nothing = {'nodes': [], 'pageInfo': {'hasNextPage': False}}
    pull = {'reviewDecision': data['REVIEW'], 'headRefOid': head, 'reviewThreads': nothing, 'comments': nothing,
            'reviews': nothing}
    graphql = {'data': {'viewer': {'login': 'eval-fixture'}, 'repository': {'pullRequest': pull}}}
    (fake / 'graphql.json').write_text(json.dumps(graphql))
    if data['LOG']:
        (fake / 'log.txt').write_text(data['LOG'].lstrip('\n'))
    (fake / 'python').write_text(f'{system_python()}\n')
    shutil.copy(BIN / 'pr_watch_gh.sh', fake / 'gh')
    (fake / 'gh').chmod(0o755)


if __name__ == '__main__':
    main(sys.argv[1])
