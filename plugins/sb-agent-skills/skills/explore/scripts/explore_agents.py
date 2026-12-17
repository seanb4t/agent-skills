#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Write the brief of each explore agent, and check what the agent returns. No model runs.

Commands:
  brief ROLE NAME          write the brief of an agent for the record NAME, and print two lines: `brief <path>` and
                           `message <path>`. The brief is the whole prompt. Save the final message of the agent, as it
                           is, to the second path
  check-output ROLE NAME   check the saved message, and print one line for each defect. The last line of a failed check
                           is `send back` the first time and `dropped` the second time

ROLE is `options` (with --choice C<n>) or `attacker`.

The files are in `runs/` beside the record: `<run>.brief.md`, `<run>.message.txt`, `<run>.run.json` with the state of the
run, and `<run>.json` with the output that passed. Only an output that passed has the last file. A new brief of the options
agent or the attacker starts a new run.

Exit status: 0 done, 1 a defect or a record that gives no brief, 2 a usage error or a file that cannot be read.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from explore_record import (  # noqa: E402
    Record, Refused, SKILLS, blank, load_module, read_record, record_path, squash, suite,
)

gate = load_module('evidence_gate', SKILLS / 'evidence-contract/scripts/evidence_gate.py')
reader = load_module('second_reader', SKILLS / 'second-opinion/scripts/second_reader.py')

GOALS = {
    'options': 'Find the best answers to the question below, from the problem alone.',
    'attacker': 'Show that a builder who follows the record below builds the wrong thing.',
}
RESTATED = {'question': '<the question in your own words>', 'constraints': ['<the id of each constraint>']}
MEASUREMENTS = ['<what to measure, and what depends on it>']
# The form that a brief shows. `schema_of` makes the schema of the output from the same object.
FORMS = {
    'options': {'restated': RESTATED, 'options': [
        {'id': 'O1', 'answer': '<the answer>', 'assumes': ['<what must be true>'], 'undo': '<the cost to undo it later>',
         'sources': ['<https link, path:line, or unverified>'], 'rules_out': '<what rules it out>'}],
        'measurements': MEASUREMENTS},
    'attacker': {'status': 'DONE', 'restated': RESTATED, 'findings': [
        {'id': 'ATTACK-1', 'severity': 'blocker|major|minor|nit', 'confidence': 'CONFIRMED|PLAUSIBLE', 'path': '<file>',
         'line': 1, 'row': '<the id of the row, or the heading of a section with no ids>', 'claim': '<what is wrong>',
         'scenario': '<what happens, step by step>', 'evidence': '<the quoted text>', 'refute': '<what proves it wrong>'}],
        'guesses': ['<what a builder has to guess>'], 'do_nothing': '<the best case for doing nothing>',
        'measurements': MEASUREMENTS},
}
OPTIONAL = ('measurements',)


# ------------------------------------------------------------------ briefs

def brief(role: str, question: str, constraints: list[tuple[str, str]], read: list[str]) -> str:
    """The prompt of an agent: its goal, the question, the constraints, what it reads, and the output form."""
    listed = '\n'.join(f'- {ident}: {text}' for ident, text in constraints) or 'None.'
    return '\n\n'.join(['## Goal', GOALS[role], '## Question', question, '## Constraints', listed, '## Read', *read,
                        '## Output', f'```json\n{json.dumps(FORMS[role], indent=2)}\n```']) + '\n'


def words(text: str) -> str:
    """TEXT as lower-case words with one space around each, so that a search finds whole words."""
    return f' {" ".join(re.findall(r"\w+", text.lower()))} '


def record_question(record: Record) -> str:
    question = record.problem().get('Question', '')
    if blank(question):
        raise Refused('the record has no text after Question: in ## Problem', 1)
    return question


def attacker_brief(record: Record, path: Path, root: Path) -> str:
    return brief('attacker', record_question(record), record.constraints(), [f'The repository: {root}', f'The record: {path}'])


