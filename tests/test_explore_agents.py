"""explore_agents.py: the briefs of the explore agents, the checks of their outputs, and the debate."""

from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).parents[1]
SCRIPT = ROOT / 'plugins/sb-agent-skills/skills/explore/scripts/explore_agents.py'
spec = importlib.util.spec_from_file_location('explore_agents', SCRIPT)
ea = importlib.util.module_from_spec(spec)
sys.modules['explore_agents'] = ea
spec.loader.exec_module(ea)

RECORD = """---
name: shelf-log
mode: full
status: open
recall: done
options-agent: pending
attacker: pending
---
# Exploration: shelf-log

## Problem

Question: How does a reader find a book on a shelf?

Why: Two readers looked for an hour.

If nothing is done: They ask the owner each time.

- K1: The tool runs on one laptop.
- K2: The log is a text file.

## Parts

- The log

## Facts

| id | fact | source |
|---|---|---|
| F1 | The owner can give a shelf another title | shelf.py:12 |

## Assumptions

| id | assumption | if false | status | evidence | memory |
|---|---|---|---|---|---|
| A1 | Nobody relabels a shelf | The log loses its rows | open | | |

## Choices

| id | question | answer | decided | hard | notice | shown |
|---|---|---|---|---|---|---|
| C1 | How does a row point at its shelf? | With a random number | agent | yes | no | no |

## Options

| choice | option | depends on | source |
|---|---|---|---|
| C1 | With a random number | none | https://example.com/numbers |
| C1 | By the label on the wood | A1 | https://example.com/labels |
| C1 | By room and position | A1 | https://example.com/rooms |

## Prior art

| id | problem | verdict | queries | sources | reason |
|---|---|---|---|---|---|
| P1 | Keep a log | borrow | append only log | https://example.com/log | the form is enough |

## Objections

None.
"""
RESTATED = {'question': 'How can a row name a shelf?', 'constraints': ['K1', 'K2']}
OPTION = {'id': 'O1', 'answer': 'A counter', 'assumes': ['one writer'], 'undo': 'rewrite each row',
          'sources': ['unverified'], 'rules_out': 'two writers'}
FINDING = {'id': 'ATTACK-1', 'severity': 'major', 'confidence': 'PLAUSIBLE', 'path': 'explore.md', 'line': None,
           'row': 'A1', 'claim': 'a label changes', 'scenario': 'the owner paints the shelf, and the rows point nowhere',
           'evidence': 'A1 is open', 'refute': 'a rule that forbids a new label'}


def options_output(count=2, **changes):
    return {'restated': RESTATED, 'options': [OPTION | {'id': f'O{n}'} | changes for n in range(1, count + 1)]}


def attacker_output(*findings, **changes):
    return {'status': 'DONE', 'restated': RESTATED, 'findings': list(findings), 'guesses': [],
            'do_nothing': 'the owner knows each shelf'} | changes


class AgentCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.state, self.repo = self.tmp / 'state', self.tmp / 'repo'
        self.repo.mkdir()
        for args in (['init', '-q'], ['remote', 'add', 'origin', 'git@github.com:o/r.git']):
            subprocess.run(['git', '-C', str(self.repo), *args], check=True, capture_output=True)
        self.home = self.state / 'explore/github.com/o/r/shelf-log'
        self.home.mkdir(parents=True)
        self.record = self.home / 'explore.md'
        self.record.write_text(RECORD)
        self.runs = self.home / 'runs'

    def run_script(self, *args, env=None):
        result = subprocess.run([sys.executable, str(SCRIPT), '--state-dir', str(self.state), *map(str, args)],
                                cwd=self.repo, capture_output=True, text=True, timeout=60, env={**os.environ, **(env or {})})
        self.assertNotIn('Traceback', result.stderr)
        return result.returncode, result.stdout, result.stderr

    def brief(self, *args):
        code, out, err = self.run_script('brief', *args)
        self.assertEqual(code, 0, err)
        brief, message = (Path(line.split(' ', 1)[1]) for line in out.splitlines())
        return brief.read_text(), message

    def check(self, args, message, output):
        message.write_text(output if isinstance(output, str) else json.dumps(output))
        code, out, _ = self.run_script('check-output', *args)
        return code, out.splitlines()

    def edit(self, old, new):
        text = self.record.read_text()
        self.assertEqual(text.count(old), 1, old)
        self.record.write_text(text.replace(old, new))


