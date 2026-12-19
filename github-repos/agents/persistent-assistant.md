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

**Status:** Saved from a user-supplied [Reel](https://www.instagram.com/reel/DhEWUn2BH34/), checked 2026-12-19 at `997ff412572217bbee62c4a698f50a8ea821abe8`. Repository created 2026-11-28; about 1,580 stars and 260 forks. Catalog only; not installed, scanned or enabled.

**Use:** Hands-free PC control by voice: "Ultron" wake word, open/close apps, volume, brightness, lock, reminders, Google Calendar, Gmail read and draft, "what's on my screen", web search, morning brief, and Telegram voice notes. A newer "Pilot" mode moves the mouse and types for you.

**Overlap:** OpenJarvis itself and Jarvis for Claude Code (adewaskar/jarvis). Claude already covers Gmail, calendar and computer use in this setup; the new part is the always-listening voice front end.

**Prerequisites:** Windows 10/11, Python 3.11–3.13, uv, Node.js 22+, a microphone; optional Rust. Free NVIDIA (`NVIDIA_API_KEY`) and OpenRouter keys through OmniRoute, or a local Ollama model (README targets a 4 GB GPU; this PC has 2 GB). Gmail needs a Google app password stored in a local file; Telegram needs a bot token.

**Cautions:** Its SECURITY-ASSESSMENT.md is the author's own review, not an independent audit. It says analytics, leaderboard and update pings inherited from OpenJarvis were turned off. Chat and tool results go to the cloud model unless you run Ollama only. Voice ID stops the TV or guests, not a determined attacker. A Gmail app password gives full mailbox access, and Pilot mode controls the whole desktop. Free model tiers are rate-limited.

[Reviewed snapshot](https://github.com/codeWithNitish01/OpenUltron/tree/997ff412572217bbee62c4a698f50a8ea821abe8) · [README.md](https://github.com/codeWithNitish01/OpenUltron/blob/997ff412572217bbee62c4a698f50a8ea821abe8/README.md) · Not live-tested.
