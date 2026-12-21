import os
from pathlib import Path
import sys
import subprocess
import tempfile
import unittest
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import project_note as n

BODY = """Limits: Hold VX49
State: reviewed
Choice: What: staging only | Why: isolation | Risk: duplicate labels
Proof: tested
Next: wait"""


class CombinedTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.root = self.home / "project"
        self.root.mkdir()
        self.p = n.note_path(self.root, self.home)

    def commit(self, value=BODY, topic="critical:hold"):
        return n.save_checked(self.p, n.read(self.p)[0], value, topic=topic)

    def test_cli_and_verified_archive(self):
        def run(value):
            return subprocess.check_output([sys.executable, str(SCRIPTS / "project_note.py"),
                str(self.root), "--save", n.read(self.p)[0], "--with", "critical:hold"],
                env=dict(os.environ, CODEX_HOME=str(self.home)), input=value.encode()).decode()
        value = BODY + "\nDetail: No printing"
        self.assertIn("saved verified record=1", run(value))
        self.assertIn("unchanged verified record=1", run(value))
        self.assertIn("No printing", n.show(self.p, 1))
        self.assertIn("VX49", n.show(self.p, 1))
        self.assertEqual(n.read(self.p)[1].strip(), BODY)
        self.assertEqual(len(list(n.entries(self.p))), 1)

    def test_id_formatting_only(self):
        first = BODY.replace("What:", "[critical ID 2] What:").replace("Limits:", "**Limits:**")
        second = BODY.replace("What:", "What: (critical ID 2)")
        self.commit(first)
        with patch.object(n, "atomic_write", side_effect=AssertionError("duplicate write")):
            self.commit(second)
        self.assertEqual(n.read(self.p)[1].strip(), second)

    def test_changed_facts_and_old_history(self):
        self.commit()
        revised = BODY.replace("VX49", "VX50").replace("only", "ONLY")
        self.commit(revised)
        self.assertIn("VX49", n.show(self.p, 2))
        self.assertIn("VX50", n.show(self.p, 3))
        self.assertIn("ONLY", n.show(self.p, 3))

    def test_invalid_data_or_conflict_writes_nothing(self):
        for topic, text in (("invalid", BODY), ("critical:x", "State: incomplete"),
                            ("critical:x", BODY.replace("Why:", "Other:")),
                            ("decision:x", BODY + "\nDetail: " + "z"*8000)):
            with self.assertRaises(ValueError):
                self.commit(text, topic)
        with self.assertRaises(ValueError):
            n.save_checked(self.p, "stale", BODY, topic="critical:x")
        self.assertFalse(self.p.exists())
        self.assertFalse(list(n.entries(self.p)))

    def test_recover_after_archive_error(self):
        with patch.object(n, "append_locked", side_effect=OSError("full")):
            with self.assertRaisesRegex(ValueError, "record unverified"):
                self.commit()
        self.assertEqual(n.read(self.p)[1].strip(), BODY)
        self.assertEqual(self.commit()[-1], 1)

    def test_verify_readback_and_failure_detail(self):
        with patch.object(n, "show", return_value="bad"):
            with self.assertRaisesRegex(ValueError, "record unverified"):
                self.commit(topic="failure:release")
        self.assertIn("Proof: tested", n.show(self.p, 1))

    def test_legacy_and_values_preserved(self):
        before = "Earlier notes\nDetail: archive\n"
        self.commit(before + BODY)
        self.assertEqual(n.read(self.p)[1].strip(), before + BODY)
        self.assertEqual(n.formatted("free text\nWhat: unknown"), "free text\nWhat: unknown")
        self.assertIn("A  B", n.formatted(BODY.replace("isolation", "A  B")))
