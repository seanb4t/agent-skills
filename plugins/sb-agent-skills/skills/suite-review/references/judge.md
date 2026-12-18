# The judge

The judge is a command that answers one typed question about a text. The
plugin holds no judge. The variable `SB_AGENT_SKILLS_JUDGE` holds the path
of the judge command of the site. If the variable is not set, no skill and
no script asks a judge.

The answers are advice. A caller never lets an answer decide alone.

## Command line

```text
<judge> noul   --state TEXT --question TEXT [--when-true TEXT] [--when-false TEXT]
<judge> choice --state TEXT --question TEXT --label NAME[=DESCRIPTION] --label ...
<judge> score  --state TEXT --question TEXT [--criterion TEXT ...] [--levels N]
```

- `noul` asks a question with the answer yes or no.
- `choice` asks for one of the labels.
- `score` asks for a score against the criteria.
- `--state-file PATH` takes the place of `--state`. It reads the state from
  a file. If the path is `-`, it reads the state from stdin.

A caller starts the judge with the directory of the judge file as the
working directory. A caller can start several calls at the same time, at
most 8.

## Answer

The judge prints one JSON object and exits 0.

| Command | Fields |
|---|---|
| `noul` | `probability`, a number from 0 to 1 that the answer is yes |
| `choice` | `choice`, the label, and `probabilities`, a number from 0 to 1 for each label |
| `score` | `score`, a number |

Each answer can hold `cost_usd`, the cost of the call. A caller reads a
missing cost as 0.

## No answer

If the judge cannot answer, it prints one line of the form
`<NAME>_UNAVAILABLE (<reason>)` and exits with a status that is not 0. A
caller then takes the path that it takes with no judge, and it names the
reason.

A caller reads an answer that is no JSON object, or a probability outside 0
to 1, as no answer.
