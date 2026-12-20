from contextlib import closing
import os
from pathlib import Path
import re
import sqlite3
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import note_index as index


class NoteIndex(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "private.md"
        self.cache = self.path.with_suffix(".index.sqlite3")
        self.rows = []
        for n, body in enumerate(["secretword İıſK café ABC-42", "東京 résumé red_blue"], 1):
            item = self.path.with_name(f"{n}.md")
            item.write_text("# header\n" + body, encoding="utf-8")
            self.rows.insert(0, (n, f"decision:topic-{n}", item))

    def select(self, query):
        return index.candidates(self.path, query.split(), self.rows)

    def test_literal_matches_remain_candidates(self):
        for query in ("IISK", "CAFÉ", "東京 résumé", "decision:topic-1 secretword",
                      "abc-42", "ABC", "42", "RED_BLUE", "café ABC-42", "-"):
            terms = [re.compile(r"(?<!\w)" + re.escape(w) + r"(?!\w)", re.I)
                     for w in query.split()]
            candidates = self.select(query)
            for row in self.rows:
                body = row[2].read_text(encoding="utf-8").partition("\n")[2]
                if all(t.search(row[1]) or t.search(body) for t in terms):
                    self.assertIn(row, candidates, query)
        self.assertEqual(self.select("abc-42"), self.rows[1:])
        self.assertNotIn(b"secretword", self.cache.read_bytes())

    def test_refresh_only_changes_and_prune(self):
        self.assertEqual(self.select("secretword"), self.rows[1:])
        with patch.object(index, "_build", wraps=index._build) as build:
            self.assertEqual(self.select("absent"), [])
            build.assert_not_called()
            item = self.rows[0][2]
            item.write_text("# header\nsecretword", encoding="utf-8")
            self.assertEqual(self.select("secretword"), self.rows)
            build.assert_called_once_with(item, self.rows[0][1])
            self.rows.pop()[2].unlink()
            self.assertEqual(self.select("secretword"), self.rows)
        with closing(sqlite3.connect(self.cache)) as db:
            self.assertEqual(list(db.execute("SELECT id FROM filters_v1")), [(2,)])

    def test_corruption_and_contention(self):
        self.select("secretword")
        with closing(sqlite3.connect(self.cache)) as db:
            db.execute("UPDATE filters_v1 SET data=zeroblob(1056)")
            db.commit()
            self.assertEqual(self.select("secretword"), self.rows[1:])
            db.execute("BEGIN EXCLUSIVE")
            self.assertEqual(self.select("absent"), self.rows)
        self.cache.write_bytes(b"invalid")
        self.assertEqual(self.select("absent"), self.rows)

    def test_cache_link_falls_back(self):
        self.path.touch()
        os.link(self.path, self.cache)
        self.assertEqual(self.select("absent"), self.rows)
        self.assertEqual(self.path.read_bytes(), b"")

    def test_sidecar_symlink_falls_back(self):
        # Windows does not always allow unprivileged symlink creation.
        sidecar = Path(str(self.cache) + "-journal")
        with patch.object(Path, "is_symlink", lambda file: file == sidecar):
            self.assertEqual(self.select("absent"), self.rows)
        self.assertFalse(self.cache.exists())
