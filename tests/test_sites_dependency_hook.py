"""Classify the exact Sites helper without ever running an installer."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('sites_dependency_hook', ROOT / 'scripts/skill_security_hook.py')
hook = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hook)


class SitesDependencyHookTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name).resolve()
        self.helper = self.home / '.codex/plugins/cache/openai-curated-remote/sites/1.1.7/scripts/install-dependencies.mjs'
        self.helper.parent.mkdir(parents=True)
        hashes = {}
        for name in hook.SITES_INSTALL_HASHES:
            content = ('// inert test fixture ' + name).encode()
            (self.helper.parent / name).write_bytes(content)
            hashes[name] = hashlib.sha256(content).hexdigest()
        self.project = self.home / 'regular-project'
        self.project.mkdir()
        (self.project / '.openai').mkdir()
        (self.project / 'package.json').write_text('{}')
        (self.project / '.openai/hosting.json').write_text(json.dumps({'project_id': 'appgprj_fixture'}))
        for patcher in (patch.object(Path, 'home', return_value=self.home),
                        patch.object(hook, 'SITES_INSTALL_HASHES', hashes),
                        patch.dict(os.environ, {}, clear=True)):
            patcher.start()
            self.addCleanup(patcher.stop)
        self.command = f"node '{self.helper.as_posix()}'"

    def reason(self, command=None, cwd=None, **extra):
        return hook.classify({'hook_event_name': 'PreToolUse', 'tool_name': 'PowerShell',
                              'cwd': str(self.project if cwd is None else cwd),
                              'tool_input': {'command': self.command if command is None else command, **extra}})

    def test_only_exact_no_argument_helper_can_pass(self):
        self.assertIsNone(self.reason())
        for command in [self.command + ' --flag', self.command + '; whoami',
                        self.command + ' | Out-File output', self.command + ' > output',
                        self.command + '\nwhoami', self.command + ' && whoami',
                        self.command.replace('node ', 'node --import arbitrary.mjs '),
                        self.command.replace('node ', '& node '),
                        self.command.replace("node '", "node \"$(whoami)"),
                        self.command.replace('1.1.7', '1.1.8')]:
            with self.subTest(command=command):
                self.assertIsNotNone(self.reason(command))

    def test_all_reviewed_imports_must_match(self):
        for name in hook.SITES_INSTALL_HASHES:
            file = self.helper.parent / name
            original = file.read_bytes()
            file.write_bytes(b'changed')
            with self.subTest(name=name):
                self.assertIsNotNone(self.reason())
            file.write_bytes(original)

    def test_bash_backslashes_cannot_change_verified_script_identity(self):
        for command in (self.command.replace('/', '\\'),
                        'node ' + self.helper.as_posix().replace('/', '\\')):
            payload = {'hook_event_name': 'PreToolUse', 'tool_name': 'Bash',
                       'cwd': str(self.project), 'tool_input': {'command': command}}
            self.assertIsNotNone(hook.classify(payload))
        payload = {'hook_event_name': 'PreToolUse', 'tool_name': 'Bash',
                   'cwd': str(self.project), 'tool_input': {'command': self.command}}
        self.assertIsNone(hook.classify(payload))

    def test_wrong_location_and_missing_project_identity_fail_closed(self):
        self.assertIsNotNone(self.reason(self.command.replace('/sites/', '/other/')))
        self.assertIsNotNone(self.reason(cwd=self.helper.parent))
        self.assertIsNotNone(self.reason(cwd='relative'))
        (self.project / '.openai/hosting.json').write_text('{}')
        self.assertIsNotNone(self.reason())

    def test_effective_workdir_is_checked_not_only_payload_cwd(self):
        self.assertIsNotNone(self.reason(workdir=str(self.helper.parent)))

    def test_bad_manifests_and_bootstrap_pending_fail_closed(self):
        package = self.project / 'package.json'
        for content in ('[]', '{', 'x' * 262145):
            package.write_text(content)
            self.assertIsNotNone(self.reason())
        package.write_text('{}')
        runtime = self.project / '.sites-runtime'
        runtime.mkdir()
        (runtime / 'pnpm-bootstrap-pending').write_text('pnpm\n')
        self.assertIsNotNone(self.reason())

    def test_inherited_preload_and_runtime_redirection_fail_closed(self):
        for key in ('NODE_OPTIONS', 'NODE_PATH', 'SITES_PNPM_BIN', 'SITES_RUNTIME_ROOT',
                    'SITES_PROJECT_ROOT', 'SITES_MANAGED_LINUX_CONTAINER'):
            with self.subTest(key=key), patch.dict(os.environ, {key: 'injected'}):
                self.assertIsNotNone(self.reason())
        self.assertIsNotNone(self.reason(env={'ANY': 'override'}))

    def test_linked_helper_or_project_ancestor_is_rejected(self):
        original = Path.is_symlink
        for target in (self.helper, self.helper.parent, self.project, self.project / '.openai'):
            with self.subTest(target=str(target)), patch.object(Path, 'is_symlink',
                    lambda value: value == target or original(value)):
                self.assertIsNotNone(self.reason())
        if hasattr(Path, 'is_junction'):
            with patch.object(Path, 'is_junction', lambda value: value == self.project):
                self.assertIsNotNone(self.reason())

    def test_active_project_paths_rejected_even_with_valid_manifests(self):
        for relative in ('.agents/skills/project', '.codex/plugins/project', '.codex/skills/project'):
            target = self.home / relative
            (target / '.openai').mkdir(parents=True)
            (target / 'package.json').write_text('{}')
            (target / '.openai/hosting.json').write_text('{"project_id":"appgprj_fixture"}')
            self.assertIsNotNone(self.reason(cwd=target))

    def test_actual_activation_and_native_mcp_guards_remain(self):
        for command in (f"Copy-Item source '{self.helper.as_posix()}'",
                        'npx skills add unknown/repo',
                        'claude plugin install unknown@market',
                        'python scripts/native_approval_mcp.py'):
            self.assertIsNotNone(self.reason(command))
        # Existing policy already allows application scripts. The narrow helper
        # rule is not a new claim of isolation for their child processes.
        self.assertIsNone(self.reason(self.command.replace('install-dependencies.mjs', 'build-site.mjs')))


if __name__ == '__main__':
    unittest.main()
