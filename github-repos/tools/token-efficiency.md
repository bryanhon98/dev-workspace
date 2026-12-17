# AI coding token efficiency

[Catalog](../README.md)

## [RTK (Rust Token Killer) — rtk-ai/rtk](https://github.com/rtk-ai/rtk)

**Status (2026-11-30):** User-approved optional research candidate; already mentioned in Reel library, now reviewed and cataloged. Canonical Rust project, 88,236 stars observed, active development, latest published release v1.2.1 (2026-11-19). Reviewed README, security policy, Codex hook docs and installer source excerpt, telemetry and agent coverage at develop revision `1c6fe07c82acff1ef703fc9b750a91776583c5e3`. CI and transparency checks succeeded for this revision; unrelated recent PR runs requiring action are not a clean bill of health. No executable audit or local benchmark.

**Use:** Local command wrapper condenses Git, npm/pnpm, TypeScript, Playwright, Maven, Gradle, tests and logs before model sees them. Windows/macOS/Linux; Codex CLI and Claude Code hook integrations documented. Codex shell rewrite is supported; generic post-tool compression is not. Desktop host behavior needs separate verification. Savings are estimated command-output tokens (bytes/4), not total tokens or guaranteed subscription quota extension. Does not reduce reasoning, generated code, images or all MCP output by default. Existing Peel Lane Three.js viewer is a suitable isolated trial: scoped edits, targeted tests and compact build diagnostics; preserve measured geometry, approved camera views and collision validation. Do not replace the viewer or introduce other tooling just to save tokens.

**License and cost:** Prefer Apache-2.0-only `rtk-oss` edition (hooks/filters) for initial trial. Full binary includes BUSL-1.1 engine; separate BUSL-1.1 proxy and paid Pro offering. README permits production use under grant but restricts commercial third-party product/service distribution. Review exact release and license before use. No mandatory model/API cost for basic filters.

**Security gate:** Codex PreToolUse returns updatedInput with permissionDecision allow; upstream says native checks run on rewritten command but classifier does not unwrap RTK, potentially obscuring mutating commands. Unknown inputs can pass through unwrapped. Existing SkillSpector and install/approval hooks must see original and effective commands; test blocked installs, compound commands, explicit bypass, approval preservation, failures and rollback before enabling any automatic rewrite. Do not blindly run global init, replace existing hooks, broaden sandbox writable roots, or enable proxy/pipelines/remote model routing. Start with explicit RTK calls on harmless read-only commands after staged executable/dependency review. Keep security checks and critical debugging raw. Use documented recall/raw bypass for diagnostics, not to evade approval. Telemetry documented opt-in, keep disabled; local history/recall may contain sensitive command/output data, inspect exact release retention, restrict access, do not commit. Shared pipelines can transmit source to model providers. No credentials or private project files in catalog.

**Evaluation:** Compare matched tasks with/without RTK: command-output savings via `rtk gain`, provider usage when visible, successful builds/tests and visual/collision checks, error recovery, hook enforcement. Do not infer quota savings from gain alone. Prefer project-scoped trial; consider global integration only after independent review and explicit approval.

**Evidence:** [README](https://github.com/rtk-ai/rtk/blob/1c6fe07c82acff1ef703fc9b750a91776583c5e3/README.md), [Codex hook](https://github.com/rtk-ai/rtk/blob/1c6fe07c82acff1ef703fc9b750a91776583c5e3/hooks/codex/README.md), [installer source](https://github.com/rtk-ai/rtk/blob/1c6fe07c82acff1ef703fc9b750a91776583c5e3/src/hooks/init/codex.rs), [coverage](https://github.com/rtk-ai/rtk/blob/1c6fe07c82acff1ef703fc9b750a91776583c5e3/docs/guide/resources/agent-coverage.md), [privacy](https://github.com/rtk-ai/rtk/blob/1c6fe07c82acff1ef703fc9b750a91776583c5e3/docs/guide/resources/telemetry.md), [security](https://github.com/rtk-ai/rtk/blob/1c6fe07c82acff1ef703fc9b750a91776583c5e3/SECURITY.md), [release](https://github.com/rtk-ai/rtk/releases/tag/v1.2.1).

Library only; no installation, hooks, proxy, inventory or baseline changes.

## [CodeGraph — colbymchenry](https://github.com/colbymchenry/codegraph)

Local index of a codebase (symbols, calls, dependencies) that an agent queries through MCP instead of reading many files.

**Status:** Saved from a user-supplied [Reel](https://www.instagram.com/reel/Df4iQovhCVR/), checked 2026-12-18 at `6b9839fe13e62d8ea2836f49dbd043b0ef05b398`. Catalog only; not installed, scanned or enabled.

**Use:** Large codebases and questions about how code connects. The index updates when files are saved.

**Overlap:** High with Graphify (installed). Compare both on the same questions before adding a second code graph.

**Savings claims:** The Reel shows "-85% tokens". The README's own benchmark average is 62% fewer tokens and 44% lower cost, and near-even on a small repository. It also says about 80% more retrieval content stays in the context after long sessions. These are maintainer figures, not independently tested.

**Prerequisites and cautions:** MIT; Windows supported; no API key. Its `codegraph install` command edits the configuration, instructions and permissions of every agent it detects. Anonymous usage statistics can be turned off. The Windows quick start pipes a remote script into PowerShell; do not run it without review.

**Evidence:** [README.md](https://github.com/colbymchenry/codegraph/blob/6b9839fe13e62d8ea2836f49dbd043b0ef05b398/README.md). Not live-tested.
