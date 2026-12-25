"""Keep the backup tidy: no orphaned or duplicate copies, one folder layout, no broken links.

Old scan archives (audits/) and second copies of the same skill built up because
nothing checked them. These tests fail as soon as that happens again.
"""
import hashlib
import json
import re
import subprocess
import sys
import unittest
from collections import defaultdict
from fnmatch import fnmatchcase
from functools import lru_cache
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from knowledge import entities, heading_anchor  # noqa: E402

PATH_KEYS = ("bundle", "payload_path", "backup_path", "upstream_backup_path")
# Third-party skills and original imports are kept exactly as supplied, broken links included.
AS_SUPPLIED = ("skills/external/", "knowledge/reel-library/imports/")


@lru_cache(maxsize=1)
def git_files():
    """Tracked and new files, as Git sees them: nothing that .gitignore leaves out."""
    listed = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                            cwd=ROOT, check=True, capture_output=True).stdout.decode("utf-8")
    return sorted({name for name in listed.split("\0") if name and (ROOT / name).is_file()})


def saved_files(pattern="*"):
    """Every file that Git saves or would save, as (path, repository path)."""
    for name in git_files():
        if fnmatchcase(name.rsplit("/", 1)[-1], pattern):
            yield ROOT / name, name


def own_documents():
    return {rel: path.read_text(encoding="utf-8") for path, rel in saved_files("*.md")
            if not rel.startswith(AS_SUPPLIED)}


def without_code(text):
    return re.sub(r"`[^`\n]*`", "", re.sub(r"^```.*?^```", "", text, flags=re.M | re.S))


def links(rel, text):
    """Relative links in one document as (repository path, anchor)."""
    for target in re.findall(r"\]\(<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\)", without_code(text)):
        if re.match(r"[a-z][a-z0-9+.-]*:", target, re.I):
            continue
        path, _, anchor = unquote(target).partition("#")
        full = (ROOT / rel).parent / path if path else ROOT / rel
        try:
            yield full.resolve().relative_to(ROOT).as_posix(), anchor
        except ValueError:
            yield "outside the repository: " + target, anchor


