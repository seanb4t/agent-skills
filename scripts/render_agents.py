#!/usr/bin/env -S uv run --quiet --no-config --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["pyyaml"]
# ///
"""Write the agent files of the plugin from agents/agents.yaml and agents/bodies/.

  render_agents.py           write each agent file, and remove a generated file that has no entry
  render_agents.py --check   write nothing: name each file that is stale, missing or extra

An entry with a `claude` block gives plugins/sb-agent-skills/agents/<name>.md, and an entry with a
`codex` block gives plugins/sb-agent-skills/codex-agents/<name>.toml. Both files of an agent hold the
same description and the same instructions.

Exit status: 0 the files are current, 1 --check found a difference, 2 the data cannot be read.
"""

import argparse
import json
from pathlib import Path
import sys

import yaml

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'agents/agents.yaml'
BODIES = ROOT / 'agents/bodies'
CLAUDE_DIR = ROOT / 'plugins/sb-agent-skills/agents'
CODEX_DIR = ROOT / 'plugins/sb-agent-skills/codex-agents'
ENTRY_KEYS = {'body', 'description', 'shared', 'claude', 'codex'}
# The settings that each block can hold, in the order in which the file holds them.
CLAUDE_KEYS = ('model', 'effort', 'omitClaudeMd', 'maxTurns', 'tools', 'skills', 'color')
CODEX_KEYS = ('model', 'model_reasoning_effort', 'sandbox_mode', 'features')
# A lens agent stops this number of turns before its turn limit.
STOP_MARGIN = 15


class DataError(Exception):
    """The agent data cannot be read. The message is the reason."""


def text(value):
    """Return VALUE as a quoted string that YAML and TOML both read."""
    return json.dumps(value, ensure_ascii=False)


def load(data=DATA, bodies=BODIES):
    """Return the agents of DATA, name to entry, with the text of each body and shared file."""
    try:
        agents = yaml.safe_load(data.read_text())['agents']
    except (OSError, yaml.YAMLError, KeyError, TypeError) as error:
        raise DataError(f'{data} cannot be read: {error}') from None
    for name, entry in agents.items():
        extra = set(entry) - ENTRY_KEYS
        extra |= set(entry.get('claude', {})) - set(CLAUDE_KEYS) | set(entry.get('codex', {})) - set(CODEX_KEYS)
        if extra:
            raise DataError(f'{name}: the keys {sorted(extra)} are not known')
        if 'claude' not in entry and 'codex' not in entry:
            raise DataError(f'{name}: the entry has no claude block and no codex block')
        for key in ('body', 'shared'):
            if key in entry:
                try:
                    entry[f'{key}_text'] = (bodies / entry[key]).read_text()
                except OSError as error:
                    raise DataError(f'{name}: {bodies / entry[key]} cannot be read: {error}') from None
        if 'body_text' not in entry:
            raise DataError(f'{name}: the entry names no body')
    return agents


def instructions(entry):
    body = entry['body_text']
    if 'shared_text' not in entry:
        return body
    body = body.removesuffix('\n') + '\n' + entry['shared_text'].removesuffix('\n')
    if 'maxTurns' in entry.get('claude', {}):
        turns = int(entry['claude']['maxTurns'])
        body += f'\n\nYour turn limit is {turns}. Your stop turn is {turns - STOP_MARGIN}.'
    return body + '\n'


def claude_file(name, entry):
    """Return the text of the Claude Code agent file of the agent NAME."""
    block = entry['claude']
    lines = ['---', f'name: {name}', f'description: {text(entry["description"])}']
    for key in CLAUDE_KEYS:
        if key not in block:
            continue
        value = block[key]
        if key == 'tools':
            lines.append(f'tools: {", ".join(value)}')
        elif key == 'skills':
            lines += ['skills:', *(f'  - {skill}' for skill in value)]
        elif isinstance(value, bool):
            lines.append(f'{key}: {str(value).lower()}')
        else:
            lines.append(f'{key}: {value}')
    return '\n'.join([*lines, '---', '', instructions(entry)])


def codex_file(name, entry):
    """Return the text of the Codex agent file of the agent NAME."""
    block = entry['codex']
    lines = [f'name = {text(name)}', f'description = {text(entry["description"])}']
    lines += [f'{key} = {text(block[key])}' for key in CODEX_KEYS[:3] if key in block]
    lines.append(f'developer_instructions = {text(instructions(entry))}')
    if 'features' in block:
        lines += ['', '[features]', *(f'{key} = {str(bool(value)).lower()}' for key, value in block['features'].items())]
    return '\n'.join(lines) + '\n'


def expected(agents):
    """Return path to text for each file that the agents give."""
    files = {}
    for name, entry in agents.items():
        if 'claude' in entry:
            files[CLAUDE_DIR / f'{name}.md'] = claude_file(name, entry)
        if 'codex' in entry:
            files[CODEX_DIR / f'{name}.toml'] = codex_file(name, entry)
    return files


def differences(files):
    """Return one line for each file that is missing, stale or extra on the disk."""
    lines = []
    for path, content in sorted(files.items()):
        if not path.is_file():
            lines.append(f'missing: {path.relative_to(ROOT)}')
        elif path.read_text() != content:
            lines.append(f'stale: {path.relative_to(ROOT)}')
    for directory, pattern in ((CLAUDE_DIR, '*.md'), (CODEX_DIR, '*.toml')):
        lines += [f'extra: {path.relative_to(ROOT)}' for path in sorted(directory.glob(pattern)) if path not in files]
    return lines


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--check', action='store_true', help='write nothing, and exit 1 for a difference')
    args = parser.parse_args(argv)
    try:
        files = expected(load())
    except DataError as error:
        print(f'render_agents: {error}', file=sys.stderr)
        return 2
    lines = differences(files)
    if args.check:
        for line in lines:
            print(line)
        return 1 if lines else 0
    for path, content in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
    for line in lines:
        if line.startswith('extra: '):
            (ROOT / line.removeprefix('extra: ')).unlink()
    print(f'render_agents: {len(files)} files')
    return 0


if __name__ == '__main__':
    sys.exit(main())
