"""explore_record.py: the record of an exploration, where it lives, and the rules of its check.

Most cases start from READY, a full record with no defect, or from SHORT, a short one, and change one thing.
"""

from __future__ import annotations

import importlib.util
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
| ATTACK-1 | C1 | A copy has the same id | fixed | N1 says that a copy gets a new id | yes |
| ATTACK-2 | C3 | The module is large | refuted | it has 90 lines | no |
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
    '---\nname: shelf-log\nmode: full\nstatus: ready\nrecall: done\noptions-agent: done\nattacker: done\n---\n'
    '# Exploration: shelf-log\n', PROBLEM, '## Parts\n\n- The log\n- The command `find`\n',
    '## Facts\n\n| id | fact | source |\n|---|---|---|\n| F1 | The tool reads one file | shelf.py |\n',
    ASSUMPTIONS, CHOICES, OPTIONS, STORED, PRIOR, WALKTHROUGH, RISKS, OBJECTIONS, OPEN))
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
                                      ('| refuted |', '| ignored |', 'ATTACK-2', 'answer')):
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
                                 ('The laptop stops in a write', 'R1', 'risk'), ('The module is large', 'ATTACK-2', 'claim')):
            for cell in ('', '-', '<!-- text -->'):
                with self.subTest(row=row, cell=cell):
                    self.one(self.changed(READY, f'| {old} |', f'| {cell} |'), 'table', row, column)


class TriggerTests(RecordCase):
    def test_a_yes_needs_its_section(self):
        sections = {'stores': STORED, 'adds': PRIOR, 'hard': OPTIONS, 'visible': WALKTHROUGH, 'breaks': RISKS}
        for name, body in sections.items():
            text = self.changed(SHORT, f'| {name} | no |', f'| {name} | yes |')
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
        before = self.files()
        for command in ('new', 'check'):
            for name in BAD_NAMES:
                with self.subTest(command=command, name=name):
                    code, out, _ = self.run_script(command, name)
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


if __name__ == '__main__':
    unittest.main()
