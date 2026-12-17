"""explore_record.py: the record of an exploration, where it lives, and the rules of its check.

Most cases start from READY, a full record with no defect, or from SHORT, a short one, and change one thing.
"""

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
SCRIPT = ROOT / 'plugins/sb-agent-skills/skills/explore/scripts/explore_record.py'
TEMPLATE = ROOT / 'plugins/sb-agent-skills/schemas/spec-driven-reviewed/templates/explore.md'
spec = importlib.util.spec_from_file_location('explore_record', SCRIPT)
er = importlib.util.module_from_spec(spec)
sys.modules['explore_record'] = er
spec.loader.exec_module(er)
GIT_ENV = {f'GIT_{who}_{key}': value for who in ('AUTHOR', 'COMMITTER')
           for key, value in (('NAME', 'test'), ('EMAIL', 'noreply@github.com'))}
GITHUB_TOKEN = 'ghp' + '_' + 'a1B2c3D4e5F6' * 3
BAD_NAMES = ('../x', 'Shelf-Log', '-x', '')

PROBLEM = """## Problem

Question: How does a reader find a book on a shelf?

Why: Two readers looked for an hour.

If nothing is done: They ask the owner each time.

- K1: The tool runs on one laptop.
"""
ASSUMPTIONS = """## Assumptions

| id | assumption | if false | status | evidence | memory |
|---|---|---|---|---|---|
| A1 | A shelf keeps its name | The log loses its rows | accepted | the owner said so | 3f7bwtegdq |
| A2 | A shelf holds 200 books | The list is slow | tested | `count` printed 180 | |
"""
CHOICES = """## Choices

| id | question | answer | decided | hard | notice | shown |
|---|---|---|---|---|---|---|
| C1 | How does a row name its shelf? | By an id | operator | yes | no | yes |
| C2 | Which order does the list have? | By title | agent | no | yes | yes |
| C3 | Which module holds the parser? | shelf.py | agent | no | no | no |
"""
OPTIONS = """## Options

| choice | option | depends on | source |
|---|---|---|---|
| C1 | By an id | none | https://example.com/ids |
| C1 | By the name | A1 | shelf.py |
| C1 | By the name and the room | A1, A2 | shelf.py |
"""
STORED = """## Stored names

| id | name | renamed | moved | copied | merged | made again |
|---|---|---|---|---|---|---|
| N1 | A shelf | the id stays | the id stays | a copy gets a new id | not supported: two shelves never become one | a new id |
"""
PRIOR = """## Prior art

| id | problem | verdict | queries | sources | reason |
|---|---|---|---|---|---|
| P1 | Keep a log | borrow | append only log | https://example.com/log | the form is enough |
| P2 | Sort titles | build | sort titles with articles | | the nearest one needs a server |
"""
WALKTHROUGH = """## Walkthrough

- The reader types `shelf find Emma`. It prints `Room 2, shelf 4`.
"""
RISKS = """## Risks

| id | risk | outcome | evidence |
|---|---|---|---|
| R1 | The laptop stops in a write | tested | `kill -9` in a write left a whole log |
"""
OBJECTIONS = """## Objections

| id | against | claim | answer | evidence | shown |
|---|---|---|---|---|---|
| O1 | C1 | A copy has the same id | fixed | N1 says that a copy gets a new id | yes |
| O2 | C3 | The module is large | refuted | it has 90 lines | no |
"""
ATTACK = """## Attack

| check | looked at | found |
|---|---|---|
| premise | A1, C1, N1 | O1 |
| old-data | shelf.py | none |
| evidence | each assumption | none |
| cells | C2, C3 | O2 |
| undecided | the walkthrough | none |
| unasked | Parts | none |
| prior-art | P1, P2 | none |
| contradiction | each row | none |
"""
TRIGGERS = """## Triggers

| trigger | answer | reason |
|---|---|---|
| stores | no | nothing is stored |
| adds | no | it changes one function |
| hard | no | a later change can undo each choice |
| visible | no | no output changes |
| breaks | no | nothing goes away |
"""
OPEN = '## Not yet specified\n\nNone.\n'
READY = '\n'.join((
    '---\nname: shelf-log\nmode: full\nstatus: ready\nrecall: done\noptions-agent: done\n---\n'
    '# Exploration: shelf-log\n', PROBLEM, '## Parts\n\n- The log\n- The command `find`\n',
    '## Facts\n\n| id | fact | source |\n|---|---|---|\n| F1 | The tool reads one file | shelf.py |\n',
    ASSUMPTIONS, CHOICES, OPTIONS, STORED, PRIOR, WALKTHROUGH, RISKS, ATTACK, OBJECTIONS, OPEN))
SHORT = '\n'.join((
    '---\nname: typo\nmode: short\nstatus: open\nrecall: done\n---\n# Exploration: typo\n', PROBLEM,
    '## Assumptions\n\nNone.\n',
    '## Choices\n\n| id | question | answer | decided | hard | notice | shown |\n|---|---|---|---|---|---|---|\n'
    '| C2 | Which function changes? | parse | agent | no | no | no |\n', TRIGGERS, OPEN))


