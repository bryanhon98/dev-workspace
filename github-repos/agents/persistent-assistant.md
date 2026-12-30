# Separate assistant runtimes

[Catalog](../README.md) · [Full evidence register](../reviews.json)

Research options, not installation approvals. Use only the selected capability when needed; no blanket activation is recommended.

## [Hermes Agent](https://github.com/NousResearch/hermes-agent)

Optional separate assistant for persistent messaging and scheduled workflows, when those needs extend beyond your Codex sessions.

Not part of default Codex setup. Its opt-in Codex runtime lacks some native Hermes memory/delegation callbacks, and cron on that runtime is documented as not specifically tested. A second runtime adds its own state, permissions and upkeep.

**Cost and license:** MIT. Model inference, optional tool providers, hosting and messaging infrastructure have separate costs; advertised cheap VPS examples are not an all-inclusive price.

[Reviewed snapshot](https://github.com/NousResearch/hermes-agent/tree/8f817911723e3ec13e7f47fc022fdcc9e2149354) · [Source](https://github.com/NousResearch/hermes-agent/blob/8f817911723e3ec13e7f47fc022fdcc9e2149354/README.md) · [Additional evidence](https://github.com/NousResearch/hermes-agent/issues/41385)

## [OpenJarvis](https://github.com/open-jarvis/OpenJarvis)

- **Observed:** 2026-12-03; upstream commit `9acb08edb8cf6bf20e24682e384f3fb2cfc5e065` (2026-12-02). [README at revision](https://github.com/open-jarvis/OpenJarvis/blob/9acb08edb8cf6bf20e24682e384f3fb2cfc5e065/README.md); README blob `c1f03729bd7e32d735a8e5b261f5da090748398e` matched the fetched default-branch README.
- **Purpose/use case:** Stanford local-first personal AI application/framework; voice conversation and spoken morning briefings from connected email/calendar/news. Apache-2.0. This is application software, not a Codex skill.
- **Overlap:** Separate assistant runtime overlapping Hermes and OpenClaw; more directly oriented to local inference and daily briefings. Not needed for ordinary Codex work.
- **Prerequisites:** Python 3.11+, model runtime such as Ollama and adequate hardware; source browser UI needs Node.js 22+. README documents native Windows and desktop installers. Google email/calendar requires account authorization and connector setup; voice requires a configured speech backend and may incur provider costs. Local-first does not prove all data stays local.
- **Evidence:** [Voice mode](https://open-jarvis.github.io/OpenJarvis/user-guide/chat-simple/), [morning digest](https://open-jarvis.github.io/OpenJarvis/user-guide/morning-digest/). Simple-chat preset has no tools; email requires the appropriate agent/connector configuration.
- **Status:** Documentation research only; no installation, execution, SkillSpector scan, security approval or device compatibility test. Not added to inventory or default baseline.

## [OpenUltron — codeWithNitish01](https://github.com/codeWithNitish01/OpenUltron)

**Type:** Windows voice-assistant application built on a copy of OpenJarvis (above). Not a GitHub fork; it keeps the `openjarvis` import name so upstream changes can merge. Not a Claude skill.

**Status:** Saved from a user-supplied [Reel](https://www.instagram.com/reel/DhEWUn2BH34/), checked 2026-12-19 at `997ff412572217bbee62c4a698f50a8ea821abe8`. Repository created 2026-11-28; about 1,580 stars and 260 forks. In use on windows-2 since 2026-12-30 (`881ddba9`), running on the PC itself. **To install it, follow [the setup to use](../../apps/openultron/README.md)**; an older cloud-model setup is still on windows-local. Latest release when checked on 2026-12-31: v1.1.0 (2026-12-13), and main was still at `881ddba9`.

**Use:** Hands-free PC control by voice: "Ultron" wake word, open/close apps, volume, brightness, lock, reminders, Google Calendar, Gmail read and draft, "what's on my screen", web search, morning brief, and Telegram voice notes. A newer "Pilot" mode moves the mouse and types for you.

**Overlap:** OpenJarvis itself and Jarvis for Claude Code (adewaskar/jarvis). Claude already covers Gmail, calendar and computer use in this setup; the new part is the always-listening voice front end.

**Prerequisites:** Windows 10/11, Python 3.11–3.13, uv, Node.js 22+, a microphone; optional Rust. Free NVIDIA (`NVIDIA_API_KEY`) and OpenRouter keys through OmniRoute, or a local Ollama model (README targets a 4 GB GPU; this PC has 2 GB). Gmail needs a Google app password stored in a local file; Telegram needs a bot token.

**Cautions:** Its SECURITY-ASSESSMENT.md is the author's own review, not an independent audit. It says analytics, leaderboard and update pings inherited from OpenJarvis were turned off. Chat and tool results go to the cloud model unless you run Ollama only. Voice ID stops the TV or guests, not a determined attacker. A Gmail app password gives full mailbox access, and Pilot mode controls the whole desktop. Free model tiers are rate-limited.

[Reviewed snapshot](https://github.com/codeWithNitish01/OpenUltron/tree/997ff412572217bbee62c4a698f50a8ea821abe8) · [README.md](https://github.com/codeWithNitish01/OpenUltron/blob/997ff412572217bbee62c4a698f50a8ea821abe8/README.md)

## [Opensky — saadkamal](https://github.com/saadkamal/opensky)

**Status (2026-12-26):** Catalog-only desktop application; not a skill. Not downloaded, run, installed or security-audited. Documentation checked at `de2104444095c236d6ec051f43c96733fe87d153`; latest release 0.9.15 (2026-12-25). MIT.

**Use:** Control a computer by voice or text on macOS, Windows or Linux: open apps and websites, click, scroll and type. Asks before it sends, buys, deletes, moves or records. Uses a ChatGPT sign-in (including an existing Codex one), an API key, a compatible server or a local model (1.9 GB download). Same job as Freefall and [Hover](../tools/desktop-monitoring.md).

**Windows:** Installer is described as signed and speech recognition is included. On Windows 10 the pointer blinks, and a Windows 10 voice failure reported on 0.9.9 is not confirmed fixed ([#611](https://github.com/saadkamal/opensky/issues/611)). Not live-tested.

**Claude:** No Claude sign-in route. A Claude Code connection is an open, unmerged pull request ([#790](https://github.com/saadkamal/opensky/pull/790)); Claude otherwise needs a paid API or gateway key.

**Cautions:** Updates itself daily and installs on quit (can be turned off), so a reviewed version does not stay fixed. Screenshots go to the chosen cloud model unless a local one is used.

**Sources:** [README](https://github.com/saadkamal/opensky/blob/de2104444095c236d6ec051f43c96733fe87d153/README.md), [commands](https://github.com/saadkamal/opensky/blob/de2104444095c236d6ec051f43c96733fe87d153/docs/commands.md), [releases](https://github.com/saadkamal/opensky/releases).

## [Freefall — walidboulanouar](https://github.com/walidboulanouar/freefall)

**Type:** Voice-and-screen desktop agent ("talk, it clicks"); an open-source alternative to OpenAI Skydive. Not a Claude skill, but it can run as an MCP server (`freefall mcp`) so Claude Code can start tasks through it. In the Windows version 0.3.1 that connection can only look and rehearse, not click ([#1510](https://github.com/walidboulanouar/freefall/issues/1510)); clicking there needs a model key of its own.

**Status:** Saved from a user question on 2026-12-19. Checked again 2026-12-24 at `88520b21c6afdb85ad616d3486ca6cf988a40eeb` (v0.3.1, 2026-12-23). MIT. Created 2026-12-15; about 41,900 stars and 7,000 forks in nine days, unusually fast. Not installed: on hold since 2026-12-24 at Bryan's request, because the Windows version cannot open websites. The flight-finder skill writes short tasks for it (since 4.0.0).

**Use:** Say what you want; it watches the screen and clicks and types. Modes: Dry-run, Background, Drive, and Guide (points and explains, never acts). Simple commands such as "scroll down" or "open Safari" run without a model.

**Overlap:** OpenUltron's Pilot mode and Claude's own computer use. Freefall is screen control first; OpenUltron is a voice assistant with tools (calendar, Gmail, reminders).

**Prerequisites:** Best on macOS 14+ on Apple silicon. Windows (unsigned MSI, administrator prompt) and Linux are previews. Any model that reads pictures: OpenAI, Anthropic, Gemini, OpenRouter, Ollama or another compatible server. The ChatGPT plan route through the Codex CLI does not work on Windows in 0.3.1 ([#282](https://github.com/walidboulanouar/freefall/issues/282)). Optional local Whisper keeps voice on the machine.

**Windows limits (read from the 0.3.1 source and issues, not live-tested):** The installer has no microphone or local speech packages, so it takes typed tasks only. The Start menu entry only shows a plan. Clicking needs `freefall-windows --mode background --private APP`, which works in one app, cannot open apps or links, and refuses Ctrl and Alt shortcuts. The README lists opening a web page for the Mac app only. Windows support for opening apps is in open pull requests ([#616](https://github.com/walidboulanouar/freefall/pull/616), [#1455](https://github.com/walidboulanouar/freefall/pull/1455), [#2656](https://github.com/walidboulanouar/freefall/pull/2656)). A task stops after 6 turns or 120 seconds by default. On Windows 10 22H2, Background mode can fail while the target window is in front ([#2538](https://github.com/walidboulanouar/freefall/issues/2538), open).

**Cautions:** Your screen goes to the chosen cloud model unless you use a local one. It controls the mouse and keyboard; Esc twice stops it. `--private` shares every window of that app, not only one tab. A copied project, `freefall-desktop/freefall`, spread malware ([#2629](https://github.com/walidboulanouar/freefall/issues/2629)): use only the official releases page. The README carries sponsor adverts and offers a `curl | sh` installer. Hosted-model use is billed by the provider.

[Reviewed snapshot](https://github.com/walidboulanouar/freefall/tree/88520b21c6afdb85ad616d3486ca6cf988a40eeb) · [README.md](https://github.com/walidboulanouar/freefall/blob/88520b21c6afdb85ad616d3486ca6cf988a40eeb/README.md) · [Windows guide](https://github.com/walidboulanouar/freefall/blob/88520b21c6afdb85ad616d3486ca6cf988a40eeb/clients/windows/README.md) · Not live-tested.

## [Stardive — DanielOu1208](https://github.com/DanielOu1208/stardive)

**Type:** Voice agent that runs on an iPhone and taps, types and swipes across apps ("Skydive, but on iPhone"). An iOS app, not a Claude skill or MCP server. Not affiliated with OpenAI.

**Status:** Saved from a user mention, checked 2026-12-19 at `9b6167355567ea8e61b223c3ab4e98c788dea256` (beta 2, 2026-12-18). Apache-2.0, Swift. Created 2026-12-16; about 460 stars and 87 forks. Marked experimental. Catalog only; not installed, scanned or enabled.

**Use:** Speak a request; it reads the screen (screenshot plus a numbered element list) and a vision model replies with action lines such as `tap 12` or `open "Maps"`. Starts acting before the sentence ends, can be interrupted by voice, and shows progress and a Stop button in the Dynamic Island. A 3-second countdown precedes detected sends, posts, payments and deletions.

**Overlap:** Freefall and OpenUltron do the same on a computer; Mirroir MCP drives an iPhone from a Mac. Stardive is the only one here that runs on the phone itself.

**Prerequisites:** iPhone on iOS 27+ with Developer Mode, and a Mac with Xcode 27 to sign and install both the app and its on-phone runner (iCTRL, vendored, Apache-2.0); prebuilt IPAs still need signing with your own Apple account. Windows/Linux setup is unverified. A no-Mac route exists on paper (iCTRL README): SideStore installed with iLoader signs both IPAs, and the Developer Disk Image is mounted on the phone with the iCTRL app or StikDebug; but a free Apple ID allows only three sideloaded apps (SideStore + runner + Stardive), leaving no slot for the mounter, and the author has not verified this route end to end. xtool (checked at 1.25.1) provisions only `.appex` extensions, not the runner's nested `.xctest`, so it is not a reliable signer for the runner. API endpoints are hard-coded (OpenRouter, Cerebras, GMI), so a local unified-key gateway cannot be used without rebuilding. The runner must be restarted from the Mac after each phone reboot. Needs an OpenRouter key (default models DeepSeek V4.1 Flash, fallback GPT-6.1 Terra); Soniox optional, Apple Speech otherwise. Keys stay in the iPhone Keychain; no Stardive server or account.

**Cautions:** The model can do anything a finger can, makes mistakes, and on-screen text can mislead it; don't leave it unattended. The runner gives full phone control to anyone holding a paired key. Screenshots, on-screen text and transcripts go to the chosen cloud model; audio goes to the speech provider unless Apple recognises it on-device. iOS shows an "Automation Running" banner and dims the screen; nearby speech counts as instructions; a locked phone is not handled. Provider charges apply. Several same-name lookalike repos exist; this one is the original.

[Reviewed snapshot](https://github.com/DanielOu1208/stardive/tree/9b6167355567ea8e61b223c3ab4e98c788dea256) · [README.md](https://github.com/DanielOu1208/stardive/blob/9b6167355567ea8e61b223c3ab4e98c788dea256/README.md) · Not live-tested.
