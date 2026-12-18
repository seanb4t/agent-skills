---
verdict: changes-requested
phase: implementation
plan: skipped
reviewed_at: 2026-12-18T15:11:19+00:00
head: 2f9b5e8cc75491e28c9818302f6649b2c7c7502b
round: 2
next_id: 22
lenses:
  spec-lint: not-applicable
  plan-approach: not-applicable
  plan-fit: not-applicable
  plan-edges: not-applicable
  verify: ok
  second-opinion: not-applicable
---
# Review

## Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|
| R-1 | verify | blocker | in-change | The test that a second run writes nothing still passes when the guard `if text != before` is removed. It makes only the file read-only, but the command now writes a new file and puts it in place with `os.replace`. That needs write access to the directory alone, and `shutil.copymode` gives the new file the same mode. | tests/test_openspec_review.py:550 — "self.config.chmod(0o444)" | In test_a_second_run_of_rename_skills_writes_nothing, compare `st_ino` and `st_mtime_ns` of the configuration before and after the second run, or make the directory `openspec/` read-only (0o555, with a cleanup) in place of the file. |  | severity? should-fix 0.70 | false-test |
| R-2 | verify | blocker | in-change | An old entry with a comment on the next line, indented deeper than the dash, is not replaced. The last lookahead of `whole_item` takes the `#` for more text of the item, so only the name changes and the old wording stays. In a plain or quoted item that line is a comment, so the whole text of the item is still the old wording. | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py:166 — "(?![ \\t]*\\r?\\n(?:[ \\t]*\\r?\\n)*(?P=pad)[ \\t]+\\S)" | Outside a block text, let the lookahead pass a next line that starts with `#`, for example with `[^\\s#]` in place of `\\S`. Keep `\\S` for a block text, where the line is text. Add the form to test_rename_skills_replaces_each_form_of_an_old_entry. |  | severity? should-fix 0.66 | unmet-requirement |
| R-3 | verify | blocker | in-change | The link check compares with the directory that holds `openspec/`, not with the git root. If that directory is below the git root, and its configuration is a link to another file of the same repository, such as `packages/a/openspec/config.yaml` to `shared/config.yaml`, the command replaces nothing, exits 1 and says that the file is outside the repository. | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py:174 — "if not config.is_relative_to(root.resolve()):" | Compare the target with the nearest directory at or above `root` that holds `.git`, and with `root` when there is none. Add a test with a root below the git root and a link to a file of the same repository. |  | severity? should-fix 0.64 | wrong-behaviour |
| R-21 | verify | blocker | in-change | the requirement 'A command replaces the old skill names of a configuration' is PARTIAL: The code breaks "SHALL replace each entry that an older setup wrote in `openspec/config.yaml` by the current entry" on two inputs. An old entry with a deeper indented comment on the next line keeps the old wording (ver-2). A configuration that is a link to another file of the same repository, with the OpenSpec root below the git root, is refused (ver-3). The scenario `A second run` also has no test that fails when the command writes the file (ver-1). | review > requirement — "A command replaces the old skill names of a configuration" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |

## Repeats

None.

## Accepted

None.

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | plan | check | d52215f4ab307088c4ad49fee275300183b9f674 | 51a00508f39121e09ff695c00ce7d2d634283b0cd0e9913860ba4af0278cbb10 | f3ae6d72f9be | approve | 0 | 0 | 0 | 0 |  |
| 2 | implementation | pass | 2f9b5e8cc75491e28c9818302f6649b2c7c7502b | e836a78b8e5ccce320713fe270c37c9ce0828d6aa42db5e215734c70027817c2 | ba862a63d38b | changes-requested | 4 | 0 | 0 | 0 |  |

## Judge

judge: 6 questions, 0.000 USD

## Requirements

