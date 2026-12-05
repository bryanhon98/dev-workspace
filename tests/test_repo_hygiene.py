"""Keep the backup free of orphaned skill copies and retired archives.

Old scan archives (audits/) and second copies of the same skill built up because
nothing checked them. These tests fail as soon as that happens again.
"""
import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATH_KEYS = ("bundle", "payload_path", "backup_path", "upstream_backup_path")


def skill_dirs():
    return sorted(p.parent for p in (ROOT / "skills").rglob("SKILL.md"))


def inventory_paths():
    data = json.loads((ROOT / "inventory.json").read_text(encoding="utf-8"))
    paths = set()
    for component in data["components"]:
        for key in PATH_KEYS:
            if component.get(key):
                paths.add(component[key].rstrip("/"))
    return paths


class RepoHygieneTests(unittest.TestCase):
    def test_no_retired_audit_archive(self):
        self.assertFalse(
            (ROOT / "audits").exists(),
            "audits/ was retired on 2026-12-06; scan evidence stays in Git history",
        )

    def test_every_saved_skill_is_in_inventory(self):
        known = inventory_paths()
        orphans = [
            p.relative_to(ROOT).as_posix()
            for p in skill_dirs()
            if p.relative_to(ROOT).as_posix() not in known
        ]
        self.assertEqual(
            orphans, [],
            "Each saved skill folder needs an inventory.json path "
            f"({', '.join(PATH_KEYS)}); delete the old copy when saving a new one",
        )

    def test_every_inventory_path_exists(self):
        missing = sorted(p for p in inventory_paths() if not (ROOT / p).is_dir())
        self.assertEqual(missing, [])

    def test_no_duplicate_skill_payloads(self):
        seen = {}
        dupes = []
        for d in skill_dirs():
            digest = hashlib.sha256((d / "SKILL.md").read_bytes()).hexdigest()
            rel = d.relative_to(ROOT).as_posix()
            if digest in seen:
                dupes.append((seen[digest], rel))
            seen.setdefault(digest, rel)
        self.assertEqual(dupes, [], "Same SKILL.md saved twice")


if __name__ == "__main__":
    unittest.main()
