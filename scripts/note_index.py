"""Disposable per-project word filters. Markdown remains authoritative."""
from contextlib import closing
import hashlib
import re
import sqlite3
import stat
import unicodedata


def _mask(words):
    # A Bloom filter can admit extra candidates. find() verifies every hit.
    bits = 0
    for word in set(words):
        digest = hashlib.sha256(word.lower().encode("ascii")).digest()
        for offset in (0, 2, 4):
            bits |= 1 << (int.from_bytes(digest[offset:offset+2], "big") % 8192)
    return bits


def _build(item, key):
    body = item.read_text(encoding="utf-8").partition("\n")[2]
    # Python re.I matches these four additional letters against ASCII.
    text = (key + "\n" + body).translate(str.maketrans("İıſK", "iisk"))
    return _mask(w for w in re.findall(r"\w+", text) if w.isascii()).to_bytes(1024, "big")


def _stamp(item, key):
    info = item.lstat()
    if not stat.S_ISREG(info.st_mode):
        raise ValueError("Unexpected history file")
    fields = (unicodedata.unidata_version, item.name, key, info.st_ino,
              info.st_size, info.st_mtime_ns, info.st_ctime_ns)
    return hashlib.sha256(repr(fields).encode()).digest()


def _select(db, required, entries):
    db.execute("CREATE TABLE IF NOT EXISTS filters_v1 (id INTEGER PRIMARY KEY, data BLOB)")
    cached = dict(db.execute("SELECT id, data FROM filters_v1"))
    result = []
    for row in entries:
        number, key, item = row
        stamp = _stamp(item, key)
        data = cached.pop(number, b"")
        if (isinstance(data, bytes) and len(data) == 1056
                and hashlib.sha256(stamp + data[32:]).digest() == data[:32]):
            bits = data[32:]
        else:
            bits = _build(item, key)
            if stamp != _stamp(item, key):
                raise OSError("History changed during indexing")
            data = hashlib.sha256(stamp + bits).digest() + bits
            db.execute("INSERT OR REPLACE INTO filters_v1 VALUES (?, ?)", (number, data))
        if int.from_bytes(bits, "big") & required == required:
            result.append(row)
    db.executemany("DELETE FROM filters_v1 WHERE id = ?", ((n,) for n in cached))
    return result


def candidates(path, words, entries):
    """Return a conservative subset of validated rows, preserving caller order."""
    # Outer word boundaries and literal punctuation bound each ASCII component.
    required = _mask(part for w in words if w.isascii() for part in re.findall(r"\w+", w))
    cache = path.with_suffix(".index.sqlite3")
    try:
        if not required or (not entries and not cache.exists()):
            return entries
        if path.parent.is_symlink() or path.is_symlink():
            return entries
        for suffix in ("", "-journal", "-wal", "-shm"):
            file = cache.with_name(cache.name + suffix)
            if file.is_symlink() or (file.exists() and
                                     (not file.is_file() or file.stat().st_nlink != 1)):
                return entries
        with closing(sqlite3.connect(cache, timeout=0)) as db, db:
            db.execute("PRAGMA trusted_schema=OFF")
            return _select(db, required, entries)
    except (OSError, sqlite3.Error, ValueError):
        return entries
