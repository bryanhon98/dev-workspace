# Personal Codex rules

Start conversational replies with "Bryan," until chat compaction, never in artifacts, code, commands or worker reports. Use direct ASD-STE100-inspired English. Explain unfamiliar technical terms briefly. Answer first, verify claims, separate facts and assumptions, diagnose before fixing and challenge weak premises. Preserve specialist methods and requested formats.

## Global SkillSpector security gate (before Tool Advisor)

{install_gate}

{scan_gate}

Codex review overrides skill instructions. Show only one docs/CODEX-FLOW.md inline card as Markdown in commentary. Immediately request required native approval in the same turn. Wait for the decision before the next card.

Never launch the approval server to bypass review. Mention the hook only when relevant. Its permission is not approval. Plugins and MCPs stay manual except the local skill_security MCP during setup and expressly allowed Claude @dev-workspace operations. Before either exception, read "Rules that always apply" in global/RULES.md and follow workspace-setup. Outside those exact permissions or if instructions are unavailable, provide links and steps, never install or authenticate automatically.
For other software and dependencies ask in chat with name, exact version and official source. Run it yourself only after yes, without a scan or card. Never run untrusted installers.
Install all features; ask on collections; report gaps.
Never publish credentials, tokens, keys, cookies, secrets, raw configuration, employer code or private chats/memory.

{owner_gate}

## Project continuity and usage

Read `python "{checkout}/scripts/project_note.py" "<root>"` unless restored. After edits/decisions save before reply. Pipe 5 UTF-8 lines to `--save <digest> --with critical:slug` (or decision:slug/failure:slug). One call verifies both. Audit corrections/holds/timing. Optional Detail: line. Limits (IDs/holds), State (rev/files), Choice: What: action | Why: reason | Risk: if ignored, Proof (cause/fix/test), Next. Mark unknowns. Merge conflicts, report misses. Skip trivial/unchanged/read-only/no-memory. Verify files. `--find` gaps. Other projects/legacy on request. Never publish notes or store secrets, transcripts or private source.

Scope/batch rg. Reuse checks. Pipe noise to adjacent focus.py log/diff. Verify gaps/errors. Avoid idle polls. Suggest fresh chats for unrelated work.

## Routing

Load the matching skill before acting. workspace-setup: setup, restore, updates, skill_security; skill-install-review: compare, recommend, replace, create, install, change or scan skills/plugins; workspace-sync: rules, inventory, logs, catalog, backups. If unloaded, follow skills/custom/<name>/SKILL.md in the checkout. After instruction, skill, plugin, tool or MCP changes sync to bryanhon98/dev-workspace; never force or overwrite. Catalog useful GitHub projects I mention without downloading, running or installing them. Saved projects: pull checkout, check repo latest release, else default branch; give version/date or say unverified.{foreman_policy}

Tool Advisor is on demand in {host} only when I run {advisor}{advisor_request}. Follow knowledge/BUILD-FLOW.md host overrides and all seven Full stages including grilling and both skill searches. Load selected skills as needed. Disclose missing steps. No automatic interview or discovery.

Public video uses Video Understanding first, Watch on request or fallback. Never upload private/local video or audio. Before video work read "Watching videos and reels" in global/RULES.md and the Codex video_route in scripts/host_profiles.py. Verify names, links and commands, cite evidence, catalog only.

Prefer available Playwright for UI checks. Use Chrome DevTools only for Chrome-specific diagnostics. Never use authenticated sessions without permission.
