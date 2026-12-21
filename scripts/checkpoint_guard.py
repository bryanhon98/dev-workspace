"""Bounded, private receipts for the four Codex continuity hooks."""
import hashlib
import json
import re

import project_note as notes


# Only classify the current reply in memory. Never persist or replay its text.
SIGNAL = re.compile(
    r"\b(?:implemented|patched|fixed|edited|updated|created|committed|deployed|"
    r"decided|rejected|supersedes|replaced|switched|rolled back|blocked|"
    r"on hold|must not|do not (?:ship|deploy|flush)|"
    r"until approval|requires approval|instead of|no longer|will use|must use|only use|correction)\b", re.I)
SKIP = re.compile(r"\b(?:no.memory|do not (?:save|remember|store)|won't save|"
                  r"without (?:saving|storing)|memory disabled)\b", re.I)


RELEASE = re.compile(r"\b(?:production|staging|hold until|no flushing)\b", re.I)


def has_gap(reply, text):
    if SIGNAL.search(reply):
        return True
    if not RELEASE.search(reply):
        return False
    # A read-only recap often repeats several release IDs. Keep checking if
    # an ID or a release condition is new, even immediately after compaction.
    words = set(re.findall(r"[a-zA-Z][a-zA-Z0-9_-]*", reply.lower()))
    known = set(re.findall(r"[a-zA-Z][a-zA-Z0-9_-]*", text.lower()))
    ids = {w for w in words if any(c.isdigit() for c in w)}
    conditions = {"staging", "production", "hold", "approved", "blocked", "cleared",
                  "cancelled", "delayed", "paused", "release", "resume", "lifted"}
    return not ids or not (ids | (words & conditions)) <= known


def key(value):
    return hashlib.sha256(value.encode()).hexdigest()


def attention(message):
    return {"systemMessage": "Project memory: " + message}


def inspect_event(path, event, output, recover=None):
    session = event.get("session_id")
    if not session:
        return output
    ledger = path.with_suffix(".verification.dat")
    with notes.locked(ledger):
        states = json.loads(notes.read(ledger)[1] or "{}")
        sid = key(session)
        row = states.pop(sid, {})
        result = check(path, event, output, row, recover)
        states[sid] = row
        notes.atomic_write(ledger, json.dumps(dict(list(states.items())[-16:])))
        return result


def check(path, event, output, row, recover=None):
    kind = event["hook_event_name"]
    digest, body = notes.read(path)
    text = body.strip()
    turn = key(event.get("turn_id") or "")
    if kind == "PreCompact":
        row["before"] = digest if text else ""
        row["recovery"] = "pending"
        if not text and row.get("edited"):
            return attention("No saved checkpoint before compaction. Recent work may be missing.")
    elif kind == "SessionStart":
        expected = row.pop("before", "")
        actual = output.get("hookSpecificOutput", {}).get("additionalContext", "")
        data = json.loads(actual.partition("\n")[2]) if actual else {}
        if (expected and not text) or data.get("checkpoint", "") != text:
            row["recovery"] = "missing"
            return attention("Checkpoint missing or incomplete after compaction. Read the project note before continuing.")
        row["recovery"] = ("empty" if not text else "updated" if expected and expected != digest
                           else "prepared")
        row["payload"] = key(actual)
    elif kind == "PostToolUse":
        row.setdefault("base", digest)
        if event.get("tool_name") == "apply_patch":
            row.update(edited=True, base=digest)
    elif kind == "Stop":
        reply = event.get("last_assistant_message") or ""
        retry = row.get("retry") == turn
        changed = "base" in row and digest != row["base"]
        valid = bool(text) and not list(notes.review(text))
        evidence = text
        if recover and RELEASE.search(reply) and not changed and text:
            evidence = recover(path).get("hookSpecificOutput", {}).get("additionalContext", text)
        needed = retry or row.get("edited") or has_gap(reply, evidence)
        if SKIP.search(reply):
            row["save"] = "skipped"
        elif needed and (not valid or not changed):
            if not retry and not event.get("stop_hook_active") and row.get("last_retry") != turn:
                row.update(retry=turn, last_retry=turn, base=digest, save="requested")
                return {"decision": "block", "reason": (
                    "Automatic private checkpoint check. Finish only the memory step for this turn. "
                    "If this was substantive project work or a new decision, save now using the trusted "
                    "project_note.py helper from your global instructions. Read the current project note "
                    "and pipe a merged five-line UTF-8 summary to --save with its digest. Verify by reading "
                    "it back. Include Limits, State, Choice (What, Why, Risk), Proof and Next. Keep corrected "
                    "IDs, exceptions and holds. Never copy messages, code or secrets. Honor no-memory, "
                    "read-only and other user restrictions. Skip trivial work, unchanged facts and work "
                    "belonging to another checkout. No other actions. Preserve the original answer if no save is needed. Report a failed save briefly.")}
            row["save"] = "unverified"
            output = attention("No changed, complete checkpoint verified. Check for intentionally skipped or missing details.")
        else:
            row["save"] = "verified" if valid and changed else "unchanged"
        row.pop("retry", None)
        row.pop("edited", None)
        row["base"] = digest
    return output
