"""Private project checkpoint and on-demand Markdown history. No project files are touched."""
import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import os
from pathlib import Path
import re
import sys
import tempfile


def note_path(root, home):
    root = Path(root).resolve(strict=True)
    if not root.is_dir() or root == Path(root.anchor) or root == Path.home():
        raise ValueError("Choose a specific project directory")
    key = hashlib.sha256(os.fsencode(os.path.normcase(str(root)))).hexdigest()
    folder = Path(home) / "project-notes"
    if folder.is_symlink() or folder.resolve() != Path(home).resolve() / folder.name:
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


@contextmanager
def locked(path):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    lock = path.with_suffix(".lock")
    with lock.open("x"):
        pass
    try:
        yield
    finally:
        lock.unlink(missing_ok=True)


def atomic_write(path, text):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        name = Path(tmp.name)
    try:
        name.write_bytes((text + "\n").encode("utf-8"))
        os.replace(name, path)
    finally:
        name.unlink(missing_ok=True)


TOPIC = re.compile(r"(decision|failure|milestone|critical|temporary):([a-z0-9][a-z0-9_-]{0,63})")
ENTRY = re.compile(r"([0-9]{9})-(checkpoint|(?:decision|failure|milestone|critical|temporary)\.[a-z0-9][a-z0-9_-]{0,63})\.md")


def folder_for(path):
    folder = path.with_suffix(".history")
    if folder.is_symlink() or folder.resolve() != path.parent.resolve() / folder.name:
        raise ValueError("Unexpected history directory")
    return folder


def entries(path):
    folder = folder_for(path)
    if not folder.exists():
        return
    real_folder = folder.resolve()
    for item in sorted(folder.iterdir(), reverse=True):
        match = ENTRY.fullmatch(item.name)
        if not match:
            continue
        if item.is_symlink() or not item.is_file() or item.resolve().parent != real_folder:
            raise ValueError("Unexpected history file")
        yield int(match[1]), match[2].replace(".", ":"), item


def append_locked(path, topic, text):
    # Sequence numbers preserve update order even if the local clock changes.
    newest = 0
    for number, key, item in entries(path):
        newest = max(newest, number)
        if key == topic:
            if read(item)[1].partition("\n")[2].strip() == text:
                return number
            break
    if newest >= 999999999:
        raise ValueError("History full")
    folder = folder_for(path)
    # On Windows inherit the private notes directory ACL. A new owner-only
    # ACL here would separate the sandbox writer from the desktop reader.
    folder.mkdir(mode=0o777 if os.name == "nt" else 0o700, exist_ok=True)
    item = folder / f"{newest + 1:09d}-{topic.replace(':', '.')}.md"
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    atomic_write(item, f"# {topic} | {stamp}\n\n{text}")
    return newest + 1


def record(path, topic, text):
    if not TOPIC.fullmatch(topic):
        raise ValueError("Use critical, decision, failure, milestone or temporary with :slug")
    text = normalize_lines(text).strip()
    if not 1 <= len(text) <= 8000:
        raise ValueError("Supply 1 to 8000 characters")
    with locked(path):
        return append_locked(path, topic, text)


def save(path, expected, text, *, archive=True):
    text = normalize_lines(text).strip()
    if not text or len(text) > 2400:
        raise ValueError("Supply 1 to 2400 characters")
    with locked(path):
        digest, old = read(path)
        if digest != expected:
            raise ValueError("Note changed. Read and merge again")
        if old.strip() == text:
            return
        if archive and old.strip():
            append_locked(path, "checkpoint", old.strip())
        atomic_write(path, text)


def show(path, number):
    for n, _, item in entries(path):
        if n == number:
            return read(item)[1].rstrip()
    raise ValueError("No such history entry")


DECISION_LABEL = re.compile(
    r"(?:^|[|;\n])\s*(?:[-*•]\s+)?(what|why|risk(?: if ignored)?)\s*[:—–-]\s*", re.I
)


def decision_fields(text):
    """Recognize explicit fields without inferring missing reasons or risks."""
    body = text.replace("**", "").strip()
    labels = list(DECISION_LABEL.finditer(body))
    fields = {}
    for i, match in enumerate(labels):
        name = match[1].lower().split()[0]
        end = labels[i + 1].start() if i + 1 < len(labels) else len(body)
        value = body[match.end():end].strip()
        if value:
            fields.setdefault(name, value)
    return fields


def decision_review(text):
    fields = decision_fields(text)
    missing = [key for key in ("what", "why", "risk") if key not in fields]
    if missing:
        yield ("Decision check: missing " + ", ".join(missing) +
               ". Use What: action | Why: reason | Risk: consequence if ignored. "
               "Use unknown for missing evidence.")


