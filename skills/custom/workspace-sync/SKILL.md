---
name: workspace-sync
description: Back up Bryan's setup changes to the bryanhon98/dev-workspace GitHub repo and keep inventory.json, installation logs and the GitHub research catalog correct. Use after any skill, plugin, MCP, tool or global-rule change is installed, updated, removed or created; when he mentions a GitHub skill/plugin/MCP/agent project worth remembering; or when he asks to sync, back up or reconcile his workspace.
---

# Workspace sync

Routine sanitized backup publishing to `bryanhon98/dev-workspace` is already authorized. GitHub is the primary record.

## Publishing

1. Read the latest remote head first. Review the exact diff. Preserve other devices' edits; never force-push.
2. Use authenticated Git or the GitHub connector. Do not export the whole home directory or raw configuration.
3. Never publish credentials, tokens, keys, cookies, personal chat/memory databases, employer code or internal configuration. Use environment-variable names for secrets.
4. Run `python -m unittest discover -s tests` and `git diff --check` for changes to setup code or saved payloads.
5. Verify the remote commit before claiming sync. If blocked, keep local changes and report unsynced status.

## One component, one saved copy

Old scan archives and second copies of the same skill once piled up because nobody removed the previous copy. `tests/test_repo_hygiene.py` now fails when that happens, and on broken links and files in the wrong folder. To keep it green:

- Save skills under `skills/custom/<name>/` (his own) or `skills/external/<author or collection>/<name>/` (downloaded), one copy each. Git history keeps older revisions.
- When saving a new revision or layout, delete the old copy in the same commit and point the inventory entry at the new path (`bundle`, `payload_path`, `backup_path` or `upstream_backup_path`).
- Do not save scan reports, audit archives or per-skill approval ledgers. Scan evidence lives in the review output and Git history.
- When a policy change retires a file type, delete the existing files in the same change.
- Link every new document from its folder's README. Finished, dated write-ups go in `docs/reports/`.

## inventory.json and installation logs

- Keep each component's `source`, `github_url`, `version`, `scope`, `purpose`, installed/available status, required tools and manual/auth requirements current.
- Every saved skill needs a real GitHub source: the upstream repository/subdirectory and exact revision for downloaded skills, or its location in dev-workspace for his own. Never invent a URL.
- After verified installs/updates/removals, append to `installations/<device-alias>.jsonl`: timestamp/timezone, device alias, action, component/kind/version/scope, github_url and verification. No scanner report or audit references.
- A newly created custom skill gets a `created` event with its real draft/tested/reviewed state. `installed` is a separate event after verification.
- On a sync request, inspect and reconcile manual installs and marketplace auto-updates before marking them reviewed or installed.

## Catalog of mentioned GitHub projects

When he mentions a potentially useful GitHub skill, plugin, MCP, agent or AI project, save a small, deduplicated entry in the right `github-repos/` category if its official identity can be verified: official link, observed revision/date, purpose, use case, overlap, prerequisites and unverified status. This is catalog-only: never download, execute or install it, add it to `inventory.json`, or claim security approval. An application is not a skill just because it contains skills. Start the entry with a linked heading, `## [Name — author](https://github.com/owner/repo)`, on the page for its job, and add the name to the table in `github-repos/README.md`. If offline, report the deferred save.

## Rule edits

Edit `global/RULES.md` (shared by both hosts) and apply it on the device when requested (`scripts/setup.py --host claude|codex --install-rules`). Do not silently restore rules he intentionally cleared. Text outside the managed section stays untouched. A new session is needed to load changed global instructions.
