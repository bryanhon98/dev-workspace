---
name: workspace-setup
description: Bryan's device setup flow for the dev-workspace backup repo. Use whenever he says "setup my Claude using this repo", "setup my Codex", "setup tool-advisor", "setup/update this workspace from dev-workspace", asks to restore his skills, plugins, MCPs or global rules on a laptop, or asks to configure the skill_security MCP, even if he doesn't name this skill.
---

# Workspace setup

Set up a device from `bryanhon98/dev-workspace` (local checkout path: see "Local research checkout" in the global rules). The person chooses what gets installed; a setup request alone is not a choice to install everything.

## "Setup my Claude/Codex using this repo"

1. Read the current `inventory.json` (or `python scripts/setup.py --host claude|codex`, which filters for you). Show the saved skills, plugins and MCPs for this host only: an entry with a `hosts` list is for those hosts alone. Claude Code mods (`hosts: ["claude"]`, in `plugins/`) are never listed, offered or installed on Codex. On Codex, the skill install approval is Codex's own six-field native prompt, with the full review formatted as Markdown in chat, not a Claude mod card. For each entry shown, give a short purpose, source, readiness and any authentication or manual-setup steps. Separate "listed" from "reviewed, restorable copy". Say when a category is empty.
2. Ask which skills he wants: specific names, all eligible skills, or none. Wait for the answer. Choices he stated earlier remain valid.
3. Explain that the repo's setup rules will be restored into the device's global instructions (`python scripts/setup.py --host claude|codex --install-rules`).
4. List this host's plugins and MCPs with installation links and login/setup steps. Third-party plugins and MCPs stay manual: give him the steps, never install or authenticate them, even when he selects all skills, and verify his finished installs before logging them. His own Claude Code mods (README "My Claude Code mods") Claude installs itself during Claude setup: run `claude plugin marketplace add bryanhon98/dev-workspace` (skip if already added), then `claude plugin install skill-approval-card@dev-workspace` (always: it is half of his install approval layout, see "Approval layout" in `docs/NATIVE-APPROVAL.md`), then `claude plugin install session-bar@dev-workspace` (default: his one bar with goal and usage), then `claude plugin install <name>@dev-workspace` for each other mod he chooses. Run each install as its own command. Confirm with `claude plugin list`, then ask him to restart once. Later updates of `<name>@dev-workspace` Claude may also run.
5. Install chosen skills in user-global scope unless he asks for project-only scope (Claude Code: `~/.claude/skills/<name>/`; Codex: `~/.agents/skills/<name>/`). Check the client's supported paths and reconcile duplicate or locally modified copies. List each skill's dependencies or credentials. Installation goes through the `skill-install-review` skill.
6. If the chat cannot reach the intended laptop, say so. Do not substitute a cloud installation.
7. Verify the target host's real installation flow. On Claude Code, the prompt must show exactly Target, Host, Name, Source, Review ID and Action (no Summary), with the card below it. On Codex, format the full review as a Markdown card in chat (not an image), then call install_reviewed with target, host, name, source, review_id and action; omit summary. The host controls field display order; do not promise a custom order or an embedded Claude card. Verify a real denial leaves the skill unchanged and a later approved installation matches the reviewed files. Report saved settings, observed prompts and installation outcomes separately.

For a full Codex update, follow `docs/CODEX-FLOW.md`: audit rules, hook registration and its referenced script, scanner, MCP settings and live tools, installed skills, scheduled checks and native session status. Preserve local customizations and unrelated settings. Compare installed skills against the repo and upstream sources; do not treat an up-to-date checkout or matching rules alone as a completed device update. Refresh the managed rules with `--install-rules`, prepare or migrate the hook with `--setup-workspace`, and use the gated flow for selected skill updates. Reuse the user's update scope instead of repeating the selection question. Keep Claude's installed setup, behavior and schedules untouched.

## "Setup tool-advisor"

Install and verify only the three core skills: tool-advisor, grilling and find-skills (`inventory.json` → `advisor.required_skills`). Other skills are optional candidates and never part of the default install.

1. `python scripts/setup.py --host claude|codex --plan-advisor` lists gaps without writing.
2. `--setup-workspace` verifies the SkillSpector scanner, smoke-tests it and registers the PreToolUse hook. It does not activate skills.
3. Bryan reviews and approves the hook in the host UI, restarts, and tests a real blocked command himself. Never answer that prompt or claim the test for him.
4. Only then: `--finish-workspace --acknowledge-live-hook-test` scans and installs the core three and the global rules. `--install-advisor` installs the core three through the scanner on its own. `--check-advisor` verifies.
5. Verify live host behavior separately from repo configuration.

## Configure the skill_security MCP

When he asks to set up or update this workspace, configure the repo's local `skill_security` MCP on that host as part of the request. Do not ask him to run the registration or edit config by hand. This is a narrow exception to the manual plugin/MCP rule. Follow `docs/NATIVE-APPROVAL.md`:

- Inspect the existing registration; reuse a correct one; otherwise register or repair it with the actual checkout and Python executable.
- Back up config locally and merge only the required settings. Preserve unrelated values, comments, credentials and other servers. Never publish raw config.
- Codex: `approval_policy="on-request"`, `approvals_reviewer="user"`, `tool_timeout_sec=300`; `review_skill`/`install_safe` approval_mode `"approve"`, `install_reviewed` approval_mode `"prompt"`. Explain that the approval policy is global and can add other prompts. Never weaken stricter per-tool prompts or organization settings.
- Validate config and registration. Report changed versus already-correct settings, and saved config versus live enforcement. Restart/reconnect as needed; he personally approves the hook and tests a live denial.
- If native permission is unavailable, report that before promising installation. A human-operated terminal fallback is only for when he explicitly chooses it.

After any verified change, record it with the `workspace-sync` skill.
