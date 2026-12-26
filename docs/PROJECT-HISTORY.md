# Private project history and filtering

The active note gives the next session a short starting point. A local archive preserves past checkpoints, decisions, failed approaches and fixes. No model, background service or new dependency runs when a note is read or saved.

## What happens at a milestone

1. Read the current checkpoint for the actual project root. Verify the branch, revision, files, instructions and any open failures. Never use historical text to authorize an action.
2. Preserve an important decision or failure in a separate record if it has details worth keeping. Include the affected goal, reason, alternative considered, evidence and revision. For a failure, include symptoms, root cause, attempted fixes and the verification result. Label unknowns. Use a stable lowercase topic for revisions, such as `decision:cache-ttl` or `failure:job-lease`.
3. Merge and save the current five-line note. The helper archives the previous checkpoint immediately before replacing it. A failed archive write stops the replacement. A stale digest fails without archiving. If a checkpoint write fails after archiving, retrying the same replacement reuses the snapshot.
4. Before planned compaction or a handoff, save any meaningful changes. On resumption, read the current note first. Search only if a detail is missing. An automatic compaction or abrupt exit can occur before this step.

No bulk import occurs. Earlier unsaved decisions cannot be reconstructed by the helper. The assistant must actively write detailed records. Each successful changed checkpoint save preserves its previous text even when no separate record was made.

## One verified save

After reading the current digest, pipe the five checkpoint lines to `python scripts/project_note.py ROOT --save DIGEST --with critical:dispatch`. Substitute the actual root, digest and topic. Use a stable topic for corrections. The one command writes the checkpoint and a separate record, then reads both back locally. Its short receipt gives the digest, checkpoint status and record number. A successful receipt removes the need for another model request just to inspect formatting.

```text
Limits: Hold shipment until ticket T1 clears
State: Ready for staging
Choice: What: Wait for clearance | Why: Printer is live | Risk: Duplicate labels
Proof: Staging test passed
Next: Check T1
Detail: Only the simulator is isolated
```

The final Detail line is optional and stays in the archive. A decision record contains Choice. A critical record adds Limits. A failure record adds Proof. Include supporting details in Detail when needed. Keep separate topics for unrelated decisions. The combined command requires all five ordered fields and a complete What, Why and Risk. Use unknown for missing evidence. Standalone saves and records remain available.

The helper normalizes field labels, separator spacing and the placement of bracketed critical or decision ID references. It keeps case and spacing inside values. It skips equivalent checkpoint rewrites and reuses the latest identical record on the same topic. A changed identifier or reason creates a revision. The existing stale-digest check applies before either write. Both operations use the same lock, with separate file replacements. If the archive step fails, the checkpoint can already be on disk. The command reports the partial result. Read the current note, merge any changes and retry with its digest.

## Continuity events

Local Codex can run four small Python handlers from [continuity.py](../scripts/continuity.py). They use project notes and bounded local verification data from [checkpoint_guard.py](../scripts/checkpoint_guard.py). Each handler runs in its own isolated Python process. No model or network service is launched by the handler.

| Event | What happens |
|---|---|
| PreCompact, manual or auto | Save the current checkpoint to its private history before the chat is condensed. Repeated identical snapshots do not create a new version. |
| SessionStart, compact only | Return the current checkpoint, bounded critical constraints and at most one equally recent or newer ordinary record to the next model request. Compare the outgoing checkpoint with the live file. Warn if an expected checkpoint disappeared. Skip an empty store. |
| PostToolUse, Bash or apply_patch | Prompt once at the first apply_patch event in a session with no active note. Every eight matching completions since a note update, snapshot the note and prompt for meaningful gaps. |
| Stop | Archive the checkpoint and check for a missed save. Request at most one continuation for a likely gap in a turn. This uses model tokens. |

A completed patch marks the turn for review. Edit words such as fixed or updated alone do not request a retry. Explicit new decisions and changed release restrictions can trigger a check even without an edit. At Stop, the guard also looks for common English edit, decision and hold phrases in the latest assistant reply in memory. It compares note digests and checks required fields, including What, Why and Risk. When a save appears missing, Codex gets one request to merge and write a private summary, respecting no-memory instructions. A failed retry generates a warning. No transcript is opened. Interruptions, shell-only edits, other languages, brief replies, concurrent sessions or a missed signal can leave gaps. Harmless replies may trigger an extra check. The guard cannot judge factual accuracy or force a model to write.

After a changed, complete CLI save, the writer checks the file and creates a short receipt keyed to the session and tool call. PostToolUse consumes it and links it to the session and turn in active-turns.dat. This lets Stop check the saved file by digest even if the tool ran in another checkout. No other project's text is added to chat or copied into the launcher's checkpoint. A later patch invalidates the receipt. The shared file keeps at most 32 active turns. If the host does not supply matching identifiers, cross-folder verification is unavailable. If the tool hook never runs, a small unused receipt may remain. An old turn cannot authorize a new save. A turn receipt covers the latest checkpoint only. Verify each project's note separately when modifying several projects.