OPTIONS = ('options', 'shelf-log', '--choice', 'C1')
ATTACKER = ('attacker', 'shelf-log')


class BriefTests(AgentCase):
    def test_the_brief_of_the_attacker(self):
        text, _ = self.brief(*ATTACKER)
        for part in (ea.GOALS['attacker'], f'The record: {self.record}', f'The repository: {self.repo}',
                     'K1: The tool runs on one laptop.', 'K2: The log is a text file.', '"ATTACK-1"', '"do_nothing"'):
            self.assertIn(part, text)

    def test_options_brief_holds_no_design(self):
        text, _ = self.brief(*OPTIONS)
        self.assertIn('How does a row point at its shelf?', text)
        self.assertIn('The owner can give a shelf another title', text)
        record = ea.Record(RECORD)
        cells = [cell for title in ('Options', 'Assumptions', 'Prior art') for row in record.rows(title) for cell in row.values()]
        for cell in [*cells, *(row['answer'] for row in record.rows('Choices'))]:
            if cell not in ('', 'none', 'open'):
                with self.subTest(cell):
                    self.assertNotIn(cell.lower(), text.lower())
        self.assertNotIn(str(self.state), text)
        self.assertNotIn('explore.md', text)

    def test_a_fact_or_a_constraint_that_names_an_answer(self):
        for place, ident in (('The owner can give a shelf another title', 'F1'), ('The log is a text file.', 'K2')):
            for answer in ('with a  random number', 'By the label on the wood', 'by room and position'):
                with self.subTest(ident=ident, answer=answer):
                    self.record.write_text(RECORD)
                    self.edit(place, f'Rows point {answer}, as today')
                    code, _, err = self.run_script('brief', *OPTIONS)
                    self.assertEqual(code, 1)
                    self.assertIn(ident, err)
                    self.assertFalse(self.runs.exists())

    def test_a_part_of_a_word_is_no_answer(self):
        self.edit('By room and position', 'title')
        self.edit('another title', 'other titles')
        self.brief(*OPTIONS)

    def test_a_record_with_no_question(self):
        self.edit('Question: How does a reader find a book on a shelf?', 'Question:')
        for args in (ATTACKER, OPTIONS):
            with self.subTest(args[0]):
                self.assertEqual(self.run_script('brief', *args)[0], 1)
                self.assertFalse(self.runs.exists())

    def test_a_choice_that_the_record_does_not_hold(self):
        self.assertEqual(self.run_script('brief', 'options', 'shelf-log', '--choice', 'C9')[0], 1)
        for choice in ('../x', ''):
            self.assertEqual(self.run_script('brief', 'options', 'shelf-log', '--choice', choice)[0], 2)
        self.assertEqual(self.run_script('brief', 'options', 'shelf-log')[0], 2)
        self.assertFalse(self.runs.exists())


