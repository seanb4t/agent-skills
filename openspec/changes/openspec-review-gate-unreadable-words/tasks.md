# Tasks

## 1. The gate

- [ ] 1.1 Add the marking scanner and the denial for an unreadable directory, with its tests first: each form, wrappers, a later literal `cd`, literal words and ordinary commands. Verify with `mise run test tests/test_openspec_review.py::GateTests`. Covers: The gate denies an archive in a directory that it cannot read; The archive gate runs from the plugin hooks and allows outside its scope
- [ ] 1.2 Add the denial for an unreadable change name, with its tests first. Verify with `mise run test tests/test_openspec_review.py::GateTests`. Covers: The gate denies a change name that it cannot read
- [ ] 1.3 Add the denial for a move that may be an archive, with its tests first, and say the new rules in the docstring of the gate. Verify with `mise run test tests/test_openspec_review.py::GateTests`. Covers: The gate denies a move that may be an archive

## 2. Whole check

- [ ] 2.1 Run each check of the repository. Verify with `mise run check`. Covers: none
