"""Rehearse Codex project memory setup without touching a user's Codex home."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


class RestoreTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name) / "test home"
        self.home.mkdir()
        self.env = dict(os.environ, CODEX_HOME=str(self.home))
        for name in ("CODEX_THREAD_ID", "CODEX_SESSION_ID", "CODEX_TOOL_CALL_ID"):
            self.env.pop(name, None)
        self.config = self.home / "config.toml"
        self.config.write_text("model_auto_compact_token_limit = 200000\n[memories]\n"
                               "use_memories = false\ngenerate_memories = false\n")
        self.hooks = self.home / "hooks.json"
        self.hooks.write_text('{"hooks":{}}')

    def cli(self, script, *args, data="", ok=True):
        result = subprocess.run([sys.executable, "-I", "-S", SCRIPTS / script, *args],
                                env=self.env, input=data.encode(), capture_output=True)
        self.assertEqual(result.returncode == 0, ok, result.stderr.decode(errors="replace"))
        return result.stdout.decode()

    def config_call(self, arg, **kw):
        return self.cli("configure_continuity.py", arg, **kw)

    def test_fresh_restore(self):
        for action in ("--install-rules", "--check"):
            # setup imports local modules using the normal script search path.
            subprocess.run([sys.executable, SCRIPTS / "setup.py", "--host", "codex",
                            "--home", self.home, action], env=self.env, check=True, capture_output=True)
        rules = (self.home / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("--with critical:slug", rules)
        self.assertIn((SCRIPTS / "project_note.py").as_posix(), rules)
        self.assertIn("Stop", self.config_call("--check", ok=False))
        original = self.config.read_bytes()
        self.config_call("--install")
        installed = self.hooks.read_bytes()
        self.config_call("--install")
        self.config_call("--check")
        self.assertEqual(self.config.read_bytes(), original)
        self.assertEqual(self.hooks.read_bytes(), installed)
        self.assertEqual(set(json.loads(installed)["hooks"]), {"PreCompact", "PostToolUse", "SessionStart", "Stop"})
        root = self.home.parent / "test project"
        root.mkdir()
        digest = self.cli("project_note.py", root).strip()
        note = ("Limits: Hold TT52\nState: staged\nChoice: What: wait | Why: review | Risk: duplicate\n"
                "Proof: confirmed\nNext: verify clearance")
        receipt = self.cli("project_note.py", root, "--save", digest, "--with", "critical:hold", data=note)
        self.assertIn("verified record=", receipt)
        def hook(event, **fields):
            return self.cli("continuity.py", data=json.dumps(dict(
                hook_event_name=event, cwd=str(root), session_id="restore-test", turn_id="one", **fields)))
        hook("PostToolUse", tool_name="Bash")
        self.assertFalse(hook("Stop", last_assistant_message="Read-only recap."))
        self.assertFalse(hook("PreCompact", trigger="manual"))
        self.assertIn("TT52", hook("SessionStart", source="compact"))
        self.config_call("--remove")
        self.assertEqual(json.loads(self.hooks.read_bytes()), {"hooks": {}})
        self.assertEqual(self.config.read_bytes(), original)
        self.assertIn("TT52", self.cli("project_note.py", root))

    def test_config_drift(self):
        self.config_call("--install")
        text = self.config.read_text().replace("200000", "100000").replace("false", "true")
        self.config.write_text(text)
        self.hooks.write_text('{"hooks":{"Stop":[{"command":"continuity.py"}]}}')
        output = self.config_call("--check", ok=False)
        for label in ("Threshold", "use_memories", "generate_memories", "Stop", "hooks.json"):
            self.assertIn(label, output)
