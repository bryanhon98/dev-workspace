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

**Overlap:** [Teardown](#elvarofficialteardown) also makes interactive 3D cutaways and exploded views; compare the two on the same subject before choosing. Archify covers architecture diagrams.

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

## [FFmpeg Skill — kajisho5](https://github.com/kajisho5/ffmpeg-skill)

Edits your own video and audio files locally: cut, join, remove silence, caption, reframe to vertical, fix loudness and export for each platform.

**Status:** Saved from a user-supplied QAMap image of 15 video repositories, checked 2026-12-18 at `738ed63beeaa54e8769c7e771afd0d796ee2ab27`. Catalog only; not installed, scanned or enabled.

**Distinct job:** 41 Python tools around FFmpeg that probe the file, edit it and then check the result. Useful for real footage, where the code-animation skills do not help. Has an optional MCP server and a local review page.

**Overlap:** Watch only reads videos; this one edits them. Ghost Editor and Claude Shorts (AgriciDaniel) are complete reel pipelines, while this is a general editing toolbox.

**Prerequisites and cautions:** MIT. Needs Python 3.10+ and FFmpeg; no API key. By its own security page, scripts open no network connection, but optional speech engines download models. `npx ffmpeg-skill setup` copies the skill into every agent it finds and may install FFmpeg, so do not use it here; install only through the reviewed workflow.

**Evidence:** [README.md](https://github.com/kajisho5/ffmpeg-skill/blob/738ed63beeaa54e8769c7e771afd0d796ee2ab27/README.md) · [SKILL.md](https://github.com/kajisho5/ffmpeg-skill/blob/738ed63beeaa54e8769c7e771afd0d796ee2ab27/skills/ffmpeg-skill/SKILL.md) · [SECURITY.md](https://github.com/kajisho5/ffmpeg-skill/blob/738ed63beeaa54e8769c7e771afd0d796ee2ab27/SECURITY.md) · [LICENSE](https://github.com/kajisho5/ffmpeg-skill/blob/738ed63beeaa54e8769c7e771afd0d796ee2ab27/LICENSE). Not live-tested.

## [Ghost Editor — kurbaitaev](https://github.com/kurbaitaev/ghost-editor)

Turns a raw talking-head recording into a finished vertical reel in one of 21 visual styles.

**Status:** Saved from a user-supplied QAMap image of 15 video repositories, checked 2026-12-18 at `3f0fd7dd32f78b1d75542fbc7d3ff9e673b5c130`. Catalog only; not installed, scanned or enabled.

**Distinct job:** Removes mistakes from the take, then adds captions, B-roll and a full style. It can also imitate a reference reel.

**Overlap:** Claude Shorts (AgriciDaniel) picks clips from a long video; this one polishes one take. Several recipes carry Lemo-Opuscar licence files.

**Prerequisites and cautions:** MIT, with separate licences for some recipes and fonts. Made for Apple silicon Macs. The Windows 10/11 version is a community port not run on Windows since v0.3.0, so it is a poor fit for this PC until retested. About 4 GB of disk. The optional B-roll check sends frames to Google; the explainer narrator needs an ElevenLabs key; optional publishing uses the third-party service Zernio.

**Evidence:** [README.md](https://github.com/kurbaitaev/ghost-editor/blob/3f0fd7dd32f78b1d75542fbc7d3ff9e673b5c130/README.md) · [SKILL.md](https://github.com/kurbaitaev/ghost-editor/blob/3f0fd7dd32f78b1d75542fbc7d3ff9e673b5c130/SKILL.md) · [INSTALL.md](https://github.com/kurbaitaev/ghost-editor/blob/3f0fd7dd32f78b1d75542fbc7d3ff9e673b5c130/docs/INSTALL.md) · [LICENSE](https://github.com/kurbaitaev/ghost-editor/blob/3f0fd7dd32f78b1d75542fbc7d3ff9e673b5c130/LICENSE). Not live-tested.

## [Claude Shorts — AgriciDaniel](https://github.com/AgriciDaniel/claude-shorts)

Cuts a long video, talk or podcast into vertical shorts with animated captions.

**Status:** Saved from a user-supplied QAMap image of 15 video repositories, checked 2026-12-18 at `a369fad9d84287edbb8fa3ab515f268e770f683b`. Catalog only; not installed, scanned or enabled.

**Distinct job:** Transcribes the video, scores 8-12 possible clips, lets you choose, then crops and renders them. Follows the mouse cursor in screen recordings.

**Overlap:** Different project from Claude Shorts Skills (fahniazz), which animates new cartoon stories. The installed `ig-repurpose` skill plans text and scripts from a long asset but does not cut video.

**Prerequisites and cautions:** MIT, but it renders with Remotion, which has its own licence. On Windows it needs WSL 2. Installs PyTorch, faster-whisper and other packages; an NVIDIA GPU is recommended. Last pushed July 2026.

**Evidence:** [README.md](https://github.com/AgriciDaniel/claude-shorts/blob/a369fad9d84287edbb8fa3ab515f268e770f683b/README.md) · [SKILL.md](https://github.com/AgriciDaniel/claude-shorts/blob/a369fad9d84287edbb8fa3ab515f268e770f683b/SKILL.md) · [LICENSE](https://github.com/AgriciDaniel/claude-shorts/blob/a369fad9d84287edbb8fa3ab515f268e770f683b/LICENSE). Not live-tested.

## [Motion Skills — iart.ai](https://github.com/iart-ai/motion-skills)

Skills for code-made motion graphics: explainers, animated charts, lower thirds, launch videos and Remotion video.

**Status:** Saved from a user-supplied QAMap image of 15 video repositories, checked 2026-12-18 at `eaa73411fc299ef205c89ada88f0d74f018378d1`. Catalog only; not installed, scanned or enabled.

**Distinct job:** Gives separate skills for common video jobs, so one can be chosen alone, such as `animated-infographic` or `lower-thirds`.

**Overlap:** Hyperframes and Remotion are the engines; these are instructions on top. Lemo-Opuscar (installed on Claude) already covers styled short films and explainers.

**Prerequisites and cautions:** MIT. The image says 56 skills, but this repository installs 10 core skills; the rest are in other packs. The README also promotes the paid iArt service; its MCP needs a paid plan and an API key, and the skills do not depend on that plan according to the README.

**Evidence:** [README.md](https://github.com/iart-ai/motion-skills/blob/eaa73411fc299ef205c89ada88f0d74f018378d1/README.md) · [SKILL.md](https://github.com/iart-ai/motion-skills/blob/eaa73411fc299ef205c89ada88f0d74f018378d1/skills/explainer-video/SKILL.md) · [LICENSE](https://github.com/iart-ai/motion-skills/blob/eaa73411fc299ef205c89ada88f0d74f018378d1/LICENSE). Not live-tested.

## [Motion Graphics — Barty-Bart](https://github.com/Barty-Bart/motion-graphics)

Six single-job video skills: B-roll timed to your words, background separation, three explainer styles and timed sound effects.

**Status:** Saved from a user-supplied QAMap image of 15 video repositories, checked 2026-12-18 at `3d83d987d658601d8a1269eb691622bdcd427335`. Catalog only; not installed, scanned or enabled.

**Distinct job:** `motion-broll` takes a video and its transcript and makes matching animated clips. `object-separation` cuts out a person or product locally. `sound-effects` adds real recorded sounds.

**Overlap:** Narrower than Motion Skills (iart.ai). `object-separation` and `sound-effects` have no close match in this catalog.

**Prerequisites and cautions:** MIT; included sounds are CC0 and fonts use the Open Font License. `motion-broll` needs Node 18+, Python 3 and FFmpeg and installs Playwright with Chromium. `object-separation` supports Windows and 8 GB RAM, but is slow without a GPU (about 5 seconds per frame by its own README). The README promotes a course.

**Evidence:** [README.md](https://github.com/Barty-Bart/motion-graphics/blob/3d83d987d658601d8a1269eb691622bdcd427335/README.md) · [README.md](https://github.com/Barty-Bart/motion-graphics/blob/3d83d987d658601d8a1269eb691622bdcd427335/skills/motion-broll/README.md) · [README.md](https://github.com/Barty-Bart/motion-graphics/blob/3d83d987d658601d8a1269eb691622bdcd427335/skills/object-separation/README.md) · [LICENSE](https://github.com/Barty-Bart/motion-graphics/blob/3d83d987d658601d8a1269eb691622bdcd427335/LICENSE). Not live-tested.

## [Remotion — official framework](https://github.com/remotion-dev/remotion)

Framework that makes videos from React components, frame by frame; good for data-driven or repeated videos.

**Status:** Saved from a user-supplied QAMap image of 15 video repositories, checked 2026-12-18 at `14a29e59b1deebfddb1797707006d5371654b882`. Catalog only; not installed, scanned or enabled.

**Distinct job:** The render engine that several saved video skills use. Official agent skills are in [remotion-dev/skills](https://github.com/remotion-dev/skills/tree/5aa7ec5dea3e3f8dcb97345393b05a4f43648e1a) (14 skills, including captions, rendering and best practices).

**Overlap:** Hyperframes does a similar job with plain HTML and an Apache-2.0 licence. Choose one engine per project.

**Prerequisites and cautions:** Not plain open source: free for individuals, non-profits and for-profit companies of up to 3 people; larger companies need a paid licence. GitHub detects no licence file for the separate skills repository. Needs Node and a React project.

**Evidence:** [README.md](https://github.com/remotion-dev/remotion/blob/14a29e59b1deebfddb1797707006d5371654b882/README.md) · [LICENSE.md](https://github.com/remotion-dev/remotion/blob/14a29e59b1deebfddb1797707006d5371654b882/LICENSE.md). Not live-tested.

## [Explainer Video — doorlessai](https://github.com/doorlessai/explainer-video)

Makes 1080p explainer videos from code (Three.js and Canvas), using 132 ready-made style templates, many modelled on known YouTube channels.

**Status:** Saved from a user-supplied GitHub link, checked 2026-12-18 at `ceeea8fd35496b102381beea4924c22fc4d66b53`. Catalog only; not installed, scanned or enabled.

**Distinct job:** Pick a channel-like style, then get a landscape or vertical MP4 with voice, captions and sound effects. It checks for clipped or overlapping text before rendering.

**Overlap:** High with Lemo-Opuscar (installed on Claude), which also makes styled films and explainers in code. Hyperframes and Remotion are general engines; Motion Skills (iart.ai) is also close.

**Prerequisites and cautions:** MIT. Needs Node, Python, FFmpeg and Chrome/Chromium. Its SKILL.md tells the agent to recommend two paid partner services through tracked links, including a tip on the first finished video. If only the skill folder is installed, the first run clones the unpinned main branch and runs `npm install`, so a scan of the skill folder would not cover the engine. The optional partner voice service needs an API key and is billed. Repository created 6 December 2026; nearly all commits are by one person. The styles imitate real channels, so avoid their names, logos and characters in published work.

**Evidence:** [README.md](https://github.com/doorlessai/explainer-video/blob/ceeea8fd35496b102381beea4924c22fc4d66b53/README.md) · [SKILL.md](https://github.com/doorlessai/explainer-video/blob/ceeea8fd35496b102381beea4924c22fc4d66b53/skills/explainer-video/SKILL.md) · [package.json](https://github.com/doorlessai/explainer-video/blob/ceeea8fd35496b102381beea4924c22fc4d66b53/package.json) · [LICENSE](https://github.com/doorlessai/explainer-video/blob/ceeea8fd35496b102381beea4924c22fc4d66b53/LICENSE). Not live-tested.

## [Earshot](https://github.com/Leonxlnx/earshot)

Makes sound effects from a plain-words request by rendering them in code, from a catalogue of 922 designs. It can also build missing sounds from recorded parts and describe an audio file for an agent that cannot hear.

**Status:** Saved from a user-shared reel, checked 2026-12-24 at `613c86743cc912c1dbbbf7a8c54ac472184b5b05`. Catalog only; not installed, scanned or enabled.

**Distinct job:** Sound effects for interfaces, games and films on the local CPU. Ships a command line, a Python package, an MCP server, a Claude Code plugin and two agent skills.

**Overlap:** Lemo-Opuscar (installed on Claude) and Explainer Video add sound to their own films. Earshot is a sound tool that any project can call.

**Prerequisites and cautions:** Python 3.10 or newer; about 350 MB for the base install; ffmpeg for formats other than WAV and FLAC. Listening is an optional extra that downloads about 1.1 GB of models. The optional `llm` extra uses your own Gemini API key. Install from GitHub: the README says the `earshot` name on PyPI belongs to another project.

**Evidence:** [README.md](https://github.com/Leonxlnx/earshot/blob/613c86743cc912c1dbbbf7a8c54ac472184b5b05/README.md). Not live-tested.

## [elvarofficial/teardown](https://github.com/elvarofficial/teardown)

User-saved on 3 November 2026 for library discovery only. Not installed, scanned or activated; refresh the source and scan before any install. [Source assessment](../../knowledge/decisions/2026-11-03-four-popular-capability-candidates.json).

Interactive 3D mechanical simulators, cutaways, exploded views and recorded explainers.

Specialist for interactive machine simulations, cutaways and recorded explainers. Bundled Three.js runtime/build/capture/sound; Node20+, Playwright Chromium, optional ffmpeg/Python. Not a turnkey cloth/book-scroll specialist. Fixed1600x900 overlay and prescribed pale studio style may need explicit adaptation for responsive product sites.

Last checked revision: `a91262ac1109051e014662d42ecb0b7bc1f113b1`. [README](https://github.com/elvarofficial/teardown/blob/a91262ac1109051e014662d42ecb0b7bc1f113b1/README.md) · [Skill instructions](https://github.com/elvarofficial/teardown/blob/a91262ac1109051e014662d42ecb0b7bc1f113b1/SKILL.md)

## Also in the QAMap image

Checked 2026-12-18. Already saved: Three.js Skills, Hyperframes and Awesome Claude Video Skills (above). Not saved as options:

- **yt-dlp and OpenAI Whisper:** real and widely used, but Watch already uses yt-dlp and runs local speech-to-text through WhisperX.
- **ychoi-kr/claude-ffmpeg-skill:** recipe text only, unchanged since October 2025. Its own README says Claude can handle common FFmpeg tasks without it.
- **Three.js Claude Skill Package:** the Impertio-Studio name now redirects to FreekHeijting. Covers Three.js r160+; the saved Three.js Skills target a newer release.
- **mattypark/Motion-graphics-skill:** no licence found. Its commits are by Miftahul Islam Efaz, and its install commands point to that author's repository, which returned 404. Do not run those commands: whoever controls that name decides what gets installed.
- **LPengYang/MotionClone:** 2024-25 research code for AI video models, not a Claude skill. No licence found; last pushed June 2025.
