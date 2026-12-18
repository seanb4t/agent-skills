"""spec_check.py: the plan contract of one OpenSpec change, checked by a script before any plan agent reads it.

Each case copies tests/fixtures/spec_check/clean, changes one thing and runs the script with the stub `openspec` of
tests/fixtures/spec_check/bin, which prints the JSON that OpenSpec 2.2.0 printed for the fixture (clean/README.md says how).
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).parents[1]
SCRIPT = ROOT / 'plugins/sb-agent-skills/skills/openspec-review/scripts/spec_check.py'
FIXTURES = ROOT / 'tests/fixtures/spec_check'
STUB_BIN = FIXTURES / 'bin'
SCHEMA = ROOT / 'plugins/sb-agent-skills/schemas/spec-driven-reviewed'
STALE = 'The gate refuses a stale review'
NO_HEAD = 'The gate refuses a review with no head'


class SpecCheckBase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.repo = self.tmp / 'repo'
        shutil.copytree(FIXTURES / 'clean', self.repo)
        self.change = self.repo / 'openspec/changes/clean'

    def run_check(self, path=None, env=None, stub=True, extra=()):
        path_var = f'{STUB_BIN}:{os.environ["PATH"]}' if stub else str(self.tmp / 'empty-bin')
        (self.tmp / 'empty-bin').mkdir(exist_ok=True)
        result = subprocess.run([sys.executable, str(SCRIPT), str(path or self.change), *extra], capture_output=True, text=True,
                                timeout=60, env={**os.environ, 'PATH': path_var, **(env or {})})
        return result.returncode, result.stdout.splitlines(), result.stderr

    def lines(self, rule=None):
        code, lines, err = self.run_check()
        self.assertEqual(code, 1 if lines else 0, err)
        return [line for line in lines if rule is None or line.split(' ', 1)[0] == rule]

    def passes(self, rule):
        code, lines, err = self.run_check()
        self.assertEqual([line for line in lines if line.split(' ', 1)[0] == rule], [], err)

    def edit(self, name, old, new):
        path = self.change / name
        text = path.read_text()
        self.assertIn(old, text, f'{name} of the fixture lacks {old!r}')
        path.write_text(text.replace(old, new, 1))

    def append(self, name, text):
        with (self.change / name).open('a') as handle:
            handle.write(text)

    def deltas(self, change):
        """Change the recorded deltas of `openspec show` with CHANGE(list of deltas)."""
        path = self.repo / 'openspec-json/show.json'
        data = json.loads(path.read_text())
        change(data['deltas'])
        path.write_text(json.dumps(data))

    def delta(self, spec, operation, name):
        return {'spec': spec, 'operation': operation, 'description': f'{operation} {name}',
                'requirement': {'name': name, 'text': f'The thing SHALL hold for {name}.', 'scenarios': []}}


class CleanTests(SpecCheckBase):
    def test_the_clean_fixture_passes(self):
        code, lines, err = self.run_check()
        self.assertEqual((code, lines, err), (0, [], ''))

    def test_a_missing_change(self):
        code, lines, err = self.run_check(self.tmp / 'nowhere')
        self.assertEqual((code, lines), (2, []))
        self.assertIn(str(self.tmp / 'nowhere'), err)
        self.assertIn('no proposal.md', err)

    def test_the_line_form(self):
        self.edit('tasks.md', '. Covers: none', '.')
        line, = self.lines('covers')
        rule, file, location, message = line.split(' ', 3)
        self.assertEqual((rule, file, location), ('covers', 'tasks.md', '1.3'))
        self.assertTrue(message)


class ExploreTests(SpecCheckBase):
    def record_lines(self):
        """The lines of `explore_record.py check --ready` for the record of the change, from a state directory."""
        home = self.tmp / 'state/explore/github.com/o/r/clean'
        home.mkdir(parents=True, exist_ok=True)
        shutil.copy(self.change / 'explore.md', home)
        for args in (['init', '-q'], ['remote', 'add', 'origin', 'git@github.com:o/r.git']):
            subprocess.run(['git', '-C', str(self.repo), *args], capture_output=True)
        script = ROOT / 'plugins/sb-agent-skills/skills/explore/scripts/explore_record.py'
        result = subprocess.run([sys.executable, str(script), '--state-dir', str(self.tmp / 'state'), 'check', 'clean', '--ready'],
                                cwd=self.repo, capture_output=True, text=True, timeout=60)
        return result.stdout.splitlines()

    def test_no_record(self):
        (self.change / 'explore.md').unlink()
        line, = self.lines('explore')
        self.assertTrue(line.startswith('explore explore.md - '), line)
        self.assertIn('explore_record.py adopt', line)
        self.assertIn('explore_record.py skip', line)

    def test_a_row_that_was_opened_again(self):
        self.edit('explore.md', '| tested |', '| open |')
        line, = self.lines('explore')
        self.assertTrue(line.startswith('explore explore.md A1 assumption: '), line)

    def test_explore_rule_prints_the_lines_of_the_record_check(self):
        self.assertEqual(self.record_lines(), [])
        for old, new in (('| tested |', '| open |'), ('## Choices', '## Choice'), ('recall: done', 'recall: pending'),
                         ('| adds | no | it changes one script |', '| adds | yes | |')):
            self.edit('explore.md', old, new)
            with self.subTest(new):
                wanted = []
                for line in self.record_lines():
                    rule, file, rest = line.split(' ', 2)
                    wanted.append((rule, file, rest))
                found = []
                for line in self.lines('explore'):
                    location, message = line.removeprefix('explore explore.md ').split(': ', 1)
                    place, rule = location.rsplit(' ', 1)
                    found.append((rule, 'explore.md', f'{place} {message}'))
                self.assertTrue(found)
                self.assertEqual(found, wanted)

    def test_a_record_that_no_command_adopted(self):
        for status in ('open', 'ready', 'not-building'):
            with self.subTest(status):
                self.edit('explore.md', 'status: adopted', f'status: {status}')
                line, = self.lines('explore')
                self.assertIn(status, line)
                self.edit('explore.md', f'status: {status}', 'status: adopted')

    def test_a_skipped_exploration(self):
        head = '---\nname: clean\nmode: skipped\nstatus: adopted\n---\n# Exploration: clean\n'
        path = self.change / 'explore.md'
        path.write_text(f'{head}\n## Reason\n\n- one wrong word\n')
        self.passes('explore')
        for body in ('', '\n## Reason\n', '\n## Reason\n\n<!-- the reason -->\n'):
            with self.subTest(body):
                path.write_text(head + body)
                line, = self.lines('explore')
                self.assertIn('needs a reason', line)

    def test_a_file_that_is_no_record(self):
        for text in ('', '# Exploration\n', '---\nname: clean\n---\n', '---\nmode: light\n---\n', '---\nmode:\n---\n'):
            with self.subTest(text):
                (self.change / 'explore.md').write_text(text)
                line, = self.lines('explore')
                self.assertTrue(line.startswith('explore explore.md '), line)
        (self.change / 'explore.md').write_bytes(b'\xff\xfe')
        self.assertEqual(len(self.lines('explore')), 1)


class OpenspecTests(SpecCheckBase):
    def test_a_validate_issue_is_a_line(self):
        shutil.copy(FIXTURES / 'validate-no-shall.json', self.repo / 'openspec-json/validate.json')
        line, = self.lines('validate')
        self.assertTrue(line.startswith('validate specs/review-gates/spec.md - WARNING: '), line)
        self.assertIn('should contain SHALL or MUST', line)

    def test_missing_openspec(self):
        """No openspec on PATH: one validate line, no rule that needs the deltas, exit 1."""
        (self.change / 'tasks.md').write_text('## 1. Nothing\n')
        code, lines, err = self.run_check(stub=False)
        self.assertEqual(code, 1, err)
        self.assertEqual([line.split(' ', 1)[0] for line in lines], ['validate'])
        self.assertIn('OpenSpec did not run', lines[0])

    def test_openspec_prints_no_json(self):
        code, lines, err = self.run_check(env={'STUB_OPENSPEC_BROKEN': '1'})
        self.assertEqual(code, 1, err)
        line, = lines
        self.assertTrue(line.startswith('validate clean - OpenSpec did not run'), line)
        self.assertIn('exited 1 with no JSON', line)

    @unittest.skipUnless(shutil.which('openspec'), 'openspec is required')
    def test_the_recordings_are_what_openspec_prints(self):
        home = self.tmp / 'home'
        (home / 'openspec/schemas').mkdir(parents=True)
        (home / 'openspec/schemas/spec-driven-reviewed').symlink_to(SCHEMA)
        env = {**os.environ, 'XDG_DATA_HOME': str(home)}
        def run(*args):
            out = subprocess.run(['openspec', *args, '--json'], capture_output=True, text=True, cwd=self.repo, env=env, timeout=60)
            return json.loads(out.stdout[out.stdout.find('{'):])
        validate = run('validate', 'clean', '--strict')
        for item in validate['items']:
            item['durationMs'] = 0
        validate['root']['path'] = '.'
        self.assertEqual(validate, json.loads((self.repo / 'openspec-json/validate.json').read_text()))
        show = run('show', 'clean', '--type', 'change', '--deltas-only')
        show['root']['path'] = '.'
        self.assertEqual(show, json.loads((self.repo / 'openspec-json/show.json').read_text()))


class ClarifyTests(SpecCheckBase):
    def test_an_unanswered_question(self):
        self.edit('clarify.md', '**Answer:** Every changed file, one per line.', '**Answer:**')
        line, = self.lines('clarify')
        self.assertTrue(line.startswith('clarify clarify.md Q1 '), line)

    def test_a_template_placeholder_answers_nothing(self):
        self.edit('clarify.md', 'Every changed file, one per line.', '<!-- the answer -->')
        line, = self.lines('clarify')
        self.assertTrue(line.startswith('clarify clarify.md Q1 '), line)

    def test_an_answer_on_the_next_line(self):
        self.edit('clarify.md', '**Answer:** Every changed file', '**Answer:**\nEvery changed file')
        self.passes('clarify')

    def test_no_goal(self):
        self.edit('.openspec.yaml', 'goal: Refuse a stale review, and say which file changed.\n', '')
        line, = self.lines('clarify')
        self.assertTrue(line.startswith('clarify .openspec.yaml goal '), line)

    def test_no_questions(self):
        (self.change / 'clarify.md').write_text('# Clarify\n\n## Questions\n\nNone.\n')
        self.passes('clarify')

    def test_an_older_change_with_no_clarify_md(self):
        (self.change / 'clarify.md').unlink()
        self.edit('.openspec.yaml', 'goal: Refuse a stale review, and say which file changed.\n', '')
        self.passes('clarify')


class DesignSectionTests(SpecCheckBase):
    def test_a_missing_section(self):
        self.edit('design.md', '## Invariants', '## Rules')
        lines = self.lines('design-sections')
        self.assertEqual(len(lines), 1, lines)
        self.assertTrue(lines[0].startswith('design-sections design.md ## Invariants '), lines)

    def test_a_section_with_none(self):
        self.edit('design.md', '- A review head that is no commit: the gate already refuses it.', 'None.')
        self.passes('design-sections')

    def test_no_design(self):
        (self.change / 'design.md').unlink()
        line, = self.lines('design-sections')
        self.assertIn('design.md is missing', line)


class UnmappedTests(SpecCheckBase):
    def test_a_requirement_with_no_row(self):
        self.edit('design.md', '| The gate refuses a review with no head | D2 |\n', '')
        line, = self.lines('unmapped')
        self.assertIn(NO_HEAD, line)

    def test_a_row_for_no_requirement(self):
        self.edit('design.md', '| The gate refuses a review with no head | D2 |\n',
                  '| The gate refuses a review with no head | D2 |\n| The gate sends mail | D1 |\n')
        line, = self.lines('unmapped')
        self.assertIn('The gate sends mail', line)

    def test_a_row_with_no_decision(self):
        self.edit('design.md', '| The gate refuses a stale review | D1 |', '| The gate refuses a stale review | see above |')
        line, = self.lines('unmapped')
        self.assertIn(STALE, line)

    def test_a_decision_with_no_heading(self):
        self.edit('design.md', '| The gate refuses a stale review | D1 |', '| The gate refuses a stale review | D12 |')
        line, = self.lines('unmapped')
        self.assertIn('D12', line)

    def test_a_removed_requirement_needs_no_row(self):
        self.deltas(lambda deltas: deltas.append(self.delta('review-gates', 'REMOVED', 'The gate warns')))
        self.edit('proposal.md', '## What Changes\n', '## What Changes\n\n- **BREAKING** The gate stops warning.\n')
        self.passes('unmapped')
        self.passes('untasked')


class InvariantTests(SpecCheckBase):
    def test_no_enforced_path(self):
        self.edit('design.md', ' Enforced: `tools/gate.py`.', '')
        line, = self.lines('invariant')
        self.assertTrue(line.startswith('invariant design.md I1 '), line)

    def test_no_test_part(self):
        self.edit('design.md', ' Test: `tests/test_gate.py`.', '')
        line, = self.lines('invariant')
        self.assertTrue(line.startswith('invariant design.md I1 '), line)

    def test_test_none_with_no_reason(self):
        self.edit('design.md', 'Test: `tests/test_gate.py`.', 'Test: none.')
        line, = self.lines('invariant')
        self.assertTrue(line.startswith('invariant design.md I1 '), line)

    def test_test_none_with_a_reason(self):
        self.edit('design.md', 'Test: `tests/test_gate.py`.', 'Test: none: the gate has no test harness yet.')
        self.passes('invariant')


class CitationTests(SpecCheckBase):
    def test_a_missing_path(self):
        self.edit('design.md', '- `tools/gate.py` keeps its exit codes.', '- `tools/gates.py` keeps its exit codes.')
        line, = self.lines('citation')
        self.assertIn('tools/gates.py', line)

    def test_a_new_path(self):
        self.passes('citation')  # the fixture lists `tools/gate_files.py (new)`, which does not exist
        self.assertFalse((self.repo / 'tools/gate_files.py').exists())

    def test_a_marker_on_the_wrapped_line(self):
        self.edit('design.md', '- `tools/gate_files.py` (new)', '- `tools/gate_files.py` holds the file list of the gate,\n  and it is (new)')
        self.passes('citation')

    def test_a_new_path_without_the_marker(self):
        self.edit('design.md', '`tools/gate_files.py` (new)', '`tools/gate_files.py`')
        line, = self.lines('citation')
        self.assertIn('tools/gate_files.py', line)

    def test_a_glob(self):
        self.edit('design.md', '- `tools/gate.py`\n', '- `tools/*.py`\n')
        line, = self.lines('citation')
        self.assertIn('tools/*.py', line)

    def test_a_path_outside_the_repository(self):
        # an absolute path or a `..` that climbs out of the root is refused, even marked (new) and even when it exists
        outside = self.repo.parent / 'outside.py'
        outside.write_text('')
        for token in (str(outside), '../outside.py', 'tools/../../outside.py', '/etc/hosts'):
            for marker in ('', ' (new)'):
                with self.subTest(token=token, marker=marker):
                    self.edit('design.md', '`tools/gate_files.py` (new)', f'`{token}`{marker}')
                    line, = self.lines('citation')
                    self.assertIn(token, line)
                    self.assertIn('outside the repository', line)
                    self.edit('design.md', f'`{token}`{marker}', '`tools/gate_files.py` (new)')
        # a `..` that stays inside the root is a path like any other
        self.edit('design.md', '- `tools/gate.py` keeps its exit codes.', '- `tools/../tools/gate.py` keeps its exit codes.')
        self.passes('citation')

    def test_a_command_is_no_path(self):
        self.edit('design.md', '- `tools/gate.py` keeps its exit codes.', '- `tools/gate.py` keeps its exit codes, as `git diff --name-only a/b` shows.')
        self.passes('citation')


class TaskTests(SpecCheckBase):
    def test_a_task_with_no_covers(self):
        self.edit('tasks.md', '. Covers: none', '.')
        line, = self.lines('covers')
        self.assertTrue(line.startswith('covers tasks.md 1.3 '), line)

    def test_a_covers_name_that_is_no_requirement(self):
        self.edit('tasks.md', 'Covers: none', 'Covers: The gate sends mail')
        line, = self.lines('covers')
        self.assertIn('"The gate sends mail"', line)
        self.assertTrue(line.startswith('covers tasks.md 1.3 '), line)

    def test_covers_none(self):
        self.passes('covers')  # task 1.3 says Covers: none

    def test_two_names(self):
        self.edit('tasks.md', f'Covers: {STALE}\n', f'Covers: {STALE}; {NO_HEAD}\n')
        self.passes('covers')

    def test_an_untasked_requirement(self):
        self.edit('tasks.md', f'Covers: {NO_HEAD}', 'Covers: none')
        line, = self.lines('untasked')
        self.assertIn(NO_HEAD, line)

    def test_a_task_with_no_verification(self):
        self.edit('tasks.md', ' Verify with `pytest tests/test_gate.py -k no_head`.', '')
        line, = self.lines('verify')
        self.assertTrue(line.startswith('verify tasks.md 1.2 '), line)

    def test_a_task_that_only_names_the_phrase(self):
        self.edit('tasks.md', ' Verify with `pytest tests/test_gate.py -k no_head`.', ' Read the `Verify with` line of `one`.')
        line, = self.lines('verify')
        self.assertTrue(line.startswith('verify tasks.md 1.2 '), line)

    def test_a_continuation_line(self):
        self.edit('tasks.md', ' Verify with `pytest tests/test_gate.py -k no_head`.', '\n  Verify with `pytest tests/test_gate.py -k no_head`.')
        self.passes('verify')

    COMMAND = ' Verify with `pytest tests/test_gate.py -k no_head`.'
    READ = ' Verify by a read of `README.md`: it says how to turn the export on.'

    def test_a_read_check_alone(self):
        self.edit('tasks.md', self.COMMAND, self.READ)
        self.assertEqual(self.lines('verify'), [])

    def test_a_command_and_a_read_check(self):
        self.edit('tasks.md', self.COMMAND, self.COMMAND + self.READ)
        self.assertEqual(self.lines('verify'), [])

    def test_a_read_check_on_a_continuation_line(self):
        self.edit('tasks.md', self.COMMAND, '\n ' + self.READ)
        self.assertEqual(self.lines('verify'), [])

    def test_a_read_check_with_no_statement(self):
        for read in (' Verify by a read of `README.md`.', ' Verify by a read of `README.md`:', ' Verify by a read of the README: it names the flag.'):
            with self.subTest(read=read):
                self.setUp()
                self.edit('tasks.md', self.COMMAND, read)  # `Covers:` follows, so the second form reads `README.md`: Covers:
                line, = self.lines('verify')
                self.assertTrue(line.startswith('verify tasks.md 1.2 '), line)
                self.assertIn('read check', line)

    def test_a_command_beside_a_read_check_with_no_statement(self):
        self.edit('tasks.md', self.COMMAND, self.COMMAND + ' Verify by a read of `README.md`.')
        line, = self.lines('verify')
        self.assertTrue(line.startswith('verify tasks.md 1.2 '), line)

    def test_a_read_check_with_no_statement_after_a_whole_one(self):
        self.edit('tasks.md', self.COMMAND, self.READ + ' Verify by a read of `docs/export.md`.')
        line, = self.lines('verify')
        self.assertTrue(line.startswith('verify tasks.md 1.2 '), line)


    def test_a_statement_with_the_words_of_a_verification(self):
        for read in (' Verify by a read of `README.md`: it tells the reader to verify with `make check` first.',
                     ' Verify by a read of `README.md`: `Verify with` is one of the two forms, and `Covers: none` ends a task.'):
            with self.subTest(read=read):
                self.setUp()
                self.edit('tasks.md', self.COMMAND, read)
                self.assertEqual(self.lines('verify'), [])

    def test_the_phrase_in_a_code_span_is_no_read_check(self):
        self.edit('tasks.md', self.COMMAND, ' Name `Verify by a read of` in the guide, where reviewers verify by a read of the '
                  'file.' + self.COMMAND)
        self.assertEqual(self.lines('verify'), [])

    def test_verify_with_and_no_command_beside_a_read_check(self):
        self.edit('tasks.md', self.COMMAND, ' Verify with pytest.' + self.READ)
        line, = self.lines('verify')
        self.assertTrue(line.startswith('verify tasks.md 1.2 '), line)
        self.assertIn('no backticked command', line)

    def test_a_read_check_of_a_path_outside_the_repository(self):
        for path in ('../notes.md', '/etc/hosts'):
            with self.subTest(path=path):
                self.setUp()
                self.edit('tasks.md', self.COMMAND, f' Verify by a read of `{path}`: it names the flag.')
                line, = self.lines('verify')
                self.assertTrue(line.startswith('verify tasks.md 1.2 '), line)
                self.assertIn('outside the repository', line)


class TaskNumberTests(SpecCheckBase):
    def test_two_tasks_with_one_number(self):
        self.edit('tasks.md', '- [ ] 1.3 Document', '- [ ] 1.2 Document')
        self.edit('tasks.md', "Verify with `rg -n 'changed file' README.md`.", 'Verify by a read of `README.md`: it names the output.')
        line, = self.lines()
        self.assertTrue(line.startswith('number tasks.md 1.2 '), line)

    def test_a_proof_task_that_repeats_a_number(self):
        self.edit('tasks.md', '- [ ] 1.3 ', '- [ ] 3.1 ')
        self.append('tasks.md', '\n## 3. Post-merge\n\n' + ProofTaskTests.PROOF.replace('2.1', '3.1'))
        line, = self.lines()
        self.assertTrue(line.startswith('number tasks.md 3.1 '), line)

    def test_a_repeated_number_when_openspec_cannot_run(self):
        self.edit('tasks.md', '- [ ] 1.3 ', '- [ ] 1.2 ')
        code, lines, err = self.run_check(stub=False)
        self.assertEqual(code, 1, err)
        self.assertEqual([line.split(' ', 1)[0] for line in lines], ['validate', 'number'], lines)

    def test_numbers_that_start_alike(self):
        self.edit('tasks.md', '- [ ] 1.3 ', '- [ ] 1.20 ')
        self.assertEqual(self.lines(), [])


class IntentTests(SpecCheckBase):
    """--intent: the tasks that `## Intent` of review.md names still hold a read check."""

    ITEM = 'The README names the output of the gate.'

    def setUp(self):
        super().setUp()
        self.edit('proposal.md', '## What Changes\n', f'## What Changes\n\n- {self.ITEM}\n')
        self.edit('tasks.md', "Verify with `rg -n 'changed file' README.md`.", 'Verify by a read of `README.md`: it names the output.')

    def drop_read_check(self):
        self.edit('tasks.md', 'Verify by a read of `README.md`: it names the output.', 'Verify with `make docs`.')

    def intent(self, *rows, header='| item | source | requirements |'):
        """The `intent` lines for a review.md whose `## Intent` holds ROWS."""
        review = self.change / 'review.md'
        review.write_text('# Review\n\n## Intent\n\n' + '\n'.join([header, '|---|---|---|', *rows]) + '\n\n## Findings\n\nNone.\n')
        code, lines, err = self.run_check(extra=('--intent', str(review)))
        found = [line for line in lines if line.startswith('intent ')]
        self.assertEqual(code, 1 if found else 0, (lines, err))
        return found

    def row(self, carriers='task 1.3', item=ITEM, source='what-changes'):
        return f'| {item} | {source} | {carriers} |'

    def test_a_read_check_that_is_still_there(self):
        self.assertEqual(self.intent(self.row(), self.row(STALE), self.row('none', source='goal')), [])

    def test_a_removed_read_check(self):
        self.drop_read_check()
        line, = self.intent(self.row())
        self.assertTrue(line.startswith('intent tasks.md 1.3 '), line)
        self.assertIn(self.ITEM, line)

    def test_a_task_beside_a_requirement(self):
        self.drop_read_check()
        line, = self.intent(self.row(f'{STALE}; task 1.3'))
        self.assertTrue(line.startswith('intent tasks.md 1.3 '), line)

    def test_a_removed_task(self):
        line, = self.intent(self.row('task 2.3'))
        self.assertTrue(line.startswith('intent tasks.md 2.3 '), line)

    def test_one_of_two_tasks_lost_its_read_check(self):
        line, = self.intent(self.row('task 1.2; task 1.3'))
        self.assertTrue(line.startswith('intent tasks.md 1.2 '), line)

    def test_an_item_that_the_proposal_dropped(self):
        self.drop_read_check()
        self.assertEqual(len(self.intent(self.row())), 1)
        self.edit('proposal.md', f'- {self.ITEM}\n', '')
        self.assertEqual(self.intent(self.row()), [])

    def test_an_item_over_two_lines_of_the_proposal(self):
        self.drop_read_check()
        self.edit('proposal.md', 'names the output', 'names\n  the output')
        self.assertEqual(len(self.intent(self.row())), 1)

    def test_a_part_of_the_goal(self):
        self.drop_read_check()
        line, = self.intent(self.row(item='A reader knows what the gate prints', source='goal'))
        self.assertTrue(line.startswith('intent tasks.md 1.3 '), line)

    def test_an_item_that_holds_a_pipe(self):
        self.drop_read_check()
        self.edit('proposal.md', self.ITEM, 'The README names `gate | sort`.')
        line, = self.intent(self.row(item='The README names `gate \\| sort`.'))
        self.assertIn('gate | sort', line)

    def test_a_table_that_does_not_parse(self):
        for rows, header in (((f'| {self.ITEM} | task 1.3 |',), '| item | source | requirements |'),
                             ((self.row(),), '| item | source | carriers |')):
            with self.subTest(header=header):
                line, = self.intent(*rows, header=header)
                self.assertTrue(line.startswith('intent review.md - '), line)

    def test_without_the_option_no_table_is_read(self):
        self.drop_read_check()
        self.assertEqual(len(self.intent(self.row())), 1)
        self.assertEqual(self.lines(), [])


class ProofTaskTests(SpecCheckBase):
    PROOF = f'- [ ] 2.1 Run the proof. Verify with `gate --live`. Covers: {STALE}\n'

    def group(self, heading, task=None):
        self.append('tasks.md', f'\n## {heading}\n\n{task or self.PROOF}')

    def test_a_complete_proof_group(self):
        self.group('2. Post-merge')
        self.passes('proof')

    def test_two_commands_in_one_proof_task(self):
        self.group('2. Post-merge', self.PROOF.replace('`gate --live`', '`gate --live` and `gate --dry`'))
        line, = self.lines('proof')
        self.assertTrue(line.startswith('proof tasks.md 2.1 '), line)

    def test_a_proof_task_that_covers_nothing(self):
        self.group('2. Post-merge', self.PROOF.replace(f'Covers: {STALE}', 'Covers: none'))
        line, = self.lines('proof')
        self.assertIn('covers no requirement', line)

    def test_a_heading_with_no_number(self):
        self.group('Post-merge', self.PROOF.replace(f'Covers: {STALE}', 'Covers: none'))
        line, = self.lines('proof')
        self.assertTrue(line.startswith('proof tasks.md 2.1 '), line)

    def test_a_list_item_that_is_no_task_in_the_proof_group(self):
        for item in ('- [ ] 2.2. Run more.', '- [ ] run more', '* [ ] 2.2 run more', '- [ ] **2.2** run more', '-[ ] 2.2 run more'):
            with self.subTest(item):
                self.edit_group(f'{self.PROOF}{item}\n')
                line, = self.lines('proof')
                self.assertIn(item, line)

    def edit_group(self, body):
        path = self.change / 'tasks.md'
        path.write_text(path.read_text().split('\n## 2. Post-merge')[0].rstrip('\n') + f'\n\n## 2. Post-merge\n\n{body}')

    def test_a_heading_inside_a_fence_keeps_the_group(self):
        two = self.PROOF.replace('2.1', '2.2').replace('`gate --live`', '`gate --live` and `gate --dry`')
        self.group('2. Post-merge', f'{self.PROOF}\n```sh\n## not a heading\n```\n\n{two}')
        line, = self.lines('proof')
        self.assertTrue(line.startswith('proof tasks.md 2.2 '), line)

    def test_a_proof_group_with_no_task(self):
        self.group('2. Post-merge', 'Nothing yet.\n')
        line, = self.lines('proof')
        self.assertIn('holds no task', line)

    def test_other_headings_hold_no_proof_task(self):
        two = self.PROOF.replace('`gate --live`', '`gate --live` and `gate --dry`')
        self.group('2. Checks before Post-merge', two)
        self.passes('proof')
        self.group('3. Post-merge', self.PROOF.replace('2.1', '3.1'))
        self.group('4. Docs', two.replace('2.1', '4.1'))
        self.passes('proof')


class BreakingTests(SpecCheckBase):
    def removed(self):
        self.deltas(lambda deltas: deltas.append(self.delta('review-gates', 'REMOVED', 'The gate warns')))

    def test_removed_without_breaking(self):
        self.removed()
        line, = self.lines('breaking')
        self.assertIn('The gate warns', line)

    def test_removed_with_breaking(self):
        self.removed()
        self.edit('proposal.md', '## What Changes\n', '## What Changes\n\n- **BREAKING** The gate stops warning.\n')
        self.passes('breaking')


class CapabilityTests(SpecCheckBase):
    def test_an_unknown_capability(self):
        self.deltas(lambda deltas: deltas.append(self.delta('review-mail', 'MODIFIED', 'The gate mails the author')))
        line, = self.lines('capability')
        self.assertTrue(line.startswith('capability specs/review-mail/spec.md '), line)

    def test_a_new_capability(self):
        self.deltas(lambda deltas: deltas.append(self.delta('review-mail', 'ADDED', 'The gate mails the author')))
        self.passes('capability')

    def test_proposal_bullets_are_no_capability(self):
        """With no specs/, OpenSpec reads the proposal's bullets as deltas with no requirement."""
        self.deltas(lambda deltas: deltas.append({'spec': 'BREAKING', 'operation': 'MODIFIED', 'description': 'a bullet'}))
        self.passes('capability')


if __name__ == '__main__':
    unittest.main()
