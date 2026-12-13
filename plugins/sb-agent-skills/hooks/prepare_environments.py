#!/usr/bin/env -S uv run --quiet --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""SessionStart hook: prepare the uv environment of each script of the plugin.

uv keeps one environment for each script path, and the plugin root is new with each version. This hook
runs `uv sync --script` for each script, with the plugin root as the directory, so that the first start
of a script by a hook or by scripts/run-script needs no download.

A script is a file of the plugin that holds an inline metadata block. The hook prints nothing on
stdout. A script that uv cannot prepare is named on stderr. All scripts together get LIMIT seconds,
which is less than the time limit of the hook, and a script that gets no time is named too. The hook
always exits 0, so that it never fails the start of a session.
"""

from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent.parent
MARKER = '# /// script'
# The variables that can name an interpreter for uv.
INTERPRETER_VARIABLES = ('VIRTUAL_ENV', 'CONDA_PREFIX', 'UV_PYTHON')
# The seconds that all scripts get together. The hook files give the hook 120 seconds.
LIMIT = 100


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


def prepare(path, root=ROOT, run=subprocess.run, seconds=LIMIT):
    """Prepare the environment of the script PATH in at most SECONDS. Return None, or the reason of a
    failure."""
    if seconds <= 0:
        return 'no time left'
    env = {key: value for key, value in os.environ.items() if key not in INTERPRETER_VARIABLES}
    # A lock file that does not match its script is a failure. uv must not write a new one.
    locked = ['--locked'] if Path(f'{path}.lock').is_file() else []
    try:
        done = run(['uv', 'sync', '--quiet', *locked, '--directory', str(root), '--script', str(path)],
                   capture_output=True, text=True, env=env, timeout=seconds, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired) as error:
        return type(error).__name__
    if done.returncode:
        lines = done.stderr.strip().splitlines()
        return lines[-1] if lines else f'exit {done.returncode}'
    return None


def main(clock=time.monotonic):
    try:
        end = clock() + LIMIT
        found = scripts()
        with ThreadPoolExecutor(max_workers=4) as pool:
            for path, reason in zip(found, pool.map(lambda path: prepare(path, seconds=end - clock()), found)):
                if reason:
                    print(f'prepare_environments: {path.relative_to(ROOT)}: {reason}', file=sys.stderr)
    except Exception as error:  # the hook must never fail a session start
        print(f'prepare_environments: {type(error).__name__}: {error}', file=sys.stderr)
    return 0


if __name__ == '__main__':
    sys.exit(main())
