# Spec Delta

## MODIFIED Requirements

### Requirement: Nominations are separate from gates
The script SHALL list, apart from the gates, lines it nominates for judgement: tests that appear to exercise third-party behaviour, tests that appear to test a test, tests that appear to read a prose document, and prose that appears not to follow the simple-english rules. Nominations SHALL carry no verdict; the skill SHALL send them to the typed-decisions capability or to the operator.

#### Scenario: Third-party test
- **WHEN** the diff adds a test that asserts the exit code of `terraform plan`
- **THEN** the line appears under `nominations` with the reason `third-party-behaviour`, not under a gate

#### Scenario: A test that imports a test
- **WHEN** the diff adds `from test_export import build_rows` to a file whose name matches the test pattern
- **THEN** the line appears under `nominations` with the reason `test-of-test`, not under a gate

#### Scenario: A test that runs the test runner
- **WHEN** the diff adds `subprocess.run(['pytest', 'tests/test_export.py'])` to a test file
- **THEN** the line appears under `nominations` with the reason `test-of-test`

#### Scenario: A test that reads a prose document
- **WHEN** the diff adds `text = Path('README.md').read_text()` to a test file
- **THEN** the line appears under `nominations` with the reason `doc-text-test`
- **AND** the script exits 0

#### Scenario: A test that writes a prose document
- **WHEN** the diff adds `(tmp / 'notes.md').write_text('draft')` to a test file
- **THEN** the report holds no `doc-text-test` nomination

#### Scenario: A read of a prose document outside a test
- **WHEN** the diff adds `text = Path('README.md').read_text()` to a file that does not match the test pattern
- **THEN** the report holds no `doc-text-test` nomination

#### Scenario: A test that imports the test library
- **WHEN** the diff adds `import pytest` and `@pytest.mark.parametrize('n', [1, 2])` to a test file
- **THEN** the report holds no `test-of-test` nomination

#### Scenario: A test that opens a prose document to write
- **WHEN** the diff adds `open('notes.md', 'w')` to a test file
- **THEN** the report holds no `doc-text-test` nomination

#### Scenario: A shell test that reads a prose document
- **WHEN** the diff adds `grep -q 'export' README.md` to a file whose name ends in `.bats`
- **THEN** the line appears under `nominations` with the reason `doc-text-test`

#### Scenario: A line that starts a test runner through a package tool
- **WHEN** the diff adds `subprocess.run(['npm', 'test'])` to a test file, and the next line asserts its return code
- **THEN** the line appears once under `nominations`, with the reason `test-of-test`

#### Scenario: A Rust test file that reads a prose document
- **WHEN** the diff adds `let text = std::fs::read_to_string("README.md").unwrap();` to `tests/cli.rs`
- **THEN** the line appears under `nominations` with the reason `doc-text-test`

#### Scenario: A Rust unit test in a source file
- **WHEN** a hunk of `src/lib.rs` adds `#[test]`, and below it `let text = include_str!("../README.md");`
- **THEN** the second line appears under `nominations` with the reason `doc-text-test`

#### Scenario: A Rust source line outside a test
- **WHEN** a hunk of `src/lib.rs` adds `#![doc = include_str!("../README.md")]`, and the hunk holds no test attribute
- **THEN** the report holds no `doc-text-test` nomination

#### Scenario: A test that opens a prose document to read
- **WHEN** the diff adds `open('README.md', encoding='utf-8')` to a test file
- **THEN** the line appears under `nominations` with the reason `doc-text-test`

#### Scenario: A runner name as an argument of another tool
- **WHEN** the diff adds `subprocess.run(['pip', 'install', 'pytest'])` to a test file, and the next line asserts its return code
- **THEN** the line appears under `nominations` with the reason `third-party-behaviour`

#### Scenario: A tool with test as a later argument
- **WHEN** the diff adds `subprocess.run(['cargo', 'build', '--features', 'test'])` to a test file
- **THEN** the line does not appear with the reason `test-of-test`

#### Scenario: A method named open that writes a prose document
- **WHEN** the diff adds `(tmp / 'notes.md').open('w')` to a test file
- **THEN** the line does not appear with the reason `doc-text-test`

#### Scenario: A test that runs the test runner through the interpreter
- **WHEN** the diff adds `subprocess.run([sys.executable, '-m', 'pytest', 'tests/a.py'])` to a test file
- **THEN** the line appears under `nominations` with the reason `test-of-test`

#### Scenario: A shell test that reads a prose document through run
- **WHEN** the diff adds `run grep -q export README.md` to a file whose name ends in `.bats`
- **THEN** the line appears under `nominations` with the reason `doc-text-test`

#### Scenario: A Rust test that runs a tool
- **WHEN** the diff adds `Command::new("terraform")` to `tests/cli.rs`, and the next line asserts its exit status
- **THEN** the line appears under `nominations` with the reason `third-party-behaviour`

#### Scenario: Rust code that is compiled only outside a test
- **WHEN** a hunk of `src/lib.rs` adds `#[cfg(not(test))]`, and below it `let text = include_str!("../README.md");`
- **THEN** the report holds no `doc-text-test` nomination
