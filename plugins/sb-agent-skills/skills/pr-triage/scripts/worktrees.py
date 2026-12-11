"""The worktree code of pr_triage.py.

pr_triage.py loads this file by its path, so it has no PEP 723 block and no main. It holds the command
layer (run, git, gh_json), the GitHub pull request reader, and the one creator and the one remover of
a worktree, both through `wt`.
"""

import json
import os
from pathlib import Path
import re
import shutil
import subprocess

PR_FIELDS = ('state', 'mergedAt', 'headRefName', 'headRefOid', 'baseRefName', 'mergeCommit', 'isCrossRepository',
             'closingIssuesReferences', 'changedFiles')
BASE_BRANCH = re.compile(r'[\w./-]+')
HEAD_BRANCH = re.compile(r'[\w./+@-]+')
TIMEOUT = 300
# Variables that point git at a repository other than the one around the directory it runs in.
REPOSITORY_ENV = ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE', 'GIT_COMMON_DIR', 'GIT_OBJECT_DIRECTORY',
                  'GIT_ALTERNATE_OBJECT_DIRECTORIES', 'GIT_NAMESPACE', 'GIT_PREFIX')
ENV = {**{key: value for key, value in os.environ.items() if key not in REPOSITORY_ENV},
       'GIT_TERMINAL_PROMPT': '0', 'GH_PROMPT_DISABLED': '1'}
# wt's own worktree-path when neither the user config nor its project table sets one.
WT_DEFAULT_PATH = '{{ repo_path }}/../{{ repo }}.{{ branch | sanitize }}'
ROOT_PROBE = 'worktree-root-probe'
GITHUB_REMOTE = re.compile(r'(?:git@github\.com:|ssh://git@github\.com(?::\d+)?/|https://(?:[^@/]+@)?github\.com/)'
                           r'([\w.-]+/[\w.-]+?)(?:\.git)?/?', re.I)


class CommandError(Exception):
    """A command failed. stderr is the failed command's own error output, or empty."""

    def __init__(self, message, stderr=''):
        super().__init__(message)
        self.stderr = stderr


def label(args):
    """The command and its first operands for an error message: `-C <path>` and option flags are
    dropped, and option values stay."""
    words, skip = [], False
    for arg in args:
        if skip:
            skip = False
        elif arg == '-C':
            skip = True
        elif not arg.startswith('-'):
            words.append(arg)
    return ' '.join(words[:4])


def run(*args, ok=(0,), timeout=TIMEOUT, cwd=None, env=None):
    """Run a command with stdin closed, git and gh prompts off, and a time limit in seconds, or none
    when timeout is None. An exit status not in `ok`, a missing command or the time limit raises
    CommandError."""
    try:
        proc = subprocess.run(args, capture_output=True, text=True, encoding='utf-8', errors='replace',
                              stdin=subprocess.DEVNULL, env=ENV if env is None else env, timeout=timeout, cwd=cwd)
    except OSError as error:
        raise CommandError('{}: {}'.format(label(args), error)) from None
    except subprocess.TimeoutExpired:
        raise CommandError('{}: no answer after {} seconds'.format(label(args), timeout)) from None
    if proc.returncode not in ok:
        detail = proc.stderr.strip() or 'exit {}'.format(proc.returncode)
        raise CommandError('{}: {}'.format(label(args), detail), proc.stderr)
    return proc


def git(*args, ok=(0,), timeout=TIMEOUT):
    return run('git', *args, ok=ok, timeout=timeout)




def parse_json(output, args):
    try:
        return json.loads(output)
    except json.JSONDecodeError as error:
        raise CommandError('{}: output is not JSON: {}'.format(label(args), error)) from None


def gh_json(*args, cwd=None):
    return parse_json(run('gh', *args, cwd=cwd).stdout, ('gh',) + args)


def field(answer, key, source):
    if not isinstance(answer, dict) or key not in answer:
        raise CommandError('{}: no {} in the answer'.format(source, key))
    return answer[key]


def github_repo(url):
    """owner/name of a GitHub remote URL (ssh, scp-like or https), or None for any other host."""
    match = GITHUB_REMOTE.fullmatch(url)
    return match.group(1) if match else None


def valid_branch(name, pattern=HEAD_BRANCH):
    """A branch name that the pattern accepts, that does not start with `-`, and that git accepts."""
    return bool(isinstance(name, str) and pattern.fullmatch(name) and not name.startswith('-')
                and not git('check-ref-format', 'refs/heads/' + name, ok=(0, 1)).returncode)


