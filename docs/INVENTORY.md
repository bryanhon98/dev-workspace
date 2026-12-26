# Inventory and installation records

Three files record what Bryan has and where it is installed.

| File | What it holds |
|---|---|
| `inventory.json` → `components` | One entry per skill, plugin, tool or MCP: source, version, purpose, review outcome, setup requirements and any saved copy (`bundle`, `payload_path`, `backup_path`, `upstream_backup_path`). `host_overrides.<host>` records a host that uses a different version or payload. `usual_setup` lists the hosts where Bryan uses the entry now; setup shows those first. Update it when he adds or stops using something. |
| `inventory.json` → `advisor` | Core advisor install data, formerly `advisor-bundle.json` and `advisor-baseline.json`. `required_skills` (tool-advisor, grilling, find-skills) are installed on every new device. `payloads` lists the exact reviewed saved copies that `scripts/install_advisor.py` and the `skill_security` MCP scan and install; it also keeps older optional entries so existing device receipts can be migrated. |
| `installations/<device>.jsonl` | A per-device diary: one line per install, update or removal, with version, source and how it was verified. Nothing reads it automatically; it is history. |

## Where saved copies live

- Bryan's own skills: `skills/custom/<skill>/`.
- Downloaded skills: `skills/external/<author or collection>/<skill>/`, one copy each. A new revision replaces the old one; Git history keeps it.
- `council` is the exception: Claude and Codex use different versions, so `0xnyk/council` is the Codex copy and `0xnyk/council-claude` is the Claude copy.
- No second copy of an untouched original when it can be downloaded from the recorded revision.

`tests/test_repo_hygiene.py` checks the folders and finds files saved twice.

## `audit_status` values

`audit_status` records the review outcome only. Which device has a component installed is in `installations/`. `audit_detail` keeps the older, longer label.

| Value | Meaning |
|---|---|
| `reviewed-clean` | Scanned with no accepted findings |
| `reviewed-with-exceptions` | Installed after Bryan accepted disclosed findings |
| `needs-review` | Saved or observed, but this revision has not been scanned |
| `custom` | Bryan's own skill, plugin or MCP |
| `blocked` | Not installed because of a blocker |
| `deferred` | Bryan chose not to install it for now |

## Third-party Claude plugins

These entries carry two extra fields: `plugin_id` (`name@marketplace`, exactly as Claude lists it) and `marketplace` (the GitHub repository to add first). They stay manual. Bryan adds the marketplace, then installs the `plugin_id`, with the same two commands as "My Claude Code mods" in the [README](../README.md). `device_observations` says whether a plugin was turned on or off on each device.

`python scripts/check_skill_updates.py --host claude` compares this device's plugins with these entries. It reports a plugin that is not recorded, is recorded as `blocked`, `deferred` or retired, has a different version, or is turned on but not installed. Mods built into Claude Code (`name@builtin`) have nothing to install, so it skips them. It reads local files only and changes nothing.

## Updating

- Core skills (`advisor.payloads`) stay pinned to their saved copies, because the `skill_security` MCP reviews exactly those bytes. Update one by saving the new upstream revision, updating its payload entry and running the core install again.
- Every other skill installs the latest upstream version through the `skill-install-review` skill and a fresh SkillSpector scan.
- After a verified change, record it with the `workspace-sync` skill: update `inventory.json` and append to `installations/<device>.jsonl`.
