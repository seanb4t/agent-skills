# Proposal

## Why

Codex can block an archive that lacks a review, but it cannot run the four reviewers that produce the review. Issue #127 still requires a switch to Claude Code to finish a change.

## What Changes

- Ship the four OpenSpec reviewers for Codex with the same instructions and progress reports as their Claude Code counterparts.
- Run plan and implementation reviews in Codex. Before a round starts reviewers, make sure that the required roles are current and can write their reports.
- Stop a Codex review if the checkout changes during the round or a required report still fails after one repair attempt.
- Use a Claude second opinion for a deep review in Codex. Keep the Codex second opinion in Claude Code.
- Give both products the same archive guidance.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `agent-definitions` adds the shared turn guidance to the Codex output for reviewers.
- `openspec-review` adds Codex as a controller and reviewer host. It retains the existing report format, verdicts and archive decisions.

## Impact

The change touches the agent definitions and generator, the review skill, the scripts for the review and the archive gate, the registration instructions and their tests. It reuses the checkout comparison from the second reader. No prerequisite change remains. PRs #145 and #146 shipped the hook and its spec.

After installation or update, users register the four generated files in the Codex agents directory and start a fresh session. A deep review in Codex needs a working Claude reader. The ordinary review needs no other product or site configuration.

A new installer, changes to hook trust, a port of the exploration skill, and changes to the review schema or the archive policy are out of scope.
