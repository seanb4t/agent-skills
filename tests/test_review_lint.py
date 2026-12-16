import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import random
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).parents[1]
SCRIPT = ROOT / 'plugins/sb-agent-skills/skills/review-lint/scripts/review_lint.py'
FIXTURES = ROOT / 'tests/fixtures/review-lint'
spec = importlib.util.spec_from_file_location('review_lint', SCRIPT)
rl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rl)

NOWHERE = '/nonexistent-review-lint-root'
RNG = random.Random()

# (fixture, section, kind, lines): every finding a RED fixture must produce, and nothing else.
RED = [
    ('go/narrating-comment.red.diff', 'gates', 'narrating-comment', {15, 18}),
    ('python/narrating-comment.red.diff', 'gates', 'narrating-comment', {3, 8}),
    ('yaml/narrating-comment.red.diff', 'gates', 'narrating-comment', {8, 10}),
    ('go/time-based-test.red.diff', 'gates', 'time-based-test', {10, 11}),
    ('python/time-based-test.red.diff', 'gates', 'time-based-test', {8, 10}),
    ('markdown/docs-version-literal.red.diff', 'gates', 'docs-version-literal', {10}),
    ('yaml/renovate-invisible-pin.red.diff', 'gates', 'renovate-invisible-pin', {4, 10, 11, 12, 13}),
    ('go/third-party-behaviour.red.diff', 'nominations', 'third-party-behaviour', {9}),
    ('python/third-party-behaviour.red.diff', 'nominations', 'third-party-behaviour', {7}),
    ('rust/third-party-behaviour.red.diff', 'nominations', 'third-party-behaviour', {5, 19}),
    ('bats/test-of-test.red.diff', 'nominations', 'test-of-test', {4}),
    ('go/test-of-test.red.diff', 'nominations', 'test-of-test', {9}),
    ('python/test-of-test.red.diff', 'nominations', 'test-of-test', {4, 12}),
    ('rust/test-of-test.red.diff', 'nominations', 'test-of-test', {5}),
    ('typescript/test-of-test.red.diff', 'nominations', 'test-of-test', {3, 10}),
    ('bats/doc-text-test.red.diff', 'nominations', 'doc-text-test', {4, 8, 13}),
    ('go/doc-text-test.red.diff', 'nominations', 'doc-text-test', {10}),
    ('python/doc-text-test.red.diff', 'nominations', 'doc-text-test', {7, 12}),
    ('rust/doc-text-test.red.diff', 'nominations', 'doc-text-test', {5, 17}),
    ('typescript/doc-text-test.red.diff', 'nominations', 'doc-text-test', {6, 11}),
    ('markdown/prose-not-ste.red.diff', 'nominations', 'prose-not-ste', {10, 11, 12}),
]


def lint_fixture(name):
    return rl.lint((FIXTURES / name).read_text(), NOWHERE)


def added(path, lines, start=1, context_before=()):
    """A one-hunk diff that adds `lines` to `path` after the given context lines."""
    body = [' ' + text for text in context_before] + ['+' + text for text in lines]
    old = len(context_before)
    header = '@@ -{},{} +{},{} @@'.format(start, old, start, old + len(lines))
    return '\n'.join(['diff --git a/{0} b/{0}'.format(path), '--- a/' + path, '+++ b/' + path, header] + body) + '\n'


def gates(diff, root=NOWHERE):
    return [(item['gate'], item['line']) for item in rl.lint(diff, root)['gates']]


def nominations(diff, root=NOWHERE):
    return [(item['gate'], item['line']) for item in rl.lint(diff, root)['nominations']]


def reasons(diff):
    return [(item['path'], item['line'], item['reason']) for item in rl.lint(diff, NOWHERE)['nominations']]


def fresh_version():
    return '{}.{}.{}'.format(RNG.randint(0, 40), RNG.randint(0, 99), RNG.randint(0, 999))


def fresh_date():
    return '20{:02d}-{:02d}-{:02d}'.format(RNG.randint(10, 39), RNG.randint(1, 12), RNG.randint(1, 28))


