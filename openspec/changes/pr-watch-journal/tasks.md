# Tasks

## 1. The watch journal

- [ ] 1.1 Add the journal to `pr_watch.py`, with design D-1. It has the entries `start`, `baseline` and `line`. Add the absorb rule keyed on "no `baseline` entry", the id and check-key seeding, the first-poll compare, the `resolved:<thread id>` keys, the torn-line rules, the lock taken before the first write, and `--fresh`. The check key is a hash and never the check name. The journal writer is local to `pr_watch.py` (D-1).
  - Add tests to `tests/test_pr_watch.py` for each scenario of three requirements. They are "Every watch writes a journal", "A re-armed watch prints only new events" and "One watch of a pull request runs at a time".
  - Assert that the journal holds no comment text and no check name.
  - Assert that a `baseline` entry holds ids only, that it holds the id of an already resolved review thread as `resolved:<id>`, and that it holds no check key.
  - Assert that a check that failed before the first watch prints `check-failed` on the first poll.
  - Assert that a journal with only a `start` entry makes the next watch absorb the old comments and approvals, print none of them and write a `baseline` entry.
  - Assert that the first poll writes the `baseline` entry before any `line` entry, and that a journal with a `baseline` and a `check-failed` line for check C makes the next watch print no `check-failed` for C, while a journal with a `baseline` and no such line makes it print it once.
  - Assert that a thread resolved before the first watch does not print `thread-resolved`, that a thread resolved in the gap prints it once, and that a thread open at the first watch and resolved in the gap prints it once.
  - Assert that a journal whose last line is cut is read without that line.
  - Assert that the next writer cuts the journal back to its last newline before it appends. The next entry then starts on a new line.
  - Use a journal where an older writer put a fragment and then a new entry. Assert that a third watch skips that complete line that does not parse, and still prints each other new event once.
  - Assert that the journal file has mode 0600 and its directory has mode 0700, that a directory owned by another user is refused, and that a journal path that is a symlink is refused.
  - Change the key of `failed_check` so that it holds the name, the URL and `startedAt` (design D-1).
  - Assert that a check run with the same URL and a new `startedAt` prints `check-failed` again, with a new key. Assert that a check run with the same three values prints it once.
  - Assert that `--repo ../..` and `--repo ./x` exit 2 and create no file outside the watch directory.
  - Assert that a second watch exits 5 and says that a watch already runs. Assert that after it exits 5 the journal holds each event id once.
  - Assert that a `--fresh` watch writes no journal entry and takes no lock.
  - Assert that the watch exits 2 for `--pr` 0, -5 and 2147483648 before it builds a path, and that `--pr 2147483647` is accepted.
  - Make sure that `uv run --with pytest --with pyyaml python -m pytest -q tests/test_pr_watch.py` passes.
- [ ] 1.2 Describe the journal in the pr-watch skill: a re-armed watch prints only new events, and an exit 5 means that a watch of the pull request already runs. Include the journal in the Codex path.
  - Make sure that `uv run --with pytest --with pyyaml python -m pytest -q tests/test_pr_watch.py` passes.
- [ ] 1.3 Run `/sb-agent-skills:fable-security-review` on the branch, because the watch writes a journal under the home directory. Make sure that the report holds no open finding with the status `CONFIRMED`.

## 2. Integration

- [ ] 2.1 Run `/sb-agent-skills:openspec-review pr-watch-journal implementation`. Make sure that `review.md` has a verdict other than `changes-requested`.

## Workflow follow-up

- Archive after the acceptance command passes on `main`.
