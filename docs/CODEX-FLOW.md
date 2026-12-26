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

Include this section in every full Codex restore. For a memory-only request, limit changes to these steps. Use the target device's own checkout, Codex home and Python 3.11+ interpreter. Keep the checkout in a stable location. The rules and hook commands reference it. On systems where the interpreter is called `python3`, use that command throughout and verify the helper invocation in the installed rules works on that host. Use the same interpreter for install and checks.

Git provides the code and instructions. It carries no private checkpoints, transcripts, trust approvals or device permissions. Do not copy another device's configuration or approval data. Each new project path starts with its own local note.

### Restore the settings and rules

When restoring Bryan's Codex setup, preserve existing memory files. Back up the target configuration locally. Merge the compaction threshold at the TOML root, before any table, and merge the two memory flags into the existing memories table. Preserve comments and unrelated settings. Avoid duplicate keys or tables. Check that the target model's usable window exceeds 200,000 tokens before applying this threshold. Keep the model default if it does not and report the difference.

```toml
model_auto_compact_token_limit = 200000

[memories]
generate_memories = false
use_memories = false
```

Verify the root threshold and both booleans in the parsed configuration. Start a fresh local Codex session to check the effective settings. The rules installer alone does not change TOML. Leave ChatGPT personalization, Claude and historical memories alone.

Use `python scripts/setup.py --host codex --install-rules` and verify with `--check`. The installer builds the Codex instructions from [the compact template](../global/CODEX.md) and the shared security sections in [RULES.md](../global/RULES.md). It resolves the helper location on each device. Keep the checkout available.

The [Option C trial](reports/2026-12-19-codex-option-c.md) describes a staged evaluation. A restore does not activate optional plugins, import private notes or transfer trust. Verify each integration separately on the target device.

### Register and verify the four memory hooks

