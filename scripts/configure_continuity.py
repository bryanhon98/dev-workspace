"""Add or remove only the private project lifecycle handlers. Trust stays in Codex."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib


BEGIN = "# BEGIN dev-workspace project continuity v1"
END = "# END dev-workspace project continuity v1"
EVENTS = {"PreCompact": "^(manual|auto)$", "SessionStart": "^compact$",
          "PostToolUse": "^(Bash|apply_patch)$", "Stop": ""}


def render():
    argv = [sys.executable, "-I", "-S", str(Path(__file__).resolve().with_name("continuity.py"))]
    if os.name == "nt":
        command = subprocess.list2cmdline(argv)
    else:
        import shlex
        command = shlex.join(argv)
    lines = [BEGIN]
    for name, matcher in EVENTS.items():
        lines.append(f"[[hooks.{name}]]")
        if matcher:
            lines.append("matcher = " + json.dumps(matcher))
        lines.extend([f"[[hooks.{name}.hooks]]", 'type = "command"',
                      "command = " + json.dumps(command, ensure_ascii=False), "timeout = 5"])
    return "\n".join(lines + [END, ""])


def merge(text, remove=False):
    original = tomllib.loads(text)
    if BEGIN in text or END in text:
        if text.count(BEGIN) != 1 or text.count(END) != 1:
            raise ValueError("Ambiguous continuity markers")
        before, sep, rest = text.partition(BEGIN)
        body, end, after = rest.partition(END)
        if not end or sep + body + end != render().rstrip():
            raise ValueError("Local hook changes detected. Review manually.")
        if not remove:
            return text
        result = before + after.removeprefix("\n")
        if after and not after.startswith("\n"):
            raise ValueError("Review configuration following the managed block")
    elif remove:
        return text
    else:
        block = render()
        if "continuity.py" in text:
            raise ValueError("Existing continuity command. Review manually.")
        result = text + ("" if text.endswith("\n") else "\n") + block
    parsed = tomllib.loads(result)
    base, extended = (parsed, original) if remove else (original, parsed)
    hooks = base.get("hooks", {})
    expected = tomllib.loads(render())["hooks"]
    for name in EVENTS:
        if extended["hooks"][name] != hooks.get(name, []) + expected[name]:
            raise ValueError("Unexpected hook changes")
        if name in hooks:
            extended["hooks"][name] = hooks[name]
        else:
            del extended["hooks"][name]
    if "hooks" not in base and not extended["hooks"]:
        del extended["hooks"]
    if base != extended:
        raise ValueError("Unrelated configuration changed")
    return result


def update(path, remove):
    if path.is_symlink() or not path.is_file():
        raise ValueError("Expected regular Codex config")
    raw = path.read_bytes()
    text = raw.decode("utf-8-sig").replace("\r\n", "\n")
    new = merge(text, remove)
    if new == text:
        return False
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S%f")
    backup = path.with_name(path.name + ".before-continuity-" + stamp)
    shutil.copy2(path, backup)
    encoding = "utf-8-sig" if raw.startswith(b"\xef\xbb\xbf") else "utf-8"
    if b"\r\n" in raw:
        new = new.replace("\n", "\r\n")
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
    try:
        tmp.write_bytes(new.encode(encoding))
        shutil.copymode(path, tmp)
        if path.read_bytes() != raw or backup.read_bytes() != raw:
            raise ValueError("Config changed, retry after reviewing")
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)
    return True


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    action = cli.add_mutually_exclusive_group(required=True)
    action.add_argument("--install", action="store_true")
    action.add_argument("--remove", action="store_true")
    args = cli.parse_args()
    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    changed = update(home / "config.toml", args.remove)
    print("Configuration updated." if changed else "No change.")
    if args.install:
        print("Review the four project events in Codex Settings > Hooks or /hooks.")
