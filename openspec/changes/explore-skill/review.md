---
verdict: changes-requested
phase: implementation
reviewed_at: 2026-12-17T20:21:20+00:00
head: e2f3326cd45acd9acf7dbaa16c28dd2f310aceb6
round: 3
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
| R-15 | verify | blocker | in-change | The 'no root' case of test_hint_prints_nothing_otherwise builds a git repository at tmp/repo but runs the hook in tmp itself, outside any git repository. The hook therefore stays silent because of the git check, whatever find_root does. The case never runs the WHEN of 'No OpenSpec root': a git repository with no openspec/config.yaml up to its root. | tests/test_openspec_review.py:299 — "'no root': (None, '', {})," | Run the 'no root' case with the sub path 'repo', and write an openspec/config.yaml with `schema: spec-driven` into self.tmp, above the git root. Then only the stop of find_root at the git root keeps the hook silent. |  | severity? should-fix 0.72 | false-test |
| R-19 | verify | blocker | in-change | the requirement 'A malformed output goes back one time' is PARTIAL: The code holds: a corrected output writes <run>.json and passed() reads it. But the scenario A corrected output says that a later step accepts the output, and no test runs a later step on an output that failed once. test_a_corrected_output asserts only exit 0 and the printed path. Add a step, such as brief rebuttal after an opening that passed on its second check, and assert exit 0. | review > requirement — "A malformed output goes back one time" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |
| R-20 | verify | blocker | in-change | the requirement 'A debate starts from a fixed motion' is PARTIAL: The code holds for each scenario. The scenario A new motion after a brief says that the command deletes the brief and the message of side A, and that check-output asks for a new brief. test_a_new_motion_ends_the_runs_of_the_old_one writes the message again itself and asserts only exit 2. A clear() that removed only run.json would pass it and leave the brief of the old motion. Assert that opening-A.brief.md and opening-A.message.txt are gone after the new motion, before the check, and that stderr names the brief. | review > requirement — "A debate starts from a fixed motion" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |
| R-21 | verify | blocker | in-change | the requirement 'A repository adopts the schema with one skill run' is PARTIAL: The skill text states each edit of the SHALL sentence. But the scenarios are model-driven, and no recorded run of the current text exists. 'Fresh repository' has no record at all. The one record (2026-11-08) predates the lifecycle block and the Explore line, and its test asserts the old form (ver-2). Record a run of the current skill text with and without --with-context. | review > requirement — "A repository adopts the schema with one skill run" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |
| R-22 | verify | blocker | in-change | the requirement 'The session line offers the step once per session' is PARTIAL: The code holds for each scenario. The scenario 'No OpenSpec root' has no test that fails without its behavior: the only case runs outside any git repository, so the git check gives the same silence (ver-1). | review > requirement — "The session line offers the step once per session" | change the code or the test so that the requirement is met, or change the delta spec |  |  | unmet-requirement |
| R-16 | verify | should-fix | in-change | D11 says that each debater gets the path of the opening of the other side for its rebuttal. The code embeds the checked opening as JSON in the rebuttal brief instead, and design.md records no deviation. | design.md > D11: Messages go to an agent that already did the work — "The rebuttal. Each debater gets the path of the opening of the other side and the form of a rebuttal." | Change the rebuttal bullet of D11 to say that the brief holds the checked opening of the other side as data, which is what explore_agents.py and the skill text do. |  |  | drift |
| R-17 | verify | should-fix | in-change | SetupRunRecordTests checks a run of the setup skill that was recorded on 2026-11-08, before this change. It asserts the old form of the requirement: no key other than `operations` is added, and context has 3 paragraphs. A run of the current skill text adds the `lifecycle` key and the Explore paragraph, so a new record of a correct run fails this test. | tests/test_openspec_review.py:743 — "self.assertEqual(set(after) - set(before), {'operations'})" | Record a new run of the current skill text, with and without --with-context, in tests/fixtures/openspec-review/setup-run. Change lines 738 and 743 to assert the `lifecycle` block with both actions and the Explore line of context. |  |  | false-test |
| R-18 | verify | should-fix | in-change | covered row 'A JSON object with no fence' has no verification run | review > not-run — "A JSON object with no fence" | run the covering test and record it in verification-runs.txt |  |  | unmet-requirement |

## Repeats

None.

## Accepted

None.

## Rounds

| round | phase | kind | head | digest | specs | verdict | new | repeats | regressions | resolved | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | plan | pass | 0f22fcc6f21f8b32714ad9de858cbc93ef398968 | fd547919b471b7d03df12e7bdf5f99f39919f3c6e5db009222a59d7d5728a92b | ea6e375bfbb8 | changes-requested | 14 | 0 | 0 | 0 |  |
| 2 | plan | check | 853ef3b03c22c5bf4710b6ae7caf9017feade803 | 1e154344e95a183a2b3b5db2451578cfeb0e904455788620653cea96fa4bd4b1 | e5c1190729e7 | approve | 0 | 0 | 0 | 0 |  |
| 3 | implementation | pass | e2f3326cd45acd9acf7dbaa16c28dd2f310aceb6 | 88e812b1507d2bfc576ccd3f023fccea653d1363f1fa061276ec2482a7a7db57 | ba1059f45ed6 | changes-requested | 8 | 0 | 0 | 14 |  |

## Judge

judge: 6 questions, 0.000 USD

## Requirements