def options_brief(record: Record, choice: str, root: Path) -> str:
    """The brief of the options agent. Raises Refused when a fact or a constraint holds the text of an answer."""
    record_question(record)
    row = next((row for row in record.rows('Choices') if row['id'] == choice), None)
    if row is None or blank(row['question']):
        raise Refused(f'the record has no question for the choice {choice}', 1)
    answers = [words(text) for text in (row['answer'], *(option['option'] for option in record.rows('Options')))
               if not blank(text)]
    facts = [(fact['id'], f'{fact["fact"]} (source: {fact["source"]})') for fact in record.rows('Facts')]
    for ident, text in (*facts, *record.constraints()):
        if any(answer in words(text) for answer in answers):
            raise Refused(f'{ident} holds the text of an answer, and the options agent must not know one; word it without '
                          'the answer', 1)
    listed = '\n'.join(f'- {text}' for _, text in facts) or 'None.'
    return brief('options', row['question'], record.constraints(),
                 [f'The repository: {root}', 'Do not read `openspec/changes/`.', f'The facts:\n\n{listed}'])


# ------------------------------------------------------------------ outputs

def schema_of(form) -> dict:
    """The JSON schema of a form: each key is there, and each value has the type of the form. `a|b` in a text that is no
    placeholder lists the only words."""
    if isinstance(form, dict):
        return {'type': 'object', 'required': [key for key in form if key not in OPTIONAL],
                'properties': {key: schema_of(value) for key, value in form.items()}}
    if isinstance(form, list):
        return {'type': 'array', 'items': schema_of(form[0])}
    if isinstance(form, int):
        return {'type': 'integer'}
    return {'type': 'string', **({'enum': form.split('|')} if '|' in form and not form.startswith('<') else {})}


def output_of(message: str) -> dict | None:
    """The last JSON object of the message that has `restated`, with or without a code fence."""
    try:
        found = [value for value in gate.balanced_objects(message) if 'restated' in value]
    except RecursionError:
        return None
    return found[-1] if found else None


def empty_texts(value, where: str) -> list[str]:
    """One message for each text in VALUE that says nothing."""
    if isinstance(value, str):
        return [f'{where} is empty'] if blank(value) else []
    items = value.items() if isinstance(value, dict) else enumerate(value) if isinstance(value, list) else ()
    return [problem for key, item in items for problem in empty_texts(item, f'{where}.{key}')]


def repeated(ids: list[str]) -> list[str]:
    return sorted({ident for ident in ids if ids.count(ident) > 1})


def restated_defects(output: dict, constraints: list[str]) -> list[str]:
    restated = output['restated']
    found = ['restated.question is empty'] if blank(restated['question']) else []
    found += [f'restated.constraints does not name {ident}' for ident in constraints if ident not in restated['constraints']]
    return found + [f'restated.constraints names {ident}, and the brief does not hold it'
                    for ident in restated['constraints'] if ident not in constraints]


def options_defects(output: dict, run: dict) -> list[str]:
    options = output['options']
    found = [] if 2 <= len(options) <= 4 else [f'there are {len(options)} options, and there must be two to four']
    found += [f'two options have the id {ident}' for ident in repeated([option['id'] for option in options])]
    for number, option in enumerate(options, 1):
        name = option['id'] if not blank(option['id']) else f'option {number}'
        found += [f'{name}: {key} is empty' for key in ('assumes', 'sources') if not option[key]]
        found += empty_texts(option, name)
    return found


def attacker_defects(output: dict, run: dict) -> list[str]:
    found = gate.report_defects(output)
    for finding in output['findings']:
        name = finding['id']
        if not re.fullmatch(r'ATTACK-\d+', name):
            found.append(f'{name}: the id must be ATTACK-<n>')
        if blank(finding['scenario']):
            found.append(f'{name}: scenario is empty')
        if finding['row'].removeprefix('## ') not in run['rows']:
            found.append(f'{name}: the record has no row {finding["row"]!r}')
    return found + empty_texts(output['guesses'], 'guesses') + empty_texts(output['do_nothing'], 'do_nothing')


CHECKS = {'options': options_defects, 'attacker': attacker_defects}


