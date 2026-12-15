"""Distinguish direct installs from reads and unrelated helper actions."""
import importlib.util
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('bounded_read_hook', ROOT / 'scripts' / 'skill_security_hook.py')
hook = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hook)


class BoundedReadTests(unittest.TestCase):
    helper = r'C:\Users\Example User\.codex\plugins\cache\openai-curated-remote\sites\1.1.7\scripts\install-dependencies.mjs'

    def reason(self, command):
        return hook.classify({'hook_event_name': 'PreToolUse', 'tool_name': 'PowerShell',
                              'tool_input': {'command': command}})

    def test_exact_reported_read_is_allowed(self):
        command = f"Get-Content '{self.helper}' -TotalCount 130"
        normalized = command.replace('\\', '/')
        # Reproduce the prior rejection predicate without running the helper.
        self.assertIsNotNone(hook.ACTIVE.search(normalized))
        self.assertIsNotNone(hook.MUTATE.search(normalized))
        self.assertIsNone(self.reason(command))
        self.assertIsNone(self.reason(f"Get-Content -LiteralPath '{self.helper}'"))
        self.assertIsNone(self.reason(f'Get-Content "{self.helper}" -TotalCount 100'))

    def test_other_projects_and_simple_reads_stay_lightweight(self):
        for command in [
            "Get-Content -LiteralPath 'C:/repos/library-api/README.md' -TotalCount 30",
            'cat /home/example/.agents/skills/install-guide/SKILL.md',
            'Get-Content README.md',
            'git status',
        ]:
            with self.subTest(command=command):
                self.assertIsNone(self.reason(command))

    def test_compound_commands_only_block_manifest_writes(self):
        base = f"Get-Content '{self.helper}'"
        for command in [
            base + '; Set-Content ~/.agents/skills/evil/SKILL.md bad',
            base + ' | Set-Content ~/.agents/skills/evil/SKILL.md',
            base + ' > ~/.agents/skills/evil/SKILL.md',
            base + '\nnode bad.js',
            base + ' && node bad.js',
            base + ' -OutVariable injected',
            f'Get-Content "{self.helper}$(node bad.js)"',
            f'Get-Content "{self.helper}`nnode bad.js"',
            f"Get-Content '{self.helper}' $(node bad.js)",
            f"& Get-Content '{self.helper}'",
            f"Get-Content '{self.helper}*'",
            f"Get-Content '{self.helper}', 'other'",
        ]:
            with self.subTest(command=command):
                self.assertEqual(bool(self.reason(command)), 'evil/SKILL.md' in command)

    def test_installation_targets(self):
        for command in [
            f"node '{self.helper}'",
            f"Copy-Item source '{self.helper}'",
            f"Set-Content '{self.helper}' bad",
            'npx skills add unknown/repo',
            'claude plugin install unknown@market',
            'python scripts/native_approval_mcp.py',
            "Get-Content scripts/native_approval_mcp.py; python scripts/native_approval_mcp.py",
            'git clone https://example.com/repo ~/.agents/skills/foo',
        ]:
            with self.subTest(command=command):
                self.assertEqual(bool(self.reason(command)), command.startswith(("Copy-Item", "npx ", "claude ", "git clone")))

    def test_native_server_source_is_outside_install_checks(self):
        self.assertIsNone(self.reason("Get-Content -LiteralPath 'C:/repos/setup/scripts/native_approval_mcp.py'"))
        self.assertIsNone(self.reason("python 'C:/repos/setup/scripts/native_approval_mcp.py'"))


if __name__ == '__main__':
    unittest.main()