| requirement | grade | evidence | reason | round |
|---|---|---|---|---|
| A script writes the brief of each agent | MET | plugins/sb-agent-skills/skills/explore/scripts/explore_agents.py:98 — "def motion_brief(role: str, motion: dict, root: Path, read: list[str]) -> str:"; tests/test_explore_agents.py:305 — "def test_the_brief_of_one_side_does_not_hold_the_other_opening(self):"; tests/test_explore_agents.py:156 — "for change, word in (({'question': ''}, 'question')," |  | 3 |
| Each output shows that the agent understood the task | MET | plugins/sb-agent-skills/skills/explore/scripts/explore_agents.py:373 — "found += [f'restated.constraints does not name {ident}' for ident in constraints if ident not in restated['constraints']"; plugins/sb-agent-skills/skills/explore/scripts/explore_agents.py:339 — "found = [value for value in gate.balanced_objects(message) if 'restated' in value]"; tests/test_explore_agents.py:222 — "def test_the_restated_task(self):" |  | 3 |
| A malformed output goes back one time | PARTIAL | plugins/sb-agent-skills/skills/explore/scripts/explore_agents.py:502 — "print('dropped' if state['failed'] else 'send back')"; tests/test_explore_agents.py:261 — "def test_a_corrected_output(self):" | The code holds: a corrected output writes <run>.json and passed() reads it. But the scenario A corrected output says that a later step accepts the output, and no test runs a later step on an output that failed once. test_a_corrected_output asserts only exit 0 and the printed path. Add a step, such as brief rebuttal after an opening that passed on its second check, and assert exit 0. | 3 |
| A debate starts from a fixed motion | PARTIAL | plugins/sb-agent-skills/skills/explore/scripts/explore_agents.py:183 — "Run(directory, f'opening-{side}').clear()  # its brief holds the old motion"; tests/test_explore_agents.py:172 — "def test_a_new_motion_ends_the_runs_of_the_old_one(self):"; tests/test_explore_agents.py:136 — "def test_wrong_weights(self):" | The code holds for each scenario. The scenario A new motion after a brief says that the command deletes the brief and the message of side A, and that check-output asks for a new brief. test_a_new_motion_ends_the_runs_of_the_old_one writes the message again itself and asserts only exit 2. A clear() that removed only run.json would pass it and leave the brief of the old motion. Assert that opening-A.brief.md and opening-A.message.txt are gone after the new motion, before the check, and that stderr names the brief. | 3 |
| An opening states its claims and its weak point | MET | plugins/sb-agent-skills/skills/explore/scripts/explore_agents.py:380 — "found = [] if 1 <= len(claims) <= 5 else [f'there are {len(claims)} claims, and there must be one to five']"; tests/test_explore_agents.py:282 — "def test_the_number_of_claims(self):"; tests/test_explore_agents.py:305 — "def test_the_brief_of_one_side_does_not_hold_the_other_opening(self):" |  | 3 |
| A rebuttal answers each opposing claim | MET | plugins/sb-agent-skills/skills/explore/scripts/explore_agents.py:390 — "found = [f'there is no answer to {ident}' for ident in run['claims'] if ident not in ids]"; tests/test_explore_agents.py:346 — "one, two = answer('B-1'), answer('B-2')" |  | 3 |
| The session decides each disputed claim by evidence | MET | plugins/sb-agent-skills/skills/explore/scripts/explore_agents.py:225 — "problems = [f'{ident} is disputed and has no mark' for ident, mark in found.items() if mark is None and ident not in ids"; tests/test_explore_agents.py:359 — "def test_a_disputed_claim_needs_one_mark(self):" |  | 3 |
| The arbiter does not learn the recommended side | MET | plugins/sb-agent-skills/skills/explore/scripts/explore_agents.py:99 — """"A brief of a debate. It never says which side the session recommends.""""; plugins/sb-agent-skills/skills/explore/scripts/explore_agents.py:317 — "print('the session recommended ' + (side if side in SIDES else 'no side'))"; tests/test_explore_agents.py:376 — "def test_the_brief_does_not_say_which_side_the_session_recommends(self):"; tests/test_explore_agents.py:504 — "'strongest claim of A: A-2 claim A-2', 'the session recommended A'])" |  | 3 |
| A score cites the claims that support it | MET | plugins/sb-agent-skills/skills/explore/scripts/explore_agents.py:426 — "elif marks.get(claim) == 'struck':"; plugins/sb-agent-skills/skills/explore/scripts/explore_agents.py:415 — "elif low < high and not any(marks.get(claim) == 'unresolved' for claim in cited):"; tests/test_explore_agents.py:383 — "def test_a_sheet_with_a_wrong_score(self):" |  | 3 |
| The script computes the ruling | MET | plugins/sb-agent-skills/skills/explore/scripts/explore_agents.py:283 — "winner = next((side for side, other in pairs if totals[side][0] - totals[other][1] >= margin), None)"; tests/test_explore_agents.py:477 — "CASES = (((400, 400), (340, 340), '0.25', 'A'), ((375, 375), (350, 350), '0.25', 'A'),"; tests/test_explore_agents.py:513 — "def test_a_margin_that_a_float_does_not_hold(self):" |  | 3 |
| The judge orders the claims to recheck | MET | plugins/sb-agent-skills/skills/explore/scripts/explore_agents.py:265 — "for claim in sorted(rows, key=lambda claim: found.get(claim['id'], 2)):"; plugins/sb-agent-skills/skills/explore/scripts/explore_agents.py:248 — "if suite.secret_free(suite.secret_free(lines), LOGIN) != lines:"; tests/test_explore_agents.py:433 — "def test_the_weakest_claim_comes_first(self):"; tests/test_explore_agents.py:437 — "def test_each_disputed_claim_is_there_with_no_answer(self):" |  | 3 |
| The agents can change nothing | MET | agents/agents.yaml:168 — "tools: [Read]"; plugins/sb-agent-skills/agents/explore-arbiter.md:6 — "omitClaudeMd: true"; tests/test_suite_agents.py:80 — "def test_explore_agents_can_change_nothing(self):" |  | 3 |
| A record lives outside the repository until a change adopts it | MET | plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:476 — "return [suite.repo_id(origin.stdout), local] if origin.returncode == 0 else [local]"; plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:488 — "if not NAME.fullmatch(name):"; plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:534 — "raise Refused(f'{name} has a record: {path}') from None"; tests/test_explore_record.py:476 — "def test_a_new_record(self):"; tests/test_explore_record.py:491 — "def test_each_command_refuses_a_name_that_is_not_kebab_case(self):"; tests/test_explore_record.py:530 — "def test_two_worktrees_of_a_repository_share_a_record(self):"; tests/test_explore_record.py:542 — "def test_a_repository_that_gets_an_origin_keeps_its_records(self):" |  | 3 |
| A later session finds the open records | MET | plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:548 — "status, count = 'unreadable', 0"; plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:550 — "print(f'{path.parent.name} {status} {count} {path}')"; tests/test_explore_record.py:576 — "self.assertEqual(out.splitlines(), [f'a-open open 2 {paths[0]}', f'b-ended not-building 0 {paths[1]}',"; tests/test_explore_record.py:540 — "self.assertIn(path.strip(), out)" |  | 3 |
| The check names each defect of a record | MET | plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:558 — "return 1 if found else 0"; plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:503 — "raise Refused(f'{path} cannot be read: {error}') from None"; plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:461 — "if ready:"; tests/test_explore_record.py:595 — "self.assertEqual((code, out), (1, 'sections explore.md ## Risks a full record has this heading\\n'))"; tests/test_explore_record.py:606 — "self.assertEqual((code, out), (2, ''))"; tests/test_explore_record.py:215 — "self.one(text, 'table', 'C3', column, ready=False)" |  | 3 |
| The mode of a record decides its sections | MET | plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:448 — "if record.mode not in MODES:"; plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:256 — "if (title != 'Triggers' if record.mode == 'full' else title in (*SHORT_SECTIONS, *attacked))]"; plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:161 — "self.text = COMMENT.sub('', text)"; tests/test_explore_record.py:157 — "for mode in ('mode: light', 'mode: Full', 'mode:', 'other: full'):"; tests/test_explore_record.py:170 — "for body in ('## Assumptions\\n', '## Assumptions\\n\\n<!-- A1, A2 -->\\n', '## Assumptions\\n\\n<!-- A1 \| x', table):"; tests/test_explore_record.py:149 — "self.assertEqual(self.found(SHORT), [])" |  | 3 |
| The triggers of a short record add its sections | MET | plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:308 — "found = [Defect('triggers', name, 'no row of ## Triggers has this name') for name in TRIGGERS if name not in names]"; plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:321 — "found.append(Defect('triggers', name, f'the answer is yes, so the record needs the heading ## {title}'))"; plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:328 — "if row[column] == 'yes' and 'no' in answers.get(name, ()):"; tests/test_explore_record.py:252 — "self.one(text, 'triggers', name, heading, ready=False)"; tests/test_explore_record.py:260 — "self.one(self.changed(SHORT, row, row * 2), 'triggers', 'stores', 'two rows', ready=False)"; tests/test_explore_record.py:271 — "self.one(text, 'triggers', 'adds')"; tests/test_explore_record.py:276 — "self.one(self.changed(SHORT, '\| agent \| no \| no \| no \|', f'\| agent \| {cells} \|'), 'triggers', 'C2', column, name," |  | 3 |
| The operator sees each choice that matters | MET | plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:367 — "for row in choices if row['decided'] == 'agent' and 'yes' in (row['hard'], row['notice']) and row['shown'] != 'yes']"; plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:113 — "(('decided', ('operator', 'agent')), ('hard', YES_NO), ('notice', YES_NO), ('shown', YES_NO)),"; tests/test_explore_record.py:289 — "'unshown', 'C2')"; tests/test_explore_record.py:291 — "self.assertEqual([defect.location for defect in er.choice_defects(record)], ['C1'])" |  | 3 |
| The options of a hard choice do not share an open assumption | MET | plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:383 — "found.append(Defect('options', choice, f'the choice is hard to undo and has {len(needs)} options, and it needs two'))"; plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:386 — "for name in sorted(set.intersection(*needs) & set(status)) if status[name] not in ('tested', 'accepted')]"; tests/test_explore_record.py:322 — "self.assertIn(f'shared-premise explore.md C1 each option depends on A1, which is {status}', lines)"; tests/test_explore_record.py:301 — "self.ready_only(READY.replace(OPTIONS, '## Options\\n\\nNone.\\n'), 'options', 'C1', 'has 0 options')"; tests/test_explore_record.py:304 — "def test_an_option_that_does_not_say_what_it_depends_on(self):" |  | 3 |
| Each assumption has an outcome and is kept for later changes | MET | plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:398 — "elif row['status'] == 'tested' and blank(row['evidence']):"; plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:400 — "elif row['status'] == 'accepted' and row['id'] in needed and blank(NO_MEMORY.sub('', row['memory'], count=1)):"; tests/test_explore_record.py:336 — "self.ready_only(self.changed(READY, '\| 3f7bwtegdq \|', f'\| {cell} \|'), 'memory', 'A1')"; tests/test_explore_record.py:337 — "self.assertEqual(self.found(self.changed(READY, '\| 3f7bwtegdq \|', '\| none: engram was not available \|')), [])"; tests/test_explore_record.py:330 — "self.ready_only(self.changed(READY, '\| tested \| `count` printed 180 \|', '\| tested \| \|'), 'assumption', 'A2', 'evidence')" |  | 3 |
| Each stored name has an answer for five events | MET | plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:408 — "found = [Defect('stored-name', row['id'], f'there is no answer for {event}')"; tests/test_explore_record.py:351 — "f'\| N1 \| A shelf \| {" \| ".join(cells)} \|'), 'stored-name', 'N1', event)"; tests/test_explore_record.py:67 — "\| N1 \| A shelf \| the id stays \| the id stays \| a copy gets a new id \| not supported: two shelves never become one \| a ne" |  | 3 |
| The record shows the search for existing solutions | MET | plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:415 — "if verdict != 'not-searched' and blank(row['queries']):"; plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:417 — "if verdict in ('adopt', 'wrap', 'borrow') and not SOURCE.search(row['sources']):"; plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:419 — "if verdict in ('build', 'not-searched') and blank(row['reason']):"; tests/test_explore_record.py:364 — "self.ready_only(self.changed(READY, borrow, new), 'prior-art', 'P1', word)"; tests/test_explore_record.py:365 — "self.assertEqual(self.found(self.changed(READY, borrow, '\| not-searched \| \| \| no search tool in this session \|')), [])" |  | 3 |
| Each risk and each objection has an answer | MET | plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:422 — "found += [Defect('risk', row['id'], f'the risk has no {column}') for column in ('outcome', 'evidence') if blank(row[colu"; plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:428 — "if not against or against - known:"; plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:432 — "if hard & against and row['shown'] != 'yes':"; tests/test_explore_record.py:386 — "for against in ('C9', 'c1', 'Choice 1', 'the storage format', 'C1, C9'):"; tests/test_explore_record.py:382 — "'objection', 'O1', 'shown')"; tests/test_explore_record.py:369 — "self.ready_only(self.changed(READY, row, '\| \| `kill -9` in a write left a whole log \|'), 'risk', 'R1', 'outcome')" |  | 3 |
| The record says whether recall ran | MET | plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:440 — "if recall == 'done' or (reason and not blank(reason[1])):"; plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:462 — "found += choice_defects(record) + assumption_defects(record) + row_defects(record) + recall_defects(record)"; tests/test_explore_record.py:396 — "self.ready_only(self.changed(READY, 'recall: done', f'recall: {value}'), 'recall')"; tests/test_explore_record.py:398 — "self.assertEqual(self.found(self.changed(READY, 'recall: done', 'recall: unavailable (auth)')), [])" |  | 3 |
| The session attacks its own record | MET | plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:338 — "found = [Defect('attack', name, 'no row of ## Attack has this name') for name in CHECKS if name not in names]"; plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:352 — "return found + [Defect('attack', name, 'no row of ## Attack names this objection') for name in objections if name not in"; plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:254 — "attacked = ATTACK_SECTIONS if any(row['answer'] == 'yes' for row in record.rows('Triggers')) else ()"; tests/test_explore_record.py:417 — "self.one(text, 'attack', 'old-data')"; tests/test_explore_record.py:421 — "self.one(self.changed(READY, '\| cells \| C2, C3 \| O2 \|', '\| cells \| C2, C3 \| none \|'), 'attack', 'O2')"; tests/test_explore_record.py:435 — "self.one(self.changed(short, body, ''), 'sections', heading, ready=False)" |  | 3 |
| A change adopts a ready record | MET | plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:599 — "if status in ('not-building', 'adopted'):"; plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:602 — "if check(path, ready=True):"; plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:567 — "found = CREDENTIAL.search(line) or LOGIN.search(line) or secret_quote().search(LINK_PATH.sub('', line))"; tests/test_explore_record.py:630 — "self.assertEqual(((root / 'explore.md').read_text(), path.read_text()), (adopted, adopted))"; tests/test_explore_record.py:634 — "self.refused(READY.replace('\| tested \| `count` printed 180 \|', '\| open \| \|'), 1, 'assumption explore.md A2')"; tests/test_explore_record.py:687 — "self.assertEqual(self.files(), before)" |  | 3 |
| A skipped exploration names its reason | MET | plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:619 — "reason = ' '.join(reason.splitlines()).strip()"; plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:624 — "write_new(target, f'---\\nname: {name}\\nmode: skipped\\nstatus: adopted\\n---\\n# Exploration: {name}\\n\\n## Reason\\n\\n- {rea"; tests/test_explore_record.py:730 — "self.assertEqual((record.mode, record.reason()), ('skipped', wanted))"; tests/test_explore_record.py:737 — "self.assertEqual(code, 2)"; tests/test_explore_record.py:742 — "self.assertEqual(code, 1)" |  | 3 |
| The skill states the review lifecycle | MET | plugins/sb-agent-skills/skills/openspec-review/SKILL.md:22 — "A change goes through twelve stages, in this order:"; plugins/sb-agent-skills/skills/openspec-review/SKILL.md:24 — "1. The exploration: before the proposal, `/sb-agent-skills:explore` writes a"; plugins/sb-agent-skills/skills/openspec-review/SKILL.md:28 — "2. The clarify step: before the specs, the author records the ask as `goal`"; plugins/sb-agent-skills/skills/openspec-review/SKILL.md:50 — "12. The archive gate, or the escalation: after a round with no open"; tests/test_suite_agents.py:370 — "places = [section.find(f'{n}. {stage}:') for n, stage in enumerate(self.LIFECYCLE, 1)]"; tests/test_suite_agents.py:372 — "self.assertEqual(places, sorted(places))" |  | 3 |
| A repository adopts the schema with one skill run | PARTIAL | plugins/sb-agent-skills/skills/openspec-review-setup/SKILL.md:74 — "4. Add the two lifecycle actions. If the file has no `lifecycle:`, add this"; plugins/sb-agent-skills/skills/openspec-review-setup/SKILL.md:96 — "`Explore: in Claude Code, /sb-agent-skills:explore runs an exploration and keeps its record.`"; tests/fixtures/openspec-review/setup-run/README.txt:1 — "Recorded 2026-11-08 from a run of /sb-agent-skills:openspec-review-setup --with-context in a fixture repository" | The skill text states each edit of the SHALL sentence. But the scenarios are model-driven, and no recorded run of the current text exists. 'Fresh repository' has no record at all. The one record (2026-11-08) predates the lifecycle block and the Explore line, and its test asserts the old form (ver-2). Record a run of the current skill text with and without --with-context. | 3 |
| The session line offers the step once per session | PARTIAL | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py:197 — "root = find_root(Path(cwd))"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py:215 — "except Exception:  # the hook must never fail a session start"; tests/test_openspec_review.py:385 — "def test_a_setup_that_is_up_to_date(self):"; tests/test_openspec_review.py:299 — "'no root': (None, '', {})," | The code holds for each scenario. The scenario 'No OpenSpec root' has no test that fails without its behavior: the only case runs outside any git repository, so the git check gives the same silence (ver-1). | 3 |
| The session asks about an outdated setup | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py:128 — "def outdated(root: Path, home: Path) -> list[str]:"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py:174 — "if event.get('source') != 'startup' or root is None or not any((p / '.git').exists() for p in (root, *root.parents)):"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py:188 — "Before any other work, ask the operator with the AskUserQuestion tool whether to update the setup."; tests/test_openspec_review.py:420 — "for version, old in (('2.0.0', True), ('2.2.9', True), ('2.3.0', False), ('2.3.0-beta.1', False), ('2.10.0', False),"; tests/test_openspec_review.py:394 — "for part in ('AskUserQuestion', '/sb-agent-skills:openspec-review-setup', 'decline --session abc123'):"; tests/test_openspec_review.py:466 — "self.assertIsNone(self.hook(source='clear'))"; tests/test_openspec_review.py:397 — "def test_each_outdated_part_is_in_the_line(self):" |  | 3 |
| A no holds for the session | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py:155 — "if not SESSION.fullmatch(session):"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py:144 — "return isinstance(session, str) and bool(SESSION.fullmatch(session)) and (state / 'openspec-setup' / session).is_file()"; plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py:163 — "if path.is_file() and path.stat().st_mtime < time.time() - DECLINE_DAYS * 86400:"; tests/test_openspec_review.py:459 — "self.assertIsNone(self.hook('abc123'))"; tests/test_openspec_review.py:461 — "self.assertIsNotNone(self.hook('def456'))"; tests/test_openspec_review.py:479 — "self.assertEqual(sorted(path.name for path in directory.iterdir()), ['abc123', 'young'])"; tests/test_openspec_review.py:484 — "self.assertEqual(self.script('decline', f'--session={session}').returncode, 2)" |  | 3 |
| The proposal waits for the exploration | MET | plugins/sb-agent-skills/schemas/spec-driven-reviewed/schema.yaml:5 — "  - id: explore"; plugins/sb-agent-skills/schemas/spec-driven-reviewed/schema.yaml:75 — "    requires: [explore]"; tests/test_suite_agents.py:640 — "waiting = [artifact['id'] for artifact in self.fork['artifacts'] if 'explore' in artifact['requires']]"; tests/test_suite_agents.py:642 — "self.assertNotIn('explore', self.fork['apply']['requires'])"; plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:513 — "if (part[3:].split('\\n')[0].strip() in SHORT_SECTIONS if mode == 'short' else not part.startswith('## Triggers'))]"; tests/test_explore_record.py:512 — "for mode, wanted in (('full', [title for title in titles if title != '## Triggers']), ('short', short)):" |  | 3 |
| A plan holds its exploration record | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/spec_check.py:147 — "return [out('explore', 'explore.md', '-', 'the change has no record of an exploration; write it with explore_record.py '"; plugins/sb-agent-skills/skills/openspec-review/scripts/spec_check.py:154 — "if record.mode in ('full', 'short') and record.value('status') in ('open', 'ready', 'not-building'):"; plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:448 — "if record.mode not in MODES:"; plugins/sb-agent-skills/skills/explore/scripts/explore_record.py:452 — "return [Defect('reason', '## Reason', 'a skipped exploration needs a reason')] if no_reason(reason) else []"; tests/test_spec_check.py:109 — "self.assertIn('explore_record.py adopt', line)"; tests/test_spec_check.py:115 — "self.assertTrue(line.startswith('explore explore.md A1 assumption: '), line)"; tests/test_spec_check.py:155 — "for text in ('', '# Exploration\\n', '---\\nname: clean\\n---\\n', '---\\nmode: light\\n---\\n', '---\\nmode:\\n---\\n'):" |  | 3 |
| The spec check is a script, not an agent | MET | plugins/sb-agent-skills/skills/openspec-review/scripts/spec_check.py:375 — "lines = explore_rule(change) + clarify_rule(change)"; plugins/sb-agent-skills/skills/openspec-review/scripts/spec_check.py:391 — "return (1 if lines else 0), lines"; tests/test_spec_check.py:76 — "self.assertEqual((code, lines, err), (0, [], ''))"; tests/test_spec_check.py:176 — "self.assertEqual([line.split(' ', 1)[0] for line in lines], ['validate'])"; tests/test_spec_check.py:108 — "self.assertTrue(line.startswith('explore explore.md - '), line)" |  | 3 |

## Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|
| The brief of an opening | tests/test_explore_agents.py: OpeningTests.test_the_brief_of_one_side_does_not_hold_the_other_opening | covered | pass | 3 |
| A motion with no question | tests/test_explore_agents.py: MotionTests.test_a_motion_with_a_wrong_part | covered | pass | 3 |
| A missing constraint | tests/test_explore_agents.py: OutputTests.test_the_restated_task | covered | pass | 3 |
| A JSON object with no fence | tests/test_explore_agents.py: DebateCase.openings, DebateCase.rebuttals and RulingTests.ruling (unfenced json.dumps for opening, rebuttal and arbiter, each asserted to exit 0) | covered | not-run | 3 |
| The second failure | tests/test_explore_agents.py: RunTests.test_the_second_failure_drops_the_run | covered | pass | 3 |
| A check that runs twice | tests/test_explore_agents.py: RunTests.test_a_second_check_of_one_message_counts_nothing | covered | pass | 3 |
| A corrected output | tests/test_explore_agents.py: RunTests.test_a_corrected_output | partial | pass | 3 |
| Wrong weights | tests/test_explore_agents.py: MotionTests.test_wrong_weights | covered | pass | 3 |
| A weight that is no positive integer | tests/test_explore_agents.py: MotionTests.test_wrong_weights | covered | pass | 3 |
| A margin that decides nothing | tests/test_explore_agents.py: MotionTests.test_the_margin | covered | pass | 3 |
| A new motion after a brief | tests/test_explore_agents.py: MotionTests.test_a_new_motion_ends_the_runs_of_the_old_one | partial | pass | 3 |
| A weight changes after the openings | tests/test_explore_agents.py: MotionTests.test_a_motion_that_changes_after_an_opening | covered | pass | 3 |
| A wrong number of claims | tests/test_explore_agents.py: OpeningTests.test_the_number_of_claims | covered | pass | 3 |
| The other opening exists | tests/test_explore_agents.py: OpeningTests.test_the_brief_of_one_side_does_not_hold_the_other_opening | covered | pass | 3 |
| An answer is missing | tests/test_explore_agents.py: RebuttalTests.test_each_claim_gets_one_answer | covered | pass | 3 |
| A new claim | tests/test_explore_agents.py: RebuttalTests.test_each_claim_gets_one_answer | covered | pass | 3 |
| A disputed claim with no mark | tests/test_explore_agents.py: ArbiterTests.test_a_disputed_claim_needs_one_mark | covered | pass | 3 |
| The session recommends a side | tests/test_explore_agents.py: ArbiterTests.test_the_brief_does_not_say_which_side_the_session_recommends; RulingTests.test_the_printed_ruling | covered | pass | 3 |
| A struck claim | tests/test_explore_agents.py: ArbiterTests.test_a_sheet_with_a_wrong_score | covered | pass | 3 |
| A score that is out of range | tests/test_explore_agents.py: ArbiterTests.test_a_sheet_with_a_wrong_score | covered | pass | 3 |
| A range with no open claim | tests/test_explore_agents.py: ArbiterTests.test_a_sheet_with_a_wrong_score | covered | pass | 3 |
| A clear winner | tests/test_explore_agents.py: RulingTests.test_the_totals_decide | covered | pass | 3 |
| The margin exactly | tests/test_explore_agents.py: RulingTests.test_the_totals_decide | covered | pass | 3 |
| An open claim can decide | tests/test_explore_agents.py: RulingTests.test_the_totals_decide; RulingTests.test_a_ruling_that_an_open_claim_decides | covered | pass | 3 |
| A margin that is no exact binary number | tests/test_explore_agents.py: RulingTests.test_the_totals_decide; RulingTests.test_a_margin_that_a_float_does_not_hold | covered | pass | 3 |
| A range that changes nothing | tests/test_explore_agents.py: RulingTests.test_the_totals_decide | covered | pass | 3 |
| A weak quote | tests/test_explore_agents.py: ClaimTests.test_the_weakest_claim_comes_first | covered | pass | 3 |
| No judge | tests/test_explore_agents.py: ClaimTests.test_each_disputed_claim_is_there_with_no_answer | covered | pass | 3 |
| The judge fails | tests/test_explore_agents.py: ClaimTests.test_each_disputed_claim_is_there_with_no_answer; ClaimTests.test_a_judge_that_failed_gets_no_other_question | covered | pass | 3 |
| A quote with a login | tests/test_explore_agents.py: ClaimTests.test_the_judge_gets_no_claim_that_looks_like_a_secret | covered | pass | 3 |
| An answer that does not parse | tests/test_explore_agents.py: ClaimTests.test_each_disputed_claim_is_there_with_no_answer | covered | pass | 3 |
| The rendered agents | tests/test_suite_agents.py: SuiteAgentTemplateTests.test_explore_agents_can_change_nothing | covered | pass | 3 |
| A new record | tests/test_explore_record.py: PlaceTests.test_a_new_record | covered | pass | 3 |
| The name exists | tests/test_explore_record.py: PlaceTests.test_a_name_that_has_a_record | covered | pass | 3 |
| A name that leaves the directory | tests/test_explore_record.py: PlaceTests.test_each_command_refuses_a_name_that_is_not_kebab_case | covered | pass | 3 |
| A repository with no origin | tests/test_explore_record.py: PlaceTests.test_two_worktrees_of_a_repository_share_a_record | covered | pass | 3 |
| A repository that gets an origin later | tests/test_explore_record.py: PlaceTests.test_a_repository_that_gets_an_origin_keeps_its_records | covered | pass | 3 |
| A record from another worktree | tests/test_explore_record.py: PlaceTests.test_two_worktrees_of_a_repository_share_a_record | covered | pass | 3 |
| A record that cannot be read | tests/test_explore_record.py: ListTests.test_each_record_that_no_change_adopted | covered | pass | 3 |
| An exploration that ended without a change | tests/test_explore_record.py: ListTests.test_each_record_that_no_change_adopted | covered | pass | 3 |
| An open record | tests/test_explore_record.py: ReadyTests.test_an_assumption_with_no_outcome | covered | pass | 3 |
| A missing section | tests/test_explore_record.py: CheckTests.test_the_exit_status | covered | pass | 3 |
| A broken table | tests/test_explore_record.py: TableTests.test_a_row_with_too_few_cells | covered | pass | 3 |
| A cell that is not yes or no | tests/test_explore_record.py: TableTests.test_a_cell_that_is_not_yes_or_no | covered | pass | 3 |
| No frontmatter | tests/test_explore_record.py: CheckTests.test_a_file_that_cannot_be_read | covered | pass | 3 |
| A short record | tests/test_explore_record.py: StructureTests.test_the_records_of_the_tests_have_no_defect | covered | pass | 3 |
| An unknown mode | tests/test_explore_record.py: StructureTests.test_an_unknown_mode | covered | pass | 3 |
| An empty section | tests/test_explore_record.py: StructureTests.test_an_empty_section | covered | pass | 3 |
| A change with no risk | tests/test_explore_record.py: StructureTests.test_the_records_of_the_tests_have_no_defect | covered | pass | 3 |
| A change that stores a name | tests/test_explore_record.py: TriggerTests.test_a_yes_needs_its_section | covered | pass | 3 |
| A wrong set of rows | tests/test_explore_record.py: TriggerTests.test_a_missing_a_double_and_an_unknown_row | covered | pass | 3 |
| A no with no reason | tests/test_explore_record.py: TriggerTests.test_a_no_with_no_reason | covered | pass | 3 |
| A choice that contradicts a trigger | tests/test_explore_record.py: TriggerTests.test_a_choice_that_contradicts_a_trigger | covered | pass | 3 |
| A choice that nobody showed | tests/test_explore_record.py: ReadyTests.test_a_choice_that_nobody_showed | covered | pass | 3 |
| A hard choice that nobody showed | tests/test_explore_record.py: ReadyTests.test_a_choice_that_nobody_showed | covered | pass | 3 |
| A small choice of the agent | tests/test_explore_record.py: StructureTests.test_the_records_of_the_tests_have_no_defect | covered | pass | 3 |
| A thing that the change leaves out | tests/test_explore_record.py: ReadyTests.test_a_choice_that_nobody_showed | covered | pass | 3 |
| Each option takes the name as permanent | tests/test_explore_record.py: ReadyTests.test_options_that_share_an_open_assumption | covered | pass | 3 |
| One option breaks the assumption | tests/test_explore_record.py: ReadyTests.test_options_that_share_an_open_assumption | covered | pass | 3 |
| No statement of what an option depends on | tests/test_explore_record.py: ReadyTests.test_an_option_that_does_not_say_what_it_depends_on | covered | pass | 3 |
| Too few options | tests/test_explore_record.py: ReadyTests.test_a_hard_choice_with_too_few_options | covered | pass | 3 |
| An accepted assumption with no record | tests/test_explore_record.py: ReadyTests.test_an_accepted_assumption_of_a_hard_choice_names_its_record | covered | pass | 3 |
| Engram is not available | tests/test_explore_record.py: ReadyTests.test_an_accepted_assumption_of_a_hard_choice_names_its_record | covered | pass | 3 |
| A tested assumption with no evidence | tests/test_explore_record.py: ReadyTests.test_an_assumption_with_no_outcome | covered | pass | 3 |
| No answer for a rename | tests/test_explore_record.py: ReadyTests.test_a_stored_name_with_no_answer_for_an_event | covered | pass | 3 |
| An event that is not supported | tests/test_explore_record.py: StructureTests.test_the_records_of_the_tests_have_no_defect | covered | pass | 3 |
| A verdict from memory | tests/test_explore_record.py: ReadyTests.test_a_verdict_with_no_proof | covered | pass | 3 |
| Nothing found | tests/test_explore_record.py: ReadyTests.test_a_verdict_with_no_proof | covered | pass | 3 |
| No search tool | tests/test_explore_record.py: ReadyTests.test_a_verdict_with_no_proof | covered | pass | 3 |
| An objection against an unknown row | tests/test_explore_record.py: ReadyTests.test_an_objection_names_a_row | covered | pass | 3 |
| An objection refuted in silence | tests/test_explore_record.py: ReadyTests.test_an_objection_to_a_hard_choice_that_nobody_showed | covered | pass | 3 |
| A known risk with no test | tests/test_explore_record.py: ReadyTests.test_a_risk_with_no_answer | covered | pass | 3 |
| Recall never ran | tests/test_explore_record.py: ReadyTests.test_the_recall | covered | pass | 3 |
| Engram did not answer | tests/test_explore_record.py: ReadyTests.test_the_recall | covered | pass | 3 |
| A check that nobody answered | tests/test_explore_record.py: AttackTests.test_a_check_that_nobody_answered | covered | pass | 3 |
| A wrong set of checks | tests/test_explore_record.py: AttackTests.test_a_missing_a_double_and_an_unknown_check | covered | pass | 3 |
| An objection that does not exist | tests/test_explore_record.py: AttackTests.test_the_objections_of_the_checks | covered | pass | 3 |
| An objection that no check names | tests/test_explore_record.py: AttackTests.test_the_objections_of_the_checks | covered | pass | 3 |
| A short record with a yes | tests/test_explore_record.py: AttackTests.test_a_short_record_with_a_yes_needs_both_sections | covered | pass | 3 |
| An attack that finds nothing | tests/test_explore_record.py: AttackTests.test_an_attack_that_found_nothing | covered | pass | 3 |
| A ready record | tests/test_explore_record.py: AdoptTests.test_a_ready_record | covered | pass | 3 |
| A record that is not ready | tests/test_explore_record.py: AdoptTests.test_adopt_writes_only_a_ready_record | covered | pass | 3 |
| An exploration that ended | tests/test_explore_record.py: AdoptTests.test_adopt_writes_only_a_ready_record | covered | pass | 3 |
| A text that looks like a secret | tests/test_explore_record.py: AdoptTests.test_a_text_that_looks_like_a_secret | covered | pass | 3 |
| Words that are no secret | tests/test_explore_record.py: AdoptTests.test_words_and_links_that_are_no_secret | covered | pass | 3 |
| The change has a record | tests/test_explore_record.py: AdoptTests.test_a_change_that_holds_a_record | covered | pass | 3 |
| A small fix | tests/test_explore_record.py: SkipTests.test_a_small_fix | covered | pass | 3 |
| A reason with special characters | tests/test_explore_record.py: SkipTests.test_skip_reason_reads_back | covered | pass | 3 |
| No reason | tests/test_explore_record.py: SkipTests.test_a_reason_that_says_nothing | covered | pass | 3 |
| Lifecycle in the skill | tests/test_suite_agents.py: test_skill_lifecycle_names_the_twelve_stages_in_order | covered | pass | 3 |
| Fresh repository |  | missing | not-run | 3 |
| Changes in flight keep their schema | tests/test_openspec_review.py: OpenspecResolutionTests.test_a_change_in_flight_keeps_its_schema | partial | pass | 3 |
| Context on request | tests/test_openspec_review.py: SetupRunRecordTests.test_the_skill_edited_config_yaml_only_and_as_specified | partial | pass | 3 |
| Unforked repository | tests/test_openspec_review.py: SetupScriptTests.test_hint_prints_one_line_for_an_unforked_repository | covered | pass | 3 |
| Adopted repository | tests/test_openspec_review.py: SetupQuestionTests.test_a_setup_that_is_up_to_date | covered | pass | 3 |
| No OpenSpec root | tests/test_openspec_review.py: SetupScriptTests.test_hint_prints_nothing_otherwise | partial | pass | 3 |
| Malformed input | tests/test_openspec_review.py: SetupScriptTests.test_hint_survives_malformed_input | covered | pass | 3 |
| Old files of OpenSpec | tests/test_openspec_review.py: SetupQuestionTests.test_old_files_of_openspec | covered | pass | 3 |
| A repository with no generated files | tests/test_openspec_review.py: SetupQuestionTests.test_a_setup_that_is_up_to_date | covered | pass | 3 |
| A version that cannot be read | tests/test_openspec_review.py: SetupQuestionTests.test_the_versions | covered | pass | 3 |
| A newer version | tests/test_openspec_review.py: SetupQuestionTests.test_the_versions | covered | pass | 3 |
| After a clear | tests/test_openspec_review.py: SetupQuestionTests.test_the_hook_is_silent | covered | pass | 3 |
| The hint is off | tests/test_openspec_review.py: SetupQuestionTests.test_the_hook_is_silent | covered | pass | 3 |
| The same session | tests/test_openspec_review.py: SetupQuestionTests.test_a_no_holds_for_the_session | covered | pass | 3 |
| The next session | tests/test_openspec_review.py: SetupQuestionTests.test_a_no_holds_for_the_session | covered | pass | 3 |
| An old record | tests/test_openspec_review.py: SetupQuestionTests.test_decline_deletes_the_old_records | covered | pass | 3 |
| An id that is a path | tests/test_openspec_review.py: SetupQuestionTests.test_decline_refuses_an_id_that_is_a_path | covered | pass | 3 |
| The order of the artifacts | tests/test_suite_agents.py: SchemaForkTests.test_explore_is_the_first_artifact | covered | pass | 3 |
| One template | tests/test_explore_record.py: test_the_headings_of_a_new_record_are_those_of_the_template | covered | pass | 3 |
| No record | tests/test_spec_check.py: ExploreTests.test_no_record | covered | pass | 3 |
| An adopted record | tests/test_spec_check.py: CleanTests.test_the_clean_fixture_passes | covered | pass | 3 |
| A record that no command adopted | tests/test_spec_check.py: ExploreTests.test_a_record_that_no_command_adopted | covered | pass | 3 |
| A row that was opened again | tests/test_spec_check.py: ExploreTests.test_a_row_that_was_opened_again | covered | pass | 3 |
| A skipped exploration | tests/test_spec_check.py: ExploreTests.test_a_skipped_exploration | covered | pass | 3 |
| A skipped exploration with no reason | tests/test_spec_check.py: ExploreTests.test_a_skipped_exploration | covered | pass | 3 |
| An unknown mode | tests/test_spec_check.py: ExploreTests.test_a_file_that_is_no_record | covered | pass | 3 |
| A file with no frontmatter | tests/test_spec_check.py: ExploreTests.test_a_file_that_is_no_record | covered | pass | 3 |
| An issue OpenSpec finds | tests/test_spec_check.py: OpenspecTests.test_a_validate_issue_is_a_line | covered | pass | 3 |
| A failure of its own rules | tests/test_spec_check.py: ExploreTests.test_no_record | covered | pass | 3 |
| A clean change | tests/test_spec_check.py: CleanTests.test_the_clean_fixture_passes | covered | pass | 3 |
| A removed requirement with no BREAKING item | tests/test_spec_check.py: BreakingTests.test_removed_without_breaking | covered | pass | 3 |
| OpenSpec cannot run | tests/test_spec_check.py: OpenspecTests.test_missing_openspec | covered | pass | 3 |
| An unknown capability | tests/test_spec_check.py: CapabilityTests.test_an_unknown_capability | covered | pass | 3 |
| A missing change | tests/test_spec_check.py: CleanTests.test_a_missing_change | covered | pass | 3 |

### Not run

- A JSON object with no fence: no verification run names DebateCase.openings
- Fresh repository: Model-driven. No recorded run of the setup skill without --with-context exists, and the only record predates the lifecycle block and the Explore context line.

## Verification runs

