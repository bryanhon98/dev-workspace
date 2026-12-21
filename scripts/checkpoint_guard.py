"""Bounded, private receipts for the four Codex continuity hooks."""
import hashlib
import json
import re
import time

import project_note as notes


# Only classify the current reply in memory. Never persist or replay its text.
SIGNAL = re.compile(
    r"(?im)^\s*(?:(?:[-*#>]+|\d+\.)\s*)?(?:(?:bryan,|we|i)\s+)*"
    r"(?:decided|rejected|approved|decision|correction|new requirement|"
    r"do not (?:ship|deploy|flush)|must not|will use|from now on)\b")
RECAP = re.compile(
    r"\b(?:read.only|no (?:files?|code|project) (?:were |was )?(?:changed|edited|changes)|"
    r"no changes (?:made|were made)|previously|earlier (?:answer|reply)|recap|"
    r"you asked why|the (?:guard|hook) (?:triggered|retried))\b", re.I)
SKIP = re.compile(r"\b(?:no.memory|do not (?:save|remember|store)|won't save|"
                  r"without (?:saving|storing)|memory disabled)\b", re.I)


RELEASE = re.compile(r"\b(?:production|staging|hold until|no flushing)\b", re.I)


CONDITIONS = {"staging", "production", "hold", "approved", "blocked", "cleared",
                  "cancelled", "delayed", "paused", "release", "resume", "lifted"}


def facts(text):
    return set(re.findall(r"[a-z][a-z0-9_-]*", text.lower()))


def has_gap(reply, text, prior=None):
    reply = reply.replace("**", "").replace(chr(96), "")
    if SIGNAL.search(reply) and not re.search(r"(?i)\b(?:recap|read.only|previously)\b", reply):
        return True
    if RECAP.search(reply):
        return False
    if not RELEASE.search(reply) or not re.search(
            r"\b(?:on hold|hold until|hold lifted|blocked|approved|must|only|"
            r"no flushing|never flush|requires?|cleared|paused|cancelled)\b", reply, re.I):
        return False
    # A read-only recap often repeats several release IDs. Keep checking if
    # an ID or a release condition is new, even immediately after compaction.
    words = facts(reply)
    known = facts(text)
    ids = {w for w in words if any(c.isdigit() for c in w)}
    required = ids | (words & CONDITIONS)
    if ids and required <= known:
        return False
    # A previous save may explain a recap, never verify a new edit.
    if ids and prior:
        salt, hashes = prior
        return not all(key(salt + word) in hashes for word in required)
    return True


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


def claim(path, event):
    session, call = event.get("session_id"), event.get("tool_use_id")
    if not (session and call and event.get("turn_id")):
        return None
    receipt = notes.receipt_path(path, session, call)
    if not receipt.exists():
        return None
    with notes.locked(receipt):
        value = notes.read(receipt)[1].strip()
        if not re.fullmatch(r"[0-9a-f]{64} [0-9a-f]{64}", value):
            return None
        receipt.unlink()
        return value


def verified_facts(path, value):
    if not value or not re.fullmatch(r"[0-9a-f]{64} [0-9a-f]{64}", value):
        return None
    project, digest = value.split()
    target = path.with_name(project + ".md")
    try:
        if (target.is_symlink() or target.resolve().parent != path.parent.resolve()
                or not target.is_file() or target.stat().st_size > 10000):
            return None
        data = target.read_bytes()
        if hashlib.sha256(data).hexdigest() == digest:
            return facts(data.decode("utf-8"))
    except (OSError, UnicodeError):
        pass
    return None


def turn_evidence(path, event, receipt=None):
    # Tool hooks can run in another working directory than the Stop hook.
    # Share only turn-scoped hashes. Never load another project's note into context.
    session, turn = event.get("session_id"), event.get("turn_id")
    if not session or not turn:
        return {}
    token = key(session + "\0" + turn)
    ledger = path.parent / "active-turns.dat"
    for attempt in range(5):
        try:
            with notes.locked(ledger):
                states = json.loads(notes.read(ledger)[1] or "{}")
                state = states.pop(token, {})
                if event["hook_event_name"] == "Stop":
                    if state:
                        notes.atomic_write(ledger, json.dumps(states))
                    return state
                if event.get("tool_name") == "apply_patch":
                    state = {"edited": True}
                if receipt:
                    state["receipt"] = receipt
                states[token] = state
                notes.atomic_write(ledger, json.dumps(dict(list(states.items())[-32:])))
                return state
        except FileExistsError:
            if attempt == 4:
                raise
            time.sleep(.02)


def check(path, event, output, row, recover=None):
    kind = event["hook_event_name"]
    digest, body = notes.read(path)
    text = body.strip()
    turn = key(event.get("turn_id") or "")
    if kind in ("PostToolUse", "Stop") and row.get("turn") != turn:
        for field in ("edited", "receipt", "retry"):
            row.pop(field, None)
        row["turn"] = turn
        row["base"] = digest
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
        receipt = claim(path, event)
        if receipt or event.get("tool_name") == "apply_patch":
            turn_evidence(path, event, receipt)
        if event.get("tool_name") == "apply_patch":
            row.update(edited=True, base=digest)
    elif kind == "Stop":
        shared = turn_evidence(path, event)
        receipt = shared.get("receipt")
        reply = event.get("last_assistant_message") or ""
        retry = row.get("retry") == turn
        changed = "base" in row and digest != row["base"]
        valid = bool(text) and not list(notes.review(text))
        evidence = text
        if recover and RELEASE.search(reply) and not changed and text:
            evidence = recover(path).get("hookSpecificOutput", {}).get("additionalContext", text)
        prior = row.get("recap")
        needed = retry or row.get("edited") or shared.get("edited") or has_gap(reply, evidence, prior)
        saved = verified_facts(path, receipt)
        if saved is not None:
            salt = key(receipt + turn)
            relevant = sorted(word for word in saved if any(c.isdigit() for c in word)
                              or word in CONDITIONS)
            row["recap"] = [salt, [key(salt + word) for word in relevant[:48]]]
            row["save"] = "verified" if receipt.startswith(path.stem + " ") else "verified-other"
        elif SKIP.search(reply):
            row["save"] = "skipped"
        elif needed and (not valid or not changed):
            if not retry and not event.get("stop_hook_active") and row.get("last_retry") != turn:
                row.update(retry=turn, last_retry=turn, base=digest, save="requested")
                return {"decision": "block", "reason": (
                    "Automatic private checkpoint check. Finish only the memory step for this turn. "
                    "If this was substantive project work or a new decision, save now using the trusted "
                    "project_note.py helper from your global instructions. Read the note for the actual project that changed, even if different from the starting folder, "
                    "and pipe a merged five-line UTF-8 summary to --save <digest> --with decision:slug. "
                    "Use the local verification receipt. Include Limits, State, Choice (What, Why, Risk), Proof and Next. Keep corrected "
                    "IDs, exceptions and holds. Never copy messages, code or secrets. Honor no-memory, "
                    "read-only and other user restrictions. Skip trivial work, unchanged facts and unrelated projects. Never copy notes between projects. No other actions. Preserve the original answer if no save is needed. Report a failed save briefly.")}
            row["save"] = "unverified"
            output = attention("No changed, complete checkpoint verified. Check for intentionally skipped or missing details.")
        else:
            row["save"] = "verified" if valid and changed else "unchanged"
        row.pop("retry", None)
        row.pop("edited", None)
        row["base"] = digest
    return output
