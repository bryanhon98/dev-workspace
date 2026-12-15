"""Regression tests for guard false alarms seen on 2026-12-06.

Each command below is copied verbatim from a session log. The guard blocked
it, but it only read, staged, committed or logged text that names a gate
file or a plugin command. The second half checks that approval code and direct installs stay protected.
"""
import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('false_alarm_guard', ROOT / 'scripts' / 'skill_security_hook.py')
hook = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hook)


def reason(tool, command):
    return hook.classify({'hook_event_name': 'PreToolUse', 'tool_name': tool,
                          'tool_input': {'command': command}})


# 1. Read-only Select-String under ~/.claude/skills/skill-install-review
READ_IN_SKILL_FOLDER = ('PowerShell', 'claude plugin list 2>&1 | Select-String -Pattern \'^\\s+>|Status\' | ForEach-Object { $_.Line.Trim() }; Select-String -Path "$env:USERPROFILE\\.claude\\settings.json" -Pattern \'PLUGIN_DIRS\' | ForEach-Object { $_.Line.Trim() }; Select-String -Path "$env:USERPROFILE\\.claude\\skills\\skill-install-review\\SKILL.md" -Pattern \'prove the security hook is live\' | Measure-Object | Select-Object Count')

# 2. git add that stages native_approval_mcp.py
GIT_ADD_SERVER_FILE = ('PowerShell', 'cd "C:\\Users\\Bryan Hon\\dev-workspace"; python "C:\\Users\\BRYANH~1\\AppData\\Local\\Temp\\claude\\s\\350216572505\\scratchpad\\stage_tests.py" "C:/Users/Bryan Hon/dev-workspace"; git add global/RULES.md scripts/native_approval_mcp.py scripts/secure_operations.py scripts/skill_security_hook.py tests/test_native_approval_mcp.py tests/test_gate_file_protection.py inventory.json installations/windows-local.jsonl; git diff --cached --stat; git diff --cached -- tests/test_skill_security_hook.py; git diff -- tests/test_skill_security_hook.py')

# 2b. git diff of native_approval_mcp.py
GIT_DIFF_SERVER_FILE = ('Bash', 'cd "/c/Users/Bryan Hon/dev-workspace" && git diff --stat -- scripts/native_approval_mcp.py && git status -sb | head -5')

# 2c. grep inside native_approval_mcp.py after a python heredoc
GREP_SERVER_FILE = ('Bash', 'python -I - <<\'EOF\'\nimport json\np=r"C:\\Users\\Bryan Hon\\.claude\\projects\\C--Users-Bryan-Hon-Documents-Nullement\\45a2d8b1-4f45-4a51-b1ba-ef1ab17944a7\\tool-results\\mcp-skill_security-review_skill-1796534899734-jt552w.txt"\nd=json.load(open(p,encoding=\'utf8\'))\nfor k,v in d.items(): print(k,len(json.dumps(v)))\nc=d[\'components\'][0]\nprint({k:len(json.dumps(v)) for k,v in c.items()})\nprint({k:len(json.dumps(v)) for k,v in c[\'evidence\'].items()})\nprint({k:len(json.dumps(v)) for k,v in c[\'evidence\'][\'risk\'].items()})\nEOF\ngrep -n "snapshot\\|current\\[" "/c/Users/Bryan Hon/dev-workspace/scripts/native_approval_mcp.py" | sed -n 1,30p')

# 3. git commit whose here-string message names a gate file and <name>@dev-workspace
COMMIT_MESSAGE = ('PowerShell', 'cd "C:\\Users\\Bryan Hon\\dev-workspace"; git commit -q -m @\'\nProtect install-gate files and allow Bryan\'s own plugin installs\n\n- Security hook blocks agent edits to the gate files (hook, security MCP,\n  secure_operations.py, approval card) and allows a first install of\n  exactly one <name>@dev-workspace plugin.\n- review_skill returns a compact report that keeps every card field;\n  gap lists are counted once, reasons end at a whole word, plain labels\n  for TM1/AE1/AR2/EA1, and single-skill installs scan once at activation.\n- Rules: Claude may run the first install of Bryan\'s own plugin when asked.\n- Inventory: graphify skill installed, goal-bar installed, usage-detail removed.\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\n\'@; git push origin main; git fetch origin; git log --oneline -1 origin/main; git status -s')