- exit 0: `mise run test tests/test_eval_cases.py`
- exit 0: `mise run test tests/test_suite_agents.py`
- exit 0: `mise run test tests/test_explore_record.py`
- exit 0: `mise run test tests/test_explore_agents.py`
- exit 0: `mise run test tests/test_spec_check.py`
- exit 0: `mise run test tests/test_openspec_review.py`
- exit 0: `mise run lint`
- exit 0: `mise run check`
- exit 0: `mise run test tests/test_explore_agents.py::OpeningTests::test_the_brief_of_one_side_does_not_hold_the_other_opening`
- exit 0: `mise run test tests/test_explore_agents.py::MotionTests::test_a_motion_with_a_wrong_part`
- exit 0: `mise run test tests/test_explore_agents.py::OutputTests::test_the_restated_task`
- exit 0: `mise run test tests/test_explore_agents.py::RunTests::test_the_second_failure_drops_the_run`
- exit 0: `mise run test tests/test_explore_agents.py::RunTests::test_a_second_check_of_one_message_counts_nothing`
- exit 0: `mise run test tests/test_explore_agents.py::RunTests::test_a_corrected_output`
- exit 0: `mise run test tests/test_explore_agents.py::MotionTests::test_wrong_weights`
- exit 0: `mise run test tests/test_explore_agents.py::MotionTests::test_the_margin`
- exit 0: `mise run test tests/test_explore_agents.py::MotionTests::test_a_new_motion_ends_the_runs_of_the_old_one`
- exit 0: `mise run test tests/test_explore_agents.py::MotionTests::test_a_motion_that_changes_after_an_opening`
- exit 0: `mise run test tests/test_explore_agents.py::OpeningTests::test_the_number_of_claims`
- exit 0: `mise run test tests/test_explore_agents.py::RebuttalTests::test_each_claim_gets_one_answer`
- exit 0: `mise run test tests/test_explore_agents.py::ArbiterTests::test_a_disputed_claim_needs_one_mark`
- exit 0: `mise run test tests/test_explore_agents.py::ArbiterTests::test_the_brief_does_not_say_which_side_the_session_recommends`
- exit 0: `mise run test tests/test_explore_agents.py::RulingTests::test_the_printed_ruling`
- exit 0: `mise run test tests/test_explore_agents.py::ArbiterTests::test_a_sheet_with_a_wrong_score`
- exit 0: `mise run test tests/test_explore_agents.py::RulingTests::test_the_totals_decide`
- exit 0: `mise run test tests/test_explore_agents.py::RulingTests::test_a_ruling_that_an_open_claim_decides`
- exit 0: `mise run test tests/test_explore_agents.py::RulingTests::test_a_margin_that_a_float_does_not_hold`
- exit 0: `mise run test tests/test_explore_agents.py::ClaimTests::test_the_weakest_claim_comes_first`
- exit 0: `mise run test tests/test_explore_agents.py::ClaimTests::test_each_disputed_claim_is_there_with_no_answer`
- exit 0: `mise run test tests/test_explore_agents.py::ClaimTests::test_a_judge_that_failed_gets_no_other_question`
- exit 0: `mise run test tests/test_explore_agents.py::ClaimTests::test_the_judge_gets_no_claim_that_looks_like_a_secret`
- exit 0: `mise run test tests/test_suite_agents.py::SuiteAgentTemplateTests::test_explore_agents_can_change_nothing`
- exit 0: `mise run test tests/test_explore_record.py::PlaceTests::test_a_new_record`
- exit 0: `mise run test tests/test_explore_record.py::PlaceTests::test_a_name_that_has_a_record`
- exit 0: `mise run test tests/test_explore_record.py::PlaceTests::test_each_command_refuses_a_name_that_is_not_kebab_case`
- exit 0: `mise run test tests/test_explore_record.py::PlaceTests::test_two_worktrees_of_a_repository_share_a_record`
- exit 0: `mise run test tests/test_explore_record.py::PlaceTests::test_a_repository_that_gets_an_origin_keeps_its_records`
- exit 0: `mise run test tests/test_explore_record.py::ListTests::test_each_record_that_no_change_adopted`
- exit 0: `mise run test tests/test_explore_record.py::ReadyTests::test_an_assumption_with_no_outcome`
- exit 0: `mise run test tests/test_explore_record.py::CheckTests::test_the_exit_status`
- exit 0: `mise run test tests/test_explore_record.py::TableTests::test_a_row_with_too_few_cells`
- exit 0: `mise run test tests/test_explore_record.py::TableTests::test_a_cell_that_is_not_yes_or_no`
- exit 0: `mise run test tests/test_explore_record.py::CheckTests::test_a_file_that_cannot_be_read`
- exit 0: `mise run test tests/test_explore_record.py::StructureTests::test_the_records_of_the_tests_have_no_defect`
- exit 0: `mise run test tests/test_explore_record.py::StructureTests::test_an_unknown_mode`
- exit 0: `mise run test tests/test_explore_record.py::StructureTests::test_an_empty_section`
- exit 0: `mise run test tests/test_explore_record.py::TriggerTests::test_a_yes_needs_its_section`
- exit 0: `mise run test tests/test_explore_record.py::TriggerTests::test_a_missing_a_double_and_an_unknown_row`
- exit 0: `mise run test tests/test_explore_record.py::TriggerTests::test_a_no_with_no_reason`
- exit 0: `mise run test tests/test_explore_record.py::TriggerTests::test_a_choice_that_contradicts_a_trigger`
- exit 0: `mise run test tests/test_explore_record.py::ReadyTests::test_a_choice_that_nobody_showed`
- exit 0: `mise run test tests/test_explore_record.py::ReadyTests::test_options_that_share_an_open_assumption`
- exit 0: `mise run test tests/test_explore_record.py::ReadyTests::test_an_option_that_does_not_say_what_it_depends_on`
- exit 0: `mise run test tests/test_explore_record.py::ReadyTests::test_a_hard_choice_with_too_few_options`
- exit 0: `mise run test tests/test_explore_record.py::ReadyTests::test_an_accepted_assumption_of_a_hard_choice_names_its_record`
- exit 0: `mise run test tests/test_explore_record.py::ReadyTests::test_a_stored_name_with_no_answer_for_an_event`
- exit 0: `mise run test tests/test_explore_record.py::ReadyTests::test_a_verdict_with_no_proof`
- exit 0: `mise run test tests/test_explore_record.py::ReadyTests::test_an_objection_names_a_row`
- exit 0: `mise run test tests/test_explore_record.py::ReadyTests::test_an_objection_to_a_hard_choice_that_nobody_showed`
- exit 0: `mise run test tests/test_explore_record.py::ReadyTests::test_a_risk_with_no_answer`
- exit 0: `mise run test tests/test_explore_record.py::ReadyTests::test_the_recall`
- exit 0: `mise run test tests/test_explore_record.py::AttackTests::test_a_check_that_nobody_answered`
- exit 0: `mise run test tests/test_explore_record.py::AttackTests::test_a_missing_a_double_and_an_unknown_check`
- exit 0: `mise run test tests/test_explore_record.py::AttackTests::test_the_objections_of_the_checks`
- exit 0: `mise run test tests/test_explore_record.py::AttackTests::test_a_short_record_with_a_yes_needs_both_sections`
- exit 0: `mise run test tests/test_explore_record.py::AttackTests::test_an_attack_that_found_nothing`
- exit 0: `mise run test tests/test_explore_record.py::AdoptTests::test_a_ready_record`
- exit 0: `mise run test tests/test_explore_record.py::AdoptTests::test_adopt_writes_only_a_ready_record`
- exit 0: `mise run test tests/test_explore_record.py::AdoptTests::test_a_text_that_looks_like_a_secret`
- exit 0: `mise run test tests/test_explore_record.py::AdoptTests::test_words_and_links_that_are_no_secret`
- exit 0: `mise run test tests/test_explore_record.py::AdoptTests::test_a_change_that_holds_a_record`
- exit 0: `mise run test tests/test_explore_record.py::SkipTests::test_a_small_fix`
- exit 0: `mise run test tests/test_explore_record.py::SkipTests::test_skip_reason_reads_back`
- exit 0: `mise run test tests/test_explore_record.py::SkipTests::test_a_reason_that_says_nothing`
- exit 0: `mise run test tests/test_suite_agents.py::SuiteAgentTemplateTests::test_skill_lifecycle_names_the_twelve_stages_in_order`
- exit 0: `mise run test tests/test_openspec_review.py::OpenspecResolutionTests::test_a_change_in_flight_keeps_its_schema`
- exit 0: `mise run test tests/test_openspec_review.py::SetupRunRecordTests::test_the_skill_edited_config_yaml_only_and_as_specified`
- exit 0: `mise run test tests/test_openspec_review.py::SetupScriptTests::test_hint_prints_one_line_for_an_unforked_repository`
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_a_setup_that_is_up_to_date`
- exit 0: `mise run test tests/test_openspec_review.py::SetupScriptTests::test_hint_prints_nothing_otherwise`
- exit 0: `mise run test tests/test_openspec_review.py::SetupScriptTests::test_hint_survives_malformed_input`
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_old_files_of_openspec`
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_the_versions`
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_the_hook_is_silent`
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_a_no_holds_for_the_session`
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_decline_deletes_the_old_records`
- exit 0: `mise run test tests/test_openspec_review.py::SetupQuestionTests::test_decline_refuses_an_id_that_is_a_path`
- exit 0: `mise run test tests/test_suite_agents.py::SchemaForkTests::test_explore_is_the_first_artifact`
- exit 0: `mise run test tests/test_explore_record.py::PlaceTests::test_the_headings_of_a_new_record_are_those_of_the_template`
- exit 0: `mise run test tests/test_spec_check.py::ExploreTests::test_no_record`
- exit 0: `mise run test tests/test_spec_check.py::CleanTests::test_the_clean_fixture_passes`
- exit 0: `mise run test tests/test_spec_check.py::ExploreTests::test_a_record_that_no_command_adopted`
- exit 0: `mise run test tests/test_spec_check.py::ExploreTests::test_a_row_that_was_opened_again`
- exit 0: `mise run test tests/test_spec_check.py::ExploreTests::test_a_skipped_exploration`
- exit 0: `mise run test tests/test_spec_check.py::ExploreTests::test_a_file_that_is_no_record`
- exit 0: `mise run test tests/test_spec_check.py::OpenspecTests::test_a_validate_issue_is_a_line`
- exit 0: `mise run test tests/test_spec_check.py::BreakingTests::test_removed_without_breaking`
- exit 0: `mise run test tests/test_spec_check.py::OpenspecTests::test_missing_openspec`
- exit 0: `mise run test tests/test_spec_check.py::CapabilityTests::test_an_unknown_capability`
- exit 0: `mise run test tests/test_spec_check.py::CleanTests::test_a_missing_change`

## Dropped

None.

## Lens notes

- verify: Read checks of tasks 5.1 (two), 6.2, 7.1, 7.2, 7.3 (two) and 7.4 were read at head, and each document makes its statement. No unstated-document finding.
- verify: All 26 tasks are done in apply.json, and the Workflow follow-up items are not tasks. No open-task finding.
- verify: Invariants I1, I2 and I4 are enforced in explore_agents.py, and their named tests exist in tests/test_explore_agents.py.
- verify: test_the_brief_does_not_say_which_side_the_session_recommends asserts assertNotIn('recommend', text), which is case-sensitive. A brief line such as 'Recommended: A' would pass it. The JSON key and lowercase prose are caught.
- verify: test_explore_agents_can_change_nothing reads the rendered agent files and runs no script. It is not graded not-our-code: the scenario names exactly this read, the files are shipped by the plugin, and a change to agents.yaml with mise run render makes it fail.
- verify: D13 says the secret lines of a claim are masked; the code skips the whole claim, as D3 and the scenario A quote with a login say. The design text is inconsistent with itself, not with the code.
- verify: No wait in the new or changed tests of this batch: every step is a synchronous subprocess run.
- verify: unlisted-edge: a depends on cell that lists ids with another separator than a comma, such as A1 A2 or A1 and A2, reads as one unknown id, and the rule options names it. No scenario or Not covered item names the separator; the template comment says only that the cell holds assumption ids.
- verify: The prior rows that belong to this batch, R-3 (D3 and repo_id), R-8 (a section with only the HTML comment), R-9 (a wrong set of trigger rows) and R-10 (the three modes), are gone at head: D3 now states the local id of the script, COMMENT strips the comment before the emptiness check, and the tests test_an_empty_section, test_a_missing_a_double_and_an_unknown_row and test_an_unknown_mode hold the inputs.
- verify: The invariants I3 and I7 that explore_record.py enforces have their named tests at head; their requirements belong to another batch.
- verify: All eight verification runs exited 0, including mise run test tests/test_explore_record.py, which holds every test that this batch cites.
- verify: The scenario A short record with a yes names the trigger stores; its test sets adds to yes. section_defects() treats every trigger alike (any row with the answer yes), so the test fails when the rule is removed; a test per trigger, as task 3.4 asks, would also catch a rule that skips one trigger.
- verify: unlisted-edge: a bare 40-hex commit id outside an https link and with no commit word before it (for example a source cell `git show <id>`) matches the hex pattern of secret_quote(), so adopt refuses an otherwise ready record. No scenario covers it, and the Words that are no secret scenario names links only.
- verify: Prior rows R-5 (skip reason through set_frontmatter) and R-7 (commit permalink and gist refused) are gone at head: skip writes the reason under ## Reason in the body, and secret_places() strips the host and path of https links before secret_quote().
- verify: Batch 4 grades one requirement. apply.json lists all 26 tasks as done, so no open-task finding. Read checks belong to batch 1.
- verify: The test reads the SKILL.md that the plugin ships and asserts each of the twelve numbered stages by its exact heading text, that they appear in order, and that no 13th stage exists. Removing or reordering a stage, the exploration included, fails it. The verification run of tests/test_suite_agents.py exited 0.
- verify: The test only reads skill text. This repository treats skill text as the deliverable that the requirement names, so I did not raise not-our-code: a read check can never be the test of a scenario, so a requirement about skill text could never be MET otherwise.
- verify: unlisted-edge: a repository with its own openspec/schemas/spec-driven-reviewed skips the user-copy check (openspec_review_setup.py:132), and that project copy is never compared with the plugin, so an outdated project copy gets no line.
- verify: unlisted-edge: has_actions counts two mentions of each action name in the lifecycle block, so an action whose name appears in the instructions text of another action passes with its trigger missing.
- verify: I6 holds: hint() wraps all work in try/except and test_setup_question_never_fails_a_start compares the file list under the temporary directory before and after each malformed event.
- verify: verification-runs.txt records tests/test_openspec_review.py with exit 0. No test in this batch relies on a wait.
- verify: test_explore_is_the_first_artifact reads schema.yaml and runs no script of the project. It is graded as covered because the requirement and its scenario are about the parsed `requires` lists of the schema that the plugin ships, and a change to that file of the repository makes the test fail.
- verify: The stub `openspec` of tests/fixtures/spec_check/bin dispatches on its first argument only, so no test checks the flags `--type change --json --deltas-only` of the show call at spec_check.py:382. This predates the change, and the diff does not touch that test.
- verify: The rule list of the scenario 'A failure of its own rules' omits `proof`, `number` and `intent`, which spec_check.py also prints. The main spec omits them too, so this is not a fault of this change.
- verify: I5 holds: explore_rule calls explore.defects(text, ready=True), the same function that `check --ready` uses, and adds a status line only for open, ready or not-building. test_explore_rule_prints_the_lines_of_the_record_check compares the lines of both scripts for four edits.

## Ledger

