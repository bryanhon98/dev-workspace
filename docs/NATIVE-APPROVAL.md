# Native skill approval in Codex and Claude Code

## Owner review for shared hook edits

The separate `edit_shared_hook_once` tool changes executable code in `scripts/skill_security_hook.py` for both hosts. It needs Python with Tk and an interactive desktop. On each Codex device, merge this setting into the user configuration once.

```toml
[mcp_servers.skill_security.tools.edit_shared_hook_once]
approval_mode = "prompt"
```

Restart both hosts. Claude receives the tool's user-interaction metadata. Check each host personally with a comment-only proposal. Require a fresh host prompt, allow the call once, then deny the separate local diff and verify the file hash stays unchanged. Stop if either prompt is missing. The server cannot independently confirm that the host displayed its prompt.

For a real change, read the complete diff before approving it locally. The owner window expires after 90 seconds. Each call checks the original SHA-256, one unique text replacement and Python syntax. An approved change can still weaken security for both hosts. Verify the result, run hook tests and recheck host trust after edits.

### If a hook approval is missing

Stop the edit. Check the active Codex session as well as the saved settings. The expected values are `approval_policy = "on-request"`, `approvals_reviewer = "user"` and `approval_mode = "prompt"` for the hook tool. A session still using `never` cannot be relied on for human approval. Changing the global policy can add other prompts. Restart Codex and verify the effective policy in a new session.

The second review opens in a separate Windows window titled **Owner approval | Shared security hook**. If the host prompt appeared and you allowed the call once, check Alt+Tab on the computer running the server. A “Denied or expired” result after about 90 seconds is consistent with a timeout. It does not establish that anyone clicked Deny. Verify the hook hash and leave the change pending. Use a separately requested comment-only test to check both prompts before proposing a real edit.

## Current scan-first policy (2026-11-16)

Follow [the installation review contract](INSTALLATION-REVIEW.md). Finish independent scans, show version/source and coverage, a findings table, simple "Approving this means" sentences, a reasoned recommendation, then one native permission prompt for results requiring acceptance. Preserve original payloads. LOW automatic approval requires a complete valid static report, 100% coverage, no gaps, SAFE/LOW overall and no higher individual finding.

The agreed interaction is **full review in chat, then one concise native Allow once / Deny prompt**. Do not also ask the user to type approval in chat. The proposed short prompt names the skill and version and says it will install the unchanged package reviewed above. The complete findings remain visible in chat, and exact-file/scan revalidation remains mandatory.

**Implementation status (2026-12-06):** `summary` is optional on `install_safe` and `install_reviewed`. The `review_id` is a digest of the files, findings and risk, so it alone binds the approval; a passed summary must still match exactly. The server also remembers each review's request (target, host, source, name, update) in memory, keyed by review_id, so install tools need only `review_id`; a remembered review installs once and is forgotten when the server restarts. A readable `action` input (`install` or `update`) replaces the `update` flag in prompts and gives the same review_id. On Claude, the approval card shows the full review and Claude sends target, host, name, source, review_id and action without the summary: Bryan chose this 6-line prompt (2026-12-06) over the review_id-only form, which stays supported but unused. The prompt title is built by the host from the tool name and cannot name the package. Plan: [INSTALLATION-REVIEW.md](INSTALLATION-REVIEW.md#concise-native-prompt-plan).

## Approval layout (final, chosen by Bryan on 2026-12-06)

Keep this exact layout on every device. Do not shorten or lengthen it without his request.

1. Full review in chat (findings table, assessment, "Approving this means").
2. Claude's own permission prompt, "Allow Claude to use install reviewed (skill security)?", whose "What Claude sent" box shows exactly six rows:

   ```
   Target     skill
   Host       claude
   Name       <skill-name>
   Source     <staged folder>
   Review ID  <64-hex review_id>
   Action     install | update
   ```

   No Summary row. Buttons: Add note / Deny / Allow once. This prompt is the only decision.
3. Below it, the `skill-approval-card` band (0.4.0+): verdict badge, then per skill "What it does (Claude's summary)", 1-2 plain-English sentences (added 2026-12-07), findings one per line in plain English, a short italic "Claude's take" (under about 100 characters, plain verdict such as "Likely false alarms: ..."), and the scanner recommendation. Display only, no buttons.

