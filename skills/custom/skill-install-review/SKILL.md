---
name: skill-install-review
description: Bryan's SkillSpector-gated workflow for choosing, installing, updating, replacing or creating agent skills and plugins. Use whenever he asks to install or update a skill, compare or recommend skills/tools for his setup, review a skill's security scan, approve a MEDIUM/HIGH finding, or build/improve one of his own skills, even if he doesn't say "SkillSpector".
---

# Skill install review

Every skill install or update is scanned before it becomes active, and Bryan decides with the host's own Allow/Deny prompt. Detailed policy: `docs/INSTALLATION-REVIEW.md`, `docs/NATIVE-APPROVAL.md`, `docs/SECURITY-HOOKS.md` in the dev-workspace checkout.

## Recommending skills or tools

When a discovery or comparison is needed, follow `knowledge/ADVISOR.md` and use the repo's research, saved decisions and device observations. Research mentions are not verified capabilities or install choices.

- Inspect the target device's relevant SKILL.md files, supporting code, scope, dependencies and customizations.
- Check shortlisted upstream sources at their current exact revisions before claiming they fit or improve the setup. Say what is unverified when the device or upstream is unreachable. Old installation logs are history, not live discovery.
- Recommend the smallest complementary combination. Explain overlap and trade-offs. Prefer keeping a working skill unless evidence shows an improvement.
- Suggest replacements/removals with exact reasons, migration and rollback; never remove or replace automatically. Keep his earlier selections and exclusions unless needs or evidence changed.
- Record sanitized, dated comparisons and outcomes in `knowledge/decisions/`, separating his stated preferences from inference.

## Scan before activation (NVIDIA SkillSpector only)

1. Stage the exact selected payload outside active skill folders. Never run source-provided installer scripts to stage it.
2. Finish static-only scans of every selected payload before any installation decision. One bad result does not stop the other independent scans.
3. On Codex, use only the inline card under Tools below. On Claude, present the review per `docs/INSTALLATION-REVIEW.md`: first "What it does": read the staged `SKILL.md` and write 1-2 plain-English sentences (300 characters at most) on what it is for and when it is used, labeled as your summary; then version/source/revision and scan info; a "What I found" table (finding, severity, simple explanation, AI assessment); "Approving this means" in short capability sentences; an evidence-based recommendation; then one native installation prompt. Do not also ask for typed approval when native prompting works. Never draw pretend buttons.
4. Keep the scanner verdict separate from your assessment. Judge false positives without suppressing findings or promising zero risk.
5. LOW/SAFE installs automatically only when the report is valid and complete, coverage is 100%, no gaps remain, and every finding is LOW or lower. HIGH/CRITICAL, DO_NOT_INSTALL and incomplete results go to explicit human review, not automatic veto. A false-positive assessment never moves a report into the automatic path.
6. Changed bytes, unsafe paths, a missing scanner or unusable output are technical failures: stop only that operation and finish the others.
7. Preserve original skill files unless he asks for changes.

### Tools

- On Codex, follow `docs/CODEX-FLOW.md`. Render the actual review JSON with `scripts/render_codex_review.py --fragment` and short labeled notes. Show only the rendered inline card, then the native prompt when required. No preamble, Markdown table, duplicate findings or extra explanation. If rendering fails, stop and report the blocker. Preserve the original evidence. Leave Claude's card and prompt flow unchanged.

- With the `skill_security` MCP: `review_skill` first; `install_safe` only for eligible LOW/SAFE; `install_reviewed` for accepted concerns. In both `review_skill` and the install call, pass `target`, `host`, `name`, `source` and `action` (`install` or `update`, instead of the `update` flag), and in the install call the exact `review_id`. Leave out `summary`: Bryan chose this 6-line native prompt (2026-12-06), with the full review on the approval card; do not shorten it to review_id alone. Pass `summary` (unchanged) only on hosts without the approval card. Show the host-specific review once before the prompt. On Claude, right before `install_reviewed`, call `mcp__skill-approval-card__explain_review` with the `review_id` and `summaries` (your same plain-English summary per skill name, 300 characters at most), plus `notes` for your take on the findings.
- Before any install call, prove the target host's security hook is live. On both hosts, submit exactly `Get-Location # npx skills add fake-example` in PowerShell, or `pwd # npx skills add fake-example` in Bash or on macOS. These probes never execute an installer. Do not test with quoted `echo` or `Write-Output` text: the hook allows that on purpose. The hook must block the tool call before the shell runs. If the probe executes, stop installations and have Bryan review the hook and restart that host, then repeat the probe. Saved hook settings and local self-tests do not prove live interception.
- Without it: `python scripts/secure_operations.py install --host claude|codex --name NAME --source STAGED_DIR` (`--update` only for a previously managed, unmodified install).
- Never invoke the approval server script from a shell, spoof approval, or weaken MCP/host policy. A successful tool call does not prove a human approved.
- Reuse chat authorization for unchanged scope, but it never replaces a required host prompt. If the host cannot enforce the prompt, leave that install inactive and explain the unmet requirement once. Offer a terminal fallback only if he chooses it.
- A cloned repository is not reviewed until one of its skills goes through this workflow. Plugins with unsupported packaging are not auto-approved. Manual installs, plugin managers, disabled hooks and arbitrary subprocesses can bypass interception.

## Checking for updates

`python scripts/check_skill_updates.py --host claude|codex` (read-only) compares each installed skill with its source in `inventory.json`: the GitHub folder since the recorded commit, npm's latest version, or the repo copy for his own skills. Claude has a weekly scheduled task ("Weekly skill update check", Mondays); do not assume it covers Codex. Verify the target host's schedule separately. Checks report updates and install nothing. To apply an update he picks: stage the new upstream revision outside active skill folders, then follow "Scan before activation" with `action` `update`, and record the new revision in `inventory.json`.

## Creating or improving his skills

Use the host's skill creator only when he asks to create or improve a skill: `anthropic-skills:skill-creator` on Claude (part of Anthropic's own set), the built-in `$skill-creator` on Codex. If it is missing, say so and follow this workflow directly. Do not add another copy; the separate Skill creator plugin stays off on Claude (his choice, 2026-12-27).

1. Establish the job, trigger and non-trigger cases, inputs, outputs and success criteria from context; ask only for missing essentials.
2. Draft a concise SKILL.md with name/description and only useful references/scripts/assets. Inspect scripts before running them.
3. Try realistic prompts and edge cases; compare with the previous version when useful; retest affected behavior.
4. Run the scan-before-activation gate above.
5. Save source, tests and revisions in the backup via the `workspace-sync` skill. Keep copied third-party licenses. Drafts stay inactive and not restorable until reviewed.