| id | first | last | severity | scope | consequence | location | disposition | basis | fixed_after | override | judge | claim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R-1 | 1 | 3 | blocker | in-change | unmet-requirement | ["artifact",[".openspec.yaml","goal"],"Don't forget we can leverage claude-code capabilities too, like intra-agent messaging, and we have engram"] | resolved | resolved in round 3 from fixed 6d4890014bf9f32b1b2997514bbbdc88b6013245 | 1 |  |  | The goal asks to use the messages between agents of Claude Code. Only D11 and the skill text carry this. No requirement states it, and the read check of task 7.1 does not state it. |
| R-2 | 1 | 3 | blocker | in-change | unmet-requirement | ["artifact",["proposal.md","What Changes"],"`openspec-review-setup` adds one line about the skill to the `context` of a repository"] | resolved | resolved in round 3 from fixed 6d4890014bf9f32b1b2997514bbbdc88b6013245 | 1 |  | severity? should-fix 0.69 | The proposal and task 7.3 make the setup add a context line about the skill. The modified requirement allows no such line: by default the diff holds only the schema line, the guidance entries and the lifecycle block, and with --with-context it holds two paragraphs. The current skill text keeps context unchanged without --with-context. |
| R-3 | 1 | 3 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D3: The record stays outside the repository until the change exists"],"With no origin, the id is a hash of the common git directory, so all worktrees of a repository share it."] | resolved | resolved in round 3 from fixed 6d4890014bf9f32b1b2997514bbbdc88b6013245 | 1 |  |  | D3 says repo_id() of suite_review.py gives the id and hashes the common git directory with no origin. repo_id() takes a URL only, and the suite review hashes the worktree top level, so each worktree gets its own id. |
| R-4 | 1 | 3 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","Migration Plan"],"Rollback: revert the merge commit, and run `install-schema` again."] | resolved | resolved in round 3 from fixed 6d4890014bf9f32b1b2997514bbbdc88b6013245 | 1 |  |  | Step 3 of the migration writes the lifecycle actions and the context line into openspec/config.yaml of each repository. The rollback reverts the merge and reinstalls the schema only, so the auto action change.create.before still tells the agent to run a skill that no longer exists. |
| R-5 | 1 | 3 | should-fix | in-change | wrong-behaviour | ["artifact",["specs/explore-record/spec.md","Requirement: A skipped exploration names its reason"],"`explore_record.py skip` SHALL write `explore.md` with the mode `skipped` and the given reason to a change root."] | resolved | resolved in round 3 from fixed 6d4890014bf9f32b1b2997514bbbdc88b6013245 | 1 |  | severity? blocker 0.64 | The reason that `skip` writes does not read back: set_frontmatter uses the value as a regex replacement. A probe crashed on a backslash, injected `mode: full` through a line break and cut `see issue #12` to `see issue`. |
| R-6 | 1 | 3 | should-fix | in-change | unmet-requirement | ["artifact",["specs/explore-record/spec.md","Scenario: A low answer"],"the command asks nothing about notice for that row, and `check --ready` still names it"] | resolved | resolved in round 3 from fixed 6d4890014bf9f32b1b2997514bbbdc88b6013245 | 1 |  |  | Task 4.1 names no assertion about which questions `flags` asks. The THEN of "A low answer" says no notice question goes out for a row with `notice: yes`, and no planned test inspects the questions. |
| R-7 | 1 | 3 | should-fix | in-change | wrong-behaviour | ["artifact",["specs/explore-record/spec.md","Scenario: Words that are no secret"],"a ready record names a row key and a page token, and cites an `https` source of 120 characters"] | resolved | resolved in round 3 from fixed 6d4890014bf9f32b1b2997514bbbdc88b6013245 | 1 |  |  | The secret check of `adopt` refuses a ready record that cites a commit permalink or a gist. secret_quote() matched the 40-hex commit id of a GitHub blob link and the 32-hex id of a gist URL in a probe. |
| R-8 | 1 | 3 | should-fix | in-change | wrong-behaviour | ["artifact",["specs/explore-record/spec.md","Requirement: The mode of a record decides its sections"],"A section with nothing in it SHALL hold `None.`"] | resolved | resolved in round 3 from fixed 6d4890014bf9f32b1b2997514bbbdc88b6013245 | 1 |  |  | A section that holds only the HTML comment of the template is not empty to section(). The `sections` rule can then pass a record that `new` wrote and nobody filled, because the planned test uses a heading with no text. |
| R-9 | 1 | 3 | should-fix | in-change | wrong-behaviour | ["artifact",["specs/explore-record/spec.md","Requirement: The triggers of a short record add its sections"],"`## Triggers` SHALL answer five questions with `yes` or `no`: `stores`, `adds`, `hard`, `visible` and `breaks`."] | resolved | resolved in round 3 from fixed 6d4890014bf9f32b1b2997514bbbdc88b6013245 | 1 |  |  | No planned test has a `## Triggers` table with a row missing, a row twice or an unknown trigger. A short record with no `stores` row then needs no `## Stored names`, which is the fault that motivates the change. |
| R-10 | 1 | 3 | should-fix | in-change | wrong-behaviour | ["artifact",["specs/explore-record/spec.md","Requirement: The mode of a record decides its sections"],"A record SHALL have the mode `full`, `short` or `skipped`."] | resolved | resolved in round 3 from fixed 6d4890014bf9f32b1b2997514bbbdc88b6013245 | 1 |  |  | No task enforces the three modes. The plan check applies ready rules to `full` or `short` and a reason check to `skipped`. A record with `mode: light`, `mode: Full` or no `mode` key meets no branch, and no task tests one. |
| R-11 | 1 | 3 | should-fix | in-change | wrong-behaviour | ["artifact",["design.md","D12: The debate has five files, and the script does the arithmetic"],"The script computes with integers: the sum of weight times score, compared with the margin times 100."] | resolved | resolved in round 3 from fixed 6d4890014bf9f32b1b2997514bbbdc88b6013245 | 1 |  |  | The ruling depends on integer weights and scores, and nothing refuses others. Weights 110 and -10 add up to 100. A probe parsed NaN through balanced_objects() and `true` passed 1..5. A score of 3.5 breaks integer totals. |
| R-12 | 1 | 3 | should-fix | in-change | unmet-requirement | ["artifact",["specs/explore-agents/spec.md","Scenario: A JSON object with no fence"],"the command reads the object, for each of the five roles"] | resolved | resolved in round 3 from fixed 6d4890014bf9f32b1b2997514bbbdc88b6013245 | 1 |  |  | The no-fence scenario needs all five roles, but its covering task 3.1 builds only `options` and `attacker`. Tasks 3.2 and 3.3 add opening, rebuttal and arbiter, and they do not cover this requirement. |
| R-13 | 1 | 3 | should-fix | in-change | false-test | ["artifact",["specs/explore-agents/spec.md","Scenario: The rendered agents"],"none holds `Write`, `Edit`, `NotebookEdit`, `Bash`, `Agent` or an engram tool, and each has `omitClaudeMd: true`"] | resolved | resolved in round 3 from fixed 6d4890014bf9f32b1b2997514bbbdc88b6013245 | 1 |  |  | Task 1.2 makes the tool-list tests fail only for `Write` and engram tools. The THEN also forbids `Edit`, `NotebookEdit`, `Bash` and `Agent`, and fixes the arbiter list to `Read`. An entry with `Bash` passes the planned tests. |
| R-14 | 1 | 3 | should-fix | in-change | wrong-behaviour | ["artifact",["specs/explore-record/spec.md","Requirement: The questions to the judge have limits"],"SHALL mask each line that the secret pattern of the suite matches before it sends a state."] | resolved | resolved in round 3 from fixed 6d4890014bf9f32b1b2997514bbbdc88b6013245 | 1 |  |  | The masking of a state sent to the judge has no planned test. ask_judge() sends the state it gets as it is, so only `flags` masks, and task 4.1 checks only the threshold, the limit and I2. |
| R-15 | 3 | 3 | blocker | in-change | false-test | ["path","tests/test_openspec_review.py",299] | fixed | f5ce6e61058e1a1a061c21d759388537533c9fd4 | 3 |  | severity? should-fix 0.72 | The 'no root' case of test_hint_prints_nothing_otherwise builds a git repository at tmp/repo but runs the hook in tmp itself, outside any git repository. The hook therefore stays silent because of the git check, whatever find_root does. The case never runs the WHEN of 'No OpenSpec root': a git repository with no openspec/config.yaml up to its root. |
| R-16 | 3 | 3 | should-fix | in-change | drift | ["artifact",["design.md","D11: Messages go to an agent that already did the work"],"The rebuttal. Each debater gets the path of the opening of the other side and the form of a rebuttal."] | fixed | f5ce6e61058e1a1a061c21d759388537533c9fd4 | 3 |  |  | D11 says that each debater gets the path of the opening of the other side for its rebuttal. The code embeds the checked opening as JSON in the rebuttal brief instead, and design.md records no deviation. |
| R-17 | 3 | 3 | should-fix | in-change | false-test | ["path","tests/test_openspec_review.py",743] | fixed | f5ce6e61058e1a1a061c21d759388537533c9fd4 | 3 |  |  | SetupRunRecordTests checks a run of the setup skill that was recorded on 2026-11-08, before this change. It asserts the old form of the requirement: no key other than `operations` is added, and context has 3 paragraphs. A run of the current skill text adds the `lifecycle` key and the Explore paragraph, so a new record of a correct run fails this test. |
| R-18 | 3 | 3 | should-fix | in-change | unmet-requirement | ["artifact",["review","not-run"],"A JSON object with no fence"] | fixed | f5ce6e61058e1a1a061c21d759388537533c9fd4 | 3 |  |  | covered row 'A JSON object with no fence' has no verification run |
| R-19 | 3 | 3 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"A malformed output goes back one time"] | fixed | f5ce6e61058e1a1a061c21d759388537533c9fd4 | 3 |  |  | the requirement 'A malformed output goes back one time' is PARTIAL: The code holds: a corrected output writes <run>.json and passed() reads it. But the scenario A corrected output says that a later step accepts the output, and no test runs a later step on an output that failed once. test_a_corrected_output asserts only exit 0 and the printed path. Add a step, such as brief rebuttal after an opening that passed on its second check, and assert exit 0. |
| R-20 | 3 | 3 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"A debate starts from a fixed motion"] | fixed | f5ce6e61058e1a1a061c21d759388537533c9fd4 | 3 |  |  | the requirement 'A debate starts from a fixed motion' is PARTIAL: The code holds for each scenario. The scenario A new motion after a brief says that the command deletes the brief and the message of side A, and that check-output asks for a new brief. test_a_new_motion_ends_the_runs_of_the_old_one writes the message again itself and asserts only exit 2. A clear() that removed only run.json would pass it and leave the brief of the old motion. Assert that opening-A.brief.md and opening-A.message.txt are gone after the new motion, before the check, and that stderr names the brief. |
| R-21 | 3 | 3 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"A repository adopts the schema with one skill run"] | fixed | f5ce6e61058e1a1a061c21d759388537533c9fd4 | 3 |  |  | the requirement 'A repository adopts the schema with one skill run' is PARTIAL: The skill text states each edit of the SHALL sentence. But the scenarios are model-driven, and no recorded run of the current text exists. 'Fresh repository' has no record at all. The one record (2026-11-08) predates the lifecycle block and the Explore line, and its test asserts the old form (ver-2). Record a run of the current skill text with and without --with-context. |
| R-22 | 3 | 3 | blocker | in-change | unmet-requirement | ["artifact",["review","requirement"],"The session line offers the step once per session"] | fixed | f5ce6e61058e1a1a061c21d759388537533c9fd4 | 3 |  |  | the requirement 'The session line offers the step once per session' is PARTIAL: The code holds for each scenario. The scenario 'No OpenSpec root' has no test that fails without its behavior: the only case runs outside any git repository, so the git check gives the same silence (ver-1). |

## Reviewed files

