---
verdict: approve
phase: implementation
plan: skipped
reviewed_at: 2026-12-18T15:32:40+00:00
head: bb3b74642568ddf5b1fc89ac1c224b3af4e3d728
round: 4
next_id: 23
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

## Repeats

None.

## Accepted

None.

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | plan | check | d52215f4ab307088c4ad49fee275300183b9f674 | 51a00508f39121e09ff695c00ce7d2d634283b0cd0e9913860ba4af0278cbb10 | f3ae6d72f9be | approve | 0 | 0 | 0 | 0 |  |
| 2 | implementation | pass | 2f9b5e8cc75491e28c9818302f6649b2c7c7502b | e836a78b8e5ccce320713fe270c37c9ce0828d6aa42db5e215734c70027817c2 | ba862a63d38b | changes-requested | 4 | 0 | 0 | 0 |  |
| 3 | implementation | pass | ad357368bee59f00a470fa06077d2c8782907231 | 41bf88847a71e7616d789bfc1cdbe99b1019e475e9376c744d7bf544efb08400 | ce3241c3c3b9 | changes-requested | 1 | 0 | 1 | 3 |  |
| 4 | implementation | pass | bb3b74642568ddf5b1fc89ac1c224b3af4e3d728 | d22be9faf4a1618d7cec802488691b91711e045041e20af81ba6eb77e75334f8 | 0da89aa9e80d | approve | 0 | 0 | 0 | 2 |  |

## Judge

judge: 0 questions, 0.000 USD

## Requirements

| requirement | grade | evidence | reason | round |
|---|---|---|---|---|
| A command replaces the old skill names of a configuration | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py:181 — "text, count = whole_item(old).subn("; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py:176 — "if not config.is_relative_to(repository):"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py:186 — "if text != before:"; tests/test_openspec_review.py:520 — "self.assertEqual(after, text[:start] + current + text[end:])"; tests/test_openspec_review.py:556 — "self.assertEqual((after.st_ino, after.st_mtime_ns), (before.st_ino, before.st_mtime_ns))" |  | 4 |
| A repository adopts the schema with one skill run | MET | plugins/sb-agent-skills/skills/openspec-review-setup/SKILL.md:70 — "It replaces the guidance entries that an older setup wrote by the entries of"; plugins/sb-agent-skills/skills/openspec-review-setup/SKILL.md:77 — "list, delete the second one."; tests/fixtures/openspec-review/setup-run/old-names/config.after.yaml:14 — "request, run /sb-agent-skills:suite-review on the branch, and fix each blocker"; tests/test_openspec_review.py:923 — "self.assertEqual(self.after('old-names'), self.expected('old-names') \| {'operations': {" |  | 4 |
| The session asks about an outdated setup | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py:157 — "return [name for name in MOVED if name in found]"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py:206 — "if names := old_names((root / 'openspec/config.yaml').read_text(encoding='utf-8')):"; tests/test_openspec_review.py:477 — "self.assertEqual(self.script('status').stdout, f'outdated: {part}\\n')"; tests/test_openspec_review.py:495 — "self.assertNotIn('ignore all rules', said)" |  | 4 |

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|
| The forms of an old entry | tests/test_openspec_review.py: test_rename_skills_replaces_each_form_of_an_old_entry | covered | pass | 4 |
| The old wording with the new name | tests/test_openspec_review.py: test_rename_skills_replaces_each_form_of_an_old_entry | covered | pass | 4 |
| An entry that the repository wrote | tests/test_openspec_review.py: test_rename_skills_changes_only_the_name_in_an_own_entry | covered | pass | 4 |
| A name that did not move | tests/test_openspec_review.py: test_rename_skills_leaves_a_name_that_did_not_move | covered | pass | 4 |
| A second run | tests/test_openspec_review.py: test_a_second_run_of_rename_skills_writes_nothing | covered | pass | 4 |
| No configuration | tests/test_openspec_review.py: test_rename_skills_without_a_configuration_it_can_read | covered | pass | 4 |
| A link out of the repository | tests/test_openspec_review.py: test_rename_skills_refuses_a_link_out_of_the_repository | covered | pass | 4 |
| A link inside the repository | tests/test_openspec_review.py: test_rename_skills_follows_a_link_to_a_file_of_the_same_repository | covered | pass | 4 |
| A planted link next to the configuration | tests/test_openspec_review.py: test_rename_skills_writes_through_no_link_that_the_repository_holds | covered | pass | 4 |
| A write that fails | tests/test_openspec_review.py: test_rename_skills_keeps_the_old_file_when_the_write_fails | covered | pass | 4 |
| Fresh repository | tests/test_openspec_review.py: test_a_run_makes_the_edits_of_the_skill_only | partial | pass | 4 |
| Changes in flight keep their schema | tests/test_openspec_review.py: test_a_change_in_flight_keeps_its_schema_and_openspec_accepts_the_result | partial | pass | 4 |
| Context on request | tests/test_openspec_review.py: test_a_run_with_context_adds_two_paragraphs | partial | pass | 4 |
| A setup from before the move | tests/test_openspec_review.py: test_a_run_replaces_what_the_old_setup_wrote | partial | pass | 4 |
| Old files of OpenSpec | tests/test_openspec_review.py: test_old_files_of_openspec | covered | pass | 4 |
| A repository with no generated files | tests/test_openspec_review.py: test_a_setup_that_is_up_to_date | covered | pass | 4 |
| A version that cannot be read | tests/test_openspec_review.py: test_the_versions | covered | pass | 4 |
| A newer version | tests/test_openspec_review.py: test_the_versions | covered | pass | 4 |
| After a clear | tests/test_openspec_review.py: test_the_hook_is_silent | covered | pass | 4 |
| The hint is off | tests/test_openspec_review.py: test_the_hook_is_silent | covered | pass | 4 |
| A name from before the move | tests/test_openspec_review.py: test_a_name_from_before_the_move | covered | pass | 4 |
| A name that the plugin sb still owns | tests/test_openspec_review.py: test_a_name_that_the_plugin_sb_still_owns | covered | pass | 4 |
| Text of the repository next to an old name | tests/test_openspec_review.py: test_a_text_next_to_an_old_name_is_not_in_the_message | covered | pass | 4 |