class OutputTests(AgentCase):
    def passes(self, args, output):
        _, message = self.brief(*args)
        code, lines = self.check(args, message, output)
        self.assertEqual(code, 0, lines)
        return json.loads(Path(lines[-1]).read_text())

    def fails(self, args, output, *words):
        _, message = self.brief(*args)
        code, lines = self.check(args, message, output)
        self.assertEqual((code, lines[-1]), (1, 'send back'), lines)
        for word in words:
            self.assertIn(word, '\n'.join(lines))

    def test_an_object_with_and_without_a_fence(self):
        for args, output in ((OPTIONS, options_output()), (ATTACKER, attacker_output(FINDING))):
            for message in (json.dumps(output), f'Here it is.\n\n```json\n{json.dumps(output, indent=2)}\n```\nDone {{}}.'):
                with self.subTest(args[0]):
                    self.assertEqual(self.passes(args, message), output)

    def test_a_message_with_no_object(self):
        for message in ('', 'I am done.', '{"options": []}', '[1]', '{"restated": ', '{"a":' * 2000):
            with self.subTest(message[:20]):
                self.fails(OPTIONS, message, 'restated')

    def test_the_restated_task(self):
        for args, output in ((OPTIONS, options_output()), (ATTACKER, attacker_output())):
            for restated, word in (({'question': ' ', 'constraints': ['K1', 'K2']}, 'question'),
                                   ({'question': 'x', 'constraints': ['K1']}, 'K2'),
                                   ({'question': 'x', 'constraints': ['K1', 'K2', 'K3']}, 'K3'),
                                   ({'constraints': ['K1', 'K2']}, 'question'), ('x', 'restated')):
                with self.subTest(role=args[0], word=word):
                    self.fails(args, output | {'restated': restated}, word)

    def test_the_number_of_options(self):
        for count in (2, 4):
            self.passes(OPTIONS, options_output(count))
        for count in (0, 1, 5):
            self.fails(OPTIONS, options_output(count), f'{count} options')

    def test_an_option_with_an_empty_part(self):
        for key, value in (('assumes', []), ('assumes', ['']), ('sources', []), ('answer', ''), ('undo', ' '), ('rules_out', '')):
            with self.subTest(key=key, value=value):
                self.fails(OPTIONS, options_output(**{key: value}), 'O1', key)
        missing = options_output()
        missing['options'][0] = {key: value for key, value in OPTION.items() if key != 'undo'}
        self.fails(OPTIONS, missing, 'undo')
        self.fails(OPTIONS, options_output(id='O7'), 'O7')

    def test_a_report_with_no_objection(self):
        self.passes(ATTACKER, attacker_output())
        self.fails(ATTACKER, attacker_output(do_nothing=''), 'do_nothing')
        self.fails(ATTACKER, {key: value for key, value in attacker_output().items() if key != 'guesses'}, 'guesses')

    def test_an_objection_with_a_wrong_part(self):
        for change, word in (({'scenario': ''}, 'scenario'), ({'row': 'A9'}, 'A9'), ({'row': ''}, 'row'),
                             ({'id': 'SEC-1'}, 'SEC-1'), ({'severity': 'high'}, 'severity'), ({'evidence': ''}, 'evidence'),
                             ({'line': 0}, 'line'), ({'claim': 'I am 90% sure'}, 'percentage')):
            with self.subTest(change):
                self.fails(ATTACKER, attacker_output(FINDING | change), word)
        self.fails(ATTACKER, attacker_output(FINDING, FINDING), 'ATTACK-1', 'more than once')

    def test_the_rows_that_an_objection_can_name(self):
        for row in ('K1', 'F1', 'A1', 'C1', 'P1', 'Parts', '## Parts'):
            with self.subTest(row):
                self.passes(ATTACKER, attacker_output(FINDING | {'row': row}))


