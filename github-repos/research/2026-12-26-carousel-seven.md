# Seven projects from a "sell it with Claude" carousel, 26 December

[Catalog](../README.md)

Catalog only: none of these was downloaded, run, installed or security-audited for this note. Facts come from each repository on 2026-12-26. The carousel's prices and business claims are unsupported and are not repeated as facts. A system built for a client should be planned with its own paid model billing, not a personal subscription. The seventh project, Firecrawl, is already saved in [Nine projects](2026-11-08-nine-projects.md); its latest release on 2026-12-26 was v2.11.0 (2026-06-19).

## [Pipecat — pipecat-ai](https://github.com/pipecat-ai/pipecat)

**Checked (2026-12-26):** latest release v1.19.0 (2026-12-18); revision `7d96b511273d93a84ba1a1c762a89ea3a70477e1`; BSD-2-Clause.

**Use:** Python framework for voice agents, with telephony examples (Twilio, Telnyx) and an Anthropic model service.

**Limits:** A framework, not a ready receptionist: phone number, speech-to-text, speech output and calendar booking must be connected and are billed by their providers.

## [Cline — cline](https://github.com/cline/cline)

**Checked (2026-12-26):** latest release v4.1.30 (2026-12-16); revision `9989d14323e87ca176c90916100e9437751b9129`; Apache-2.0.

**Use:** Coding agent in an editor, terminal or desktop app. It edits files and runs commands; it does not take over the keyboard. Has a Claude Code provider that uses a Claude Pro or Max subscription ([docs](https://github.com/cline/cline/blob/main/docs/provider-config/anthropic.mdx)).

**Limits:** Same job as Claude Code, which is already in use.

## [Postiz — gitroomhq](https://github.com/gitroomhq/postiz-app)

**Checked (2026-12-26):** latest release v2.31.0 (2026-12-23); revision `326cae9e8efc97794a8d75a42301b92425e0de50`; AGPL-3.0.

**Use:** Social media scheduling and publishing, hosted or self-hosted.

**Limits:** Self-hosting needs Docker or a server, a database and a developer app for each social platform; built-in AI features need your own OpenAI or other provider keys.

## [AnythingLLM — Mintplex-Labs](https://github.com/Mintplex-Labs/anything-llm)

**Checked (2026-12-26):** latest release v1.21.0 (2026-12-11); revision `14df84ade8d8e830a5f1b15e99245c87d312e586`; MIT.

**Use:** Chat over your own documents with cloud (including Anthropic) or local models; desktop app for Windows.

**Limits:** Multi-user access and permissions are in the Docker version only, so a team assistant is more than a desktop install.

## [CrewAI — crewAIInc](https://github.com/crewAIInc/crewAI)

**Checked (2026-12-26):** latest release 1.15.54 (2026-12-19); revision `d5bde8b3e464faf44c47bf07a30d6aed84b31ff2`; MIT.

**Use:** Python framework for several agents with roles that pass work to each other.

**Limits:** Needs code and a paid model API key or a local model. Overlaps the subagents in Claude Code.

## [Browser Use — browser-use](https://github.com/browser-use/browser-use)

**Checked (2026-12-26):** latest release 1.0.12 (2026-12-08); revision `9eee74e3a830a59669f2e5a0cb1212a02389196d`; MIT.

**Use:** Gives an agent a browser, as a Python library or as a command for Claude Code and Codex. Also sold as a cloud service.

**Limits:** Anonymous telemetry is on unless turned off. Overlaps Claude in Chrome and the built-in browser.
