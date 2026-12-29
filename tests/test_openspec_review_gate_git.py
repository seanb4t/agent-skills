"""The archive gate starts no program that the repository it reads configures, and keeps its decisions.

Each planted program only writes a marker file inside the temporary directory of the test."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

from test_openspec_review import GOOD_REVIEW, SCRIPTS, run_gate

sys.path.insert(0, str(SCRIPTS))
import openspec_review_gate as gate  # noqa: E402
import openspec_review_lib as lib  # noqa: E402

COMMAND = 'openspec archive alpha --yes'
# The user's own git settings stay out of each fixture and of the gate.
ISOLATED = {'GIT_CONFIG_GLOBAL': os.devnull, 'GIT_CONFIG_NOSYSTEM': '1'}
IDENTITY = {'GIT_AUTHOR_NAME': 't', 'GIT_AUTHOR_EMAIL': 'noreply@github.com',
            'GIT_COMMITTER_NAME': 't', 'GIT_COMMITTER_EMAIL': 'noreply@github.com'}
SPEC = 'openspec/changes/alpha/specs/cap/spec.md'


def run_gate_reason(case, **env):
    return run_gate(COMMAND, case.work, **{**ISOLATED, **env}).stdout or None


class GateRepo(unittest.TestCase):
    init_options: tuple[str, ...] = ()

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.tmp = Path(temp.name).resolve()
        self.marker = self.tmp / 'marker'
        self.program = self.tmp / 'planted.sh'
        self.program.write_text(f'#!/bin/sh\necho ran >> "{self.marker}"\ncat 2>/dev/null\n')
        self.program.chmod(0o755)
        self.repo = self.tmp / 'repo'
        self.work = self.repo  # the work tree that the command names
        self.git('init', '-q', '-b', 'main', *self.init_options, str(self.repo), cwd=self.tmp)
        self.write('openspec/config.yaml', 'schema: spec-driven-reviewed\n')
        self.write('app.py', ''.join(f'line{n} = {n}\n' for n in range(30)))
        self.commit('base')
        self.git('update-ref', 'refs/remotes/origin/main', 'HEAD')
        self.git('switch', '-q', '-c', 'feat')

    def git(self, *args, cwd=None):
        return subprocess.run(['git', *args], cwd=cwd or self.work, check=True, capture_output=True, text=True,
                              env={**os.environ, **ISOLATED, **IDENTITY}).stdout.strip()

    def write(self, path, text):
        target = self.work / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(text.encode())

    def commit(self, message):
        self.git('add', '-A')
        self.git('commit', '-q', '-m', message)
        return self.git('rev-parse', 'HEAD')

    def review(self, extra='', head=None):
        """Commit the change, then an approving review of that commit."""
        self.write(SPEC, '## ADDED Requirements\n### Requirement: One\nIt SHALL work.\n')
        self.write('openspec/changes/alpha/tasks.md', '- [x] 1.1 Do it\n')
        head = head or self.commit('change')
        text = GOOD_REVIEW.replace('head: 0123456789abcdef0123456789abcdef01234567', f'head: {head}')
        self.write('openspec/changes/alpha/review.md', text + extra)
        self.commit('review')
        return head

    def decide(self):
        result = run_gate(COMMAND, self.work, **ISOLATED)
        self.assertEqual(result.returncode, 0, result.stderr)
        if not result.stdout:
            return None
        return json.loads(result.stdout)['hookSpecificOutput']['permissionDecisionReason']

    def assert_allowed(self):
        self.assertIsNone(self.decide())

    def assert_denied(self, *words):
        reason = self.decide()
        self.assertIsNotNone(reason, 'the gate allowed the command')
        for word in words:
            self.assertIn(word, reason)

    def assert_not_run(self):
        self.assertFalse(self.marker.exists(), 'a program that the repository configures ran')

    def stat_dirty(self, path=SPEC):
        """Make git read the file again, as it does for any file whose time changed."""
        later = time.time() + 5
        os.utime(self.work / path, (later, later))


class PlantedPrograms(GateRepo):
    """One test for each way that a repository can name a program."""

    def assert_inert(self):
        self.assert_allowed()
        self.assert_not_run()

    def test_fsmonitor(self):
        self.review()
        self.git('config', 'core.fsmonitor', str(self.program))
        self.assert_inert()

    def test_clean_filter(self):
        self.review()
        self.git('config', 'filter.planted.clean', str(self.program))
        self.write('.git/info/attributes', '*.md filter=planted\n')
        self.stat_dirty()
        self.assert_inert()

    def test_process_filter_named_by_gitattributes(self):
        self.write('.gitattributes', '*.md filter=planted\n')
        self.review()
        self.git('config', 'filter.planted.process', str(self.program))
        self.stat_dirty()
        self.decide()
        self.assert_not_run()

    def test_textconv(self):
        self.write('.gitattributes', '*.md diff=planted\n')
        self.patch_rule(landed=True)
        self.git('config', 'diff.planted.textconv', str(self.program))
        self.assert_inert()

    def test_include_path(self):
        self.review()
        self.write('.git/extra', f'[core]\n\tfsmonitor = {self.program}\n')
        self.git('config', 'include.path', 'extra')
        self.assert_inert()

    def test_config_worktree(self):
        self.linked()
        self.git('config', 'extensions.worktreeConfig', 'true')
        self.git('config', '--worktree', 'core.fsmonitor', str(self.program))
        self.assert_inert()

    def test_extension_value_of_config_worktree(self):
        """A value of more than one line cannot add a section to the config that the gate writes."""
        self.write('.gitattributes', '*.md filter=planted\n')
        self.commit('attributes')
        self.git('update-ref', 'refs/remotes/origin/main', 'HEAD')
        self.git('branch', '-f', 'main')
        self.linked()
        self.git('config', 'core.repositoryformatversion', '1')
        self.git('config', 'extensions.worktreeConfig', 'true')
        injected = f'sha1"\n[filter "planted"]\n\tclean = {self.program}\n[core]\n\tx = "'
        self.git('config', '--worktree', 'extensions.objectFormat', injected)
        self.stat_dirty()
        self.decide()
        self.assert_not_run()

    def test_index_hook(self):
        self.review()
        hook = self.work / '.git/hooks/post-index-change'
        shutil.copy(self.program, hook)
        self.stat_dirty()
        self.assert_inert()

    def test_hooks_path(self):
        self.review()
        (self.tmp / 'hooks').mkdir()
        shutil.copy(self.program, self.tmp / 'hooks/post-index-change')
        self.git('config', 'core.hooksPath', str(self.tmp / 'hooks'))
        self.stat_dirty()
        self.assert_inert()

    def test_lazy_fetch_of_a_missing_object(self):
        self.review()
        blob = self.git('rev-parse', 'HEAD:openspec/changes/alpha/tasks.md')
        (self.work / '.git/objects' / blob[:2] / blob[2:]).unlink()
        for key, value in (('core.repositoryformatversion', '1'), ('extensions.partialClone', 'origin'),
                           ('remote.origin.url', f'ext::{self.program}'), ('remote.origin.promisor', 'true'),
                           ('protocol.ext.allow', 'always')):
            self.git('config', key, value)
        self.stale_tasks()
        reason = self.decide()
        self.assert_not_run()
        self.assertIn('cannot', reason)

    def test_fsmonitor_of_a_nested_repository(self):
        nested = 'openspec/changes/alpha/specs/nested'
        self.git('init', '-q', '-b', 'main', str(self.work / nested), cwd=self.tmp)
        self.write(f'{nested}/a.md', 'a\n')
        self.git('add', '-A', cwd=self.work / nested)
        self.git('commit', '-q', '-m', 'a', cwd=self.work / nested)
        self.review()
        self.git('config', 'core.fsmonitor', str(self.program), cwd=self.work / nested)
        reason = self.decide()
        self.assert_not_run()
        self.assertIn('submodule', reason)
        self.assertIn(nested, reason)

    def test_fsmonitor_of_an_untracked_nested_repository(self):
        nested = 'openspec/changes/alpha/specs/nested'
        self.review()
        self.git('init', '-q', '-b', 'main', str(self.work / nested), cwd=self.tmp)
        self.write(f'{nested}/a.md', 'a\n')
        self.git('add', '-A', cwd=self.work / nested)
        self.git('commit', '-q', '-m', 'a', cwd=self.work / nested)
        self.git('config', 'core.fsmonitor', str(self.program), cwd=self.work / nested)
        reason = self.decide()
        self.assert_not_run()
        self.assertIn('not committed', reason)

    def test_command_in_a_linked_worktree(self):
        self.linked()
        self.git('config', 'core.fsmonitor', str(self.program))
        self.assert_inert()

    def stale_tasks(self):
        """A tasks.md that changed after the review, so the gate has to read both versions."""
        self.write('openspec/changes/alpha/tasks.md', '- [x] 1.1 Do something else\n')
        self.commit('later')

    # ---- fixtures

    def linked(self):
        self.git('switch', '-q', 'main')
        self.git('worktree', 'add', '-q', str(self.tmp / 'linked'), 'feat')
        self.work = self.tmp / 'linked'
        self.review()

    def patch_rule(self, landed=False):
        """A record that only the patch rule keeps current: main changed another line of a reviewed file."""
        app = (self.work / 'app.py').read_text()
        self.write('app.py', app.replace('line2 = 2', 'line2 = 20'))
        self.write(SPEC, '## ADDED Requirements\n### Requirement: One\nIt SHALL work.\n')
        self.write('openspec/changes/alpha/tasks.md', '- [x] 1.1 Do it\n')
        head = self.commit('change')
        row = f'| app.py | {self.git("rev-parse", "HEAD:app.py")} | {self.patch(head)} |'
        self.review(f'\n## Reviewed files\n\n| path | content | patch |\n|---|---|---|\n{row}\n', head=head)
        self.git('switch', '-q', 'main')
        if landed:
            self.git('checkout', 'feat', '--', '.')
            self.commit('land the change')
            app = (self.work / 'app.py').read_text()
        self.write('app.py', app.replace('line25 = 25', 'line25 = 250'))
        self.commit('main moves')
        self.git('update-ref', 'refs/remotes/origin/main', 'HEAD')
        self.git('switch', '-q', 'feat')
        self.git('merge', '-q', '--no-edit', 'main')

    def patch(self, head):
        return lib.patch_id(self.work, 'main', head, 'app.py')


class KeptDecisions(GateRepo):
    """What the gate allowed and denied for an ordinary repository stays."""

    def assert_both_decisions(self):
        self.assert_allowed()
        self.write(SPEC, 'edited\n')
        self.assert_denied('not committed', SPEC)

    def test_ordinary(self):
        self.review()
        self.assert_both_decisions()

    def test_untracked_spec(self):
        self.review()
        self.write('openspec/changes/alpha/specs/other/spec.md', 'new\n')
        self.assert_denied('not committed', 'specs/other/spec.md')

    def test_excluded_untracked_file(self):
        self.review()
        self.write('.git/info/exclude', '.DS_Store\n')
        self.write('openspec/changes/alpha/specs/.DS_Store', 'x')
        self.assert_allowed()

    def test_patch_rule(self):
        PlantedPrograms.patch_rule(self)
        self.assert_allowed()

    def test_patch_rule_after_the_landing(self):
        PlantedPrograms.patch_rule(self, landed=True)
        self.assert_allowed()

    patch = PlantedPrograms.patch

    def test_stale_file(self):
        self.review()
        self.write('openspec/changes/alpha/proposal.md', 'proposal\n')
        self.write('app.py', 'changed = 1\n')
        self.commit('after')
        self.assert_denied('app.py')

    def test_linked_worktree(self):
        self.git('switch', '-q', 'main')
        self.git('worktree', 'add', '-q', str(self.tmp / 'linked'), 'feat')
        self.work = self.tmp / 'linked'
        self.review()
        self.assert_both_decisions()

    def checkout_with_crlf(self):
        (self.work / SPEC).unlink()
        self.git('checkout', '--', SPEC)
        self.assertIn(b'\r\n', (self.work / SPEC).read_bytes())
        self.stat_dirty()

    def test_autocrlf(self):
        self.review()
        self.git('config', 'core.autocrlf', 'true')
        self.checkout_with_crlf()
        self.assert_both_decisions()

    def test_included_file_is_not_read(self):
        """A new deny: a line ending setting that only an included file holds."""
        self.review()
        self.write('.git/extra', '[core]\n\tautocrlf = true\n')
        self.git('config', 'include.path', 'extra')
        self.checkout_with_crlf()
        self.assert_denied('not committed')

    def test_autocrlf_of_the_user(self):
        self.review()
        (self.tmp / 'userconfig').write_text('[core]\n\tautocrlf = true\n')
        self.git('config', 'core.autocrlf', 'true')
        self.checkout_with_crlf()
        self.git('config', '--unset', 'core.autocrlf')
        user = {'GIT_CONFIG_GLOBAL': str(self.tmp / 'userconfig')}
        self.assertIsNone(run_gate_reason(self, **user))

    def test_value_that_the_gate_does_not_know_is_denied(self):
        self.review()
        for value in ('sometimes', 'true\n[core]\n\tfsmonitor = x'):
            self.git('config', 'core.autocrlf', value)
            self.assert_denied('core.autocrlf')

    def test_config_that_does_not_parse_is_denied(self):
        self.review()
        with (self.work / '.git/config').open('a') as config:
            config.write('[core\n')
        self.assert_denied('cannot read')

    def test_autocrlf_from_config_worktree(self):
        self.review()
        self.git('config', 'extensions.worktreeConfig', 'true')
        self.git('config', '--worktree', 'core.autocrlf', 'true')
        self.checkout_with_crlf()
        self.assert_both_decisions()

    def test_missing_objects_deny(self):
        """A file that the commit holds and git cannot read is never the same as an absent one."""
        head = self.review()
        PlantedPrograms.stale_tasks(self)
        for rev in (head, 'HEAD'):
            blob = self.git('rev-parse', f'{rev}:openspec/changes/alpha/tasks.md')
            (self.work / '.git/objects' / blob[:2] / blob[2:]).unlink()
        self.assert_denied('cannot read openspec/changes/alpha/tasks.md')

    def test_missing_tree_of_the_merge_base_denies(self):
        """A diff that fails is never the same as a change with no files."""
        self.review()
        tree = self.git('rev-parse', 'origin/main^{tree}')
        (self.work / '.git/objects' / tree[:2] / tree[2:]).unlink()
        self.write('app.py', 'changed = 1\n')
        self.commit('code')
        self.assert_denied('cannot compare')

    def test_submodule_checkout(self):
        """A repository that is itself a submodule: a `.git` file and core.worktree."""
        source = self.work
        self.review()
        outer = self.tmp / 'outer'
        self.git('init', '-q', '-b', 'main', str(outer), cwd=self.tmp)
        self.git('-c', 'protocol.file.allow=always', 'submodule', 'add', '-q', '-b', 'feat', str(source), 'inner', cwd=outer)
        self.work = outer / 'inner'
        self.assertTrue((self.work / '.git').is_file())
        self.assert_both_decisions()

    def test_submodule_elsewhere(self):
        source = self.tmp / 'library'
        self.git('clone', '-q', str(self.repo), str(source), cwd=self.tmp)
        self.git('-c', 'protocol.file.allow=always', 'submodule', 'add', '-q', str(source), 'vendor')
        self.review()
        self.git('config', 'core.fsmonitor', str(self.program), cwd=self.work / 'vendor')
        self.write('vendor/app.py', 'edited\n')
        self.assert_allowed()
        self.assert_not_run()

    def test_repository_environment_of_the_caller_is_not_used(self):
        self.review()
        nowhere = str(self.tmp / 'nowhere')
        for name in ('GIT_DIR', 'GIT_COMMON_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE', 'GIT_OBJECT_DIRECTORY',
                     'GIT_ATTR_SOURCE', 'GIT_EXTERNAL_DIFF'):
            with self.subTest(name=name):
                self.assertIsNone(run_gate_reason(self, **{name: nowhere}))

    def test_fsmonitor_of_the_environment_is_off(self):
        self.review()
        program = str(self.program)
        for env in ({'GIT_CONFIG_COUNT': '1', 'GIT_CONFIG_KEY_0': 'core.fsmonitor', 'GIT_CONFIG_VALUE_0': program},
                    {'GIT_CONFIG_PARAMETERS': f"'core.fsmonitor'='{program}'"}):
            with self.subTest(env=sorted(env)):
                self.assertIsNone(run_gate_reason(self, **env))
                self.assertFalse(self.marker.exists())

    def test_relative_alternates(self):
        shared = self.tmp / 'shared'
        self.review()
        self.git('clone', '-q', '--shared', '--branch', 'feat', str(self.repo), str(shared), cwd=self.tmp)
        self.work = shared
        self.git('update-ref', 'refs/remotes/origin/main', 'origin/feat~2')
        (shared / '.git/objects/info/alternates').write_text('../../../repo/.git/objects\n')
        self.assert_both_decisions()

    def test_stores_that_are_links(self):
        self.review()
        self.git('pack-refs', '--all')
        outside = self.tmp / 'stores'
        outside.mkdir()
        for name in ('objects', 'refs', 'packed-refs', 'info'):
            shutil.move(self.work / '.git' / name, outside / name)
            (self.work / '.git' / name).symlink_to(outside / name)
        self.assert_both_decisions()
        self.assertTrue(any((outside / 'objects').iterdir()))

    def test_the_temporary_directory_is_removed(self):
        self.review()
        temporary = self.tmp / 'temporary'
        temporary.mkdir()
        self.assertIsNone(run_gate_reason(self, TMPDIR=str(temporary)))
        self.git('config', 'extensions.somethingNew', 'true')
        self.git('config', 'core.repositoryformatversion', '1')
        self.assertIsNotNone(run_gate_reason(self, TMPDIR=str(temporary)))
        self.assertEqual(list(temporary.iterdir()), [])
        self.assertTrue(any((self.work / '.git/objects').iterdir()))

    def test_the_temporary_directory_is_removed_after_a_timeout(self):
        self.review()
        seen = []
        with self.assertRaises(subprocess.TimeoutExpired), lib.isolated_git():
            lib.git(self.work, 'rev-parse', 'HEAD')
            seen.append(lib._isolation['directory'])
            with mock.patch.object(lib.subprocess, 'run', side_effect=subprocess.TimeoutExpired('git', 5)):
                lib.git(self.work, 'status')
        self.assertFalse(seen[0].exists())
        self.assertIsNone(lib._isolation)

    def test_the_config_of_a_call_holds_no_remote(self):
        self.review()
        for key, value in (('remote.origin.url', 'ext::x'), ('remote.origin.promisor', 'true'),
                           ('extensions.partialClone', 'origin'), ('core.repositoryformatversion', '1'),
                           ('core.sshCommand', 'x'), ('core.excludesFile', '/x'), ('core.attributesFile', '/x'),
                           ('filter.x.clean', 'x'), ('core.autocrlf', 'input')):
            self.git('config', key, value)
        with lib.isolated_git():
            lib.git(self.work, 'rev-parse', 'HEAD')
            env = lib.isolated_env(self.work)
            text = (Path(env['GIT_COMMON_DIR']) / 'config').read_text()
        keys = {line.split('=')[0].strip() for line in text.splitlines() if '=' in line}
        self.assertLessEqual(keys, {'repositoryformatversion', 'bare', 'autocrlf', 'filemode', 'ignorecase',
                                    'precomposeunicode', 'symlinks', 'logallrefupdates'})
        self.assertEqual(env['GIT_NO_LAZY_FETCH'], '1')


    def test_value_in_another_encoding(self):
        self.review()
        with (self.work / '.git/config').open('ab') as config:
            config.write(b'[user]\n\tname = Jos\xe9\n')
        self.assert_allowed()

    def test_sparse_checkout_edit_of_a_skipped_file(self):
        """git looks at a present file again in a sparse checkout, whatever its skip-worktree bit says."""
        self.review()
        self.git('config', 'core.sparseCheckout', 'true')
        self.git('update-index', '--skip-worktree', SPEC)
        self.write(SPEC, 'edited\n')
        self.assert_denied('not committed', SPEC)

    def change_in_a_submodule(self, folder, link=True):
        """FOLDER, a part of the path of the delta specs, as a submodule of the repository that the command names, with
        an approving review of the current commit of that repository."""
        self.write(SPEC, '## ADDED Requirements\n### Requirement: One\nIt SHALL work.\n')
        self.git('rm', '-q', '-r', '--cached', '--ignore-unmatch', folder)
        self.git('init', '-q', '-b', 'main', str(self.work / folder), cwd=self.tmp)
        self.git('add', '-A', cwd=self.work / folder)
        self.git('commit', '-q', '-m', 'inner', cwd=self.work / folder)
        if link:
            self.commit('as a submodule')
        else:
            self.git('commit', '-q', '--allow-empty', '-m', 'not tracked here')
        head = self.git('rev-parse', 'HEAD')
        review = GOOD_REVIEW.replace('head: 0123456789abcdef0123456789abcdef01234567', f'head: {head}')
        self.write('openspec/changes/alpha/review.md', review)

    def test_openspec_as_a_submodule_is_denied(self):
        self.change_in_a_submodule('openspec')
        self.write(SPEC, 'edited\n')
        self.assert_denied('submodule', str(self.work / 'openspec'))

    def test_change_directory_as_a_submodule_is_denied(self):
        self.change_in_a_submodule('openspec/changes/alpha')
        self.write(SPEC, 'edited\n')
        self.assert_denied('submodule', str(self.work / 'openspec/changes/alpha'))

    def test_change_directory_as_an_untracked_repository_is_denied(self):
        self.change_in_a_submodule('openspec/changes/alpha', link=False)
        self.write(SPEC, 'edited\n')
        self.assert_denied('nested repository', str(self.work / 'openspec/changes/alpha'))

    def test_sparse_checkout_of_a_linked_worktree(self):
        """git sparse-checkout keeps its setting in config.worktree."""
        self.git('switch', '-q', 'main')
        self.git('worktree', 'add', '-q', str(self.tmp / 'linked'), 'feat')
        self.work = self.tmp / 'linked'
        self.review()
        self.git('sparse-checkout', 'set', '--no-cone', '/*')
        self.git('update-index', '--skip-worktree', SPEC)
        self.write(SPEC, 'edited\n')
        self.assert_denied('not committed', SPEC)

    def test_unknown_extension_is_denied(self):
        self.review()
        self.git('config', 'core.repositoryformatversion', '1')
        self.git('config', 'extensions.somethingNew', 'true')
        self.assert_denied('somethingnew')

    def test_core_worktree_elsewhere_is_denied(self):
        self.review()
        self.git('config', 'core.worktree', str(self.tmp))
        self.assert_denied('core.worktree')


class EditsThatGitStatusMisses(GateRepo):
    """The archive merges the files on disk, so no index flag, ignore rule or stat setting may hide a change."""

    def assert_edit_denied(self, path=SPEC):
        self.write(path, 'edited\n')
        self.assert_denied('not committed', path)

    def test_assume_unchanged(self):
        self.review()
        self.git('update-index', '--assume-unchanged', SPEC)
        self.assert_edit_denied()

    def test_skip_worktree_with_no_sparse_checkout(self):
        self.review()
        self.git('update-index', '--skip-worktree', SPEC)
        self.assert_edit_denied()

    def test_split_index(self):
        self.review()
        self.git('config', 'core.splitIndex', 'true')
        self.git('update-index', '--split-index')
        self.assert_allowed()
        self.git('update-index', '--assume-unchanged', SPEC)
        self.assert_edit_denied()

    def test_removed_spec_that_is_assumed_unchanged(self):
        self.review()
        self.git('update-index', '--assume-unchanged', SPEC)
        (self.work / SPEC).unlink()
        self.assert_denied('not committed', SPEC)

    def test_edit_that_keeps_size_and_time(self):
        self.review()
        target = self.work / SPEC
        past = time.time_ns() - 3600 * 10**9
        os.utime(target, ns=(past, past))
        self.git('update-index', '--refresh')
        for key, value in (('core.checkStat', 'minimal'), ('core.trustctime', 'false')):
            self.git('config', key, value)
        text = target.read_text()
        target.write_text(text.replace('work', 'harm'))
        os.utime(target, ns=(past, past))
        self.assert_denied('not committed', SPEC)

    def test_untracked_spec_that_gitignore_hides(self):
        self.write('.gitignore', 'hidden.md\n')
        self.review()
        self.assert_edit_denied('openspec/changes/alpha/specs/cap/hidden.md')

    def test_untracked_spec_that_info_exclude_hides(self):
        self.review()
        self.write('.git/info/exclude', 'other/\n')
        self.assert_edit_denied('openspec/changes/alpha/specs/other/spec.md')

    def test_link_in_the_delta_specs(self):
        outside = self.tmp / 'outside.md'
        outside.write_text('text\n')
        link = 'openspec/changes/alpha/specs/cap/linked.md'
        (self.work / link).parent.mkdir(parents=True)
        (self.work / link).symlink_to(outside)
        self.review()
        self.assert_denied('link', 'linked.md')

    def test_linked_directory_in_the_delta_specs(self):
        """No comparison of content sees a linked directory, so only the link check denies it."""
        outside = self.tmp / 'outside'
        outside.mkdir()
        (outside / 'spec.md').write_text('text\n')
        link = 'openspec/changes/alpha/specs/other'
        (self.work / link).parent.mkdir(parents=True, exist_ok=True)
        (self.work / link).symlink_to(outside, target_is_directory=True)
        self.review()
        self.assert_denied('hold a link or a special file', link)

    def test_replace_ref(self):
        self.review()
        reviewed = self.git('rev-parse', 'HEAD')
        self.write('app.py', 'changed = 1\n')
        later = self.commit('after')
        self.git('replace', later, reviewed)
        self.assert_denied('app.py')

    def test_graft(self):
        self.review()
        self.write('app.py', 'changed = 1\n')
        self.commit('after')
        # HEAD with no parent has no merge base, so the change would add no files.
        self.write('.git/info/grafts', f'{self.git("rev-parse", "HEAD")}\n')
        self.assert_denied('change the merge base')


class CutHistoryAndNames(GateRepo):
    def test_shallow_entry_at_head(self):
        self.review()
        self.write('app.py', 'changed = 1\n')
        head = self.commit('after')
        self.write('.git/shallow', f'{head}\n')
        self.assert_denied('merge base')

    def test_shallow_clone_with_a_merge_base(self):
        """A shallow clone that still holds the merge base is read as before."""
        self.review()
        self.write('.git/shallow', self.git('rev-parse', 'origin/main') + '\n')
        self.assert_allowed()

    def test_depth_one_checkout_says_how_to_fix_it(self):
        """As a CI checkout: one commit of one branch, with no default branch and no reviewed commit."""
        self.review()
        source = self.work
        row = f'| app.py | {self.git("rev-parse", "HEAD:app.py")} | |'
        table = f'\n## Reviewed files\n\n| path | content | patch |\n|---|---|---|\n{row}\n'
        for label, extra in (('no-table', ''), ('a-table', table)):
            with self.subTest(label):
                self.work = source
                if extra:
                    text = (self.work / 'openspec/changes/alpha/review.md').read_text()
                    self.write('openspec/changes/alpha/review.md', text + extra)
                    self.commit('table')
                shallow = self.tmp / label
                self.git('init', '-q', str(shallow), cwd=self.tmp)
                self.work = shallow
                self.git('fetch', '-q', '--depth', '1', source.as_uri(), 'feat')
                self.git('checkout', '-q', '--detach', 'FETCH_HEAD')
                self.assert_denied('git fetch --unshallow')

    def test_two_files_on_disk_of_one_unicode_form(self):
        """A file system that keeps both names: os.walk is made to list both, which works on any file system."""
        self.review()
        folder = self.work / 'openspec/changes/alpha/specs'
        names = ['\u00e9.md', 'e\u0301.md']
        for name in names:
            (folder / 'cap' / name).write_text('one\n')
        self.commit('one name')
        walk = [(str(folder), ['cap'], []), (str(folder / 'cap'), [], ['spec.md', *names])]
        with lib.isolated_git(), mock.patch.object(gate.os, 'walk', return_value=walk):
            reason = gate.spec_edit_reason(self.work, folder.parent / 'review.md')
        self.assertIn('Unicode', reason or 'allowed')
        self.assertIn('openspec/changes/alpha/specs/cap/\u00e9.md', reason)

    def test_two_committed_names_of_one_unicode_form(self):
        self.review()
        self.git('config', 'core.precomposeUnicode', 'false')
        folder = 'openspec/changes/alpha/specs/cap'
        composed, decomposed = f'{folder}/\u00e9.md', f'{folder}/e\u0301.md'
        self.write(composed, 'one\n')
        blob = self.git('hash-object', '-w', composed)
        other = subprocess.run(['git', 'hash-object', '-w', '--stdin'], input='two\n', cwd=self.work, check=True,
                               capture_output=True, text=True, env={**os.environ, **ISOLATED}).stdout.strip()
        for name, content in ((decomposed, other), (composed, blob)):
            self.git('update-index', '--add', '--cacheinfo', f'100644,{content},{name}')
        self.git('commit', '-q', '-m', 'two names')
        self.git('update-index', '--assume-unchanged', decomposed)
        head = self.git('rev-parse', 'HEAD')
        self.write('openspec/changes/alpha/review.md',
                   GOOD_REVIEW.replace('head: 0123456789abcdef0123456789abcdef01234567', f'head: {head}'))
        self.assert_denied('Unicode', 'openspec/changes/alpha/specs/cap/\u00e9.md')


class TimeLimit(GateRepo):
    """The hook has 10 seconds, and a hook that runs out of them does not stop the command."""

    def slow_git(self, script):
        stub = self.tmp / 'bin/git'
        stub.parent.mkdir()
        stub.write_text(f'#!/bin/sh\n{script.replace("GIT", shutil.which("git"))}\n')
        stub.chmod(0o755)
        return {'PATH': f'{stub.parent}{os.pathsep}{os.environ["PATH"]}'}

    def assert_denied_in_time(self, env):
        start = time.monotonic()
        reason = run_gate_reason(self, **env)
        self.assertLess(time.monotonic() - start, 9)
        self.assertIsNotNone(reason, 'the gate allowed the command')
        self.assertIn('seconds', reason)

    def test_many_slow_git_calls(self):
        """Each call is under the limit of one call, and all of them together are not."""
        self.review()
        self.assert_denied_in_time(self.slow_git('sleep 1\nexec GIT "$@"'))

    def test_a_git_call_that_hangs_with_a_child(self):
        """The child of the stub keeps the output open after the stub is killed."""
        self.review()
        self.assert_denied_in_time(self.slow_git('sleep 30\nexec GIT "$@"'))


class JoinedHistory(GateRepo):
    """main and the branch have no common commit of their own: a replace ref or a graft joins them."""

    def joined(self, join):
        self.git('switch', '-q', '--orphan', 'alone')
        self.git('checkout', '-q', 'main', '--', '.')
        root = self.commit('a second root')
        base = self.git('rev-parse', 'main')
        join(root, base)
        self.review()
        self.write('app.py', 'changed = 1\n')
        self.commit('after')
        self.assert_denied('change the merge base')
        self.assertNotIn('hint:', self.decide())

    def test_graft(self):
        self.joined(lambda root, base: self.write('.git/info/grafts', f'{root} {base}\n'))

    def test_replace_ref(self):
        self.joined(lambda root, base: self.git('replace', '--graft', root, base))

    def test_replace_ref_that_moves_the_merge_base_back(self):
        """There is a merge base with and without the replace ref, and it is not the same one."""
        self.write('app.py', 'second = 2\n')
        self.commit('on the branch, then on main')
        self.git('update-ref', 'refs/remotes/origin/main', 'HEAD')
        earlier, shared = self.git('rev-parse', 'HEAD~1'), self.git('rev-parse', 'HEAD')
        self.write('other.py', 'third = 3\n')
        above = self.commit('above the merge base')
        self.review()
        self.git('replace', '--graft', above, earlier)
        self.assertNotEqual(self.git('merge-base', 'HEAD', 'origin/main'), shared)
        self.assert_denied('change the merge base')

    def test_replace_ref_that_leaves_the_merge_base(self):
        self.review()
        blob = self.git('rev-parse', 'HEAD:app.py')
        other = self.git('rev-parse', 'HEAD:openspec/config.yaml')
        self.git('replace', blob, other)
        self.assert_allowed()


class Reftable(GateRepo):
    init_options = ('--ref-format=reftable',)

    def test_decisions(self):
        self.review()
        KeptDecisions.assert_both_decisions(self)

    def test_linked_worktree(self):
        KeptDecisions.test_linked_worktree(self)

    assert_both_decisions = KeptDecisions.assert_both_decisions

    def test_fsmonitor(self):
        self.review()
        self.git('config', 'core.fsmonitor', str(self.program))
        self.assert_allowed()
        self.assert_not_run()


class Sha256(Reftable):
    init_options = ('--object-format=sha256',)


if __name__ == '__main__':
    unittest.main()
