# Global rules: before and after (applied 2026-12-06)

Scope agreed so far:
- Remove Claude-Mem from the global rules.
- Remove migration history.
- Codex follows the Claude rules. The only differences left are the host name,
  the skills folder and the skill-creator syntax.

Applied as listed, plus: the "explain unfamiliar terms" bullet is kept on both hosts.

## File layout

| | Before | After |
|---|---|---|
| Rule sources | `global/CLAUDE.md` (2609 words) and `global/AGENTS.md` (2810 words), two near-copies kept in step by hand | One shared `global/RULES.md` with three placeholders: `{host}`, `{skills_dir}`, `{creator}` |
| How a host gets its rules | `setup.py saved_rules()` reads its own file | `saved_rules()` reads `RULES.md`, fills the placeholders from `host_profiles.py`, then adds the checkout section as today |
| Installed files | `~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md` | Same files, same managed block markers. Existing devices update in place |
| Size per host | about 2,600 / 2,800 words | about 2,450 words each |

Placeholder values:

| Placeholder | Claude | Codex |
|---|---|---|
| `{host}` | Claude Code | Codex |
| `{skills_dir}` | `~/.claude/skills/<name>/` | `~/.agents/skills/<name>/` |
| `{creator}` | `/skill-creator` | `$skill-creator` |

## Text changes

### 1. Claude-Mem (both hosts)

**Before** (Recommend tools section):
> Treat Claude-Mem as **optional and opt-in for a scoped non-sensitive pilot** after privacy, compatibility, telemetry, provider-cost and retention review; never enable global/session capture merely because memory could help. Full routing rules are in knowledge/BUILD-FLOW.md.

**After:**
> Full routing rules are in knowledge/BUILD-FLOW.md.

### 2. Migration history (both hosts)

**Before** ("Setup tool-advisor" paragraph):
> The former 14 mandatory auxiliary skills are **optional discoverable candidates**, never automatically included in the default install or preferred to more suitable alternatives. … --install-advisor installs the core three through the scanner independently; --install-advisor-core remains its legacy alias. On a device with an older managed 17-skill receipt, **do not silently delete or abandon optional files**: preserve local modifications and use the explicit --retire-optional-advisor-skills archival command when I choose to retire them.

**After:**
> Other skills are optional candidates, never part of the default install. … --install-advisor installs the core three through the scanner independently.

The installer still refuses to touch old optional skills and names the archive
command itself (`scripts/install_advisor.py:172`), so that safety stays in code.
The legacy flags stay in `setup.py`; only the rule text goes.

### 3. Codex-only extras removed (Codex only)

| Before (only in AGENTS.md) | After |
|---|---|
| "Explain unfamiliar technical terms… concrete example… do not claim formal ASD-STE100 compliance" | Removed. Same as Claude |
| "When proposing an agent/skill/tool combination, show a reviewable table…" | Removed. `knowledge/BUILD-FLOW.md` already defines the proposal format |
| "For task routing and coordination, read knowledge/BUILD-FLOW.md…" (always on) | Replaced by Claude's "Tool Advisor is on demand in {host}: enter its workflow only when I run /tool-advisor or ask for it…" |
| Section "Finish staged scanning before the installation decision" (15 lines) | Removed. It repeats the SkillSpector gate section. `docs/SECURITY-HOOKS.md` keeps its copy |
| "Codex may display technical arguments beyond our control" | "The host may display…", same as Claude |

Note: on Codex, `/tool-advisor` is typed as `$tool-advisor`. The after text says
"when I run {advisor} or ask for it", with `{advisor}` = `/tool-advisor` or `$tool-advisor`.

### 4. Stale lines I recommend fixing (both hosts; your yes needed)

| Before | After | Why |
|---|---|---|
| "Run `claude session reload` or start a new session to load changed global instructions." | "Start a new session to load changed global instructions." | `claude session reload` does not exist in the installed CLI |
| "…then one concise native installation prompt with Allow once / Deny." | "…then one native installation prompt (Claude: Allow all / Deny; Codex: its approval prompt)." | Matches what the card and Codex show now |
| "The current tool still requires its full exact summary argument; do not shorten it until the display/evidence separation is implemented and verified." | "Pass the exact summary from review_skill unchanged." | Same meaning, as a rule instead of a status note |

## Code and test changes that go with it

| File | Change |
|---|---|
| `scripts/host_profiles.py` | `RULES_SOURCE` → `global/RULES.md` for both hosts; add placeholder values; update the wording strings that name the file |
| `scripts/setup.py` | `saved_rules()` fills placeholders and fails if one is left unfilled |
| `tests/test_setup.py` | Superpowers check reads `global/RULES.md`; new test: Claude and Codex output differ only in the placeholder values |
| `README.md:212`, repo `AGENTS.md:3` | Link to `global/RULES.md` |
| `global/CLAUDE.md`, `global/AGENTS.md` | Deleted (replaced by `RULES.md`) |
| `knowledge/decisions/` | One decision record for this change |

Then: run the full test suite, run `--install-rules` and `--check` for both
hosts, commit, and ask before pushing.

## Not in this change

The bigger shrink from the classification table (moving procedures such as the
setup steps, record formats and creator workflow into docs) is left out. The
rules stay at about 2,450 words. That can be a later step if you want it.