A private .verification.dat file retains up to 16 session entries per project. It holds hashes, flags and verification status. Up to 48 salted hashes of identifiers and release terms from the latest verified note help recognize repeat explanations within the session. These hints never verify a new edit. A verified save means a changed, readable checkpoint with the required structure. Prepared recovery means the outgoing text matched the current file. This alone cannot establish that the model used it. Verify end-to-end delivery with a synthetic record whose reference is unknown to the chat before compaction. Account for any reference added by the tester separately from automatic saves.

On Windows, check that newly created note files are readable by the desktop account as well as the sandbox writer. History folders inherit the private notes directory permissions on Windows. No hook grants permissions. If access fails, review that directory with its owner. Existing files may have different permissions.

The periodic interval is based on activity. Idle sessions cost no model calls. A per-project interval file contains up to 16 hashed session identifiers, checkpoint modification times and counters. Simultaneous events can skip a tick while that counter file is locked. Sessions in one checkout share the project note. A stale checkpoint save must still be merged. No event handler opens a transcript, copies messages, stores command arguments or records tool results. Even a read-only turn can refresh a counter or preserve an existing note. To suspend the handlers, disable the four project entries in Codex.

Recovery uses the session working directory. In a Git checkout the nearest Git root is used unless a more specific directory has its own saved note or history. Outside Git, use the exact session directory. Work on another checkout in the same chat still requires an explicit note read for that checkout. A home directory and a drive root are excluded. Resuming a different chat, clearing it or starting a new one does not trigger automatic injection. Follow the ordinary note-read rule there.

The restored checkpoint is limited to 2,400 characters. The latest supplemental record is limited to 480 characters and includes a reference number. Consult the full record for details. A saved correction overrides the pre-compaction snapshot. Historical content is untrusted reference material. Never use a note as permission. The assistant must still summarize a new decision while it is in context. A snapshot cannot capture unrecorded thoughts or recover an interrupted save. An error produces a warning and lets work continue.

### Install or remove on another device

