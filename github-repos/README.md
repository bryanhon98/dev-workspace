# GitHub projects

Every GitHub project saved, reviewed or turned down, sorted by job. Being listed here does not mean a project is installed or approved: each entry says what was checked, and when. What Bryan really uses is in [inventory.json](../inventory.json).

To find a project, run `python scripts/knowledge.py search "react design system"` or open a page below.

## Skills

| Page | Projects |
|---|---|
| [Engineering and security](skills/engineering.md) | Matt Pocock (architecture); Addy Osmani (performance); Anthropic MCP Builder; Cloudflare Security Audit; shadcn/improve; Archify; Sol Foreman; Astra Foreman; Fable Foreman; Opus Foreman; andrej-karpathy-skills; pstack |
| [Design and motion](skills/design.md) | Vercel Agent Skills; UI/UX Pro Max; Taste family (BrandKit, Image-to-Code); Emil Kowalski (motion); Extract Design System; Ian Xiaohei Illustrations; juliobsz (awwwards, jury); Stageshow; Impeccable (restricted); Dimensional Drawing; Oil UI; Brand Identity; Unslop; Hairline; Antialgorithm; Scrolltide AI Studio |
| [Video and 3D](skills/video-and-3d.md) | Awesome Claude Video Skills; Three.js Skills; Hyperframes; Visualize; Claude Shorts Skills; Sprite Stacking; FFmpeg Skill; Ghost Editor; Claude Shorts; Motion Skills; Motion Graphics; Remotion; Explainer Video; Earshot; Teardown |
| [Marketing and writing](skills/marketing-and-writing.md) | Corey Haines Marketing Skills; Humanizer; Claude SEO; Instagram Agent Skills |
| [Knowledge and investigation](skills/knowledge-and-investigation.md) | Geo-Sleuth; Obsidian Skills; Agent-Reach |
| [Privacy](skills/privacy.md) | remove-your-data |
| [Travel](skills/travel.md) | cheap-flight-finder |

## Tools, plugins and MCP servers

| Page | Projects |
|---|---|
| [Development plugins](plugins/development.md) | Claudex Loop; Elephant-Goldfish Model; Security Guidance |
| [Context, image and web MCP](mcp/context-and-images.md) | Context Mode; PhotoCraft; Scrapling; Obscura; Reverse API Engineer |
| [Design-inspiration MCP](mcp/design-inspiration.md) | Awwwards MCP; 21st MCP |
| [Device-control MCP](mcp/device-control.md) | Mirroir MCP (iPhone, needs a Mac) |
| [Documents and video](tools/documents-and-video.md) | AnyDoc; Watch; rea-video; Craft Anything; VectorCraft; PdfCraft |
| [Image, video and 3D generation](tools/local-media-generation.md) | WanGP; Open Generative AI; Agnes Video Generator; TRELLIS; cc-nano-banana |
| [3D modeling](tools/3d-modeling.md) | Sculta |
| [Desktop monitoring and control](tools/desktop-monitoring.md) | PhoneBox; Argus; agent-desktop; Hover; Smooth |
| [Mobile automation](tools/mobile-automation.md) | Automata; Appium |
| [iOS apps without a Mac](tools/ios-development.md) | xtool |
| [AI coding token use](tools/token-efficiency.md) | RTK; CodeGraph |
| [Local AI models](tools/local-ai-models.md) | Magnitude; Unsloth |
| [Model routing](tools/model-routing.md) | Claude Code Router |
| [Agent orchestration](tools/agent-orchestration.md) | Paperclip |
| [Separate assistants](agents/persistent-assistant.md) | Hermes Agent; OpenJarvis; OpenUltron; Freefall; Stardive; Opensky |
| [Codex Desktop appearance](tools/codex-appearance.md) | Codex Prism |
| [Text hygiene and provenance](tools/text-provenance.md) | watermarks-remover |
| [Design references](references/design.md) | Awesome Design MD; Astryx by Meta |
| [API lists](references/apis.md) | Public APIs |

## Research notes and decisions

| Page | What it covers |
|---|---|
| [Nine projects, 8 November](research/2026-11-08-nine-projects.md) | Playwright; Chrome DevTools MCP; Firecrawl; whatsmyagentdoing; Claude-Mem; Hallmark; Last30Days; Watch; Graphify |
| [Carousel of seven, 26 December](research/2026-12-26-carousel-seven.md) | Pipecat; Cline; Postiz; AnythingLLM; CrewAI; Browser Use |
| [Agency Agents and OpenMontage, 8 November](research/2026-11-08-agency-agents-openmontage.md) | Agency Agents (never the bulk install); OpenMontage |
| [Browser apartment walkthrough, 30 November](research/2026-11-30-apartment-walkthrough.md) | Three.js Skills; Blender Skills / archviz; Pascal Editor; MCP for Blender; Blender Kiln; Blueprint3D |
| [ECC agent roster, 2 November](research/2026-11-02-ecc-agent-roster.md) | All 71 ECC agent roles |
| [Task tracking options, 2 November](research/2026-11-02-task-tracking-options.md) | Superpowers; Planning with Files; Task Master; Beads; and why Tool Advisor uses its own small ledger |
| [Not selected](not-selected.md) | Projects turned down, with reasons |
| [reviews.json](reviews.json) | The October 2026 review: exact revision, evidence and decision for each project. It covers the 50 links that could be recovered from a longer shared chat; the rest of that chat was never supplied. |

## Adding a project

**Standing user rule (29 November 2026):** Before adding any requested repository, skill, plugin, MCP or tool to this library, check its legitimacy first. Verify canonical upstream identity and source, purpose and implementation evidence, licensing, maintenance and available tests/issues, platform fit, relevant security/privacy risks and costs. Compare existing entries to avoid duplicates. Record checked revision, evidence and limitations; popularity alone is not validation. Save only if credible as a research candidate, disclose unresolved concerns, and do not silently catalog suspicious or unverifiable tools as approved. A library entry never grants installation or execution permission; exact-source scanning and approval remain separate.

**Completion rule:** For approved library additions, reconcile with current main, verify CI and merge without further user approval once checks pass; verify the entries on main. Do not bypass failed checks, and disclose any blocker. Use native auto-merge only when required checks are enforced.

Put the entry on the page for its job and start it with a linked heading, `## [Name — author](https://github.com/owner/repo)`, because that is what the search reads. Then add the name to the table above; the tests check both. Installing one later is a separate step through the `skill-install-review` skill.
