# dev-workspace

Bryan's portable Claude Code and Codex setup: his rules, skills and mods, a security check for every skill install, and a searchable library of tools. The **Tool Advisor** skill uses that library to pick the right skills for a task.

## Where things are

| Folder or file | What it holds |
|---|---|
| [`skills/`](skills/README.md) | Bryan's own skills in `custom/`, downloaded ones in `external/` |
| [`plugins/`](plugins) | Bryan's own Claude Code mods; `.claude-plugin/` is their marketplace listing |
| [`apps/`](apps/openultron/README.md) | The setup to use for an app Bryan changed himself: steps, settings and the changes. Now: OpenUltron |
| [`global/`](global) | His rules for every project: [RULES.md](global/RULES.md) for both hosts, [CODEX.md](global/CODEX.md) for Codex |
| [`knowledge/`](knowledge/README.md) | How Tool Advisor works, the reel library and past decisions |
| [`github-repos/`](github-repos/README.md) | GitHub projects saved, reviewed or turned down, sorted by job |
| [`docs/`](docs/README.md) | Guides for setup, security, records and Codex |
| [`inventory.json`](inventory.json) | Every skill, plugin, MCP server and tool: source, version and review result ([how to read it](docs/INVENTORY.md)) |
| [`installations/`](installations) | What was installed on each device, and when |
| [`scripts/`](scripts/README.md) | Setup, the install check, library search and update checks |
| [`tests/`](tests) | Automatic checks for the scripts and for this layout |
| [`AGENTS.md`](AGENTS.md) | Instructions for an AI agent working in this repository |

## Set up a device

You need Git, Python 3.11 or newer, uv, Node.js and Claude Code or Codex. The Windows commands are in [Programs to have first](docs/SETUP.md#programs-to-have-first).

```sh
git clone https://github.com/bryanhon98/dev-workspace.git
```

Open the folder in Claude Code or Codex and say:

> Setup my Claude using this repo

or

> Setup my Codex using this repo

The `workspace-setup` skill lists your usual skills, plugins and MCP servers first, then the other saved ones, and asks which ones you want. Say **"my usual setup"** to get what your current PC uses, including the settings in [My usual setup](docs/SETUP.md#my-usual-setup). It then restores the rules, sets up the local `skill_security` MCP server, and installs your chosen skills through the security check. Other people's plugins and MCP servers stay manual: you get the links and steps. Verified installs are logged with the `workspace-sync` skill.

Keep the folder: Tool Advisor reads its library from here. Update it with `git pull --ff-only`. Manual steps, partial restores and Codex extras are in [docs/SETUP.md](docs/SETUP.md).

### My Claude Code mods

Small additions to Claude Code, saved in `plugins/`:

| Mod | What it does |
|---|---|
| [`skill-approval-card`](plugins/skill-approval-card) | Shows a skill's security review as a card before you choose Allow or Deny. Always install it: it is half of the install approval layout (see "Approval layout" in [docs/NATIVE-APPROVAL.md](docs/NATIVE-APPROVAL.md)). |
| [`session-bar`](plugins/session-bar) | Shows your goal, progress, context use and usage limits above the message box |
| [`explain-commands`](plugins/explain-commands) | Adds a plain-English line to every permission prompt |
| [`help-me-decide`](plugins/help-me-decide) | Shows one card per option when Claude asks you to choose |
| [`stop-looping`](plugins/stop-looping) | Stops Claude from trying the same failing step a third time |
| [`remember-this`](plugins/remember-this) | Saves your corrections and preferences after you press Save |

Install them one command at a time, then restart Claude:

```sh
claude plugin marketplace add bryanhon98/dev-workspace
claude plugin install skill-approval-card@dev-workspace
claude plugin install session-bar@dev-workspace
```

Update with `claude plugin marketplace update dev-workspace`, then `claude plugin update <name>@dev-workspace`.

## Everyday use

**Start a project with Tool Advisor.** Type `/tool-advisor` in Claude Code or `$tool-advisor` in Codex, and describe the result you want. It interviews you, finds suitable skills, shows you the combination, and starts after you confirm. It never starts by itself. Its rules are in [knowledge/BUILD-FLOW.md](knowledge/BUILD-FLOW.md).

**Use the scripts directly:**

```sh
python scripts/knowledge.py search "design audit" "accessibility"   # search everything saved here
python scripts/check_skill_updates.py --host claude                 # skills with a newer version; installs nothing
python scripts/setup.py --host claude --check-advisor               # are the core skills installed correctly?
python scripts/advisor.py --project /path/to/project status         # progress of a Tool Advisor project
```

Use `--host codex` for Codex. More search commands are in [knowledge/README.md](knowledge/README.md).

## Security

- Every skill is scanned with [NVIDIA SkillSpector](https://github.com/NVIDIA/SkillSpector) before it becomes active, and the installed files must match the scanned ones exactly.
- Only a complete LOW/SAFE scan installs without asking. Everything else needs Bryan's Allow or Deny in the host's own prompt.
- A hook blocks agents from installing skills or plugins directly. It does not cover commands typed in a normal terminal.

Details: [docs/INSTALLATION-REVIEW.md](docs/INSTALLATION-REVIEW.md) and [docs/SECURITY-HOOKS.md](docs/SECURITY-HOOKS.md).

## Changing this repository

```sh
python -m unittest discover -s tests
git diff --check
```

The tests also fail on broken links, documents nobody links to, files saved twice, skills in the wrong folder, and skills, scripts or mods missing from their page. The `workspace-sync` skill publishes changes. Passwords, tokens, raw settings, chats and private project data are never published.

This is a personal repository without an overall license. Skills under `skills/external/` keep their own licenses.
