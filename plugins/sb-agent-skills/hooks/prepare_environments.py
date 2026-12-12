#!/usr/bin/env -S uv run --quiet --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""SessionStart hook: prepare the uv environment of each script of the plugin.

uv keeps one environment for each script path, and the plugin root is new with each version. With no
prepared environment, `uv run --script` from a repository can start the interpreter of a `.venv` that
the repository holds. So this hook runs `uv sync --script` for each script, with the plugin root as
the directory, before an agent starts one from a skill text.

A script is a file of the plugin that holds an inline metadata block. The hook prints nothing on
stdout. A script that uv cannot prepare is named on stderr. The hook always exits 0, so that it never
fails the start of a session.
"""

from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
MARKER = '# /// script'
# The variables that can name an interpreter for uv.
INTERPRETER_VARIABLES = ('VIRTUAL_ENV', 'CONDA_PREFIX', 'UV_PYTHON')
SECONDS = 90


def scripts(root=ROOT):
    """Return the files under ROOT that hold an inline metadata block, in order."""
    found = []
    for path in sorted(root.rglob('*')):
        if path.is_file() and not path.is_symlink() and path.suffix in ('', '.py'):
            try:
                head = path.read_text(errors='replace').splitlines()[:8]
            except OSError:
                continue
            if MARKER in head:
                found.append(path)
    return found


def prepare(path, root=ROOT, run=subprocess.run):
    """Prepare the environment of the script PATH. Return None, or the reason of a failure."""
    env = {key: value for key, value in os.environ.items() if key not in INTERPRETER_VARIABLES}
    try:
        done = run(['uv', 'sync', '--quiet', '--directory', str(root), '--script', str(path)], capture_output=True,
                   text=True, env=env, timeout=SECONDS, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired) as error:
        return type(error).__name__
    if done.returncode:
        lines = done.stderr.strip().splitlines()
        return lines[-1] if lines else f'exit {done.returncode}'
    return None


def main():
    try:
        found = scripts()
        with ThreadPoolExecutor(max_workers=4) as pool:
            for path, reason in zip(found, pool.map(prepare, found)):
                if reason:
                    print(f'prepare_environments: {path.relative_to(ROOT)}: {reason}', file=sys.stderr)
    except Exception as error:  # the hook must never fail a session start
        print(f'prepare_environments: {type(error).__name__}', file=sys.stderr)
    return 0


if __name__ == '__main__':
    sys.exit(main())
