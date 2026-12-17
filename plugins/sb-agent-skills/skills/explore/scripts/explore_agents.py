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

  debate NAME MOTION       check the motion in the JSON file MOTION, start a debate with it, and print its directory. With
                           --debate N, replace the motion of debate N before its first opening passed
  claims NAME --debate N   print each disputed claim as `<id> <probability> <claim>`, and the claim whose evidence the judge
                           trusts least comes first. With no answer of a judge, the probability is `-`
  ruling NAME --debate N   compute the ruling from the checked sheet of the arbiter

ROLE is `options` (with --choice C<n>), `attacker`, `opening` or `rebuttal` (with --debate N --side A|B), or `arbiter` (with
--debate N). The order of a debate is: `debate`, both openings, both rebuttals, the marks, the arbiter, `ruling`.

A motion is {"question": "", "sides": {"A": "", "B": ""}, "constraints": [{"id": "K1", "text": ""}], "criteria": [{"id": "W1",
"text": "", "weight": 60}], "margin": 0.25, "recommended": "A"}. The weights add up to 100, the margin is 0.01 to 4.00, and
`recommended` is A, B or none. Before the brief of the arbiter, the session writes `marks.json` in the directory of the
debate: [{"claim": "A-1", "mark": "upheld", "evidence": ""}] with one mark for each disputed claim, and `upheld`, `struck` or
`unresolved` as the mark.

The files are in `runs/` beside the record, and those of a debate in `runs/debate-<n>/`: `<run>.brief.md`, `<run>.message.txt`, `<run>.run.json` with the state of the
run, and `<run>.json` with the output that passed. Only an output that passed has the last file. A new brief of the options
agent or the attacker starts a new run. A debate keeps each output that passed.

Exit status: 0 done, 1 a defect or a record that gives no brief, 2 a usage error or a file that cannot be read.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from explore_record import (  # noqa: E402
    Record, Refused, SKILLS, ask_each, blank, load_module, read_record, record_path, squash, suite,
)

gate = load_module('evidence_gate', SKILLS / 'evidence-contract/scripts/evidence_gate.py')
reader = load_module('second_reader', SKILLS / 'second-opinion/scripts/second_reader.py')

GOALS = {
    'options': 'Find the best answers to the question below, from the problem alone.',
    'attacker': 'Show that a builder who follows the record below builds the wrong thing.',
    'opening': 'Make the strongest honest case for your side of the motion below.',
    'rebuttal': 'Answer each claim of the other side from your own research.',
    'arbiter': 'Decide which side of the debate below the checked claims support.',
}
RESTATED = {'question': '<the question in your own words>', 'constraints': ['<the id of each constraint>']}
MEASUREMENTS = ['<what to measure, and what depends on it>']
SCORE = {'low': 1, 'high': 1, 'claims': ['<claim id>'], 'reason': '<why>'}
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
    'opening': {'restated': RESTATED, 'claims': [
        {'id': '<the letter of your side>-1', 'claim': '<one statement that a check can prove wrong>',
         'evidence': '<the quoted text or output>', 'source': '<https link or path:line>'}],
        'weak_point': '<the best point against your own side>', 'concede_if': '<the evidence that makes you give up>',
        'measurements': MEASUREMENTS},
    'rebuttal': {'restated': RESTATED, 'answers': [
        {'claim': '<the id of a claim of the other side>', 'answer': 'concede|dispute|not-relevant',
         'evidence': '<for dispute: what shows that the claim is wrong>', 'reason': '<for not-relevant: why>'}],
        'measurements': MEASUREMENTS},
    'arbiter': {'restated': RESTATED, 'scores': [{'criterion': '<the id of the criterion>', 'A': SCORE, 'B': SCORE}]},
}
OPTIONAL = ('measurements',)
SIDES = ('A', 'B')
MARKS = ('upheld', 'struck', 'unresolved')
MOTION = {'question': '', 'sides': {'A': '', 'B': ''}, 'constraints': [{'id': '', 'text': ''}],
          'criteria': [{'id': '', 'text': ''}], 'recommended': 'A|B|none'}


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