class RecordCase(unittest.TestCase):
    def found(self, text, ready=True):
        return [defect.line() for defect in er.defects(text, ready)]

    def changed(self, text, old, new):
        self.assertEqual(text.count(old), 1, f'the record must hold this text one time: {old!r}')
        return text.replace(old, new)

    def one(self, text, rule, *words, ready=True):
        """The record has exactly one defect line. It starts with RULE and holds each of WORDS."""
        lines = self.found(text, ready)
        self.assertEqual(len(lines), 1, lines)
        self.assertTrue(lines[0].startswith(f'{rule} explore.md '), lines[0])
        for word in words:
            self.assertIn(word, lines[0])


class StructureTests(RecordCase):
    def test_the_records_of_the_tests_have_no_defect(self):
        self.assertEqual(self.found(READY), [])
        self.assertEqual(self.found(SHORT), [])

    def test_an_open_row_is_a_defect_only_of_a_ready_record(self):
        text = self.changed(SHORT, '| C2 | Which function changes? | parse |', '| C2 | Which function changes? | |')
        self.assertEqual(self.found(text, ready=False), [])
        self.one(text, 'table', 'C2', 'answer')

    def test_an_unknown_mode(self):
        for mode in ('mode: light', 'mode: Full', 'mode:', 'other: full'):
            with self.subTest(mode):
                self.one(self.changed(READY, 'mode: full', mode), 'mode', ready=False)

    def test_an_unknown_status(self):
        self.one(self.changed(READY, 'status: ready', 'status: done'), 'status', "'done'", ready=False)

    def test_a_missing_section(self):
        self.one(self.changed(READY, RISKS, ''), 'sections', '## Risks', ready=False)
        self.one(self.changed(SHORT, '## Assumptions\n\nNone.\n', ''), 'sections', '## Assumptions', ready=False)

    def test_an_empty_section(self):
        table = ASSUMPTIONS.split('| A1')[0]
        for body in ('## Assumptions\n', '## Assumptions\n\n<!-- A1, A2 -->\n', '## Assumptions\n\n<!-- A1 | x', table):
            with self.subTest(body):
                lines = self.found(self.changed(SHORT, '## Assumptions\n\nNone.\n', body), ready=False)
                self.assertTrue(any(line.startswith('sections explore.md ## Assumptions') for line in lines), lines)

    def test_a_heading_that_stands_twice(self):
        self.one(READY + '\n## Risks\n\nNone.\n', 'sections', '## Risks', '2 times', ready=False)

    def test_a_heading_in_a_code_block_is_no_section(self):
        text = self.changed(READY, RISKS, f'```\n{RISKS}```\n')
        self.assertIn('sections explore.md ## Risks a full record has this heading', self.found(text, ready=False))

    def test_the_problem_holds_its_three_texts(self):
        for label, text in (('Question', 'How does a reader find a book on a shelf?'), ('Why', 'Two readers looked for an hour.'),
                            ('If nothing is done', 'They ask the owner each time.')):
            with self.subTest(label):
                self.one(self.changed(READY, f'{label}: {text}', f'{label}:'), 'sections', '## Problem', f'{label}:', ready=False)

    def test_two_constraints_with_one_id(self):
        self.one(self.changed(READY, '- K1: The tool runs on one laptop.', '- K1: One laptop.\n- K1: No server.'), 'sections',
                 'K1', ready=False)


class TableTests(RecordCase):
    def test_a_row_with_too_few_cells(self):
        self.one(self.changed(READY, '| shelf.py | agent | no | no | no |', '| shelf.py | agent | no | no |'), 'table',
                 '## Choices', ready=False)

    def test_a_line_that_is_no_row(self):
        """A row with no pipe at its start is a row for GitHub, so a silent skip hides it."""
        self.one(self.changed(READY, '| R1 |', 'R0 | A risk | | |\n| R1 |'), 'table', '## Risks', 'R0', ready=False)

    def test_a_table_with_other_columns_or_no_rule_line(self):
        for old, new in (('| id | risk | outcome | evidence |', '| id | risk | evidence | outcome |'),
                         ('| id | risk | outcome | evidence |\n|---|---|---|---|\n', '| id | risk | outcome | evidence |\n')):
            with self.subTest(new):
                self.one(self.changed(READY, old, new), 'table', '## Risks', 'columns', ready=False)

    def test_a_cell_that_is_not_yes_or_no(self):
        for cell in ('maybe', '', 'Yes'):
            for number, column in enumerate(('hard', 'notice', 'shown')):
                cells = ['no', 'no', 'no']
                cells[number] = cell
                with self.subTest(cell=cell, column=column):
                    text = self.changed(READY, '| shelf.py | agent | no | no | no |', f'| shelf.py | agent | {" | ".join(cells)} |')
                    self.one(text, 'table', 'C3', column, ready=False)

    def test_a_word_that_the_column_does_not_know(self):
        for old, new, row, column in (('| agent | no | yes | yes |', '| claude | no | yes | yes |', 'C2', 'decided'),
                                      ('| tested | `count`', '| checked | `count`', 'A2', 'status'),
                                      ('| borrow |', '| copy |', 'P1', 'verdict'),
                                      ('| tested | `kill', '| checked | `kill', 'R1', 'outcome'),
                                      ('| refuted |', '| ignored |', 'O2', 'answer')):
            with self.subTest(column):
                lines = self.found(self.changed(READY, old, new), ready=False)
                self.assertEqual(len(lines), 1, lines)
                self.assertTrue(lines[0].startswith(f'table explore.md {row} the cell {column} '), lines[0])

    def test_an_id_of_another_form_and_an_id_that_stands_twice(self):
        self.one(self.changed(READY, '| A2 | A shelf holds', '| B2 | A shelf holds'), 'table', "'B2'", ready=False)
        self.one(self.changed(READY, '| C3 | Which module', '| C2 | Which module'), 'table', 'C2', 'two rows', ready=False)

    def test_an_escaped_pipe_stays_in_its_cell(self):
        self.assertEqual(self.found(self.changed(READY, '| By title |', r'| By title \| author |')), [])

    def test_a_ready_record_has_no_row_with_an_empty_text(self):
        for old, row, column in (('The tool reads one file', 'F1', 'fact'), ('A shelf holds 200 books', 'A2', 'assumption'),
                                 ('By title', 'C2', 'answer'), ('Keep a log', 'P1', 'problem'),
                                 ('The laptop stops in a write', 'R1', 'risk'), ('The module is large', 'O2', 'claim')):
            for cell in ('', '-', '<!-- text -->'):
                with self.subTest(row=row, cell=cell):
                    self.one(self.changed(READY, f'| {old} |', f'| {cell} |'), 'table', row, column)