def anchors(text):
    seen = defaultdict(int)
    for heading in re.findall(r"^#{1,6}\s.+$", re.sub(r"^```.*?^```", "", text, flags=re.M | re.S), re.M):
        name = heading_anchor(heading)
        yield f"{name}-{seen[name]}" if seen[name] else name
        seen[name] += 1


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
    maxDiff = None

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


    def test_recorded_hashes_match_the_saved_files(self):
        data = json.loads((ROOT / "inventory.json").read_text(encoding="utf-8"))
        wrong = []
        for c in data["components"]:
            folder = next((c[key] for key in PATH_KEYS if c.get(key)), None)
            for name, digest in (c.get("sha256") or {}).items() if folder and isinstance(c.get("sha256"), dict) else ():
                saved = ROOT / folder / name
                if not saved.is_file() or hashlib.sha256(saved.read_bytes()).hexdigest() != digest:
                    wrong.append(f"{c['name']}: {name}")
        self.assertEqual(wrong, [])

    def test_core_skill_records_name_the_pinned_revision(self):
        data = json.loads((ROOT / "inventory.json").read_text(encoding="utf-8"))
        advisor = data["advisor"]
        pinned = {p["name"]: p["version"] for p in advisor["payloads"] if p["name"] in advisor["required_skills"]}
        recorded = {c["name"]: c["version"] for c in data["components"] if c["kind"] == "skill" and c["name"] in pinned}
        self.assertEqual(recorded, pinned)

    def test_external_skills_use_one_folder_layout(self):
        wrong = [d.relative_to(ROOT).as_posix() for d in skill_dirs()
                 if d.is_relative_to(ROOT / "skills/external")
                 and len(d.relative_to(ROOT / "skills/external").parts) != 2]
        self.assertEqual(wrong, [], "Save downloaded skills as skills/external/<author or collection>/<skill>/")

    def test_no_file_is_saved_twice(self):
        copies = defaultdict(list)
        for path, rel in saved_files():
            # Licences travel with each skill, and each mod needs its own two setup files.
            if path.name not in {"LICENSE", "tsconfig.json", "hooks.json"} and path.stat().st_size:
                copies[hashlib.sha256(path.read_bytes()).hexdigest()].append(rel)
        # Claude and Codex use different council versions that share their persona files.
        extra = [group for group in copies.values() if len(group) > 1
                 and not all(re.match(r"skills/external/0xnyk/council(-claude)?/agents/", rel) for rel in group)]
        self.assertEqual(extra, [])

    def test_links_between_documents_work(self):
        documents, broken = own_documents(), []
        for rel, text in documents.items():
            for target, anchor in links(rel, text):
                if not (ROOT / target).exists():
                    broken.append(f"{rel} -> {target}")
                elif anchor and target in documents and anchor not in anchors(documents[target]):
                    broken.append(f"{rel} -> {target}#{anchor}")
        self.assertEqual(broken, [])

    def test_every_document_is_linked_from_another(self):
        documents = own_documents()
        linked = {target for rel, text in documents.items() for target, _ in links(rel, text) if target != rel}
        checked = [rel for rel in documents if rel.startswith(("docs/", "github-repos/", "knowledge/", "tests/"))]
        self.assertEqual([rel for rel in checked if rel not in linked], [],
                         "Link each document from a README or a related page, or remove it")

    def test_every_skill_script_and_mod_is_on_its_page(self):
        found = defaultdict(set)
        for path, rel in saved_files():
            parts = rel.split("/")
            if re.match(r"skills/(custom/[^/]+|external/[^/]+/[^/]+)/", rel):
                found["skills/README.md"].add("/".join(parts[:3 if parts[1] == "custom" else 4]))
            elif parts[0] == "scripts" and path.suffix in {".py", ".ps1"}:
                found["scripts/README.md"].add(rel)
            elif parts[0] == "plugins" and len(parts) > 2:
                found["README.md"].add("/".join(parts[:2]))
        self.assertEqual(len(found), 3)
        missing = {}
        for page, wanted in found.items():
            listed = {target for target, _ in links(page, (ROOT / page).read_text(encoding="utf-8"))}
            missing[page] = sorted(wanted - listed)
        self.assertEqual({page: names for page, names in missing.items() if names}, {}, "Add a line to that page")

    def test_catalog_index_lists_every_page_and_project(self):
        index = "github-repos/README.md"
        text = (ROOT / index).read_text(encoding="utf-8")
        listed = {target for target, _ in links(index, text)}
        missing = []
        for path, rel in saved_files("*.md"):
            if not rel.startswith("github-repos/") or rel == index:
                continue
            if rel not in listed:
                missing.append(rel)
            if rel == "github-repos/not-selected.md":
                continue
            for name in re.findall(r"^#{2,3} \[([^\]]+)\]\(https://github\.com/", path.read_text(encoding="utf-8"), re.M):
                short = re.split(r" — | \(| / ", name)[0].split("/")[-1]
                if short.casefold() not in text.casefold():
                    missing.append(f"{rel}: {name}")
        self.assertEqual(missing, [], "Add the page or project to the table in github-repos/README.md")

    def test_every_catalog_page_can_be_found_by_search(self):
        silent = [rel for path, rel in saved_files("*.md")
                  if rel.startswith("github-repos/") and path.name not in {"README.md", "not-selected.md"}
                  and not re.search(r"^#{2,3} \[[^\]]+\]\(https://github\.com/", path.read_text(encoding="utf-8"), re.M)]
        self.assertEqual(silent, [], "Start each entry with ## [Name](https://github.com/owner/repo)")

    def test_saved_records_point_to_files_that_exist(self):
        wrong = []
        show = "python scripts/knowledge.py show "
        old_entries = {e["id"] for e in entities()}

        def check(owner, target):
            if target.startswith(show) and target.removeprefix(show) in old_entries:
                return
            path = target.split("#")[0]
            if not path.startswith("https://") and not (ROOT / path).exists():
                wrong.append(f"{owner} -> {path}")

        def local_refs(value):
            if isinstance(value, dict):
                for key, item in value.items():
                    if key == "local_ref" and isinstance(item, str):
                        yield item
                    yield from local_refs(item)
            elif isinstance(value, list):
                for item in value:
                    yield from local_refs(item)

        def read(rel):
            return json.loads((ROOT / rel).read_text(encoding="utf-8"))

        for review in read("github-repos/reviews.json")["repositories"]:
            if review.get("catalog_page"):
                check(review["repo"], "github-repos/" + review["catalog_page"])
            if review.get("library_page"):
                check(review["repo"], review["library_page"])
        for name, mark in read("knowledge/reel-library/triage.json")["entries"].items():
            kind, _, target = mark.get("ref", "").partition(":")
            if kind in {"catalog", "installed"} and "/" in target:
                check("triage " + name, target)
        for path in sorted((ROOT / "knowledge/decisions").glob("*.json")):
            for target in local_refs(json.loads(path.read_text(encoding="utf-8"))):
                check(path.name, target)
        self.assertEqual(wrong, [])


if __name__ == "__main__":
    unittest.main()