def motion_brief(role: str, motion: dict, root: Path, read: list[str]) -> str:
    """A brief of a debate. It never says which side the session recommends."""
    criteria = '\n'.join(f'- {row["id"]} (weight {row["weight"]}): {row["text"]}' for row in motion['criteria'])
    sides = '\n'.join(f'- {side}: {motion["sides"][side]}' for side in SIDES)
    return brief(role, motion['question'], [(row['id'], row['text']) for row in motion['constraints']],
                 [f'The repository: {root}', f'The sides:\n\n{sides}', f'The criteria:\n\n{criteria}', *read])


def shown(title: str, value) -> str:
    return f'{title}:\n\n```json\n{json.dumps(value, indent=2)}\n```'


def opening_brief(motion: dict, side: str, root: Path) -> str:
    return motion_brief('opening', motion, root, [f'Your side: {side}'])


def rebuttal_brief(motion: dict, side: str, opening: dict, root: Path) -> str:
    return motion_brief('rebuttal', motion, root, [f'Your side: {side}', shown('The opening of the other side', opening)])


def arbiter_brief(motion: dict, openings: dict, rebuttals: dict, marks: list[dict], root: Path) -> str:
    """OPENINGS and REBUTTALS are the checked outputs by side."""
    forms = [shown(f'The {name} of side {side}', outputs[side]) for name, outputs in (('opening', openings), ('rebuttal', rebuttals))
             for side in SIDES]
    return motion_brief('arbiter', motion, root, [*forms, shown('The marks of the disputed claims', marks)])


# ------------------------------------------------------------------ the debate