class TriggerTests(RecordCase):
    def test_a_yes_needs_its_section(self):
        sections = {'stores': STORED, 'adds': PRIOR, 'hard': OPTIONS, 'visible': WALKTHROUGH, 'breaks': RISKS}
        for name, body in sections.items():
            text = self.changed(SHORT, f'| {name} | no |', f'| {name} | yes |').replace(OPEN, f'{ATTACK}\n{OBJECTIONS}\n{OPEN}')
            heading = body.split('\n')[0]
            with self.subTest(name):
                self.one(text, 'triggers', name, heading, ready=False)
                lines = self.found(self.changed(text, OPEN, f'{body}\n{OPEN}'), ready=False)
                self.assertEqual(lines, [])
                self.one(self.changed(text, OPEN, f'{heading}\n\nNone.\n\n{OPEN}'), 'triggers', name, heading)

    def test_a_missing_a_double_and_an_unknown_row(self):
        row = '| stores | no | nothing is stored |\n'
        self.one(self.changed(SHORT, row, ''), 'triggers', 'stores', ready=False)
        self.one(self.changed(SHORT, row, row * 2), 'triggers', 'stores', 'two rows', ready=False)
        self.one(self.changed(SHORT, row, row + '| other | no | x |\n'), 'triggers', 'other', ready=False)

    def test_an_answer_that_is_not_yes_or_no(self):
        for answer in ('', 'maybe', 'No'):
            with self.subTest(answer):
                self.one(self.changed(SHORT, '| adds | no |', f'| adds | {answer} |'), 'triggers', 'adds', ready=False)

    def test_a_no_with_no_reason(self):
        text = self.changed(SHORT, '| it changes one function |', '| |')
        self.assertEqual(self.found(text, ready=False), [])
        self.one(text, 'triggers', 'adds')

    def test_a_choice_that_contradicts_a_trigger(self):
        for cells, column, name in (('yes | no | yes', 'hard', 'hard'), ('no | yes | yes', 'notice', 'visible')):
            with self.subTest(column):
                self.one(self.changed(SHORT, '| agent | no | no | no |', f'| agent | {cells} |'), 'triggers', 'C2', column, name,
                         ready=False)