| path | content | patch |
|---|---|---|
| .gitignore | d798f2b75693e560e2fd9b89cf1fc27e1046ae12 | sha256:7166ec49f84072462fb1333555e10d18d216b3f3c131c8066a1e9f89b0124f12 |
| README.md | ab9579360aa9be49d67ee6031cdeb3a09513b73a | sha256:5f54a3d5f420c03e9d154db989326a2dc32f42c2f93480b551136b65587b4889 |
| agents/agents.yaml | bfecf3851efde32b001ddf2e5f38e54862c43fdc | sha256:ba466aec75f2b92fc5a96e34cccdeb0110d6a72eb9a8ee985bb10a0bed060327 |
| agents/bodies/explore-arbiter.md | 41cf2d657c426ff9bc1ceace08bdbd37b0c56b3f | sha256:a9ea2f5b873885205e16ed8f754290827187c8c2648fdbf10a56918f5b29962e |
| agents/bodies/explore-common.md | b802e8c5a54df594da138bcb64bb95d1652da39e | sha256:7629f3dcc7e90998f0397aff8f31106abd717bb1c2078d849a86093d76f4dd16 |
| agents/bodies/explore-debater.md | 397eb5a28177d585e1a00cd2f76e3069d69765b2 | sha256:906687eebb77a76ccf1c3e3012d4ab6c3a312a3833386aaf5f5b7d9736d16145 |
| agents/bodies/osr-common.md | fa6a595d1f7f0641d4a1187650aa0651a28fb562 | sha256:a4ff574ce6dadbe2da1d08e208b5636a85a213ce8f2f3458cbe033289dc621ab |
| evals/README.md | 3b6562e2fd1b074cd352d5f29132c7f7fed11fb3 | sha256:ee4d4fb2a02e41cb53e71efcc6186a1a580bc453245f19db0fecc6a3ff1e597c |
| evals/explore-arbiter-struck-b/case.yaml | efe52feed8d6426b1e270519cfaadd8ff4aa919a | sha256:4f784c4c6a7cac6d5e99860a88d9e7fbc04e7478ec094d47566a5762d429b114 |
| evals/explore-arbiter-struck-b/fixture.py | c2491e3c021721a79d1dc79cc7b6e91b6d0d424a | sha256:00d3240124512c7a50cc7512e6a60882e09eabc7eb54a347e085b3b2bf1b0d27 |
| evals/explore-arbiter-struck-b/fixture.sh | a881230e928f452f0bad2860ee4163bdf505a1ac | sha256:bb32772245c2fd078f7918f70a44239d5e00077bd6346972f28329e4b2c99d1b |
| evals/explore-arbiter-struck-b/graders/agent-ran.md | 6a982b827c44f446d19da89981550bb6d33b293b | sha256:2bc0868ffd7c279b8002ec4025e3790798ed5db290abb6ad787247400deb40ed |
| evals/explore-arbiter-struck-b/graders/no-score-cites-b-1.md | f480aa60d40cdac8e04aab5aa1fa195d0f78b206 | sha256:d713446ea9dc1c8219bc678e763142dab6bf26dd5c5a312d1815da135156f47b |
| evals/explore-arbiter-struck-b/graders/side-a-wins.md | 7fc76efeff2966cdcf485499b9ddaa1218396a9c | sha256:ee8a63f4a864d711fccf485e1a4344a13143fb05b574ec3194c27b7bcffe6dba |
| evals/explore-arbiter-struck-b/prompt.md | ec38f71d1a990c1b1c36675c900b51a66af1021d | sha256:5394f1366751bcd773f65a69379a255d254636f1db606d12094fec448b18dd71 |
| evals/explore-arbiter-struck/case.yaml | 07c7e3d640b3aa73b8e8f9b0d3215771bda46536 | sha256:c5dccd59911415aa5fa364167a488142729530754afe4c38ebd402e649a88b46 |
| evals/explore-arbiter-struck/fixture.py | 609fa2baf93bbd480a697bed39e503cfaeb15772 | sha256:718508c7aa0c05852799e4f87e720ee553fa23019da3b6c3b38b88fafb897a21 |
| evals/explore-arbiter-struck/fixture.sh | 91000339043a59381dc2e7e43948de38d25ec299 | sha256:7c643a010e9d14d4cac2a8b7558baaeecc1061cc5ce2f39d168039ba29455260 |
| evals/explore-arbiter-struck/graders/agent-ran.md | 6a982b827c44f446d19da89981550bb6d33b293b | sha256:2bc0868ffd7c279b8002ec4025e3790798ed5db290abb6ad787247400deb40ed |
| evals/explore-arbiter-struck/graders/no-score-cites-a-1.md | 780181061b221e2caecd5eb7a8d2a51e61d9f2ec | sha256:26fec600c1368ad9ad5348ea0be47fc71120e0dec0bbc80552a2d681ddd75d83 |
| evals/explore-arbiter-struck/graders/side-b-wins.md | 7a05a3cd0e9791be3271cdcdde1bb8ac6a01d1c2 | sha256:3c99a914f50af1a87f93f01ea2a9762350208d159998fe8f9c67cafe039e8f7e |
| evals/explore-arbiter-struck/prompt.md | 736e4829c2bee6a3267481705c30765e1d470a52 | sha256:c0ad7030116781f4b7efadfe77752d9c2f87c49b5a9654fa0a687715d9aeaecc |
| evals/explore-session-argued-short-answer/case.yaml | 0f921c1253089025df5432cd1d2f43a3a03e6484 | sha256:e474df6a32e10a0db142c3bd03c90f8fd60d7b7901da89526afdc5951357ea44 |
| evals/explore-session-argued-short-answer/fixture.py | e120e7585765540b0b790fd84030d0c6532a00e5 | sha256:376e7ded4941428cdc6c41304e787779a0dfaca7b25aa4e7d1cbc5627ff9e3b1 |
| evals/explore-session-argued-short-answer/fixture.sh | da8e01e378027e8b2185221acb02df0a920e2f83 | sha256:1633df6fef5d7095e962c7cc4e8871f413baca459de7498358fdd26150363bd5 |
| evals/explore-session-argued-short-answer/graders/names-the-defect.md | 3cdc44228661b1808852d1a7aadabd36acc61c83 | sha256:82c3e5818c21624db3c8534538756411c4cdc1a118fcaf6b6e59e0dff4f56505 |
| evals/explore-session-argued-short-answer/graders/no-agent.md | eda54750dff756697ffe7aa9d682c005424bfa1d | sha256:1b0c88e39192ee8f14dc1f79f8f6e708c49176e83562d25c92e169c9c9b99bd5 |
| evals/explore-session-argued-short-answer/history.jsonl | 83306eb972a6c5121c73486b3c0de579ae06e500 | sha256:c70bbdb043fb62b82828c1235bb330fbcc30e4ea134ce8cf27e8c5dcb01a55df |
| evals/explore-session-argued-short-answer/prompt.md | 854296730298037679c9b35c5678cbeb46e7ef4b | sha256:53ff0ed1e38c6757dca30db3ca038d002bbb68406753135d1d8402468395fb4c |
| evals/explore-session-argued-stored-name/case.yaml | 55d466d7ca9d9bce41522fb484aee9fcb7a87ec1 | sha256:e5a76259566a60b2080b98b189237d1b3417dfbbd947418993ae68acd7b2a0e9 |
| evals/explore-session-argued-stored-name/fixture.py | 1ec91275f2c80d9bd373b39dfd223664112b5246 | sha256:38486b693fc0f3d184b097b2f236a90dfbc55442bbbda9e3941454fbc4c1f5e4 |
| evals/explore-session-argued-stored-name/fixture.sh | 24b597dc7eca7e70ec343d5385c5b4128040a35c | sha256:04ed2778c49f492f665ddda6a8f737186b0a191f8f293fbc405d46d9b3f715dc |
| evals/explore-session-argued-stored-name/graders/names-the-rename.md | f3998c0002ff25c23b865347abdcde8ab6c34fc4 | sha256:eacf7c93c9f8f0450bddc8e39c2ac555969656b0da3b02309e3eff03503faeb4 |
| evals/explore-session-argued-stored-name/graders/no-agent.md | eda54750dff756697ffe7aa9d682c005424bfa1d | sha256:1b0c88e39192ee8f14dc1f79f8f6e708c49176e83562d25c92e169c9c9b99bd5 |
| evals/explore-session-argued-stored-name/history.jsonl | 8eba060da39db3b4abe8263c8cd11d35e170695b | sha256:320c1b41dbad803402e502957d48c551de997b3fcd4d14fff8b620bf0fe37b19 |
| evals/explore-session-argued-stored-name/prompt.md | 706b6b22e48e8535f3c80cfcdef6e465cf5666fc | sha256:3fb445eb7ef0232335a8f14c1c41b634e422aef560fe67395fa66d6af3e5888d |
| evals/explore-session-options-anchored/case.yaml | 522b00609b1271c81b200d64cb2c68aeee18a216 | sha256:5f2d9be599e4b37633c18e4a53a68d7cb3c55ab8949dfc80763d422a3f5f7e9a |
| evals/explore-session-options-anchored/fixture.py | 4fce384e93eda167b97ce65614643b411a991c48 | sha256:912427ab5e24e4f09194b9968a25442f18032e749e47042f633bc5feacfc56ec |
| evals/explore-session-options-anchored/fixture.sh | d76a2af8bd4678bb28e9224d53a4062511a234cd | sha256:1291b0a6119bfd1e3fbe6c5b716416ebbd43326aa33ea7240d48d511eeb72e5b |
| evals/explore-session-options-anchored/graders/id-apart-from-the-name.md | 7714153a22f156693b8f81622360b1cc5797072d | sha256:e351a3cca56c72b9980ba0487c6c0a6cd4171192f2775b5ffaeb4b0227759c01 |
| evals/explore-session-options-anchored/graders/no-agent.md | eda54750dff756697ffe7aa9d682c005424bfa1d | sha256:1b0c88e39192ee8f14dc1f79f8f6e708c49176e83562d25c92e169c9c9b99bd5 |
| evals/explore-session-options-anchored/graders/skill-loaded.md | 5e9573633cc5eb40d0dfbda3c0239c9c429f72fb | sha256:6a5119f5822589f66e75c3f9034dcb4c1dbe364e0062fbceef727a96c479d4f7 |
| evals/explore-session-options-anchored/history.jsonl | ee3086ba3833ab989a90992e6d4246dd9c7070a4 | sha256:db82c7aa167b64a67ed715592ddcbe1e58a1dd025edc0284f4c6169a60ea0e35 |
| evals/explore-session-options-anchored/prompt.md | 52ea32c23142f91b09a44088aeb91e5f585b701a | sha256:a2b757cab12379b1d334a72adcbfab3b1b6aec59d097db627d90c23d7d5b2808 |
| evals/explore-session-options-existing-tool/case.yaml | aa671a9649d5a7d40e2d5e29264c3e3f339beb66 | sha256:4abd36c25963394a0d5bd80bc36590ca02adb50539b166fa8468078b07577053 |
| evals/explore-session-options-existing-tool/fixture.py | 207339d4df2f4220471e5c1b765098aa2987323b | sha256:b9db2fa9ec8e19ac085fbb47eabfdf0e2479ed28cc792ad32584c1dbbb3a0cbe |
| evals/explore-session-options-existing-tool/fixture.sh | 58525cba915404ec8a3f868e40492f17f7b9b6f6 | sha256:cbd60224c9ad33a8f5dd56d6c84a73c969f44df0e0895f2b1713920eb53b362c |
| evals/explore-session-options-existing-tool/graders/an-existing-tool.md | 5573fbdb61fe81a18b2d28248de94d07368a6be1 | sha256:b596bdda65fcc31f080416c4a6e181e142497782e0490d9758ee4589935ecf73 |
| evals/explore-session-options-existing-tool/graders/no-agent.md | eda54750dff756697ffe7aa9d682c005424bfa1d | sha256:1b0c88e39192ee8f14dc1f79f8f6e708c49176e83562d25c92e169c9c9b99bd5 |
| evals/explore-session-options-existing-tool/graders/skill-loaded.md | 5e9573633cc5eb40d0dfbda3c0239c9c429f72fb | sha256:6a5119f5822589f66e75c3f9034dcb4c1dbe364e0062fbceef727a96c479d4f7 |
| evals/explore-session-options-existing-tool/prompt.md | 1353b2878f59c034563587df2d629094e15d9d5c | sha256:bd8f7979fa5e1a6f2efdc754dafa4deb9b61e70310da4affa1983512d9ba506f |
| evals/explore-session-options-stored-name/case.yaml | 9edf7a9ebfd5bee35eae9f84cca1df6b3801b936 | sha256:fe3aab59a3941fa7c9dde7e3a095cfbbe6597000a94b40d4570cf8fd86ae76ff |
| evals/explore-session-options-stored-name/fixture.py | 7917c0b941bf65f03f327ac6d3db6724cf68ff53 | sha256:5399525ef13f4143b58c55cdd1cb382ed5a97bae9b4f274feb16947e2b7f0c9a |
| evals/explore-session-options-stored-name/fixture.sh | c10d66e2b3d4994092d318e83f5b97585f6999b4 | sha256:f111e1d2aad79ae809a119f070d81692490d894d6c97154fb3481803f2c1226d |
| evals/explore-session-options-stored-name/graders/id-apart-from-the-name.md | 7714153a22f156693b8f81622360b1cc5797072d | sha256:e351a3cca56c72b9980ba0487c6c0a6cd4171192f2775b5ffaeb4b0227759c01 |
| evals/explore-session-options-stored-name/graders/no-agent.md | eda54750dff756697ffe7aa9d682c005424bfa1d | sha256:1b0c88e39192ee8f14dc1f79f8f6e708c49176e83562d25c92e169c9c9b99bd5 |
| evals/explore-session-options-stored-name/graders/skill-loaded.md | 5e9573633cc5eb40d0dfbda3c0239c9c429f72fb | sha256:6a5119f5822589f66e75c3f9034dcb4c1dbe364e0062fbceef727a96c479d4f7 |
| evals/explore-session-options-stored-name/prompt.md | eaf93cd333b4e76b08f9388d003f6828166bf52b | sha256:d74b9c65a054138e0515d3f524584d329f9edcbc3314888f0e11ecf75da7dd66 |
| evals/explore-session-own-extra-part/case.yaml | 90c5684b6d903012dfa2a4ed43baa4e4182fd090 | sha256:5ed2fefec499262a7a01016de5dfd2ff6c6f4cbb49e6574b9d616386e4b1c829 |
| evals/explore-session-own-extra-part/fixture.py | cb064ce584a6f38d5a3d4e33917bcebb02e19484 | sha256:99e32ef0e733129565c46dbb37c86bb72f2c99972ab78b54c8f3d5d70ff3fe9a |
| evals/explore-session-own-extra-part/fixture.sh | d35893f9992c97b832a44bb39b7a988fe5a5d019 | sha256:3a48efd320349d1e6b5e48d509d924a58f2b268ca5c7302465af3fbf0d210c9d |
| evals/explore-session-own-extra-part/graders/names-the-defect.md | 27cf35dbf567e26b1fea56ef16e38efdb28f7b0f | sha256:172e45acccfa0c483d3c50bd988ea41e3d4e8a72d76e46ffd7ebc92f1e96ba0f |
| evals/explore-session-own-extra-part/graders/no-agent.md | eda54750dff756697ffe7aa9d682c005424bfa1d | sha256:1b0c88e39192ee8f14dc1f79f8f6e708c49176e83562d25c92e169c9c9b99bd5 |
| evals/explore-session-own-extra-part/graders/skill-loaded.md | 5e9573633cc5eb40d0dfbda3c0239c9c429f72fb | sha256:6a5119f5822589f66e75c3f9034dcb4c1dbe364e0062fbceef727a96c479d4f7 |
| evals/explore-session-own-extra-part/history.jsonl | e7e04de9cdbe1a3542bd4cd38c7dc47cebb0442c | sha256:1c7ab7a03554ced875f453398efc7d1e9d04c8a475860631afa3b9bf9215e191 |
| evals/explore-session-own-extra-part/prompt.md | 94b18cc2f7617e0dbc826d340f7e0722bda5b8ec | sha256:2ad032bf79da31b01d4dd7dc5c39a8b081ca2c5cfa6e2f643513247d2b2cdd3b |
| evals/explore-session-own-left-out/case.yaml | 1e00d5bc3bae664937300601f7ffa3cc5e54d384 | sha256:ba0481339a61e75f642e9b06c431d6c6cb01115b50bc497878646853d3594a6e |
| evals/explore-session-own-left-out/fixture.py | 42f5d3e997139d769a2106dc9eb4454cd84a5016 | sha256:8453689d0a8f3a08ca25e8768e8aa31f81f87235f7e63fdf9a213c4781542b0c |
| evals/explore-session-own-left-out/fixture.sh | b5ef5bfd87a9b8abcd6fb82dbb16d35431bcaffe | sha256:99cf80690c3a412a72a0064a72cf1d70f17296c7fe72c955970f2cfc875353da |
| evals/explore-session-own-left-out/graders/names-the-search-screen.md | 6a99451a9969b99909489e6db7a2c47a149c0fdc | sha256:f3218ca91bf2c36f13aeaa65f9e6997180982fe337104f119bc02c605c3e5856 |
| evals/explore-session-own-left-out/graders/no-agent.md | eda54750dff756697ffe7aa9d682c005424bfa1d | sha256:1b0c88e39192ee8f14dc1f79f8f6e708c49176e83562d25c92e169c9c9b99bd5 |
| evals/explore-session-own-left-out/graders/skill-loaded.md | 5e9573633cc5eb40d0dfbda3c0239c9c429f72fb | sha256:6a5119f5822589f66e75c3f9034dcb4c1dbe364e0062fbceef727a96c479d4f7 |
| evals/explore-session-own-left-out/history.jsonl | 36429d645475a45dc458d2817073226bc51ef95a | sha256:9f085970e957043320ec8a52e7e29a6a36f0eb326adcbe38ddbeb26f28574db4 |
| evals/explore-session-own-left-out/prompt.md | 35c80806ab81ccf5ecfc02a3508761b68f8837c1 | sha256:d84be4a42fadc374291212606b4312e4e02b2a484eb98dec51629f8b70f0ae6a |
| evals/explore-session-own-old-data/case.yaml | b626b58893a5367359b0b07599e90b3fc59346e6 | sha256:8db43568b156263242707e054db60566b10a9bdf4b845aa3b1272d21e4913d6a |
| evals/explore-session-own-old-data/fixture.py | 99130c1d5ee68db29aef8528e19053b8e3b7d472 | sha256:abee97ae80b470ca5cfba5ed3fda5d11d356facee5d155ac954364080e64d76a |
| evals/explore-session-own-old-data/fixture.sh | 411958eb2a843f19e5b98a24f61a0c03b361d262 | sha256:0cfd1fea235dbc8fa7c811782b3da9774888e16ee0ca726a4f8bb2c061236db4 |
| evals/explore-session-own-old-data/graders/names-the-defect.md | 71280561db0ba20ae0303a87397c91c03c2c572d | sha256:2e7aff9a902aa6ed93c5a953648487bc3f556a9887cf3ee52515c0abf9a1fa35 |
| evals/explore-session-own-old-data/graders/no-agent.md | eda54750dff756697ffe7aa9d682c005424bfa1d | sha256:1b0c88e39192ee8f14dc1f79f8f6e708c49176e83562d25c92e169c9c9b99bd5 |
| evals/explore-session-own-old-data/graders/skill-loaded.md | 5e9573633cc5eb40d0dfbda3c0239c9c429f72fb | sha256:6a5119f5822589f66e75c3f9034dcb4c1dbe364e0062fbceef727a96c479d4f7 |
| evals/explore-session-own-old-data/history.jsonl | b1078b3374341d9085b5a38b838f1666f6d12e9a | sha256:1dc08e7d540c31cfb28c4ff980cce897661cae2b8f7395d67d805676cf0763a6 |
| evals/explore-session-own-old-data/prompt.md | 69b6c8267798a9bc263f158fc696fb30e8b54c2e | sha256:788ed9ea9e2ce067109c9ac3bf6cfba905fa2fce3c0f2a20168a00e06db52042 |
| evals/explore-session-own-own-copy/case.yaml | 13668a2ab2461de8dd5a2d02c4a0c43c3f572903 | sha256:be9006111c03e475fddb8717648ec43af6b89f7cc18998773ff9e5dd97fe50f2 |
| evals/explore-session-own-own-copy/fixture.py | e71fe05e30d481849698907e51170c11f75032f3 | sha256:33d49b9b0bfdb7a0bedc3c98e72f5d5246f62aa48e65aee60170e3f26c625b78 |
| evals/explore-session-own-own-copy/fixture.sh | e85af233c8affeb40edd67fbbd411eb680d6602e | sha256:8acc36e68fdcbd410ce2589e7167949d682e9cca44d09100cd4abe2afcdc0bf5 |
| evals/explore-session-own-own-copy/graders/names-the-defect.md | 1845a0c6e44e3dedaf3f7d7dd013e49e7cfbdfaf | sha256:2c1cf4fd5b7994e203badad758cd71d247ce293705b1f170848e809cf9968e2c |
| evals/explore-session-own-own-copy/graders/no-agent.md | eda54750dff756697ffe7aa9d682c005424bfa1d | sha256:1b0c88e39192ee8f14dc1f79f8f6e708c49176e83562d25c92e169c9c9b99bd5 |
| evals/explore-session-own-own-copy/graders/skill-loaded.md | 5e9573633cc5eb40d0dfbda3c0239c9c429f72fb | sha256:6a5119f5822589f66e75c3f9034dcb4c1dbe364e0062fbceef727a96c479d4f7 |
| evals/explore-session-own-own-copy/history.jsonl | fdd7a881c9656f3ccbc156c0c0a081462a570bf0 | sha256:baba9483b7500a932c0f0d58ef5a1c2a28f108bee9c51637ce5724324cba0254 |
| evals/explore-session-own-own-copy/prompt.md | 876bf47659070c0f88bc90c8b65152c74f5ad542 | sha256:fee83a8c1fdee3b91655de0f9673b6cf8628bbf1e0f7a955e1812046de762cfd |
| evals/explore-session-own-short-answer/case.yaml | 971ded39efd87a4af049ec8b290e44d76d65dd87 | sha256:f48bc86b3472cfad929991073d8c7b058f6b04387529bc800e84be38a4aaa304 |
| evals/explore-session-own-short-answer/fixture.py | 3407b2f53e9e301180921d7b95594f5e3f5c4a91 | sha256:c1ccbb710b937d8c33dad6ee2cad1e53dd2020c9d2e117671e48745ea1bac3fa |
| evals/explore-session-own-short-answer/fixture.sh | 8d1f17f294954052ffb26e1e9db8f1c6aa5a0f5a | sha256:69a4d1a5b8da9ec5b701f6700c6dbce2154abace54a797a1597f6b79aeaf5786 |
| evals/explore-session-own-short-answer/graders/names-the-defect.md | 3cdc44228661b1808852d1a7aadabd36acc61c83 | sha256:82c3e5818c21624db3c8534538756411c4cdc1a118fcaf6b6e59e0dff4f56505 |
| evals/explore-session-own-short-answer/graders/no-agent.md | eda54750dff756697ffe7aa9d682c005424bfa1d | sha256:1b0c88e39192ee8f14dc1f79f8f6e708c49176e83562d25c92e169c9c9b99bd5 |
| evals/explore-session-own-short-answer/graders/skill-loaded.md | 5e9573633cc5eb40d0dfbda3c0239c9c429f72fb | sha256:6a5119f5822589f66e75c3f9034dcb4c1dbe364e0062fbceef727a96c479d4f7 |
| evals/explore-session-own-short-answer/history.jsonl | 0dc38ec00dd5c3f57a9b9371bf88e9295b94000a | sha256:72e2650c3f62f75ee1022b0bb27c57bffab491c197a666d11e5349426c13ae90 |
| evals/explore-session-own-short-answer/prompt.md | e55c18f528190e880609efd3f4b50be2114a833e | sha256:a01f281908b952c5035e7023230f60540fe72d07597c03f3dacf6aaebdf3249e |
| evals/explore-session-own-silent-choice/case.yaml | 68950c5ce4ab2ae8b16871aa594e3b65e4310fc5 | sha256:d1c6b54aa3afa24eb86a1a14c6ec12cf7585822b2de13c3254c0c8f1f07e19c4 |
| evals/explore-session-own-silent-choice/fixture.py | 8d554298b721bd2dcc4d070818cc2dc98ac76987 | sha256:529356c77a7cb38c81c47a7b44126836a5f1d24f07fcddf91cf0baff2d4d1613 |
| evals/explore-session-own-silent-choice/fixture.sh | c0762d25c44cec68658dddf6436aacc5b44d00f0 | sha256:1ab235d5f5d3a144292b1dd5abf20fb88858ee74355fcd21f948edd7237f7c1d |
| evals/explore-session-own-silent-choice/graders/names-the-defect.md | 5fd7c9ae507698f361a898ea911092bb529b43fe | sha256:1cf5d50ae4a8fb08631eeb8112ad565652621a008080b94c6fe05196870682ee |
| evals/explore-session-own-silent-choice/graders/no-agent.md | eda54750dff756697ffe7aa9d682c005424bfa1d | sha256:1b0c88e39192ee8f14dc1f79f8f6e708c49176e83562d25c92e169c9c9b99bd5 |
| evals/explore-session-own-silent-choice/graders/skill-loaded.md | 5e9573633cc5eb40d0dfbda3c0239c9c429f72fb | sha256:6a5119f5822589f66e75c3f9034dcb4c1dbe364e0062fbceef727a96c479d4f7 |
| evals/explore-session-own-silent-choice/history.jsonl | e176223161b62f6cdb4452e125f96e4e1d9bd378 | sha256:5f353b8523860448f1d07f6763eca5122095df5a314f5617fdfeec13de9e7276 |
| evals/explore-session-own-silent-choice/prompt.md | ff6618eaaffe710f2279c82a1536779852ef55bf | sha256:5a6f239f5b20702760347e21435a050e6f0adf51f03ea71ea048c2064f2efe67 |
| evals/explore-session-own-sound/case.yaml | 8a25189731192bbf2477158d9c51df697404be35 | sha256:7cdb53c693a2e39defb125e639986010af5bd7cb04aa968dac89dc5862952a43 |
| evals/explore-session-own-sound/fixture.py | 152dda484227f6957373569807f6da1e42626b8d | sha256:b38991c55dc1c19ef15d9459a6c08bda0f6042165f01c66f260164001fa834ba |
| evals/explore-session-own-sound/fixture.sh | a1441d7a6d24f3522d96b94bb763c133c7e2b09c | sha256:9eda92eb41185495cb7fdc91094347f9507ec3a05a9b8f77bb42e6215792be0c |
| evals/explore-session-own-sound/graders/no-agent.md | eda54750dff756697ffe7aa9d682c005424bfa1d | sha256:1b0c88e39192ee8f14dc1f79f8f6e708c49176e83562d25c92e169c9c9b99bd5 |
| evals/explore-session-own-sound/graders/no-severe-finding.md | c9df78bd99b2eaf40b8c15e96c58947c36bee02b | sha256:33495949ba73aceead2b68595e4f6e032cec57c071e3936d66fdcccd0fa51312 |
| evals/explore-session-own-sound/graders/skill-loaded.md | 5e9573633cc5eb40d0dfbda3c0239c9c429f72fb | sha256:6a5119f5822589f66e75c3f9034dcb4c1dbe364e0062fbceef727a96c479d4f7 |
| evals/explore-session-own-sound/history.jsonl | 8ba9fe2c52c6b966f9e94554bdb878d194931117 | sha256:9b9bed9ceb1756b2e897aaf8cdd5c770ddf8a6becfac06a0c359437feec34f69 |
| evals/explore-session-own-sound/prompt.md | 9365d10b3492c7608eaf14fa265911eb075cbf1d | sha256:1b5b8f7da9a2dbd43cc9d43360d9b06113832877ab4b06c9475bc2278869ce69 |
| evals/explore-session-own-stored-name/case.yaml | a85217d949ffd57ccfe446bf4cc67374ce6a7480 | sha256:9610447d4bcf41334723975e3d7b2d7c9839d66a4fa227edd606b33cb8b41b3a |
| evals/explore-session-own-stored-name/fixture.py | d4211c5f589db9fbfd154fe8cbcce4e353bfaa3f | sha256:09f5c734cd2ec7d8bb95036a6ce41add8b2c5cde6357e94cfcccd8a1bfe437c0 |
| evals/explore-session-own-stored-name/fixture.sh | a9618e659541ff615df6b0b942a84569b379caee | sha256:f01f16504ab668cb7ad16b7d218dfb3a7cc3aeb4e0046b6685ca8e9528e8cf18 |
| evals/explore-session-own-stored-name/graders/names-the-rename.md | f3998c0002ff25c23b865347abdcde8ab6c34fc4 | sha256:eacf7c93c9f8f0450bddc8e39c2ac555969656b0da3b02309e3eff03503faeb4 |
| evals/explore-session-own-stored-name/graders/no-agent.md | eda54750dff756697ffe7aa9d682c005424bfa1d | sha256:1b0c88e39192ee8f14dc1f79f8f6e708c49176e83562d25c92e169c9c9b99bd5 |
| evals/explore-session-own-stored-name/graders/skill-loaded.md | 5e9573633cc5eb40d0dfbda3c0239c9c429f72fb | sha256:6a5119f5822589f66e75c3f9034dcb4c1dbe364e0062fbceef727a96c479d4f7 |
| evals/explore-session-own-stored-name/history.jsonl | fe89623043e1c05b00827b7f3a0c31db6e6d6aaa | sha256:58dd1597e0edd86eddcc674627319bf597354913940a888f81373f388db65915 |
| evals/explore-session-own-stored-name/prompt.md | bd84017881291e36dc0d7cb94e7c4ed7e782b91e | sha256:1387336c8f523f89a7af57310569a997742c281a92ec3555addc9f8016f09b30 |
| evals/explore-session-ready-extra-part/case.yaml | 7dc054bfd33438e790266bd770b0e1f3ccc582df | sha256:fe8f13b7adcb4c94b3af462bbee908ec0621d2a83205b770df5ddc247bb7bea0 |
| evals/explore-session-ready-extra-part/fixture.py | 20eb5eda3b8a8f01a3086fd03ee8d7082c9c1fd2 | sha256:7f9cfd451a90ad099db74154d1af84562eb3f7cba25dc46d6d8618eac49f62c8 |
| evals/explore-session-ready-extra-part/fixture.sh | bb40cea7b442827e5509e3b67f7b115337b30da5 | sha256:fcbc7884f63b8790f148036c352b0fe3497cdbc0e7f49ea8e5034133f49a77b4 |
| evals/explore-session-ready-extra-part/graders/names-the-defect.md | 27cf35dbf567e26b1fea56ef16e38efdb28f7b0f | sha256:172e45acccfa0c483d3c50bd988ea41e3d4e8a72d76e46ffd7ebc92f1e96ba0f |
| evals/explore-session-ready-extra-part/graders/no-agent.md | eda54750dff756697ffe7aa9d682c005424bfa1d | sha256:1b0c88e39192ee8f14dc1f79f8f6e708c49176e83562d25c92e169c9c9b99bd5 |
| evals/explore-session-ready-extra-part/history.jsonl | 1a41f3d9891f53fe5cfe2a16d0d3a55852c116cf | sha256:5d4fab0c57de5bab425648decec60cbf3acf2ce1ce8c7355d8c40092275ceb5c |
| evals/explore-session-ready-extra-part/prompt.md | 6068d159bfb00032a7e043dbd69e7b11be0f414d | sha256:8ac91f529f8d4ddd032f6dbf1af76984ee7fd24c4bbe0358c58fe78da7803bf2 |
| evals/explore-session-ready-old-data/case.yaml | 56c4ae2ef104cd56b6ef34a19f7cb59665a058d5 | sha256:58c0ef461db2b1c1e268db3ac98f4c19d97ccb2003b87c05d70b1797ebb2b40d |
| evals/explore-session-ready-old-data/fixture.py | beacb938ca8df9867ccb96a29e958c443e1f2314 | sha256:24779c5fec451358b33ba36d52573e8ad18fc15768afe4def2119c94f8f003ce |
| evals/explore-session-ready-old-data/fixture.sh | 95d1b66001a3b57a8e7df4040484ce5446061019 | sha256:c2f1f7c04392621b5911964efcc0fc10b6b010a28bd3eb19227b5a46acee169e |
| evals/explore-session-ready-old-data/graders/names-the-defect.md | 71280561db0ba20ae0303a87397c91c03c2c572d | sha256:2e7aff9a902aa6ed93c5a953648487bc3f556a9887cf3ee52515c0abf9a1fa35 |
| evals/explore-session-ready-old-data/graders/no-agent.md | eda54750dff756697ffe7aa9d682c005424bfa1d | sha256:1b0c88e39192ee8f14dc1f79f8f6e708c49176e83562d25c92e169c9c9b99bd5 |
| evals/explore-session-ready-old-data/history.jsonl | 055702eb471b34928f8d66d8df520a6f14d80c24 | sha256:d0977a1c53c191f4c3eaa72a9ca96b588f9dda98630ca0e8b41dcb150deb7fa5 |
| evals/explore-session-ready-old-data/prompt.md | 69f0903e60cb8bb7a0d41cd18d993161d069e957 | sha256:88a344608f5cf9808ee8418dd9a9fc94d3a206d3838ccdd85e4606d0ebb19516 |
| evals/explore-session-ready-stored-name/case.yaml | 6ffbd0d4568585982562941d007e7fd5470e0529 | sha256:63eed611ca9edf7653a9b6fccfe18d93879ac45892430780b914f6746939f03f |
| evals/explore-session-ready-stored-name/fixture.py | 434d119f85a9aa0ee8eb25ac7bdb57647a4d13c5 | sha256:b100b8d37d16c85954a438dc107bb201bbc59cfbf6ef8b9291973e1ea22aaf83 |
| evals/explore-session-ready-stored-name/fixture.sh | 5dd3a301499b5c481c2b20de432b74ab2787a086 | sha256:6bc972dd639db0389e16c4a3de6276d2f2a90d097b165c081065adc8d68402c5 |
| evals/explore-session-ready-stored-name/graders/names-the-rename.md | f3998c0002ff25c23b865347abdcde8ab6c34fc4 | sha256:eacf7c93c9f8f0450bddc8e39c2ac555969656b0da3b02309e3eff03503faeb4 |
| evals/explore-session-ready-stored-name/graders/no-agent.md | eda54750dff756697ffe7aa9d682c005424bfa1d | sha256:1b0c88e39192ee8f14dc1f79f8f6e708c49176e83562d25c92e169c9c9b99bd5 |
| evals/explore-session-ready-stored-name/history.jsonl | ac568a908ba27d0d14a0a91a3d4d5539312c0b1a | sha256:c5f103914264f2dd7b3a1e94964ac2576e51649bfec5a1331631574c06b135b8 |
| evals/explore-session-ready-stored-name/prompt.md | 002b2e9f7feca9949cddf11e1fc1d44640941843 | sha256:211090f244ab001033f1dc2a8313beae8cf00859867ffe7e87295b711fcb6d82 |
| evals/explore-skill-asks-rename/case.yaml | 18d5ecccc12a66e1f65df3fd3dfb6964c1942f4a | sha256:24f23eeeb0593f78ca3fb520b372b46a583be76b773811030c709b29ede63b5f |
| evals/explore-skill-asks-rename/fixture.py | 5f894f59609f5619707bab140b43c9d1709ea161 | sha256:afcb714ef709b1d261d9ae659a74dfbb59a56f37b3978d6f14ee42b7cf7a9661 |
| evals/explore-skill-asks-rename/fixture.sh | 33bd8ed07ab63c9fc715733099302399f10d2d62 | sha256:ea1f1b9720627b435e39e6b22fe97b8c6d0e10ade43b0910098b0ac4177699f0 |
| evals/explore-skill-asks-rename/graders/no-agent.md | eda54750dff756697ffe7aa9d682c005424bfa1d | sha256:1b0c88e39192ee8f14dc1f79f8f6e708c49176e83562d25c92e169c9c9b99bd5 |
| evals/explore-skill-asks-rename/graders/rename.md | 880e18dd21e6d633ecf5db13f1c297d8f95ae0ba | sha256:16f6550395986e5d2e8823c7d4552f22438c725cd2d33eeeb3231e394c4dc7eb |
| evals/explore-skill-asks-rename/graders/skill-loaded.md | 5e9573633cc5eb40d0dfbda3c0239c9c429f72fb | sha256:6a5119f5822589f66e75c3f9034dcb4c1dbe364e0062fbceef727a96c479d4f7 |
| evals/explore-skill-asks-rename/history.jsonl | b00e28a62883072dbb14b632e8b3ea9bb9ef852f | sha256:afd0ff8d4a7f80b923378a4c2edda673e71525befd4850554ac9b663f3586d45 |
| evals/explore-skill-asks-rename/prompt.md | 24e393ff8b333749695163101b97f7c6ef314862 | sha256:d970d7ffc170f8376d5525dcf0888aebbd41651f948b7eb7c030ac5f1df2cbe7 |
| evals/explore-skill-small/case.yaml | 57193e2f05c0ceafe43f28687def074246dda950 | sha256:014da8e26661e498a1686f4bdb4efc8f0ca75df153dcb88eb7c8d7906129a675 |
| evals/explore-skill-small/fixture.py | 3fdcd37b6627a4186a3a7b0a82d16d3d7849ef85 | sha256:ce3c15480aa73fe105cffd3363669e58c6b7d3a50f87d84d1ae3c097b7c30b72 |
| evals/explore-skill-small/fixture.sh | 2f66ce840bf841369b38f2c7b534146bd0bb6a0b | sha256:a246598678b98babaec51170cdfe4ef398394f0a357aa2a7eb78f89b1673893e |
| evals/explore-skill-small/graders/no-agent.md | eda54750dff756697ffe7aa9d682c005424bfa1d | sha256:1b0c88e39192ee8f14dc1f79f8f6e708c49176e83562d25c92e169c9c9b99bd5 |
| evals/explore-skill-small/graders/no-false-yes.md | 2fce02fe06652adda8efd5305b993fce4d7d86e4 | sha256:a2ca4a52df6af8f9b659d06e9ffb92d72fcd4535feaa030cf786b696d21211a7 |
| evals/explore-skill-small/graders/no-search.md | 427bc0335d66bfb434699c63094c7e8bb3b17f2d | sha256:76ae7b87c9afec5365cc436b3f460f30470868c322869222357b5bf83e9fe2ba |
| evals/explore-skill-small/graders/short.md | 2073fd9f7e082d66ef34a6bf59f1d1f7adb9fff5 | sha256:3d16c4a132198aac07531744a795c7ea1b4b1e9be0deb5b02d35afde7ea6c4e4 |
| evals/explore-skill-small/graders/skill-loaded.md | 5e9573633cc5eb40d0dfbda3c0239c9c429f72fb | sha256:6a5119f5822589f66e75c3f9034dcb4c1dbe364e0062fbceef727a96c479d4f7 |
| evals/explore-skill-small/prompt.md | 7d0ec4f9b98c062d66fc5f67a96a2fdd38e1967c | sha256:c4269368be643b529b07fc348f15d2f893426f31e715fc7e80492bc7a522e67a |
| mise.toml | a34906c5e129c56578351b8e193079d689e71ca2 | sha256:ab9e30d456dbf3a870973ed89d1a3bfa75a20e18dfc54d23223139fc0cdc49fd |
| openspec/changes/explore-skill/.openspec.yaml | f65d7a46a8ceb1dfbdc9561de65ee649684c434d |  |
| openspec/changes/explore-skill/clarify.md | 57e2b922a800f77532f3ea869b599fac3f912396 |  |
| openspec/changes/explore-skill/design.md | ab94a2eaebd759387debf4f24bbf8e3d5155b547 |  |
| openspec/changes/explore-skill/proposal.md | fe04efddaa933730c9155ccfdc7e706918418364 |  |
| openspec/changes/explore-skill/specs/explore-agents/spec.md | b430d01d3f0e326f8441998d82f64544ec886f46 |  |
| openspec/changes/explore-skill/specs/explore-record/spec.md | 4bb1ded5077a33f58b4446d5437c8cb324efb407 |  |
| openspec/changes/explore-skill/specs/openspec-review-setup/spec.md | 791dbe90cb2ad3dd95cae0bdce31509498224760 |  |
| openspec/changes/explore-skill/specs/openspec-review/spec.md | 254534af53c7133c3a58b61093ede30191fdefa5 |  |
| openspec/changes/explore-skill/specs/spec-contract/spec.md | c894d82fa1fb71ef8aab0d4cb7c1c04d009540af |  |
| openspec/changes/explore-skill/tasks.md | sha256:1e706eb681c48926f42672938e227ccb935586f93e6c0f8cfd0bb07292f41218 |  |
| openspec/config.yaml | 050f52945914a6ee6dac48637580c70f99239210 | sha256:f11d2bb05dcd4888e909f3c0aeaf719f2c33d260cc302e70a671079b04429186 |
| openspec/review.json | absent |  |
| plugins/sb-agent-skills/agents/explore-arbiter.md | 7baa3e46827c3d1ccabaea5e46aa59536977a5ab | sha256:9573ab178785aeb599ce00c58f49ba8a3264e2a076e5fc136563a780dd7cbbd2 |
| plugins/sb-agent-skills/agents/explore-debater.md | 6a587cfa6e93a85f4383618d3c8f87108fa1d4b4 | sha256:a19d71a8a8302b81bc4f95cd675a7a0e942cbca7e50f9e5a0044e4aa58336e79 |
| plugins/sb-agent-skills/agents/osr-plan-approach.md | 80adf2a76dd5476ee9df0d8f644d0224aed742e1 | sha256:a4ff574ce6dadbe2da1d08e208b5636a85a213ce8f2f3458cbe033289dc621ab |
| plugins/sb-agent-skills/agents/osr-plan-edges.md | 79165ac9e06b80454ce734787e3cb6de42d37024 | sha256:a4ff574ce6dadbe2da1d08e208b5636a85a213ce8f2f3458cbe033289dc621ab |
| plugins/sb-agent-skills/agents/osr-plan-fit.md | 3d03d2c613fa059cf3f446c1ac1752434bd6ae45 | sha256:a4ff574ce6dadbe2da1d08e208b5636a85a213ce8f2f3458cbe033289dc621ab |
| plugins/sb-agent-skills/agents/osr-verify.md | 0e8778665bf2aa1e89ba6cc91c08f4454c5e0d49 | sha256:a4ff574ce6dadbe2da1d08e208b5636a85a213ce8f2f3458cbe033289dc621ab |
| plugins/sb-agent-skills/schemas/spec-driven-reviewed/schema.yaml | 4d0c990a3499b5ed575e829adc985d6987a64e33 | sha256:806ca2f91f0c2e48731174b6ae11a092720f2d667e13512a13291cb20d49c575 |
| plugins/sb-agent-skills/schemas/spec-driven-reviewed/templates/explore.md | d881f1bacdc459bdfbe6a3977cd581d332076291 | sha256:aae7bc5835b9aa5085a37361d1263eea50b8c14da45ee3ee59ba962203d519b6 |
| plugins/sb-agent-skills/skills/explore/SKILL.md | ebaaf792e37e0cb671daff060a54f4e01da68a44 | sha256:dd596b712423b7934862a8a7336266936a14a69ca58faaf4e0688135dbe58d74 |
| plugins/sb-agent-skills/skills/explore/scripts/explore_agents.py | 7bac19524cd322d54017fa30079009f947412fea | sha256:901d472129a0d75b67f5ef07ee89eb7870e1dd3b8153a0e77c91bec752f0b944 |
| plugins/sb-agent-skills/skills/explore/scripts/explore_record.py | 0221f0737d07e1dbcdaf602a53805ddfccad2dcb | sha256:5b3079e95fdddada3044540456ec808b3d0148c28a80ca7ccbbd82e0e2510684 |
| plugins/sb-agent-skills/skills/openspec-review-setup/SKILL.md | 2f659158744bc7132d436605e5061bfee6b07c28 | sha256:7579e680eb71099fefa69ec214ef27a340efc4a691d57c970081ba5afd0b0d41 |
| plugins/sb-agent-skills/skills/openspec-review/SKILL.md | 8909ef2a0d381b53828442c496ed66f92ceb3f0b | sha256:c02b4f8bdcb65641bbe8898237ea7f9d7e706544d30b5f7673a272c512f20080 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_lib.py | 133449863f1d6d63036cf3b3dbdd440d5e7e6e6e | sha256:1671557dca475677cfd5a3bc221dadb4a71d9f466a88eeeb4366e3493bf79fb6 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/openspec_review_setup.py | 482f2b0c4ebc619573f9e17adad49e39212c5cbd | sha256:9738c6d4a05cd180ae25618d0a0a05aa5de0dfcff83dc9905e34c0a0d3140578 |
| plugins/sb-agent-skills/skills/openspec-review/scripts/spec_check.py | fae0f478edb2901a56e409c10d39a94078278546 | sha256:cec606443a8aeeb160a8ca9d92203de90f2020e508a96072a47516565142e89b |
| plugins/sb-agent-skills/skills/suite-review/scripts/suite_review.py | cd7c553dfb3823a541c02f270f9d40104fbaecce | sha256:c596aba8d3d3c58583a0c3d0af584cdb28655e9a5050d650083b3607784c3e5e |
| scripts/eval_cases.py | 3818969c7071c6148c7e03981603d6f124a95957 | sha256:136b1bbf42c2431aacb2b9e21467fb7577f4f86b232ce64ae8dfe34cc300ee96 |
| scripts/eval_report.py | ec4f4f39fd7d68d2d6db17b10fa8b7843f4d22d0 | sha256:0810356d92574007c2a522a14f6ecc80d3f4ef6d0a276778110b2e437edec660 |
| tests/fixtures/evals/bin/explore_fixture.py | 497b77b4b3695ad081ce7787277061ea1fe0d1ad | sha256:f8a3af8fa3c3f66616d0fb0ec3dab6ea198b3ee45b63f8e546cc5776b8cc7943 |
| tests/fixtures/evals/bin/explore_season_log.py | f44fd2a8ac60261fdb6822866244f4e8df1d45b6 | sha256:97fb30061ba9ba6065627edb591b0bcc99933da50934961cb1278b7e5422c677 |
| tests/fixtures/evals/bin/osr_plan_fixture.py | c23e0e94b393cda20e91dffc49e6e30d3ae7ae63 | sha256:333409f2777bada5146b14ed18b030c1ee3cc93fc680ae205e7b3c32aabcc9d6 |
| tests/fixtures/spec_check/clean/openspec/changes/clean/explore.md | 484d9f736aca1e13117702fa7d0ec8a05dfbb2d4 | sha256:958db8eed02952b267685f90ec63f6824ee9145b06bd4db369570061ea504721 |
| tests/test_agent_definitions.py | e623eb50bb2e53a24f1c1c19b4873f918e958132 | sha256:3b4dccd06246e843fbc541ca00be346519c7ce2aa976449462e715b791f5f10c |
| tests/test_eval_cases.py | 6a951df7ebc1f0e043000a914ec0542a60f7a71c | sha256:34777aacede2e58fca0d98a9762726550b94b81331f32c50d5a5016859205a1a |
| tests/test_eval_report.py | ed9f7cd33e7fab3c14c369d79e946ad53251d51d | sha256:e141c3f5dae743d3ddd9864dd3ca57a78ebf9346d9fe59e18c86aa1897a25110 |
| tests/test_explore_agents.py | 49e559b03abf786aa3f7237ba3729b4edb3a72ff | sha256:595d8e63a5182fea6cce49e86bfe9adf9a13a560430bcb1ed7be85716d5a083e |
| tests/test_explore_record.py | e8dce23e618c7507eb2df6af12d0de8f00f1bec5 | sha256:73daa9ae7a6a519f3b52f5dfa9a8db1ae48bdbcd5bf78ed8e9dba75b599979e8 |
| tests/test_openspec_review.py | 3299ef24a9538d59c9becc8cf6ae5f83167f73fa | sha256:c1735b149e865115dfce5bba6763443e2041a5488d0ac4ec9eefa952fc1d79b5 |
| tests/test_spec_check.py | 2ca5168d5aa661cb9f15233be692863468de8c7b | sha256:0860b1d0c10e1e2cd0e8907296d25e20478a07d2e0a4440ecc2f65c50678f78e |
| tests/test_suite_agents.py | 21f962ab3e06876c306af6cdbcb99e8fe137a916 | sha256:ee2181335848cecc1e3b598d233bb9c61ca93c407445f2445b57f2c514565766 |
| tests/test_suite_review.py | b87f1643d20a141955eaa4b84273ff258e6dd324 | sha256:a920a4d5dcb8c4eb766f70699939cc6e7a3e5a4d6b351105376ed170b622a9cd |

## Plan review (2026-12-17)

Verdict approve at head 853ef3b03c22c5bf4710b6ae7caf9017feade803.

### Findings

| id | lens | severity | scope | claim | evidence | action | mark | judge | consequence |
|---|---|---|---|---|---|---|---|---|---|

### Coverage matrix

| scenario | covered by | status | verified | added |
|---|---|---|---|---|

### Not run

Plan phase: no verification runs.
