# Tasks

## 1. The guard

- [x] 1.1 Add `rg_stdin.py` and call it from `rg-guard`, with the denied and the allowed cases as tests first. Make sure that the denied and the allowed cases hold. Verify with `mise run test tests/test_grepping_rg_guard.py`. Covers: The rg guard denies a search that would wait on standard input

## 2. The skill text

- [x] 2.1 State the rule in `SKILL.md`, and the assumption and its probe in `references/ripgrep.md`. Make sure that the skill holds the rule, and the reference the version and both probe commands. Verify with `python3 -c 'import pathlib as p;d=p.Path("plugins/sb-agent-skills/skills/grepping");r=(d/"references/ripgrep.md").read_text();assert "Always give" in (d/"SKILL.md").read_text() and "2.1.358" in r and "# <<x" in r and r.count("os.fstat(0).st_mode)")==2'`. Covers: The grepping skill states how to keep rg from waiting

## 3. Whole check

- [x] 3.1 Run each check of the repository. Make sure that each check passes. Verify with `mise run check`. Covers: none
