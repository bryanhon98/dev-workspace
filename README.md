# dev-workspace

Bryan's portable Claude Code and Codex setup: personal rules, skills, mods and a security-gated installer, plus a research library that the **Tool Advisor** skill searches to pick the right skills and tools for a task.

## What's inside

- **Setup backup.** Everything needed to rebuild Bryan's Claude Code or Codex setup on a new device: global rules, his own skills and mods, and a record of every third-party skill, plugin and MCP he uses.
- **Security gate.** Every skill install is scanned with [NVIDIA SkillSpector](https://github.com/NVIDIA/SkillSpector) before it becomes active. Anything not fully LOW/SAFE needs Bryan's approval in the host's own prompt.
- **Tool Advisor.** An on-demand workflow that clarifies a goal, searches installed skills, saved research and external catalogs, proposes a small combination of skills, then coordinates and verifies the work.
- **Research library.** Saved GitHub projects, reviews, decisions and 1,083 leads extracted from Instagram reels, all searchable from one command.

## Repository layout

| Path | Contents |
|---|---|
| `inventory.json` | Every component with its source, version, purpose and review outcome, plus the core advisor install data (`advisor`). See [docs/INVENTORY.md](docs/INVENTORY.md). |
| `installations/` | Per-device install history |
| `global/RULES.md` | Shared safety rules and full Claude instructions. [Codex template](global/CODEX.md) adds [private project notes and usage controls](docs/CODEX-FLOW.md#local-memory-and-project-notes) |
| `AGENTS.md` | Instructions for an agent working inside this repository |
| `skills/custom/` | Bryan's own skills (tool-advisor, workspace-setup, workspace-sync, skill-install-review and others) |
| `skills/external/` | Saved copies of third-party skills, pinned to a reviewed revision |
| `plugins/` + `.claude-plugin/` | Bryan's own Claude Code mods and their marketplace listing |
| `mcp/` | MCP configuration snippets |
| `github-repos/` | Catalog of GitHub projects saved, reviewed or rejected, with dated research notes |
| `knowledge/` | Tool Advisor rules (`ADVISOR.md`, `BUILD-FLOW.md`, `ROUTING.md`), the reel library and decision records |
| `scripts/` | Setup, install gate, knowledge search and update checks |
| `tests/` | Automatic checks for the scripts and repository hygiene |
| `docs/` | Detailed security, approval and workflow references |

## Getting started

### Prerequisites

- [Claude Code](https://claude.com/claude-code) and/or Codex
- Python 3.9+ (`python` on Windows, `python3` on macOS/Linux)
- Git

### 1. Get the repository

```sh
git clone https://github.com/bryanhon98/dev-workspace.git
cd dev-workspace
```

Keep the checkout: Tool Advisor reads its research library from here. Update later with `git pull --ff-only`.

### 2. Set up a device

Open the folder in Claude Code or Codex on the device you want to configure and say:

> Setup my Claude using this repo

or

> Setup my Codex using this repo

The `workspace-setup` skill lists the saved skills, plugins and MCPs for that host, asks which ones you want, restores the global rules, configures the local `skill_security` MCP, and installs your chosen skills through the security gate. Third-party plugins and MCPs stay manual: you get the links and steps. Verified changes are logged with the `workspace-sync` skill.

The Codex setup includes [private project memory](docs/CODEX-FLOW.md#local-memory-and-project-notes). Use Python 3.11+ for this part. The checkout supplies the combined saver, local verification, retry checks and recovery hooks. Each device needs local paths and your personal hook review. Git carries the setup only. Your private notes and previous chats stay on the original device.

To restore just this part on another computer, open this checkout in Codex and say

> Restore only my Codex project memory from this repo. Follow the local memory section in docs/CODEX-FLOW.md, check the combined saver and all four hooks, and tell me what still needs my review.

To reproduce Bryan's Codex settings, ask "Set up Codex from this repo with my saved Astra Foreman preferences, including Tool Advisor in manual mode." See [Astra Foreman](docs/CODEX-FLOW.md#astra-foreman) for the model, delegation rules and per-device review.

### 3. Install the core advisor skills

To install only the three core skills (tool-advisor, grilling, find-skills), say **"Setup tool-advisor"**, or run the steps yourself. Use `--host claude` or `--host codex`:

```sh
python scripts/setup.py --host claude --plan-advisor        # read-only: show what would be installed
python scripts/setup.py --host claude --setup-workspace     # install SkillSpector and register the security hook
```

Then approve the `skill_security_hook.py` hook in the host's own UI, restart the host, and check that a harmless probe such as `Get-Location # npx skills add fake-example` (Windows) or `pwd # npx skills add fake-example` (macOS) is **blocked before it runs**. Only after you have seen that block yourself:

```sh
python scripts/setup.py --host claude --finish-workspace --acknowledge-live-hook-test
python scripts/setup.py --host claude --check-advisor       # verify core files, receipt and rules
```

`--acknowledge-live-hook-test` is your own statement that you saw the block; the script cannot check it. See [docs/SECURITY-HOOKS.md](docs/SECURITY-HOOKS.md) for host-specific details.

**Devices with the old 17-skill install:** archive the optional skills first with `python scripts/setup.py --host claude|codex --retire-optional-advisor-skills`, then run the steps above. Nothing is deleted; archived copies stay in the local advisor state folder.

### My Claude Code mods

`plugins/` holds Bryan's own Claude Code mods, published through this repo's marketplace (`.claude-plugin/marketplace.json`): `skill-approval-card`, `session-bar`, `explain-commands`, `help-me-decide`, `stop-looping` and `remember-this`. During Claude setup they are installed one command at a time:

```sh
claude plugin marketplace add bryanhon98/dev-workspace
claude plugin install skill-approval-card@dev-workspace
claude plugin install session-bar@dev-workspace
```

`skill-approval-card` is half of the install approval layout (see "Approval layout" in [docs/NATIVE-APPROVAL.md](docs/NATIVE-APPROVAL.md)); `session-bar` shows the session goal, progress, context use and usage limits. Add other mods with `claude plugin install <name>@dev-workspace`, then restart Claude. Updates: `claude plugin marketplace update dev-workspace` and `claude plugin update <name>@dev-workspace`.

## Usage

### Start a project with Tool Advisor

In Claude Code, run `/tool-advisor` (it never starts by itself). In Codex, say:

> Use tool-advisor. I want to [describe the outcome]. Clarify the scope and show me the suitable skill combination before starting.

Tool Advisor starts only when you run `/tool-advisor` (`$tool-advisor` in Codex) or ask for it. Once started, it always runs the full seven-stage process, whatever the task size: interview, job map, local and external skill discovery, a confirmed skill combination, coordinated work and verification. The policy lives in [knowledge/BUILD-FLOW.md](knowledge/BUILD-FLOW.md); discovery rules are in [knowledge/ADVISOR.md](knowledge/ADVISOR.md). To check a saved project's status:

```sh
python scripts/advisor.py --project /path/to/project status
```

### Search the research library

```sh
python scripts/knowledge.py tools                           # every saved tool, one line each (then --part 2)
python scripts/knowledge.py reels                           # every idea seen only in reels (then --part 2, or --group NAME)
python scripts/knowledge.py check-read CODE CODE            # confirm that every part of both lists was printed in full
python scripts/knowledge.py installed                       # skills and plugins on this device, and which are not saved
python scripts/knowledge.py search "design audit" "accessibility"   # saved records, short form (--full for one query)
python scripts/knowledge.py external "image to 3d" "3d model"       # skills.sh and GitHub, keywords only
python scripts/knowledge.py import-batch "reels-*.json" --name meta-batch   # add a Meta reel-batch-v1 export
python scripts/knowledge.py show reel-catalogue:insomnia    # one reel entry with all its sources
python scripts/knowledge.py verify                          # check the reel archive and generated views
python scripts/knowledge.py build                           # regenerate views after editing catalogue.json or triage.json
```

Start with the [reel catalogue](knowledge/reel-library/CATALOGUE.md): one entry per tool or lesson, merged from every reel about it. Its source is `catalogue.json`. Reels and words with nothing useful are hidden in [triage.json](knowledge/reel-library/triage.json), each with a reason; delete an entry there to bring it back. The saved imports are never changed. Because this repository is public, an import publishes only each reel's summary and tool notes; full captions and save dates stay on the importing device in `knowledge/reel-library/.local/`.

After importing new reels, add each one to a catalogue entry (new or existing) or hide it with a reason. `verify` lists what is left as `uncatalogued_reels`, and the tests fail until that list is empty.

### Check for skill updates

```sh
python scripts/check_skill_updates.py --host claude
```

Lists installed skills with a newer version at their source. On Claude it also lists plugins that `inventory.json` does not describe correctly, so a missing or wrong plugin record shows up in the report. It does not check MCP servers. Use `--host codex` for Codex. It installs nothing; updates go through the normal review. Claude and Codex have separate report-only weekly schedules; verify the target device's schedule. See [docs/CODEX-FLOW.md](docs/CODEX-FLOW.md) for Codex's Markdown review and six-field native prompt.

### Other commands

```sh
python scripts/setup.py --host claude                 # read-only: list saved components for this host
python scripts/setup.py --host claude --install-rules # restore global/RULES.md into the host's global instructions
python scripts/setup.py --host claude --check         # check those instructions without writing
```

## Security

- Skills are scanned from a staged copy before activation; installed files must match the scanned bytes exactly.
- Only a complete, fully covered LOW/SAFE scan installs without asking. Everything else goes to Bryan's Allow/Deny prompt in the host.
- The PreToolUse hook blocks direct skill/plugin manager installs and writes into active skill folders from agent shells. It is not an OS-wide boundary: manual terminals and plugin managers outside the agent are not covered.

Details: [docs/INSTALLATION-REVIEW.md](docs/INSTALLATION-REVIEW.md), [docs/NATIVE-APPROVAL.md](docs/NATIVE-APPROVAL.md), [docs/SECURITY-HOOKS.md](docs/SECURITY-HOOKS.md), and [docs/CODEX-FLOW.md](docs/CODEX-FLOW.md) for Codex.

## Development

Run the checks before committing changes to scripts or saved payloads:

```sh
python -m unittest discover -s tests
git diff --check
```

Saved changes are published to this repository by the `workspace-sync` skill. Credentials, tokens, raw configuration, chat or memory databases and private project data are never published.

## License

Personal repository with no overall license. Third-party skills under `skills/external/` keep their original licenses in their own folders.