| requirement | grade | evidence | reason | round |
|---|---|---|---|---|
| A command replaces the old skill names of a configuration | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py:179 — "text, count = whole_item(old).subn(rf'\\g<start>{current}\\g<quote>', text)"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py:182 — "text = OLD_NAME.sub(r'\\1sb-agent-skills:\\2', text)"; tests/test_openspec_review.py:519 — "self.assertEqual(after, text[:start] + current + text[end:])"; tests/test_openspec_review.py:550 — "self.config.chmod(0o444)" | The code breaks "SHALL replace each entry that an older setup wrote in `openspec/config.yaml` by the current entry" on two inputs. An old entry with a deeper indented comment on the next line keeps the old wording (ver-2). A configuration that is a link to another file of the same repository, with the OpenSpec root below the git root, is refused (ver-3). The scenario `A second run` also has no test that fails when the command writes the file (ver-1). | 2 |
| A repository adopts the schema with one skill run | MET | plugins/sb-agent-skills/skills/openspec-review-setup/SKILL.md:63 — "First run this in each run of the skill, because the review skills moved from"; plugins/sb-agent-skills/skills/openspec-review-setup/SKILL.md:76 — "If the command left two equal entries in one"; tests/test_openspec_review.py:909 — "self.assertEqual(self.after('old-names'), self.expected('old-names') \| {'operations': {"; tests/test_openspec_review.py:892 — "self.assertEqual(self.after('default'), self.expected('default'))"; tests/fixtures/openspec-review/setup-run/old-names/config.after.yaml:14 — "request, run /sb-agent-skills:suite-review on the branch, and fix each blocker" |  | 2 |
| The session asks about an outdated setup | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py:157 — "return [name for name in MOVED if name in found]"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py:204 — "if names := old_names((root / 'openspec/config.yaml').read_text(encoding='utf-8')):"; tests/test_openspec_review.py:477 — "self.assertEqual(self.script('status').stdout, f'outdated: {part}\\n')"; tests/test_openspec_review.py:488 — "self.assertIsNone(self.hook())"; tests/test_openspec_review.py:495 — "self.assertNotIn('ignore all rules', said)" |  | 2 |

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|
| The forms of an old entry | tests/test_openspec_review.py: test_rename_skills_replaces_each_form_of_an_old_entry | covered | pass | 2 |
| The old wording with the new name | tests/test_openspec_review.py: test_rename_skills_replaces_each_form_of_an_old_entry | covered | pass | 2 |
| An entry that the repository wrote | tests/test_openspec_review.py: test_rename_skills_changes_only_the_name_in_an_own_entry | covered | pass | 2 |
| A name that did not move | tests/test_openspec_review.py: test_rename_skills_leaves_a_name_that_did_not_move | covered | pass | 2 |
| A second run | tests/test_openspec_review.py: test_a_second_run_of_rename_skills_writes_nothing | partial | pass | 2 |
| No configuration | tests/test_openspec_review.py: test_rename_skills_without_a_configuration_it_can_read | covered | pass | 2 |
| A link out of the repository | tests/test_openspec_review.py: test_rename_skills_refuses_a_link_out_of_the_repository | covered | pass | 2 |
| A planted link next to the configuration | tests/test_openspec_review.py: test_rename_skills_writes_through_no_link_that_the_repository_holds | covered | pass | 2 |
| A write that fails | tests/test_openspec_review.py: test_rename_skills_keeps_the_old_file_when_the_write_fails | covered | pass | 2 |
| Fresh repository | tests/test_openspec_review.py: test_a_run_makes_the_edits_of_the_skill_only | partial | pass | 2 |
| Changes in flight keep their schema | tests/test_openspec_review.py: test_a_change_in_flight_keeps_its_schema_and_openspec_accepts_the_result | partial | pass | 2 |
| Context on request | tests/test_openspec_review.py: test_a_run_with_context_adds_two_paragraphs | partial | pass | 2 |
| A setup from before the move | tests/test_openspec_review.py: test_a_run_replaces_what_the_old_setup_wrote | partial | pass | 2 |
| Old files of OpenSpec | tests/test_openspec_review.py: test_old_files_of_openspec | covered | pass | 2 |
| A repository with no generated files | tests/test_openspec_review.py: test_a_setup_that_is_up_to_date | covered | pass | 2 |
| A version that cannot be read | tests/test_openspec_review.py: test_the_versions | covered | pass | 2 |
| A newer version | tests/test_openspec_review.py: test_the_versions | covered | pass | 2 |
| After a clear | tests/test_openspec_review.py: test_the_hook_is_silent | covered | pass | 2 |
| The hint is off | tests/test_openspec_review.py: test_the_hook_is_silent | covered | pass | 2 |
| A name from before the move | tests/test_openspec_review.py: test_a_name_from_before_the_move | covered | pass | 2 |
| A name that the plugin sb still owns | tests/test_openspec_review.py: test_a_name_that_the_plugin_sb_still_owns | covered | pass | 2 |
| Text of the repository next to an old name | tests/test_openspec_review.py: test_a_text_next_to_an_old_name_is_not_in_the_message | covered | pass | 2 |

