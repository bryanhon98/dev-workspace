import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))
import skill_security_hook as hook  # noqa: E402

GATE = 'C:/Users/Bryan Hon/dev-workspace/scripts/'


def call(tool, **tool_input):
    return hook.classify({'hook_event_name': 'PreToolUse', 'tool_name': tool, 'tool_input': tool_input})


class GateFileProtection(unittest.TestCase):
    def test_edit_tools_cannot_change_gate_files(self):
        for name in ('skill_security_hook.py', 'native' + '_approval_mcp.py'):
            for tool in ('Write', 'Edit', 'MultiEdit'):
                self.assertEqual(call(tool, file_path=GATE + name), hook.GATE_REASON, (tool, name))
        card = 'C:\\Users\\Bryan Hon\\dev-workspace\\plugins\\skill-approval-card\\hooks\\register.tsx'
        self.assertIsNone(call('Edit', file_path=card))

    def test_shell_writes_to_gate_files_blocked(self):
        for command in (
            "Set-Content scripts/skill_security_hook.py ''",
            'echo x > scripts/secure_operations.py',
            'Remove-Item scripts\\skill_security_hook.py',
            "sed -i 's/a/b/' scripts/secure_operations.py",
            'git checkout -- scripts/skill_security_hook.py',
            "python -c \"open('scripts/secure_operations.py','w').write('')\"",
        ):
            expected = hook.GATE_REASON if 'skill_security_hook.py' in command else None
            self.assertEqual(call('PowerShell', command=command), expected, command)

    def test_reading_gate_files_still_allowed(self):
        for command in (
            'git diff -- scripts/skill_security_hook.py',
            'Get-Content scripts/secure_operations.py',
            'git log --oneline -3 -- scripts/secure_operations.py',
        ):
            self.assertIsNone(call('PowerShell', command=command), command)
        self.assertIsNone(call('Edit', file_path=GATE + 'setup.py'))
        self.assertIsNone(call('Write', file_path='C:/Users/Bryan Hon/Documents/Nullement/src/index.html'))

    def test_patch_to_gate_file_blocked(self):
        patch = '*** Begin Patch\n*** Update File: scripts/skill_security_hook.py\n@@\n-a\n+b\n*** End Patch'
        self.assertEqual(call('apply_patch', patch=patch), hook.GATE_REASON)


if __name__ == '__main__':
    unittest.main()
