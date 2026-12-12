# Spec Delta

## Purpose

A fixture capability for the OpenSpec review tests.

## ADDED Requirements

### Requirement: The tool prints its version
The tool SHALL print its version on `--version`.

#### Scenario: Version flag
- **WHEN** the user runs `tool --version`
- **THEN** stdout holds the version and the exit code is 0

#### Scenario: Unknown flag
- **WHEN** the user runs `tool --bogus`
- **THEN** stderr names the flag and the exit code is 2