class RunTests(AgentCase):
    def test_the_second_failure_drops_the_run(self):
        _, message = self.brief(*OPTIONS)
        self.assertEqual(self.check(OPTIONS, message, 'x')[1][-1], 'send back')
        code, lines = self.check(OPTIONS, message, 'x')
        self.assertEqual((code, lines[-1]), (1, 'dropped'))
        code, lines = self.check(OPTIONS, message, options_output())
        self.assertEqual((code, lines), (1, ['dropped']))
        self.assertFalse((self.runs / 'options-C1.json').exists())

    def test_a_corrected_output(self):
        _, message = self.brief(*OPTIONS)
        self.check(OPTIONS, message, options_output(1))
        code, lines = self.check(OPTIONS, message, options_output())
        self.assertEqual((code, lines), (0, [str(self.runs / 'options-C1.json')]))

    def test_a_new_brief_starts_a_new_run(self):
        _, message = self.brief(*OPTIONS)
        self.check(OPTIONS, message, options_output())
        self.assertEqual(self.check(OPTIONS, message, 'x')[0], 2)
        self.assertTrue((self.runs / 'options-C1.json').exists())
        self.brief(*OPTIONS)
        self.assertFalse((self.runs / 'options-C1.json').exists())
        self.assertFalse(message.exists())
        self.assertEqual(self.check(OPTIONS, message, 'x')[1][-1], 'send back')

    def test_a_check_with_no_brief_or_no_message(self):
        self.assertEqual(self.run_script('check-output', *ATTACKER)[0], 2)
        self.brief(*ATTACKER)
        self.assertEqual(self.run_script('check-output', *ATTACKER)[0], 2)


MOTION = {'question': 'Which form does the log have?', 'sides': {'A': 'A text file', 'B': 'A database'},
          'constraints': [{'id': 'K1', 'text': 'No server.'}, {'id': 'K2', 'text': 'One laptop.'}],
          'criteria': [{'id': 'W1', 'text': 'It is fast', 'weight': 60}, {'id': 'W2', 'text': 'A person can repair it', 'weight': 40}],
          'margin': 0.25, 'recommended': 'A'}


def opening(side, count=2, **changes):
    return {'restated': RESTATED, 'claims': [{'id': f'{side}-{n}', 'claim': f'claim {side}-{n}', 'evidence': 'a run', 'source': 'log.py:1'}
                                             for n in range(1, count + 1)],
            'weak_point': f'weak point of {side}', 'concede_if': 'a run says no'} | changes


def answer(claim, word='concede', evidence='', reason=''):
    return {'claim': claim, 'answer': word, 'evidence': evidence, 'reason': reason}


def rebuttal(*answers, **changes):
    return {'restated': RESTATED, 'answers': list(answers)} | changes


def score(low, high=None, claims=('A-1',), reason='why'):
    return {'low': low, 'high': low if high is None else high, 'claims': list(claims), 'reason': reason}


def sheet(*rows):
    """A sheet with the scores of A and B for W1, W2 and so on."""
    return {'restated': RESTATED, 'scores': [{'criterion': f'W{n}', 'A': a, 'B': b} for n, (a, b) in enumerate(rows, 1)]}


class DebateCase(AgentCase):
    """A-1 is disputed and unresolved, A-2 is conceded, B-1 is disputed and struck, B-2 is not relevant."""

    def motion(self, motion=None, *args, text=None):
        path = self.tmp / 'motion.json'
        path.write_text(text or json.dumps(motion or MOTION))
        return self.run_script('debate', 'shelf-log', path, *args)

    def args(self, role, side=None):
        return (role, 'shelf-log', '--debate', '1', *(('--side', side) if side else ()))

    @property
    def room(self):
        return self.runs / 'debate-1'

    def give(self, role, output, side=None):
        args = self.args(role, side)
        _, message = self.brief(*args)
        return self.check(args, message, output)

    def openings(self):
        self.assertEqual(self.motion()[0], 0)
        for side in 'AB':
            self.assertEqual(self.give('opening', opening(side), side)[0], 0)

    def rebuttals(self):
        self.openings()
        for side, output in (('A', rebuttal(answer('B-1', 'dispute', 'a run'), answer('B-2', 'not-relevant', reason='no criterion'))),
                             ('B', rebuttal(answer('A-1', 'dispute', 'a run'), answer('A-2')))):
            self.assertEqual(self.give('rebuttal', output, side)[0], 0)

    def marks(self, *marks):
        (self.room / 'marks.json').write_text(json.dumps(
            [{'claim': claim, 'mark': mark, 'evidence': 'a run'} for claim, mark in marks]))

    def marked(self):
        self.rebuttals()
        self.marks(('A-1', 'unresolved'), ('B-1', 'struck'))


