# Design

## Context

Git has many settings that start a program, so switching off single settings cannot be complete.

## Goals / Non-Goals

Goals: no program that the repository names runs, and the decisions for ordinary repositories stay. Non-goal: protection against the configuration of the user or of the system.

## Decisions

- **A throwaway common directory.** `GIT_DIR` stays the real git directory, so HEAD and the index are the real ones. `GIT_COMMON_DIR` is a temporary directory with links to the ref and info stores and a configuration file that the gate writes. `GIT_OBJECT_DIRECTORY` is the real object store, so relative alternates resolve. This works for plain, linked-worktree, reftable and SHA-256 repositories.
- **An allowlist with a pattern for each key.** No key on it can name a program or a path. The original file is read with `git config --file --no-includes`.
- **The configuration of the user and of the system stays.** It is the operator's own, and to drop it changes decisions, for example on line endings. The same holds for `GIT_CONFIG_*`. A few command-line options override both for the file system monitor, the hook directory and the protocols.
- **Opt-in in the shared library.** `isolated_git()` covers the calls of the gate. The other scripts behave as before.
- **The delta specs are compared by content.** `git status` trusts the index, ignore rules and file times, so it alone cannot show that a file is unedited. The gate also compares each Markdown file under the delta specs with HEAD, and denies a link there.
- **One history.** The gate reads no replace ref, graft or commit graph of the repository.
- **The replace refs and grafts may not change the merge base.** The gate does not read them, so a history that only they join would have no merge base and no changed files. It asks for the merge base a second time with them, and denies when the two differ.
- **A time limit for the decision.** A command runs when its hook runs out of time. The git calls of one decision share 6 of the 10 seconds, and the gate denies when they pass. The hook does not set `onFailure: block`, because a failing hook would then stop ordinary commands.
- **Submodules.** `git status` ignores them, and a submodule or another repository in the delta specs, or above them, denies.

## Risks / Trade-offs

- If the repository's attributes select a program that the user configured globally, such as a large file filter, that program can still run.
- A change name typed in the wrong case is denied on a volume that ignores case.
- Windows is not tested.
- The ownership check of git does not apply, because the gate names the git directory itself.
- A process that the agent kills can leave the temporary directory behind. It holds links and a configuration file only.
