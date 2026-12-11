# Design

## Context

The CLI parses flags by hand in `tool/cli.py`. A second parser in `tool/version.py` was added for the version flag.

## Goals / Non-Goals

**Goals:** print the version.

**Non-Goals:** a full argument parser.

## Decisions

### D1: Independent flag loops

Each error path prints and exits on its own. The version parser repeats the flag loop of `cli.py` so the two files stay independent.

## Risks / Trade-offs

- [Two flag loops drift] → none planned.

## Open Questions

- Is `-V` an alias? Task 1.1 assumes yes.
