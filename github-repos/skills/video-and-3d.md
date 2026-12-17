# User-saved video and 3D library

[Catalog](../README.md) · [Selection record](../../knowledge/decisions/2026-11-03-save-video-3d-library.json)

Saved on 3 November 2026 for discovery only. No installation, activation or baseline changes. Sources and introductory/feature documentation were checked; skills, dependencies and rendered outputs have not been newly scanned or tested. Recheck exact selected sources and scan immediately before a future installation.

The ambiguous “motion skills” collection was skipped as requested. This does not remove existing Emil Kowalski motion research.

## [Awesome Claude Video Skills](https://github.com/zhuyansen/awesome-claude-video-skills)

Video-skill discovery directory covering frameworks, promos, explainers, editing and motion graphics.

A directory of many projects, not one installable production skill. Its security grades, rankings and runtime comparisons are maintainer-reported evidence, not our scan clearance or reproduced benchmarks. Saving this directory does not select every linked skill.

Checked source: `888820fdb61ff5c3085c79b37f23910c81a7519e` · [README](https://github.com/zhuyansen/awesome-claude-video-skills/blob/888820fdb61ff5c3085c79b37f23910c81a7519e/README.md)

## [Three.js Skills](https://github.com/CloudAI-X/threejs-skills)

Community specialist instructions for web 3D: scenes, materials, lighting, animation, interaction, performance, React Three Fiber and asset pipelines.

Relevant to the book/shirt interactive website. Current README targets Three.js r186, Fiber9.8/drei10.7 and gltf-transform4.5; verify compatibility with the actual project. Community guidance, not official Three.js documentation; select only needed children.

Checked source: `0e181866f095b5f06d005133876e926515390d95` · [README](https://github.com/CloudAI-X/threejs-skills/blob/0e181866f095b5f06d005133876e926515390d95/README.md)

## [Hyperframes](https://github.com/heygen-com/hyperframes)

HTML/CSS and seekable-animation video framework with production skills, CLI, browser preview and MP4 rendering.

Local CLI needs Node22+ and FFmpeg; rendering uses headless Chrome. Open-source engine and optional Pro/cloud features have different requirements/costs. Useful for rendered video and motion graphics; not by itself an arbitrary interactive 3D model viewer. Match selected skills to the CLI release before later installation.

Checked source: `fc006f713beb8caf46554da468fa578247b8db08` · [README](https://github.com/heygen-com/hyperframes/blob/fc006f713beb8caf46554da468fa578247b8db08/README.md)

## [Visualize — Aaryan1524](https://github.com/Aaryan1524/Visualize)

Turns a one-line question, such as how a jet engine works, into an interactive visual lesson: a 3D cutaway or diagram with step-by-step narration in one offline HTML file.

**Status:** Saved from a user-supplied Instagram Reel (DhDaodyoese), checked 2026-12-17 at `b4811cfd3c1b7ebb3907979a22be6879c86052d2`. Catalog only; not installed, scanned or enabled.

**Distinct job:** Teaching how a machine, algorithm or system works, with a voice guide and practice questions.

**Overlap:** [Teardown](user-saved-capabilities.md#elvarofficialteardown) also makes interactive 3D cutaways and exploded views; compare the two on the same subject before choosing. Archify covers architecture diagrams.

**Prerequisites and cautions:** MIT. Needs Node 24+, `npm install` inside the skill folder and Chrome or Chromium for checks; narration downloads about 90 MB once. Desktop first. The README says checks and narration take time, so one line of input does not mean a quick result. Very active (pushed on the day checked, 24 open issues and pull requests), so pin a revision.

**Evidence:** [README.md](https://github.com/Aaryan1524/Visualize/blob/b4811cfd3c1b7ebb3907979a22be6879c86052d2/README.md) · [SKILL.md](https://github.com/Aaryan1524/Visualize/blob/b4811cfd3c1b7ebb3907979a22be6879c86052d2/SKILL.md) · [LICENSE](https://github.com/Aaryan1524/Visualize/blob/b4811cfd3c1b7ebb3907979a22be6879c86052d2/LICENSE). Not live-tested.

## [Claude Shorts Skills — fahniazz](https://github.com/fahniazz/claude-shorts-skills)

Four skills that make vertical short videos in code on your own PC: 3D cartoon stories, word-synced captions, Minecraft scripts and Minecraft story videos.

**Status:** Saved from a user-supplied Instagram Reel (DhDaodyoese), checked 2026-12-17 at `e744eb1d06f87517d308531440c524c904ce0b24`. Catalog only; not installed, scanned or enabled.

**Distinct job:** `cartoon-3d-short` takes a story idea through script, voice-over, shots, sound and final render of a 55-70 second short. `captions` makes a separate green-screen caption clip. No AI video generator is used.

**Overlap:** Lemo-Opuscar (installed on Claude) already makes short films in code in many styles; Hyperframes and OpenMontage are wider video frameworks. The distinct parts are the 3D cartoon story format and the Minecraft engine.

**Prerequisites and cautions:** MIT for the skills, but Remotion has its own licence: free for individuals and for-profit companies of up to 3 people, paid company licence above that. Needs Node 20+, Remotion with `@remotion/three`, Python 3 and FFmpeg. `minecraft-shorts` uses Google Gemini for fact checks. Minecraft textures must come from your own game copy. The beginner Windows guide is in Indonesian. `minecraft-story` has a script that installs extra sub-agents.

**Evidence:** [README.md](https://github.com/fahniazz/claude-shorts-skills/blob/e744eb1d06f87517d308531440c524c904ce0b24/README.md) · [SKILL.md](https://github.com/fahniazz/claude-shorts-skills/blob/e744eb1d06f87517d308531440c524c904ce0b24/skills/cartoon-3d-short/SKILL.md) · [LICENSE](https://github.com/fahniazz/claude-shorts-skills/blob/e744eb1d06f87517d308531440c524c904ce0b24/LICENSE). Not live-tested.

## [Sprite Stacking — Daniel White](https://github.com/danielwh2/sprite-stacking)

Turns four pixel-art views (top, side, front, back) into a fake-3D sprite that can spin, for 2D games and web pages.

**Status:** Saved from a user-supplied Instagram Reel (DhDaodyoese), checked 2026-12-17 at `4c454c59cfbbfe0bd3a6f0ce8c067f936b12867d`. Catalog only; not installed, scanned or enabled.

**Distinct job:** Cuts the object into flat layers and draws them stacked on a normal 2D canvas, without WebGL. Includes a viewer, a small runtime, sprite-sheet export and a drivable demo.

**Overlap:** No close match in this catalog. Three.js skills and Sculta make real 3D scenes or models instead.

**Prerequisites and cautions:** MIT. Needs Python 3 with Pillow and NumPy. The agent can draw the four views itself, so no image generator is required. Speed comparisons with Three.js are the author's own. Useful only for pixel-art projects.

**Evidence:** [README.md](https://github.com/danielwh2/sprite-stacking/blob/4c454c59cfbbfe0bd3a6f0ce8c067f936b12867d/README.md) · [SKILL.md](https://github.com/danielwh2/sprite-stacking/blob/4c454c59cfbbfe0bd3a6f0ce8c067f936b12867d/skills/sprite-stacking/SKILL.md) · [LICENSE](https://github.com/danielwh2/sprite-stacking/blob/4c454c59cfbbfe0bd3a6f0ce8c067f936b12867d/LICENSE). Not live-tested.