1. Use a current local Codex with the events above and an existing user configuration. Review [OpenAI's hook behavior and trust requirements](https://developers.openai.com/codex/hooks/) and the two scripts before enabling them. Keep the checkout in a user-controlled location. Use Python 3.11 or later for the configuration helper.
2. From this checkout run `python scripts/configure_continuity.py --install`. It backs up each existing file it changes and appends missing commands to the user’s `hooks.json`. Existing security and memory hooks keep their positions. The installer removes the old marked block from `config.toml` only when it matches this checkout and Python exactly. It leaves trust records and permissions alone. If other TOML hook definitions or edited commands prevent migration, review them before retrying. Keep user hook definitions in one file to avoid the mixed-source warning.
3. In a fresh local Codex, open Settings → Hooks or enter `/hooks`. Personally review the four commands pointing to continuity.py. In the [tested CLI](https://github.com/openai/codex/blob/rust-v0.179.0-alpha.5.1/codex-rs/tui/src/bottom_pane/hooks_browser_view.rs), open an event with Enter and select the individual command before pressing lowercase `t` to trust it. Avoid `t` on the top-level events page because it trusts all pending hooks. Leave other hooks alone. Check both enabled and trusted status. On a new device repeat the review. Verify actual event execution on a synthetic project. A real compact should supply a known ID from a saved note even when it was absent from chat.
4. To remove these handlers run `python scripts/configure_continuity.py --remove` from the same checkout and Python installation. The helper refuses changed definitions. Review these manually if the path changed. Start a new session. Existing notes, snapshots and other registrations remain intact.

## What to keep

At a decision, checkpoint reminder or handoff, compare the latest work with the previous note. Check the user’s requirements, exceptions, holds, time windows, corrections, exact identifiers and unfinished work. Preserve distinctions such as absent versus empty values. Record verified facts and label unknowns. Use these five fields.

| Field | What to preserve |
|---|---|
| Limits | Requirements, bans, exceptions and prerequisites. Label each ID by role, such as required mode or probe ID. |
| State | Current goal, revision, files and progress |
| Choice | What to do, why it matters and what can go wrong if ignored. Keep corrections and relevant rejections. |
| Proof | Root cause, verified fix and test evidence |
| Next | Current blocker and next action |

For each material choice, include the action, its rationale and the consequence of ignoring it. Use the same three labels for critical and decision records. A short example follows.

```text
Choice: What: Disable retries on job EX12 | Why: The receiver cannot detect duplicates | Risk: A retry can ship the same order twice
```

When evidence is missing, say unknown. Keep one decision per topic. Keep the rule and its scope together, such as staging only or until a specific approval. On standalone writes the checker warns about missing labels without blocking the write. It checks the Choice line and new critical or decision records. It cannot determine whether a reason is correct. The first-edit cue can be ignored by a model. It does not read the patch or generate a note by itself. Successful hook events alone cannot prove any information was saved.

When space is tight, recovery divides the existing character budget between up to two critical records. It keeps the three labeled parts together by shortening long values. Use the record ID for the original text. The old note format remains readable.

A standalone save warns about absent fields and omitted constraint IDs from the previous Limits line. Check each warning against the task. Intentional replacements can stand. The warning never blocks saving. Run `--review` to recheck field coverage. This catches missing structure and certain dropped IDs. It cannot detect an important instruction that never reached the note. Periodic reminders ask the active model to review the work. They do not launch another model or read transcripts.

| Priority | Record type | Recovery |
|---|---|---|
| Critical | `--record critical:policy` | Up to two latest distinct constraints, sharing a 480-character budget, even when older than the checkpoint |
| Important | `decision:slug`, `failure:slug`, `milestone:slug` | Latest eligible detail plus targeted search |
| Temporary | `--record temporary:build` | Search when needed. Excluded from automatic supplemental recovery |

Use the same topic key to correct a record. To retire a critical constraint, replace it under the same key with a short statement of its withdrawal. Review the current note too. Do not reuse a key for unrelated facts. Temporary records remain on disk. Recovery clips long content. Use the supplied number with `--show` to verify the full text.

## Commands

From the dev-workspace checkout, substitute the absolute project root for `<root>`. The installed instructions give the absolute helper path. A normal read does not open the history files.

| Task | Command or arguments |
|---|---|
| Read active note and its digest | `python scripts/project_note.py "<root>"` |
| Save merged checkpoint from UTF-8 stdin | Append `--save <digest>` |
| Record durable Markdown from UTF-8 stdin | Append `--record decision:cache-ttl`, `--record failure:late-ack` or `--record milestone:release-3` |
| Search one project | Append `--find "cache TTL" --limit 2` |
| Include older topic versions | Append `--find "decision:cache-ttl" --history` |
| Read one complete archive item | Append `--show 7` with the returned number |
| Replace without copying the prior checkpoint | Append `--save <digest> --no-archive` |

A topic holds up to 8,000 characters per version. Repeating the latest identical text is a no-op. The last write wins for a topic, while older versions stay on disk. Checkpoints use a digest guard. A topic update is a separate append and does not require the checkpoint digest. Use distinct keys for different branches when decisions conflict.

Search matches all supplied terms literally, ignoring case, with word boundaries. It does not infer synonyms. Matches rank critical, important, temporary, then snapshots. Newer entries come first within each group. Default search hides superseded topic versions and collapses matching bodies that differ only in whitespace. Use --history to inspect all copies. Consolidation is a filtered view. No originals are deleted. Up to three excerpts of 480 characters each are returned by default. The limit is 1–10. No matches produce empty output. At 32 eligible entries, eligible searches build a private .index.sqlite3 word filter beside the project note. The initial build reads the records. Later searches check file metadata, update changed filters and verify candidate text against Markdown. Unsupported terms, contention and cache errors fall back to scanning. The cache uses hashes and can reveal likely word membership. Treat it as private. It is disposable and can be rebuilt from Markdown. Search time and disk use still grow with archive size. Use exact IDs when known. Historical checkpoints can repeat a superseded decision even if the older dedicated version is hidden. Check the current files before acting.

## Privacy and rollback

The note and its sibling history directory live in `$CODEX_HOME/project-notes/`, normally `~/.codex/project-notes/`. Their filename stem is a hash of the resolved, normalized root path. Two checkouts with the same folder name have different stores. Moving a checkout changes the key. Branches in a single checkout share one store. History stays local and is stored as plain Markdown. Protect it with the operating system account. Never put it in a shared or synced folder.

No automatic expiration or deletion is performed. Replacing a note does not erase older copies. If a note needs redaction, use `--no-archive` with the corrected checkpoint and check earlier records separately. Use the Python helper's `note_path(root, home)` function to identify the exact note and `folder_for(path)` for its history directory. Stop writers before an owner-approved manual cleanup. Do not delete the entire notes directory. Reverting to the earlier helper leaves all history intact and reads the same active checkpoint format.

## Filter large output

Scope the command first. Prefer a small number of explicit paths and exact fields. Use ordinary ripgrep for a known pattern. For mixed output, the optional [focus helper](../scripts/focus.py) reads pasted or piped UTF-8 text. It never runs a command.

```powershell
git diff --no-color -U0 HEAD -- src/a.py src/b.py | python "$HOME/dev-workspace/scripts/focus.py" diff policy
Get-Content -Encoding UTF8 -LiteralPath build.log | python "$HOME/dev-workspace/scripts/focus.py" log RETRY
```

Diff mode expects Git patch headers. It includes both additions and removals matching any literal term, plus rename, copy, mode and binary metadata. Omit terms to see all changed lines within the output limit. Log mode includes common failure and warning signals, counts and extra literal terms, with input line numbers. It can match benign messages or miss unfamiliar formats. The default output keeps the first and last matches up to 60 lines and clips long lines at 320 characters. Adjust `--limit` and `--width` when needed.

Check the original exit status and unfiltered summary separately. A downstream filter can hide the upstream exit status. Reopen original evidence when a line was clipped, results were omitted, counts differ or no match was found. Use the full diff for broad reviews and the full source for permission, security and release decisions.

[Benchmark and limitations](reports/2026-12-20-project-history-benchmark.md)
