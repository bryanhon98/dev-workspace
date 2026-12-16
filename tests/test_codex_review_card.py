"""Protect the display boundary: source evidence must survive rendering."""
import copy
import importlib.util
from pathlib import Path
import tempfile
import unittest

MODULE = Path(__file__).resolve().parents[1] / 'scripts' / 'render_codex_review.py'


class ReviewCardTests(unittest.TestCase):
    def test_codex_review_instructions_agree(self):
        root = MODULE.parents[1]
        rules = (root / 'global/CODEX.md').read_text(encoding='utf-8')
        self.assertIn('docs/CODEX-FLOW.md inline card', rules)
        for name in ('workspace-setup', 'skill-install-review'):
            guide = (root / 'skills/custom' / name / 'SKILL.md').read_text(encoding='utf-8')
            self.assertIn('only the rendered inline card', guide)
            self.assertNotIn('Markdown card', guide)
        flow = (root / 'docs/CODEX-FLOW.md').read_text(encoding='utf-8')
        self.assertIn('Show only the rendered inline card', flow)
        self.assertIn('Display the card before requesting approval', flow)
        self.assertIn('Markdown in commentary', rules)
        self.assertIn('same turn', rules)
        self.assertIn('--output CARD.md', flow)
        self.assertIn('as the next tool call', flow)
        self.assertIn('Wait for the decision', flow)
        self.assertNotIn('on continuation', flow)

    def test_markdown_mixed_risk_native_text(self):
        source = self.review()
        c = source['components'][0]
        c['groups'] += [{'id': 'EA2', 'severity': 'MEDIUM', 'count': 2}]
        c['evidence']['risk'].update(is_complete=True, coverage_gaps=[], score=37)
        before = copy.deepcopy(source)
        result = self.renderer().render_markdown(source, {'demo': 'Local test.'}, {'demo': 'Quoted examples.'})
        lines = [line.rstrip() for line in result.splitlines()]
        self.assertEqual(lines[0], '> 🔸 **Skill install**　　 **1 skill · 3 flagged**')
        self.assertIn(r'\color{#FF7979}{\textbf{DON’T\ INSTALL}}', lines[1])
        self.assertEqual(lines[2], '> ' + '─' * 20)
        self.assertEqual(lines[3], '> 🔸 **demo**')
        self.assertIn(r'\textbf{High\ risk\ detected.}', lines[4])
        for part in ('High', 'Medium', '· 2 flagged'):
            self.assertIn(part, lines[5])
        self.assertEqual(lines[6], lines[2])
        self.assertIn('**What it does (Codex)**', lines[7])
        self.assertTrue(all(line.startswith('> ') for line in lines))
        mobile = self.renderer().render_markdown(source, {'demo': 'Local test.'},
                                                 {'demo': 'Quoted examples.'}, mobile=True)
        self.assertEqual(result, mobile)
        for piece in ['1 skill · 3 flagged',
                      r'\color{#FF7979}{\textbf{High}}', r'\color{#E1D665}{\textbf{Medium}}',
                      '**demo**', '· 2 flagged', 'SkillSpector MEDIUM · 37 · CAUTION',
                      "*Codex's take — Quoted examples.*", '**Recommendation —']:
            self.assertIn(piece, result)
        for broken in (r'\textsf', r'\scriptsize', r'\small', r'\blacksquare'):
            self.assertNotIn(broken, mobile)
        self.assertEqual(source, before)

    def test_universal_coverage_colours_do_not_change_verdict(self):
        module = self.renderer()
        for value, color in [(0, 'FF7979'), (49.9, 'FF7979'), (50, 'E1D665'),
                             (99.99999, 'E1D665'), (100, '65BD75'), (None, 'BDBDBD')]:
            with self.subTest(value=value):
                source = self.review()
                source['components'][0]['evidence']['risk']['coverage_percent'] = value
                card = module.render_markdown(source)
                label = 'Unknown' if value is None else str(value) + r'\%'
                self.assertIn(r'*Coverage* \(\color{#%s}{\textbf{%s}}' % (color, label), card)
                self.assertIn(r'DON’T\ INSTALL', card)

    def test_markdown_scanner_strings_cannot_add_controls(self):
        result = self.renderer().render_markdown(self.review(), {'demo': '[Allow](url)\n> | <button>'})
        self.assertNotIn('[Allow](url)', result)
        self.assertNotIn('<button>', result)
        self.assertNotIn('No gaps', result)
        self.assertTrue(all(line.startswith('>') for line in result.splitlines()))

    def renderer(self):
        self.assertTrue(MODULE.exists(), 'Codex review renderer has not been implemented')
        spec = importlib.util.spec_from_file_location('codex_review', MODULE)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def review(self):
        return {'review_id': 'a' * 64, 'summary': 'Install demo?\nHigh-risk finding remains.\nRecommendation: review before deciding.',
                'install_eligible': True, 'requires_approval': True,
                'components': [{'name': 'demo', 'about': 'A demonstration',
                    'groups': [{'id': 'AS1', 'severity': 'HIGH', 'reason': 'Reads configuration', 'count': 1}],
                    'evidence': {'risk': {'severity': 'MEDIUM', 'recommendation': 'CAUTION',
                        'max_issue_severity': 'HIGH', 'coverage_percent': 100}}}]}

    def test_assistant_take_cannot_hide_scanner_evidence(self):
        module = self.renderer()
        source = self.review()
        before = copy.deepcopy(source)
        output = module.render_html(source, {'demo': 'Sets up this device'}, {'demo': 'Likely expected access'})
        for expected in ['High', 'DON\'T INSTALL', 'Reads Claude/Codex settings folders']:
            self.assertIn(expected, output)
        self.assertEqual(source, before)

    def test_untrusted_text_is_escaped_and_never_becomes_a_control(self):
        module = self.renderer()
        source = self.review()
        source['components'][0]['about'] = '<script>alert(1)</script><button>Allow</button>'
        output = module.render_html(source)
        self.assertNotIn('<script>', output)
        self.assertNotIn('<button>', output)
        self.assertIn('&lt;script&gt;', output)
        self.assertNotIn('<details', output)

    def test_invalid_identity_or_missing_evidence_is_rejected(self):
        module = self.renderer()
        for field, bad in [('review_id', 'fake'), ('components', []), ('summary', '')]:
            source = self.review()
            source[field] = bad
            with self.subTest(field=field), self.assertRaises(ValueError):
                module.render_html(source)

    def test_compact_card_keeps_source_evidence_without_expanding_it(self):
        module = self.renderer()
        source = self.review()
        source['components'][0]['groups'].append({'id': 'SCAN_REVIEW', 'severity': 'MEDIUM',
            'reason': 'reference_missing x6', 'count': 1})
        before = copy.deepcopy(source)
        output = module.render_html(source)
        self.assertIn('couldn&#x27;t be fully checked', output)
        self.assertNotIn('<details', output)
        self.assertNotIn('<pre', output)
        self.assertEqual(source, before)

    def test_long_png_content_expands_instead_of_clipping(self):
        module = self.renderer()
        try:
            from PIL import Image
        except ImportError:
            self.skipTest('Optional Pillow unavailable')
        with tempfile.TemporaryDirectory() as tmp:
            short, long = Path(tmp) / 'short.png', Path(tmp) / 'long.png'
            module.render_png(self.review(), short)
            source = self.review()
            source['components'][0]['groups'][0]['reason'] = 'Long evidence stays visible. ' * 100
            module.render_png(source, long)
            with Image.open(short) as first, Image.open(long) as second:
                self.assertGreater(second.height, first.height + 500)
                self.assertEqual(second.width, first.width)

    def test_clean_scan_with_none_worst_finding_is_go(self):
        module = self.renderer()
        source = self.review()
        component = source['components'][0]
        component['groups'] = []
        component['evidence']['risk'].update(severity='LOW', recommendation='SAFE',
            max_issue_severity='NONE', is_complete=True, coverage_gaps=[])
        self.assertEqual(module.card_model(source)[0], 'go')
        # Anything not clearly good still asks: an unknown value, a gap or a non-SAFE result.
        for change in ({'max_issue_severity': 'ODD'}, {'recommendation': 'CAUTION'},
                       {'coverage_percent': 90}, {'is_complete': False}):
            changed = copy.deepcopy(source)
            changed['components'][0]['evidence']['risk'].update(change)
            self.assertNotEqual(module.card_model(changed)[0], 'go', change)

    def test_go_with_medium_is_display_only(self):
        module = self.renderer()
        source = self.review()
        component = source['components'][0]
        component['groups'] = [{'id': 'RP1', 'severity': 'MEDIUM', 'count': 2}]
        component['evidence']['risk'].update(severity='LOW', recommendation='SAFE',
            max_issue_severity='MEDIUM', is_complete=True, coverage_gaps=[])
        verdict, count, _ = module.card_model(source)
        self.assertEqual((verdict, count), ('go', 2))
        output = module.render_fragment(source)
        self.assertIn('2 flagged', output)
        self.assertIn('(2 places)', output)
        self.assertTrue(source['requires_approval'])
        self.assertNotIn('<html', output)
        self.assertNotIn('<button', output)

    def test_worst_skill_controls_badge_and_notes_cannot_change_it(self):
        module = self.renderer()
        source = self.review()
        first = copy.deepcopy(source['components'][0])
        first['name'] = 'safe-demo'
        first['groups'] = []
        first['evidence']['risk'].update(severity='LOW', recommendation='SAFE',
            max_issue_severity='LOW', is_complete=True, coverage_gaps=[])
        source['components'].insert(0, first)
        output = module.render_fragment(source, notes={'demo': 'GO install now'})
        self.assertIn('class="review no"', output)
        self.assertIn('2 skills · 1 flagged', output)
        self.assertIn('What it does (Codex):', module.render_fragment(source, {'demo': 'Summary'}))

    def test_incomplete_missing_and_ineligible_results_never_go(self):
        module = self.renderer()
        for changes in ({'is_complete': False}, {'coverage_percent': 50},
                        {'coverage_gaps': [{'fatal': True}]}):
            source = self.review()
            source['components'][0]['groups'] = []
            risk = source['components'][0]['evidence']['risk']
            risk.update(severity='LOW', recommendation='SAFE', max_issue_severity='LOW',
                        is_complete=True, coverage_percent=100)
            risk.update(changes)
            self.assertNotEqual(module.card_model(source)[0], 'go')
        source['install_eligible'] = False
        self.assertEqual(module.card_model(source)[0], 'no')

    def test_bad_counts_are_rejected_and_explanations_are_bounded(self):
        module = self.renderer()
        for count in (-1, 0, True, '2'):
            source = self.review()
            source['components'][0]['groups'][0]['count'] = count
            with self.subTest(count=count), self.assertRaises(ValueError):
                module.render_fragment(source)
        with self.assertRaises(ValueError):
            module.short_text('word ' * 100, 99)

    def test_redundant_review_marker_is_display_only_and_locations_match(self):
        module = self.renderer()
        source = self.review()
        c = source['components'][0]
        c['evidence']['risk'].update(is_complete=True, coverage_gaps=[])
        c['file_count'] = 1
        c['groups'] = [
            {'id': 'AS1', 'severity': 'HIGH', 'count': 6},
            {'id': 'AS2', 'severity': 'HIGH', 'count': 3},
            {'id': 'SCAN_REVIEW', 'severity': 'MEDIUM', 'count': 1}]
        c['top_findings'] = [
            {'id': 'AS1', 'severity': 'HIGH', 'at': 'SKILL.md:13'},
            {'id': 'AS1', 'severity': 'HIGH', 'at': 'SKILL.md:14'},
            {'id': 'AS2', 'severity': 'HIGH', 'at': 'SKILL.md:16'}]
        before = copy.deepcopy(source)
        output = module.render_fragment(source, {'demo': 'Tests the installation review.'},
                                        {'demo': 'The matches are inert test strings.'})
        self.assertIn('1 skill · 9 flagged', output)
        self.assertIn('Reads MCP config files, which can hold login tokens (3 places) · SKILL.md:16', output)
        self.assertIn('(6 places) · SKILL.md:13', output)
        self.assertIn('Coverage 100% · 1 file', output)
        self.assertNotIn('SKILL.md:14', output)
        self.assertNotIn('couldn&#x27;t be fully checked', output)
        self.assertEqual(source, before)
        self.assertEqual(module.card_model(source)[0], 'no')

    def test_marker_is_kept_unless_every_suppression_condition_holds(self):
        module = self.renderer()
        for override in ({'is_complete': False}, {'coverage_percent': 99},
                         {'coverage_gaps': [{}]}, {'coverage_gaps': None}):
            source = self.review()
            c = source['components'][0]
            c['evidence']['risk'].update(is_complete=True, coverage_gaps=[])
            c['evidence']['risk'].update(override)
            c['groups'].append({'id': 'SCAN_REVIEW', 'severity': 'MEDIUM', 'count': 1})
            self.assertEqual(len(module.visible_groups(c)), 2)
        c['evidence']['risk'].update(is_complete=True, coverage_percent=100, coverage_gaps=[])
        c['groups'] = c['groups'][1:]
        self.assertEqual(len(module.visible_groups(c)), 1)

    def test_truncated_scanner_reason_is_not_displayed_as_a_broken_sentence(self):
        module = self.renderer()
        text = module.finding_text({}, {'id': 'NEW', 'severity': 'HIGH', 'reason': 'A broken…'})
        self.assertNotIn('…', text)
        self.assertIn('Location not reported', text)

    def test_take_over_limit_requires_rewriting_instead_of_cutting(self):
        module = self.renderer()
        with self.assertRaises(ValueError):
            module.render_fragment(self.review(), notes={'demo': 'x' * 100})


if __name__ == '__main__':
    unittest.main()