def output_defects(role: str, output: dict | None, run: dict) -> list[str]:
    if output is None:
        return ['the message holds no JSON object with the key restated']
    schema = schema_of(FORMS[role])
    if role == 'attacker':  # the line of a finding can be null, and report_defects reads it
        del schema['properties']['findings']['items']['properties']['line']
        schema['properties']['findings']['items']['required'].remove('line')
        schema['properties']['status'] = {'type': 'string'}
    found = reader.schema_errors(output, schema, 'output')
    return found or restated_defects(output, run['constraints']) + CHECKS[role](output, run)


# ------------------------------------------------------------------ runs

@dataclass(frozen=True)
class Run:
    """The files of one run of an agent."""
    directory: Path
    name: str

    def path(self, suffix: str) -> Path:
        return self.directory / f'{self.name}.{suffix}'

    def start(self, text: str, **state) -> None:
        self.directory.mkdir(parents=True, exist_ok=True)
        for suffix in ('json', 'message.txt'):
            self.path(suffix).unlink(missing_ok=True)
        self.path('brief.md').write_text(text, encoding='utf-8')
        self.save({'failed': 0, **state})
        print(f'brief {self.path("brief.md")}\nmessage {self.path("message.txt")}')

    def save(self, state: dict) -> None:
        self.path('run.json').write_text(json.dumps(state, indent=2) + '\n', encoding='utf-8')

    def state(self) -> dict:
        try:
            return json.loads(self.path('run.json').read_text(encoding='utf-8'))
        except (OSError, ValueError):
            raise Refused(f'the run {self.name} has no brief; write it with the command brief') from None


def check_output(role: str, run: Run) -> int:
    state = run.state()
    if run.path('json').exists():
        raise Refused(f'the output of {run.name} passed its check already')
    if state['failed'] >= 2:
        print('dropped')
        return 1
    try:
        message = run.path('message.txt').read_text(encoding='utf-8')
    except (OSError, ValueError) as error:
        raise Refused(f'the message cannot be read: {error}') from None
    output = output_of(message)
    found = output_defects(role, output, state)
    if not found:
        run.path('json').write_text(json.dumps(output, indent=2) + '\n', encoding='utf-8')
        print(run.path('json'))
        return 0
    run.save(state | {'failed': state['failed'] + 1})
    for defect in found:
        print(squash(defect))
    print('dropped' if state['failed'] else 'send back')
    return 1


# ------------------------------------------------------------------ commands

def run_of(args, directory: Path) -> Run:
    if args.role == 'options':
        if not re.fullmatch(r'C\d+', args.choice or ''):
            raise Refused('the role options needs --choice C<n>')
        return Run(directory, f'options-{args.choice}')
    return Run(directory, args.role)


def write_brief(args, path: Path, run: Run) -> int:
    record, root = Record(read_record(path)), Path.cwd().resolve()
    constraints = [ident for ident, _ in record.constraints()]
    if args.role == 'options':
        run.start(options_brief(record, args.choice, root), constraints=constraints)
    else:
        run.start(attacker_brief(record, path, root), constraints=constraints,
                  rows=sorted(record.row_ids() | set(record.titles)))
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--state-dir', type=Path, default=suite.STATE, help='where the records are (default %(default)s)')
    commands = parser.add_subparsers(dest='command', required=True)
    for command, text in (('brief', 'write the brief of an agent'), ('check-output', 'check the message of an agent')):
        sub = commands.add_parser(command, help=text)
        sub.add_argument('role', choices=tuple(FORMS))
        sub.add_argument('name')
        sub.add_argument('--choice', help='the id of the choice that the options agent answers')
    args = parser.parse_args(argv)
    try:
        path = record_path(args.state_dir, Path.cwd(), args.name)
        read_record(path)
        run = run_of(args, path.parent / 'runs')
        return write_brief(args, path, run) if args.command == 'brief' else check_output(args.role, run)
    except (Refused, OSError, subprocess.SubprocessError) as error:
        print(f'explore_agents: {error}', file=sys.stderr)
        return getattr(error, 'code', 2)


if __name__ == '__main__':
    sys.exit(main())
