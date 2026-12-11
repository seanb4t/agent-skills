# Design

## Context

See `proposal.md`, Why. This change came out of the split of a larger change on 2026-12-01. The decision text below is the design of that change, with each part that belongs to another change taken out. A plan review approved that text before the split, so this change needs its own plan review.

The facts below were observed on one Mac on 2026-11-19, except where a fact names another date.

- `pr_watch.py` keeps its seen ids in memory only. A watch that `/loop` re-arms lists the open items again as `existing-` lines. Its first poll absorbs every comment, change request and approval into its baseline without printing them. It does print a check that already failed, and a test asserts that. A failed check without an Actions URL prints as `check-<hash of its name>`. The watcher tells a re-run apart by an in-memory key. A check run with a details URL has a key with the URL and without `startedAt`. A re-run with the same URL keeps its key and prints nothing. D-1 changes the key.

## Goals / Non-Goals

**Goals:**

- A watch that survives `/loop` and a restart, and prints each event once.
- One journal format that the detached watch and `follow` of `pr-watch-detached` can read later.

**Non-Goals:**

- A detached watch, program status and `follow`. The change `pr-watch-detached` owns them.

## Decisions

### D-1. The watch journal is the cursor

Each watch appends JSON lines to `~/.local/state/agent-suite/watch/<owner>/<name>/<n>.jsonl`. The file has mode 0600, and the directory has mode 0700. An entry has a `kind`:

- `start`: the time, the `mode` (`session` or `detached`) and the deadline.
- `baseline`: ids only. It holds the ids that a first poll absorbs without printing: comments, change requests, approvals, and `resolved:<thread id>` for each review thread that is already resolved. It holds no failed-check key.
- `line`: a printed line, the time, and the ids that the line covers. An `existing-comment` line covers the thread id. A `thread-resolved` line covers `resolved:<thread id>`. A `check-failed` line also holds the check key. The key is an opaque hash of the check name, its details URL and its `startedAt`: the first 16 hex characters of a sha256 over the three values, joined by newlines. A missing value counts as an empty string. `failed_check` of `pr_watch.py` returns the same three values as its in-memory key, so one key serves the journal and the compare inside one watch. If a re-run has a new `startedAt`, it gets a new key. Its URL does not matter. The journal never holds the check name.

A watch absorbs by one rule: the journal has no `baseline` entry. The first poll of such a watch writes the `baseline` entry in one append, before it prints or journals any line. The entry holds every comment, change request, approval and resolved thread of that poll. A watch can die at any point of its first poll. If it dies before the write, the journal holds only a `start` entry, and the next watch absorbs again. If it dies after the write, the journal holds a baseline, and the next watch compares as the next paragraph says. A check that already failed is never absorbed. The first poll prints it as `check-failed` with its key after the baseline write, as the script does today. If the watch dies before it journals that line, the next watch prints it once. If it dies after, the journal holds the key, and the next watch skips it.

A watch that finds a `baseline` entry loads the ids and check keys of all `baseline` and `line` entries before its first poll. It prints each item that the journal does not hold. It skips each item that the journal holds. A comment, an approval, a resolution or a check result that landed while no watch ran prints once. A check that fails again after a re-run has a new key, so it prints again.

The sighting of a thread and its resolution have separate ids. A thread that was open at the first watch has its plain id in the journal. Its resolution in the gap has `resolved:<id>` and is not there, so `thread-resolved` prints once. A thread that reopens and closes again between two watches does not print twice, because `resolved:<id>` is the only key.

The journal can end in a torn line, because a restart of the terminal server stops a watch at any moment. A reader takes only lines that end in a newline and skips a last line without one. It also skips a complete line that does not parse as a JSON object with a `kind`. The writer holds the lock (below) before its first write. Before it appends, it cuts the journal back to its last newline, so a fragment never becomes a complete line. It cuts through a file descriptor that it opens with `O_RDWR`, `O_APPEND` and `O_NOFOLLOW`, as for the append.

The journal writer is local to `pr_watch.py`. The one other writer of a state directory lives in a file outside the plugin, and it fixes one directory. The journal needs a nested directory. So `pr_watch.py` makes each directory with mode 0700 and checks that the caller owns it. It opens the file with `O_APPEND`, `O_NOFOLLOW` and mode 0600. These are the same checks as the original, and task 1.1 asserts them.

The option `--fresh` neither reads nor writes the journal, and it takes no lock. If the owner or the name of `--repo` is only dots, the script exits 2 before it builds any path. So no journal or lock file can leave the watch directory. The number `--pr` has one bound: 1 to 2147483647, the range of GitHub's Int. Any other value exits 2 before the script builds a path. So a file name never holds a number of unbounded length. The change `pr-watch-detached` applies the same bound to `--detach` and `follow`.

Every watch takes an exclusive `fcntl.flock` on `<n>.lock` in the watch directory before its first write to the journal, and holds it for its life. So a journal has one writer. A second watch of the same pull request exits 5 without writing and says that a watch already runs. The exit status 5 is new: the script already uses 0 to 4.

Alternatives:

- Re-listing without a journal. It lost, because every re-arm repeats each open item.
- Journal lines that hold the comment text. They lost, because the journal then holds data that GitHub already holds, and the id is enough to compare.
- A shared writer in a file outside the plugin for the journal. It lost, because it is a third copy of `state_dir` that the parity test cannot compare with a nested directory.

## Degraded behavior

- engram unreachable: the skills print the recall banner of `house-rules` and go on. This change does not use engram at run time.
- codegraph unreachable: this change does not use codegraph at run time.
- A second watch of one pull request: it exits 5 and says that a watch already runs.
- GitHub unreachable: a running watch keeps its last state and retries at its next poll.

## Files

Changed: `plugins/sb-agent-skills/skills/pr-watch/SKILL.md`, `scripts/pr_watch.py` and `tests/test_pr_watch.py`.

## Risks / Trade-offs

- The journal holds ids and fixed lines, not text. A stolen journal tells an attacker which pull requests the operator watched, and nothing more.

## Open Questions

None.