class MotionTests(DebateCase):
    def test_a_debate_gets_the_next_number(self):
        for number in (1, 2):
            code, out, err = self.motion()
            self.assertEqual((code, out), (0, f'{self.runs / f"debate-{number}"}\n'), err)

    def weights(self, *weights):
        return MOTION | {'criteria': [{'id': f'W{n}', 'text': 'x', 'weight': weight} for n, weight in enumerate(weights, 1)]}

    def test_wrong_weights(self):
        for weights, word in (((50, 40), '90'), ((110, -10), 'W2'), ((87.5, 12.5), 'W2'), ((99, True), 'W2'),
                              ((100, float('nan')), 'W2'), ((100, 0), 'W2'), ((100, '0'), 'W2'), ((), '0')):
            with self.subTest(weights):
                code, out, _ = self.motion(self.weights(*weights))
                self.assertEqual(code, 1)
                self.assertIn(word, out)
                self.assertFalse(self.runs.exists())

    def test_the_margin(self):
        for margin in ('0', '-0.25', '0.005', '4.01', '0.255', 'true', 'NaN', 'Infinity', '"0.25"', 'null', '1e99999'):
            with self.subTest(margin):
                code, out, _ = self.motion(text=json.dumps(MOTION).replace('0.25', margin))
                self.assertEqual(code, 1)
                self.assertIn('margin', out)
        for margin in ('0.01', '0.29', '4', '4.00', '1'):
            with self.subTest(margin):
                self.assertEqual(self.motion(text=json.dumps(MOTION).replace('0.25', margin))[0], 0)

    def test_a_motion_with_a_wrong_part(self):
        for change, word in (({'question': ''}, 'question'), ({'sides': {'A': 'x'}}, 'B'), ({'recommended': 'C'}, 'recommended'),
                             ({'constraints': [{'id': 'X1', 'text': 'x'}]}, 'X1'), ({'favorite': 'A'}, 'favorite'),
                             ({'criteria': MOTION['criteria'] * 2}, 'W1')):
            with self.subTest(change):
                code, out, _ = self.motion(MOTION | change)
                self.assertEqual(code, 1)
                self.assertIn(word, out)
        self.assertEqual(self.motion(text='{')[0], 2)

    def test_a_motion_that_changes_before_the_first_opening(self):
        self.motion()
        self.assertEqual(self.motion(MOTION | {'margin': 0.5}, '--debate', '1')[0], 0)
        self.assertIn('0.5', (self.room / 'motion.json').read_text())
        self.assertEqual(self.motion(MOTION, '--debate', '7')[0], 2)

    def test_a_motion_that_changes_after_an_opening(self):
        self.marked()
        self.give('arbiter', sheet((score(3), score(2)), (score(3), score(2))))
        self.assertEqual(self.motion(MOTION | {'margin': 0.5}, '--debate', '1')[0], 1)
        path = self.room / 'motion.json'
        path.write_text(path.read_text().replace('60', '61').replace('40', '39'))
        for command in (['brief', *self.args('opening', 'B')], ['check-output', *self.args('opening', 'B')],
                        ['brief', *self.args('rebuttal', 'A')], ['brief', *self.args('arbiter')],
                        ['check-output', *self.args('arbiter')], ['ruling', 'shelf-log', '--debate', '1']):
            with self.subTest(command):
                code, out, err = self.run_script(*command)
                self.assertEqual((code, out), (1, ''))
                self.assertIn('the motion changed', err)


