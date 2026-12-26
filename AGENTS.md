# Working in this repository

This is Bryan's setup backup and research library for both Claude Code and Codex. `global/RULES.md` holds his personal rules; they are installed globally, so follow the installed copy and edit this file only for rules about maintaining the repo itself.

## Which skill to use

Load the matching skill before acting. If it is not installed, read `skills/custom/<name>/SKILL.md` here and follow it.

| Request | Skill |
|---|---|
| "Setup my Claude/Codex using this repo", "Setup tool-advisor", configure `skill_security` | `workspace-setup` |
| Install, update, compare or create skills and plugins; review a scan | `skill-install-review` |
| Back up changes, update `inventory.json` or `installations/`, catalog a GitHub project | `workspace-sync` |

For any device setup, offer Bryan's usual setup as the first choice: `python scripts/setup.py --host claude|codex` prints it, and [My usual setup](docs/SETUP.md#my-usual-setup) has the settings, the order of steps and the parts only he can do. For Codex setup apply [local memory and project notes](docs/CODEX-FLOW.md#local-memory-and-project-notes) including the combined saver and four continuity hooks. Verify rules, settings, device-specific commands, owner trust and live behavior separately. Leave private notes on their original device. For Codex setup or an Astra Foreman install, read [the saved Foreman preferences and restore steps](docs/CODEX-FLOW.md#astra-foreman). On Codex, start Tool Advisor only for `$tool-advisor` or explicit skill menu selection. On Claude, start it when Bryan runs `/tool-advisor` or asks for it. Both use `knowledge/BUILD-FLOW.md`.

## Facts that are easy to get wrong

- **Core advisor skills** are tool-advisor, grilling and find-skills, listed in `inventory.json` → `advisor.required_skills`. `advisor.payloads` holds their exact reviewed copies plus older optional entries kept for migrating existing devices. The `skill_security` MCP reviews exactly those payloads, so core skills stay pinned; other skills use the latest upstream version through `skill-install-review` unless Bryan requests an exact restore of the saved Astra Foreman setup. The same security review applies.
- **`scripts/setup.py`** (always pass `--host claude` or `--host codex`; the default is codex):
  - no action flag: read-only listing for that host: Bryan's usual setup in full, then the other saved items by name
  - `--plan-advisor`: read-only core readiness
  - `--setup-workspace`: install SkillSpector and register the hook; activates nothing
  - `--finish-workspace --acknowledge-live-hook-test`: only after Bryan approved the hook in the host UI, restarted and saw a live blocked command himself; scans and installs the core skills and global rules
  - `--install-advisor`: core skills only; `--check-advisor`: verify core files, receipt and rules
  - `--install-rules` / `--check`: restore or check `global/RULES.md` in that host's global instructions
  - `--retire-optional-advisor-skills`: archive optional skills from an old 17-skill install; never delete them silently
- **Records:** `inventory.json` `audit_status` is a review outcome (values in `docs/INVENTORY.md`); device install state lives in `installations/<device>.jsonl`. Do not record unchecked installs as installed, and record test-profile installs as tests, not as Bryan's devices.
- **Research:** before recommending anything, follow the search steps in `knowledge/ADVISOR.md`: read every part of `python scripts/knowledge.py tools` and `reels` and pick by meaning, confirm with `check-read`, run `installed`, then use short keywords with `search` (saved records) and `external` (skills.sh and GitHub). Word search alone misses about half of everyday-wording requests. Treat hits as leads; verify the current upstream revision. When something from a reel is saved, reviewed or installed, set `saved` on its entry in `knowledge/reel-library/catalogue.json` and run `python scripts/knowledge.py build`. New reel imports: merge each reel into a catalogue entry or hide it in `triage.json` with a true reason. Keep original research; add new evidence as dated records in `knowledge/decisions/`.
- **Security gate:** staged-source SkillSpector scans plus the PreToolUse hook (`docs/SECURITY-HOOKS.md`). The hook targets direct skill/plugin installs and updates. It protects itself and its approval server. Other gate files remain owner-only by instruction.

## One-time owner approval for hook changes

For a change to the shared security hook only, use the skill_security MCP tool `edit_shared_hook_once`. Show the exact diff and security effects first. Use the current file SHA-256 and one unique before/after replacement. The owner must approve each call and the local diff personally. Never operate the approval UI, use persistent consent, retry a denial, or edit gate files directly. If a prompt is missing, stop. After approval, verify the file, run the hook tests, check both hosts and sync the reviewed change. All other gate files remain owner-only.

## Before committing

- Run `python -m unittest discover -s tests` and `git diff --check` after changing scripts, tests, saved payloads, documents or folders.
- `tests/test_repo_hygiene.py` keeps the layout tidy: it fails on broken links, documents nobody links to, files saved twice, skills outside `skills/external/<author or collection>/<skill>/`, catalog projects missing from `github-repos/README.md`, and skills, scripts or mods missing from `skills/README.md`, `scripts/README.md` or `README.md`. Fix the cause instead of loosening the check.
- Publish sanitized, verified changes (standing authorization). Read the remote head first, keep other devices' edits and never force-push.
