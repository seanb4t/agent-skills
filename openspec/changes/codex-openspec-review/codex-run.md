# Codex integration run

On 2026-12-21, Codex CLI 0.179.0 loaded four rendered roles from an isolated
Codex home. The test copied only the plugin and used a temporary Git checkout
with three unit conversions from the batch fixture. Each conversion had its
own capability, requirement, scenario and test.

The controller ran the tests and prepared three prompts with the installed
scripts. The session had two reviewer slots. It started two `osr-verify`
roles, waited for a completion and started the third. The three numbered
reports each held one grade and one matrix row. All three grades were
`MET`. The test file and the three individual tests passed.

The default uv cache lock was outside the sandbox. The first session stopped
with exit 125. A second sandboxed session used a private writable cache
and the same reports. The checkout comparisons and all three report checks
passed. The final comparison and merge ran in one command with the judge
off. The verdict was `approve` with three verified scenarios and no findings.

This run covered dispatch and merge before the controller began retaining
a separate digest of the first snapshot. The script tests also cover a
changed snapshot, a project role conflict and an unsafe handoff path.

A second fixture used the plan for a CSV export. With the separate digest
in place, Codex started the approach, fit and edges roles. All three
reported `ok`. Both comparisons and all three report checks passed. The
merge wrote `changes-requested` for the sample plan because the approach
reviewer found that it did not specify CSV quoting.