class OpeningTests(DebateCase):
    def test_the_number_of_claims(self):
        for count in (1, 5):
            self.motion()
            self.assertEqual(self.give('opening', opening('A', count), 'A')[0], 0)
            shutil.rmtree(self.runs)
        self.motion()
        for count in (0, 6):
            code, lines = self.give('opening', opening('A', count), 'A')
            self.assertEqual(code, 1)
            self.assertIn(f'{count} claims', lines[0])

    def test_an_opening_with_a_wrong_part(self):
        self.motion()
        claim = opening('A')['claims'][0]
        for change, word in (({'weak_point': ''}, 'weak_point'), ({'concede_if': ' '}, 'concede_if'),
                             ({'claims': [claim | {'id': 'B-1'}]}, 'B-1'), ({'claims': [claim, claim]}, 'A-1'),
                             ({'claims': [claim | {'evidence': ''}]}, 'A-1.evidence'), ({'claims': [claim | {'source': ''}]}, 'A-1.source')):
            with self.subTest(change):
                code, lines = self.give('opening', opening('A', **change), 'A')
                self.assertEqual(code, 1)
                self.assertIn(word, '\n'.join(lines))

    def test_the_brief_of_one_side_does_not_hold_the_other_opening(self):
        self.motion()
        self.give('opening', opening('A'), 'A')
        text, _ = self.brief(*self.args('opening', 'B'))
        for part in ('claim A-1', 'weak point of A', 'opening-A', str(self.state), 'recommend'):
            self.assertNotIn(part, text)
        for part in ('Your side: B', 'A database', 'W1 (weight 60): It is fast', 'K2: One laptop.'):
            self.assertIn(part, text)

    def test_a_checked_opening_stays(self):
        self.motion()
        self.give('opening', opening('A'), 'A')
        self.assertEqual(self.run_script('brief', *self.args('opening', 'A'))[0], 2)
        self.assertTrue((self.room / 'opening-A.json').exists())


class RebuttalTests(DebateCase):
    def test_a_rebuttal_needs_both_openings(self):
        self.motion()
        self.give('opening', opening('A'), 'A')
        _, message = self.brief(*self.args('opening', 'B'))
        for _ in range(2):
            self.check(self.args('opening', 'B'), message, 'x')
        for side in 'AB':
            code, _, err = self.run_script('brief', *self.args('rebuttal', side))
            self.assertEqual(code, 1)
            self.assertIn('opening-B', err)

    def test_the_brief_holds_the_other_opening(self):
        self.openings()
        text, _ = self.brief(*self.args('rebuttal', 'A'))
        self.assertIn('claim B-1', text)
        self.assertNotIn('claim A-1', text)
        self.assertNotIn('recommend', text)

    def test_each_claim_gets_one_answer(self):
        self.openings()
        one, two = answer('B-1'), answer('B-2')
        for output, word in ((rebuttal(one), 'B-2'), (rebuttal(one, one, two), 'B-1 has two'), (rebuttal(one, two, answer('A-6')), 'A-6'),
                             (rebuttal(one, two, claims=[{'id': 'A-6'}]), 'A-6'), (rebuttal(one, answer('B-2', 'dispute')), 'evidence'),
                             (rebuttal(one, answer('B-2', 'not-relevant', 'x')), 'reason'), (rebuttal(one, answer('B-2', 'agree')), 'agree')):
            with self.subTest(word):
                code, lines = self.give('rebuttal', output, 'A')
                self.assertEqual(code, 1)
                self.assertIn(word, '\n'.join(lines))
        self.assertEqual(self.give('rebuttal', rebuttal(one, two), 'A')[0], 0)