Needed on a new PC: the repo's `skill_security` MCP registered from this checkout (`scripts/native_approval_mcp.py`, commit `2977c6a` or later), the `skill-approval-card` plugin from this repo's marketplace, and the `skill-install-review` skill from `skills/custom/` (it tells Claude to send those six inputs). Codex also sends the six inputs without `summary`; its review is formatted directly in chat. See [CODEX-FLOW.md](CODEX-FLOW.md) for the host-controlled layout limits and compact card format.

## Three tools

- **review_skill**: scans inactive payloads and returns exact-file review identity, findings and coverage. It does not install or record approval.
- **install_safe**: automatically installs only eligible LOW/SAFE reports after revalidation.
- **install_reviewed**: revalidates accepted structured concerns, including HIGH/CRITICAL and incomplete reports. It depends on the host to enforce real human permission.

Malformed/unusable reports, unsafe paths and changed bytes cannot be approved. Recoverable errors must not prevent independent scans from completing. Review IDs are integrity fingerprints, not permission records.

**Observed behavior:** an earlier watermark installation returned success without a visible human prompt. Later user screenshots on 2026-11-16 show a full Humanizer review in chat followed by the native install_reviewed permission dialog with Allow once / Deny. This verifies that the dialog was displayed in that context, not that installation or rejection completed. Keep saved configuration, live tool loading, prompt display and action outcome distinct. Do not generalize the earlier session's approval policy to the current session.

The live hook's manually corrected maintenance guard is preserved. Patch destinations are parsed separately from patch prose. Bounded standalone reads are allowed, but compound shell inspections mentioning the server may still be rejected. Restart/reconnect after changes and test real human denial separately.

## Agent-assisted setup

A request to setup or update the workspace from this repository authorizes the
assistant to register this local MCP and merge the settings below. The user does
not need to copy commands or edit TOML. This exception covers only
`skill_security`; other services retain their existing manual-setup rules.

Inspect first and reuse an already-correct connection. Use the actual checkout
path and an available Python executable. Keep a local backup before edits,
preserve unrelated settings/comments and other servers, and avoid duplicate TOML
headers. Preserve stricter existing per-tool prompts and respect enforced host
policy. Explain the global impact of switching Codex to `on-request`.
Validate the resulting configuration and registration without running the server
script directly from an agent shell. Report configuration separately from live
connection and approval enforcement. Never export raw device configuration.

The assistant cannot answer a required host prompt for the user. An explicit chat approval is the user's installation decision, but does not attest to a separate host prompt.
After restart/reconnection, verify tool availability and have the user reject a
permission request to confirm that no installation occurs. If the host cannot
enforce required human permission, leave the affected installation inactive and retain
the user's chat decision. Use the documented human-operated terminal fallback only
if the user explicitly chooses it.

This is an agent-assisted setup instruction, not a new behavior of
`setup.py --setup-workspace` or the read-only no-argument command. The commands
below remain available for manual setup and are the agent's registration guide.

## Register on each device

First update your repository, ensure SkillSpector and the existing host hook
are installed, and test the hook live. Different devices must configure their
MCP connections separately.

### Codex Desktop or CLI (PowerShell)

```powershell
$server = (Resolve-Path .\scripts\native_approval_mcp.py).Path
codex mcp add skill_security -- python $server
codex mcp list
```

Open your Codex user configuration (normally `$HOME\.codex\config.toml`)
and **merge** these entries with the existing server settings. Do not create
duplicate TOML table headers. The top-level values must appear before
the first table header.

```toml
approval_policy = "on-request"
approvals_reviewer = "user"

[mcp_servers.skill_security]
tool_timeout_sec = 300

[mcp_servers.skill_security.tools.review_skill]
approval_mode = "approve"

[mcp_servers.skill_security.tools.install_safe]
approval_mode = "approve"

[mcp_servers.skill_security.tools.install_reviewed]
approval_mode = "prompt"
```

Retain the existing server `command` and `args` configured by the
`codex mcp add` command. A user-specific `approval_policy = "never"`
or `approvals_reviewer = "auto_review"` is incompatible with requiring a
human to approve. Verify the effective configuration before using this.
In Codex, `approve` means *never prompt*; `prompt` means *ask each time*.
Never enable persistent permission for `install_reviewed`. Restart Codex
and verify a rejected approval does not install anything.

### What the person reads

`review_skill` returns `summary` as a plain-language review, the same
content on both hosts:

