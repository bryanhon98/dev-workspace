# Set up or restore a device

The easy way is to open this repository in Claude Code or Codex and say "Setup my Claude using this repo" or "Setup my Codex using this repo". This page is for doing a part by hand.

Use `--host claude` or `--host codex` in every command. On macOS and Linux, type `python3` instead of `python`.

## My usual setup

`python scripts/setup.py --host claude` (or `codex`) prints this list first, under "YOUR USUAL SETUP". It comes from the `usual_setup` field in `inventory.json`. Everything else is listed by name only. Say **"my usual setup"** when the agent asks which skills you want.

The agent does most of it. These parts always need Bryan, on every device:

| Bryan's part | Why |
|---|---|
| Sign in to Claude, Codex and GitHub | Logins are never saved here |
| Approve the security hook, restart, and see it block the test command | Only the owner can confirm it |
| In Codex, review and trust each hook | Trust does not travel between devices |
| Choose Allow or Deny for each skill | Every skill is scanned again on a new device |
| Install other people's plugins and MCP servers | They stay manual. The links are in the list |

### Order of steps

Do Claude and Codex one after the other. Each one needs its own run.

1. **Bryan:** install the [programs](#programs-to-have-first), sign in, clone this repository to a folder you will keep, and open it in Claude or Codex.
2. **Bryan:** say "Setup my Claude using this repo" (or "my Codex"), then choose "my usual setup".
3. **Agent:** run `--setup-workspace` and register the `skill_security` server.
4. **Bryan:** approve the security hook, restart, and see it block the test command. Details are in [Core Tool Advisor skills](#core-tool-advisor-skills).
5. **Agent:** run `--finish-workspace --acknowledge-live-hook-test`. This installs the three core skills and the global rules.
6. **Agent:** merge the settings below, then scan each remaining skill. **Bryan:** choose Allow or Deny for each one.
7. **Claude only:** the agent installs Bryan's own mods. Bryan installs the other plugins and the MCP servers.
8. **Codex only:** the agent installs the four memory hooks. Bryan trusts them.
9. **Bryan, optional:** set up [claude-mem](#claude-mem), and copy `animation-director` over.
10. **Agent:** make the [weekly check](#update-checks), run `python scripts/setup.py --host claude --check` (or `codex`), and record the device in `installations/`.

### Programs to have first

Git, Python 3.11 or newer, [uv](https://docs.astral.sh/uv/) (it installs the security scanner) and Node.js (used by `api-anything` and claude-mem). On Windows, one command at a time:

```powershell
winget install --id Git.Git -e
winget install --id Python.Python.3.13 -e
winget install --id astral-sh.uv -e
winget install --id OpenJS.NodeJS.LTS -e
```

The `watch` skill also needs ffmpeg (`Gyan.FFmpeg`) and yt-dlp (`yt-dlp.yt-dlp`).

### Claude settings

Merge these into `~/.claude/settings.json`. Keep every other key, and never copy the whole file from another device: it can hold private keys.

```json
{
  "model": "sonnet",
  "advisorModel": "claude-opus-5-6",
  "modelSettings": { "claude-sonnet-5-5": { "autoCompactWindow": 400000 } },
  "theme": "dark",
  "agentPushNotifEnabled": true,
  "env": { "CLAUDE_CODE_SUBAGENT_MODEL": "claude-haiku-5-5" }
}
```

These were the values on 2026-12-27. If a model is no longer offered, tell Bryan before choosing another one.

### Codex settings

- Model, subagents: [Astra Foreman](CODEX-FLOW.md#astra-foreman).
- Memory switches, compaction limit and the four memory hooks: [Local memory and project notes](CODEX-FLOW.md#local-memory-and-project-notes).
- Approval prompts and the `skill_security` server: [NATIVE-APPROVAL.md](NATIVE-APPROVAL.md).
- **Ask first, on each device:** the Windows PC uses Custom permissions with `sandbox_mode = "danger-full-access"`. This lets Codex change any file without a sandbox. Bryan chose to keep it there. Never set it without asking.
- Turned off on the Windows PC: the plugins `vercel`, `figma`, `canva` and `designly`, and the skills `humanizer` and `animation-performance`.

### Two plugin sources with the same name

`cache-tax` comes from `karanb192/claude-code-mods`. `blast-radius` and `review-watch` come from `hamzafer/claude-code-mods`. Both sources now call themselves `claude-code-mods`, so Claude refuses the second one on a new device. These steps give you all three (tested in an empty Claude profile on 2026-12-27):

1. Add the first source as usual: `claude plugin marketplace add karanb192/claude-code-mods`.
2. Download only the two plugins from the second source, to a folder you will keep:

   ```sh
   git clone --depth 1 --filter=blob:none --sparse https://github.com/hamzafer/claude-code-mods hamzafer-mods
   git -C hamzafer-mods sparse-checkout set .claude-plugin mods/blast-radius mods/review-watch
   ```

3. In that folder, open `.claude-plugin/marketplace.json` and change the top `"name"` to `"hamzafer-mods"`.
4. Add the folder: `claude plugin marketplace add <full path to hamzafer-mods>`. The plugins are then `blast-radius@hamzafer-mods` and `review-watch@hamzafer-mods`.

For another plugin from the second source, such as `mission-control`, add `mods/<name>` to the last command in step 2.

`mod-finder` left the usual setup on 27 December 2026. If you want it again, note that it is in a 300 MB repository. Download only the part it needs. This took about two and a half minutes:

```sh
claude plugin marketplace add karanb192/awesome-claude-code-mods --sparse .claude-plugin finder
```

### claude-mem

Optional. It saves notes about each chat, and shows them to Claude and Codex in later chats. The security scan of 17.3.7 returned DO_NOT_INSTALL and could not read six large files, so this is Bryan's own choice and his own step on each device.

1. Bryan runs `npx claude-mem@17.3.7 install --setup browser` in his own terminal, and picks Claude Code and Codex on the page that opens. Afterwards, compare the installed version with the one in `inventory.json`. A newer version has not been scanned.
2. In Codex, review and trust its seven hooks.
3. Turn off usage sharing: `npx claude-mem@17.3.7 telemetry disable`.
4. In `~/.claude-mem/settings.json`, set the two values below. Keep the other keys. Leave Cloud Sync signed out.

   ```json
   {
     "CLAUDE_MEM_PROVIDER_BY_SOURCE": "{\"codex\":\"codex\",\"claude\":\"claude\"}",
     "CLAUDE_MEM_SESSION_START_INCLUDE_ALL_SOURCES": "true"
   }
   ```

   The first one makes each app write its own notes with its own login, so cancelling one subscription does not stop the other. The second one lets both apps read all the notes.
5. Restart it with `npx claude-mem@17.3.7 restart`, then start a new chat in each app.

Notes stay on the device where they were written. Bryan decided on 2026-12-27 not to copy them to other devices.

If you cancel Claude, also change `CLAUDE_MEM_PROVIDER` and `CLAUDE_MEM_QUOTA_FALLBACK_PROVIDER` in that file from `claude` to `codex`.

### What this repository cannot restore

- `animation-director` (a Claude skill). Its author and licence are unknown, so no copy is saved in this public repository. Copy `~/.claude/skills/animation-director` yourself, for example on a USB drive.
- Logins, keys, chat history, Codex project notes and claude-mem notes.

## Core Tool Advisor skills

This installs only `tool-advisor`, `grilling` and `find-skills`. You can also say **"Setup tool-advisor"**.

1. See what would be installed, then install the scanner and register the security hook:

   ```sh
   python scripts/setup.py --host claude --plan-advisor
   python scripts/setup.py --host claude --setup-workspace
   ```

2. Approve the `skill_security_hook.py` hook in the host's own screen and restart the host.
3. Ask the agent to run a harmless test: `Get-Location # npx skills add fake-example` on Windows, or `pwd # npx skills add fake-example` on macOS. The hook must **block it before it runs**. Host-specific details are in [SECURITY-HOOKS.md](SECURITY-HOOKS.md).
4. Only after you have seen that block yourself, finish and check:

   ```sh
   python scripts/setup.py --host claude --finish-workspace --acknowledge-live-hook-test
   python scripts/setup.py --host claude --check-advisor
   ```

`--acknowledge-live-hook-test` is your own statement that you saw the block. The script cannot check it.

**Devices with the old 17-skill install:** first run `python scripts/setup.py --host claude --retire-optional-advisor-skills`. It archives the optional skills in the local advisor state folder and deletes nothing.

## Rules only

```sh
python scripts/setup.py --host claude                  # list the saved components for this host; changes nothing
python scripts/setup.py --host claude --install-rules  # restore global/RULES.md into the host's global instructions
python scripts/setup.py --host claude --check          # check those instructions without writing
```

## Codex extras

- **Private project memory.** Needs Python 3.11+. Say: "Restore only my Codex project memory from this repo. Follow the local memory section in docs/CODEX-FLOW.md, check the combined saver and all four hooks, and tell me what still needs my review." See [Local memory and project notes](CODEX-FLOW.md#local-memory-and-project-notes). Each device needs its own paths and your own review of the hooks. Git carries the setup only; private notes and old chats stay on the original device.
- **Astra Foreman.** Say: "Set up Codex from this repo with my saved Astra Foreman preferences, including Tool Advisor in manual mode." See [Astra Foreman](CODEX-FLOW.md#astra-foreman) for the model, delegation rules and per-device review.

## Update checks

`python scripts/check_skill_updates.py --host claude` lists installed skills with a newer version at their source. On Claude it also lists plugins that `inventory.json` does not describe correctly. On Claude only, it also says when the skills and plugins on this device differ from [my usual setup](#my-usual-setup), so that list stays correct. It does not check MCP servers and installs nothing.

Claude and Codex have separate weekly schedules. A schedule is saved on one device only, so make it again on each new device:

- **Claude:** ask Claude to create a scheduled task named `weekly-skill-update-check`, every Monday at 09:00. It runs the command above in this folder and reports the result in plain words. It must not pull, install, update, commit or answer a permission prompt.
- **Codex:** see [Weekly check](CODEX-FLOW.md#weekly-check).
