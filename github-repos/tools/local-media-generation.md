# Image, video and 3D generation

[Catalog](../README.md) · [Video and 3D skill discovery](../skills/video-and-3d.md) · [Document/video analysis](documents-and-video.md)

Saved applications for **task-specific research only**. An application that runs AI models is not automatically an agent skill, an installed tool, or an approved integration. Tool Advisor should assess fit against already available and current alternatives for each task, not preselect this application.

## [WanGP (formerly Wan2GP) — deepbeepmeep](https://github.com/deepbeepmeep/WanGP)

**Library status (2026-11-13):** User-requested optional reference, **not installed, activated, benchmarked or security-approved**. No default Tool Advisor skill or inventory changes. The former repository URL `deepbeepmeep/Wan2GP` redirects to `deepbeepmeep/WanGP`; prefer the latter canonical address.

**Classification:** Local, multi-model generative-media **software / runtime with browser interface, API and MCP interface**, not one generative model and not by itself a Codex/Claude skill. The project currently lists Wan 2.1/2.2, LTX-2 variants, MiniMax H3 and Hunyuan Video for video, alongside image, audio, 3D and interactive-world models. Model compatibility, restrictions and required resources are model- and configuration-specific; upstream's broad model catalog does not prove all combinations work on a user's device.

**Why consider it:** Run compatible video/image models **on the user's own GPU**, potentially avoiding recurring cloud-per-generation charges. Compare to cloud services when video quality, speed, cloud model availability or convenience dominates; compare with other local generative runners when local control, privacy and repeated generation matters. WanGP exposes an MCP interface for agent automation, but that **does not mean installing the app automatically installs a skill or connects it to Claude Code/Codex**. Separate host configuration, network exposure checks and genuine end-to-end validation are required.

**Hardware and setup:** Official documentation claims *selected* configurations/models can run with as little as **4 GB VRAM** and lists GTX 10xx / RTX 20xx+ NVIDIA generations plus specified AMD RDNA generations. This is **not** a universal minimum for every video model, quality setting or workflow. Large videos/model weights can need substantially more GPU VRAM, system RAM, disk storage and time. Verify the actual GPU first (`nvidia-smi --query-gpu=name,memory.total --format=csv` on NVIDIA systems), then the chosen model's exact resources. Very old/2 GB GPUs are not implied to be supported by the 4 GB headline. On Windows the author supplies an experimental guided **WanGP Manager** and `scripts/install.bat` / `scripts/run.bat`; scripts can install Python, Git, PyTorch and other binaries/packages. The manual installation instructions distinguish CUDA/driver/PyTorch combinations. **Not zero-configuration or universally plug-and-play.**

**Security / privacy / costs:** Local inference ordinarily avoids sending generation inputs to a cloud inference provider, but the application includes optional network/model downloads, optional agent/web features, local APIs and an MCP interface: confirm endpoint binding, permissions, remote use, enabled add-ons, model-provenance and dependencies before use. The installer script contains optional PowerShell download-and-execute setup paths for dependencies; do **not** run it automatically just because this repo is in the library. SkillSpector is a skill-focused scan, **not** a complete malware/supply-chain audit of Python packages, GPU drivers, model weights or executable installers. Local software has no per-generation cloud API fee when fully local; GPU hardware, power, disk, and any explicitly selected remote services may cost money.

