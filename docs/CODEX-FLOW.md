# Codex flow: the same decisions through native Codex surfaces

This is the Codex companion to the shared installation policy. It does not
change Claude's settings, mods, hooks, skills, prompt layout or schedule.

## Parity map

| Claude behavior | Codex behavior |
|---|---|
| Shared personal rules in CLAUDE.md | The same managed rules in AGENTS.md; preserve unrelated text |
| Live installation guard | Codex PreToolUse hook plus an observed harmless blocking probe |
| Fresh SkillSpector review | The same review_skill server, with host set to codex |
| Full chat review and display-only approval card | Full chat review and a local review image in chat, before the native prompt |
| Claude's own Allow once / Deny prompt | Codex's own install_reviewed prompt, with the unchanged summary argument |
| Card's assistant explanation | Labeled Codex summary and assessment, separate from scanner evidence |
| Weekly report-only check | A Codex automation running check_skill_updates.py --host codex |
| Session goal and activity bar | Native Codex goal and running summary when available; use real status, not invented percentages |
| Usage rings and Compact button | Use the host's existing usage/context controls; do not invent quota/reset data or fake buttons |
| Installation record and backup | Host-specific device observation, installation log, and verified GitHub sync |

Codex has no Claude mod runtime in this flow. The review card is conversation
content, not an attachment inside the native permission dialog. It never
grants approval, changes a scanner verdict, or calls an installer. Native
approval and a matching fresh scan remain mandatory. Report any missing
host capability rather than claiming equivalent UI exists.

## Show the review card

1. Stage and scan the selected exact files through skill-install-review.
2. Save the actual JSON object from review_skill to a local task folder.
   Preserve review_id, summary, components and every finding. Do not reconstruct
   scanner evidence from memory or let an assistant assessment replace it.
3. Read the staged SKILL.md. Write a separate local JSON file with `summaries`
   and `notes`, keyed by skill name. Summaries say what each skill does in
   1–2 sentences; notes give the assistant's evidence-based assessment.
4. Run the display-only renderer:

   ```powershell
   python scripts/render_codex_review.py --review <local-review.json> --notes <local-notes.json> --output <local-card.png>
   ```

   PNG uses Pillow if already available. Do not silently install dependencies.
   HTML output (`--output <local-card.html>`) needs only standard Python.
   If the image cannot be displayed, retain the full Markdown review; explain
   that only the visual is unavailable. Inspect the generated image for readable,
   unclipped content before showing it with a local absolute-path Markdown image.
5. Show the full installation review in chat, with the card before the native
   prompt. Preserve source/revision, coverage gaps, capability consequences and
   recommendation. Then call install_reviewed with the real review_id and
   unchanged summary. Never put Allow/Deny controls on the card.

The renderer reads local JSON and writes only the requested display file. HTML
escapes supplied text and has no scripts or network access. PNG expands to fit
the content. The original scanner summary remains available in HTML. Review
files and images stay local because they may contain private paths or source
excerpts. The renderer does not authenticate a review: the server revalidates
the files and review identity at installation.

## Weekly check

Use Codex's Automations tools to inspect or create the report-only schedule.
Default for this device: Mondays at 09:05, Asia/Kuala_Lumpur. Inspect existing
automations before creating one; do not duplicate it or change Claude's task.
The prompt runs `python scripts/check_skill_updates.py --host codex --json`
in the dev-workspace checkout and reports available updates and unknowns.
It must not install anything, modify the repository or change configuration.
The shared inventory can retain different installed revisions in
`host_overrides.codex` and `host_overrides.claude`. The checker uses only the
selected host's source/version override; a Codex update must not overwrite
Claude's recorded revision. `backup_revision` and `backup_source` identify
the current saved payload when it differs from an older host installation.
On a different device, verify its checkout and schedule; a Git clone does not
create a local automation. Tool success verifies schedule creation, not a
future successful run.

## Full update and acceptance

Check the owning source, not only the age of a chat or installation log:

- Repository and managed rules match; local customizations are preserved.
- Hook registration uses the current script and interpreter. Preparation and
  local tests pass. A benign command runs and the harmless install probe blocks.
- Security MCP registration resolves to the intended checkout; tools are live;
  saved approval settings and the observed human prompt are recorded separately.
- Selected skills pass fresh scanning and installation verification. A core
  bundle skill uses the core bundle installer and receipt, not the individual
  updater. A changed local payload is not silently overwritten.
- A real user denial leaves files unchanged. A real approval installs only the
  reviewed files. No answer is never treated as approval.
- Card evidence matches its source review. Native prompt readability is checked
  on the actual client. Start a fresh session to verify updated skill discovery.
- Scheduled check exists and installs nothing. Native session goal/activity is
  used where available; missing usage/compaction APIs remain explicitly limited.
- Sanitized inventory and installation records are backed up. Private session
  notes and remaining live checks belong in the Obsidian dev-workspace vault.

Never change Claude to achieve Codex parity. Shared source changes must keep
Claude behavior intact; Codex-specific presentation belongs in this document
and the Codex renderer, not in Claude's mod or security gate.