class ArbiterTests(DebateCase):
    def test_a_disputed_claim_needs_one_mark(self):
        self.rebuttals()
        both = (('A-1', 'upheld'), ('B-1', 'struck'))
        for marks, word in (((), 'A-1'), ((('A-1', 'upheld'),), 'B-1'), ((*both, ('A-1', 'struck')), 'A-1 has two'),
                            ((*both, ('A-2', 'struck')), 'A-2'), ((*both, ('B-2', 'struck')), 'B-2'), ((*both, ('A-9', 'struck')), 'A-9'),
                            ((('A-1', 'true'), ('B-1', 'struck')), 'true')):
            with self.subTest(marks):
                self.marks(*marks)
                code, _, err = self.run_script('brief', *self.args('arbiter'))
                self.assertEqual(code, 1)
                self.assertIn(word, err)
        (self.room / 'marks.json').write_text(json.dumps([{'claim': claim, 'mark': mark, 'evidence': ''} for claim, mark in both]))
        self.assertEqual(self.run_script('brief', *self.args('arbiter'))[0], 1)

    def test_the_brief_does_not_say_which_side_the_session_recommends(self):
        self.marked()
        text, _ = self.brief(*self.args('arbiter'))
        self.assertNotIn('recommend', text)
        for part in ('claim A-1', 'claim B-2', 'weak point of A', 'no criterion', '"mark": "struck"', 'W2 (weight 40)'):
            self.assertIn(part, text)

    def test_a_sheet_with_a_wrong_score(self):
        self.marked()
        good = (score(3, claims=['A-2']), score(2, claims=['none']))
        _, message = self.brief(*self.args('arbiter'))
        bad = [(score(value, claims=['A-2']), 'integer') for value in (0, 6, 3.5, True, float('nan'))]
        bad += [(score(4, 3), 'above'), (score(2, 4, ['A-2']), 'no unresolved'), (score(2, claims=['B-1']), 'B-1 is struck'),
                (score(2, claims=['A-7']), 'A-7'), (score(2, claims=[]), 'cites no claim'), (score(2, claims=['none'], reason=''), 'reason'),
                (score(2, claims=['none', 'A-2']), 'none and'), ({'claims': ['A-2'], 'reason': 'x'}, 'integer')]
        for wrong, word in bad:
            with self.subTest(wrong):
                self.brief(*self.args('arbiter'))
                code, lines = self.check(self.args('arbiter'), message, sheet(good, (score(3, claims=['A-2']), wrong)))
                self.assertEqual(code, 1)
                self.assertTrue(lines[0].startswith('W2 B: '), lines)
                self.assertIn(word, lines[0])
        for rows, word in (((good,), 'W2'), ((good, good, good), 'W3')):
            self.brief(*self.args('arbiter'))
            self.assertIn(word, self.check(self.args('arbiter'), message, sheet(*rows))[1][0])
        self.brief(*self.args('arbiter'))
        self.assertEqual(self.check(self.args('arbiter'), message, sheet(good, (score(1, 5), score(5, claims=['B-2']))))[0], 0)


class ClaimTests(DebateCase):
    def claims(self, answers=None):
        """The printed lines, with a judge that gives ANSWERS in turn and is then unavailable, or with no judge."""
        judge = self.tmp / 'judge'
        (self.tmp / 'answers').write_text(json.dumps(answers or []))
        judge.write_text(f"""#!{sys.executable}
import json, pathlib, sys
path = pathlib.Path({str(self.tmp / 'answers')!r})
left = json.loads(path.read_text())
if not left:
    print('JUDGE_UNAVAILABLE (timeout)')
    sys.exit(3)
path.write_text(json.dumps(left[1:]))
with open({str(self.tmp / 'states')!r}, 'a') as states:
    states.write(sys.stdin.read())
print(json.dumps({{'probability': left[0], 'cost_usd': 0.001}}))
""")
        judge.chmod(0o755)
        code, out, err = self.run_script('claims', 'shelf-log', '--debate', '1',
                                         env={'SB_AGENT_SKILLS_JUDGE': '' if answers is None else str(judge)})
        self.assertEqual(code, 0, err)
        return out.splitlines()

    def test_the_weakest_claim_comes_first(self):
        self.rebuttals()
        self.assertEqual(self.claims([0.9, 0.2]), ['B-1 0.20 claim B-1', 'A-1 0.90 claim A-1', 'judge: 2 questions, 0.002 USD'])

    def test_each_disputed_claim_is_there_with_no_answer(self):
        self.rebuttals()
        self.assertEqual(self.claims(), ['A-1 - claim A-1', 'B-1 - claim B-1', 'judge not configured'])
        self.assertEqual(self.claims([0.9]), ['A-1 0.90 claim A-1', 'B-1 - claim B-1',
                                             'judge: 1 questions, 0.001 USD, stopped: judge unavailable (timeout)'])

    def test_a_login_in_a_link_does_not_reach_the_judge(self):
        self.rebuttals()
        path, word = self.room / 'opening-A.json', 'hunter2hunter2'
        output = json.loads(path.read_text())
        output['claims'][0]['evidence'] = f'https://reader:{word}@example.com/log'
        path.write_text(json.dumps(output))
        self.claims([0.9, 0.2])
        states = (self.tmp / 'states').read_text()
        self.assertIn('Claim: claim A-1', states)
        self.assertNotIn(word, states)