class ReadyTests(RecordCase):
    """Each rule of a ready record. The same text has no defect as an open record."""

    def ready_only(self, text, rule, *words):
        self.assertEqual(self.found(text, ready=False), [])
        self.one(text, rule, *words)

    def test_a_choice_that_nobody_showed(self):
        self.ready_only(self.changed(READY, '| By title | agent | no | yes | yes |', '| By title | agent | no | yes | no |'),
                        'unshown', 'C2')
        record = er.Record(self.changed(READY, '| By an id | operator | yes | no | yes |', '| By an id | agent | yes | no | no |'))
        self.assertEqual([defect.location for defect in er.choice_defects(record)], ['C1'])

    def test_a_choice_of_the_operator_needs_no_mark(self):
        text = self.changed(READY, '| By an id | operator | yes | no | yes |', '| By an id | operator | yes | yes | no |')
        self.assertEqual(self.found(text), [])

    def test_a_hard_choice_with_too_few_options(self):
        rows = [line for line in OPTIONS.splitlines(True) if line.startswith('| C1')]
        one = READY.replace(rows[1], '').replace(rows[2], '')
        self.ready_only(one, 'options', 'C1', 'has 1 options')
        self.ready_only(READY.replace(OPTIONS, '## Options\n\nNone.\n'), 'options', 'C1', 'has 0 options')
        self.assertEqual(self.found(READY.replace(rows[2], '')), [])

    def test_an_option_that_does_not_say_what_it_depends_on(self):
        for cell in ('', '-', '<!-- A1 -->'):
            with self.subTest(cell):
                self.ready_only(self.changed(READY, '| none | https://example.com/ids |', f'| {cell} | https://example.com/ids |'),
                                'options', 'C1', 'By an id')

    def test_an_option_with_an_unknown_id(self):
        self.ready_only(self.changed(READY, '| By the name | A1 |', '| By the name | A9 |'), 'options', 'C1', "'A9'")
        self.ready_only(self.changed(READY, '| C1 | By the name and', '| C9 | By the name and'), 'options', 'C9')

    def test_options_that_share_an_open_assumption(self):
        shared = self.changed(READY, '| none | https://example.com/ids |', '| A1 | https://example.com/ids |')
        self.assertEqual(self.found(shared), [], 'the operator accepted A1')
        for status in ('open', 'broken'):
            with self.subTest(status):
                text = self.changed(shared, '| accepted | the owner', f'| {status} | the owner')
                lines = self.found(text)
                self.assertIn(f'shared-premise explore.md C1 each option depends on A1, which is {status}', lines)
                free = self.changed(READY, '| accepted | the owner', f'| {status} | the owner')
                self.assertEqual([line for line in self.found(free) if line.startswith('shared-premise')], [])

    def test_an_assumption_with_no_outcome(self):
        for status in ('open', ''):
            with self.subTest(status):
                self.ready_only(self.changed(READY, '| tested | `count` printed 180 |', f'| {status} | |'), 'assumption', 'A2')
        self.ready_only(self.changed(READY, '| tested | `count` printed 180 |', '| tested | |'), 'assumption', 'A2', 'evidence')
        self.assertEqual(self.found(self.changed(READY, '| tested | `count` printed 180 |', '| broken | |')), [])

    def test_an_accepted_assumption_of_a_hard_choice_names_its_record(self):
        for cell in ('', 'none', 'None.', 'none:'):
            with self.subTest(cell):
                self.ready_only(self.changed(READY, '| 3f7bwtegdq |', f'| {cell} |'), 'memory', 'A1')
        self.assertEqual(self.found(self.changed(READY, '| 3f7bwtegdq |', '| none: engram was not available |')), [])
        self.assertEqual(self.found(self.changed(READY, '| tested | `count` printed 180 | |', '| accepted | | |'))[0].split()[:3],
                         ['memory', 'explore.md', 'A2'])

    def test_an_accepted_assumption_of_no_hard_choice_needs_no_record(self):
        text = self.changed(READY, '| A1, A2 |', '| A1 |')
        self.assertEqual(self.found(self.changed(text, '| tested | `count` printed 180 | |', '| accepted | | |')), [])

    def test_a_stored_name_with_no_answer_for_an_event(self):
        answers = ['the id stays', 'the id stays', 'a copy gets a new id', 'not supported: two shelves never become one', 'a new id']
        for number, event in enumerate(er.EVENTS):
            cells = [*answers[:number], '', *answers[number + 1:]]
            with self.subTest(event):
                self.ready_only(self.changed(READY, f'| N1 | A shelf | {" | ".join(answers)} |',
                                             f'| N1 | A shelf | {" | ".join(cells)} |'), 'stored-name', 'N1', event)

    def test_a_verdict_with_no_proof(self):
        borrow = '| borrow | append only log | https://example.com/log | the form is enough |'
        for new, word in (('| borrow | append only log | a library | the form is enough |', 'https'),
                          ('| adopt | append only log | http://example.com/log | |', 'https'),
                          ('| wrap | append only log | | it fits |', 'https'),
                          ('| adopt | | https://example.com/log | it fits |', 'query'),
                          ('| build | | https://example.com/log | it fits |', 'query'),
                          ('| build | append only log | https://example.com/log | |', 'reason'),
                          ('| not-searched | | | |', 'reason'),
                          ('| | append only log | https://example.com/log | it fits |', 'verdict')):
            with self.subTest(new):
                self.ready_only(self.changed(READY, borrow, new), 'prior-art', 'P1', word)
        self.assertEqual(self.found(self.changed(READY, borrow, '| not-searched | | | no search tool in this session |')), [])

    def test_a_risk_with_no_answer(self):
        row = '| tested | `kill -9` in a write left a whole log |'
        self.ready_only(self.changed(READY, row, '| | `kill -9` in a write left a whole log |'), 'risk', 'R1', 'outcome')
        self.ready_only(self.changed(READY, row, '| accepted | |'), 'risk', 'R1', 'evidence')

    def test_an_objection_with_no_answer(self):
        row = '| refuted | it has 90 lines | no |'
        self.ready_only(self.changed(READY, row, '| | it has 90 lines | no |'), 'objection', 'O2', 'answer')
        self.ready_only(self.changed(READY, row, '| refuted | | no |'), 'objection', 'O2', 'evidence')

    def test_an_objection_to_a_hard_choice_that_nobody_showed(self):
        row = '| O1 | C1 | A copy has the same id | fixed | N1 says that a copy gets a new id | yes |'
        for against in ('C1', 'C1, A1'):
            with self.subTest(against):
                self.ready_only(self.changed(READY, row, f'| O1 | {against} | A copy has the same id | refuted | N1 | no |'),
                                'objection', 'O1', 'shown')

    def test_the_recall(self):
        for value in ('pending', '', 'unavailable', 'unavailable ()', 'no'):
            with self.subTest(value):
                self.ready_only(self.changed(READY, 'recall: done', f'recall: {value}'), 'recall')
                self.ready_only(self.changed(SHORT, 'recall: done', f'recall: {value}'), 'recall')
        self.assertEqual(self.found(self.changed(READY, 'recall: done', 'recall: unavailable (auth)')), [])

    def test_the_options_agent(self):
        for value in ('pending', '', 'not-run', 'no'):
            with self.subTest(value):
                self.ready_only(self.changed(READY, 'options-agent: done', f'options-agent: {value}'), 'challenge', 'options-agent')
        text = self.changed(READY, 'options-agent: done', 'options-agent: not-run (the operator declined the cost)')
        self.assertEqual(self.found(text), [])

    def test_no_options_agent_only_with_no_hard_choice(self):
        text = self.changed(READY, 'options-agent: done', 'options-agent: none needed')
        self.ready_only(text, 'challenge', 'C1')
        text = self.changed(text, '| By an id | operator | yes |', '| By an id | operator | no |')
        self.assertEqual(self.found(text), [])


