# Browser apartment walkthrough candidates

Checked 2026-11-30. Research only: none of these new candidates was installed, security-approved, or benchmarked. Prefer preserving an existing viewer before adopting another editor. Private plans, images and project identifiers are not part of this record.

## [Three.js Skills](https://github.com/CloudAI-X/threejs-skills)

Revision `0e181866f095b5f06d005133876e926515390d95`, unchanged from the existing [catalog entry](../skills/video-and-3d.md). Read README and the complete `threejs-interaction`, `threejs-lighting`, and `threejs-performance` instructions. These are the proposed small skill set for free movement, believable light, and performance measurement in a custom browser viewer. Instructions target Three.js r186; match the actual project version before use. They do not supply furniture, a floor plan, collision implementation, or a finished application. MIT; no mandatory paid API. Fresh staged scans are required before activation.

## [Blender Skills / archviz](https://github.com/arjun988/blender-skills)

Current repository revision `904f095d8f36a6e72adaebb08d07f884a074743d`; saved inventory revision is `8f778d2405a214b508d4c7d80742be8e43acdd52`. Read `.claude/skills/archviz/SKILL.md` and its camera/lighting references. Focuses on real scale, interior cameras, materials and still/animation delivery. Useful optional modelling guidance, but brief and not a browser-navigation solution. Requires Blender and, for its documented execution workflow, Blender MCP. MIT. Not observed installed in the checked Windows skill roots; no runtime trial. Do not install the whole 94-skill collection merely for this task.

## [Pascal Editor](https://github.com/pascalorg/editor)

Revision `d1a23f1d2fff6fd1c6ef26c474daf319c82894b5`. An application with public agent skills, not merely a skill. README and `skills/pascal-3d/SKILL.md` inspected. Offers semantic building edits, local CLI/MCP and browser editing; `furniture-fit` is a separate discovered skill whose full instructions were not reviewed. Local mode requires supported Node versions (README: 22.23.4+ on 22.x, 24.22.1+ on 24.x, or 26.12.1+) and no account; hosted services have separate authentication and potentially credit costs. MIT repository.

Important limitation: the README explicitly says the Pascal Next demonstration, including its eye-level walkthrough, is not yet part of the open-source editor release. The skill also warns that headless MCP `export_glb` returns `not_implemented`. Do not promise either capability from installing this repository. Defer as the primary walkthrough runtime; revisit if editable building authoring becomes the main requirement.

## [MCP for Blender](https://github.com/ahujasid/mcp-for-blender)

Revision `3b8cb5d047408a1cc0d5430deea6d2d85ec67073`. Former `ahujasid/blender-mcp` API path redirects. README capability, dependency, telemetry and limitations sections inspected; no full code audit. Lets an agent operate Blender and optionally obtain assets. Separate MCP/add-on setup is required; no connector observed in this session. Arbitrary Python execution is exposed. README describes minimal usage telemetry by default, opt-in content collection and `DISABLE_TELEMETRY=true` to disable all telemetry. Optional asset generators require their own accounts/credits. GPL-3.0-or-later from 2.4.0; earlier releases differ. Defer until modelling needs justify this integration; it does not create browser controls by itself.

## [Blender Kiln](https://github.com/elithril/blender-kiln)

Revision `63c229f7c2179c0e0557e1557914c16e20c55b4c`. Discovered in hesreallyhim/awesome-claude-code; README feature and dependency sections inspected, not the complete skill or implementation. Produces and checks web-ready 3D assets through Blender/MCP; potential option for difficult furniture. Broad Claude-oriented plugin with local Studio and optional generators, not an apartment editor or walk controller. Codex compatibility and full dependency/security review remain open. MIT core; asset licences differ. Defer instead of adding a second large production workflow before the need is established.

## [Blueprint3D](https://github.com/furnishup/blueprint3d)

Default-branch head `cac8b62c1a3839e929334bdc125bf8a74866be9e`, dated 2016-07-10. Discovered as a browser floor-planning application. Head metadata checked only; source not reviewed. Defer: adapting this old base has not been justified over continuing an existing viewer.

## Existing capability compared

`build-3d-game-rooms` 0.3.3 was available in the host plugin cache; its complete SKILL.md was read for fit. It covers shell construction, opening geometry, assets and runtime audits, but prescribes a larger gated pipeline with optional paid Meshy generation. Its default 2.4 m primary arrival aperture needs an explicit exception for ordinary apartment doors. Supporting pipeline/scripts were not fully reviewed, and runtime readiness is unverified. Defer as the primary workflow for a measured apartment; retain as a candidate for a deliberate larger room-production workflow.

## Discovery coverage and decision

- Local: inventory, installed skill roots, BUILD-FLOW/ADVISOR/ROUTING, all saved GitHub Markdown categories via text search, indexed Reels and decisions. Queries: `apartment interior blender threejs architecture` and `lighting materials walkthrough`. The broad architecture query returned software-architecture noise; the narrower query recovered the saved archviz entry.
- External: skills.sh leaderboard and exact Three.js/Pascal package pages; hesreallyhim README Design & UI/UX and 3D matches (Kiln); quemsah README matches (MCP for Blender and Pascal); targeted official GitHub README, skill and commit checks. Popularity is a lead, not readiness or security proof.
- Proposed direction: preserve/recover existing viewer source, reconcile plan dimensions, create one accurate apartment scene, add first-person movement and collision, then materials/lighting and performance tuning. Three.js skill trio is proposed, not approved/installed. Modelling assets can be authored procedurally or in Blender once the asset need is established.
- Alternatives: Pascal for editable authoring; archviz for Blender-specific guidance; Kiln for asset production; existing Game Rooms for a larger gated pipeline. None replaces the need to check dimensions and inspect actual rendered output.
- Verification: layout parity, door passage and wall collision, desktop/touch controls, consistent scale, comparison against approved reference viewpoints, frame-time measurement on target hardware. No runtime trial or independent reviewer ran during discovery.