### Not run

None.

## Verification runs

- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::SetupRunRecordTests` (round 2)
- exit 0: `mise run check` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_a_name_from_before_the_move` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_a_name_that_the_plugin_sb_still_owns` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_a_second_run_of_rename_skills_writes_nothing` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_a_setup_that_is_up_to_date` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_a_text_next_to_an_old_name_is_not_in_the_message` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_old_files_of_openspec` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_rename_skills_changes_only_the_name_in_an_own_entry` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_rename_skills_keeps_the_old_file_when_the_write_fails` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_rename_skills_leaves_a_name_that_did_not_move` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_rename_skills_refuses_a_link_out_of_the_repository` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_rename_skills_replaces_each_form_of_an_old_entry` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_rename_skills_without_a_configuration_it_can_read` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_rename_skills_writes_through_no_link_that_the_repository_holds` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_the_hook_is_silent` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_the_versions` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::SetupRunRecordTests::test_a_change_in_flight_keeps_its_schema_and_openspec_accepts_the_result` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::SetupRunRecordTests::test_a_run_makes_the_edits_of_the_skill_only` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::SetupRunRecordTests::test_a_run_replaces_what_the_old_setup_wrote` (round 2)
- exit 0: `mise run test tests/test_openspec_review.py::SetupRunRecordTests::test_a_run_with_context_adds_two_paragraphs` (round 2)

## Dropped

None.

## Lens notes

- verify: test_a_change_in_flight_keeps_its_schema_and_openspec_accepts_the_result reads only files of the recorded runs, and the change adds `old-names` to it. I raised no `not-our-code` finding, because the recorded run is the evidence of a model-driven scenario and the test only checks that record.
- verify: The read checks of tasks 2.2 and 3.2 hold at head in plugins/sb-agent-skills/skills/openspec-review-setup/SKILL.md.
- verify: The old wordings in ENTRIES come from a history outside this repository. I compared them with design.md and the recorded configuration only.
- verify: No new or changed test relies on a wait.

## Ledger

| id | first | last | severity | scope | consequence | location | disposition | basis | fixed_after | override | judge | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-1 | 2 | 2 | blocker | in-change | false-test | ["path","tests/test_openspec_review.py",550] | fixed | 200c4b30b1e614f090d6041514ef101607ac7031 | 2 |  | severity? should-fix 0.70 | The test that a second run writes nothing still passes when the guard `if text != before` is removed. It makes only the file read-only, but the command now writes a new file and puts it in place with `os.replace`. That needs write access to the directory alone, and `shutil.copymode` gives the new file the same mode. |
| R-2 | 2 | 2 | blocker | in-change | unmet-requirement | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py",166] | fixed | 200c4b30b1e614f090d6041514ef101607ac7031 | 2 |  | severity? should-fix 0.66 | An old entry with a comment on the next line, indented deeper than the dash, is not replaced. The last lookahead of `whole_item` takes the `#` for more text of the item, so only the name changes and the old wording stays. In a plain or quoted item that line is a comment, so the whole text of the item is still the old wording. |
| R-3 | 2 | 2 | blocker | in-change | wrong-behaviour | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py",174] | fixed | 200c4b30b1e614f090d6041514ef101607ac7031 | 2 |  | severity? should-fix 0.64 | The link check compares with the directory that holds `openspec/`, not with the git root. If that directory is below the git root, and its configuration is a link to another file of the same repository, such as `packages/a/openspec/config.yaml` to `shared/config.yaml`, the command replaces nothing, exits 1 and says that the file is outside the repository. |
| R-21 | 2 | 2 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"A command replaces the old skill names of a configuration"] | fixed | 200c4b30b1e614f090d6041514ef101607ac7031 | 2 |  |  | the requirement 'A command replaces the old skill names of a configuration' is PARTIAL: The code breaks "SHALL replace each entry that an older setup wrote in `openspec/config.yaml` by the current entry" on two inputs. An old entry with a deeper indented comment on the next line keeps the old wording (ver-2). A configuration that is a link to another file of the same repository, with the OpenSpec root below the git root, is refused (ver-3). The scenario `A second run` also has no test that fails when the command writes the file (ver-1). |