class AttackTests(RecordCase):
    def test_a_missing_a_double_and_an_unknown_check(self):
        for row in ATTACK.splitlines(True)[4:]:
            name = row.split(' | ')[0].strip('| ')
            with self.subTest(name):
                self.one(self.changed(READY, row, ''), 'attack', name, 'no row', ready=False)
                self.one(self.changed(READY, row, row * 2), 'attack', name, 'two rows', ready=False)
        row = '| unasked | Parts | none |\n'
        self.one(self.changed(READY, row, row + '| other | Parts | none |\n'), 'attack', 'other', ready=False)
        self.assertEqual(len(self.found(self.changed(READY, ATTACK, '## Attack\n\nNone.\n'), ready=False)), 8)

    def test_a_check_that_nobody_answered(self):
        for cells in ('| | none |', '| shelf.py | |', '| <!-- the old rows --> | none |'):
            with self.subTest(cells):
                text = self.changed(READY, '| old-data | shelf.py | none |', f'| old-data {cells}')
                self.assertEqual(self.found(text, ready=False), [])
                self.one(text, 'attack', 'old-data')

    def test_the_objections_of_the_checks(self):
        self.one(self.changed(READY, '| old-data | shelf.py | none |', '| old-data | shelf.py | O9 |'), 'attack', 'old-data', "'O9'")
        self.one(self.changed(READY, '| cells | C2, C3 | O2 |', '| cells | C2, C3 | none |'), 'attack', 'O2')
        text = self.changed(READY, '| premise | A1, C1, N1 | O1 |', '| premise | A1, C1, N1 | O1, O2 |')
        self.assertEqual(self.found(text), [])

    def test_an_attack_that_found_nothing(self):
        text = self.changed(READY, OBJECTIONS, '## Objections\n\nNone.\n').replace('| O1 |', '| none |').replace('| O2 |', '| none |')
        self.assertEqual(self.found(text), [])

    def test_a_short_record_with_a_yes_needs_both_sections(self):
        short = self.changed(SHORT, '| adds | no |', '| adds | yes |').replace(OPEN, f'{PRIOR}\n{ATTACK}\n{OBJECTIONS}\n{OPEN}')
        self.assertEqual(self.found(short, ready=False), [])
        for body in (ATTACK, OBJECTIONS):
            heading = body.split('\n')[0]
            with self.subTest(heading):
                self.one(self.changed(short, body, ''), 'sections', heading, ready=False)


class CommandCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.state, self.repo = self.tmp / 'state', self.tmp / 'repo'
        self.repo.mkdir()
        self.git('init', '-q', '-b', 'main')
        self.git('remote', 'add', 'origin', 'git@github.com:o/r.git')
        self.git('commit', '-q', '--allow-empty', '-m', 'base')

    def git(self, *args):
        subprocess.run(['git', '-C', str(self.repo), *args], check=True, capture_output=True, env={**os.environ, **GIT_ENV})

    def run_script(self, *args, cwd=None, env=None):
        result = subprocess.run([sys.executable, str(SCRIPT), '--state-dir', str(self.state), *map(str, args)],
                                cwd=cwd or self.repo, capture_output=True, text=True, timeout=60, env={**os.environ, **(env or {})})
        self.assertNotIn('Traceback', result.stderr)
        return result.returncode, result.stdout, result.stderr

    def record(self, name='shelf-log', text=READY):
        path = self.state / 'explore/github.com/o/r' / name / 'explore.md'
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path

    def change(self, name='shelf-log'):
        root = self.repo / 'openspec/changes' / name
        root.mkdir(parents=True, exist_ok=True)
        (root / '.openspec.yaml').write_text('schema: spec-driven-reviewed\n')
        return root

    def files(self, root=None):
        root = root or self.tmp
        return {str(path.relative_to(root)): path.read_bytes() for path in sorted(root.rglob('*'))
                if path.is_file() and '.git' not in path.parts}


