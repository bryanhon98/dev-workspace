# Set up or restore a device

The easy way is to open this repository in Claude Code or Codex and say "Setup my Claude using this repo" or "Setup my Codex using this repo". This page is for doing a part by hand.

Use `--host claude` or `--host codex` in every command. On macOS and Linux, type `python3` instead of `python`.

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

`python scripts/check_skill_updates.py --host claude` lists installed skills with a newer version at their source. On Claude it also lists plugins that `inventory.json` does not describe correctly. It does not check MCP servers and installs nothing. Claude and Codex have separate weekly report-only schedules, so check the schedule on each device.
