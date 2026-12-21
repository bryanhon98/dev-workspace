import sys
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import project_note as notes
import continuity


class ReviewTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = notes.note_path(tmp.name, Path(tmp.name) / "home")

    def test_fields_and_prior_constraint(self):
        body = "Limits: no API-19\nState: rev7\nChoice: What: X over Y | Why: simpler | Risk: delays\nProof: OK\nNext: release"
        self.assertEqual(list(notes.review(body)), [])
        self.assertEqual(list(notes.review(body.replace(":", " —"))), [])
        self.assertEqual(list(notes.review(body.replace("Limits:", "- **Limits:**"))), [])
        self.assertTrue(list(notes.review(body.replace("no API-19", ""))))
        self.assertEqual(len(list(notes.review(body.replace("API-19", "API-192"), body))), 1)
        self.assertIn("Next", next(notes.review(body.split("Next")[0])))

    def test_stable_priority_and_search_history(self):
        p = self.path
        notes.record(p, "critical:limits", "S9 old")
        notes.record(p, "critical:limits", "S9 new")
        notes.record(p, "decision:choice", "S9 decision")
        notes.record(p, "milestone:also", "S9 decision")
        notes.record(p, "temporary:build", "S9 build")
        rows = list(notes.find(p, "S9"))
        self.assertEqual(len(rows), 3)
        self.assertIn("S9 new", rows[0])
        self.assertIn("S9 decision", rows[1])
        self.assertIn("S9 build", rows[2])
        self.assertEqual(len(list(notes.find(p, "S9", limit=10, history=True))), 5)
        self.assertFalse(list(notes.find(p, "old")))

    def test_recovery_preserves_limits_without_temporary_context(self):
        p = self.path
        notes.record(p, "critical:policy", "retired")
        notes.record(p, "critical:policy", "NO_EXPORT")
        notes.save(p, notes.read(p)[0], "Current")
        notes.record(p, "temporary:task", "scratch")
        out = continuity.restore(p)["hookSpecificOutput"]["additionalContext"]
        self.assertIn("NO_EXPORT", out)
        self.assertNotIn("retired", out)
        self.assertNotIn("scratch", out)

    def test_indexed_matches_scan(self):
        p = self.path
        for i in range(35):
            notes.record(p, f"decision:test-{i}", f"Text D-{i} Montréal")
        for q in ("D-24", "Montréal", "decision:test-3", "D-77", "Text D-19"):
            indexed = list(notes.find(p, q))
            with patch("note_index.candidates", side_effect=lambda p, w, rows: rows):
                self.assertEqual(indexed, list(notes.find(p, q)))
        self.assertTrue(p.with_suffix(".index.sqlite3").exists())
