#!/usr/bin/env python3
"""Build the workspace of an osr-verify eval case: a repository with a change under review, and the handoff directory.

  osr_verify_fixture.py <case>

The current directory is the empty workspace. The `fixture.py` of the case gives the content:

  CHANGE  the name of the OpenSpec change
  BASE    the files of `main`, as {path: text}
  HEAD    the files that the change adds or replaces. The value None removes a file
  RUNS    the test runs that the controller recorded, as [(exit code, command)]

A case that differs from another one in a single point names that case, and gives only the difference:

  LIKE    the other case. Its CHANGE, BASE, HEAD, RUNS, REPORT and FIX apply, and BASE and HEAD add to its files
  EDITS   the replacements in the files of HEAD, as {path: [(old text, new text)]}

A retry or a narrow round also gives the round before it:

  REPORT  the `requirements`, `matrix` and `findings` of the report on HEAD
  FIX     the files of the commit that fixes those findings. The agent reviews this commit

When the round before approves the change, FIX is a commit after the approval, and the next round is a narrow round.

The `review_merge.py` of the plugin writes the handoff directory, so the agent reads the same input as in a real review.
A scaffold script must be Bash, so the `fixture.sh` of a case only starts this program. The `eval` task puts this
directory, Python and jsonschema on the path.
"""

import json
import os
import re
import runpy
import shutil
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


def load(case: str) -> dict:
    data = runpy.run_path(str(ROOT / 'evals' / case / 'fixture.py'))
    if 'LIKE' in data:
        other = load(data['LIKE'])
        data = other | data | {key: other[key] | data.get(key, {}) for key in ('BASE', 'HEAD')}
    for path, pairs in data.pop('EDITS', {}).items():
        for old, new in pairs:
            if data['HEAD'][path].count(old) != 1:
                sys.exit(f'{case}: {path} must hold this text one time: {old!r}')
            data['HEAD'][path] = data['HEAD'][path].replace(old, new)
    return data


class Review:
    """The controller side of one review: it runs `review_merge.py` on the change at the last commit."""

    def __init__(self, change: str, runs: list):
        self.root = Path.cwd().resolve()
        self.change, self.runs = change, runs
        self.change_root = self.root / 'openspec/changes' / change

    def merge(self, command: str, *options) -> None:
        run(sys.executable, MERGE, command, *options, '--change-root', self.change_root, '--repo-root', self.root)

    def prepare(self, handoff: Path) -> tuple:
        """Write the handoff directory of the next round, and return the arguments that name the round."""
        head, runs = run('git', 'rev-parse', 'HEAD'), handoff / 'verification-runs.txt'
        (handoff / 'prompts').mkdir(parents=True)
        (handoff / 'head.txt').write_text(f'{head}\n')
        runs.write_text(''.join(f'{code} {command}\n' for code, command in self.runs))
        prompt = {'phase': 'implementation', 'change root': self.change_root, 'repository root': self.root,
                  'handoff directory': handoff, 'head': head, 'diff-files.txt': handoff / 'diff-files.txt', 'now': NOW}
        (handoff / 'prompts/osr-verify.txt').write_text(''.join(f'{key}: {value}\n' for key, value in prompt.items()))
        names = ('--phase', 'implementation', '--head', head, '--base', 'main')
        self.merge('prior', *names, '--handoff', handoff, '--runs', runs)
        self.merge('files', *names, '--handoff', handoff)
        if not (handoff / 'instructions/apply.json').is_file():
            sys.exit('openspec gave no apply instructions')
        return names

    def first_round(self, report: dict, fix: dict) -> None:
        """Merge REPORT as the first round and commit FIX. Record each row of the round as fixed by that commit, unless the
        round approved the change."""
        handoff = self.root / 'handoff'
        names = self.prepare(handoff)
        envelope = {'kind': 'review', 'agent': 'osr-verify', 'schema_version': 2, 'generated_at': NOW, 'change': self.change,
                    'phase': 'implementation', 'head': names[3], 'status': 'ok', 'gaps': [], 'notes': []} | report
        (handoff / 'osr-verify.json').write_text(json.dumps(envelope, indent=2))
        self.merge('merge', handoff, *names, '--runs', handoff / 'verification-runs.txt', '--no-judge')
        shutil.rmtree(handoff)
        if re.search(r'^verdict: approve$', (self.change_root / 'review.md').read_text(), re.M):
            commit('docs: record the review')
            write(fix)
            commit('fix: change the code after the review')
            return
        write(fix)
        commit('fix: apply the findings of the review')
        rows = re.findall(r'^\| (R-\d+) \|', (self.change_root / 'review.md').read_text(), re.M)
        self.merge('triage', *sorted(set(rows)), 'fixed', '--evidence', 'HEAD')
        commit('docs: record the fixes of the review')


def main(case: str) -> None:
    data = load(case)
    review = Review(data['CHANGE'], data['RUNS'])
    run('git', 'init', '-q', '-b', 'main')
    with Path('.git/info/exclude').open('a') as exclude:
        exclude.write('/handoff/\n')
    write({'openspec/config.yaml': CONFIG} | data['BASE'])
    commit('chore: start the project')
    run('git', 'switch', '-q', '-c', review.change)
    write(data['HEAD'])
    commit(f'feat: {review.change.replace("-", " ")}')
    run('openspec', 'validate', review.change, '--strict', '--no-interactive')
    if 'REPORT' in data:
        review.first_round(data['REPORT'], data['FIX'])
    review.prepare(review.root / 'handoff')


if __name__ == '__main__':
    main(sys.argv[1])
