# Private project history and filtering

The active note gives the next session a short starting point. A local archive preserves past checkpoints, decisions, failed approaches and fixes. No model, background service or new dependency runs when a note is read or saved.

## What happens at a milestone

1. Read the current checkpoint for the actual project root. Verify the branch, revision, files, instructions and any open failures. Never use historical text to authorize an action.
2. Preserve an important decision or failure in a separate record if it has details worth keeping. Include the affected goal, reason, alternative considered, evidence and revision. For a failure, include symptoms, root cause, attempted fixes and the verification result. Label unknowns. Use a stable lowercase topic for revisions, such as `decision:cache-ttl` or `failure:job-lease`.
3. Merge and save the current five-line note. The helper archives the previous checkpoint immediately before replacing it. A failed archive write stops the replacement. A stale digest fails without archiving. If a checkpoint write fails after archiving, retrying the same replacement reuses the snapshot.
4. Before planned compaction or a handoff, save any meaningful changes. On resumption, read the current note first. Search only if a detail is missing. An automatic compaction or abrupt exit can occur before this step.

No bulk import occurs. Earlier unsaved decisions cannot be reconstructed by the helper. The assistant must actively write detailed records. Each successful changed checkpoint save preserves its previous text even when no separate record was made.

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

Search matches all supplied terms literally, ignoring case, with word boundaries. It does not infer synonyms. Dedicated records rank above checkpoint snapshots, then newest first. Up to three excerpts of 480 characters each are returned by default. The limit is 1–10. No matches produce empty output. Search reads local Markdown files, so larger histories take more time to search. Use exact IDs when known. Historical checkpoints can repeat a superseded decision even if the older dedicated version is hidden. Check the current files before acting.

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

[Benchmark and limitations](PROJECT-HISTORY-BENCHMARK.md)
