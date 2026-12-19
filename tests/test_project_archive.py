import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import focus
import project_note as notes


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.home = self.base / "local"
        self.root = self.base / "a" / "demo"
        self.root.mkdir(parents=True)
        self.p = notes.note_path(self.root, self.home)
        self.empty = hashlib.sha256(b"").hexdigest()

    def test_legacy_and_conflict(self):
        self.p.parent.mkdir(parents=True)
        self.p.write_bytes(b"old\r\nvalue\r\n")
        digest = notes.read(self.p)[0]
        notes.save(self.p, digest, "old\nvalue")
        with self.assertRaises(ValueError):
            notes.save(self.p, self.empty, "wrong")
        self.assertFalse(notes.folder_for(self.p).exists())
        notes.save(self.p, digest, "current")
        self.assertEqual(notes.read(self.p)[1], "current\n")
        self.assertIn("old\nvalue", notes.show(self.p, 1))
        self.assertEqual(list(self.root.iterdir()), [])
        self.assertFalse(self.p.with_suffix(".lock").exists())

    def test_archive_write_failure_preserves_original(self):
        notes.save(self.p, self.empty, "A")
        with mock.patch.object(notes, "atomic_write", side_effect=OSError):
            with self.assertRaises(OSError):
                notes.save(self.p, notes.read(self.p)[0], "B")
        self.assertEqual(notes.read(self.p)[1], "A\n")
        notes.save(self.p, notes.read(self.p)[0], "B", archive=False)
        self.assertEqual(list(notes.entries(self.p)), [])

    def test_scope_and_read_only(self):
        self.assertEqual(list(notes.find(self.p, "foo")), [])
        self.assertFalse(self.home.exists())
        other = self.base / "b" / "demo"
        other.mkdir(parents=True)
        q = notes.note_path(other, self.home)
        notes.record(self.p, "decision:billing", "B73 keep offsets")
        self.assertEqual(list(notes.find(q, "B73")), [])
        self.assertEqual(notes.read(self.p), (self.empty, ""))
        with self.assertRaises(ValueError):
            notes.show(q, 1)

    def test_versions_duplicates_and_limits(self):
        self.assertEqual(notes.record(self.p, "decision:ttl", "old P8 60 min"), 1)
        notes.record(self.p, "failure:ttl", "P80 unrelated")
        self.assertEqual(notes.record(self.p, "decision:ttl", "old P8 60 min\r\n"), 1)
        self.assertEqual(notes.record(self.p, "decision:ttl", "new 12 min"), 3)
        self.assertEqual(list(notes.find(self.p, "P8")), [])
        self.assertEqual(len(list(notes.find(self.p, "P8", history=True))), 1)
        self.assertIn("new", next(notes.find(self.p, "decision:ttl")))
        self.assertIn("P8", notes.show(self.p, 1))
        self.assertEqual(len(list(notes.find(self.p, "ttl", 1))), 1)
        self.assertEqual(list(notes.find(self.p, "ttl 60")), [])

    def test_full_text_for_long_body(self):
        details = "rationale " * 470 + "issue Z912 你好"
        n = notes.record(self.p, "milestone:release-8", details)
        result = next(notes.find(self.p, "z912 你好"))
        self.assertIn("Z912", result)
        self.assertIn(f"--show {n}", result)
        self.assertLess(len(result), 570)
        self.assertIn(details, notes.show(self.p, n))

    def test_invalid_and_locked(self):
        for key in ["../bad", "decision:../foo", "X", "checkpoint", "decision:\n"]:
            with self.assertRaises(ValueError):
                notes.record(self.p, key, "bad")
        for value in [" ", "a" * 8001]:
            with self.assertRaises(ValueError):
                notes.record(self.p, "decision:abc", value)
        with self.assertRaises(ValueError):
            list(notes.find(self.p, " "))
        with notes.locked(self.p):
            with self.assertRaises(FileExistsError):
                notes.record(self.p, "failure:job", "diagnosis")

    def test_symlink_rejected(self):
        self.p.parent.mkdir(parents=True)
        try:
            notes.folder_for(self.p).symlink_to(self.root, target_is_directory=True)
        except OSError as err:
            self.skipTest(str(err))
        with self.assertRaises(ValueError):
            notes.record(self.p, "failure:job", "bad")
        self.assertEqual(list(self.root.iterdir()), [])

    def test_snapshot_reference_does_not_hide_detailed_fix(self):
        notes.record(self.p, "failure:cache", "FALCON fix FX37485")
        notes.save(self.p, self.empty, "See FALCON")
        notes.save(self.p, notes.read(self.p)[0], "Current")
        hit, = notes.find(self.p, "FALCON", limit=1)
        self.assertIn("FX37485", hit)

    def test_cli_unicode(self):
        def call(*args, data=None):
            return subprocess.run([sys.executable, str(SCRIPTS / "project_note.py"),
                                   str(self.root), *args], input=data,
                                  env=dict(os.environ, CODEX_HOME=str(self.home)),
                                  capture_output=True, check=True).stdout.decode("utf-8").strip()
        text = "M42 • 成功"
        self.assertEqual(call("--record", "decision:sample", data=text.encode("utf-8-sig")), "1")
        self.assertIn(text, call("--find", "M42"))
        self.assertIn(text, call("--show", "1"))
        self.assertEqual(call(), self.empty)


class FocusTests(unittest.TestCase):
    def test_log_context(self):
        out = list(focus.focus(["ok", "WARN disk", "AssertionError: F84",
                                "Ran 17 tests", "FAILED (failures=1)", "End42"], "log", ["End42"]))
        self.assertEqual(len(out), 5)
        self.assertEqual(out[0], "2 WARN disk")
        self.assertEqual(out[-1], "6 End42")

    def test_bounds(self):
        out = list(focus.focus(["ERROR " + str(i) for i in range(100)], "log", limit=4))
        self.assertEqual(len(out), 5)
        self.assertIn("96 of 100", out[2])
        self.assertEqual(out[-1], "100 ERROR 99")
        self.assertIn("clipped", next(focus.focus(["ERROR " + "x"*900], "log")))
        self.assertIn("no matching", next(focus.focus([], "diff")))

    def test_diff_removals_and_renames(self):
        lines = ["diff --git a/k b/k", "--- a/k", "+++ b/k", "@@ -1 +1 @@",
                 "-policy = no", "+policy = yes", "+noise", "diff --git a/x b/y",
                 "rename from x", "rename to y", "diff --git a/z b/z",
                 "Binary files a/z and b/z differ"]
        out = list(focus.focus(lines, "diff", ["policy"]))
        self.assertEqual(out[:3], ["a/k b/k", "-policy = no", "+policy = yes"])
        self.assertNotIn("+noise", out)
        self.assertIn("rename to y", out)
        self.assertIn("Binary files a/z and b/z differ", out)
