# Tasks

## 1. The guard

- [x] 1.1 Add `rg_stdin.py` and call it from `rg-guard`, with the denied and the allowed cases as tests first. Make sure that the denied and the allowed cases hold. Verify with `mise run test tests/test_grepping_rg_guard.py`. Covers: The rg guard denies a search that would wait on standard input

## 2. The skill text

- [x] 2.1 State the rule in `SKILL.md`, and the assumption and its probe in `references/ripgrep.md`. Make sure that the reference names the version and both probe commands. Verify with `rg -c 'os.fstat\(0\)|2\.1\.358' plugins/sb-agent-skills/skills/grepping/references/ripgrep.md`. Covers: The grepping skill states how to keep rg from waiting

## 3. Whole check

- [ ] 3.1 Run each check of the repository. Make sure that each check passes. Verify with `mise run check`. Covers: none
