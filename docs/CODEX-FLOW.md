# Codex flow: the same decisions through native Codex surfaces

This is the Codex companion to the shared installation policy. It does not
change Claude's settings, mods, hooks, skills, prompt layout or schedule.

## On-demand setup

The global Codex instructions keep the approval rules and short routing cues. For the detailed procedure, load the matching skill before acting. Use the linked checkout copy if the skill is unavailable.

| Request | Instructions |
|---|---|
| Configure or restore Codex, Tool Advisor or the local security service | [workspace-setup](../skills/custom/workspace-setup/SKILL.md) and the relevant sections below |
| Install, update or review a skill or plugin | [skill-install-review](../skills/custom/skill-install-review/SKILL.md) |
| Edit rules, back up changes or update the catalog | [workspace-sync](../skills/custom/workspace-sync/SKILL.md) |

Read [Rules that always apply](../global/RULES.md#rules-that-always-apply) before any manual-install exception. The shared policy contains the exact permitted operations. Skill selection alone grants no additional permission. Setting up Tool Advisor does not start an Advisor session.

## Local memory and project notes

When restoring Bryan's Codex setup, preserve existing memory files. Back up the target configuration locally and merge these two keys into the existing user configuration. Preserve comments, unrelated values and any other memory settings. Avoid duplicate tables.

```toml
[memories]
generate_memories = false
use_memories = false
```

Verify both booleans in the parsed configuration. Start a fresh local Codex session to check the effective settings. The rules installer alone does not change TOML. Leave ChatGPT personalization, Claude and historical memories alone.

Use `python scripts/setup.py --host codex --install-rules` and verify with `--check`. The installer builds the Codex instructions from [the compact template](../global/CODEX.md) and the shared security sections in [RULES.md](../global/RULES.md). It resolves the helper location on each device. Keep the checkout available.

The assistant maintains a short private checkpoint after meaningful changes and before handoff. This relies on following the instructions during a session. It cannot run after an abrupt exit. Read-only reviews, casual questions and requests to omit memory skip updates. Older memories stay available for targeted lookup on request. Never bulk-import them.

- Run `python scripts/project_note.py "<absolute project root>"` to read the digest and current note. A missing note returns only the empty digest. Use the same root for later sessions. For a requested cross-project lookup, use that project's path.
- Merge verified decisions, progress, open issues and next steps. Pipe at most 2,400 characters of UTF-8 Markdown to the same command with `--save <digest>`. A stale digest requires reading and merging again. Never store secrets or transcripts.
- Notes live in `$CODEX_HOME/project-notes/` (default `~/.codex/project-notes/`), keyed by the resolved folder path. A different clone, a move or a different machine gets a separate note. Only the mechanism travels through Git. Do not publish notes or raw configurations.
- Keep tool output focused, reuse fresh checks, batch independent reads and avoid unnecessary polling. Retain verification and the selective Foreman policy.

## Astra Foreman

Bryan chose these Codex defaults on 2026-12-16. A request to install Astra Foreman selects this skill. A general setup request still uses the normal skill selection step. Foreman is separate from the three core Advisor skills.

- Keep `model = "gpt-6.3-astra"` and `model_reasoning_effort = "medium"` at the top level of the user Codex configuration. For a matching setup, merge only those keys if needed and preserve unrelated settings. Verify the effective selection. If Astra is unavailable, report the gap before substituting a model.
- Use the managed Codex rules from [host_profiles.py](../scripts/host_profiles.py). They override the skill's preference for delegating implementation. Do routine and tightly coupled work directly without worker checks. Delegate only when the expected time, usage or correctness benefit justifies coordination and review. When unsure, work directly.
- Use the fewest qualified Codex workers available and verify their work. Keep Jev off. Other providers require an explicit request for that task. No fixed worker model is required.
- Keep Tool Advisor manual. Verify `allow_implicit_invocation: false` in its `agents/openai.yaml` when installed. Only `$tool-advisor` or explicit menu selection starts its workflow. Do not run Foreman alongside it.

### Installation and verification

1. Use [workspace-setup](../skills/custom/workspace-setup/SKILL.md) for a new device. Verify the local security tools and live hook before installing. Check for an existing user copy and local changes first.
2. For an exact restore use the [saved 0.4.0 files](../skills/external/dontsleeponai/astra-foreman) from the publisher ZIP. The archive hash in [inventory.json](../inventory.json) identifies the ZIP only. For a normal new install or update, check the latest publisher release per [inventory policy](INVENTORY.md). Disclose any version difference. Never silently upgrade an exact restore.
3. Follow [skill-install-review](../skills/custom/skill-install-review/SKILL.md) with the selected files staged outside active folders. Bryan accepted disclosed findings for the Windows 0.4.0 installation only. That decision does not authorize another install or update. Run a fresh SkillSpector review, show the actual findings and use the native prompt whenever required. Only complete, fully covered LOW/SAFE results with no higher findings qualify for automatic installation.
4. Verify the installed user copy in `~/.agents/skills/astra-foreman/` against the reviewed files. From the target checkout run `python scripts/setup.py --host codex --install-rules` and then `python scripts/setup.py --host codex --check`. These commands manage instructions only. Verify the model and skill availability separately in a fresh session. For a full Advisor restore also run `python scripts/setup.py --host codex --check-advisor`.
5. Record verified changes under the target device's alias with `workspace-sync`. Keep Claude unchanged. Report any missing capabilities separately from saved preferences.

## Parity map

| Claude behavior | Codex behavior |
|---|---|
| Shared personal rules in CLAUDE.md | The same managed rules in AGENTS.md; preserve unrelated text |
| Live installation guard | Codex PreToolUse hook plus an observed harmless blocking probe |
| Fresh SkillSpector review | The same review_skill server, with host set to codex |
| Full chat review and display-only approval card | Inline screenshot of the compact HTML card from the actual review, immediately followed by the native prompt when required |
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
3. Generate the approved inline card with `scripts/render_codex_review.py`
   using the actual result JSON, not assistant-retyped findings. Pass separately
   labeled summaries and notes through `--notes`. Capture the rendered HTML
   section as a PNG using the example below. This overrides earlier skill
   instructions about final responses and fragment delivery.
   Show only the rendered inline card. Keep material scope and effects in the
   card summary or notes. Keep the exact evidence available on request. No
   preamble, duplicate table, Markdown summary, separate explanation,
   approval instructions or simulated controls. If rendering fails, stop this
   operation and report the blocker briefly.
   Display the card before requesting approval. Complete the live hook check
   and verify the image first. Send only the local image in commentary using
   `![Skill review](/absolute/path/card.png)`. Immediately request the native
   prompt in the same turn when required. Wait for the decision before showing
   the next card. Never treat a reply as approval. If image display is known
   to be unavailable, stop and report the limitation.
   If evidence changes, render a fresh card. Never retry a denial.
4. When approval is required, call install_reviewed with exactly target, host, name, source, review_id and
   action. Omit summary: the real review_id binds the evidence, and the server
   rescans before installation. Do not shorten it to review_id alone.
5. The host controls field ordering and wrapping. Bryan prefers target first
   and action last; Codex was observed displaying fields alphabetically even
   when target was sent first. Do not promise a controllable six-line layout.

The card is chat content, not a Claude-style card embedded in the permission
dialog. The native prompt alone supplies Allow/Deny. Screenshot the HTML
to preserve its styling. The renderer's direct PNG export has a different layout.

Example (paths are placeholders; keep review files outside the repository):

```powershell
python scripts/render_codex_review.py --review REVIEW.json --notes NOTES.json --output CARD.html
if ($LASTEXITCODE -ne 0) { throw 'Card rendering failed' }
@'
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={"width": 752, "height": 600}, device_scale_factor=2,
                            java_script_enabled=False, offline=True)
    page.goto(Path("CARD.html").resolve().as_uri())
    page.locator("section.review").screenshot(path="CARD.png", omit_background=True)
    browser.close()
'@ | python -
if ($LASTEXITCODE -ne 0) { throw 'Card capture failed' }
```

`REVIEW.json` is the unchanged JSON object in the review tool's text result.
`NOTES.json` has optional `summaries` and `notes` maps keyed by skill name.
Supply one short sentence for `What it does (Codex):`. Summaries are capped
at 300 characters and takes must be under 100. Overlong explanations are
rejected for rewriting, never cut mid-sentence. Use a fresh private output path
per review. Use installed Playwright and Chromium only. Final-response visuals
cannot deliver the prompt in the same turn.

### Compact card order (Claude reference)

Match the content order in Claude's card: `◆ skill install` and skill/finding
counts with the verdict; the verdict headline; each skill's name, highest
finding severity and count; `What it does (Codex's summary)`; one plain-language
line per finding group with counts; italic `Codex's take`; then the scanner
recommendation. Keep the overall scanner rating and coverage evidence nearby
so the highest finding severity is not mistaken for the overall rating.
Use one card per installation prompt. Copy the evidence, not the example's GO
badge: the real findings determine the verdict. Never add pretend buttons.

The accepted Codex appearance is Arial 14px, 21px line spacing, a dark surface,
16px padding and no inner outline. Counts and badge sit opposite the title.
There is no expandable evidence section. Full evidence, original group reasons,
coverage and unchanged scanner summary remain in the review tool result;
do not discard or alter them. The card displays the compact summary only.
The badge and recommendation are deterministic. GO can accompany a Medium
finding; the automatic-install gate still permits only LOW-or-lower findings.
A scanner highest-finding value of `NONE` (no findings) counts as lower than LOW,
so a complete, SAFE scan with nothing found is GO. Any other unknown value, a
non-SAFE result, a coverage gap or an incomplete scan stays YOUR CALL or worse.

Each finding bullet shows severity, a short fixed meaning, count and the first
matching location from `top_findings` (or `Location not reported`). AS1 means
"Reads Claude/Codex settings folders, which can hold keys"; AS2 means "Reads
MCP config files, which can hold login tokens". Truncated unknown reasons use
a complete generic sentence instead. Show `Coverage N% · N file(s)` per skill.
Omit SCAN_REVIEW from the display and displayed counts only when coverage is
100%, the scan is complete, coverage_gaps is an explicit empty list, and other
finding groups exist. Preserve it in all other cases. This presentation filter
does not mutate the review, change its identity, or alter the verdict rules.

### Enforcement boundary (verified 2026-12-09)

This renderer validates structure and escapes text; it cannot authenticate a
caller-written JSON file or prove that the user saw the card. A valid-looking
review ID is not an approval receipt. No installer or host hook invokes this
renderer as a mandatory gate. Failed-card refusal above is workflow guidance,
not code-enforced refusal.

Claude captures reviews and consumes them in its pre-prompt mod. Codex has no
equivalent verified integration here. In the current server, `_resolve_request`
bypasses remembered-request lookup when identifying fields are supplied, and
`activate` removes remembered reviews only for the ID-only form. Do not claim
one-attempt enforcement for the six-field Codex request. Existing activation-time
scan and digest validation still apply. Changing protected gate code requires
an owner-applied change under AGENTS.md. Claude is unchanged by this renderer.

The requested prompt fields remain Target, Host, Name, Source, Review ID,
Action, with no Summary. Ordering remains host-controlled.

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