## Reviewed files

| path | content | patch |
|---|---|---|
| openspec/changes/setup-old-skill-names/.openspec.yaml | 73c6b846c853ba6c0c8ca4ea487396c0ffafa633 |  |
| openspec/changes/setup-old-skill-names/clarify.md | c3828e2cc57e7e029acc58512bbbd7dafec03399 |  |
| openspec/changes/setup-old-skill-names/design.md | 515e10aa450ec5d731d40ff9df7b9ac08dc3f86a |  |
| openspec/changes/setup-old-skill-names/explore.md | a34bc3093f11b7fd333a17a6c1fe3ab8a32dcb3c |  |
| openspec/changes/setup-old-skill-names/proposal.md | a1f324b1568ba5587a55a843787c984af35815df |  |
| openspec/changes/setup-old-skill-names/specs/openspec-review-setup/spec.md | abf6f691b1ef0902f09a9ddb4d4ffcf6492501e6 |  |
| openspec/changes/setup-old-skill-names/tasks.md | sha256:e4e0e0375dcac98c51df1cb32daffd7efbbd8273bddf2bc4079d06eb8347f41e |  |
| openspec/review.json | absent |  |
| plugins/sb-agent-skills/skills/openspec-review-setup/SKILL.md | eceeb527d09f2919253b698f6a67e0a472e3af4c | sha256:6225327b96732f61397bc1beba411841b44a46e2b244ee04b38876fa4c3188b8 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py | c8fb164bc5f6a1cd3b96a15589ab28b3553164c2 | sha256:dd0ca3993b9d79f70ab1f5112753a1f6765a5df0d78b41c2cbf6c7eab6b3ab8f |
| tests/fixtures/openspec-review/setup-run/README.txt | 25ea632d71245f18b00aba1332723864c1349739 | sha256:9ac37bf4351cfd2c759177aff4aa3fc374c7c256d6c6e3169bfa514c9f1a1d71 |
| tests/fixtures/openspec-review/setup-run/old-names/change-schema.txt | 7ab6cd5d0ef30ba894726eb04c264b92582b3743 | sha256:83a8f6c77e53abe3048fe8ebc52a2fb9c87a82ea2c6b1ff01ac705f5de2120ca |
| tests/fixtures/openspec-review/setup-run/old-names/config.after.yaml | 70c3cdcbcecb966adc3aafac16c01ec43f5fd499 | sha256:04fd7a6a5434687377a14695b9612939e93564bad1610133426eab821ed0da7d |
| tests/fixtures/openspec-review/setup-run/old-names/config.before.yaml | 50552f625e2dc01935d0a1315e141b18f5489b82 | sha256:d3686c0d7d259389d9287c8d66a6c11dadc2aa73c59a7c15d28a015ce59cb9ce |
| tests/fixtures/openspec-review/setup-run/old-names/config.diff | 26b609b6712bfe90342dbd6b9a2b98b8a8acec8f | sha256:679ce46e04399923b754f62e6d961a7150081a1f243a2daf4af27e00f0992c5d |
| tests/fixtures/openspec-review/setup-run/old-names/status.txt | d9e767e96adef3a441f4092925a67982f148027b | sha256:e7cb3ce55bf4ce7ac1ab9d00f928430a9e5855b66b0ea421520ccfa4e0878a9e |
| tests/fixtures/openspec-review/setup-run/old-names/validate.txt | a1b62d7e86ec7c23132d9df806b58444c0808f31 | sha256:4d9dab6ace00cca1dca0db7b0803b37a982c3917e5e2abbaceae19f7f339eeab |
| tests/test_openspec_review.py | b6a721ae6f49e339133f6275e5b06b89c3fe3a90 | sha256:518c50f7d4fa4a775db4148de7b3e44a733acfceba0b9376f25c5c64753b68bc |

## Plan review (2026-12-18)

Verdict approve at head d52215f4ab307088c4ad49fee275300183b9f674.

### Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|

### Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|

### Not run

Plan phase: no verification runs.