def excerpt(text, budget):
    """Fit the action, rationale and consequence together in a bounded preview."""
    if len(text) <= budget:
        return text
    fields = decision_fields(text)
    if len(fields) == 3 and budget >= 90:
        labels = ("what", "why", "risk")
        remaining = budget - len("What:  | Why:  | Risk: ")
        lengths = {}
        for key in sorted(labels, key=lambda k: len(fields[k])):
            lengths[key] = min(len(fields[key]), remaining // (3 - len(lengths)))
            remaining -= lengths[key]
        def fit(key):
            n = lengths[key]
            value = fields[key]
            return value if len(value) <= n else value[:n-3] + "..."
        return " | ".join(k.title() + ": " + fit(k) for k in labels)
    size = (budget - 5) // 2
    return text[:size] + " […] " + text[-size:]


def review(text, previous=""):
    """Advisory coverage checks. A label cannot establish semantic correctness."""
    def clean(value):
        return re.sub(r"(?m)^[ \t]*(?:[-*•] |\d+[.)] )?", "", value.replace("**", ""))
    text, previous = clean(text), clean(previous)
    missing = [label for label in ("Limits", "State", "Choice", "Proof", "Next")
               if not re.search(r"(?im)^" + label + r"[ \t]*[-:—–][ \t]*\S", text)]
    if missing:
        yield "Check missing fields " + ", ".join(missing)
    choice = re.search(r"(?im)^Choice[ \t]*[-:—–]([^\n]+)", text)
    if choice and choice[1].strip():
        yield from decision_review(choice[1])
    prior = re.search(r"(?im)^Limits[ \t]*[-:—–]([^\n]+)", previous)
    if prior:
        ids = set(re.findall(r"\b[A-Z][A-Z0-9]*-?\d+\b", prior[1]))
        lost = ids.difference(re.findall(r"\b[A-Z][A-Z0-9]*-?\d+\b", text))
        if lost:
            yield f"Verify {len(lost)} omitted prior constraint ID(s) or confirm supersession"


def current_entries(path, history=False):
    seen = set()
    for row in entries(path):
        key = row[1]
        if not history and key != "checkpoint":
            if key in seen:
                continue
            seen.add(key)
        yield row


def priority(key):
    if key.startswith("critical:"):
        return 0
    if key.startswith("temporary:"):
        return 2
    return 3 if key == "checkpoint" else 1


def find(path, query, limit=3, history=False):
    """Prefer detailed records over snapshots, newest first within each group."""
    words = query.split()
    if not words or len(query) > 256 or not 1 <= limit <= 10:
        raise ValueError("Use 1 to 256 search characters and a limit from 1 to 10")
    terms = [re.compile(r"(?<!\w)" + re.escape(w) + r"(?!\w)", re.I) for w in words]
    rows = list(current_entries(path, history))
    if len(rows) >= 32:
        from note_index import candidates
        rows = candidates(path, words, rows)
    seen = set()
    for number, key, item in sorted(rows, key=lambda row: priority(row[1])):
        header, _, body = read(item)[1].partition("\n")
        body = body.strip()
        if not all(term.search(key) or term.search(body) for term in terms):
            continue
        identity = " ".join(body.split())
        if not history and identity in seen:
            continue
        seen.add(identity)
        stamp = header.rpartition(" | ")[2][:10]
        # Show a bounded excerpt. Exact IDs can occur near the end of a long entry.
        pos = next((m.start() for t in terms if (m := t.search(body))), 0)
        start = max(0, min(pos - 100, len(body) - 480))
        excerpt = body[start:start+480]
        short = len(excerpt) < len(body)
        yield f"[{number} {key} {stamp}] " + ("... " if start else "") + excerpt + (
            f" [partial, --show {number}]" if short else "")
        limit -= 1
        if not limit:
            return


def receipt_path(path, session, call):
    token = hashlib.sha256((session + "\0" + call).encode()).hexdigest()
    return path.parent / ("save-" + token + ".dat")


def publish_save(path, expected, incoming, digest, text):
    session = os.environ.get("CODEX_THREAD_ID") or os.environ.get("CODEX_SESSION_ID")
    call = os.environ.get("CODEX_TOOL_CALL_ID")
    if (not session or not call or digest == expected or text.strip() != normalize_lines(incoming).strip()
            or list(review(text))):
        return
    try:
        atomic_write(receipt_path(path, session, call), path.stem + " " + digest)
    except OSError:
        print("Checkpoint saved but tool receipt unavailable", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root")
    op = parser.add_mutually_exclusive_group()
    op.add_argument("--save", metavar="CURRENT_SHA256", help="replace checkpoint, preserve prior text")
    op.add_argument("--record", metavar="TYPE:SLUG", help="append a decision, failure or milestone from stdin")
    op.add_argument("--review", action="store_true", help="check the active note for missing fields")
    op.add_argument("--find", metavar="TERMS", help="all literal terms, detailed records first")
    op.add_argument("--show", type=int, metavar="ID", help="read one full historical record")
    parser.add_argument("--history", action="store_true", help="include superseded topic versions in search")
    parser.add_argument("--limit", type=int, help="search result limit, 1 to 10 (default 3)")
    parser.add_argument("--no-archive", action="store_true", help="replace without preserving the previous checkpoint")
    args = parser.parse_args()
    if args.no_archive and args.save is None:
        parser.error("--no-archive requires --save")
    if args.find is None and (args.limit is not None or args.history):
        parser.error("--history and --limit require --find")
    try:
        path = note_path(args.root, os.environ.get("CODEX_HOME") or Path.home() / ".codex")
        if args.review:
            print("\n".join(review(read(path)[1])) or "Fields present. Verify limits, changes and IDs against the task.")
        elif args.find is not None:
            limit = 3 if args.limit is None else args.limit
            for result in find(path, args.find, limit, args.history):
                print(result)
        elif args.show is not None:
            print(show(path, args.show))
        elif args.record is not None:
            incoming = sys.stdin.buffer.read().decode("utf-8-sig")
            print(record(path, args.record, incoming))
            if args.record.startswith(("critical:", "decision:")):
                for warning in decision_review(incoming):
                    print(warning, file=sys.stderr)
        else:
            if args.save is not None:
                before = read(path)[1]
                incoming = sys.stdin.buffer.read().decode("utf-8-sig")
                save(path, args.save, incoming,
                     archive=not args.no_archive)
                for warning in review(incoming, before):
                    print(warning, file=sys.stderr)
            digest, text = read(path)
            if args.save is not None:
                publish_save(path, args.save, incoming, digest, text)
            print(digest)
            if args.save is None and text:
                print(text.rstrip())
    except (ValueError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
