# Codex flow: the same decisions through native Codex surfaces

This is the Codex companion to the shared installation policy. It does not
change Claude's settings, mods, hooks, skills, prompt layout or schedule.

## Parity map

| Claude behavior | Codex behavior |
|---|---|
| Shared personal rules in CLAUDE.md | The same managed rules in AGENTS.md; preserve unrelated text |
| Live installation guard | Codex PreToolUse hook plus an observed harmless blocking probe |
| Fresh SkillSpector review | The same review_skill server, with host set to codex |
| Full chat review and display-only approval card | Full Markdown review card directly in chat, before the native prompt (not an image) |
| Claude's own Allow once / Deny prompt | Codex's own install_reviewed prompt with six fields and no summary argument |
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

1. Stage and scan the exact selected files through skill-install-review.
2. Keep the actual review result private. Preserve review_id, summary, every
   finding, overall rating, highest finding severity and coverage evidence.
3. Format the review directly in chat using Markdown headings, a compact table
   and separators. Bryan chose this instead of a PNG/image card. Include the
   purpose (Codex's summary), source/revision, destination, staged status,
   findings with counts, coverage gaps, Codex's take, installation consequences
   and recommendation. Never draw pretend approval buttons.
4. Call install_reviewed with exactly target, host, name, source, review_id and
   action. Omit summary: the real review_id binds the evidence, and the server
   rescans before installation. Do not shorten it to review_id alone.
5. The host controls field ordering and wrapping. Bryan prefers target first
   and action last; Codex was observed displaying fields alphabetically even
   when target was sent first. Do not promise a controllable six-line layout.

The card is chat content, not a Claude-style card embedded in the permission
dialog. The native prompt alone supplies Allow/Deny. The optional legacy
scripts/render_codex_review.py exports PNG/HTML only when requested; it is not
the default review presentation and does not grant approval.

### Compact card order (Claude reference)

Match the content order in Claude's card: `◆ skill install` and skill/finding
counts with the verdict; the verdict headline; each skill's name, highest
finding severity and count; `What it does (Codex's summary)`; one plain-language
line per finding group with counts; italic `Codex's take`; then the scanner
recommendation. Keep the overall scanner rating and coverage evidence nearby
so the highest finding severity is not mistaken for the overall rating.
Use one card per installation prompt. Copy the evidence, not the example's GO
badge: the real findings determine the verdict. Never add pretend buttons.

Exact visual parity remains unresolved: Claude's card uses its `claude-code`
UI band extension; this Codex session exposes no equivalent card injection or
native permission-field ordering control. Chat Markdown is an approximation,
not proof of an integrated card. Do not claim that a hook configuration alone
provides this UI. The requested prompt order is Target, Host, Name, Source,
Review ID, Action, with no Summary.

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
  Codex active-path coverage includes both `.agents/skills` and `.codex/skills`,
  plus `.codex/plugins`. The additional skill path was owner-applied and live
  patch blocking verified on 2026-12-08. Existing command-classifier limits remain;
  this is not an operating-system write or deletion barrier.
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