def number_of(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def read_json(path: Path, decimal=float):
    """The JSON value of a file. DECIMAL makes the value of each decimal from its text."""
    try:
        return json.loads(path.read_text(encoding='utf-8'), parse_float=decimal)
    except (OSError, ValueError, RecursionError) as error:
        raise Refused(f'{path} cannot be read: {error}') from None


def motion_defects(motion) -> list[str]:
    found = reader.schema_errors(motion, schema_of(MOTION), 'motion')
    if found:
        return found
    known = {*MOTION, 'margin'}
    found = [f'the motion has an unknown key {key}' for key in motion if key not in known]
    found += [problem for key in ('question', 'sides', 'constraints', 'criteria')
              for problem in empty_texts(motion[key], key)]
    for key, letter in (('constraints', 'K'), ('criteria', 'W')):
        ids = [row['id'] for row in motion[key]]
        found += [f'the id {ident!r} in {key} must be {letter}<n>' for ident in ids if not re.fullmatch(rf'{letter}\d+', ident)]
        found += [f'two {key} have the id {ident}' for ident in repeated(ids)]
    weights = {row['id']: row.get('weight') for row in motion['criteria']}
    wrong = [ident for ident, weight in weights.items() if not number_of(weight) or weight < 1]
    found += [f'{ident}: the weight {weights[ident]} is no integer of 1 or more' for ident in wrong]
    if not wrong and not found and sum(weights.values()) != 100:
        found.append(f'the weights add up to {sum(weights.values())}, and must add up to 100')
    margin = motion.get('margin')
    if not (number_of(margin) or isinstance(margin, Decimal)) or not Decimal('0.01') <= margin <= 4 or margin * 100 % 1:
        found.append(f'the margin {margin} must be 0.01 to 4.00, with two decimal places at most')
    return found


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def debate(runs: Path, source: Path, number: int | None) -> int:
    motion = read_json(source, Decimal)
    found = motion_defects(motion)
    for defect in found:
        print(squash(defect))
    if found:
        return 1
    if number is None:
        used = [int(path.name[7:]) for path in runs.glob('debate-*') if path.name[7:].isdigit()]
        number = max(used, default=0) + 1
        directory = runs / f'debate-{number}'
        directory.mkdir(parents=True)
    else:
        directory = debate_dir(runs, number)
        if any((directory / f'opening-{side}.json').exists() for side in SIDES):
            raise Refused(f'the debate {number} has an opening, so its motion stays; start a new debate', 1)
    text = source.read_bytes()
    (directory / 'motion.json').write_bytes(text)
    (directory / 'motion.sha256').write_text(hashlib.sha256(text).hexdigest() + '\n', encoding='utf-8')
    print(directory)
    return 0


def debate_dir(runs: Path, number: int | None) -> Path:
    if number is None:
        raise Refused('this command needs --debate N')
    directory = runs / f'debate-{number}'
    if not (directory / 'motion.sha256').is_file():
        raise Refused(f'there is no debate {number}; start one with the command debate')
    return directory


def motion_of(directory: Path) -> dict:
    motion = directory / 'motion.json'
    if not motion.is_file() or digest(motion) != (directory / 'motion.sha256').read_text(encoding='utf-8').strip():
        raise Refused(f'the motion changed: {motion}', 1)
    return read_json(motion, Decimal)


def passed(directory: Path, name: str) -> dict:
    """An output that passed its check. Raises Refused for each other one."""
    path = directory / f'{name}.json'
    if not path.is_file():
        raise Refused(f'the output {name} did not pass its check', 1)
    return read_json(path)


def claim_marks(openings: dict, rebuttals: dict, marks) -> dict[str, str]:
    """The mark of each claim. A conceded claim is upheld, and one that the other side called not relevant stands. Raises Refused
    for a disputed claim with no mark, and for a mark of another claim."""
    problems = reader.schema_errors(marks, schema_of([{'claim': '', 'mark': '|'.join(MARKS), 'evidence': ''}]), 'marks')
    if problems:
        raise Refused('; '.join(problems), 1)
    answers = {answer['claim']: answer['answer'] for side in SIDES for answer in rebuttals[side]['answers']}
    found = {claim['id']: {'concede': 'upheld', 'not-relevant': 'not-relevant'}.get(answers[claim['id']])
             for side in SIDES for claim in openings[side]['claims']}
    ids = [row['claim'] for row in marks]
    problems = [f'{ident} is disputed and has no mark' for ident, mark in found.items() if mark is None and ident not in ids]
    problems += [f'{ident} has two marks' for ident in repeated(ids)]
    problems += [f'{ident} is no disputed claim' for ident in ids if found.get(ident, '') is not None]
    problems += [f'the mark of {row["claim"]} has no evidence' for row in marks if blank(row['evidence'])]
    if problems:
        raise Refused('; '.join(problems), 1)
    return found | {row['claim']: row['mark'] for row in marks}


SUPPORTS = 'Does this evidence show that this claim is true?'


def claims(directory: Path, judge: Path | None) -> int:
    motion_of(directory)
    openings = {side: passed(directory, f'opening-{side}') for side in SIDES}
    disputed = {answer['claim'] for side in SIDES for answer in passed(directory, f'rebuttal-{side}')['answers']
                if answer['answer'] == 'dispute'}
    rows = sorted((claim for side in SIDES for claim in openings[side]['claims'] if claim['id'] in disputed),
                  key=lambda claim: (claim['id'][0], int(claim['id'][2:])))
    found, line = ask_each([(claim['id'], SUPPORTS, [f'Claim: {claim["claim"]}', f'Evidence: {claim["evidence"]}'])
                            for claim in rows], judge)
    for claim in sorted(rows, key=lambda claim: found.get(claim['id'], 2)):
        probability = f'{found[claim["id"]]:.2f}' if claim['id'] in found else '-'
        print(f'{claim["id"]} {probability} {squash(claim["claim"])}')
    print(line)
    return 0


def shown_total(low: int, high: int) -> str:
    return f'{low / 100:.2f}' if low == high else f'{low / 100:.2f} to {high / 100:.2f}'


def ruling_of(motion: dict, sheet: dict) -> tuple[str, dict[str, tuple[int, int]]]:
    """The winner, `test-first` or `tie`, and the low and the high total of each side, times 100."""
    weights = {row['id']: row['weight'] for row in motion['criteria']}
    totals = {side: tuple(sum(weights[row['criterion']] * row[side][end] for row in sheet['scores']) for end in ('low', 'high'))
              for side in SIDES}
    margin = int(motion['margin'] * 100)
    pairs = (('A', 'B'), ('B', 'A'))
    winner = next((side for side, other in pairs if totals[side][0] - totals[other][1] >= margin), None)
    if winner:
        return winner, totals
    return 'test-first' if any(totals[side][1] - totals[other][0] >= margin for side, other in pairs) else 'tie', totals


def cited_weight(motion: dict, sheet: dict) -> dict[str, int]:
    """For each claim, the sum of the weights of the criteria that cite it."""
    weights = {row['id']: row['weight'] for row in motion['criteria']}
    found: dict[str, int] = {}
    for row in sheet['scores']:
        for claim in {claim for side in SIDES for claim in row[side]['claims']} - {'none'}:
            found[claim] = found.get(claim, 0) + weights[row['criterion']]
    return found


def ruling(directory: Path) -> int:
    motion, sheet = motion_of(directory), passed(directory, 'sheet')
    marks = Run(directory, 'sheet').state()['marks']
    result, totals = ruling_of(motion, sheet)
    weight = cited_weight(motion, sheet)
    print(f'ruling: {result}')
    for side in SIDES:
        print(f'{side}: {shown_total(*totals[side])} ({motion["sides"][side]})')
    print(f'margin: {motion["margin"]}')
    if result == 'test-first':
        print(f'unresolved: {", ".join(sorted(claim for claim in weight if marks[claim] == "unresolved"))}')
    for side in SIDES:
        if side == result:
            continue
        claims = [claim for claim in passed(directory, f'opening-{side}')['claims'] if marks[claim['id']] != 'struck']
        best = max(claims, key=lambda claim: weight.get(claim['id'], 0), default=None)
        print(f'strongest claim of {side}: ' + (f'{best["id"]} {squash(best["claim"])}' if best else 'none stands'))
    side = motion['recommended']
    print('the session recommended ' + (side if side in SIDES else 'no side'))
    return 0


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


def opening_defects(output: dict, run: dict) -> list[str]:
    claims, side = output['claims'], run['side']
    found = [] if 1 <= len(claims) <= 5 else [f'there are {len(claims)} claims, and there must be one to five']
    found += [f'two claims have the id {ident}' for ident in repeated([claim['id'] for claim in claims])]
    found += [f'{claim["id"]!r}: the id must be {side}-<n>' for claim in claims if not re.fullmatch(rf'{side}-\d+', claim['id'])]
    found += [problem for claim in claims for problem in empty_texts(claim, claim['id'])]
    return found + [f'{key} is empty' for key in ('weak_point', 'concede_if') if blank(output[key])]


def rebuttal_defects(output: dict, run: dict) -> list[str]:
    answers = output['answers']
    ids = [answer['claim'] for answer in answers]
    found = [f'there is no answer to {ident}' for ident in run['claims'] if ident not in ids]
    found += [f'{ident} has two answers' for ident in repeated(ids)]
    found += [f'{ident} is no claim of the other side' for ident in ids if ident not in run['claims']]
    new = output.get('claims') if isinstance(output.get('claims'), list) else []
    found += [f'a rebuttal makes no new claim: {claim.get("id") if isinstance(claim, dict) else claim}' for claim in new]
    for answer in answers:
        for word, key in (('dispute', 'evidence'), ('not-relevant', 'reason')):
            if answer['answer'] == word and blank(answer[key]):
                found.append(f'{answer["claim"]}: {word} needs the key {key}')
    return found


def arbiter_defects(output: dict, run: dict) -> list[str]:
    marks = run['marks']
    ids = [row['criterion'] for row in output['scores']]
    found = [f'there is no score for {ident}' for ident in run['criteria'] if ident not in ids]
    found += [f'{ident} has two scores' for ident in repeated(ids)]
    found += [f'the motion has no criterion {ident}' for ident in ids if ident not in run['criteria']]
    for row in output['scores']:
        for side in SIDES:
            score, name = row[side], f'{row["criterion"]} {side}'
            low, high, cited = score.get('low'), score.get('high'), score['claims']
            if not all(number_of(value) and 1 <= value <= 5 for value in (low, high)):
                found.append(f'{name}: a score is an integer from 1 to 5')
            elif low > high:
                found.append(f'{name}: the low score {low} is above the high score {high}')
            elif low < high and not any(marks.get(claim) == 'unresolved' for claim in cited):
                found.append(f'{name}: the scores {low} and {high} differ, and the score cites no unresolved claim')
            if not cited:
                found.append(f'{name}: the score cites no claim; write none, with the reason')
            if blank(score['reason']):
                found.append(f'{name}: reason is empty')
            for claim in cited:
                if claim == 'none' and len(cited) > 1:
                    found.append(f'{name}: the score cites none and a claim')
                elif claim != 'none' and claim not in marks:
                    found.append(f'{name}: the debate has no claim {claim}')
                elif marks.get(claim) == 'struck':
                    found.append(f'{name}: the claim {claim} is struck')
    return found


CHECKS = {'options': options_defects, 'attacker': attacker_defects, 'opening': opening_defects, 'rebuttal': rebuttal_defects,
          'arbiter': arbiter_defects}


def output_defects(role: str, output: dict | None, run: dict) -> list[str]:
    if output is None:
        return ['the message holds no JSON object with the key restated']
    schema = schema_of(FORMS[role])
    if role == 'attacker':  # the line of a finding can be null, and report_defects reads it
        del schema['properties']['findings']['items']['properties']['line']
        schema['properties']['findings']['items']['required'].remove('line')
        schema['properties']['status'] = {'type': 'string'}
    if role == 'arbiter':  # arbiter_defects reads the two scores, so that a defect names the criterion
        for side in SIDES:
            score = schema['properties']['scores']['items']['properties'][side]
            score['required'] = ['claims', 'reason']
            del score['properties']['low'], score['properties']['high']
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
    if role not in ('options', 'attacker'):
        motion_of(run.directory)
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
    if args.role in ('opening', 'rebuttal', 'arbiter'):
        directory = debate_dir(directory, args.debate)
        if args.role == 'arbiter':
            return Run(directory, 'sheet')
        if args.side not in SIDES:
            raise Refused(f'the role {args.role} needs --side A or --side B')
        return Run(directory, f'{args.role}-{args.side}')
    if args.role == 'options':
        if not re.fullmatch(r'C\d+', args.choice or ''):
            raise Refused('the role options needs --choice C<n>')
        return Run(directory, f'options-{args.choice}')
    return Run(directory, args.role)


def write_debate_brief(args, run: Run) -> int:
    motion, root = motion_of(run.directory), Path.cwd().resolve()
    if run.path('json').exists():
        raise Refused(f'the output of {run.name} passed its check already; start a new debate')
    state = {'constraints': [row['id'] for row in motion['constraints']]}
    if args.role == 'opening':
        run.start(opening_brief(motion, args.side, root), **state, side=args.side)
        return 0
    openings = {side: passed(run.directory, f'opening-{side}') for side in SIDES}
    if args.role == 'rebuttal':
        other = openings['B' if args.side == 'A' else 'A']
        run.start(rebuttal_brief(motion, args.side, other, root), **state, claims=[claim['id'] for claim in other['claims']])
        return 0
    rebuttals = {side: passed(run.directory, f'rebuttal-{side}') for side in SIDES}
    path = run.directory / 'marks.json'
    marks = read_json(path) if path.exists() else []
    run.start(arbiter_brief(motion, openings, rebuttals, marks, root), **state, marks=claim_marks(openings, rebuttals, marks),
              criteria=[row['id'] for row in motion['criteria']])
    return 0


def write_brief(args, path: Path, run: Run) -> int:
    if args.role not in ('options', 'attacker'):
        return write_debate_brief(args, run)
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
        sub.add_argument('--debate', type=int, help='the number of the debate')
        sub.add_argument('--side', choices=SIDES, help='the side that the agent argues')
    sub = commands.add_parser('debate', help='start a debate')
    sub.add_argument('name')
    sub.add_argument('motion', type=Path, help='the JSON file of the motion')
    sub.add_argument('--debate', type=int, help='the number of a debate with no opening, to replace its motion')
    sub = commands.add_parser('claims', help='print the disputed claims in the order to check them')
    sub.add_argument('name')
    sub.add_argument('--debate', type=int, required=True, help='the number of the debate')
    sub.add_argument('--judge', type=Path, help=f'the judge command (default ${suite.JUDGE_VARIABLE})')
    sub = commands.add_parser('ruling', help='compute the ruling of a debate')
    sub.add_argument('name')
    sub.add_argument('--debate', type=int, required=True, help='the number of the debate')
    args = parser.parse_args(argv)
    try:
        path = record_path(args.state_dir, Path.cwd(), args.name)
        read_record(path)
        runs = path.parent / 'runs'
        if args.command == 'debate':
            return debate(runs, args.motion, args.debate)
        if args.command == 'claims':
            return claims(debate_dir(runs, args.debate), args.judge)
        if args.command == 'ruling':
            return ruling(debate_dir(runs, args.debate))
        run = run_of(args, runs)
        return write_brief(args, path, run) if args.command == 'brief' else check_output(args.role, run)
    except (Refused, OSError, subprocess.SubprocessError) as error:
        print(f'explore_agents: {error}', file=sys.stderr)
        return getattr(error, 'code', 2)


if __name__ == '__main__':
    sys.exit(main())
