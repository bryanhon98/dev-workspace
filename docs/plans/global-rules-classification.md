# Global rules: rule-by-rule classification (draft for review)

Status: **reference**. The agreed subset was applied on 2026-12-06 (see
[global-rules-before-after.md](global-rules-before-after.md)). Rows that move
procedures into docs are not applied.

Sources: `global/CLAUDE.md` (2609 words) and `global/AGENTS.md` (2810 words),
read 2026-12-06. About 90% of the text is the same in both files.

## Labels

| Label | Meaning | Where it goes |
|---|---|---|
| **P** Principle | Applies to every chat, every task | stays in the core rules |
| **T** Trigger + pointer | Only matters on a trigger phrase | one line in core: "On X, read doc Y" |
| **D** Procedure | Step-by-step how-to | moves to a repo doc |
| **E** Enforced in code | A script/hook already does it | one short line in core, or nothing |
| **S** Stale | Wrong, out of date or a migration note | delete, or move to a history doc |

Destinations: **core** (both hosts), **claude** / **codex** (host-only part),
a **doc** path, or **delete**.

## 1. Header and communication defaults

| # | Rule (short) | Label | Destination | Notes |
|---|---|---|---|---|
| 1.1 | Backup repo link, rules are portable across devices | P | core | Keep, one sentence |
| 1.2 | Start every reply with "Bryan,"; stop after a summary; never in code, commits, outputs | P | core | Keep as is |
| 1.3 | Direct, objective, independent; correct weak assumptions; no flattery | P | core | Keep |
| 1.4 | Separate verified facts from guesses; never invent sources, tools, code paths | P | core | Keep |
| 1.5 | Find the cause before the fix; main answer first; ask only what matters | P | core | Keep |
| 1.6 | ASD-STE100-inspired clarity: short sentences, active voice, full flow | P | core | Keep |
| 1.7 | Explain unfamiliar terms; small example; no formal STE100 claim (**Codex only**) | P | core | Proposal: give it to Claude too. Merge with 1.6 |
| 1.8 | Combination proposals as a table: role, task, skills, tools, deliverable… (**Codex only**) | D | `knowledge/BUILD-FLOW.md` | BUILD-FLOW already owns the proposal contract. Core keeps nothing, or one pointer |
| 1.9 | "These are defaults, not extra workflow stages" | P | core | Keep, one sentence |

## 2. Recommend tools and improve the setup

| # | Rule (short) | Label | Destination | Notes |
|---|---|---|---|---|
| 2.1 | Repo is the tool/skill knowledge base; follow `knowledge/ADVISOR.md` for discovery | T | core | "On discovery or comparison, read ADVISOR.md" |
| 2.2 | When I mention a GitHub skill/tool, save a catalog-only entry in `github-repos/` | T | core (trigger) + `knowledge/ADVISOR.md` (fields) | Keep the "catalog only, never install" limit in core |
| 2.3 | Tool Advisor on demand (**Claude**) / always read BUILD-FLOW for routing (**Codex**) | T | claude / codex | Real host difference. Keep in host files. Ask: should Codex also be on demand? |
| 2.4 | Frontend: Playwright first, Chrome DevTools only for Chrome-specific diagnosis | T | core (2 lines) | Detail already in BUILD-FLOW |
| 2.5 | Checkpoint before compaction on long tasks | P | core | Keep, one line |
| 2.6 | Claude-Mem only as an opt-in scoped pilot | P? | core | **Check:** the claude-mem plugin is active in this Claude session. Either the rule or the setup is out of date. Your call |
| 2.7 | Inspect the device's real SKILL.md files and current upstream before claiming fit | P | core | Keep, shorter |
| 2.8 | Smallest combination; keep working skills; never remove automatically; record decisions | P + D | core (principle) + ADVISOR.md (recording format) | |

## 3. Setup starts with my choices

| # | Rule (short) | Label | Destination | Notes |
|---|---|---|---|---|
| 3.1 | "Setup my Claude using this repo": list catalog, ask which skills, wait | T | core (trigger) + README.md (steps) | Keep "the request is not a choice to install everything" in core |
| 3.2 | "Setup tool-advisor": only 3 core skills | T + E | core (one line) | `advisor-baseline.json` and `setup.py --plan-advisor` enforce it |
| 3.3 | The 14 former auxiliary skills are optional; 17-skill receipt; `--retire-optional-advisor-skills`; `--install-advisor-core` legacy alias | S | `docs/SECURITY-HOOKS.md` or a migration note | Migration history. Not needed in every chat |
| 3.4 | `--setup-workspace` / `--finish-workspace --acknowledge-live-hook-test` order | D + E | README.md | Already in README and setup.py. Core keeps: "never pass the acknowledge flag for me" |
| 3.5 | Plugins and MCPs: list links, never install or authenticate them for me | P | core | Keep |
| 3.6 | Install skills user-global by default; list dependencies | P | core | Keep, one line |
| 3.7 | skill_security MCP auto-config on setup, with full Codex TOML values | T + D | core (trigger + exception) + `docs/NATIVE-APPROVAL.md` (values) | NATIVE-APPROVAL already has the exact TOML. Duplicate text today |
| 3.8 | Never answer prompts, never attest a user test, never claim policy changed from a file edit | P | core | Keep. This is a safety line |

## 4. SkillSpector security gate

