"""Protect the display boundary: source evidence must survive rendering."""
import copy
import importlib.util
from pathlib import Path
import tempfile
import unittest

MODULE = Path(__file__).resolve().parents[1] / 'scripts' / 'render_codex_review.py'


class ReviewCardTests(unittest.TestCase):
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
        for expected in ['HIGH', 'MEDIUM', 'CAUTION', 'Reads configuration', 'High-risk finding remains.', 'a' * 64]:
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
        self.assertIn('Display only', output)

    def test_invalid_identity_or_missing_evidence_is_rejected(self):
        module = self.renderer()
        for field, bad in [('review_id', 'fake'), ('components', []), ('summary', '')]:
            source = self.review()
            source[field] = bad
            with self.subTest(field=field), self.assertRaises(ValueError):
                module.render_html(source)

    def test_reference_gap_and_full_summary_remain_visible(self):
        module = self.renderer()
        source = self.review()
        source['components'][0]['groups'].append({'id': 'SCAN_REVIEW', 'severity': 'MEDIUM',
            'reason': 'reference_missing x6', 'count': 1})
        output = module.render_html(source)
        self.assertIn('reference_missing x6', output)
        self.assertIn('Recommendation: review before deciding.', output)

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


if __name__ == '__main__':
    unittest.main()
