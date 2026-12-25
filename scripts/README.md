# Scripts

Run them from the repository folder, for example `python scripts/knowledge.py --help`. No script activates a skill without the security scan.

## Run these yourself

| Script | What it does |
|---|---|
| [knowledge.py](knowledge.py) | Searches everything saved here: tools, reels, GitHub projects and decisions. See the [search commands](../knowledge/README.md#search-commands). |
| [check_skill_updates.py](check_skill_updates.py) | Lists installed skills with a newer version. Installs nothing. |
| [setup.py](setup.py) | Sets up, restores or checks a device. See [docs/SETUP.md](../docs/SETUP.md). |
| [advisor.py](advisor.py) | Shows and updates the progress record of a Tool Advisor project |
| [search_eval.py](search_eval.py) | Measures how well the library search finds things, with fixed test questions |
| [windows/run-watch.ps1](windows/run-watch.ps1) | Starts the `watch` video skill for Codex on Windows |

## Install check

Claude Code and Codex call these. They are gate files: an agent must not change them without Bryan. See [docs/SECURITY-HOOKS.md](../docs/SECURITY-HOOKS.md).

| Script | What it does |
|---|---|
| [skill_security_hook.py](skill_security_hook.py) | Blocks direct skill and plugin installs |
| [native_approval_mcp.py](native_approval_mcp.py) | The `skill_security` server: shows the review and asks for Allow or Deny |
| [secure_operations.py](secure_operations.py) | Runs the SkillSpector scan and installs exactly the files that were scanned |

## Codex only

These keep private project notes on the device. See [docs/PROJECT-HISTORY.md](../docs/PROJECT-HISTORY.md) and [docs/CODEX-FLOW.md](../docs/CODEX-FLOW.md).

| Script | What it does |
|---|---|
| [project_note.py](project_note.py) | Saves and reads a project's private notes and history |
| [continuity.py](continuity.py) | Runs from four Codex hooks, so that notes are saved and found again |
| [configure_continuity.py](configure_continuity.py) | Adds or removes those hooks |
| [checkpoint_guard.py](checkpoint_guard.py) | Keeps small private receipts for those hooks |
| [note_index.py](note_index.py) | Word filters that speed up a search in the notes |
| [focus.py](focus.py) | Shortens a long log or diff |
| [render_codex_review.py](render_codex_review.py) | Shows a security review as a card. It cannot approve or install. |

## Used by the other scripts

| Script | What it does |
|---|---|
| [host_profiles.py](host_profiles.py) | The differences between Claude Code and Codex: folders, file names and wording |
| [install_advisor.py](install_advisor.py) | Installs the three core Tool Advisor skills through the scan |