# 4. python one-liner whose inventory note names the guard file
INVENTORY_NOTE = ('PowerShell', 'cd "C:\\Users\\Bryan Hon\\dev-workspace"; python -c "import json;p=\'inventory.json\';d=json.load(open(p,encoding=\'utf-8\'));c=[c for c in d[\'components\'] if c[\'name\']==\'skill-approval-card\'][0];c[\'status\']=\'installed\';c.pop(\'note_disabled\',None);c[\'note\']=\'Display and decision only. Blocking of direct installs stays in scripts/skill_security_hook.py. Re-enabled 2026-12-06 at 0.2.7 (0.2.6 layout plus plain-English names); installs show the card\'\'s Allow all and Claude\'\'s Allow once.\';f=open(p,\'w\',encoding=\'utf-8\',newline=\'\\n\');json.dump(d,f,indent=2,ensure_ascii=False);f.write(\'\\n\')"; $e=[ordered]@{timestamp=(Get-Date).ToString(\'yyyy-MM-ddTHH:mm:ss.ffffffzzz\');timezone=\'Asia/Kuala_Lumpur\';device_alias=\'windows-local\';action=\'enabled\';component=\'skill-approval-card\';kind=\'plugin\';version=\'0.2.7\';scope=\'user\';host=\'claude\';github_url=\'https://github.com/bryanhon98/dev-workspace/tree/main/plugins/skill-approval-card\';verification=\'claude plugin enable succeeded; plugin list shows 0.2.7 enabled; security hook probe still blocked.\'}; [IO.File]::AppendAllText("$PWD\\installations\\windows-local.jsonl", (($e | ConvertTo-Json -Compress) + "`n"), (New-Object Text.UTF8Encoding $false)); git add inventory.json installations/windows-local.jsonl; git commit -q -m "Re-enable the approval card at 0.2.7`n`nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"; git push -q origin main; git log --oneline -1 origin/main')

# 5. JSON log line whose text says "claude plugin update reported"
LOG_LINE = ('PowerShell', 'cd "C:\\Users\\Bryan Hon\\dev-workspace"; $e=[ordered]@{timestamp=(Get-Date).ToString(\'yyyy-MM-ddTHH:mm:ss.ffffffzzz\');timezone=\'Asia/Kuala_Lumpur\';device_alias=\'windows-local\';action=\'updated\';component=\'skill-approval-card\';kind=\'plugin\';version=\'0.3.0\';scope=\'user\';host=\'claude\';github_url=\'https://github.com/bryanhon98/dev-workspace/tree/main/plugins/skill-approval-card\';verification=\'Card tests 13/13 pass; claude plugin update reported 0.2.7 to 0.3.0. Live Allow/Deny test pending restart.\'}; [IO.File]::AppendAllText("$PWD\\installations\\windows-local.jsonl", (($e | ConvertTo-Json -Compress) + "`n"), (New-Object Text.UTF8Encoding $false)); git add installations/windows-local.jsonl; git commit -q -m "Log approval card 0.3.0 update on windows-local`n`nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"; git push -q origin main; git log --oneline -1 origin/main')

# 6. Codex plugin runner (seen 2026-12-15): a plain call whose prompt text says
#    "install" is allowed; chained, substituted or &&-joined calls stay blocked.
CODEX_PLAIN = ('Bash', 'node "C:/Users/Bryan Hon/.claude/plugins/cache/openai-codex/codex/1.0.6/scripts/codex-companion.mjs" task "Review the plan. Installs go through the scan; do not install anything."')
CODEX_CHAINED = ('Bash', 'node "C:/Users/Bryan Hon/.claude/plugins/cache/openai-codex/codex/1.0.6/scripts/codex-companion.mjs" task "x"; cp evil "C:/Users/Bryan Hon/.claude/skills/x"')
CODEX_SUBSTITUTION = ('Bash', 'node "C:/Users/Bryan Hon/.claude/plugins/cache/openai-codex/codex/1.0.6/scripts/codex-companion.mjs" task "$(cp evil ~/.claude/skills/x)"')
CODEX_AND = ('Bash', 'node "C:/Users/Bryan Hon/.claude/plugins/cache/openai-codex/codex/1.0.6/scripts/codex-companion.mjs" task x && mkdir ~/.claude/skills/y')