class RulingTests(DebateCase):
    def result(self, a, b, margin='0.25'):
        """The ruling for the totals A and B, each a (low, high) pair times 100, from one hundred criteria of the weight 1."""
        def spread(total):
            return [total // 100 + (n < total % 100) for n in range(100)]
        columns = [spread(total) for total in (*a, *b)]
        motion = {'criteria': [{'id': f'W{n}', 'weight': 1} for n in range(100)], 'margin': ea.Decimal(margin)}
        rows = {'scores': [{'criterion': f'W{n}', 'A': score(columns[0][n], columns[1][n]), 'B': score(columns[2][n], columns[3][n])}
                           for n in range(100)]}
        result, totals = ea.ruling_of(motion, rows)
        self.assertEqual(totals, {'A': a, 'B': b})
        return result

    CASES = (((400, 400), (340, 340), '0.25', 'A'), ((375, 375), (350, 350), '0.25', 'A'), ((374, 374), (350, 350), '0.25', 'tie'),
             ((300, 400), (340, 340), '0.25', 'test-first'), ((329, 329), (300, 300), '0.29', 'A'), ((328, 328), (300, 300), '0.29', 'tie'),
             ((340, 350), (340, 340), '0.25', 'tie'), ((340, 365), (340, 340), '0.25', 'test-first'), ((500, 500), (100, 100), '4', 'A'))

    def test_the_totals_decide(self):
        for a, b, margin, wanted in self.CASES:
            with self.subTest(a=a, b=b, margin=margin):
                self.assertEqual(self.result(a, b, margin), wanted)

    def test_ruling_is_symmetric(self):
        for a, b, margin, _ in self.CASES:
            with self.subTest(a=a, b=b, margin=margin):
                result = self.result(a, b, margin)
                self.assertEqual(self.result(a, b, margin), result)
                self.assertEqual(self.result(b, a, margin), {'A': 'B', 'B': 'A'}.get(result, result))

    def ruling(self, *rows):
        self.marked()
        self.assertEqual(self.give('arbiter', sheet(*rows))[0], 0)
        code, out, err = self.run_script('ruling', 'shelf-log', '--debate', '1')
        self.assertEqual(code, 0, err)
        return out.splitlines()

    def test_the_printed_ruling(self):
        lines = self.ruling((score(1, claims=['none']), score(5, claims=['B-2'])), (score(3, claims=['A-2']), score(3, claims=['none'])))
        self.assertEqual(lines, ['ruling: B', 'A: 1.80 (A text file)', 'B: 4.20 (A database)', 'margin: 0.25',
                                 'strongest claim of A: A-2 claim A-2', 'the session recommended A'])

    def test_a_ruling_that_an_open_claim_decides(self):
        lines = self.ruling((score(2, 4), score(3, claims=['none'])), (score(3, claims=['A-2']), score(3, claims=['none'])))
        self.assertEqual(lines[0], 'ruling: test-first')
        self.assertIn('A: 2.40 to 3.60 (A text file)', lines)
        self.assertIn('unresolved: A-1', lines)

    def test_a_ruling_with_no_sheet(self):
        self.marked()
        self.assertEqual(self.run_script('ruling', 'shelf-log', '--debate', '1')[0], 1)


if __name__ == '__main__':
    unittest.main()