```text
Install tool-advisor, grilling, find-skills? (codex, core)
✅ Go: low risk. 16 things flagged, none high-risk.

■ tool-advisor   Medium · 3 flagged
  What it does (from its SKILL.md): Finds the right tools and skills for a task. ...
  • Medium · Can change files but doesn't declare it up front
  ...
Recommendation: install. Nothing high-risk was found; ...
Allowing installs all 3 skills together, or none if anything fails. ...
```

Anything other than "Go" also lists the scanner's exact result
(`Scanner result for X: CRITICAL / DO_NOT_INSTALL`), coverage gaps and
skills that could not be checked. Codex shows this text in its own
`install_reviewed` prompt. On Claude, the `skill-approval-card` mod
(`plugins/skill-approval-card`) draws the same table above Claude's
question dialog. The finding wording lives in `PLAIN` in both
`scripts/native_approval_mcp.py` and the mod; keep them in step.

"What it does" (chosen by Bryan, 2026-12-07):

- **On the card: Claude's summary only.** Before `install_reviewed`, Claude
  reads the staged `SKILL.md` and sends 1-2 plain-English sentences per
  skill (300 characters at most) through `explain_review` (`summaries`).
  The card shows it as "What it does (Claude's summary)". The card cuts at
  a whole word only past 400 characters, so a summary that keeps to the
  limit shows whole. It is Claude's words, labeled as such.
- **Fallback:** if Claude sent no summary, the card shows the skill's own
  `description` instead, as "What it does (from its SKILL.md)", cut after
  300 characters. The server reads it from the reviewed files, so the
  `review_id` already binds it. The review text includes this line, up to
  400 characters. Codex shows the full review in chat, not in the native prompt.

Neither changes the verdict. The label `What it does (from its SKILL.md): `
lives in both files; keep them in step.

A Codex `PermissionRequest` hook (for example a phone-approval app) can
answer this prompt for you. Whatever answers it approves the install.

### Claude Code (PowerShell)

```powershell
$server = (Resolve-Path .\scripts\native_approval_mcp.py).Path
claude mcp add --scope user --transport stdio skill_security -- python $server
claude mcp get skill_security
```

The `install_reviewed` MCP tool declares
`_meta["anthropic/requiresUserInteraction"] = true`.
Claude Code documents that this requires a human prompt even in auto or
bypassPermissions modes, and disables "don't ask again". Some Claude
frontends show the full permission dialog in a terminal rather than a
one-tap button. Test the actual version and surface you use.

## Agent conversation workflow

Tell Codex or Claude:

> Scan the skill with the skill_security MCP `review_skill` tool.
> Show me grouped findings and the features. If LOW/SAFE, use
> `install_safe` only when the full LOW eligibility gate passes. For other assessable results,
> present the full review, then call `install_reviewed` to request native permission with the exact
> review_id and the six identifying fields, without summary. I will approve or reject in the host's native
> permission UI. Never answer permission prompts for me.

To review all three core Advisor skills:
```json
{"target":"core","host":"codex"}
```

For one staged external skill:
```json
{"target":"skill","host":"codex","source":"ABSOLUTE_STAGE_DIR","name":"skill-name","action":"install"}
```

The agent passes the same target, host, source, name, and action arguments
plus the exact `review_id` from `review_skill`, omitting `summary`. The MCP
installer rescans all content before activation. Core setup also requires
an already-approved host security hook and writes managed global rules;
restart the host after installation.

The initial hook preparation is still:

```powershell
python scripts/setup.py --host codex --setup-workspace
```

Approve the host hook and test a live blocked command before continuing.
Native MCP setup does not itself verify that live hook test.

## Security limitations and fallback

The MCP process itself cannot independently attest that a real Codex or
Claude dialog appeared. **The host must enforce the tool approval.** On
Codex, keep the per-tool approval policy `prompt`, global reviewer `user`,
and an interactive approval policy. On Claude, the require-user-interaction
tool annotation is the native permission mechanism.

An agent with unrestricted local code execution under the same OS account
may bypass a user-space hook or call Python directly. Do not treat this as
an operating-system-enforced sandbox. Keep the host hook and ordinary OS
security boundaries; review any changes to agent permission settings.

If the native host prompt is unavailable, fail closed; do not pass a
model-generated `approved` flag. The existing direct terminal installer
remains available for human-operated `[y/N]` approval.

Sources:
- https://learn.chatgpt.com/docs/extend/mcp
- https://learn.chatgpt.com/docs/config-file/config-reference
- https://code.claude.com/docs/en/mcp
