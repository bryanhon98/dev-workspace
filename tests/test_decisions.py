import sys
from pathlib import Path
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import project_note as n
import continuity as c


class DecisionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.p = n.note_path(temp.name, Path(temp.name) / "private")

    def test_review_flags_omissions_without_inventing_reasons(self):
        text = "What: require T2 | Why: routing | Risk: duplicate shipment"
        self.assertEqual(list(n.decision_review(text)), [])
        self.assertEqual(list(n.decision_review("**What:** one\nWhy: unknown\nRisk if ignored: unknown")), [])
        self.assertIn("missing risk", next(n.decision_review("What: require T2 | Why: routing")))
        self.assertIn("missing why", next(n.decision_review("What: T2 | Why: | Risk: unknown")))
        self.assertIn("missing what", next(n.decision_review("old text")))
        self.assertIn("missing risk", list(n.review("Choice: What: T2 | Why: routing"))[-1])

    def test_recovery_balances_two_long_constraints(self):
        for name in ("red", "green"):
            text = "What: " + name + " x" * 800 + " | Why: deadline | Risk: delayed"
            n.record(self.p, "critical:" + name, text)
        import json
        payload = c.restore(self.p)["hookSpecificOutput"]["additionalContext"]
        pins = json.loads(payload.split("\n", 1)[1])["critical"]
        self.assertEqual(len(pins), 2)
        self.assertLessEqual(sum(len(row[2]) for row in pins), 480)
        for num, topic, snippet in pins:
            self.assertIn("Why: deadline", snippet)
            self.assertIn("Risk: delayed", snippet)
            self.assertIn("...", snippet)
            self.assertGreater(len(n.show(self.p, num)), 1500)

    def test_no_change_to_short_or_legacy_records(self):
        self.assertEqual(n.excerpt("legacy", 240), "legacy")
        self.assertTrue(n.excerpt("A"*700+"END", 240).endswith("END"))
        for width in (90, 120, 239, 480):
            msg = "What: X | Why: " + "Q"*800 + " | Risk: " + "R"*800
            self.assertLessEqual(len(n.excerpt(msg, width)), width)

    def test_first_edit_only_while_empty_and_periodic_still_runs(self):
        def send(tool):
            return c.tick(self.p, "session", tool)
        self.assertFalse(send("Bash"))
        self.assertIn("No active checkpoint", str(send("apply_patch")))
        for _ in range(5):
            self.assertFalse(send("apply_patch"))
        self.assertIn("Risk", str(send("Bash")))
        self.assertFalse(send("apply_patch"))
        n.save(self.p, n.read(self.p)[0], "active")
        self.assertFalse(c.tick(self.p, "another", "apply_patch"))
