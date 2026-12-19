"""Narrow UTF-8 log or unified diff text from stdin. Keep the original for verification."""
import argparse
from collections import deque
import re
import sys


SIGNAL = re.compile(
    r"(?i)\b(?:warn(?:ing)?s?|errors?|fail(?:s|ed|ures?)?|fatal|panic|critical|"
    r"traceback|exception|skipped|xfailed|xpassed|not ok|ran \d+ tests?)\b"
    r"|\b\w*(?:Error|Exception):|^\s*(?:E +|! )\S"
)
ANSI = re.compile(r"\x1b\[[0-9;]*m")


def select(lines, mode, terms):
    terms = [s.casefold() for s in terms]
    header = None
    in_hunk = False
    for number, raw in enumerate(lines, 1):
        line = ANSI.sub("", raw.rstrip("\r\n"))
        match = any(term in line.casefold() for term in terms)
        if mode == "log":
            if match or SIGNAL.search(line):
                yield "", f"{number} {line}"
        elif line.startswith("diff --git "):
            header, in_hunk = line[11:], False
        elif line.startswith("@@ "):
            in_hunk = True
        elif header is not None and (
            line.startswith(("Binary files ", "GIT binary patch", "rename ", "copy ",
                             "deleted file mode ", "new file mode ", "old mode ", "new mode "))
            or (in_hunk and line.startswith(("+", "-")) and (not terms or match))
        ):
            yield header, line


def focus(lines, mode, terms=(), limit=60, width=320):
    """Bound the response, showing examples from both ends and exact omission counts."""
    if mode not in ("log", "diff") or not 2 <= limit <= 500 or not 40 <= width <= 4000:
        raise ValueError("Use log or diff, limit 2–500 and width 40–4000")
    head = []
    tail = deque(maxlen=limit // 2)
    count = 0
    for header, line in select(lines, mode, terms):
        count += 1
        if len(line) > width:
            line = line[:width // 2] + " [...clipped...] " + line[-(width // 2):]
        row = (header, line)
        if count <= limit - tail.maxlen:
            head.append(row)
        else:
            tail.append(row)
    if not count:
        yield "[no matching lines, check original]"
        return
    previous = None
    for i, (header, line) in enumerate(head + list(tail)):
        if i == len(head) and count > limit:
            yield f"[{count - limit} of {count} matches omitted, narrow the input]"
            previous = None
        if header and header != previous:
            yield header
        previous = header
        yield line


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["log", "diff"])
    parser.add_argument("terms", nargs="*", help="literal OR terms, additional to standard log signals")
    parser.add_argument("--limit", type=int, default=60)
    parser.add_argument("--width", type=int, default=320)
    args = parser.parse_args()
    try:
        for line in focus(sys.stdin, args.mode, args.terms, args.limit, args.width):
            print(line)
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    sys.stdin.reconfigure(encoding="utf-8-sig", errors="replace")
    sys.stdout.reconfigure(encoding="utf-8")
    main()