class PlaceTests(CommandCase):
    def test_a_new_record(self):
        code, out, err = self.run_script('new', 'shelf-log', '--mode', 'full')
        path = self.state / 'explore/github.com/o/r/shelf-log/explore.md'
        self.assertEqual((code, out), (0, f'{path}\n'), err)
        front = er.read_frontmatter(path.read_text())
        self.assertEqual((front['name'], front['mode'], front['status']), ('shelf-log', 'full', 'open'))
        self.assertEqual(self.files(self.repo), {})

    def test_a_name_that_has_a_record(self):
        path = self.record(text='my own text\n')
        code, out, err = self.run_script('new', 'shelf-log')
        self.assertEqual((code, out), (2, ''))
        self.assertIn(str(path), err)
        self.assertEqual(path.read_text(), 'my own text\n')

    def test_each_command_refuses_a_name_that_is_not_kebab_case(self):
        root = self.change()
        before = self.files()
        for command in (['new'], ['check'], ['adopt', '--change-root', root]):
            for name in BAD_NAMES:
                with self.subTest(command=command[0], name=name):
                    code, out, _ = self.run_script(*command, '--', name)
                    self.assertEqual((code, out), (2, ''))
        self.assertEqual(self.files(), before)

    def test_a_link_that_leaves_the_directory(self):
        (self.tmp / 'other').mkdir()
        directory = self.state / 'explore/github.com/o/r'
        directory.mkdir(parents=True)
        (directory / 'shelf-log').symlink_to(self.tmp / 'other')
        self.assertEqual(self.run_script('new', 'shelf-log')[0], 2)
        self.assertEqual(list((self.tmp / 'other').iterdir()), [])

    def test_the_headings_of_a_new_record_are_those_of_the_template(self):
        titles = [line for line in TEMPLATE.read_text().splitlines() if line.startswith('## ')]
        short = ['## Problem', '## Assumptions', '## Choices', '## Triggers', '## Not yet specified']
        for mode, wanted in (('full', [title for title in titles if title != '## Triggers']), ('short', short)):
            with self.subTest(mode):
                _, out, _ = self.run_script('new', f'{mode}-one', '--mode', mode)
                text = Path(out.strip()).read_text()
                self.assertEqual([line for line in text.splitlines() if line.startswith('## ')], wanted)

    def test_a_new_record_that_nobody_filled_fails_sections(self):
        for mode, title in (('full', '## Risks'), ('short', '## Assumptions')):
            with self.subTest(mode):
                self.run_script('new', f'{mode}-one', '--mode', mode)
                code, out, _ = self.run_script('check', f'{mode}-one')
                self.assertEqual(code, 1)
                self.assertIn(f'sections explore.md {title} ', out)
                self.assertNotIn('challenge', out)

    def test_two_worktrees_of_a_repository_share_a_record(self):
        for origin in (True, False):
            with self.subTest(origin=origin):
                if not origin:
                    self.git('remote', 'remove', 'origin')
                other = self.tmp / f'other-{origin}'
                self.git('worktree', 'add', '-q', '--detach', str(other))
                _, path, _ = self.run_script('new', f'log-{origin}'.lower())
                code, out, _ = self.run_script('list', cwd=other)
                self.assertEqual(code, 0)
                self.assertIn(path.strip(), out)

    def test_a_directory_that_is_in_no_repository(self):
        outside = self.tmp / 'outside'
        outside.mkdir()
        code, _, err = self.run_script('list', cwd=outside, env={'GIT_CEILING_DIRECTORIES': str(self.tmp)})
        self.assertEqual(code, 2)
        self.assertIn('no git repository', err)


class ListTests(CommandCase):
    def test_each_record_that_no_change_adopted(self):
        paths = [self.record('a-open', SHORT.replace(OPEN, '## Not yet specified\n\n- One\n- Two\n')),
                 self.record('b-ended', READY.replace('status: ready', 'status: not-building')),
                 self.record('c-broken', 'no frontmatter\n')]
        self.record('d-adopted', READY.replace('status: ready', 'status: adopted'))
        code, out, err = self.run_script('list')
        self.assertEqual((code, err), (0, ''))
        self.assertEqual(out.splitlines(), [f'a-open open 2 {paths[0]}', f'b-ended not-building 0 {paths[1]}',
                                            f'c-broken unreadable 0 {paths[2]}'])


class CheckTests(CommandCase):
    def test_the_exit_status(self):
        self.record()
        self.assertEqual(self.run_script('check', 'shelf-log', '--ready'), (0, '', ''))
        self.record(text=READY.replace(RISKS, ''))
        code, out, _ = self.run_script('check', 'shelf-log')
        self.assertEqual((code, out), (1, 'sections explore.md ## Risks a full record has this heading\n'))

    def test_a_file_that_cannot_be_read(self):
        path = self.record(text='# Exploration\n')
        for step in ('no frontmatter', 'no text', 'no file'):
            with self.subTest(step):
                if step == 'no text':
                    path.write_bytes(b'\xff\xfe\x00')
                elif step == 'no file':
                    path.unlink()
                code, out, err = self.run_script('check', 'shelf-log')
                self.assertEqual((code, out), (2, ''))
                self.assertIn(str(path), err)


