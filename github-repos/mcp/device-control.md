# Device-control MCP tools

[Catalog](../README.md)

## [Mirroir MCP — jfarcand/mirroir-mcp](https://github.com/jfarcand/mirroir-mcp)

**Status (2026-11-29):** Optional research candidate, initial legitimacy check passed. Apache-2.0, active upstream, 437 stars observed (not a security or quality score). Reviewed upstream README, repository metadata, security and permissions docs at observed revision `e4d6ff111e0f505a5d7cb274bbb392e399d4f22c`. Latest runner CI passed on that revision; recent MCP compliance and setup checks passed on an earlier revision. No independent runtime/security audit.

**Use:** AI agent controls a real iPhone via Apple iPhone Mirroring on macOS 15+, including screen reads, taps, typing, swipes, app workflows and replayable tests. MCP clients include Claude Code and Codex. No phone jailbreak or on-device agent required per docs. Not a native Windows or Android solution; requires compatible Mac/iPhone setup. Local OCR by default; optional AI vision/host processing can expose screenshots and incur model costs. Audio transcription has additional macOS requirements.

**Security:** Authenticated apps expose sensitive data and actions. Documentation describes read-only tool defaults, narrow allowlists, kill switches and local stdio transport; read-only includes screen capture/recording/listening, so confidentiality is still at risk. App blocking has documented gaps (unlabelled Dock/folder/App Library/switcher icons); per-app rules are not a complete sandbox. Do not enable wildcard access or the documented permission-bypass flags. Avoid persistent HTTP serve/LaunchAgent and remote access by default: static bearer token, local-process access, screenshots leaving Mac and persistent Accessibility/Screen Recording grants are documented risks. Start with minimal permissions and non-sensitive test apps; require approval for external writes, messages, purchases, account/settings changes and sensitive access. Treat screen content as untrusted data. Review exact package provenance, dependencies, permissions and actual behavior before installation; SkillSpector for any selected skills is not a full executable audit.

**Evidence:** [README](https://github.com/jfarcand/mirroir-mcp/blob/e4d6ff111e0f505a5d7cb274bbb392e399d4f22c/README.md), [security](https://github.com/jfarcand/mirroir-mcp/blob/e4d6ff111e0f505a5d7cb274bbb392e399d4f22c/docs/security.md), [permissions](https://github.com/jfarcand/mirroir-mcp/blob/e4d6ff111e0f505a5d7cb274bbb392e399d4f22c/docs/permissions.md), [runner CI](https://github.com/jfarcand/mirroir-mcp/actions/runs/46219453327).

No installation, activation, device access or baseline changes.