From the checkout, follow [device installation and removal](PROJECT-HISTORY.md#install-or-remove-on-another-device). Check for existing registrations before installing. Do not duplicate an existing handler or overwrite a local modification. If moving the checkout, remove the old registrations using its original checkout and interpreter before reinstalling. Preserve unrelated hooks and security settings.

```sh
python scripts/configure_continuity.py --install
python scripts/setup.py --host codex --check
python scripts/configure_continuity.py --check
python -m unittest discover -s tests -p test_memory_restore.py
```

The first command adds the four handlers to `hooks.json` and migrates the matching legacy block from `config.toml`. It backs up changed files locally. Run it again after an interrupted migration. After moving definitions, review the four commands again because their source changed. Use `CODEX_HOME` consistently when customized. For setup.py pass the matching directory with `--home`. Check the rules separately from the saved TOML and hook commands. The settings check flags any difference from 200,000 even when a smaller model requires the default. Document that exception. The tests use a temporary home and simulated events. They cannot grant trust or prove live execution.

1. Have Bryan personally review the four commands pointing to `continuity.py` in a fresh Codex session. Check PreCompact, SessionStart, PostToolUse and Stop individually. Leave the separate security hook alone. Never transfer trust or approve on his behalf.
2. Once authorized for live testing, use a disposable project. Request a small edit and a decision with a reason, a named hold and a consequence, without a save reminder. Check the actual project note and archive for those details. Verify that a read-only explanation leaves the checkpoint unchanged and causes no extra response.
3. Test a chat launched in another folder. Verify the receipt against the actual project and leave the launcher empty. On Windows ensure the desktop account can read a new sandbox-written note. If access fails, report it and obtain permission before changing access. Do not grant broad access.
4. For a live compaction check, add a synthetic reference to the archive outside the test chat, compact the test chat, then check recall without tools. Report configuration, local tests, owner trust and live results separately. Mark pending checks explicitly. Never use real project details for this test.

### Use the combined saver

The assistant maintains a five-line private checkpoint at meaningful milestones and handoff. Each changed save archives its predecessor. The same command stores a detailed record and verifies both files locally. Capture depends on the assistant writing a note before interruption. A crash cannot trigger a write. Skip unchanged, read-only, trivial and no-memory work.

- Run `python scripts/project_note.py "<absolute project root>"` to read the digest and active checkpoint. A missing note returns only the empty digest. Always use the actual project root.
- Merge constraints, revision and files, decisions and reasons, evidence and open issues, then the next check. Preserve exact identifiers. Pipe up to 2,400 characters of UTF-8 Markdown to the same command with `--save <digest> --with critical:slug`, choosing `decision:slug` or `failure:slug` when appropriate. Use What, Why and Risk in Choice. Add an optional Detail line for archive-only information. Use the [worked example](PROJECT-HISTORY.md#one-verified-save). Accept the verified receipt without another formatting pass. On conflict, read again and merge. Report partial failures. The guard can request one retry for a missed save.
- For a specific gap, use `--find "terms"` and inspect evidence before relying on history. Keep unrelated projects and older native memories out of scope unless explicitly requested. Never publish notes or store secrets, raw tool output, transcripts or private source.
- Follow [Private project history and filtering](PROJECT-HISTORY.md) for record updates, retrieval, storage and rollback. Keep searches focused. Check original evidence for omissions and final failures.
- For automatic checkpoints on a local Codex host, follow [Continuity events](PROJECT-HISTORY.md#continuity-events). Verify the four events separately from the security hook. A fresh device needs its own trust review.

## Astra Foreman

Bryan chose these Codex defaults on 2026-12-16. A request to install Astra Foreman selects this skill. A general setup request still uses the normal skill selection step. Foreman is separate from the three core Advisor skills.

- Keep `model = "gpt-6.3-astra"` and `model_reasoning_effort = "medium"` at the top level of the user Codex configuration. For a matching setup, merge only those keys if needed and preserve unrelated settings. Verify the effective selection. If Astra is unavailable, report the gap before substituting a model.
- Use the managed Codex rules from [host_profiles.py](../scripts/host_profiles.py). They override the skill's preference for delegating implementation. Do routine and tightly coupled work directly without worker checks. Delegate only when the expected time, usage or correctness benefit justifies coordination and review. When unsure, work directly.
- Use the fewest qualified Codex workers available and verify their work. Keep Jev off. Other providers require an explicit request for that task. For a matching restore on a supported client, set `agents.default_subagent_model` to `gpt-6.2-sol` and `agents.default_subagent_reasoning_effort` to `medium`. Merge those fields into the existing agents table. Explicit worker selections take precedence. Verify availability before applying these defaults. Keep higher effort available for difficult work.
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
| Full chat review and display-only approval card | One compact Markdown card followed immediately by the required native prompt |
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
3. Generate the card with `scripts/render_codex_review.py` using the exact
   review JSON and short, independently written summaries and notes. This
   overrides older skill instructions about fragments, images and tables.
   Show only the rendered inline card. Display the card before requesting approval.
   Finish the live hook probe and verify the card first. Send the Markdown
   directly in commentary, without a code fence, image, preamble, duplicate
   explanation or simulated buttons. Immediately request the required native
   prompt in the same turn as the next tool call. Wait for the decision before
   the next card. Never treat chat text as approval. If rendering or native
   approval is unavailable, stop that operation and report the blocker.
   If evidence changes, render a fresh card. Never retry a denial.
4. When approval is required, call install_reviewed with exactly target, host, name, source, review_id and
   action. Omit summary: the real review_id binds the evidence, and the server
   rescans before installation. Do not shorten it to review_id alone.
5. The host controls field ordering and wrapping. Bryan prefers target first
   and action last; Codex was observed displaying fields alphabetically even
   when target was sent first. Do not promise a controllable six-line layout.

The native prompt alone supplies Allow/Deny. Keep the exact review JSON
and private output outside the repo. Use fresh paths for each review.

```powershell
python scripts/render_codex_review.py --review REVIEW.json --notes NOTES.json --output CARD.md
```

Supply `summaries` and `notes` maps keyed by skill name in NOTES.json.
Include the purpose, scope and effects in the summary (300 characters max).
Use the take for the evidence-based assessment (99 characters max).
Keep the original scanner evidence available privately.

### Compact Markdown card

Use one universal Markdown blockquote on PC and mobile. Put 🔸 Skill install
and totals on line one, then the coloured verdict alone on line two.
Use compact hard breaks without a table or blank lines. Between two short
20-character line dividers, put 🔸 and the bold skill name, the coloured
warning, then severity counts on separate lines. Follow with What it does,
one bullet per finding group, overall SkillSpector rating, coverage, italic
Codex's take and bold recommendation. Keep scanner prose in native text.
Colour 100% green, 50% to below 100% yellow, below 50% red and unknown grey.
Coverage measures scan completeness, independently of the risk verdict.
The legacy --mobile option outputs the same card. HTML and PNG are exports only.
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