class AdoptTests(CommandCase):
    def refused(self, text, code, *words):
        """`adopt` of TEXT exits CODE, prints each of WORDS and writes nothing."""
        self.record(text=text)
        root, before = self.change(), self.files()
        found, out, err = self.run_script('adopt', 'shelf-log', '--change-root', root)
        self.assertEqual(found, code, out + err)
        self.assertEqual(self.files(), before)
        for word in words:
            self.assertIn(word, out + err)
        return out + err

    def test_a_ready_record(self):
        for status in ('ready', 'open'):
            with self.subTest(status):
                path = self.record(text=READY.replace('status: ready', f'status: {status}'))
                root = self.change(f'log-{status}')
                code, out, err = self.run_script('adopt', 'shelf-log', '--change-root', root)
                self.assertEqual((code, out), (0, f'{root / "explore.md"}\n'), err)
                adopted = READY.replace('status: ready', 'status: adopted')
                self.assertEqual(((root / 'explore.md').read_text(), path.read_text()), (adopted, adopted))
                self.assertEqual(self.run_script('list'), (0, '', ''))

    def test_adopt_writes_only_a_ready_record(self):
        self.refused(READY.replace('| tested | `count` printed 180 |', '| open | |'), 1, 'assumption explore.md A2')
        self.refused(READY.replace(RISKS, ''), 1, 'sections explore.md ## Risks')
        self.refused(READY.replace('mode: full', 'mode: light'), 1, 'mode explore.md')
        self.refused('no frontmatter\n', 2)
        for status in ('not-building', 'adopted'):
            self.refused(READY.replace('status: ready', f'status: {status}'), 1, status)

    def test_a_text_that_looks_like_a_secret(self):
        for text in (GITHUB_TOKEN, 'password: ' + 'hunter2hunter2'):
            with self.subTest(text[:8]):
                said = self.refused(READY.replace('the form is enough', text), 1, '## Prior art')
                self.assertNotIn(text[-12:], said)

    def test_a_credential_in_a_link(self):
        word = 'hunter2hunter2'
        for link in (f'https://example.com/{GITHUB_TOKEN}', f'https://example.com/log?token={word}',
                     f'https://example.com/log?page=2&api_key={word}', f'https://example.com/log#secret={word}',
                     f'https://reader:{word}@example.com/log'):
            with self.subTest(link):
                said = self.refused(READY.replace('https://example.com/log', link), 1, '## Prior art')
                self.assertNotIn(word, said)
                self.assertNotIn(GITHUB_TOKEN, said)

    def test_a_secret_in_a_heading_is_never_printed(self):
        text = er.secret_places(f'## {GITHUB_TOKEN}\n\npassword: hunter2hunter2\n')
        self.assertEqual(text, ['a heading'])

    def test_words_and_links_that_are_no_secret(self):
        commit = '0123456789abcdef' * 2 + '01234567'
        links = ('https://example.com/' + 'a-long-path/' * 9 + 'end', f'https://github.com/o/r/blob/{commit}/shelf.py#L3',
                 f'https://gist.github.com/o/{commit[:32]}', 'https://example.com/search?q=append+only+log&page=2')
        self.assertGreaterEqual(len(links[0]), 120)
        self.record(text=READY.replace('the form is enough', 'a row key and a page token').replace(
            'https://example.com/log', ' '.join(links)))
        code, out, err = self.run_script('adopt', 'shelf-log', '--change-root', self.change())
        self.assertEqual(code, 0, out + err)

    def test_a_change_that_holds_a_record(self):
        self.record()
        root = self.change()
        (root / 'explore.md').write_text('my own text\n')
        before = self.files()
        for command in (['adopt', 'shelf-log'], ['skip', '--reason', 'a small fix']):
            with self.subTest(command[0]):
                code, _, err = self.run_script(*command, '--change-root', root)
                self.assertEqual(code, 2)
                self.assertIn('explore.md', err)
                self.assertEqual(self.files(), before)

    def test_a_change_root_that_does_not_exist(self):
        self.record()
        before = self.files()
        for command in (['adopt', 'shelf-log'], ['skip', '--reason', 'a small fix']):
            with self.subTest(command[0]):
                self.assertEqual(self.run_script(*command, '--change-root', self.repo / 'openspec/changes/none')[0], 2)
        self.assertEqual(self.files(), before)

    def test_a_source_that_cannot_be_written(self):
        path = self.record()
        root = self.change()
        path.chmod(0o444)
        self.assertEqual(self.run_script('adopt', 'shelf-log', '--change-root', root)[0], 2)
        self.assertFalse((root / 'explore.md').exists())


class SkipTests(CommandCase):
    def skip(self, reason, name='typo'):
        root = self.change(name)
        return root / 'explore.md', self.run_script('skip', '--change-root', root, '--reason', reason)

    def test_a_small_fix(self):
        path, (code, out, err) = self.skip('one wrong word in an error message')
        self.assertEqual((code, out), (0, f'{path}\n'), err)
        front = er.read_frontmatter(path.read_text())
        self.assertEqual((front['name'], front['mode'], front['status']), ('typo', 'skipped', 'adopted'))
        self.assertEqual(er.defects(path.read_text(), True), [])

    def test_skip_reason_reads_back(self):
        for number, (reason, wanted) in enumerate((
                ('one wrong word', 'one wrong word'), (r'the path C:\1 \g<0>', r'the path C:\1 \g<0>'),
                ('see #12 and #13', 'see #12 and #13'), ('a fix\nmode: full', 'a fix mode: full'),
                ('a fix\r\n---\n## Problem', 'a fix --- ## Problem'), ('two  spaces', 'two  spaces'),
                ('the mark <!-- x --> is wrong', 'the mark <!-- x --> is wrong'), ('"quoted": yes', '"quoted": yes'))):
            with self.subTest(reason):
                path, (code, _, err) = self.skip(reason, f'typo-{number}')
                self.assertEqual(code, 0, err)
                record = er.Record(path.read_text())
                self.assertEqual((record.mode, record.reason()), ('skipped', wanted))
                self.assertEqual(er.defects(path.read_text(), True), [])

    def test_a_reason_that_says_nothing(self):
        for reason in ('', '   ', '\n', '-', '<!-- why -->', 'None.'):
            with self.subTest(reason):
                path, (code, _, _) = self.skip(reason)
                self.assertEqual(code, 2)
                self.assertFalse(path.exists())

    def test_a_reason_that_looks_like_a_secret(self):
        path, (code, out, err) = self.skip(f'the token {GITHUB_TOKEN} is old')
        self.assertEqual(code, 1)
        self.assertNotIn(GITHUB_TOKEN, out + err)
        self.assertFalse(path.exists())

    def test_a_skipped_record_with_no_reason_is_a_defect(self):
        path, _ = self.skip('one wrong word')
        for body in ('## Reason\n\n- one wrong word', '- one wrong word', 'one wrong word'):
            text = path.read_text()
            with self.subTest(body):
                lines = [defect.line() for defect in er.defects(text.replace(body, ''))]
                self.assertEqual(lines, ['reason explore.md ## Reason a skipped exploration needs a reason'])