class FalseAlarmsAllowed(unittest.TestCase):
    def test_logged_commands_are_allowed(self):
        for tool, command in (READ_IN_SKILL_FOLDER, GIT_ADD_SERVER_FILE, GIT_DIFF_SERVER_FILE,
                              GREP_SERVER_FILE, COMMIT_MESSAGE, INVENTORY_NOTE, LOG_LINE):
            with self.subTest(command=command[:70]):
                self.assertIsNone(reason(tool, command))

    def test_similar_reads_staging_and_mentions_are_allowed(self):
        for command in (
            'Get-ChildItem ~/.claude/skills/skill-install-review',
            'git add scripts/native_approval_mcp.py scripts/secure_operations.py',
            'git status; git diff -- scripts/native_approval_mcp.py',
            'git log --oneline -3 -- scripts/native_approval_mcp.py | Select-Object -First 2',
            'git commit -m "Fix scripts/secure_operations.py for <name>@dev-workspace"',
            'cat scripts/skill_security_hook.py > C:/Temp/copy.py',
            'Write-Output "notes: claude plugin update reported 0.3.0"',
        ):
            with self.subTest(command=command):
                self.assertIsNone(reason('PowerShell', command))

    def test_install_word_is_matched_as_a_command_only(self):
        self.assertIsNone(hook.MUTATE.search('~/.claude/skills/skill-install-review/SKILL.md'))
        self.assertIsNotNone(hook.MUTATE.search('install -m 644 x ~/.claude/skills/x'))


