"""The read-only skill update check, with fake GitHub/npm answers (no network)."""
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
OLD = 'a' * 40
NEW = 'b' * 40


class SkillUpdateCheckTests(unittest.TestCase):
    def setUp(self):
        spec = importlib.util.spec_from_file_location(
            'check_skill_updates', ROOT / 'scripts/check_skill_updates.py')
        self.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.mod)
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.skills = Path(self.temp.name)
        self.calls = []

    def install(self, name, text='---\nname: x\n---\n'):
        (self.skills / name).mkdir()
        (self.skills / name / 'SKILL.md').write_text(text, encoding='utf-8')

    def fetch(self, answers):
        def fake(url):
            self.calls.append(url)
            for part, answer in answers.items():
                if part in url:
                    return answer
            raise AssertionError('unexpected URL ' + url)
        return fake

    def github(self, path='skills/demo'):
        return {'name': 'demo', 'kind': 'skill', 'version': OLD,
                'source': 'https://github.com/someone/repo/tree/' + OLD + '/' + path}

    def run_one(self, entry, answers):
        self.install(entry['name'])
        return self.mod.check_one(entry['name'], entry, self.skills, self.fetch(answers))

    def test_update_when_files_in_the_skill_folder_changed(self):
        r = self.run_one(self.github(), {'/compare/' + OLD + '...HEAD': {
            'ahead_by': 2, 'commits': [{'sha': 'c' * 40}, {'sha': NEW}],
            'files': [{'filename': 'skills/demo/SKILL.md'}, {'filename': 'README.md'}]}})
        self.assertEqual(r['status'], 'update')
        self.assertEqual(r['latest'], NEW)
        self.assertEqual(r['changed_files'], 1)

    def test_current_when_only_other_folders_changed(self):
        r = self.run_one(self.github(), {'/compare/': {
            'ahead_by': 1, 'commits': [{'sha': NEW}],
            'files': [{'filename': 'skills/other/SKILL.md'},
                      {'filename': 'skills/demo-two/SKILL.md'}]}})
        self.assertEqual(r['status'], 'current')

    def test_current_when_nothing_changed(self):
        r = self.run_one(self.github(), {'/compare/': {'ahead_by': 0, 'commits': [], 'files': []}})
        self.assertEqual(r['status'], 'current')
        self.assertEqual(r['latest'], OLD)

    def test_maybe_when_the_skill_folder_is_not_recorded(self):
        entry = {'name': 'demo', 'version': OLD, 'source': 'https://github.com/someone/repo'}
        r = self.run_one(entry, {'/compare/': {'ahead_by': 3, 'commits': [{'sha': NEW}],
                                               'files': [{'filename': 'x'}]}})
        self.assertEqual(r['status'], 'maybe')

    def test_npm_package_version(self):
        entry = {'name': 'demo', 'version': '6.7.0',
                 'source': 'npm:rea-agents@6.7.0/skills/demo'}
        r = self.run_one(entry, {'registry.npmjs.org/rea-agents/latest': {'version': '6.8.0'}})
        self.assertEqual((r['status'], r['latest']), ('update', '6.8.0'))

    def test_own_skill_compares_with_the_repo_copy(self):
        entry = {'name': 'workspace-sync', 'version': '1.0.0',
                 'source': 'https://github.com/bryanhon98/dev-workspace/tree/main/skills/custom/workspace-sync'}
        repo_copy = ROOT / 'skills/custom/workspace-sync'
        (self.skills / 'workspace-sync').mkdir()
        for name, data in self.mod._files(repo_copy).items():
            target = self.skills / 'workspace-sync' / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        same = self.mod.check_one('workspace-sync', entry, self.skills, self.fetch({}))
        self.assertEqual(same['status'], 'current')
        (self.skills / 'workspace-sync' / 'SKILL.md').write_text('old', encoding='utf-8')
        older = self.mod.check_one('workspace-sync', entry, self.skills, self.fetch({}))
        self.assertEqual(older['status'], 'update')
        self.assertEqual(self.calls, [])  # own skills never go online

    def test_network_problem_is_reported_not_raised(self):
        def broken(url):
            raise self.mod.urllib.error.URLError('offline')
        self.install('demo')
        r = self.mod.check_one('demo', self.github(), self.skills, broken)
        self.assertEqual(r['status'], 'error')
        self.assertIn('offline', r['note'])

    def test_download_cut_off_halfway_does_not_stop_the_report(self):
        def cut_off(url):
            raise self.mod.http.client.IncompleteRead(b'half', 4)
        self.install('demo')
        self.assertEqual(self.mod.check_one('demo', self.github(), self.skills, cut_off)['status'], 'error')

    def test_skill_missing_from_inventory_is_unknown(self):
        self.assertEqual(self.mod.check_one('mystery', None, self.skills)['status'], 'unknown')

    def test_one_question_per_repository_and_commit(self):
        answer = {'/compare/': {'ahead_by': 0, 'commits': [], 'files': []}}
        inventory = {'components': [
            dict(self.github('skills/one'), name='one'),
            dict(self.github('skills/two'), name='two')]}
        self.install('one')
        self.install('two')
        with mock.patch.object(self.mod.json, 'loads', return_value=inventory):
            report = self.mod.check('claude', self.skills, self.fetch(answer))
        self.assertEqual(report['checked'], 2)
        self.assertEqual(len(self.calls), 1)

    def test_text_report_lists_updates_first_and_installs_nothing(self):
        report = {'host': 'claude', 'checked': 2, 'updates': ['b'], 'results': [
            {'name': 'a', 'status': 'current'}, {'name': 'b', 'status': 'update'}]}
        text = self.mod.text_report(report)
        lines = text.splitlines()
        self.assertEqual(lines[0], 'Skill updates on claude: 1 available (2 skills checked)')
        self.assertEqual(lines[1], '- b: UPDATE AVAILABLE')
        self.assertIn('Nothing was installed', text)

    def test_codex_revision_does_not_change_claude_update_result(self):
        self.install('demo')
        entry = self.github()
        entry['host_overrides'] = {'codex': {'version': NEW,
            'source': 'https://github.com/someone/repo/tree/' + NEW + '/skills/demo'}}
        answers = {'/compare/' + OLD + '...HEAD': {'ahead_by': 1,
            'commits': [{'sha': NEW}], 'files': [{'filename': 'skills/demo/SKILL.md'}]},
            '/compare/' + NEW + '...HEAD': {'ahead_by': 0, 'commits': [], 'files': []}}
        with mock.patch.object(self.mod.json, 'loads', return_value={'components': [entry]}):
            codex = self.mod.check('codex', self.skills, self.fetch(answers))
            claude = self.mod.check('claude', self.skills, self.fetch(answers))
        self.assertEqual(codex['updates'], [])
        self.assertEqual(codex['results'][0]['installed'], NEW)
        self.assertEqual(claude['updates'], ['demo'])
        self.assertEqual(claude['results'][0]['installed'], OLD)
        self.assertEqual(entry['version'], OLD)


    def device(self, installed, enabled=None):
        home = self.skills / 'claude-home'
        (home / 'plugins').mkdir(parents=True)
        (home / 'plugins/installed_plugins.json').write_text(self.mod.json.dumps(
            {'plugins': {k: [{'version': v}] for k, v in installed.items()}}), encoding='utf-8')
        (home / 'settings.json').write_text(self.mod.json.dumps({'enabledPlugins': enabled or {}}), encoding='utf-8')
        return home

    def test_plugins_that_the_backup_does_not_describe_are_reported(self):
        home = self.device({'good@market': '1.0', 'new@market': '1.0', 'stopped@market': '1.0', 'old@market': '2.0',
                            'gone@market': '1.0', 'good@elsewhere': '1.0', 'codex-only@market': '1.0'},
                           {'good@market': True, 'missing@market': True, 'off@market': False,
                            'part-of-claude@builtin': True})
        plugin = lambda name, **more: {'kind': 'plugin', 'name': name, 'plugin_id': name + '@market', 'version': '1.0', **more}
        result = self.mod.check_plugins([
            plugin('good'), plugin('stopped', audit_status='blocked'), plugin('old'), plugin('gone', status='retired'),
            plugin('codex-only', hosts=['codex']), {'kind': 'skill', 'name': 'new', 'version': '1.0'}], home)
        self.assertEqual(result['checked'], 7)
        self.assertEqual({p['plugin']: p['problem'] for p in result['problems']}, {
            'new@market': 'installed but not in inventory.json',
            'good@elsewhere': 'installed but not in inventory.json',
            'codex-only@market': 'installed but not in inventory.json',
            'stopped@market': 'installed but recorded as blocked',
            'gone@market': 'installed but recorded as retired',
            'old@market': 'installed version 2.0, but inventory.json says 1.0',
            'missing@market': 'turned on in settings but not installed'})

    def test_plugin_check_is_quiet_without_plugins_and_absent_on_codex(self):
        self.assertEqual(self.mod.check_plugins([], self.skills / 'nowhere'), {'checked': 0, 'problems': []})
        home = self.device({'new@market': '1.0'})
        claude = self.mod.check('claude', self.skills, self.fetch({}), claude_home=home)
        text = self.mod.text_report(claude)
        self.assertIn('Plugins compared with inventory.json: 1 to fix (1 plugins checked)', text)
        self.assertIn('- new@market: PLUGIN RECORD PROBLEM (installed but not in inventory.json)', text)
        self.assertNotIn('plugins', self.mod.check('codex', self.skills, self.fetch({}), claude_home=home))

    def test_usual_setup_lists_what_differs_on_this_device(self):
        parts = [{'kind': 'skill', 'name': 'kept', 'usual_setup': ['claude']},
                 {'kind': 'skill', 'name': 'missing', 'usual_setup': ['claude']},
                 {'kind': 'skill', 'name': 'codex-only', 'usual_setup': ['codex']},
                 {'kind': 'plugin', 'name': 'mod', 'plugin_id': 'mod@m', 'usual_setup': ['claude']}]
        found = self.mod.compare_usual('claude', parts, ['kept', 'extra'], {'mod@m': False, 'new@m': True})
        self.assertEqual({p['name']: p['problem'] for p in found}, {
            'extra': 'on this device, not marked usual', 'missing': 'marked usual, not on this device',
            'new@m': 'turned on here, not marked usual', 'mod@m': 'marked usual, not turned on here'})
        self.assertEqual(self.mod.compare_usual('codex', parts, ['codex-only']), [])

    def test_core_skill_is_compared_by_its_pinned_revision(self):
        self.install('demo')
        inventory = {'components': [dict(self.github(), version=NEW)], 'advisor': {
            'required_skills': ['demo'], 'payloads': [self.github()]}}
        with mock.patch.object(self.mod.json, 'loads', return_value=inventory):
            report = self.mod.check('claude', self.skills, self.fetch({'/compare/' + OLD + '...HEAD': {
                'ahead_by': 1, 'commits': [{'sha': NEW}], 'files': [{'filename': 'skills/demo/SKILL.md'}]}}))
        self.assertEqual(report['results'][0]['installed'], OLD)
        self.assertIn('pinned', report['results'][0]['note'])


if __name__ == '__main__':
    unittest.main()
