"""The saved watch skill recovers from an overloaded Gemini model and never hides a model change."""
import contextlib
import io
import json
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = Path(os.environ.get('WATCH_SCRIPTS') or ROOT / 'skills/external/bradautomates/watch/scripts')
KEY = 'unit-test-key'
MAIN, BACKUP = 'gemini-3.7-flash', 'gemini-3.5-flash-lite'


class WatchGeminiRecovery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        names = {p.stem for p in SCRIPTS.glob('*.py')}
        cls.saved = {n: sys.modules.pop(n) for n in names if n in sys.modules}
        cls.names = names
        sys.path.insert(0, str(SCRIPTS))
        import config, gemini, watch  # noqa: E401
        cls.config, cls.gemini, cls.watch = config, gemini, watch

    @classmethod
    def tearDownClass(cls):
        sys.path.remove(str(SCRIPTS))
        for name in cls.names:
            sys.modules.pop(name, None)
        sys.modules.update(cls.saved)

    def setUp(self):
        self.asked, self.slept, self.logged = [], [], []
        # No test may read the real settings file, wait, or reach the network.
        env = {k: v for k, v in os.environ.items() if not k.startswith('WATCH_') and k != 'GEMINI_API_KEY'}
        for patch in (mock.patch.dict(os.environ, env, clear=True),
                      mock.patch.object(self.config, 'read_env_file', lambda *a, **k: {}),
                      mock.patch.object(self.gemini.time, 'sleep', self.slept.append),
                      mock.patch.object(self.gemini, 'urlopen', side_effect=AssertionError('network used'))):
            patch.start()
            self.addCleanup(patch.stop)

    def replies(self, *outcomes):
        """Each outcome is an HTTP status to fail with, or the text of a good answer."""
        queue = list(outcomes)

        def call(method, url, key, *, data=None, headers=None, timeout=60.0):
            self.asked.append(json.loads(data)['model'])
            outcome = queue.pop(0)
            if isinstance(outcome, int):
                category = {429: 'quota', 401: 'auth', 400: 'rejected'}.get(outcome, 'service')
                raise self.gemini._fail(category, f'HTTP {outcome}: refused {key}', key)
            step = {'type': 'model_output', 'content': [{'type': 'text', 'text': outcome}]}
            return 200, {}, json.dumps({'steps': [step], 'usage': {'total_tokens': 5}}).encode()

        patch = mock.patch.object(self.gemini, '_call', call)
        patch.start()
        self.addCleanup(patch.stop)

    def recover(self, models=(MAIN, BACKUP), **options):
        return self.gemini.ask_with_recovery({'uri': 'https://g/files/a'}, 'q', models=models, key=KEY,
                                             log=self.logged.append, **options)

    def test_defaults(self):
        settings = self.config.get_config()
        self.assertEqual(settings['gemini_model'], MAIN)
        self.assertEqual(settings['gemini_fallback_models'], [BACKUP])
        self.assertEqual(settings['gemini_retries'], 2)

    def test_settings_can_change_or_disable_recovery(self):
        with mock.patch.dict(os.environ, {'WATCH_GEMINI_FALLBACK_MODELS': '', 'WATCH_GEMINI_RETRIES': '0'}):
            settings = self.config.get_config()
        self.assertEqual((settings['gemini_fallback_models'], settings['gemini_retries']), ([], 0))
        for bad in ('-1', '11', 'two'):
            with mock.patch.dict(os.environ, {'WATCH_GEMINI_RETRIES': bad}), \
                    self.assertRaisesRegex(self.config.ConfigError, 'WATCH_GEMINI_RETRIES'):
                self.config.get_config()

    def test_short_overload_is_retried_on_the_same_model(self):
        self.replies(503, 503, 'Recovered.')
        result = self.recover()
        self.assertEqual((result['text'], result['model'], result['failed_models']), ('Recovered.', MAIN, []))
        self.assertEqual((self.asked, self.slept), ([MAIN] * 3, [5.0, 15.0]))

    def test_lasting_overload_moves_to_the_backup_and_says_so(self):
        self.replies(503, 503, 503, 'From backup.')
        result = self.recover()
        self.assertEqual(self.asked, [MAIN] * 3 + [BACKUP])
        self.assertEqual(result['model'], BACKUP)
        self.assertEqual(result['failed_models'], [f'{MAIN} (HTTP 503, 3 attempts)'])
        self.assertTrue(any(f'asking {BACKUP} instead' in line for line in self.logged))

    def test_used_up_quota_moves_on_without_waiting(self):
        self.replies(429, 'ok')
        self.assertEqual(self.recover()['model'], BACKUP)
        self.assertEqual(self.slept, [])

    def test_a_bad_key_or_refused_request_stops_at_once(self):
        for status, category in ((401, 'auth'), (400, 'rejected')):
            self.asked.clear()
            self.replies(status)
            with self.assertRaisesRegex(SystemExit, f'^Gemini {category}:'):
                self.recover()
            self.assertEqual(self.asked, [MAIN])

    def test_total_failure_lists_each_model_and_hides_the_key(self):
        self.replies(503, 503, 503, 503)
        with self.assertRaises(SystemExit) as caught:
            self.recover(retries=1)
        message = str(caught.exception)
        self.assertIn(f'Models tried: {MAIN} (HTTP 503, 2 attempts); {BACKUP} (HTTP 503, 2 attempts).', message)
        self.assertIn('--engine local', message)
        self.assertNotIn(KEY, message)

    def run_watch(self):
        out = io.StringIO()
        with mock.patch.dict(os.environ, {'GEMINI_API_KEY': KEY}), \
                mock.patch.object(sys, 'argv', ['watch', 'https://youtu.be/abc']), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = self.watch.main()
        return code, out.getvalue()

    def test_report_names_the_model_that_answered(self):
        self.replies(503, 503, 503, 'At 00:10 it turns blue.')
        code, report = self.run_watch()
        self.assertEqual(code, 0)
        self.assertIn(f'**Engine:** {BACKUP} (agentic)', report)
        self.assertIn(f'**Model fallback:** answered by {BACKUP} after {MAIN} (HTTP 503, 3 attempts) failed', report)

    def test_report_is_unchanged_when_the_main_model_answers(self):
        self.replies('Fine.')
        code, report = self.run_watch()
        self.assertEqual(code, 0)
        self.assertIn(f'**Engine:** {MAIN} (agentic)', report)
        self.assertNotIn('Model fallback', report)


if __name__ == '__main__':
    unittest.main()