def run_main(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        status = rl.main(list(argv))
    return status, out.getvalue(), err.getvalue()


class FixtureTests(unittest.TestCase):
    def test_every_red_fixture_produces_exactly_its_findings(self):
        for name, section, kind, lines in RED:
            with self.subTest(name):
                report = lint_fixture(name)
                found = {(item['gate'], item['line']) for item in report[section]}
                self.assertEqual(found, {(kind, line) for line in lines})
                other = 'nominations' if section == 'gates' else 'gates'
                self.assertEqual(report[other], [])

    def test_every_green_fixture_produces_nothing(self):
        greens = sorted(FIXTURES.glob('*/*.green.diff'))
        self.assertEqual(len(greens), len(RED))
        for path in greens:
            with self.subTest(path.name):
                self.assertEqual(lint_fixture(path.relative_to(FIXTURES)), {'gates': [], 'nominations': []})

    def test_findings_carry_the_contract_fields(self):
        report = lint_fixture('python/narrating-comment.red.diff')
        first = report['gates'][0]
        self.assertEqual(set(first), {'gate', 'rule', 'path', 'line', 'excerpt', 'reason'})
        self.assertEqual((first['path'], first['rule']), ('scripts/sync.py', 'comments-say-what'))
        nomination = lint_fixture('python/third-party-behaviour.red.diff')['nominations'][0]
        self.assertEqual(nomination['reason'], 'third-party-behaviour')
        self.assertNotIn('rule', nomination)


class SpecScenarioTests(unittest.TestCase):
    def test_narrating_comment_names_file_and_line(self):
        diff = added('scripts/tool.py', ['x = 1', '# added 2026-10-17 to fix the flaky test, see PR 42'])
        report = rl.lint(diff, NOWHERE)
        self.assertEqual([(i['gate'], i['path'], i['line']) for i in report['gates']],
                         [('narrating-comment', 'scripts/tool.py', 2)])

    def test_clean_diff_is_empty_and_exits_0(self):
        diff = added('scripts/tool.py', ['# The cache must stay below 1 GiB, or the runner evicts it.', 'x = 1'])
        with tempfile.NamedTemporaryFile('w', suffix='.diff', delete=False) as handle:
            handle.write(diff)
        self.addCleanup(os.unlink, handle.name)
        status, out, _ = run_main('--root', NOWHERE, handle.name)
        self.assertEqual((status, out), (0, ''))

    def test_sleep_in_a_test(self):
        self.assertEqual(gates(added('tests/test_tool.py', ['    time.sleep(2)'])), [('time-based-test', 1)])

    def test_third_party_test_is_a_nomination_not_a_gate(self):
        diff = added('tests/test_plan.py', [
            "    proc = subprocess.run(['terraform', 'plan'])",
            '    assert proc.returncode == 0'])
        report = rl.lint(diff, NOWHERE)
        self.assertEqual(report['gates'], [])
        self.assertEqual([(i['line'], i['reason']) for i in report['nominations']], [(1, 'third-party-behaviour')])

    def test_json_output_is_one_object_and_nothing_else(self):
        with tempfile.NamedTemporaryFile('w', suffix='.diff', delete=False) as handle:
            handle.write((FIXTURES / 'python/narrating-comment.red.diff').read_text())
        self.addCleanup(os.unlink, handle.name)
        status, out, _ = run_main('--json', '--root', NOWHERE, handle.name)
        report = json.loads(out)
        self.assertEqual(set(report), {'gates', 'nominations'})
        self.assertEqual(status, 1)


class NarratingCommentTests(unittest.TestCase):
    def test_fresh_dates_in_every_comment_syntax(self):
        for path, marker in (('a.py', '#'), ('a.go', '//'), ('a.lua', '--'), ('a.ts', '/*'), ('a.yaml', '#'),
                             ('Dockerfile', '#'), ('dot_config/x.toml.tmpl', '#'), ('bin/tool', '#')):
            date = fresh_date()
            text = '    {} Moved here on {} with the new layout'.format(marker, date)
            self.assertEqual(gates(added(path, [text])), [('narrating-comment', 1)], text)

    def test_fresh_references_in_varied_case(self):
        number = RNG.randint(10, 99999)
        for phrase in ('PR {}', 'pr #{}', 'Pull Request {}', 'see #{}', 'issue {}', 'INC-{}'):
            text = '# Keep the retry; ' + phrase.format(number)
            self.assertEqual(gates(added('a.py', [text])), [('narrating-comment', 1)], text)

    def test_fresh_commit_hash(self):
        digest = '{:x}'.format(RNG.getrandbits(40)).rjust(10, '7')
        self.assertEqual(gates(added('a.go', ['// Follows the parser since {}'.format(digest)])), [('narrating-comment', 1)])

    def test_history_phrases(self):
        for text in ('# Previously this ran twice.', '# We switched to uv.', '# No longer needed by the API.',
                     '# Added in the cleanup.', '# As discussed, keep it.', '# Benchmarked at 3x faster.'):
            self.assertEqual(gates(added('a.sh', [text])), [('narrating-comment', 1)], text)

    def test_constraint_comments_and_directives_pass(self):
        lines = ['#!/usr/bin/env bash', '# -*- coding: utf-8 -*-', '# shellcheck disable=SC2034',
                 '# Must stay below 30 seconds; the caller times out at 30.', '# UTF-8 only. SHA-256 digests.',
                 '# Copyright 2026 Sean Brandt', '# The list holds 255 entries at most.',
                 '# renovate: datasource=github-releases depName=o/r']
        self.assertEqual(gates(added('a.sh', lines)), [])

    def test_docs_and_markdown_are_not_comment_checked(self):
        self.assertEqual(gates(added('README.md', ['# Added in PR 12'])), [])
        self.assertEqual(gates(added('docs/notes.txt', ['# Added in PR 12'])), [])

    def test_trailing_code_comment_and_strings_are_not_whole_line_comments(self):
        self.assertEqual(gates(added('a.py', ["url = 'https://example.invalid/#12'", 'x = 1  # see PR 12'])), [])


class TimeBasedTestTests(unittest.TestCase):
    def test_waits_in_test_files(self):
        cases = [('tests/test_a.py', '    time.sleep({})'.format(RNG.choice(['0.5', '1', '30']))),
                 ('pkg/a_test.go', '\ttime.Sleep(time.Second)'),
                 ('web/a.test.ts', '  await new Promise(r => setTimeout(r, 50))'),
                 ('web/a.spec.js', '  await page.waitForTimeout(100)'),
                 ('tests/a.bats', '  run sleep 3'),
                 ('tests/test_b.py', '    await asyncio.sleep(0.1)'),
                 ('tests/test_c.py', '    while datetime.now() < until:')]
        for path, text in cases:
            self.assertEqual(gates(added(path, [text])), [('time-based-test', 1)], (path, text))

    def test_non_waits_pass(self):
        lines = ['    await asyncio.sleep(0)', '    time.sleep(0.0)', '    def sleep(self, seconds):',
                 '    async def sleep(self, seconds):', '    clock.sleep(5)', '    now = time.time()',
                 '    # time.sleep(2) would make this flaky']
        self.assertEqual(gates(added('tests/test_a.py', lines)), [])

    def test_waits_inside_string_literals_pass_outside_shell(self):
        lines = ["    cases = ['time.sleep(2)', \"time.Sleep(1)\"]", '    msg = `setTimeout(r, 5)`']
        self.assertEqual(gates(added('tests/test_a.py', lines)), [])
        self.assertEqual(gates(added('tests/a.bats', ['  run bash -c "sleep 2"'])), [('time-based-test', 1)])

    def test_sleep_outside_tests_passes(self):
        self.assertEqual(gates(added('src/poller.py', ['    time.sleep(2)'])), [])
        self.assertEqual(gates(added('tests/fixtures/x/test_a.py', ['    time.sleep(2)'])), [])


class DocsVersionTests(unittest.TestCase):
    def test_fresh_versions_in_live_docs(self):
        version = fresh_version()
        for text in ('Install it at {}.', 'Pin v{} today.', 'The image `tool:{}` works.'):
            line = text.format(version)
            self.assertEqual(gates(added('docs/reference/a.md', [line], start=9)), [('docs-version-literal', 9)], line)

    def test_every_version_on_the_line_is_named(self):
        report = rl.lint(added('docs/reference/a.md', ['Use 1.2.3 or v4.5.'], start=9), NOWHERE)
        self.assertEqual(report['gates'][0]['reason'], '1.2.3, v4.5')

    def test_addresses_dated_docs_and_logs_pass(self):
        address = '{}.{}.{}.{}'.format(*(RNG.randint(1, 254) for _ in range(4)))
        self.assertEqual(gates(added('docs/reference/a.md', ['The host is {}.'.format(address)], start=9)), [])
        for path in ('docs/decisions/2026-10-17-pin.md', 'docs/log.md'):
            self.assertEqual(gates(added(path, ['Pinned {}.'.format(fresh_version())], start=9)), [], path)

    def test_front_matter_from_the_diff(self):
        lines = ['---', 'type: Reference', 'title: "Read for version {}"'.format(fresh_version()), '---', '', 'Body.']
        self.assertEqual(gates(added('docs/reference/new.md', lines)), [])

    def test_front_matter_from_the_file_on_disk(self):
        with tempfile.TemporaryDirectory() as root:
            page = Path(root, 'docs/reference/a.md')
            page.parent.mkdir(parents=True)
            page.write_text('---\ntype: Reference\nsources: []\n---\n\n# A\n')
            inside = added('docs/reference/a.md', ['note: v{}'.format(fresh_version())], start=3)
            after = added('docs/reference/a.md', ['Uses {}.'.format(fresh_version())], start=6)
            self.assertEqual(gates(inside, root), [])
            self.assertEqual(gates(after, root), [('docs-version-literal', 6)])


class PinTests(unittest.TestCase):
    def test_fresh_invisible_pins(self):
        version = fresh_version()
        cases = [('scripts/install.sh', 'TOOL_VERSION={}'.format(version)),
                 ('scripts/install.sh', 'export CLI_VERSION="v{}"'.format(version)),
                 ('Dockerfile', 'ARG HELM_VERSION={}'.format(version)),
                 ('Makefile', '\tpip3 install "black[jupyter]=={}"'.format(version)),
                 ('Makefile', '\tuvx ruff@{} check'.format(version)),
                 ('.github/workflows/a.yml', '      - run: cargo install just --version {}'.format(version)),
                 ('.github/workflows/a.yml', '      - run: npm install -g @scope/tool@{}'.format(version))]
        for path, text in cases:
            self.assertEqual(gates(added(path, [text])), [('renovate-invisible-pin', 1)], text)

    def test_annotated_and_managed_pins_pass(self):
        version = fresh_version()
        lines = ['# renovate: datasource=github-releases depName=o/tool', 'TOOL_VERSION={}'.format(version),
                 'version = "{}"'.format(version), 'FROM python:{}-slim'.format(version),
                 '      - uses: o/action@v{}'.format(version)]
        self.assertEqual(gates(added('scripts/install.sh', lines)), [])


class ThirdPartyTests(unittest.TestCase):
    def test_assertion_beyond_the_window_is_not_nominated(self):
        lines = ["    subprocess.run(['git', 'init'])"] + ['    x = {}'.format(i) for i in range(6)] + \
                ['    assert proc.returncode == 0']
        self.assertEqual(nominations(added('tests/test_a.py', lines)), [])

    def test_bats_run_with_status_check(self):
        lines = ['  run kubectl get pods', '  [ "$status" -eq 0 ]', '  assert_output --partial Running']
        self.assertEqual(nominations(added('tests/pods.bats', lines)), [('third-party-behaviour', 1)])


class TestScopeScenarioTests(unittest.TestCase):
    README_READ = "    text = Path('README.md').read_text()"
    INCLUDE_README = '    let text = include_str!("../README.md");'

    def test_import_of_a_test_module(self):
        report = rl.lint(added('tests/test_report.py', ['from test_export import build_rows']), NOWHERE)
        self.assertEqual([(i['line'], i['reason']) for i in report['nominations']], [(1, 'test-of-test')])
        self.assertEqual(report['gates'], [])

    def test_start_of_the_test_runner(self):
        diff = added('tests/test_report.py', ["    subprocess.run(['pytest', 'tests/test_export.py'])"])
        self.assertEqual(reasons(diff), [('tests/test_report.py', 1, 'test-of-test')])

    def test_read_of_a_prose_document_exits_0(self):
        diff = added('tests/test_readme.py', [self.README_READ])
        self.assertEqual(reasons(diff), [('tests/test_readme.py', 1, 'doc-text-test')])
        with tempfile.NamedTemporaryFile('w', suffix='.diff', delete=False) as handle:
            handle.write(diff)
        self.addCleanup(os.unlink, handle.name)
        status, out, _ = run_main('--json', '--root', NOWHERE, handle.name)
        self.assertEqual(status, 0)
        self.assertEqual([i['reason'] for i in json.loads(out)['nominations']], ['doc-text-test'])

    def test_write_of_a_prose_document_is_not_nominated(self):
        diff = added('tests/test_notes.py', ["    (tmp / 'notes.md').write_text('draft')", "    text = (tmp / 'notes.md').read_text()"])
        self.assertEqual(reasons(diff), [('tests/test_notes.py', 2, 'doc-text-test')])

    def test_read_of_a_prose_document_outside_a_test_is_not_nominated(self):
        diff = added('src/export.py', [self.README_READ]) + added('tests/test_export.py', [self.README_READ])
        self.assertEqual(reasons(diff), [('tests/test_export.py', 1, 'doc-text-test')])

    def test_import_of_the_test_library_is_not_nominated(self):
        diff = added('tests/test_export.py', ['import pytest', "@pytest.mark.parametrize('n', [1, 2])", 'import test_rows'])
        self.assertEqual(reasons(diff), [('tests/test_export.py', 3, 'test-of-test')])
        self.assertEqual(reasons(added('pkg/export_test.go', ['import "testing"'])), [])

    def test_open_of_a_prose_document_to_write_is_not_nominated(self):
        diff = added('tests/test_notes.py', ["    open('notes.md', 'w')", "    open('notes.md', 'r')"])
        self.assertEqual(reasons(diff), [('tests/test_notes.py', 2, 'doc-text-test')])

    def test_method_open_of_a_prose_document_to_write_is_not_nominated(self):
        diff = added('tests/test_notes.py', ["    with (tmp / 'notes.md').open('w') as handle:", "    Path('README.md').open()"])
        self.assertEqual(reasons(diff), [('tests/test_notes.py', 2, 'doc-text-test')])

    def test_runner_name_as_an_argument_of_another_tool(self):
        diff = added('tests/test_env.py', ["    proc = subprocess.run(['pip', 'install', 'pytest'])",
                                           '    assert proc.returncode == 0'])
        self.assertIn(('tests/test_env.py', 1, 'third-party-behaviour'), reasons(diff))

    def test_tool_with_test_as_a_later_argument(self):
        diff = added('tests/test_build.py', ["    subprocess.run(['cargo', 'build', '--features', 'test'])",
                                             "    subprocess.run(['cargo', 'test'])"])
        self.assertEqual(reasons(diff), [('tests/test_build.py', 2, 'test-of-test')])

    def test_the_detail_names_what_was_matched(self):
        diff = added('tests/test_a.py', ['from tests.test_export import build_rows', "    subprocess.run(['go', 'test', './...'])",
                                         "    text = Path('README.md').read_text()"])
        self.assertEqual([item['detail'] for item in rl.lint(diff, NOWHERE)['nominations']],
                         ['imports the test module tests.test_export', 'starts the test runner go test',
                          'reads the prose file README.md'])

    def test_open_with_the_mode_argument(self):
        diff = added('tests/test_notes.py', ["    open('notes.md', mode='w')", "    open('notes.md', mode='rb')"])
        self.assertEqual(reasons(diff), [('tests/test_notes.py', 2, 'doc-text-test')])

    def test_shell_test_reads_a_prose_document(self):
        diff = added('tests/readme.bats', ["  grep -q 'export' README.md"])
        self.assertEqual(reasons(diff), [('tests/readme.bats', 1, 'doc-text-test')])

    def test_runner_through_a_package_tool_is_nominated_once(self):
        diff = added('tests/test_web.py', ["    proc = subprocess.run(['npm', 'test'])", '    assert proc.returncode == 0'])
        self.assertEqual(reasons(diff), [('tests/test_web.py', 1, 'test-of-test')])

    def test_rust_test_file_reads_a_prose_document(self):
        diff = added('tests/cli.rs', ['    let text = std::fs::read_to_string("README.md").unwrap();'])
        self.assertEqual(reasons(diff), [('tests/cli.rs', 1, 'doc-text-test')])

    def test_rust_unit_test_in_a_source_file(self):
        diff = added('src/lib.rs', ['#[test]', self.INCLUDE_README])
        self.assertEqual(reasons(diff), [('src/lib.rs', 2, 'doc-text-test')])

    def test_rust_source_line_outside_a_test_is_not_nominated(self):
        diff = (added('src/lib.rs', ['#![doc = include_str!("../README.md")]'])
                + added('src/lib.rs', ['#[test]', self.INCLUDE_README], start=40))
        self.assertEqual(reasons(diff), [('src/lib.rs', 41, 'doc-text-test')])

    def test_open_of_a_prose_document_to_read(self):
        diff = added('tests/test_readme.py', ["    open('README.md', encoding='utf-8')"])
        self.assertEqual(reasons(diff), [('tests/test_readme.py', 1, 'doc-text-test')])

    def test_runner_through_the_interpreter(self):
        diff = added('tests/test_all.py', ["    subprocess.run([sys.executable, '-m', 'pytest', 'tests/a.py'])"])
        self.assertEqual(reasons(diff), [('tests/test_all.py', 1, 'test-of-test')])

    def test_shell_test_reads_a_prose_document_through_run(self):
        diff = added('tests/readme.bats', ['  run grep -q export README.md'])
        self.assertEqual(reasons(diff), [('tests/readme.bats', 1, 'doc-text-test')])

    def test_rust_test_runs_a_tool(self):
        diff = added('tests/cli.rs', ['    let status = Command::new("terraform").arg("validate").status().unwrap();',
                                      '    assert!(status.success());'])
        self.assertEqual(reasons(diff), [('tests/cli.rs', 1, 'third-party-behaviour')])

    def test_rust_code_compiled_only_outside_a_test_is_not_nominated(self):
        diff = (added('src/lib.rs', ['#[cfg(not(test))]', self.INCLUDE_README])
                + added('src/lib.rs', ['#[cfg(test)]', self.INCLUDE_README], start=40))
        self.assertEqual(reasons(diff), [('src/lib.rs', 41, 'doc-text-test')])


class TestCodeTests(unittest.TestCase):
    READ = '    let text = include_str!("../README.md");'

    def test_rust_test_attributes(self):
        for attribute in ('#[test]', '#[cfg(test)]', '    #[tokio::test]', '#[tokio::test(flavor = "multi_thread")]',
                          '#[cfg(test)] mod tests {', '#[rstest]', '#[rstest::rstest]', '#[rstest(case(1), case(2))]'):
            self.assertEqual(reasons(added('src/lib.rs', [attribute, self.READ])), [('src/lib.rs', 2, 'doc-text-test')], attribute)
        for attribute in ('#[cfg(not(test))]', '#[inline]', '// #[test]', '#[cfg(feature = "test")]', '#[rstest_reuse::apply(rows)]'):
            self.assertEqual(reasons(added('src/lib.rs', [attribute, self.READ])), [], attribute)

    def test_rust_attribute_on_an_unchanged_line_counts(self):
        diff = added('src/lib.rs', [self.READ], start=30, context_before=['#[cfg(test)]', 'mod tests {'])
        self.assertEqual(reasons(diff), [('src/lib.rs', 32, 'doc-text-test')])

    def test_rust_attribute_below_the_line_or_in_another_hunk_does_not_count(self):
        diff = added('src/lib.rs', [self.READ, '#[test]', self.READ]) + added('src/lib.rs', [self.READ], start=40)
        self.assertEqual(reasons(diff), [('src/lib.rs', 3, 'doc-text-test')])

    def test_the_three_nominations_share_the_rust_rule(self):
        lines = ['#[cfg(test)]', '    let status = Command::new("cargo").arg("test").status().unwrap();', self.READ,
                 '    let output = Command::new("git").arg("status").output().unwrap();', '    assert!(output.status.success());']
        self.assertEqual(reasons(added('src/lib.rs', lines)),
                         [('src/lib.rs', 2, 'test-of-test'), ('src/lib.rs', 3, 'doc-text-test'), ('src/lib.rs', 4, 'third-party-behaviour')])
        self.assertEqual(reasons(added('src/lib.rs', lines[1:])), [])

    def test_only_rust_source_files_follow_the_attribute(self):
        self.assertEqual(reasons(added('src/export.py', ['#[test]', "    text = Path('README.md').read_text()"])), [])

    def test_data_files_are_not_test_code(self):
        lines = ['from test_export import build_rows', "text = Path('README.md').read_text()"]
        self.assertEqual(reasons(added('tests/fixtures/sample/test_a.py', lines)), [])
        self.assertEqual(len(reasons(added('tests/sample/test_a.py', lines))), 2)


class TestOfTestTests(unittest.TestCase):
    def nominated(self, path, text):
        return reasons(added(path, [text])) == [(path, 1, 'test-of-test')]

    def test_imports_of_test_modules(self):
        cases = [('tests/test_a.py', 'import test_export'), ('tests/test_a.py', 'import os, test_export as export'),
                 ('tests/test_a.py', 'from tests.test_export import build_rows'),
                 ('tests/test_a.py', '    from .test_export import build_rows'),
                 ('tests/test_a.py', 'from tests import test_export'), ('tests/test_a.py', 'from . import test_export'),
                 ('tests/test_a.py', 'from app.tests.unit import rows, test_export as export'),
                 ('tests/test_a.py', 'from .. import (test_export)'),
                 ('web/a.test.ts', "import { rows } from './export.test'"),
                 ('web/a.spec.js', "const { rows } = require('../export.spec.js')"),
                 ('web/__tests__/a.mjs', "const rows = await import('./export.test.mjs')")]
        for path, text in cases:
            self.assertTrue(self.nominated(path, text), text)

    def test_other_imports_pass(self):
        cases = [('tests/test_a.py', 'import pytest'), ('tests/test_a.py', 'from unittest import TestCase'),
                 ('tests/test_a.py', 'from test import support'), ('tests/test_a.py', 'from . import helpers'),
                 ('tests/test_a.py', 'from app.network import test_connection'), ('tests/test_a.py', 'from tests import latest_export'), ('tests/test_a.py', 'import latest_export'),
                 ('tests/test_a.py', "names = ['import test_export']"),
                 ('pkg/a_test.go', 'import "testing"'),
                 ('web/a.test.ts', "import { expect, test } from 'vitest'"),
                 ('web/a.test.ts', "import { test } from '@playwright/test'"),
                 ('web/a.test.ts', "import { rows } from './export'"),
                 ('tests/test_a.py', "from './export.test' import rows")]
        self.assertTrue(self.nominated('tests/test_a.py', 'import test_export'))
        for path, text in cases:
            self.assertEqual(reasons(added(path, [text])), [], text)

    def test_runner_starts_in_every_call_shape(self):
        cases = [('tests/test_a.py', "    subprocess.check_call(['jest', '--ci'])"),
                 ('tests/test_a.py', "    os.system('cd web && pnpm test')"),
                 ('tests/test_a.py', "    subprocess.run(f'{sys.executable} -m pytest -q', shell=True)"),
                 ('tests/test_a.py', "    subprocess.run([sys.executable, '-m', 'unittest'])"),
                 ('tests/test_a.py', "    subprocess.run(['make', 'test'])"),
                 ('tests/test_a.py', "    code = pytest.main(['tests/test_export.py', '-q'])"),
                 ('pkg/a_test.go', '\tout, err := exec.Command("go", "test", "./...").CombinedOutput()'),
                 ('pkg/a_test.go', '\tcmd := exec.CommandContext(ctx, "go", "test", "./...")'),
                 ('tests/cli.rs', '    let status = Command::new("cargo").arg("test").status().unwrap();'),
                 ('web/a.test.ts', "  execSync('yarn test')"),
                 ('web/a.test.ts', "  spawnSync('node_modules/.bin/vitest', ['run'])"),
                 ('web/a.test.ts', "  await execa('npm', ['run', 'test'])"),
                 ('tests/a.bats', '  run bats tests/other.bats'),
                 ('tests/a.bats', '  run npm test'), ('tests/a.bats', '  run -1 npm test'),
                 ('tests/a.bats', '  bats other.bats'), ('tests/a.bats', 'bats other.bats'),
                 ('tests/a.bats', '  ! make test'), ('tests/a.bats', '  out=$(pytest -q)'),
                 ('tests/a.bats', '  out="$(node_modules/.bin/vitest)"'), ('tests/a.bats', '  out=$(npm test)')]
        for path, text in cases:
            self.assertTrue(self.nominated(path, text), text)

    def test_other_process_starts_pass(self):
        cases = [('tests/test_a.py', "    subprocess.run(['npm', 'install'], cwd=test_dir)"),
                 ('tests/test_a.py', "    subprocess.run(['npm', 'publish', '--tag', 'test'])"),
                 ('tests/test_a.py', "    subprocess.run(['go', 'vet', './...'], env={'MODE': 'test'})"),
                 ('tests/test_a.py', "    subprocess.run(['pip', 'install', 'pytest-cov'])"),
                 ('tests/test_a.py', "    subprocess.run(['gofmt', '-l', 'test'])"),
                 ('pkg/a_test.go', '\tout, err := exec.Command("go", "run", "testdata/gen.go").CombinedOutput()'),
                 ('tests/test_a.py', "    subprocess.run(['git', 'add', 'tests/test_pytest_plugin.py'])"),
                 ('tests/test_a.py', "    subprocess.run([sys.executable, 'scripts/export.py', 'test'])"),
                 ('tests/test_a.py', "    subprocess.run([sys.executable, 'scripts/not_pytest'])"),
                 ('tests/test_a.py', "    runner = 'pytest'"),
                 ('pkg/a_test.go', '\tout, err := exec.Command("go", "run", "./cmd/export").CombinedOutput()'),
                 ('tests/cli.rs', '    let status = Command::new("cargo").arg("build").status().unwrap();'),
                 ('tests/test_a.py', "    subprocess.run(['make', 'build'])"),
                 ('tests/test_a.py', '    unittest.main()'), ('tests/test_a.py', '    pytest.main()'),
                 ('tests/test_a.py', "    sys.exit(pytest.main([__file__, '-q']))"),
                 ('tests/a.bats', '  run ./bin/export --pytest-style'),
                 ('tests/a.bats', '@test "starts pytest" {'), ('tests/a.bats', '  echo "bats other.bats"'),
                 ('tests/a.bats', '  bats_require_minimum_version 1.5.0'), ('tests/a.bats', '  make build test-data')]
        self.assertTrue(self.nominated('tests/test_a.py', "    subprocess.run(['pytest'])"))
        for path, text in cases:
            self.assertEqual(reasons(added(path, [text])), [], text)

    def test_runner_start_outside_a_test_passes(self):
        self.assertEqual(reasons(added('scripts/ci.py', ["subprocess.run(['pytest', 'tests/'])"])), [])
        self.assertTrue(self.nominated('tests/test_ci.py', "subprocess.run(['pytest', 'tests/'])"))


class DocTextTests(unittest.TestCase):
    def nominated(self, path, text):
        return reasons(added(path, [text])) == [(path, 1, 'doc-text-test')]

    def test_read_forms_of_every_language(self):
        cases = [('tests/test_a.py', "    with open(ROOT / 'LICENSE') as handle:"),
                 ('tests/test_a.py', "    text = Path('README.md').open(encoding='utf-8').read()"),
                 ('tests/test_a.py', "    with io.open('README.md', 'r') as handle:"),
                 ('tests/test_a.py', "    open(os.path.join(ROOT, 'docs', 'a.rst'), 'rb')"),
                 ('tests/test_a.py', '    open(os.path.join(ROOT, "CHANGELOG"), mode="r", encoding="utf-8")'),
                 ('pkg/a_test.go', '\tdata, err := os.ReadFile("README.md")'),
                 ('tests/cli.rs', '    let bytes = fs::read("docs/guide.adoc").unwrap();'),
                 ('tests/cli.rs', '    let text = fs::read_to_string("NOTICE.txt").unwrap();'),
                 ('tests/cli.rs', '    let text = include_str!("../README");'),
                 ('web/a.test.ts', "  const text = readFileSync('README.md', 'utf8')"),
                 ('web/a.spec.jsx', "  const text = await readFile('docs/guide.mdx', 'utf8')"),
                 ('tests/a.bats', '  cat README.md'), ('tests/a.bats', '  run rg -c export docs/guide.rst'),
                 ('tests/a.bats', '  [ "$(head -n 1 CHANGELOG.md)" = "# Changelog" ]'),
                 ('tests/a.bats', '  run tail -n 1 LICENSE'), ('tests/a.bats', '  ! grep -q export README.md'),
                 ('tests/a.bats', '  run ! grep -q export README.md'), ('tests/a.bats', '  run -1 grep -q export README.md')]
        for path, text in cases:
            self.assertTrue(self.nominated(path, text), text)

    def test_writes_and_other_files_pass(self):
        cases = [('tests/test_a.py', "    text = Path('config.toml').read_text()"),
                 ('tests/test_a.py', "    with (tmp / 'notes.md').open('w') as handle:"),
                 ('tests/test_a.py', "    webbrowser.open('docs/guide.md')"),
                 ('tests/test_a.py', "    if path.suffix == '.md': text = path.read_text()"),
                 ('tests/test_a.py', "    open(os.path.join(tmp, 'notes.md'), 'wb')"),
                 ('tests/test_a.py', "    open('notes.md', 'a', encoding='utf-8')"),
                 ('tests/test_a.py', "    open('notes.md', mode)"),
                 ('tests/test_a.py', "    data = urlopen('https://example.invalid/README.md')"),
                 ('pkg/a_test.go', '\terr := os.WriteFile("notes.md", data, 0o600)'),
                 ('pkg/a_test.go', '\tdata, err := os.ReadFile("rows.csv")'),
                 ('tests/cli.rs', '    fs::write("notes.md", "draft").unwrap();'),
                 ('tests/cli.rs', '    let text = fs::read_to_string("README.html").unwrap();'),
                 ('web/a.test.ts', "  writeFileSync('notes.md', 'draft')"),
                 ('web/a.test.ts', "  const text = readFileSync('package.json', 'utf8')"),
                 ('tests/a.bats', '  echo draft > notes.md'), ('tests/a.bats', '  run ./bin/export --grep README.md'),
                 ('tests/a.bats', '  grep -q export rows.log'),
                 ('tests/test_a.py', "    grep -q 'export' README.md")]
        self.assertTrue(self.nominated('tests/test_a.py', "    text = Path('notes.md').read_text()"))
        for path, text in cases:
            self.assertEqual(reasons(added(path, [text])), [], text)

    def test_a_read_form_belongs_to_its_language(self):
        self.assertEqual(reasons(added('pkg/a_test.go', ['\ttext := read_text("README.md")'])), [])
        self.assertTrue(self.nominated('tests/test_a.py', '    text = read_text("README.md")'))


class ProseTests(unittest.TestCase):
    def test_code_fences_tables_and_headings_pass(self):
        lines = ['## Why; and how', '', '```bash', 'a; b', '```', '', '| a; b | c |', 'Restart it. It can hang.']
        self.assertEqual(nominations(added('docs/reference/a.md', lines, start=9)), [])

    def test_only_docs_markdown_is_checked(self):
        self.assertEqual(nominations(added('README.md', ['You should do this; now.'])), [])


class ParserTests(unittest.TestCase):
    def test_added_lines_that_look_like_headers_stay_in_the_hunk(self):
        inner = ['diff --git a/x.py b/x.py', '--- a/x.py', '+++ b/x.py', '@@ -1 +1,2 @@', '+# Added in PR 99', ' x = 1']
        diff = added('tests/fixtures/sample.diff', inner) + added('a.py', ['# added in PR 7'])
        report = rl.lint(diff, NOWHERE)
        self.assertEqual([(i['path'], i['line']) for i in report['gates']], [('a.py', 1)])

    def test_deleted_file_and_removed_lines_are_skipped(self):
        diff = ('diff --git a/a.py b/a.py\n--- a/a.py\n+++ /dev/null\n@@ -1,1 +0,0 @@\n-# added in PR 1\n'
                'diff --git a/b.py b/b.py\n--- a/b.py\n+++ b/b.py\n@@ -3,2 +3,2 @@\n x = 1\n-# old in PR 2\n+# Holds the lock.\n')
        self.assertEqual(rl.lint(diff, NOWHERE), {'gates': [], 'nominations': []})

    def test_line_numbers_follow_context_and_removals(self):
        diff = ('diff --git a/b.py b/b.py\n--- a/b.py\n+++ b/b.py\n@@ -10,3 +10,3 @@\n a = 1\n-b = 2\n+# Added in PR 5\n c = 3\n')
        self.assertEqual(gates(diff), [('narrating-comment', 11)])


class BaseOptionTests(unittest.TestCase):
    def test_base_diffs_the_working_tree(self):
        env = {**os.environ, 'GIT_CONFIG_GLOBAL': os.devnull, 'GIT_CONFIG_SYSTEM': os.devnull}
        with tempfile.TemporaryDirectory() as repo:
            git = lambda *args: subprocess.run(['git', '-C', repo, *args], check=True, env=env, capture_output=True)
            git('init', '-q')
            Path(repo, 'a.py').write_text('x = 1\n')
            git('add', '.')
            git('-c', 'user.name=t', '-c', 'user.email=noreply@github.com', 'commit', '-q', '-m', 'base')
            Path(repo, 'a.py').write_text('x = 1\n# Added in PR 31\n')
            status, out, _ = run_main('--base', 'HEAD', '--root', repo, '--json')
        self.assertEqual(status, 1)
        self.assertEqual([(i['path'], i['line']) for i in json.loads(out)['gates']], [('a.py', 2)])

    def test_bad_base_exits_2(self):
        with tempfile.TemporaryDirectory() as repo:
            subprocess.run(['git', '-C', repo, 'init', '-q'], check=True)
            status, _, err = run_main('--base', 'no-such-ref', '--root', repo)
        self.assertEqual(status, 2)
        self.assertTrue(err)


if __name__ == '__main__':
    unittest.main()
