import hashlib
import sys
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import project_note as notes


class ProjectNotes(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name)
        self.home = self.base / 'private'
        self.root = self.base / 'first' / 'demo'
        self.root.mkdir(parents=True)
        self.path = notes.note_path(self.root, self.home)
        self.empty = hashlib.sha256(b'').hexdigest()

    def test_read_is_local_and_no_write(self):
        self.assertEqual(notes.read(self.path), (self.empty, ''))
        self.assertFalse(self.home.exists())
        self.assertEqual(self.path, notes.note_path(self.root / '..' / 'demo', self.home))

    def test_isolation_and_merge_guard(self):
        other = self.base / 'second' / 'demo'
        other.mkdir(parents=True)
        notes.save(self.path, self.empty, 'Decision A')
        self.assertEqual(notes.read(notes.note_path(other, self.home))[1], '')
        with self.assertRaises(ValueError):
            notes.save(self.path, self.empty, 'stale')
        digest, text = notes.read(self.path)
        self.assertEqual(text.strip(), 'Decision A')
        notes.save(self.path, digest, 'Decision B')
        self.assertEqual(notes.read(self.path)[1].strip(), 'Decision B')
        self.assertEqual(list(self.root.iterdir()), [])

    def test_bounds(self):
        for value in (' ', 'a' * 2401):
            with self.assertRaises(ValueError):
                notes.save(self.path, self.empty, value)
        self.assertFalse(self.path.exists())

    def test_windows_line_endings_preserve_original_digest(self):
        self.path.parent.mkdir(parents=True)
        raw = b'first\r\nsecond\r\n'
        self.path.write_bytes(raw)
        digest, text = notes.read(self.path)
        self.assertEqual(digest, hashlib.sha256(raw).hexdigest())
        self.assertEqual(text, 'first\nsecond\n')
        notes.save(self.path, digest, text)
        self.assertEqual(self.path.read_bytes(), raw)

    def test_windows_input_counts_one_character_per_line_break(self):
        body = 'x' * 2398 + '\r\ny'
        notes.save(self.path, self.empty, body)
        self.assertEqual(self.path.read_bytes(), b'x' * 2398 + b'\ny\n')
