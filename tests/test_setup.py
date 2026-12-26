import importlib.util
import contextlib
import io
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / 'scripts' / 'setup.py'

class GlobalSetupTests(unittest.TestCase):
    def setUp(self):
        spec = importlib.util.spec_from_file_location('setup_rules', SCRIPT)
        self.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.mod)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = pathlib.Path(self.tmp.name)

    def test_preserves_existing_rules_and_backs_up_exact_bytes(self):
        original = b'# Existing rules\r\nKeep my workflow.\r\n'
        target = self.home / 'AGENTS.md'
        target.write_bytes(original)
        self.mod.install(self.home, '# Setup rules\nUse global skills.\n')
        self.assertTrue(target.read_bytes().startswith(original))
        backups = list((self.home / 'personal-setup-backups').glob('*'))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_bytes(), original)

    def test_claude_install_verifies_claude_file(self):
        # Regression: verification used Codex's AGENTS.md for every host.
        self.assertTrue(self.mod.install(self.home, 'Claude rules.\n', 'claude'))
        self.assertTrue(self.mod.check(self.home, 'Claude rules.\n', 'claude'))
        self.assertFalse((self.home / 'AGENTS.md').exists())

    def test_rules_failure_restores_previous_file(self):
        target = self.home / 'CLAUDE.md'
        target.write_bytes(b'My own notes.\n')
        with mock.patch.object(self.mod, 'check', return_value=False):
            with self.assertRaises(ValueError):
                self.mod.install_rules_or_restore(self.home, 'claude')
        self.assertEqual(target.read_bytes(), b'My own notes.\n')

    def test_repeated_install_is_idempotent_and_update_is_scoped(self):
        target = self.home / 'AGENTS.md'
        target.write_text('Unrelated instructions.\n')
        self.mod.install(self.home, 'Version one\n')
        first = target.read_bytes()
        self.assertFalse(self.mod.install(self.home, 'Version one\n'))
        self.assertEqual(first, target.read_bytes())
        self.mod.install(self.home, 'Version two\n')
        self.assertEqual(target.read_text().count(self.mod.START), 1)
        self.assertIn('Unrelated instructions.', target.read_text())
        self.assertNotIn('Version one', target.read_text())

    def test_uses_nonempty_global_override(self):
        (self.home / 'AGENTS.md').write_text('Base.\n')
        override = self.home / 'AGENTS.override.md'
        override.write_text('Override.\n')
        self.mod.install(self.home, 'Global setup.\n')
        self.assertIn('Global setup.', override.read_text())
        self.assertEqual((self.home / 'AGENTS.md').read_text(), 'Base.\n')
        self.assertTrue(self.mod.check(self.home, 'Global setup.\n'))

    def test_refuses_locally_modified_managed_rules(self):
        self.mod.install(self.home, 'Reviewed policy.\n')
        target = self.home / 'AGENTS.md'
        target.write_text(target.read_text().replace('Reviewed policy.', 'Local new rule.'))
        before = target.read_bytes()
        with self.assertRaisesRegex(ValueError, 'changed locally'):
            self.mod.install(self.home, 'Next policy.\n')
        self.assertEqual(target.read_bytes(), before)
        self.assertFalse(self.mod.check(self.home, 'Reviewed policy.\n'))

    def test_refuses_malformed_markers_without_touching_file(self):
        target = self.home / 'AGENTS.md'
        target.write_text('Original\n' + self.mod.START + '\nBroken block')
        before = target.read_bytes()
        with self.assertRaises(ValueError):
            self.mod.install(self.home, 'New rules.\n')
        self.assertEqual(target.read_bytes(), before)

    def test_refuses_symlink_target(self):
        other = self.home / 'other.txt'
        other.write_text('Unrelated\n')
        try:
            (self.home / 'AGENTS.md').symlink_to(other)
        except OSError as exc:  # Windows without symlink privilege
            self.skipTest(f'symlinks unavailable: {exc}')
        with self.assertRaises(ValueError):
            self.mod.install(self.home, 'New rules.\n')
        self.assertEqual(other.read_text(), 'Unrelated\n')

    def test_check_does_not_create_files(self):
        self.assertFalse(self.mod.check(self.home, 'Rules.\n'))
        self.assertEqual(list(self.home.iterdir()), [])

    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), '--codex-home', str(self.home), *args], text=True, capture_output=True)

    def test_plan_advisor_is_readonly_without_approval_ledger(self):
        result = self.run_cli('--plan-advisor')
        self.assertEqual(result.returncode, 0, result.stderr)
        plan = json.loads(result.stdout)
        self.assertEqual(plan['required_skills'], ['tool-advisor', 'grilling', 'find-skills'])
        self.assertNotIn('optional_skills', plan)
        self.assertTrue(plan['payloads_prepared'], plan['audit_error'])
        self.assertEqual(list(self.home.iterdir()), [])

    def test_active_workflow_does_not_prefer_a_third_party_execution_framework(self):
        root = SCRIPT.parent.parent
        advisor = json.loads((root / 'inventory.json').read_text(encoding='utf-8'))['advisor']
        self.assertEqual(advisor['required_skills'],
                         ['tool-advisor', 'grilling', 'find-skills'])
        self.assertNotIn('optional_skills', advisor)
        self.assertIn('using-superpowers', [p['name'] for p in advisor['payloads']])
        for relative in ('AGENTS.md', 'global/RULES.md',
                         'knowledge/BUILD-FLOW.md', 'knowledge/ADVISOR.md',
                         'knowledge/ROUTING.md'):
            with self.subTest(file=relative):
                content = (root / relative).read_text(encoding='utf-8').lower()
                self.assertNotIn('superpowers', content)
        flow = (root / 'knowledge/BUILD-FLOW.md').read_text(encoding='utf-8')
        self.assertIn('task fit and evidence', flow)
        self.assertIn('Vercel Find Skills/skills.sh', flow)

    def test_default_lists_choices_without_installing(self):
        result = self.run_cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('Which skills', result.stdout)
        self.assertIn('Manual setup', result.stdout)
        catalog = json.loads((SCRIPT.parent.parent / 'inventory.json').read_text())
        mcps = [c for c in catalog['components'] if c['kind'] == 'mcp']
        if mcps:
            for component in mcps:
                usual = 'codex' in component.get('usual_setup', [])
                self.assertIn(component['name'] + (' — ' + component['purpose'] if usual else ''), result.stdout)
            self.assertNotIn('No MCP entries saved', result.stdout)
        else:
            self.assertIn('No MCP entries saved', result.stdout)
        self.assertIn('scan before install', result.stdout)
        self.assertEqual(list(self.home.iterdir()), [])

    def test_advisor_check_is_readonly_and_reports_missing_installation(self):
        result = self.run_cli('--check-advisor', '--skills-root', str(self.home / 'skills'))
        self.assertEqual(result.returncode, 1, result.stderr)
        report = json.loads(result.stdout)
        self.assertFalse(report['ready'])
        self.assertTrue(report['errors'])
        self.assertEqual(list(self.home.iterdir()), [])

    def test_advisor_install_rejects_locally_changed_rules_before_activation(self):
        self.mod.install(self.home, 'Existing rule.\n')
        target = self.home / 'AGENTS.md'
        target.write_text(target.read_text().replace('Existing rule.', 'Locally edited.'))
        before = target.read_bytes()
        result = self.run_cli('--install-advisor', '--skills-root', str(self.home / 'skills'))
        self.assertEqual(result.returncode, 1)
        self.assertIn('changed locally', result.stderr)
        self.assertEqual(target.read_bytes(), before)
        self.assertFalse((self.home / 'skills').exists())
        self.assertFalse((self.home / 'dev-workspace-advisor').exists())

    def test_core_advisor_setup_blocks_before_partial_install(self):
        installer = mock.Mock()
        installer.require_baseline.side_effect = ValueError('Core advisor baseline is not ready: find-skills')
        errors = io.StringIO()
        with mock.patch.dict(sys.modules, {'install_advisor': installer}), \
                mock.patch.object(sys, 'argv', [str(SCRIPT), '--install-advisor', '--codex-home', str(self.home)]), \
                contextlib.redirect_stderr(errors):
            self.assertEqual(self.mod.main(), 1)
        self.assertIn('Core advisor baseline is not ready', errors.getvalue())
        installer.install_bundle.assert_not_called()
        self.assertEqual(list(self.home.iterdir()), [])

    def test_explicit_core_passes_exact_selection_to_installer(self):
        installer = mock.Mock()
        names = ['tool-advisor', 'grilling', 'find-skills']
        installer.require_baseline.return_value = {'required_skills': names}
        installer.install_bundle.return_value = {'ready': True, 'components': names}
        skills = self.home / 'skills'
        output = io.StringIO()
        with mock.patch.dict(sys.modules, {'install_advisor': installer}), \
                mock.patch.object(sys, 'argv', [str(SCRIPT), '--install-advisor',
                    '--codex-home', str(self.home), '--skills-root', str(skills)]), \
                contextlib.redirect_stdout(output):
            self.assertEqual(self.mod.main(), 0)
        installer.install_bundle.assert_called_once_with(self.mod.ROOT, skills, self.home,
                                                        scanner=None, selected_names=names, host='codex')
        installer.require_baseline.assert_called_once()
        self.assertIn('core-baseline', output.getvalue())
        self.assertIn('"core_baseline_files_ready": false', output.getvalue())

    def test_incomplete_receipt_cannot_claim_core_advisor_ready(self):
        installer = mock.Mock()
        installer.check_bundle.return_value = {'ready': True, 'errors': [], 'baseline_ready': False}
        installer.baseline_plan.return_value = {'payloads_prepared': True}
        output = io.StringIO()
        with mock.patch.dict(sys.modules, {'install_advisor': installer}), \
                mock.patch.object(self.mod, 'check', return_value=True), \
                mock.patch.object(sys, 'argv', [str(SCRIPT), '--check-advisor', '--codex-home', str(self.home)]), \
                contextlib.redirect_stdout(output):
            self.assertEqual(self.mod.main(), 1)
        self.assertFalse(json.loads(output.getvalue())['ready'])
        self.assertIn('required three core skills', output.getvalue())
        self.assertEqual(list(self.home.iterdir()), [])

    def test_advisor_plan_is_readonly_and_shows_optional_selection(self):
        result = self.run_cli('--plan-advisor')
        self.assertEqual(result.returncode, 0, result.stderr)
        plan = json.loads(result.stdout)
        self.assertNotIn('council', plan['required_skills'])
        self.assertNotIn('optional_skills', plan)
        payloads = [p['name'] for p in json.loads((SCRIPT.parent.parent / 'inventory.json').read_text(encoding='utf-8'))['advisor']['payloads']]
        self.assertIn('council', payloads)
        self.assertIn('subagent-driven-development', payloads)
        self.assertFalse(plan['device_verified'])
        self.assertEqual(list(self.home.iterdir()), [])

    def test_optional_retirement_requires_explicit_flag(self):
        installer = mock.Mock()
        installer.retire_optional_skills.return_value = {
            'ready': True, 'archived_skills': ['council'], 'changed': True}
        output = io.StringIO()
        with mock.patch.dict(sys.modules, {'install_advisor': installer}), \
             mock.patch.object(sys, 'argv', [str(SCRIPT), '--retire-optional-advisor-skills',
                 '--codex-home', str(self.home), '--skills-root', str(self.home / 'skills')]), \
             contextlib.redirect_stdout(output):
            self.assertEqual(self.mod.main(), 0)
        installer.retire_optional_skills.assert_called_once_with(
            self.mod.ROOT, self.home / 'skills', self.home, host='codex')
        self.assertIn('council', output.getvalue())

    def test_rules_include_checkout_locator_for_other_projects(self):
        result = self.run_cli('--install-rules')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(str(SCRIPT.parent.parent), (self.home / 'AGENTS.md').read_text())

    def test_empty_catalog_explicitly_reports_no_mcps(self):
        (self.home / 'inventory.json').write_text('{"components": []}')
        self.mod.ROOT = self.home
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            self.mod.show_catalog()
        self.assertIn('No MCP entries saved', output.getvalue())

    def test_claude_mods_are_listed_on_claude_only(self):
        (self.home / 'inventory.json').write_text(json.dumps({'components': [
            {'name': 'goal-bar', 'kind': 'plugin', 'hosts': ['claude']},
            {'name': 'shared-plugin', 'kind': 'plugin'}]}))
        self.mod.ROOT = self.home
        shown = {}
        for host in ('claude', 'codex'):
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                self.mod.show_catalog(host)
            shown[host] = output.getvalue()
        self.assertIn('goal-bar', shown['claude'])
        self.assertNotIn('goal-bar', shown['codex'])
        self.assertIn('shared-plugin', shown['codex'])

    def test_usual_setup_is_shown_first_and_retired_items_are_left_out(self):
        (self.home / 'inventory.json').write_text(json.dumps({'components': [
            {'name': 'daily', 'kind': 'skill', 'usual_setup': ['claude'], 'source': 'https://github.com/a/b'},
            {'name': 'saved-only', 'kind': 'skill'}, {'name': 'old-one', 'kind': 'plugin', 'status': 'retired'}]}))
        self.mod.ROOT = self.home
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            self.mod.show_catalog('claude')
        usual, other = output.getvalue().split('OTHER SAVED ITEMS')
        self.assertIn('daily', usual)
        self.assertNotIn('saved-only', usual)
        self.assertIn('saved-only', other)
        self.assertNotIn('old-one', usual + other)

    def test_real_usual_setup_can_be_restored(self):
        inventory = json.loads((SCRIPT.parent.parent / 'inventory.json').read_text(encoding='utf-8'))
        for item in inventory['components']:
            for host in item.get('usual_setup', []):
                self.assertIn(host, item.get('hosts', ['claude', 'codex']), item['name'])
                self.assertNotEqual(item.get('status'), 'retired', item['name'])
                # animation-director has no known source; docs/SETUP.md says to copy it privately.
                self.assertTrue(item.get('source') or item['name'] == 'animation-director', item['name'])
                self.assertTrue(item.get('setup_requirements'), item['name'])

    def test_real_inventory_marks_every_repo_mod_claude_only(self):
        inventory = json.loads((SCRIPT.parent.parent / 'inventory.json').read_text(encoding='utf-8'))
        mods = {p.name for p in (SCRIPT.parent.parent / 'plugins').iterdir() if p.is_dir()}
        for item in inventory['components']:
            if item['name'] in mods:
                self.assertEqual(item.get('hosts'), ['claude'], item['name'])

    def test_explicit_rule_install_excludes_personalisation(self):
        result = self.run_cli('--install-rules')
        self.assertEqual(result.returncode, 0, result.stderr)
        text = (self.home / 'AGENTS.md').read_text()
        self.assertNotIn('Your communication principles:', text)
        self.assertNotIn('Never use empty praise', text)
        self.assertIn('SkillSpector', text)
        self.assertEqual(self.run_cli('--check').returncode, 0)

    def test_check_catches_changed_setup_rules(self):
        result = self.run_cli('--install-rules')
        self.assertEqual(result.returncode, 0, result.stderr)
        target = self.home / 'AGENTS.md'
        target.write_text(target.read_text().replace('## Global SkillSpector security gate (before Tool Advisor)', 'Changed locally:'))
        self.assertEqual(self.run_cli('--check').returncode, 1)

    def test_hosts_share_rules_and_differ_only_in_host_values(self):
        claude = self.mod.saved_rules('claude')
        codex = self.mod.saved_rules('codex')
        for text in (claude, codex):
            self.assertNotRegex(text, r'\{[a-z_]+\}')
            self.assertIn('ASD-STE100', text)
            self.assertIn('Explain unfamiliar technical terms', text)
            self.assertNotIn('Claude-Mem', text)
            self.assertNotIn('17-skill', text)
            self.assertNotIn('session reload', text)
        # Give Codex the same host words as Claude: the two texts must then be
        # identical. (Swapping words in the finished text would also change
        # rules that name Claude on purpose, such as installing Claude mods.)
        values = self.mod.host_profiles.RULES_VALUES
        self.assertEqual(self.mod.host_profiles.rules_source('claude'),
                         self.mod.host_profiles.rules_source('codex'))
        with mock.patch.dict(values, {'codex': dict(values['claude'])}):
            self.assertEqual(self.mod.saved_rules('codex'), claude)
        self.assertNotEqual(codex, claude)
        self.assertIn('Tool Advisor is on demand in Codex', codex)
        self.assertIn('Tool Advisor is on demand in Claude Code', claude)

    def test_project_continuity_is_codex_only_and_keeps_shared_safety(self):
        codex = self.mod.saved_rules('codex')
        claude = self.mod.saved_rules('claude')
        self.assertIn('scripts/project_note.py', codex)
        self.assertNotIn('project_note.py', claude)
        self.assertIn('read-only', codex)
        for prefix in ('- Install, update or activate', 'Use NVIDIA SkillSpector only.',
                       'For a change to the shared security hook only'):
            paragraph = next(line for line in claude.splitlines() if line.startswith(prefix))
            self.assertIn(paragraph, codex)

    def test_codex_defers_setup_but_keeps_permissions_and_skill_routes(self):
        rules = self.mod.saved_rules('codex')
        # The checkout path differs per machine, so it does not count towards the budget.
        # The rules write it both ways: with this system's slashes and with forward slashes.
        counted = rules.replace(str(self.mod.ROOT), '').replace(self.mod.ROOT.as_posix(), '')
        self.assertLess(len(counted.encode()), 5800)
        for recipe in ('During Claude setup', 'skill-approval-card', 'pip, npm',
                       '## Load the matching skill before acting', 'reinstall the rules'):
            self.assertNotIn(recipe, rules)
        for required in ('workspace-setup', 'skill-install-review', 'workspace-sync',
                         'skills/custom/<name>/SKILL.md', 'exact version and official source',
                         'only after yes', 'never install or authenticate automatically',
                         'Never launch the approval server', 'Never publish credentials',
                         'global/RULES.md', 'edit_shared_hook_once'):
            self.assertIn(required, rules)

    def test_compact_rules_require_all_security_gates(self):
        values = self.mod.host_profiles.RULES_VALUES['codex']
        broken = self.home / 'incomplete.md'
        broken.write_text('No gates')
        with mock.patch.dict(values, {'compact_rules': str(broken)}):
            with self.assertRaisesRegex(ValueError, 'mandatory gate'):
                self.mod.saved_rules('codex')

    def test_codex_selective_delegation_keeps_tool_advisor_manual(self):
        rules = self.mod.saved_rules('codex')
        self.assertIn('Astra Foreman as the default coordination policy', rules)
        self.assertIn('Skip worker discovery, access pings and dispatch for direct work', rules)
        self.assertIn('Delegate only when', rules)
        self.assertIn('Keep Jev off. Use only Codex workers', rules)
        self.assertIn('only when I run $tool-advisor or explicitly select', rules)
        self.assertNotIn('Astra Foreman', self.mod.saved_rules('claude'))

    def test_reinstalls_after_user_clears_instruction_file(self):
        self.assertEqual(self.run_cli('--install-rules').returncode, 0)
        target = self.home / 'AGENTS.md'
        target.write_text('')
        self.assertEqual(self.run_cli('--check').returncode, 1)
        self.assertEqual(self.run_cli('--install-rules').returncode, 0)
        self.assertIn('## Global SkillSpector security gate (before Tool Advisor)', target.read_text())
        self.assertEqual(self.run_cli('--check').returncode, 0)

if __name__ == '__main__':
    unittest.main()
