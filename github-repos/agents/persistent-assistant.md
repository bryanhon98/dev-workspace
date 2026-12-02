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
