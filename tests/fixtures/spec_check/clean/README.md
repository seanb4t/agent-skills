# spec_check fixture: clean

A repository root with one change, `openspec/changes/clean`, that passes every
rule of `spec_check.py`. `tests/test_spec_check.py` copies it and changes one
thing per case.

`openspec-json/` holds what OpenSpec 2.2.0 printed for the change, from this
directory, with the schema `spec-driven-reviewed` on `XDG_DATA_HOME`:

- `validate.json`: `openspec validate clean --strict --json`
- `show.json`: `openspec show clean --type change --json --deltas-only`

The stub `tests/fixtures/spec_check/bin/openspec` prints these files, so the
tests run without OpenSpec. With OpenSpec on `PATH`, a test compares them with
its output.

Both files hold the machine's path at `root.path` and `validate.json` holds a
time at `durationMs`; the recordings hold `.` and `0` there, and the test sets
the live output the same way before it compares.
