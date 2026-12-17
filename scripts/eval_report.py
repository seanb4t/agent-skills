#!/usr/bin/env python3
"""Keep what the agents of an eval run wrote, and write a summary of the run.

  python3 scripts/eval_report.py <results directory>

The results directory holds the `aggregate-result.json` of a run of `claude plugin eval` with `--keep-temp`. This program
adds:

  summary.md                        a table of the cases, and for each run below 1.0 the failed graders and the answers
  reports/<case>.<run>.md           the last answer of each agent of the run, and each file that an agent wrote
  transcripts/<case>.<run>/*.jsonl  the transcripts of each run below 1.0

Then it removes the directories that `--keep-temp` kept. The paths of the machine are not in the files that it adds. A
transcript holds only the messages, because the other entries of Claude Code name the user and the account.
"""

import json
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUN_DIRECTORY = re.compile(r'e-[A-Za-z0-9]{6}')
SESSION_FILE = re.compile(r'[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}\.jsonl')
# A summary also becomes the text of an issue, which GitHub limits to 65536 characters.
REPORT_LIMIT = 6000


def hide_paths(text: str, home: Path) -> str:
    """TEXT without the paths of the run directory HOME, of the repository and of the home directory."""
    names = {str(home): '<run>', str(home).removeprefix('/private'): '<run>', str(ROOT): '<repository>', str(Path.home()): '<home>'}
    for path in sorted(names, key=len, reverse=True):
        text = text.replace(path, names[path])
    return text


def transcripts(home: Path) -> dict[str, Path]:
    """The transcripts of the run directory HOME by name: the main session, then its agents."""
    projects = home / 'config/projects'
    main = sorted(projects.glob('*/*.jsonl'))
    agents = sorted(projects.glob('*/*/subagents/**/*.jsonl'))
    # A case that goes on from a saved conversation leaves only the trace.
    if not main and (trace := home / 'out/trace.jsonl').is_file():
        main = [trace]
    return {f'main-{n}' if n else 'main': path for n, path in enumerate(main)} | {f'agent-{n}': path for n, path in enumerate(agents, 1)}


def outcome(path: Path) -> tuple[str, dict[str, str]]:
    """The last answer in the transcript PATH, and the last text of each file that its agent wrote."""
    answer, files = '', {}
    for line in path.read_text().splitlines():
        entry = json.loads(line)
        message = entry.get('message')
        if entry.get('type') != 'assistant' or not isinstance(message, dict) or not isinstance(message.get('content'), list):
            continue
        for block in message['content']:
            if block.get('type') == 'text' and block['text'].strip():
                answer = block['text']
            elif block.get('type') == 'tool_use' and block.get('name') == 'Write':
                files[block['input'].get('file_path', '')] = block['input'].get('content', '')
    return answer, files


def conversation(path: Path) -> str:
    """The messages of the transcript PATH, one JSON object for each line."""
    lines = []
    for line in path.read_text().splitlines():
        entry = json.loads(line)
        if entry.get('type') not in ('user', 'assistant') or not isinstance(entry.get('message'), dict):
            continue
        content = entry['message'].get('content')
        if isinstance(content, list):
            content = [{key: value for key, value in block.items() if key != 'signature'} for block in content]
        lines.append(json.dumps({'role': entry['type'], 'content': content}, ensure_ascii=False))
    return '\n'.join(lines) + '\n'


def quote(text: str) -> str:
    """TEXT as a code block. In a code block, GitHub sends no notice for an `@name`."""
    fence = '`' * max(3, 1 + max((len(ticks) for ticks in re.findall('`+', text)), default=0))
    return f'{fence}text\n{text.rstrip()}\n{fence}\n'


def report(home: Path) -> str:
    parts = []
    for name, path in transcripts(home).items():
        answer, files = outcome(path)
        parts.append(f'## {name}\n\n{quote(answer)}')
        parts += [f'### {Path(file).name}\n\n{quote(text)}' for file, text in files.items()]
    return hide_paths('\n'.join(parts), home)


def remove(home: Path) -> None:
    """Remove the run directory HOME. The harness takes each permission from a part of it."""
    if not RUN_DIRECTORY.fullmatch(home.name) or home.is_symlink():
        return
    for directory, names, _ in os.walk(home):
        for name in names:
            if not (Path(directory) / name).is_symlink():
                (Path(directory) / name).chmod(0o700)
    home.chmod(0o700)
    shutil.rmtree(home)


def summary(result: dict, reports: dict[tuple[str, int], str]) -> str:
    rows, failures = [], []
    for case in result['cases']:
        runs = case['arms']['with']
        perfect = sum(run['score'] == 1 for run in runs)
        cost = sum(run['costUsd'] + (run.get('judgeCostUsd') or 0) for run in runs)
        rows.append((case['aggregates']['score'], case['name'], f"| {case['name']} | {case['aggregates']['score']:.2f} | {perfect} of {len(runs)} | ${cost:.2f} |"))
        for number, run in enumerate(runs, 1):
            if run['score'] == 1:
                continue
            lines = [f'### {case["name"]}, run {number}: {run["score"]:.2f}\n']
            lines += [f'- `{grader["name"]}`: `{grader["explanation"]}`' for grader in run['graders'] if not grader['passed']]
            if run.get('error'):
                lines.append(f'- error: `{run["error"]}`')
            text = reports.get((case['name'], number), '')
            if len(text) > REPORT_LIMIT:
                text = text[:REPORT_LIMIT] + f'\n[cut, see reports/{case["name"]}.{number}.md]'
            failures.append('\n'.join(lines) + (f'\n\n<details><summary>What the agents wrote</summary>\n\n{quote(text)}\n</details>\n' if text else '\n'))
    total = result['aggregates']
    head = f"{total['casesPassed']} of {total['casesTotal']} cases passed, for ${result['costUsd']:.2f}."
    if result.get('partial'):
        head += ' The run stopped before its end, so some runs are missing.'
    return '\n'.join([head, '', '| case | score | perfect runs | cost |', '|---|---|---|---|', *(row for _, _, row in sorted(rows)), '',
                      *(['## Runs with a failed grader', '', *failures] if failures else [])])


def main(results: Path, cases: Path = ROOT / 'evals') -> None:
    result = json.loads((results / 'aggregate-result.json').read_text())
    reports = {}
    for case in result['cases']:
        unread = False
        for number, run in enumerate(case['arms']['with'], 1):
            home, name = Path(run['tracePath']).parents[1] if run.get('tracePath') else None, f'{case["name"]}.{number}'
            if home is None or not home.is_dir():
                unread = True
                continue
            text = reports[case['name'], number] = report(home)
            (results / 'reports').mkdir(exist_ok=True)
            (results / 'reports' / f'{name}.md').write_text(f'# {case["name"]}, run {number}: {run["score"]:.2f}\n\n{text}')
            if run['score'] < 1:
                target = results / 'transcripts' / name
                target.mkdir(parents=True)
                for part, path in transcripts(home).items():
                    (target / f'{part}.jsonl').write_text(hide_paths(conversation(path), home))
            remove(home)
        # A run that goes on from `history.jsonl` writes its transcript beside that file, with the paths of this machine.
        for path in (cases / case['name']).glob('*.jsonl'):
            if SESSION_FILE.fullmatch(path.name):
                if unread:  # the file can be the only trace of a run that has no other one
                    print(f'kept, because a run of the case has no trace: {path}', file=sys.stderr)
                else:
                    path.unlink()
    (results / 'summary.md').write_text(summary(result, reports))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