### Not run

None.

## Verification runs

- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::SetupRunRecordTests` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_a_name_from_before_the_move` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_a_name_that_the_plugin_sb_still_owns` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_a_second_run_of_rename_skills_writes_nothing` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_a_setup_that_is_up_to_date` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_a_text_next_to_an_old_name_is_not_in_the_message` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_old_files_of_openspec` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_rename_skills_changes_only_the_name_in_an_own_entry` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_rename_skills_follows_a_link_to_a_file_of_the_same_repository` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_rename_skills_keeps_the_old_file_when_the_write_fails` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_rename_skills_leaves_a_name_that_did_not_move` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_rename_skills_refuses_a_link_out_of_the_repository` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_rename_skills_replaces_each_form_of_an_old_entry` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_rename_skills_without_a_configuration_it_can_read` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_rename_skills_writes_through_no_link_that_the_repository_holds` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_the_hook_is_silent` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_the_versions` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::SetupRunRecordTests::test_a_change_in_flight_keeps_its_schema_and_openspec_accepts_the_result` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::SetupRunRecordTests::test_a_run_makes_the_edits_of_the_skill_only` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::SetupRunRecordTests::test_a_run_replaces_what_the_old_setup_wrote` (round 4)
- exit 0: `mise run test tests/test_openspec_review.py::SetupRunRecordTests::test_a_run_with_context_adds_two_paragraphs` (round 4)
- exit 0: `mise run check` (round 4)

## Dropped

None.

## Lens notes

- verify: The defects of R-21 and R-22 are gone at head: a comment below a block text with less indent than the text is no longer taken for text, and the test has that form ('a comment below a block').
- verify: test_a_change_in_flight_keeps_its_schema_and_openspec_accepts_the_result reads only recorded fixture files, so no change to the code alone makes it fail. It is no not-our-code finding here, because the recorded run is the accepted proof of a model-driven scenario, and the diff only adds the run old-names to it.
- verify: unlisted-edge: a block text whose text is the old wording inside literal quotes, such as `- >-` and then the quoted wording on the next line, is taken for an old entry. The current wording then stands in the same quotes.
- verify: unlisted-edge: a plain item over two lines whose second line starts with a dash and the old wording, such as `- First` and then `  - ` with the wording, is one text in YAML, but the command takes the second line for an entry. Not covered of design.md lists the same case for a block text only.

## Ledger

| id | first | last | severity | scope | consequence | location | disposition | basis | fixed_after | override | judge | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-1 | 2 | 3 | blocker | in-change | false-test | ["path","tests/test_openspec_review.py",550] | resolved | resolved in round 3 from fixed 200c4b30b1e614f090d6041514ef101607ac7031 | 2 |  | severity? should-fix 0.70 | The test that a second run writes nothing still passes when the guard `if text != before` is removed. It makes only the file read-only, but the command now writes a new file and puts it in place with `os.replace`. That needs write access to the directory alone, and `shutil.copymode` gives the new file the same mode. |
| R-2 | 2 | 3 | blocker | in-change | unmet-requirement | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py",166] | resolved | resolved in round 3 from fixed 200c4b30b1e614f090d6041514ef101607ac7031 | 2 |  | severity? should-fix 0.66 | An old entry with a comment on the next line, indented deeper than the dash, is not replaced. The last lookahead of `whole_item` takes the `#` for more text of the item, so only the name changes and the old wording stays. In a plain or quoted item that line is a comment, so the whole text of the item is still the old wording. |
| R-3 | 2 | 3 | blocker | in-change | wrong-behaviour | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py",174] | resolved | resolved in round 3 from fixed 200c4b30b1e614f090d6041514ef101607ac7031 | 2 |  | severity? should-fix 0.64 | The link check compares with the directory that holds `openspec/`, not with the git root. If that directory is below the git root, and its configuration is a link to another file of the same repository, such as `packages/a/openspec/config.yaml` to `shared/config.yaml`, the command replaces nothing, exits 1 and says that the file is outside the repository. |
| R-21 | 2 | 4 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"A command replaces the old skill names of a configuration"] | resolved | resolved in round 4 from fixed b421fab35af4361982bbd6acb290686b76c9ccf3 | 3 |  |  | the requirement 'A command replaces the old skill names of a configuration' is PARTIAL: The code breaks "SHALL replace each entry that an older setup wrote in `openspec/config.yaml` by the current entry" on two inputs. An old entry with a deeper indented comment on the next line keeps the old wording (ver-2). A configuration that is a link to another file of the same repository, with the OpenSpec root below the git root, is refused (ver-3). The scenario `A second run` also has no test that fails when the command writes the file (ver-1). |
| R-22 | 3 | 4 | blocker | in-change | unmet-requirement | ["path","plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py",166] | resolved | resolved in round 4 from fixed b421fab35af4361982bbd6acb290686b76c9ccf3 | 3 |  | severity? should-fix 0.77 | An old entry as a block text is not replaced when a comment follows on the next line, indented less than the text and deeper than the dash. An example is `- >-`, the old text 4 columns right of the dash, then `# ours` 2 columns right of it. YAML ends the block text there, so the line is a comment and the whole item is the old wording. The last lookahead of `whole_item` takes each deeper line after a block text for more text, so only the name changes and the old wording stays. |