class FlagTests(CommandCase):
    def flags(self, text=READY, **env):
        """(the exit status, the printed lines, the calls of the stub judge)"""
        self.record(text=text)
        log = self.tmp / 'judge.log'
        log.write_text('')
        judge = ROOT / 'tests/fixtures/suite-review/judge'
        code, out, _ = self.run_script('flags', 'shelf-log', env={
            'SB_AGENT_SKILLS_JUDGE': str(judge), 'FAKE_JUDGE_LOG': str(log), **env})
        return code, out.splitlines(), [json.loads(line) for line in log.read_text().splitlines()]

    def test_the_questions(self):
        """The operator decided C1, C2 has notice yes, and C3 says no two times. Three pairs of option and assumption are open."""
        _, lines, calls = self.flags(FAKE_JUDGE_P='0.1', FAKE_JUDGE_COST='0.001')
        choices = [(call['question'], call['state'].splitlines()[1]) for call in calls if call['state'].startswith('Question: ')]
        self.assertEqual(choices, [(er.HARD, 'Choice: By title'), (er.NOTICE, 'Choice: shelf.py'), (er.HARD, 'Choice: shelf.py')])
        options = [call['state'] for call in calls if call['question'] == er.DEPENDS]
        one, two = 'Assumption: A shelf keeps its name', 'Assumption: A shelf holds 200 books'
        self.assertEqual(options, [f'Option: By an id\n{one}', f'Option: By an id\n{two}', f'Option: By the name\n{two}'])
        self.assertEqual(lines, ['judge: 6 questions, 0.006 USD'])

    def test_the_threshold(self):
        self.assertEqual(self.flags(FAKE_JUDGE_P='0.49')[1], ['judge: 6 questions, 0.000 USD'])
        code, lines, _ = self.flags(FAKE_JUDGE_P='0.5')
        self.assertEqual((code, len(lines)), (0, 7))
        self.assertTrue(lines[1].startswith('flag C3 notice 0.50 '), lines)
        self.assertTrue(lines[5].startswith("flag C1/A2 depends 0.50 the option 'By the name' "), lines)

    def test_judge_answers_change_no_defect(self):
        text = READY.replace('| By title | agent | no | yes | yes |', '| By title | agent | no | yes | no |')
        for answer in ('0', '0.5', '1', 'nan', 'unavailable'):
            with self.subTest(answer):
                path = self.record(text=text)
                before = self.run_script('check', 'shelf-log', '--ready')
                self.assertIn('unshown explore.md C2', before[1])
                code, _, _ = self.flags(text, FAKE_JUDGE_P=answer)
                self.assertEqual(code, 0)
                self.assertEqual(path.read_text(), text)
                self.assertEqual(self.run_script('check', 'shelf-log', '--ready'), before)

    def test_the_limit(self):
        def record(count):
            rows = ''.join(f'| C{n} | Q{n} | x | agent | no | yes | yes |\n' for n in range(1, count + 1))
            head = CHOICES.split('| C1')[0]
            return READY.replace(CHOICES, head + rows).replace(OPTIONS, '## Options\n\nNone.\n')
        _, lines, calls = self.flags(record(60), FAKE_JUDGE_P='0')
        self.assertEqual((len(calls), lines), (60, ['judge: 60 questions, 0.000 USD']))
        _, lines, calls = self.flags(record(61), FAKE_JUDGE_P='0')
        self.assertEqual((len(calls), lines), (60, ['judge: 60 questions, 0.000 USD, stopped at the limit of 60 questions']))

    def test_a_secret_does_not_reach_the_judge(self):
        for secret in (GITHUB_TOKEN, 'https://reader:' + 'hunter2hunter2@example.com/log'):
            with self.subTest(secret):
                _, _, calls = self.flags(READY.replace('| shelf.py | agent', f'| use {secret} | agent'), FAKE_JUDGE_P='0')
                self.assertEqual(len(calls), 6)
                self.assertNotIn(secret, json.dumps(calls))

    def test_no_judge_and_a_judge_that_fails(self):
        code, lines, calls = self.flags(SB_AGENT_SKILLS_JUDGE='')
        self.assertEqual((code, lines, calls), (0, ['judge not configured'], []))
        code, lines, calls = self.flags(FAKE_JUDGE_REASON='timeout')
        self.assertEqual((code, len(calls)), (0, 1))
        self.assertEqual(lines, ['judge: 0 questions, 0.000 USD, stopped: judge unavailable (timeout)'])


if __name__ == '__main__':
    unittest.main()