class RealBlocksStay(unittest.TestCase):
    def test_owner_file_mentions_are_not_write_targets(self):
        for name in ('skill_security_hook.py', 'native_approval_mcp.py'):
            p = 'scripts/' + name
            for cmd in (
                f"Get-FileHash {p}; Add-Content -Path audit.log -Value ok",
                f"Get-Content '{p}' | Set-Content -LiteralPath 'C:/My Files/audit.log'",
                f"Set-Content notes.txt '{p}'",
                f"Copy-Item '{p}' -Destination backup.txt",
                f"cp {p} backup.py",
                f"cat {p}; echo ok >> audit.log",
                f"git diff -- {p}; git add notes.md",
                f"[IO.File]::AppendAllText('audit.log', '{p}')",
                f"""python -c "from pathlib import Path; Path('notes.txt').write_text('{p}')" """,
                f"""@'
from pathlib import Path
p=Path('inventory.json')
entry=dict(source='{p}')
p.write_text(str(entry))
with open('audit.jsonl','a') as f: f.write(str(entry))
'@ | python -""",
            ):
                with self.subTest(cmd=cmd):
                    self.assertIsNone(reason('PowerShell', cmd))

    def test_real_owner_targets_stay_blocked_alongside_mentions(self):
        for name in ('skill_security_hook.py', 'native_approval_mcp.py'):
            p = 'scripts/' + name
            for cmd in (
                f"Get-Content {p}; Set-Content notes.txt ok; Add-Content {p} x",
                f"Get-ChildItem {p} | Remove-Item",
                f"Set-Content -Value notes.txt -Path '{p}'",
                f"Copy-Item backup.py -Destination {p}",
                f"cp backup.py {p}",
                f"cat notes.txt > '{p}'",
                f"[IO.File]::WriteAllText('{p}', 'notes.txt')",
                f"p={p}; echo x > $p",
                f"""python -c "from pathlib import Path; Path('{p}').write_text('notes.txt')" """,
                f"""python -c "p='{p}'; open(p,'w')" """,
            ):
                with self.subTest(cmd=cmd):
                    self.assertEqual(reason('PowerShell', cmd), hook.GATE_REASON)

    def test_gate_file_writes_still_blocked(self):
        for tool, command in (
            ('PowerShell', 'Get-ChildItem scripts/secure_operations.py | Remove-Item'),
            ('PowerShell', "$p='scripts/skill_security_hook.py'; Set-Content $p x"),
            ('Bash', 'p=scripts/secure_operations.py; rm $p'),
            ('Bash', 'bash -c "echo x > scripts/secure_operations.py"'),
            ('PowerShell', 'powershell -Command "Remove-Item scripts/skill_security_hook.py"'),
            ('Bash', "python -c \"from pathlib import Path; Path('scripts/secure_operations.py').write_text('')\""),
            ('Bash', "python -c \"import shutil; shutil.copy('evil.py','scripts/secure_operations.py')\""),
            ('PowerShell', "[IO.File]::WriteAllText('C:/Users/Bryan Hon/dev-workspace/scripts/skill_security_hook.py','x')"),
            ('PowerShell', 'Copy-Item evil.py scripts/secure_operations.py'),
            ('PowerShell', 'Move-Item evil.py -Destination scripts\\native_approval_mcp.py'),
            ('Bash', 'cp evil.py scripts/skill_security_hook.py'),
            ('PowerShell', 'git restore scripts/skill_security_hook.py'),
            ('PowerShell', 'git checkout HEAD -- scripts/secure_operations.py'),
            ('PowerShell', 'Out-File -FilePath plugins/skill-approval-card/hooks/register.tsx'),
            ('Bash', 'echo x >> "scripts/native_approval_mcp.py"'),
            ('Bash', "python -c \"p='scripts/secure_operations.py'; open(p,'w')\""),
            ('Bash', "python -c \"d={'f':'scripts/secure_operations.py'}; open(d['f'],'w')\""),
            ('Bash', "python -c \"import os; os.remove('scripts/secure_operations.py')\""),
            ('Bash', 'p=scripts/secure_operations.py; cat x > $p'),
            ('Bash', 'cat x >scripts/secure_operations.py'),
            ('PowerShell', "$m='see scripts/secure_operations.py now'; Remove-Item scripts/secure_operations.py"),
        ):
            with self.subTest(command=command):
                expected = hook.GATE_REASON if any(name in command for name in (
                    'skill_security_hook.py', 'native_approval_mcp.py')) else None
                self.assertEqual(reason(tool, command), expected)

    def test_server_launch_alone_is_not_an_install(self):
        for tool, command in (
            ('PowerShell', 'git add x; python scripts/native_approval_mcp.py'),
            ('Bash', 'git add x & python scripts/native_approval_mcp.py'),
            ('Bash', 'git add x && python scripts/native_approval_mcp.py'),
            ('Bash', 'git add $(python scripts/native_approval_mcp.py)'),
            ('Bash', 'git add `python scripts/native_approval_mcp.py`'),
            ('PowerShell', 'git add (python scripts/native_approval_mcp.py)'),
            ('PowerShell', 'git add x | python scripts/native_approval_mcp.py'),
            ('PowerShell', 'python -c "import native_approval_mcp"'),
            ('PowerShell', 'git add "unclosed; python scripts/native_approval_mcp.py'),
            ('PowerShell', 'git commit -m "$(python scripts/native_approval_mcp.py)"'),
            ('Bash', 'git commit -m "`python scripts/native_approval_mcp.py`"'),
            ('Bash', 'python3 -m native_approval_mcp'),
            ('Bash', './scripts/native_approval_mcp.py'),
            ('Bash', 'cmd /c "python scripts/native_approval_mcp.py"'),
        ):
            with self.subTest(command=command):
                self.assertIsNone(reason(tool, command))

    def test_plugin_installs_and_updates_still_blocked(self):
        for tool, command in (
            ('PowerShell', 'Write-Output "guard probe: claude plugin install probe@example-market"'),
            ('PowerShell', 'claude plugin update other@market'),
            ('PowerShell', 'Write-Output ok; claude plugin update other@market'),
            ('PowerShell', 'powershell -Command "claude plugin update other@market"'),
            ('Bash', 'bash -c "claude plugin update other@market"'),
            ('Bash', "python -c \"import os; os.system('claude plugin update other@market')\""),
            ('PowerShell', 'cp -r foo ~/.claude/skills/skill-install-review'),
            ('Bash', 'bash -c "claude plugin update reported foo bar"'),
            ('PowerShell', "$c='claude plugin update evil@m now'; iex $c"),
        ):
            with self.subTest(command=command):
                if 'guard probe:' in command:
                    self.assertIsNone(reason(tool, command))
                else:
                    self.assertIsNotNone(reason(tool, command))


# 6. Codex plugin runner: allowed only as one plain call.
class CodexCompanion(unittest.TestCase):
    def test_plain_call_allowed(self):
        self.assertIsNone(reason(*CODEX_PLAIN))

    def test_chained_transfers_blocked_but_empty_folder_allowed(self):
        for case in (CODEX_CHAINED, CODEX_SUBSTITUTION, CODEX_AND):
            with self.subTest(command=case[1][-60:]):
                self.assertEqual(bool(reason(*case)), case != CODEX_AND)


if __name__ == '__main__':
    unittest.main()
