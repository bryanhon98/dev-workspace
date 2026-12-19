"""Read or replace one private project checkpoint. No project files are touched."""
import argparse
import hashlib
import os
from pathlib import Path
import sys
import tempfile


def note_path(root, home):
    root = Path(root).resolve(strict=True)
    if not root.is_dir() or root == Path(root.anchor) or root == Path.home():
        raise ValueError("Choose a specific project directory")
    key = hashlib.sha256(os.fsencode(os.path.normcase(str(root)))).hexdigest()
    folder = Path(home) / "project-notes"
    if folder.is_symlink() or (folder.exists() and folder.resolve().parent != Path(home).resolve()):
        raise ValueError("Unexpected notes directory")
    return folder / (key + ".md")


def normalize_lines(text):
    return text.replace("\r\n", "\n").replace("\r", "\n")


def read(path):
    if path.is_symlink():
        raise ValueError("Unexpected note symlink")
    data = path.read_bytes() if path.exists() else b""
    # Keep the merge guard tied to the original bytes, even for Windows notes.
    return hashlib.sha256(data).hexdigest(), normalize_lines(data.decode("utf-8"))


def save(path, expected, text):
    text = normalize_lines(text).strip()
    if not text or len(text) > 2400:
        raise ValueError("Supply 1 to 2400 characters")
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    lock = path.with_suffix(".lock")
    with lock.open("x"):
        pass
    try:
        digest, old = read(path)
        if digest != expected:
            raise ValueError("Note changed. Read and merge again")
        if old.strip() == text:
            return
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
            name = Path(tmp.name)
        try:
            name.write_bytes((text + "\n").encode("utf-8"))
            os.replace(name, path)
        finally:
            name.unlink(missing_ok=True)
    finally:
        lock.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root")
    parser.add_argument("--save", metavar="CURRENT_SHA256")
    args = parser.parse_args()
    try:
        path = note_path(args.root, os.environ.get("CODEX_HOME") or Path.home() / ".codex")
        if args.save is not None:
            save(path, args.save, sys.stdin.buffer.read().decode("utf-8-sig"))
        digest, text = read(path)
        print(digest)
        if args.save is None and text:
            print(text.rstrip())
    except (ValueError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
