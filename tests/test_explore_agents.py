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

    def run_script(self, *args):
        result = subprocess.run([sys.executable, str(SCRIPT), '--state-dir', str(self.state), *map(str, args)],
                                cwd=self.repo, capture_output=True, text=True, timeout=60, env=dict(os.environ))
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


if __name__ == '__main__':
    unittest.main()
