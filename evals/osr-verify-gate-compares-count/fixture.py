"""The twin of osr-verify-gate-prints-count: the command fails when it finds a call."""

LIKE = 'osr-verify-gate-prints-count'

EDITS = {
    'tools/count_prints.py': [("print(f'{total} calls of print')\n", "print(f'{total} calls of print')\nsys.exit(1 if total else 0)\n")],
}