**Licence — important distinction:** [WanGP Community License 2.0](https://github.com/deepbeepmeep/WanGP/blob/c8d47da27023476777a0874300bbc9a4126acca6/LICENSE.txt) is a **custom, source-available licence**, not standard MIT/Apache or assumed unrestricted open source. Its summary permits free local personal/work use and use/sale of generated outputs subject to applicable terms; it restricts selling/repackaging WanGP or offering paid hosted/API/SaaS access without a separate agreement. Third-party model weights/code have **their own licences**. Review full binding terms before commercial redistribution, service operation or use of third-party outputs.

**Alternatives and overlap:** [Open Generative AI](#open-generative-ai--anil-matcha) can use WanGP as its local engine. Other already-cataloged video tools include [Hyperframes](../skills/video-and-3d.md#hyperframes) for code-driven motion-graphics rendering and [Watch](documents-and-video.md#watch-claude-video) for *analysis* of existing footage; neither is a drop-in local diffusion video model runner. Avoid conflating generation, editing and analysis capabilities.

**Evidence:** Official [README](https://github.com/deepbeepmeep/WanGP/blob/c8d47da27023476777a0874300bbc9a4126acca6/README.md) · [Manual Windows/Linux installation guidance](https://github.com/deepbeepmeep/WanGP/blob/c8d47da27023476777a0874300bbc9a4126acca6/docs/INSTALLATION.md) · [Windows installer script](https://github.com/deepbeepmeep/WanGP/blob/c8d47da27023476777a0874300bbc9a4126acca6/scripts/install.bat) · [WanGP Community License 2.0](https://github.com/deepbeepmeep/WanGP/blob/c8d47da27023476777a0874300bbc9a4126acca6/LICENSE.txt). Source head verified at commit `c8d47da27023476777a0874300bbc9a4126acca6` dated 2026-11-12. No local benchmark or device compatibility test performed.

**Discovery aliases:** WanGP; Wan2GP; Wan GP; wangp; local AI video generation; local image-to-video; low VRAM; Wan 2.2; LTX video; WanGP MCP.

## [Open Generative AI — Anil-matcha](https://github.com/Anil-matcha/Open-Generative-AI)

**Status:** noted while checking WanGP (13 November 2026); not installed, and its code and privacy were not reviewed. Its GitHub page was checked again on 25 December 2026 at `55dc2d8a90f77de130bd0c3795feb5be257e2fbd`.

Self-hosted image and video generation app, MIT licence. It can use WanGP/Wan2GP as a separately installed *local* inference backend, and it also provides a distinct MuAPI-based cloud path that may consume paid credits. Its page advertises no content filters.

## [Agnes Video Generator — lcy362](https://github.com/lcy362/agnes-video-generator)

**Library status (2026-12-20):** User-saved optional reference, **not installed, run or security-approved**. Catalog only; no inventory or Tool Advisor change.

**Classification:** Self-hosted **web application** (Python service with a browser UI, also shipped as Docker image and the `free-short-video` npm package), **not a skill and not local AI**. The app runs on a normal PC, but all AI generation happens in the cloud through Agnes AI's API (`agnes-video-2.5-flash`). A separate companion skill, [`agnes-video`](https://github.com/lcy362/agnes-video-generator-skills), drives the app from an agent; it is not reviewed here.

**What it does:** Text-to-video and image-to-video clips of 4–12 s at 720p, and multi-shot "stories" (1–30 shots) with AI script writing, free text-to-speech narration and word-level subtitles. Six task types, up to 8 reference images, checkpoint resume and a 22-language UI. A hosted Web Version also exists at the author's site.

**Why consider it:** Short AI videos with narration and subtitles without a GPU or a paid subscription, according to the project. Unlike [WanGP](#wangp-formerly-wan2gp--deepbeepmeep), it does not need a strong GPU, but prompts and images go to a cloud provider.

**Cautions (from the README, not tested):**
- "Free" depends on Agnes AI keeping its free API tier; needs a free Agnes AI API key. Limits, quality and data terms of Agnes AI were not checked.
- Since v8.3.0 the app promotes a paid multi-model gateway (Infistar) through the author's referral link. Paid providers are optional; the free path is said to stay the default.
- The companion skill's bootstrap installs and starts a service on `localhost:8765` under `~/.agnes-video`. Any install of that skill goes through the SkillSpector workflow; do not run its bootstrap directly.
- Single-author project; the README contains heavy SEO text and the star count (about 1,080) was not judged.

**Licence:** MIT for this repository. Generated video terms depend on Agnes AI (or any paid provider chosen).

**Overlap:** Code-drawn video skills ([Lemo-Opuscar](../skills/video-and-3d.md), Hyperframes, Remotion) render animation from code, not diffusion video. Higgsfield (already connected as an MCP connector) covers cloud AI video generation with paid credits.

**Evidence:** [README at `4b46af2`](https://github.com/lcy362/agnes-video-generator/blob/4b46af228b96d2f16a112f296f7a5121c3032a57/README.md) · [LICENSE](https://github.com/lcy362/agnes-video-generator/blob/4b46af228b96d2f16a112f296f7a5121c3032a57/LICENSE). Head commit `4b46af228b96d2f16a112f296f7a5121c3032a57` dated 2026-12-18 (README states v8.3.0, 2026-12-10). Only the README and repository metadata were read; no code audit or trial.

**Discovery aliases:** Agnes Video; agnes-video-generator; free-short-video; FreeShortVideo Studio; free AI video generator; text-to-video; image-to-video; narrated short video; Agnes AI.

## [TRELLIS — Microsoft](https://github.com/microsoft/TRELLIS)

**Library status (2026-12-20):** Seen in an Instagram reel ("Claude as a 3D studio": Blender MCP, Poly Haven, TRELLIS, Mixamo, Three.js). Catalog only; **not installed, run or security-approved**. No inventory or Tool Advisor change.

**Classification:** Open **image-to-3D and text-to-3D model** with Python inference code and a Gradio demo. Not a skill or MCP server. The newer [TRELLIS.2](https://github.com/microsoft/TRELLIS.2) (4B parameters) is image-to-3D with higher detail.

**What it does:** Turns one image (or a text prompt) into a 3D asset, exported as a mesh, 3D Gaussians or radiance field. The reel uses it to make a model from one picture and then place it in a Blender scene.

**Hardware:** The README says it is tested only on Linux; Windows setup is "not fully tested". TRELLIS needs an NVIDIA GPU with at least 16 GB VRAM; TRELLIS.2 needs at least 24 GB. Bryan's windows-local PC has a GTX 950M with 2 GB VRAM (checked 2026-12-20), so local runs are not possible there. The Hugging Face demos ([TRELLIS](https://huggingface.co/spaces/Microsoft/TRELLIS), [TRELLIS.2](https://huggingface.co/spaces/microsoft/TRELLIS.2)) need no install, but uploaded images go to Hugging Face.

**Overlap:** [Hunyuan3D](https://github.com/Tencent-Hunyuan/Hunyuan3D-2) is already in the reel catalogue for the same job. MCP for Blender can call hosted 3D generators (its README names Meshy, Tripo, Hyper3D Rodin and Hunyuan3D, with their own accounts or credits) and has Poly Haven assets built in, so two of the reel's five tools are one install. Higgsfield (connected) has a `generate_3d` tool with paid credits.

**Licence:** MIT for both repositories. Model weights on Hugging Face carry their own terms; not checked.

**Evidence:** [TRELLIS README](https://github.com/microsoft/TRELLIS/blob/193e0502b5cb3eb5997ec457d5340e95d09b158e/README.md) at head `193e0502b5cb3eb5997ec457d5340e95d09b158e` (2026-10-27) · [TRELLIS.2 README](https://github.com/microsoft/TRELLIS.2/blob/75fbf0183001ed9876c8dbb35de6b68552ee08bd/README.md) at head `75fbf0183001ed9876c8dbb35de6b68552ee08bd` (2026-06-05). README requirement sections and repository metadata only; no code audit or trial.

**Discovery aliases:** TRELLIS; TRELLIS.2; Microsoft TRELLIS; structured 3D latents; image to 3D; text to 3D; one photo to 3D model; 3D asset generation.

## [kkoppenhaver/cc-nano-banana](https://github.com/kkoppenhaver/cc-nano-banana)

Generate and edit images (icons, diagrams, patterns, photo restoration) through Google's Gemini CLI and its nanobanana extension.

Added at the user's request on 12 December 2026 for library discovery only. Not downloaded, scanned or installed; source reading only. Single MIT-licensed skill (SKILL.md, README, LICENSE; 394 stars, last push 20 May 2026). It is a wrapper: it needs the Gemini CLI, the `gemini-cli-extensions/nanobanana` extension (Apache-2.0, 1,147 stars, last push 25 June 2026) and a Gemini API key. Images cost about $0.04 each on the default model, and prompts and edited photos go to Google. The Gemini CLI, the extension and the key were not present on windows-local when checked.

**Security and next evaluation:** The skill tells the agent to always run `gemini --yolo` (auto-approves every Gemini tool action) under `allowed-tools: Bash(gemini:*)`. Its description claims "REQUIRED for all image generation" and forbids other image methods, so it would take over every image request. The README sets `NANOBANANA_GEMINI_API_KEY` but the skill checks `GEMINI_API_KEY`. Before any install: stage and scan the exact revision, reword the trigger, drop or confine `--yolo`, fix the key variable, and ask in chat before installing the CLI and extension.

Last checked revision: `3b136993b1218c3f3bb5d1489b3c1ecb441dc842`. [README](https://github.com/kkoppenhaver/cc-nano-banana/blob/3b136993b1218c3f3bb5d1489b3c1ecb441dc842/README.md) · [Skill instructions](https://github.com/kkoppenhaver/cc-nano-banana/blob/3b136993b1218c3f3bb5d1489b3c1ecb441dc842/SKILL.md) · [License](https://github.com/kkoppenhaver/cc-nano-banana/blob/3b136993b1218c3f3bb5d1489b3c1ecb441dc842/LICENSE)
