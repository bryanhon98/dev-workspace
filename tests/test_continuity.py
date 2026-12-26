import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest import mock
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import configure_continuity as config
import continuity
import project_note as notes


class ContinuityTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        base = Path(folder.name)
        self.home, self.root = base / "home", base / "repo"
        (self.root / ".git").mkdir(parents=True)
        self.path = notes.note_path(self.root, self.home)

    def event(self, name, cwd=None, **extra):
        payload = dict(hook_event_name=name, cwd=str(cwd or self.root),
                       transcript_path="never-open", tool_input="NEVER_KEEP", tool_response="NEVER_KEEP")
        return continuity.handle(dict(payload, **extra), self.home)

    def restored(self, cwd=None):
        response = self.event("SessionStart", cwd, source="compact")
        if not response:
            return {}
        data = response["hookSpecificOutput"]
        self.assertEqual(data["hookEventName"], "SessionStart")
        return json.loads(data["additionalContext"].split("\n", 1)[1])

    def save(self, value, path=None):
        path = path or self.path
        notes.save(path, notes.read(path)[0], value)

    def test_empty_and_noncompact(self):
        self.assertFalse(self.restored())
        self.assertFalse(self.event("Stop"))
        self.assertFalse(self.home.exists())
        self.save("checked")
        for source in ("fork", "startup", "resume", "clear"):
            self.assertFalse(self.event("SessionStart", source=source))
        self.assertFalse(self.event("PreCompact", trigger="bad"))
        self.assertFalse(self.event("Stop", agent_id="child"))
        self.assertFalse(list(notes.entries(self.path)))

    def test_snapshot_both_triggers_and_stop(self):
        self.save("release 1")
        for trigger in ("manual", "auto"):
            self.assertFalse(self.event("PreCompact", trigger=trigger))
        self.assertEqual(len(list(notes.entries(self.path))), 1)
        self.assertTrue(notes.show(self.path, 1).endswith("release 1"))
        self.save("release 2")
        self.event("Stop")
        self.assertEqual(len(list(notes.entries(self.path))), 2)
        self.assertEqual(self.restored(), {"checkpoint": "release 2"})

    def test_records_corrections_and_budget(self):
        notes.record(self.path, "decision:one", "x" * 7900 + "END")
        self.assertLess(len(self.restored()["recent"][2]), 480)
        self.assertTrue(self.restored()["recent"][2].endswith("END"))
        self.save("replacement")
        os.utime(self.path, (1900000000, 1900000000))
        self.assertEqual(self.restored(), {"checkpoint": "replacement"})
        os.utime(self.path, (1000000000, 1000000000))
        notes.record(self.path, "decision:one", "updated")
        self.event("PreCompact", trigger="manual")
        self.assertEqual(self.restored()["recent"][2], "updated")

    def test_scope(self):
        self.save("parent")
        nested = self.root / "child"
        sub = nested / "src"
        sub.mkdir(parents=True)
        self.assertEqual(self.restored(sub)["checkpoint"], "parent")
        self.save("nested", notes.note_path(nested, self.home))
        self.assertEqual(self.restored(sub)["checkpoint"], "nested")
        (sub / ".git").mkdir()
        self.assertEqual(self.restored(sub), {})
        self.assertEqual(self.restored(Path.home()), {})

    def test_interleaved_interval_resets_after_save(self):
        self.save("start")
        for i in range(1, 10):
            for session in ("NEVER_KEEP_A", "NEVER_KEEP_B"):
                self.assertEqual(bool(self.event("PostToolUse", session_id=session)), i == 8)
        self.assertEqual(len(list(notes.entries(self.path))), 1)
        self.save("next")
        for i in range(1, 9):
            self.assertEqual(bool(self.event("PostToolUse", session_id="NEVER_KEEP_A")), i == 8)
        for path in self.home.rglob("*"):
            if path.is_file():
                self.assertNotIn(b"NEVER_KEEP", path.read_bytes())

    def test_failure_does_not_disclose_paths_or_block(self):
        payload = b'{"cwd":"private-missing","hook_event_name":"Stop"}'
        out = subprocess.check_output([sys.executable, "-I", "-S", str(SCRIPTS / "continuity.py")],
                                      env=dict(os.environ, CODEX_HOME=str(self.home)), input=payload)
        self.assertEqual(list(json.loads(out)), ["systemMessage"])
        self.assertNotIn(b"private-missing", out)

    def test_registration_preserves_other_events_and_trust(self):
        path = self.root / "config.toml"
        original = b'# comment\n[hooks.state.sample]\nenabled = true\n'
        path.write_bytes(original)
        other = self.root / "hooks.json"
        existing = {"hooks": {"Stop": [{"hooks": [{"command": "memory"}]}],
                              "PreToolUse": [{"hooks": [{"command": "guard"}]}]}}
        other.write_text(json.dumps(existing))
        self.assertTrue(config.update(path, False))
        installed = other.read_bytes()
        self.assertFalse(config.update(path, False))
        self.assertEqual(other.read_bytes(), installed)
        self.assertEqual(json.loads(installed)["hooks"]["Stop"][0], existing["hooks"]["Stop"][0])
        self.assertTrue(config.update(path, True))
        self.assertFalse(config.update(path, True))
        self.assertEqual(json.loads(other.read_bytes()), existing)
        self.assertEqual(path.read_bytes(), original)
        self.assertEqual(len(list(self.root.glob("hooks.json.before-continuity-*"))), 2)

    def test_legacy_migration_and_repeat(self):
        path = self.root / "config.toml"
        before = b'\xef\xbb\xbf[hooks.state.sample]\r\nenabled = true\r\n'
        after = b'[features]\nhooks = true\n'
        block = config.render().replace("\n", "\r\n").encode()
        path.write_bytes(before + block + after)
        self.assertTrue(config.update(path, False))
        self.assertEqual(path.read_bytes(), before + after)
        other = self.root / "hooks.json"
        installed = other.read_bytes()
        self.assertEqual(set(json.loads(installed)["hooks"]), set(config.EVENTS))
        path.write_bytes(before + block + after)
        self.assertTrue(config.update(path, False))
        self.assertEqual(other.read_bytes(), installed)
        self.assertFalse(config.update(path, False))

    def test_refuse_ambiguous_migration(self):
        path = self.root / "config.toml"
        other = self.root / "hooks.json"
        for text, data in [
            (config.render().replace("timeout = 5", "timeout = 9"), "{}"),
            ("[[hooks.Stop]]\nhooks = []\n", "{}"),
            (config.render(), '{"hooks":{},"hooks":{}}'),
            (config.render(), '{"hooks":{"Stop":[{"command":"continuity.py"}]}}'),
        ]:
            path.write_bytes(text.encode())
            other.write_bytes(data.encode())
            with self.assertRaises(ValueError):
                config.update(path, False)
            self.assertEqual(path.read_bytes(), text.encode())
            self.assertEqual(other.read_bytes(), data.encode())

    def test_rollback_on_toml_write_failure(self):
        path = self.root / "config.toml"
        path.write_bytes(config.render().encode())
        other = self.root / "hooks.json"
        other.write_bytes(b'{"hooks":{}}')
        real = config.replace

        def fail_second(target, old, new):
            if target == path:
                raise PermissionError()
            real(target, old, new)

        with mock.patch.object(config, "replace", fail_second), self.assertRaises(PermissionError):
            config.update(path, False)
        self.assertEqual(other.read_bytes(), b'{"hooks":{}}')
        self.assertEqual(path.read_bytes(), config.render().encode())
