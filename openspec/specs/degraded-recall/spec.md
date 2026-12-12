# degraded-recall Specification

## Purpose
A suite skill says plainly when engram or codegraph is unreachable and falls back to the command line, so recall is never skipped in silence.

## Requirements

### Requirement: Banner before any recall
Every suite skill SHALL check engram (one `list_rules` call) and, in an indexed repository, codegraph (one `codegraph status --json`) before its first recall, and SHALL print `ENGRAM_UNAVAILABLE` or `CODEGRAPH_UNAVAILABLE` as its first line when a check fails, with the error class (auth, unreachable, no index).

#### Scenario: engram authentication expired
- **WHEN** the engram MCP returns 401 or 403
- **THEN** the skill prints `ENGRAM_UNAVAILABLE (auth)` first and tells the operator to re-authenticate with `/mcp` in Claude Code or `codex mcp login engram` in Codex

### Requirement: CLI fallback without environment tokens
When the engram MCP is unreachable, the skill SHALL try the engram CLI with `--server` and the credential that `engram login` cached on this machine. It SHALL NOT pass a token from an environment variable or `--token-file`: the harness environment scrub removes names containing TOKEN, and a static token runs as `static_token:<owner>`, which cannot read private records such as handoffs. The skill SHALL report which rules it could and could not read.

#### Scenario: MCP down, CLI up
- **WHEN** the engram MCP is unreachable and the CLI answers
- **THEN** the skill reads the spine with the CLI, prints `ENGRAM_UNAVAILABLE (mcp; cli fallback)` and continues

#### Scenario: CLI not logged in
- **WHEN** the engram MCP is unreachable and the CLI has no cached login on this machine
- **THEN** the skill prints `ENGRAM_UNAVAILABLE (no recall)` and tells the operator to run `engram login --server <url>` once on this machine

#### Scenario: Both down
- **WHEN** neither the MCP nor the CLI answers
- **THEN** the skill prints `ENGRAM_UNAVAILABLE (no recall)` and continues without recall, and never claims to have recalled
