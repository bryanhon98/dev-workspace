# Engineering and security skills

[Catalog](../README.md) · [Full evidence register](../reviews.json)

Research options, not installation approvals. Use only the selected capability when needed; no blanket activation is recommended.

## [Matt Pocock — architecture subset](https://github.com/mattpocock/skills)

Use architecture exploration and domain modeling when the structure or terminology of a codebase is the problem. Keep linked dependencies together; Grill Me belongs to this parent repository.

Optional. Its broader planning, TDD and review collection overlaps Superpowers. Some selected workflows write glossary and decision documents; choose them deliberately.

[2026-11-02 interview review](../../knowledge/decisions/2026-11-02-matt-ecc-karpathy-build-advisor.json): current `grill-me` delegates to `grilling`; useful for an explicitly deep scope interview, while this repo defaults to a short interview. Current `to-spec` includes issue-tracker publication. Reading these files does not activate them or update the saved payloads. Better structure can reduce guessing; improved model intelligence or benchmarked superiority was not established.

**Cost and license:** MIT; ordinary model/subagent costs, no mandatory external paid service.

[Reviewed snapshot](https://github.com/mattpocock/skills/tree/49dd158d1076134a641b33efb035946536778336) · [Source](https://github.com/mattpocock/skills/blob/49dd158d1076134a641b33efb035946536778336/skills/engineering/improve-codebase-architecture/SKILL.md) · [Additional evidence](https://docs.rhi.zone/skills-mattpocock.html)

## [Addy Osmani — performance subset](https://github.com/addyosmani/agent-skills)

Use performance-optimization for profile, change, measure and keep-or-revert work across frontend, backend and databases.

Optional. This supplies a method, not a profiler. Skip the overlapping full engineering workflow pack; no independent performance gain was established.

**Cost and license:** MIT; model/tooling costs; no mandatory paid service in selected skill.

[Reviewed snapshot](https://github.com/addyosmani/agent-skills/tree/1be8e34187e34647bb83adc3a1323b26ae6f6abe) · [Source](https://github.com/addyosmani/agent-skills/blob/1be8e34187e34647bb83adc3a1323b26ae6f6abe/skills/performance-optimization/SKILL.md) · Independent outcome evidence is insufficient.

## [Anthropic — MCP Builder only](https://github.com/anthropics/skills)

Keep mcp-builder as a reference when actually developing an MCP server: schemas, protocol choices, implementation and evaluations.

Optional selected skill. Skill Creator stays deferred. Licensing varies by child: the document skills have separate restrictive terms, so do not copy the entire collection into Codex.

**Cost and license:** Per-skill licensing. mcp-builder is Apache-2.0. docx/pdf/pptx/xlsx carry separate restrictive source-available LICENSE.txt files; do not label repository wholly Apache or install document pack into Codex without resolving terms.

[Reviewed snapshot](https://github.com/anthropics/skills/tree/dbd4588f9e1033efb41dad4bef2f7947c8993d44) · [Source](https://github.com/anthropics/skills/blob/dbd4588f9e1033efb41dad4bef2f7947c8993d44/skills/mcp-builder/SKILL.md) · Independent outcome evidence is insufficient.

## [Cloudflare Security Audit](https://github.com/cloudflare/security-audit-skill)

Use for a scoped security investigation needing evidence records, coverage accounting and separate verification of proposed findings.

Conditional, with a budget. A small competitor-authored comparison found equal median recall to plain review at much higher cost; that is a caution, not a universal verdict. This is not dependency-advisory coverage or a SkillSpector replacement.

**Cost and license:** MIT; no required Cloudflare account. Multiple recon/hunter/critic/verifier calls can be costly. User report #20: on one seeded target, three rounds per arm at same model tier/budget class, quick median $29.95 vs plain-agent $2.06; exact model not named in retrieved issue body. Not a pricing forecast.

[Reviewed snapshot](https://github.com/cloudflare/security-audit-skill/tree/c1c8a8c1471069fb0e188eeaff69b8e8db6564a8) · [Source](https://github.com/cloudflare/security-audit-skill/blob/c1c8a8c1471069fb0e188eeaff69b8e8db6564a8/skills/security-audit/SKILL.md) · [Additional evidence](https://github.com/cloudflare/security-audit-skill/issues/20)

## [shadcn/improve — codebase audit and executable plans](https://github.com/shadcn/improve)

**Library status (2026-11-15):** User-saved **optional research candidate only**; not installed, executed, activated, SkillSpector-scanned or added to the three mandatory Tool Advisor skills. Verified official upstream revision `cac56e1ebd3c279aa9153616cfeac7b174ab90f9` (2026-09-12). The skill is general software engineering review, **not** a shadcn/ui component-styling feature.

**Distinct capability:** Review a repository, check correctness/security/performance/tests/technical debt/architecture and other relevant categories, independently validate file-and-line evidence, prioritize findings, and write self-contained implementation plans for a separate executor. Plans include exact repo commands, acceptance checks, stopping conditions, current code references and scope restrictions. Useful when a less capable Codex model must execute a precisely specified, verified change. `quick`, `deep`, `branch`, `security`, `plan`, `review-plan` and `reconcile` are documented modes; optional `execute` delegates work to a separate agent in an isolated Git worktree.

**Overlap / selection:** Tool Advisor already coordinates requirement discovery, planning, delegation, implementation and independent review. Use Improve only if its **bounded evidence-driven audit or high-precision handoff plan** adds value; never give it a second project coordinator role or make it mandatory. For small well-specified tasks, existing focused review/plan is usually simpler. Its `execute` mode may spawn workers and its `--issues` mode can publish information on GitHub; obtain explicit user approval, honor host capabilities and existing scope gates, and check for public disclosure of security findings before any issue creation.

**Cost / runtime / security:** Skill metadata and the bundled licence file state MIT. Requires an Agent Skills-capable host, repository read access and the model/agent budget appropriate for review; actual cheap-model selection and independent worker execution are **host-dependent, not automatic**. The skill documents read-only source auditing but writes plans and can trigger controlled executor-worktree actions when explicitly requested. SkillSpector scan of the *exact* revision and separate checks of tool permissions are required before use. No benchmarks independently reproduced.

**Evidence:** [README](https://github.com/shadcn/improve/blob/cac56e1ebd3c279aa9153616cfeac7b174ab90f9/README.md) · [Skill rules](https://github.com/shadcn/improve/blob/cac56e1ebd3c279aa9153616cfeac7b174ab90f9/skills/improve/SKILL.md) · [MIT licence](https://github.com/shadcn/improve/blob/cac56e1ebd3c279aa9153616cfeac7b174ab90f9/LICENSE.md). Not executed or security-approved.

## [Archify — interactive architecture diagrams](https://github.com/tt-a1i/archify)

**Status (2026-12-15):** Optional research candidate. Not installed or scanned. Source checked at `3383334ae2d4` (v3.3.5). Apache-2.0.

**Use:** Turns a description or a codebase into an interactive diagram saved as one HTML file: architecture, workflow, sequence, data flow, database tables, timelines and more. It can also report dependency cycles, large files and coupling, and export images or video. Works with Claude Code and Codex. Needs Node.js 18 or later.

**Overlap:** Graphify (installed) answers questions about a codebase. Archify makes a picture to show other people. Use Archify only when a diagram is wanted.

**Limits:** Large skill: 671 files, about 25 MB. By default it offers to make a page once per conversation after complex answers; `[archify explainer: on-demand]` in the global rules turns that off. It contacts archify.si about once a day for an update notice (its README says no project data is sent) and does not update itself. The companion `archify-pr` is separate; skip it unless pull request diagrams are wanted. The reel gave the wrong owner name (`tt-all`); the official one is `tt-a1i`.

[README](https://github.com/tt-a1i/archify/blob/3383334ae2d443457af080e4f611e94c26cf12a6/README.md) · [Skill file](https://github.com/tt-a1i/archify/blob/3383334ae2d443457af080e4f611e94c26cf12a6/archify/SKILL.md)

## [Sol Foreman](https://github.com/olsenbrands/sol-foreman)

2026-12-16 · [v0.6.0](https://github.com/olsenbrands/sol-foreman/releases/tag/v0.6.0) · [Observed HEAD](https://github.com/olsenbrands/sol-foreman/tree/46d5c97c27b7a71a8123034074b598872fdace81) · MIT

Sol plans a coding sprint and can build directly or delegate and check the result. Use one Foreman policy per run. Requires Codex and access to the chosen models. Overlaps Tool Advisor delegation and review. Catalog only. No installation, security assessment or runtime test.

## [Astra Foreman](https://github.com/olsenbrands/astra-foreman)

2026-12-16 · [v0.4.0](https://github.com/olsenbrands/astra-foreman/releases/tag/v0.4.0) · [Observed HEAD](https://github.com/olsenbrands/astra-foreman/tree/b2b2abf361b3e17335128ce6ae1a6fbeb3e5fae7) · MIT

Astra or Sol sets the architecture, assigns implementation and checks the final result. The GitHub release is public. The separate website download requires a free account. Requires Codex and access to the chosen models. Overlaps Tool Advisor delegation and review. Catalog only. No installation, security assessment or runtime test.

## [Fable Foreman](https://github.com/olsenbrands/fable-foreman)

2026-12-16 · [v0.7.0](https://github.com/olsenbrands/fable-foreman/releases/tag/v0.7.0) · [Observed HEAD](https://github.com/olsenbrands/fable-foreman/tree/5e86baa2198b2b8cbc2f646c2c959d34b5ec3244) · MIT

Fable or Opus assigns builds and independent verification. Full delegation needs the five named agent definitions alongside the skill. Requires Claude Code and access to the chosen models. Overlaps Tool Advisor delegation and review. Catalog only. No installation, security assessment or runtime test.

## [Opus Foreman](https://github.com/olsenbrands/opus-foreman)

2026-12-16 · [v0.2.0](https://github.com/olsenbrands/opus-foreman/releases/tag/v0.2.0) · [Observed HEAD](https://github.com/olsenbrands/opus-foreman/tree/440aadfb215601fd936f21ab0f7fd2751e44c798) · MIT

Opus coordinates coding work, checks available workers and verifies delivery. Codex and Grok are optional. Requires Claude Code and access to the chosen models. Overlaps Tool Advisor delegation and review. Catalog only. No installation, security assessment or runtime test.

## [multica-ai/andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills)

User-saved on 3 November 2026 for library discovery only. Not installed, scanned or activated; refresh the source and scan before any install. [Source assessment](../../knowledge/decisions/2026-11-03-four-popular-capability-candidates.json).

Coding guidance: clarify assumptions, simplify, change narrowly and verify goals.

Same revision as prior review. Four sound general coding principles overlap existing guidance/Superpowers; broad activation adds little distinctive capability. Karpathy-inspired, not established as authored/endorsed by him; no reasoning-capability benchmark established.

Last checked revision: `2c606141936f1eeef17fa3043a72095b4765b9c2`. [README](https://github.com/multica-ai/andrej-karpathy-skills/blob/2c606141936f1eeef17fa3043a72095b4765b9c2/README.md) · [Skill instructions](https://github.com/multica-ai/andrej-karpathy-skills/blob/2c606141936f1eeef17fa3043a72095b4765b9c2/skills/karpathy-guidelines/SKILL.md)

## [pstack — in-your-own-words](https://github.com/cursor/plugins/tree/398a4386fc824cb5e5aa538b156fccc93c73857a/pstack/skills/in-your-own-words)

**Status (2026-12-02):** User-saved optional skill for explicit understanding confirmation; not installed or selected as a mandatory core skill. Canonical upstream: Cursor's official plugins repository, pstack by Lauren Tan (manifest version 0.15.50). Reviewed pinned revision `398a4386fc824cb5e5aa538b156fccc93c73857a`, complete seven-line SKILL.md, plugin manifest and pstack MIT license. Repository active; no skill-specific runtime test or outcome benchmark verified. Last skill-file change observed 2026-10-13 at `dbf49813a39c1a5389c5e28cb8e4c1c2379e2454`.

**Purpose:** Restate what the agent understands about the user's goals and problem. This is a prompt-only skill, not an interview, executable, memory system or token compressor. Original frontmatter sets `disable-model-invocation: true` for explicit invocation in Cursor; equivalent behavior in Codex/Claude Code requires host-specific verification. No dependencies, network calls, scripts or paid API specified by the individual skill; ordinary model usage still applies. MIT license verified within pstack directory.

**Fit:** Complements Grilling's requirement discovery but overlaps the existing Tool Advisor requirement-understanding confirmation. Consider explicitly invoking the original skill on a consequential task when useful; do not add another mandatory stage or truncate detailed requirements merely to restate the goal. Keep authoritative evidence and approved requirements intact.

**Scope/security:** Save only this individual skill, not the entire pstack collection, its agents, hooks or standalone ports. No installer execution, runtime changes or installation approval. Any future activation must use the existing staged security scan and approval flow. No evidence that the skill improves token usage or task success on this setup.

[Original skill](https://github.com/cursor/plugins/blob/398a4386fc824cb5e5aa538b156fccc93c73857a/pstack/skills/in-your-own-words/SKILL.md) · [Plugin manifest](https://github.com/cursor/plugins/blob/398a4386fc824cb5e5aa538b156fccc93c73857a/pstack/.cursor-plugin/plugin.json) · [License](https://github.com/cursor/plugins/blob/398a4386fc824cb5e5aa538b156fccc93c73857a/pstack/LICENSE).