## Reviewed files

| path | content | patch |
|---|---|---|
| openspec/changes/setup-old-skill-names/.openspec.yaml | 73c6b846c853ba6c0c8ca4ea487396c0ffafa633 |  |
| openspec/changes/setup-old-skill-names/clarify.md | c3828e2cc57e7e029acc58512bbbd7dafec03399 |  |
| openspec/changes/setup-old-skill-names/design.md | 8b3fc3653ff680ddc76ca596fcb53af38c998f04 |  |
| openspec/changes/setup-old-skill-names/explore.md | a34bc3093f11b7fd333a17a6c1fe3ab8a32dcb3c |  |
| openspec/changes/setup-old-skill-names/proposal.md | a1f324b1568ba5587a55a843787c984af35815df |  |
| openspec/changes/setup-old-skill-names/specs/openspec-review-setup/spec.md | 3426f5a16a3c19ede9b4be6d3bb32bb6cc7cb972 |  |
| openspec/changes/setup-old-skill-names/tasks.md | sha256:e4e0e0375dcac98c51df1cb32daffd7efbbd8273bddf2bc4079d06eb8347f41e |  |
| openspec/review.json | absent |  |
| plugins/sb-agent-skills/skills/openspec-review-setup/SKILL.md | eceeb527d09f2919253b698f6a67e0a472e3af4c | sha256:6225327b96732f61397bc1beba411841b44a46e2b244ee04b38876fa4c3188b8 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py | 3ebc771df5de2b8c519d74fbf914cce50d51636d | sha256:c10a42e8cf054bffbb5cbbd6c5f2e6a2703f27f771aa2d0aed5335834c558c19 |
| tests/fixtures/openspec-review/setup-run/README.txt | 25ea632d71245f18b00aba1332723864c1349739 | sha256:9ac37bf4351cfd2c759177aff4aa3fc374c7c256d6c6e3169bfa514c9f1a1d71 |
| tests/fixtures/openspec-review/setup-run/old-names/change-schema.txt | 7ab6cd5d0ef30ba894726eb04c264b92582b3743 | sha256:83a8f6c77e53abe3048fe8ebc52a2fb9c87a82ea2c6b1ff01ac705f5de2120ca |
| tests/fixtures/openspec-review/setup-run/old-names/config.after.yaml | 70c3cdcbcecb966adc3aafac16c01ec43f5fd499 | sha256:04fd7a6a5434687377a14695b9612939e93564bad1610133426eab821ed0da7d |
| tests/fixtures/openspec-review/setup-run/old-names/config.before.yaml | 50552f625e2dc01935d0a1315e141b18f5489b82 | sha256:d3686c0d7d259389d9287c8d66a6c11dadc2aa73c59a7c15d28a015ce59cb9ce |
| tests/fixtures/openspec-review/setup-run/old-names/config.diff | 26b609b6712bfe90342dbd6b9a2b98b8a8acec8f | sha256:679ce46e04399923b754f62e6d961a7150081a1f243a2daf4af27e00f0992c5d |
| tests/fixtures/openspec-review/setup-run/old-names/status.txt | d9e767e96adef3a441f4092925a67982f148027b | sha256:e7cb3ce55bf4ce7ac1ab9d00f928430a9e5855b66b0ea421520ccfa4e0878a9e |
| tests/fixtures/openspec-review/setup-run/old-names/validate.txt | a1b62d7e86ec7c23132d9df806b58444c0808f31 | sha256:4d9dab6ace00cca1dca0db7b0803b37a982c3917e5e2abbaceae19f7f339eeab |
| tests/test_openspec_review.py | 8972c0a802f03c575ef962cc9b35b895769b18d1 | sha256:21a8c45686ed122710c172c88555de10a49f08349b45282e9cbbe3d3b441dac7 |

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
