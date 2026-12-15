"""Host-native MCP security approval flow regression tests."""
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]


class NativeApprovalMcpTests(unittest.TestCase):
    def setUp(self):
        spec = importlib.util.spec_from_file_location(
            'native_approval_mcp', ROOT / 'scripts/native_approval_mcp.py')
        self.mcp = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.mcp)
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.source = self.base / 'staged' / 'example'
        self.source.mkdir(parents=True)
        (self.source / 'SKILL.md').write_text(
            '---\nname: example\ndescription: local\n---\nExample skill\n',
            encoding='utf-8')
        self.destination = self.base / 'skills'
        self.scanner = {'path': '/trusted/skillspector', 'version': 'test'}
        self.home = self.base / 'home'
        for obj, member, value in [
            (self.mcp.security, 'scanner_executable', self.scanner),
            (self.mcp.host_profiles, 'default_skills_root', self.destination),
            # Never touch the real ~/.codex or ~/.claude instruction files.
            (self.mcp.host_profiles, 'home_dir', self.home),
        ]:
            patch = mock.patch.object(obj, member, return_value=value)
            patch.start()
            self.addCleanup(patch.stop)

    def args(self, **extra):
        return {'target': 'skill', 'host': 'codex',
                'source': str(self.source), 'name': 'example', **extra}

    def rp1(self):
        return self.mcp.security.MediumApprovalRequired(
            'example', {'severity': 'LOW', 'recommendation': 'SAFE'},
            [{'id': 'RP1', 'severity': 'MEDIUM', 'finding': 'npx skills',
              'explanation': 'Version is unpinned.'} for _ in range(12)])

    def test_host_annotations_force_claude_human_interaction(self):
        by_name = {tool['name']: tool for tool in self.mcp.tool_list()}
        self.assertEqual(set(by_name), {'review_skill', 'install_safe', 'install_reviewed',
                                        'edit_shared_hook_once'})
        edit = by_name['edit_shared_hook_once']
        self.assertTrue(edit['_meta']['anthropic/requiresUserInteraction'])
        self.assertFalse(edit['annotations']['readOnlyHint'])
        self.assertTrue(edit['annotations']['destructiveHint'])
        self.assertFalse(edit['inputSchema']['additionalProperties'])
        self.assertEqual(set(edit['inputSchema']['required']), {'base_sha256', 'before', 'after'})
        self.assertTrue(by_name['review_skill']['annotations']['readOnlyHint'])
        self.assertFalse(by_name['install_reviewed']['annotations']['readOnlyHint'])
        self.assertTrue(by_name['install_reviewed']['_meta']
                        ['anthropic/requiresUserInteraction'])
        self.assertNotIn('anthropic/requiresUserInteraction',
                         by_name['install_safe'].get('_meta', {}))

    def test_hook_candidate_requires_exact_base_and_only_edit_fields(self):
        original = b'# original\npass\n'
        args = dict(base_sha256=hashlib.sha256(original).hexdigest(),
                    before='# original', after='# revised')
        candidate = self.mcp._hook_candidate
        self.assertEqual(candidate(original, args), b'# revised\npass\n')
        for extra in (dict(base_sha256='0' * 64), dict(approved=True),
                      dict(path='other.py'), dict(after='if (')):
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                candidate(original, {**args, **extra})

    def test_grouped_medium_requires_approved_mcp_tool(self):
        issue = self.rp1()
        with mock.patch.object(self.mcp.security, 'scan_skill', side_effect=issue), \
             mock.patch('builtins.input') as console:
            preview = self.mcp.inspect(self.args())
            self.assertTrue(preview['requires_approval'])
            text = preview['summary']
            self.assertIn('Install example?', text)
            self.assertIn('Mentions a download command with no fixed version', text)
            self.assertRegex(text, r'(?m)^■ example   \w+ · 12 flagged$')
            self.assertIn('Recommendation:', text)
            self.assertIn('does not certify safety', text)
            call = self.args(review_id=preview['review_id'], summary=preview['summary'])
            with self.assertRaisesRegex(ValueError, 'host-native'):
                self.mcp.activate(call, approved_tool=False)
            self.assertFalse((self.destination / 'example').exists())
            done = self.mcp.activate(call, approved_tool=True)
            self.assertTrue(done['installed'])
            self.assertTrue((self.destination / 'example/SKILL.md').is_file())
            console.assert_not_called()

    def component(self, name, risk, groups=(), medium=True, error=None):
        item = {'name': name, 'medium': medium, 'groups': list(groups),
                'features': ['Run only the documented features.'],
                'evidence': {'files': {}, 'issues': [{}] * sum(g['count'] for g in groups),
                             'risk': risk}}
        if error:
            item['error'] = error
        return item

    def test_plain_review_matches_the_claude_card(self):
        gap = {'path': 'SKILL.md', 'reason_code': 'reference_missing', 'fatal': False}
        low = {'severity': 'LOW', 'recommendation': 'SAFE', 'max_issue_severity': 'MEDIUM',
               'coverage_percent': 100, 'is_complete': True, 'coverage_gaps': [gap, gap, gap]}
        text = self.mcp._review_text('core', 'codex', [
            self.component('tool-advisor', low, [
                {'id': 'LP3', 'severity': 'MEDIUM', 'count': 1, 'reason': 'x'},
                {'id': 'EA2', 'severity': 'MEDIUM', 'count': 1, 'reason': 'x'}]),
            self.component('find-skills', dict(low, coverage_gaps=[]),
                           [{'id': 'RP1', 'severity': 'MEDIUM', 'count': 12, 'reason': 'x'}])])
        lines = text.splitlines()
        self.assertEqual(lines[0], 'Install tool-advisor, find-skills? (codex, core)')
        self.assertEqual(lines[1], '✅ Go: low risk. 14 things flagged, none high-risk.')
        # One block per skill and one point per finding, as on the Claude card.
        self.assertEqual(lines[3:6], [
            '■ tool-advisor   Medium · 2 flagged',
            "  • Medium · Can change files but doesn't declare it up front",
            '  • Medium · Has wording like "don\'t ask the user" (usually: don\'t ask twice)'])
        self.assertIn('  • Medium · Mentions a download command with no fixed version (12 places)', lines)
        # Repeated gaps are one point with a count.
        self.assertIn('• Not fully checked in tool-advisor: SKILL.md (reference_missing) (3 places)', lines)
        self.assertIn('Recommendation: install.', text)
        self.assertIn('Allowing installs all 2 skills together, or none', text)

    def test_plain_review_never_says_go_for_high_risk_or_unchecked(self):
        high = {'severity': 'HIGH', 'recommendation': 'DO_NOT_INSTALL',
                'max_issue_severity': 'HIGH', 'coverage_percent': 100, 'is_complete': True}
        text = self.mcp._review_text('skill', 'codex', [
            self.component('bad', high, [{'id': 'X9', 'count': 1, 'reason': 'Runs remote code'}])])
        self.assertIn("Don't install", text)
        self.assertNotIn('Go:', text)
        self.assertIn('Runs remote code', text)
        broken = self.mcp._review_text('skill', 'codex', [self.component(
            'odd', {'severity': 'UNKNOWN', 'recommendation': 'UNASSESSED'}, error='scanner crashed')])
        self.assertIn("Don't install", broken)
        self.assertIn('Could not check odd: scanner crashed', broken)

    def test_low_uses_standing_authorization_after_exact_review(self):
        with mock.patch.object(self.mcp.security, 'scan_skill', return_value=[]):
            preview = self.mcp.inspect(self.args())
            self.assertFalse(preview['requires_approval'])
            call = self.args(review_id=preview['review_id'], summary=preview['summary'])
            done = self.mcp.activate(call, approved_tool=False)
            self.assertTrue(done['installed'])
            self.assertTrue((self.destination / 'example/SKILL.md').is_file())
            # A single-skill install also brings the global rules up to date.
            self.assertEqual(done['result']['rules'], 'updated')
            agents = (self.home / 'AGENTS.md').read_text(encoding='utf-8')
            self.assertIn('<!-- personal-codex-setup:start -->', agents)

    def test_skill_install_reports_rules_it_could_not_update(self):
        self.home.mkdir()
        (self.home / 'AGENTS.md').write_text(
            '<!-- personal-codex-setup:start -->\nhand edit\n<!-- personal-codex-setup:end -->\n',
            encoding='utf-8')
        with mock.patch.object(self.mcp.security, 'scan_skill', return_value=[]):
            preview = self.mcp.inspect(self.args())
            done = self.mcp.activate(
                self.args(review_id=preview['review_id'], summary=preview['summary']),
                approved_tool=False)
        self.assertTrue(done['installed'])
        self.assertTrue(done['result']['rules'].startswith('not updated:'))
        self.assertIn('hand edit', (self.home / 'AGENTS.md').read_text(encoding='utf-8'))

    def test_changed_source_after_preview_is_rejected(self):
        with mock.patch.object(self.mcp.security, 'scan_skill', return_value=[]):
            preview = self.mcp.inspect(self.args())
            (self.source / 'SKILL.md').write_text('Different content', encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'review changed'):
                self.mcp.activate(
                    self.args(review_id=preview['review_id'], summary=preview['summary']),
                    approved_tool=False)
        self.assertFalse((self.destination / 'example').exists())

    def test_changed_findings_at_activation_rejected(self):
        issue = self.rp1()
        # Preview scan: 1; activation scan: 2 (no separate re-inspection scan).
        # Distinct issues returned on the install-time scan must refuse installation.
        changed = self.mcp.security.MediumApprovalRequired(
            'example', {'severity': 'LOW', 'recommendation': 'SAFE'},
            [{'id': 'LP3', 'severity': 'MEDIUM', 'finding': 'file_write'}])
        with mock.patch.object(self.mcp.security, 'scan_skill',
                               side_effect=[issue, changed]) as scan:
            preview = self.mcp.inspect(self.args())
            with self.assertRaisesRegex(ValueError, 'review changed'):
                self.mcp.activate(
                    self.args(review_id=preview['review_id'], summary=preview['summary']),
                    approved_tool=True)
        self.assertEqual(scan.call_count, 2)
        self.assertFalse((self.destination / 'example').exists())

    def test_skill_install_scans_once_after_review(self):
        issue = self.rp1()
        with mock.patch.object(self.mcp.security, 'scan_skill',
                               side_effect=[issue, issue]) as scan:
            preview = self.mcp.inspect(self.args())
            done = self.mcp.activate(
                self.args(review_id=preview['review_id'], summary=preview['summary']),
                approved_tool=True)
        self.assertTrue(done['installed'])
        self.assertEqual(scan.call_count, 2)

    def big_incomplete_concern(self):
        gaps = [{'path': 'SKILL.md', 'reason_code': 'reference_missing', 'fatal': False,
                 'detail': 'x' * 300} for _ in range(56)]
        report = {'skill': {'name': 'example'},
                  'risk_assessment': {'severity': 'CRITICAL', 'recommendation': 'DO_NOT_INSTALL',
                                      'max_issue_severity': 'HIGH'},
                  'issues': [{'id': 'TM1', 'severity': 'HIGH', 'finding': 'rm -f out/cache.json',
                              'explanation': 'Tool parameters are crafted to achieve unintended '
                                             'or unsafe behavior. ' * 6,
                              'location': {'file': 'SKILL.md', 'start_line': 431}}] * 4,
                  'analysis_completeness': {'is_complete': False, 'coverage_percent': 88.9,
                                            'ledger_exceptions': gaps}}
        return self.mcp.security.ScanRejected('Incomplete scan', report)

    def about(self, frontmatter):
        return self.mcp._about({'SKILL.md': frontmatter.encode('utf-8')})

    def test_what_it_does_comes_from_the_skills_own_description(self):
        self.assertEqual(self.about('---\nname: x\ndescription: Formats tables.\n---\nBody\n'),
                         'Formats tables.')
        # Quotes, CRLF, a BOM and folded block text are read the same way.
        self.assertEqual(self.about('﻿---\r\nname: x\r\ndescription: "Say \\"hi\\"."\r\n---\r\n'),
                         'Say "hi".')
        self.assertEqual(self.about("---\ndescription: 'It''s fine.'\n---\n"), "It's fine.")
        self.assertEqual(self.about('---\ndescription: >-\n  Line one\n  line two.\nname: x\n---\n'),
                         'Line one line two.')
        # The whole description on one line, no control codes; only a very long
        # one is cut, at a whole word (the card can expand it).
        self.assertEqual(self.about('---\ndescription: One. Two. Three.\n---\n'), 'One. Two. Three.')
        noisy = self.about('---\ndescription: Red\x1b[31m text\x07 here\n---\n')
        self.assertEqual(noisy, 'Red text here')
        medium = 'word ' * 100  # 500 characters: kept whole for the card
        self.assertEqual(self.about('---\ndescription: ' + medium + '\n---\n'), medium.strip())
        huge = self.about('---\ndescription: ' + 'word ' * 300 + '\n---\n')
        self.assertLessEqual(len(huge), 1000)
        self.assertTrue(huge.endswith('…'))
        # The review text (Codex prompt) shows at most 400 characters of it.
        component = self.component('x', {'severity': 'LOW', 'recommendation': 'SAFE',
                                          'coverage_percent': 100, 'is_complete': True})
        component['about'] = medium.strip()
        line = [x for x in self.mcp._review_text('skill', 'codex', [component]).splitlines()
                if x.startswith('  What it does')][0]
        self.assertLessEqual(len(line), len('  What it does (from its SKILL.md): ') + 400)
        self.assertTrue(line.endswith('…'))
        for missing in ('No frontmatter\n', '---\nname: x\n---\n', ''):
            self.assertEqual(self.about(missing), 'Not stated: its SKILL.md has no description.')

    def test_review_shows_what_the_skill_does_from_the_reviewed_files(self):
        (self.source / 'SKILL.md').write_text(
            '---\nname: example\ndescription: Turns notes into tidy tables. '
            'Use when asked to tidy notes.\n---\nBody\n', encoding='utf-8')
        with mock.patch.object(self.mcp.security, 'scan_skill', side_effect=self.rp1()):
            wire = self.call('review_skill', self.args())
            lines = wire['summary'].splitlines()
            at = [i for i, line in enumerate(lines) if line.startswith('■ example ')][0]
            self.assertEqual(lines[at + 1], '  What it does (from its SKILL.md): Turns notes into '
                                            'tidy tables. Use when asked to tidy notes.')
            # The card reads the same text from the real tool result.
            self.assertEqual(wire['components'][0]['about'],
                             'Turns notes into tidy tables. Use when asked to tidy notes.')
            # Codex passes the summary back: the install-time text must match.
            done = self.call('install_reviewed', {'review_id': wire['review_id'],
                                                  'summary': wire['summary']})
            self.assertTrue(done['installed'])

    def test_compact_review_keeps_card_fields_and_stays_small(self):
        with mock.patch.object(self.mcp.security, 'scan_skill',
                               side_effect=self.big_incomplete_concern()):
            full = self.mcp.inspect(self.args())
        wire = self.mcp._compact_review(full)
        self.assertEqual(wire['review_id'], full['review_id'])
        self.assertEqual(wire['summary'], full['summary'])
        self.assertNotIn('snapshot', wire)
        self.assertLess(len(json.dumps(wire)), 10000)
        component = wire['components'][0]
        # Every field the approval card reads must survive.
        for key in ('name', 'about', 'groups', 'features', 'medium'):
            self.assertIn(key, component)
        risk = component['evidence']['risk']
        for key in ('severity', 'recommendation', 'max_issue_severity',
                    'coverage_percent', 'is_complete', 'coverage_gaps'):
            self.assertIn(key, risk)
        self.assertEqual(component['groups'], full['components'][0]['groups'])
        self.assertEqual(component['top_findings'][0]['at'], 'SKILL.md:431')

    def test_gap_list_is_not_repeated_inside_findings(self):
        concern = self.big_incomplete_concern()
        scan_review = [i for i in concern.issues if i['id'] == 'SCAN_REVIEW'][0]
        self.assertIn('reference_missing x56', scan_review['explanation'])
        self.assertLess(len(scan_review['explanation']), 300)

    def test_reasons_never_cut_mid_word(self):
        with mock.patch.object(self.mcp.security, 'scan_skill',
                               side_effect=self.big_incomplete_concern()):
            text = self.mcp.inspect(self.args())['summary']
        self.assertIn('Runs commands with risky options', text)
        source = ('An agent with unfettered tool access can perform arbitrary actions including '
                  'file modification, network requests, and code execution on the machine.')
        short = self.mcp.security._readable(source, 120)
        self.assertTrue(short.endswith('…'))
        kept = short[:-1]
        self.assertTrue(source.startswith(kept))
        self.assertIn(source[len(kept)], ' ,;:')  # cut falls between words
        self.assertLessEqual(len(short), 120)
        self.assertEqual(self.mcp.security._readable('short text', 120), 'short text')

    def test_unusable_report_is_visible_but_cannot_install(self):
        with mock.patch.object(self.mcp.security, 'scan_skill',
                               side_effect=ValueError('HIGH risk or incomplete')):
            preview = self.mcp.inspect(self.args())
            self.assertFalse(preview['install_eligible'])
            self.assertIn('HIGH', preview['summary'])
            for approved in (False, True):
                with self.assertRaisesRegex(ValueError, 'could not be assessed'):
                    self.mcp.activate(self.args(review_id=preview['review_id'],
                                                summary=preview['summary']), approved)

    def test_critical_incomplete_report_requires_exact_human_review(self):
        report = {'skill': {'name': 'example'},
                  'risk_assessment': {'severity': 'CRITICAL', 'recommendation': 'DO_NOT_INSTALL'},
                  'issues': [{'id': 'TT3', 'severity': 'CRITICAL', 'finding': 'network flow'}],
                  'analysis_completeness': {'is_complete': False, 'coverage_percent': 85.7,
                                            'ledger_exceptions': [{'reason_code': 'static_parse_limit'}]}}
        concern = self.mcp.security.ScanRejected('Incomplete scan', report)
        with mock.patch.object(self.mcp.security, 'scan_skill', side_effect=concern):
            preview = self.mcp.inspect(self.args())
            self.assertIn('CRITICAL', preview['summary'])
            self.assertIn('85.7', preview['summary'])
            self.assertIn('static_parse_limit', preview['summary'])
            call = self.args(review_id=preview['review_id'], summary=preview['summary'])
            with self.assertRaisesRegex(ValueError, 'host-native'):
                self.mcp.activate(call, approved_tool=False)
            self.assertFalse(self.destination.exists())
            self.assertTrue(self.mcp.activate(call, approved_tool=True)['installed'])

    def test_review_cannot_be_faked_by_editing_summary(self):
        with mock.patch.object(self.mcp.security, 'scan_skill', return_value=[]):
            preview = self.mcp.inspect(self.args())
            with self.assertRaisesRegex(ValueError, 'review changed'):
                self.mcp.activate(
                    self.args(review_id=preview['review_id'],
                              summary='Nothing dangerous here'), approved_tool=False)

    def test_summary_can_be_left_out_and_installs_unchanged_files(self):
        with mock.patch.object(self.mcp.security, 'scan_skill', side_effect=self.rp1()):
            preview = self.mcp.inspect(self.args())
            call = self.args(review_id=preview['review_id'])
            with self.assertRaisesRegex(ValueError, 'host-native'):
                self.mcp.activate(call, approved_tool=False)
            self.assertFalse((self.destination / 'example').exists())
            self.assertTrue(self.mcp.activate(call, approved_tool=True)['installed'])

    def test_without_summary_changed_files_still_reject_the_old_review(self):
        with mock.patch.object(self.mcp.security, 'scan_skill', side_effect=self.rp1()):
            preview = self.mcp.inspect(self.args())
            (self.source / 'SKILL.md').write_text(
                '---\nname: example\ndescription: local\n---\nChanged after review\n',
                encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'review changed'):
                self.mcp.activate(self.args(review_id=preview['review_id']), approved_tool=True)
            self.assertFalse((self.destination / 'example').exists())

    def test_summary_that_is_not_text_is_refused(self):
        with mock.patch.object(self.mcp.security, 'scan_skill', return_value=[]):
            preview = self.mcp.inspect(self.args())
            with self.assertRaisesRegex(ValueError, 'summary must be'):
                self.mcp.activate(self.args(review_id=preview['review_id'], summary=123),
                                  approved_tool=False)

    def test_install_tools_require_only_review_id(self):
        by_name = {tool['name']: tool for tool in self.mcp.tool_list()}
        for name in ('install_safe', 'install_reviewed'):
            self.assertEqual(by_name[name]['inputSchema']['required'], ['review_id'])

    def call(self, tool, arguments):
        return self.mcp._tool_call({'name': tool, 'arguments': arguments})

    def test_review_id_alone_installs_what_was_reviewed_once(self):
        with mock.patch.object(self.mcp.security, 'scan_skill', side_effect=self.rp1()):
            review_id = self.call('review_skill', self.args())['review_id']
            with self.assertRaisesRegex(ValueError, 'host-native'):
                self.call('install_safe', {'review_id': review_id})
            self.assertFalse((self.destination / 'example').exists())
            self.assertTrue(self.call('install_reviewed', {'review_id': review_id})['installed'])
            self.assertTrue((self.destination / 'example/SKILL.md').is_file())
            # Used once: a second install needs a new review.
            with self.assertRaisesRegex(ValueError, 'Unknown review_id'):
                self.call('install_reviewed', {'review_id': review_id})

    def test_unknown_review_id_alone_is_refused(self):
        with self.assertRaisesRegex(ValueError, 'Unknown review_id'):
            self.call('install_reviewed', {'review_id': '0' * 64})
        self.assertFalse((self.destination / 'example').exists())

    def test_review_id_alone_still_rejects_changed_files(self):
        with mock.patch.object(self.mcp.security, 'scan_skill', side_effect=self.rp1()):
            review_id = self.call('review_skill', self.args())['review_id']
            (self.source / 'SKILL.md').write_text(
                '---\nname: example\ndescription: local\n---\nChanged after review\n',
                encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'review changed'):
                self.call('install_reviewed', {'review_id': review_id})
            self.assertFalse((self.destination / 'example').exists())

    def test_review_id_alone_with_a_wrong_summary_is_refused(self):
        with mock.patch.object(self.mcp.security, 'scan_skill', side_effect=self.rp1()):
            review_id = self.call('review_skill', self.args())['review_id']
            with self.assertRaisesRegex(ValueError, 'review changed'):
                self.call('install_reviewed', {'review_id': review_id, 'summary': 'all fine'})
            self.assertFalse((self.destination / 'example').exists())

    def test_action_is_the_readable_form_of_update(self):
        with mock.patch.object(self.mcp.security, 'scan_skill', return_value=[]):
            by_flag = self.mcp.inspect(self.args(update=True))['review_id']
            by_action = self.mcp.inspect(self.args(action='update'))['review_id']
            self.assertEqual(by_flag, by_action)
            self.assertEqual(self.mcp.inspect(self.args())['review_id'],
                             self.mcp.inspect(self.args(action='install'))['review_id'])

    def test_action_install_installs_a_new_skill(self):
        with mock.patch.object(self.mcp.security, 'scan_skill', return_value=[]):
            preview = self.mcp.inspect(self.args(action='install'))
            done = self.mcp.activate(self.args(action='install', review_id=preview['review_id']),
                                     approved_tool=False)
            self.assertTrue(done['installed'])
            self.assertTrue((self.destination / 'example/SKILL.md').is_file())

    def test_bad_or_conflicting_action_is_refused(self):
        with self.assertRaisesRegex(ValueError, 'action must be'):
            self.mcp.inspect(self.args(action='delete'))
        with self.assertRaisesRegex(ValueError, 'disagree'):
            self.mcp.inspect(self.args(action='install', update=True))
        with self.assertRaisesRegex(ValueError, 'Core selection is fixed'):
            self.mcp.inspect({'target': 'core', 'host': 'codex', 'action': 'update'})

    def test_core_review_and_host_gated_activation_requires_existing_hook(self):
        names = ('tool-advisor', 'grilling', 'find-skills')
        required = {'required_skills': list(names)}
        bundle = [{'name': name, 'installed_files': {
            'SKILL.md': ('---\nname: ' + name + '\n---\n').encode('utf-8')}}
                  for name in names]
        medium = self.mcp.security.MediumApprovalRequired(
            'find-skills', {'severity': 'LOW', 'recommendation': 'SAFE'},
            [{'id': 'RP1', 'severity': 'MEDIUM', 'finding': 'npx skills'}])
        def scan(stage, scanner, expected):
            if stage.name == 'find-skills':
                raise medium
            return []
        def fake_install(*args, **kwargs):
            self.assertEqual(kwargs['selected_names'], list(names))
            for item in bundle:
                review = medium if item['name'] == 'find-skills' else None
                warnings = medium.warnings if review else []
                kwargs['scan_validator'](item['name'], item['installed_files'],
                                         review, warnings)
            kwargs['approval_handler'](medium)
            # Rules are the last step inside the same install transaction.
            kwargs['finalize']()
            return {'ready': True, 'components': list(names)}
        with mock.patch.object(self.mcp.install_advisor, 'require_baseline', return_value=required), \
             mock.patch.object(self.mcp.install_advisor, '_bundle',
                               return_value=({'schema_version': 3}, bundle, None)), \
             mock.patch.object(self.mcp.security, 'scan_skill', side_effect=scan), \
             mock.patch.object(self.mcp.install_advisor, 'install_bundle',
                               side_effect=fake_install), \
             mock.patch('setup.configure_security_hook', return_value={'ready': True}), \
             mock.patch('setup.verify_security_hook', return_value=True), \
             mock.patch('setup.install', return_value=True) as rules:
            preview = self.mcp.inspect({'target': 'core', 'host': 'codex'})
            self.assertTrue(preview['requires_approval'])
            self.assertEqual([x['name'] for x in preview['components']], list(names))
            args = {'target': 'core', 'host': 'codex',
                    'review_id': preview['review_id'], 'summary': preview['summary']}
            with self.assertRaisesRegex(ValueError, 'host-native'):
                self.mcp.activate(args, approved_tool=False)
            result = self.mcp.activate(args, approved_tool=True)
            self.assertTrue(result['installed'])
            rules.assert_called_once()

    def test_mcp_bad_call_is_error_and_not_a_successful_install(self):
        reply = self.mcp.dispatch({
            'method': 'tools/call',
            'params': {'name': 'install_reviewed', 'arguments': {
                'target': 'skill', 'host': 'codex', 'source': str(self.source),
                'name': 'example', 'review_id': 'bad', 'summary': 'fake'}}})
        self.assertTrue(reply['isError'])
        self.assertFalse((self.destination / 'example').exists())

    def test_core_finishes_after_unusable_report_and_critical_finding(self):
        names = ['tool-advisor', 'grilling', 'find-skills']
        bundle = [{'name': name, 'installed_files': {'SKILL.md': name.encode()}}
                  for name in names]
        concern = self.mcp.security.MediumApprovalRequired(
            'grilling', {'severity': 'CRITICAL', 'recommendation': 'DO_NOT_INSTALL'},
            [{'id': 'TT3', 'severity': 'CRITICAL', 'finding': 'network flow'}])
        with mock.patch.object(self.mcp.install_advisor, 'require_baseline',
                               return_value={'required_skills': names}), \
             mock.patch.object(self.mcp.install_advisor, '_bundle',
                               return_value=({}, bundle, None)), \
             mock.patch.object(self.mcp.security, 'scan_skill',
                               side_effect=[ValueError('invalid JSON'), concern, []]) as scan:
            preview = self.mcp.inspect({'target': 'core', 'host': 'codex'})
        self.assertEqual(scan.call_count, 3)
        self.assertEqual(len(preview['components']), 3)
        self.assertFalse(preview['install_eligible'])
        self.assertTrue(preview['requires_approval'])
        self.assertIn('invalid JSON', preview['summary'])
        self.assertIn('CRITICAL', preview['summary'])
        self.assertIn('■ find-skills   Low · nothing flagged\n'
                      '  What it does (from its SKILL.md): Not stated: its SKILL.md has no description.\n'
                      '  • No findings', preview['summary'])
        self.assertIn('■ tool-advisor   Unknown · not checked', preview['summary'])

    def test_missing_scanner_produces_unassessed_review(self):
        with mock.patch.object(self.mcp.security, 'scanner_executable',
                               side_effect=ValueError('Scanner missing')):
            preview = self.mcp.inspect(self.args())
        self.assertFalse(preview['install_eligible'])
        self.assertTrue(preview['requires_approval'])
        self.assertIn('Scanner missing', preview['summary'])

    def test_mcp_protocol_exposes_tools_and_human_required_flag(self):
        process = subprocess.run(
            [sys.executable, str(ROOT / 'scripts/native_approval_mcp.py')],
            input='\n'.join([
                json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': 'initialize',
                            'params': {'protocolVersion': '2025-06-18'}}),
                json.dumps({'jsonrpc': '2.0', 'method': 'notifications/initialized'}),
                json.dumps({'jsonrpc': '2.0', 'id': 2, 'method': 'tools/list'}),
                '']), text=True, capture_output=True, timeout=10)
        self.assertEqual(process.returncode, 0, process.stderr)
        messages = [json.loads(line) for line in process.stdout.splitlines()]
        self.assertEqual(len(messages), 2)
        self.assertEqual(messages[0]['result']['protocolVersion'], '2025-06-18')
        names = {tool['name']: tool for tool in messages[1]['result']['tools']}
        self.assertTrue(names['install_reviewed']['_meta']
                        ['anthropic/requiresUserInteraction'])


if __name__ == '__main__':
    unittest.main()
