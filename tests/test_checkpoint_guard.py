import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import checkpoint_guard as guard
import continuity
import project_note as notes


NOTE = ("Limits: hold QF82\nState: ready\nChoice: What: wait | Why: live printer | "
        "Risk: duplicates\nProof: checked\nNext: approval")


class GuardTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.root = self.home / "project"
        self.root.mkdir()
        self.path = notes.note_path(self.root, self.home)
        self.ledger = self.path.with_suffix(".verification.dat")

    def send(self, kind, **fields):
        event = dict(cwd=str(self.root), hook_event_name=kind, turn_id="turn",
                     session_id="private-session", tool_input="hidden-tool-data")
        return continuity.handle(dict(event, **fields), self.home)

    def state(self):
        return json.loads(self.ledger.read_text())[guard.key("private-session")]

    def save(self, value=NOTE):
        notes.save(self.path, notes.read(self.path)[0], value)

    def test_missing_then_verified(self):
        self.send("PostToolUse", tool_name="apply_patch")
        self.assertEqual(self.send("Stop")["decision"], "block")
        self.save()
        self.assertFalse(self.send("Stop", stop_hook_active=True))
        self.assertEqual(self.state()["save"], "verified")
        self.assertTrue(notes.show(self.path, 1).endswith(NOTE))

    def test_stale_or_incomplete_no_loop(self):
        self.save()
        self.send("PostToolUse", tool_name="apply_patch")
        self.assertEqual(self.send("Stop")["decision"], "block")
        self.save("State: partial")
        self.assertIn("systemMessage", self.send("Stop", stop_hook_active=True))
        self.assertEqual(self.state()["save"], "unverified")

    def test_decision_without_tools_and_privacy(self):
        self.assertEqual(self.send("Stop", last_assistant_message="Rejected hidden-project.")["decision"], "block")
        self.assertIn("systemMessage", self.send("Stop"))
        for fragment in ("hidden", "private-session", "Rejected"):
            self.assertNotIn(fragment, self.ledger.read_text())
        self.assertFalse(self.path.exists())

    def test_opt_out_and_read_only(self):
        self.assertFalse(self.send("Stop", last_assistant_message="Here is the time."))
        self.send("PostToolUse", tool_name="apply_patch")
        self.assertFalse(self.send("Stop", last_assistant_message="Updated. Do not save."))
        self.assertFalse(self.path.exists())

    def test_recovery_and_later_correction(self):
        self.save()
        self.send("PreCompact", trigger="auto")
        self.save(NOTE.replace("QF82", "QF99"))
        response = self.send("SessionStart", source="compact")
        self.assertIn("QF99", str(response))
        self.assertEqual(self.state()["recovery"], "updated")
        self.assertNotIn("QF99", self.ledger.read_text())
        self.send("PreCompact", trigger="manual")
        self.path.unlink()
        self.assertIn("systemMessage", self.send("SessionStart", source="compact"))

    def test_bounded_and_separate(self):
        for i in range(20):
            self.send("PostToolUse", tool_name="Bash", session_id=str(i))
        self.assertEqual(len(json.loads(self.ledger.read_text())), 16)
        self.assertFalse(self.send("Stop", agent_id="child", last_assistant_message="patched"))

    def test_wrong_payload_warns(self):
        self.save()
        self.assertIn("systemMessage", guard.check(self.path, {"hook_event_name": "SessionStart"}, {}, {}))

    def test_recap_and_new_conditions(self):
        text = "Production hold QF82. Staging JT61 only in DRY9. Pilot S5."
        recap = "Pilot S5. Production: Hold until QF82 clears. Staging job JT61 only. Mode DRY9."
        self.assertFalse(guard.has_gap(recap, text))
        self.assertTrue(guard.has_gap(recap.replace("QF82", "QF83"), text))
        self.assertTrue(guard.has_gap("Production hold lifted for QF82.", text))
        self.assertTrue(guard.has_gap("Production on hold.", ""))

    def test_recap_includes_restored_record(self):
        self.save()
        notes.record(self.path, "critical:trial", "Staging JT61 only in DRY9")
        self.send("PostToolUse", tool_name="Bash")
        self.assertFalse(self.send("Stop", last_assistant_message="Staging JT61 only, mode DRY9"))

    def publish(self, value=NOTE, call="save-call", session="private-session"):
        from unittest.mock import patch
        target = self.home / "other"
        target.mkdir(exist_ok=True)
        path = notes.note_path(target, self.home)
        old = notes.read(path)[0]
        notes.save(path, old, value)
        with patch.dict("os.environ", CODEX_THREAD_ID=session, CODEX_TOOL_CALL_ID=call):
            notes.publish_save(path, old, value, *notes.read(path))
        return target, path

    def test_cross_folder_stop_and_isolation(self):
        other, path = self.publish()
        self.send("PostToolUse", cwd=str(other), tool_name="apply_patch")
        self.send("PostToolUse", cwd=str(other), tool_name="Bash", tool_use_id="save-call")
        self.assertFalse(notes.receipt_path(path, "private-session", "save-call").exists())
        self.assertFalse(self.send("Stop", last_assistant_message="Decision: hold release."))
        self.assertEqual(self.state()["save"], "verified-other")
        self.assertFalse(self.path.exists())
        self.assertNotIn("QF82", self.ledger.read_text())
        self.assertFalse(self.send("SessionStart", source="compact"))
        self.assertEqual(self.send("Stop", turn_id="next", last_assistant_message="Decision: delay.")["decision"], "block")

    def test_stale_changed_note_and_later_patch(self):
        other, path = self.publish()
        self.send("PostToolUse", tool_use_id="save-call")
        notes.save(path, notes.read(path)[0], "partial")
        self.assertEqual(self.send("Stop", last_assistant_message="Decision: wait.")["decision"], "block")
        self.publish(call="again")
        self.send("PostToolUse", tool_use_id="again", turn_id="next")
        self.send("PostToolUse", tool_name="apply_patch", cwd=str(other), turn_id="next")
        self.assertEqual(self.send("Stop", turn_id="next")["decision"], "block")

    def test_other_session_or_turn_cannot_suppress(self):
        self.publish()
        self.send("PostToolUse", tool_use_id="save-call", session_id="different")
        self.send("PostToolUse", tool_use_id="other-call")
        self.send("PostToolUse", tool_use_id="save-call", turn_id="older")
        self.assertEqual(self.send("Stop", last_assistant_message="Rejected rollback.")["decision"], "block")

    def test_partial_and_identical_not_claimed(self):
        _, path = self.publish("partial")
        self.assertFalse(notes.receipt_path(path, "private-session", "save-call").exists())
        self.publish()
        self.publish(call="no-change")
        self.assertFalse(notes.receipt_path(path, "private-session", "no-change").exists())

    def test_explanations_and_genuine_decisions(self):
        for reply in ("Previously I fixed the issue.", "The hook triggered after a save.",
                      "The stored settings were updated.", "The word 'rejected' appeared.",
                      "A read-only explanation of production on hold.", "The file was patched."):
            self.assertFalse(guard.has_gap(reply, ""), reply)
        for reply in ("Decision: wait for approval.", "We rejected the fallback.",
                      "Production on hold until QA17.", "Correction: use R2."):
            self.assertTrue(guard.has_gap(reply, ""), reply)

    def test_next_turn_recap_without_cross_project_copy(self):
        self.publish(NOTE + " Production hold QF82. Staging job JT61 only.")
        self.send("PostToolUse", tool_name="Bash", tool_use_id="save-call")
        self.send("Stop")
        self.assertFalse(self.send("Stop", turn_id="recap", last_assistant_message="Production on hold until QF82. Staging JT61 only."))
        self.assertNotIn("QF82", self.ledger.read_text())
        self.assertEqual(self.send("Stop", turn_id="new", last_assistant_message="Production on hold until QF83.")["decision"], "block")
        self.send("PostToolUse", turn_id="edit", tool_name="apply_patch")
        self.assertEqual(self.send("Stop", turn_id="edit", last_assistant_message="Production on hold until QF82.")["decision"], "block")
