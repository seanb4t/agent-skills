# Tasks

## 1. The gate

- [x] 1.1 Add `quote_states`, the marker and the denial for an unreadable directory, with its tests first: each form with the exact word in the reason, going up, wrappers, scripts and heredocs, a brace group, a later literal `cd`, literal words, ordinary commands, the escape variable, and `test_a_denied_command_stays_denied` with `openspec archive "a/$N"`, `echo "$X"; openspec archive alpha` with no review and an `mv` archive followed by `ls *`. Verify with `mise run test tests/test_openspec_review.py tests/test_grepping_rg_guard.py`. Covers: The gate denies an archive in a directory that it cannot read; The archive gate runs from the plugin hooks and allows outside its scope
- [x] 1.2 Add the denial for an unreadable change name, with its tests first. Verify with `mise run test tests/test_openspec_review.py::GateTests`. Covers: The gate denies a change name that it cannot read
- [x] 1.3 Add `is_change_dir` and the denials for the two move requirements, with their tests first, each allowed case too, and say the new rules in the docstring of the gate. Verify with `mise run test tests/test_openspec_review.py::GateTests`. Covers: The gate denies a move that may be an archive; The gate denies a move of a change that it cannot locate

## 2. Whole check

- [ ] 2.1 Run each check of the repository. Verify with `mise run check`. Covers: none
