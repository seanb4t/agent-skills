---
name: review-lint
description: Run the mechanical house-rule checks on a branch before any model review - narrating comments, sleeps and wall-clock waits in tests, version literals in live docs, and pins Renovate cannot see - and route the four judgement nominations (tests of third-party behaviour, tests of a test, tests of document text, docs prose unlike simple-english). Use when the operator runs /sb-agent-skills:review-lint or $sb-agent-skills:review-lint, before opening a pull request or pushing to an open one, or when asked to lint a diff against the house rules.
---

# Review lint

`scripts/review_lint.py` reads a unified diff and reports the added lines
that break a house rule. Read `house-rules` and `evidence-contract` first.

## Run it

Set `plugin_root` to the absolute path of the plugin and `skill_dir` to the
absolute path of this skill directory. In Claude Code, use
`${CLAUDE_PLUGIN_ROOT}` and `${CLAUDE_SKILL_DIR}`. In Codex, use the directory
of the `SKILL.md` that Codex loaded as `skill_dir`, and go up two directories
from it to get `plugin_root`. If Codex gives no skill path, report that it is
missing. Use the resolved paths in each shell call.

From the repository root, against the default branch:

```bash
base=$(git symbolic-ref --quiet --short refs/remotes/origin/HEAD || echo origin/main)
git fetch --quiet origin
"$plugin_root/scripts/run-script" "$skill_dir/scripts/review_lint.py" --base "$base" --json
```

`--base` runs `git diff <base>`, so uncommitted changes count. To lint a
saved diff instead, pass the file path, or `-` for stdin. Untracked files are
not in `git diff`: `git add -N <path>` first to include them.

Exit 0 means no gate fired; 1 means at least one gate fired; 2 means `git
diff` failed. Nominations never change the exit status.

## Gates

| Gate | House rule | Fires on an added line that |
|---|---|---|
| `narrating-comment` | `comments-say-what` | is a whole-line comment carrying a date, a PR, issue or commit reference, a plan or engram id, history, review narration or a measurement. Not in `docs/` or Markdown. |
| `time-based-test` | `tests-test-our-code` | sleeps or waits on the wall clock in a test file. Fake clocks, `sleep(0)` and waits inside string literals pass. |
| `docs-version-literal` | `docs-carry-no-version-literals` | holds a version in a live document under `docs/`. Dated documents (`YYYY-MM-DD-*.md`), `log.md` and front matter pass. |
| `renovate-invisible-pin` | `pins-are-visible` | pins a version where Renovate cannot see it: `pip install x==1.2.3`, `go install x@v1.2.3`, `npx x@1.2.3`, a release download URL, or a `*VERSION*=1.2.3` assignment without a `# renovate:` annotation on the line above. |

Report each gate finding with `evidence-contract`: id `LINT-<n>`, severity
`minor` (a `major` when it repeats a correction the operator already made),
confidence `CONFIRMED`, the path and line, the excerpt as evidence, and the
house rule. The fix for a narrating comment is to cut it to what the thing
is plus the constraint an editor could break, and move the rest to the
commit message, the PR description, `docs/` or engram.

## Nominations

The script nominates four kinds of added line. A nomination carries no
verdict.

| Nomination | The added line |
|---|---|
| `third-party-behaviour` | starts a third-party tool in test code, and a line near it asserts on the result. |
| `test-of-test` | imports a test module into test code, or starts a test runner such as `pytest` or `npm test`. |
| `doc-text-test` | reads a prose file in test code, such as `README.md`, `CHANGELOG` or a `.txt` file. |
| `prose-not-ste` | is docs prose with a semicolon, an em-dash, a modal other than can, will or must, a passive, or a sentence over 25 words. |

Test code is a test file. In a Rust source file, it is also each line below a
test attribute in the same hunk, such as `#[test]` or `#[cfg(test)]`.

The script matches patterns, so some nominations are wrong. A test that runs
our code on a file that the product reads is a good test. Decide each
nomination:

1. When the variable `SB_AGENT_SKILLS_JUDGE` names a judge command, score
   each nomination. The state is the nominated line with about ten lines of
   context from the file. Pipe the lines from the file to the judge, as the
   example shows. Never write text of the diff into a command, because the
   shell runs a `$(...)` in it. Start the judge with the directory of its
   file as the working directory.
   `$plugin_root/skills/suite-review/references/judge.md` states
   the command line and the answer of a judge. Use the rubric for its kind:

   ```bash
   J="$SB_AGENT_SKILLS_JUDGE"
   # third-party-behaviour
   sed -n '<first>,<last>p' '<path>' | (cd "$(dirname "$J")" && "$J" score --state-file - --question "How much does this test check a third-party tool instead of our code?" \
     --criterion "The asserted result comes from a tool this repository does not own" \
     --criterion "A change to our code would not change the result of the assertion" \
     --criterion "The test needs the tool installed, or a network, to run")
   # test-of-test
   sed -n '<first>,<last>p' '<path>' | (cd "$(dirname "$J")" && "$J" score --state-file - --question "How much does this test check another test instead of our code?" \
     --criterion "The line imports a test module, or it starts a test runner on the tests of this repository" \
     --criterion "The asserted result comes from a test or from a test helper, not from the product code" \
     --criterion "A change to our code would not change the result of the assertion")
   # doc-text-test
   sed -n '<first>,<last>p' '<path>' | (cd "$(dirname "$J")" && "$J" score --state-file - --question "How much does this test check the text of a document instead of our code?" \
     --criterion "The file is prose for a person to read, and the product code does not read it at run time" \
     --criterion "The assertion checks that the document holds a word, a phrase or a heading" \
     --criterion "A change to our code would not change the result of the assertion")
   # prose-not-ste
   sed -n '<first>,<last>p' '<path>' | (cd "$(dirname "$J")" && "$J" score --state-file - --question "How far is this prose from the simple-english rules?" \
     --criterion "It uses a semicolon or an em-dash" \
     --criterion "It uses a modal other than can, will or must" \
     --criterion "It uses the passive voice" \
     --criterion "It has a sentence longer than 25 words" \
     --criterion "It uses a word that a non-native reader may not know")
   ```

   Print each nomination with its score, highest first, and the total
   `cost_usd` when the judge gives one. The score orders the list; it never
   decides.
2. Decide each nomination against the house rule, in that order. If the
   variable is not set, or the judge fails (say it once), decide them in
   file order.
3. Report a nomination you uphold as a `PLAUSIBLE` finding. Drop the others
   and say how many you dropped.

## Report

End with the findings, then the status word from `evidence-contract`:
`DONE` when no gate fired and no nomination was upheld, otherwise
`DONE_WITH_CONCERNS`. Fix nothing unless the operator asks.
