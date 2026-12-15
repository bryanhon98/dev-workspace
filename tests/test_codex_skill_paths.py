"""Regression coverage for Codex's additional active skill location.

All shell strings are inert inputs to classify; none are executed.
"""
import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]

class CodexSkillPathsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location('codex_path_guard', ROOT/'scripts/skill_security_hook.py')
        cls.guard = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.guard)

    def reason(self, tool, **args):
        return self.guard.classify(dict(hook_event_name='PreToolUse', tool_name=tool, tool_input=args))

    def test_direct_writes_blocked(self):
        for path in ['~/.codex/skills/demo/SKILL.md',
                     'C:/Users/Test/.codex/skills/demo/SKILL.md',
                     r'C:\Users\Test\.codex\skills\demo\SKILL.md',
                     'C:/Users/Test/.CODEX/SKILLS/demo/SKILL.md']:
            for tool in ['Write', 'Edit', 'MultiEdit']:
                with self.subTest(path=path, tool=tool):
                    self.assertIsNotNone(self.reason(tool, file_path=path))

    def test_manifest_install_and_update_blocked_but_deletion_allowed(self):
        for kind in ['Add', 'Update', 'Delete']:
            patch = f'*** Begin Patch\n*** {kind} File: C:/Users/Test/.codex/skills/demo/SKILL.md\n*** End Patch'
            self.assertEqual(self.reason('apply_patch', patch=patch) is None, kind == 'Delete')
        for command in ['cp -r staged ~/.codex/skills/demo',
                        'Copy-Item -Recurse staged C:/Users/Test/.codex/skills/demo',
                        'git clone https://example.com/demo ~/.codex/skills/demo']:
            self.assertIsNotNone(self.reason('Bash', command=command))

    def test_reads_and_adjacent_inactive_folders_allowed(self):
        for command in ['Get-Content C:/Users/Test/.codex/skills/demo/SKILL.md',
                        'cat ~/.codex/skills/demo/SKILL.md']:
            self.assertIsNone(self.reason('Bash', command=command))
        for path in ['C:/Temp/staged/demo/SKILL.md',
                     'C:/Users/Test/.codex/skills-backup/demo/SKILL.md']:
            self.assertIsNone(self.reason('Write', file_path=path))
