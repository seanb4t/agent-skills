# skill-script-paths Specification

## Purpose
Allow shared skills and the suite lint agent to run scripts from the active plugin while working in the target repository.

## Requirements

### Requirement: Shared skills locate scripts in the active plugin

A shared skill that calls a plugin script SHALL tell Codex how to find the script and runner from the installed skill file. It SHALL run the script from the target repository. A suite review that starts the Codex lint role SHALL give it the path of the lint script in the active plugin.

#### Scenario: Standalone lint from another repository

- **WHEN** the operator invokes the installed lint skill from another repository
- **THEN** the skill gives a script command that uses the installed plugin and keeps the other repository as its working directory

#### Scenario: Lint in a suite review

- **WHEN** the Codex suite review starts its lint role
- **THEN** the brief supplies the installed lint script path and the role uses that path