def pull_request(repo, number):
    view = gh_json('pr', 'view', str(number), '--repo', repo, '--json', ','.join(PR_FIELDS))
    for key in PR_FIELDS:
        field(view, key, 'gh pr view')
    if not valid_branch(view['baseRefName'], BASE_BRANCH):
        raise CommandError('baseRefName is not a branch name this script accepts: {!r}'.format(view['baseRefName']))
    if not view['isCrossRepository'] and not valid_branch(view['headRefName'], HEAD_BRANCH):
        raise CommandError('headRefName is not a branch name this script accepts: {!r}'.format(view['headRefName']))
    return view


def worktrees(cwd=None):
    """One dict per `git worktree list --porcelain` entry. The first is the main worktree, which is a
    bare repository when it has a `bare` key."""
    entries, current = [], {}
    prefix = ('-C', str(cwd)) if cwd else ()
    for line in git(*prefix, 'worktree', 'list', '--porcelain').stdout.splitlines() + ['']:
        if line:
            key, _, value = line.partition(' ')
            current[key] = value
        elif current:
            entries.append(current)
            current = {}
    return entries




def inside(path, root):
    """path is root or below it, after symlinks resolve, compared by whole path parts."""
    path, root = Path(path).resolve(), Path(root).resolve()
    return path == root or root in path.parents





def wt_installed():
    return shutil.which('wt', path=ENV.get('PATH')) is not None


def worktree_root(cwd=None):
    """The directory that wt's worktree-path gives this repository's worktrees, with symlinks
    resolved: the parent of the path wt would give a branch. None when wt is not installed."""
    if not wt_installed():
        return None
    return str(Path(branch_path(ROOT_PROBE, cwd)).parent)


def path_template(cwd=None):
    """wt's worktree-path for this repository: the project table's, else the user config's, else wt's
    own default."""
    prefix = ('-C', str(cwd)) if cwd else ()
    shown = parse_json(run('wt', *prefix, 'config', 'show', '--format=json').stdout, ('wt', 'config', 'show'))
    user = (shown.get('user') or {}).get('config') or {}
    project = ((user.get('projects') or {}).get((shown.get('project') or {}).get('identifier')) or {})
    return project.get('worktree-path') or user.get('worktree-path') or WT_DEFAULT_PATH



def branch_path(branch, cwd=None):
    """The path that wt's worktree-path gives the branch in this repository, symlinks resolved."""
    prefix = ('-C', str(cwd)) if cwd else ()
    template = path_template(cwd)
    probe = '{{% set branch = "{}" %}}{{{{ repo_path }}}}\n{}'.format(branch, template)
    lines = run('wt', *prefix, 'step', 'eval', probe).stdout.splitlines()
    if len(lines) != 2:
        raise CommandError('wt step eval: unexpected answer {!r}'.format(lines))
    repo_path, path = Path(lines[0]), Path(lines[1]).expanduser()
    return str((repo_path / path).resolve())






def create_worktree(branch, base, cwd=None):
    """Create the worktree of branch with wt, from base, or switch to the existing branch when base is
    empty, and return its path."""
    prefix = ('-C', str(cwd)) if cwd else ()
    if base:
        run('wt', *prefix, 'switch', '--create', branch, '--base', base, '--no-cd', timeout=None)
    else:
        run('wt', *prefix, 'switch', branch, '--no-cd', timeout=None)
    ref = 'refs/heads/' + branch
    for entry in worktrees(cwd):
        if entry.get('branch') == ref:
            return entry['worktree']
    raise CommandError('wt switch: no worktree holds {} afterwards'.format(branch))



def remove_worktree(target, force_delete=False, cwd=None, keep_branch=False):
    """Remove a worktree, a branch or a worktree path, with `wt remove --foreground --format=json`, so
    the hooks of the user config run. Returns (True, the parsed results) or (False, wt's refusal)."""
    prefix = ('-C', str(cwd)) if cwd else ()
    args = ['wt', *prefix, 'remove']
    if force_delete:
        args.append('--force-delete')
    if keep_branch:
        args.append('--no-delete-branch')
    args += ['--foreground', '--format=json', target]
    proc = run(*args, ok=range(256), timeout=None)
    if proc.returncode:
        return False, proc.stderr.strip() or 'exit {}'.format(proc.returncode)
    return True, removal_results(proc.stdout)


def removal_results(output):
    """The objects that `wt remove --format=json` printed: one JSON value, or one object per line."""
    try:
        value = json.loads(output) if output.strip() else []
    except json.JSONDecodeError:
        value = [json.loads(line) for line in output.splitlines() if line.strip()]
    return value if isinstance(value, list) else [value]