| # | Rule (short) | Label | Destination | Notes |
|---|---|---|---|---|
| 4.1 | Use NVIDIA SkillSpector only | P | core | Keep |
| 4.2 | Setup order: scanner, hook, user approves hook, live denial test, then finish | D | README.md / SECURITY-HOOKS.md | Duplicate of 3.4 |
| 4.3 | Scanner = `secure_operations.py`; hook blocks installs and writes to active folders | E | core (one line) | The hook enforces it |
| 4.4 | Install command: `secure_operations.py install --host … --name … --source …` | D | SECURITY-HOOKS.md | |
| 4.5 | Never run source-provided installer scripts to stage a skill | P | core | Keep |
| 4.6 | Finish all scans before the decision; show the review per INSTALLATION-REVIEW.md ("What I found", "Approving this means", Allow once / Deny) | S + D | INSTALLATION-REVIEW.md | **Stale:** `review_skill` now returns the plain table; Claude shows it on the card and asks "Allow all / Deny". Core keeps: "show the full review before asking" |
| 4.7 | LOW auto-install only if report valid, 100% coverage, no gaps, every finding LOW | E | core (one line) | `install_safe` enforces it in `native_approval_mcp.py` |
| 4.8 | HIGH/CRITICAL/incomplete need explicit human review; never suppress findings | P | core | Keep |
| 4.9 | Changed bytes, unsafe paths, missing scanner are technical failures; finish other scans | E | delete from core | Code enforces it; detail in INSTALLATION-REVIEW.md |
| 4.10 | MCP tools: review_skill → install_safe / install_reviewed with exact review_id and summary | D + E | NATIVE-APPROVAL.md | |
| 4.11 | "The current tool still requires its full exact summary; do not shorten it until…" | S | delete | Implementation note, not a rule |
| 4.12 | Never call `native_approval_mcp.py` from a shell; never spoof approval | P + E | core | Keep. Hook also blocks it |
| 4.13 | Host cannot enforce prompts → leave inactive; terminal fallback only if I choose it | P | core | Keep, one line |
| 4.14 | A cloned repo is not reviewed; hooks can be bypassed by manual terminal use | P | core | Keep, one line |
| 4.15 | "Finish staged scanning before the installation decision" section (**Codex only**) | D | delete from codex | Duplicate of 4.6 and 4.9. Already in INSTALLATION-REVIEW.md |

## 5. Creating or improving my skills

| # | Rule (short) | Label | Destination | Notes |
|---|---|---|---|---|
| 5.1 | Use `/skill-creator` (Claude) or `$skill-creator` (Codex) | T | claude / codex | Host difference |
| 5.2 | Anthropic's official skill-creator is deferred; don't install unless I ask | P | claude | Your preference. Keep |
| 5.3 | Creator steps: job, triggers, draft, test prompts, retest, scan | D | new `docs/SKILL-CREATION.md` | |
| 5.4 | Save source and tests; no per-skill audit JSON | P | core (one line) | |

## 6. Save verified changes to GitHub

| # | Rule (short) | Label | Destination | Notes |
|---|---|---|---|---|
| 6.1 | After setup changes, update the repo; routine sanitized publishing is authorized | P | core | Keep. Note: in practice I still ask before each push |
| 6.2 | Read remote head first, never force-push over other devices | P | core | Keep |
| 6.3 | `inventory.json` fields, `installations/<device>.jsonl` record format | D | README.md or new `docs/RECORDS.md` | |
| 6.4 | Every saved skill needs a real GitHub source link and revision | P | core | Keep, one line |
| 6.5 | Rule edits: update source file, apply managed block, don't restore rules I cleared | P + E | core | `setup.py` managed block enforces most of it |
| 6.6 | "Run `claude session reload`" | S | claude | **Wrong:** this command does not exist in the installed CLI (checked `claude --help`). Replace with "start a new session" |
| 6.7 | Never publish credentials, tokens, chat/memory databases, employer code | P | core | Keep |
| 6.8 | Manual installs and marketplace updates are not intercepted; reconcile on sync | P | core | Keep, one line |

## 7. Local research checkout

| # | Rule (short) | Label | Destination | Notes |
|---|---|---|---|---|
| 7.1 | Use the checkout path written at install; reinstall if moved | E | generated | `setup.py saved_rules()` appends it. Add: "checkout missing → install nothing, say so" |

## What depends on the current text

Checked with grep across `scripts/`, `tests/`, `README.md`, `AGENTS.md`, `docs/`:

- `scripts/host_profiles.py` `RULES_SOURCE` → `global/AGENTS.md`, `global/CLAUDE.md`
  (file names, also in the wording strings at lines 61–86).
- `scripts/setup.py` `saved_rules()` reads that file and appends section 7.
- `tests/test_setup.py:258,267` uses the heading
  `## Global SkillSpector security gate (before Tool Advisor)` as its marker.
- `tests/test_setup.py:117` checks that neither file mentions "superpowers".
- `README.md:212` and repo `AGENTS.md:3` link to `global/AGENTS.md`.
- `docs/SECURITY-HOOKS.md:202` has its own copy of the "Finish staged scanning" text.
- Older `audits/` and `knowledge/decisions/` JSON name the files only as history.
  They need no change.

## Proposed new layout

```
global/core.md     shared rules (sections 1–7 rows marked core), about 700–900 words
global/claude.md   Claude-only lines: on-demand Tool Advisor, /skill-creator, new-session reload
global/codex.md    Codex-only lines: BUILD-FLOW routing, $skill-creator, ~/.agents/skills path
```

`saved_rules(host)` joins `core.md` + the host file + the checkout section.
`RULES_SOURCE` becomes a pair per host. The installed managed block keeps the
same markers, so existing devices update in place.

Expected size: about 900–1100 words per host instead of 2600–2800.

## Decisions I need from you

1. Approve or change each **move** and **delete** row (especially 3.3, 4.6, 4.11, 4.15, 6.6).
2. Row 2.6: is Claude-Mem now in use (update the rule) or still a pilot (review the plugin)?
3. Row 1.7: give the "explain terms + example" rule to Claude too?
4. Row 2.3: keep Codex on always-on routing, or make it on demand like Claude?
