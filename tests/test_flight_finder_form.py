"""Check the portable prompt builder without running code from a staged skill."""
import hashlib
import json
import unittest
from html.parser import HTMLParser
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "custom" / "flight-finder"


class FormMarkup(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = {}
        self.remote_resources = []
        self.policies = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.setdefault(attrs["id"], []).append(tag)
        if "src" in attrs or (tag == "link" and "href" in attrs):
            self.remote_resources.append(tag)
        if attrs.get("http-equiv") == "Content-Security-Policy":
            self.policies.extend(x.strip() for x in attrs["content"].split(";"))


class FlightFinderFormTests(unittest.TestCase):
    def test_packaged_files_match_inventory(self):
        components = json.loads((ROOT / "inventory.json").read_text(encoding="utf-8"))["components"]
        entry, = (c for c in components if c["name"] == SKILL.name)
        self.assertEqual(ROOT / entry["bundle"], SKILL)
        files = {p.relative_to(SKILL).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                 for p in SKILL.rglob("*") if p.is_file() and "__pycache__" not in p.parts}
        self.assertEqual(files, entry["sha256"])

    def test_offline_form_and_trip_controls(self):
        markup = FormMarkup()
        markup.feed((SKILL / "assets" / "Flight-search.html").read_text(encoding="utf-8"))
        self.assertEqual(markup.remote_resources, [])
        self.assertIn("default-src 'none'", markup.policies)
        self.assertIn("form-action 'none'", markup.policies)
        for tag, controls in [
            ("input", "from to start end back last adults wide separate extra"),
            ("select", "cabin hand bag currency stops"),
            ("button", "one both full rules short copy download"),
            ("textarea", "preview"),
        ]:
            for control in controls.split():
                with self.subTest(control=control):
                    self.assertEqual(markup.ids.get(control), [tag])

    def test_freefall_notes_fit_its_limits(self):
        page = (SKILL / "assets" / "Flight-search.html").read_text(encoding="utf-8")
        notes = json.loads(page.split("const notes=", 1)[1].split("];", 1)[0] + "]")
        self.assertTrue(1 <= len(notes) <= 5)
        self.assertLessEqual(max(map(len, notes)), 200)
