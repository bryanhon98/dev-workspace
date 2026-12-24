# Context, image and web MCP tools

[Catalog](../README.md) · [Full evidence register](../reviews.json)

Research options, not installation approvals. Use only the selected capability when needed; no blanket activation is recommended.

## [Context Mode](https://github.com/mksglu/context-mode)

**Type:** plugin (MCP server, hooks and three small skills) for Claude Code, Codex and other agents.

**Status:** optional, not now; not installed. Reviewed 2026-12-16 at v2.2.20 and later source.

Keeps large tool output (logs, JSON, test output, web pages) out of the context. The full output stays in a local index, and the agent gets a short part and can search for the rest.

- The advertised 99.4% is the maintainer's own median for outputs of 10 KB or more, not a cut in total token use.
- Results over 4 KB are shortened, including file reads, so long instructions can be missed ([issue 1526](https://github.com/mksglu/context-mode/issues/1526)).
- Prompts can be slow on Windows with Node 26 when very large outputs are stored ([issue 1536](https://github.com/mksglu/context-mode/issues/1536)).
- Session recall overlaps with claude-mem.

**Try it when:** the release after 2.2.20 is out. Compare total tokens and answer quality on the same tasks. [Decision record](../../knowledge/decisions/2026-12-16-context-mode.json).

**Cost and license:** free plugin under Elastic License 2.0 (source-available, not MIT-style). The hosted Context Mode Gateway is a separate paid service. Needs Node 24.15 or later, and Git for Windows on Windows.

[Reviewed snapshot](https://github.com/mksglu/context-mode/tree/62da56b3ffe76cf555e295e2c1f50d8774699c25) · [Source](https://github.com/mksglu/context-mode/blob/62da56b3ffe76cf555e295e2c1f50d8774699c25/src/core/policy/decide.ts) · Independent outcome evidence is insufficient.

## [PhotoCraft](https://github.com/storytold/photocraft)

Optional local layer-based image editing, masks, CLI batching and MCP control; useful for actual editable image operations.

Early alpha, not established Photoshop parity. Use document copies: batches are not atomic and saves can overwrite. It adds a native editor/runtime; the existing image-generation tool may suffice for simpler work.

**Cost and license:** MIT OR Apache-2.0 for code; separate asset/brand licenses apply. Core local editing has no mandatory hosted account/API cost. Installation and disk/runtime requirements remain a separate review.

[Reviewed snapshot](https://github.com/storytold/photocraft/tree/2d5a7497fd1e1891c796f1a93741b27a1d904604) · [Source](https://github.com/storytold/photocraft/blob/2d5a7497fd1e1891c796f1a93741b27a1d904604/README.md) · [Additional evidence](https://github.com/storytold/photocraft/issues/4291)

## [Scrapling — D4Vinci](https://github.com/D4Vinci/Scrapling)

**Type:** Python web-scraping library with an optional MCP server, command line and agent skill.

**Status:** Saved from a user-supplied [Reel](https://www.instagram.com/reel/Df4iQovhCVR/), checked 2026-12-18 at `dc33a21e0a5cb56ec7dfeff11b819b73ad4d6bb8`. Catalog only; not installed, scanned or enabled.

**Use:** Repeated scraping jobs where the page layout changes; it tries to find the same element again after a redesign.

**Overlap:** Firecrawl and api-anything (both installed) already cover most one-off web reading. Scrapling runs locally without a scraping account.

**Cautions:** BSD-3-Clause. It advertises bypassing bot checks, which can break a site's terms; obeying robots.txt is optional. The Reel's "never breaks" is marketing. The README carries many proxy and CAPTCHA-solving adverts. Browser fetching downloads extra browser files.

[Reviewed snapshot](https://github.com/D4Vinci/Scrapling/tree/dc33a21e0a5cb56ec7dfeff11b819b73ad4d6bb8) · [README.md](https://github.com/D4Vinci/Scrapling/blob/dc33a21e0a5cb56ec7dfeff11b819b73ad4d6bb8/README.md) · Not live-tested.

## [Obscura — h4ckf0r0day](https://github.com/h4ckf0r0day/obscura)

**Type:** Headless browser engine written in Rust (not Chromium), with a command line, a CDP (Chrome DevTools Protocol) endpoint for Puppeteer and Playwright, and an MCP server.

**Status:** Saved from a user-supplied link (also in the Reel library), checked 2026-12-24 at `508d54ebe01904df040f5952761a2c1b672dff4a`, latest release v0.2.9 (2026-12-10). About 43,000 stars seen. Installed on 2026-12-24 at Bryan's request on windows-local (stealth build, on the user PATH, with its Claude skill). Claude Code also has it as an MCP server, started without stealth.

**Use:** Lightweight page fetching, scraping or agent browsing without starting Chrome. Windows x86_64, Linux, macOS and Docker builds.

**Overlap:** High. Playwright, Chrome DevTools, Firecrawl, api-anything, Scrapling and the built-in browser already cover these jobs. It does not replace a real Chrome for checking a page's look: the README says CDP coverage is partial, rendering can differ from Chromium, and WebGL is a Linux-only preview.

**Cautions:** Apache-2.0. Speed and memory figures are the maintainer's own. The optional stealth build disguises automation (fingerprint randomisation), which can break a site's terms; it is off in the default build. The CDP token is optional, so keep the port on this computer only. Telemetry is not mentioned in the README or environment-variable notes; source not audited. Releases include `SHA256SUMS`. The README carries paid proxy adverts. Windows smoke test: version and one page fetch passed. On flight sites in normal mode it read Booking.com, Kiwi.com and, after a fix inside the page, hutchgo.com; 16 of 23 sites refused it ([test](../../knowledge/decisions/2026-12-24-obscura-flight-sites.json)). Selectors that only jQuery knows, such as `:eq(0)`, return nothing instead of an error, so older jQuery sites can break. Users of older builds report that stealth mode fails on Cloudflare ([#844](https://github.com/h4ckf0r0day/obscura/issues/844)) and DDoS-Guard ([#925](https://github.com/h4ckf0r0day/obscura/issues/925)) pages; both issues are open. Here it was tried only on a local test page.

[Reviewed snapshot](https://github.com/h4ckf0r0day/obscura/tree/508d54ebe01904df040f5952761a2c1b672dff4a) · [README.md](https://github.com/h4ckf0r0day/obscura/blob/508d54ebe01904df040f5952761a2c1b672dff4a/README.md)

## [Reverse API Engineer (rae) — kalil0321](https://github.com/kalil0321/reverse-api-engineer)

**Type:** Python command line (`reverse-api-engineer`, PyPI) with an agent skill; optional desktop preview.

**Status:** Saved from a user-supplied [Reel](https://www.instagram.com/reel/DhKmDYNSFtm/), checked 2026-12-20 at `562e11efdb6d468d4d105b661ffe4ef4332bae2b`. Catalog only; not installed, scanned or enabled.

**Use:** A browser (driven by you or an AI agent) visits a site, the network traffic is saved as a HAR file, and your configured model writes a typed client for the site's own internal endpoints.

**Overlap:** api-anything (installed) learns site operations the same way; reverse-engineer-anything (installed) covers deeper tracing.

**Fit with flights-finder: no.** The generated client calls the site's private endpoints and replays its requests, which the flights-finder rules forbid. Bryan already left api-anything out of that skill for the same reason, and the Kiwi connector already gives structured fares.

**Cautions:** MIT. "Free" in the Reel means the tool; the model calls use your own LLM key. The default agent mode drives your real Chrome with your sessions. The Reel's "doesn't break when the site changes" holds only for layout changes; endpoint, token or bot-check changes still break a generated client. Calling private endpoints can break a site's terms.

[Reviewed snapshot](https://github.com/kalil0321/reverse-api-engineer/tree/562e11efdb6d468d4d105b661ffe4ef4332bae2b) · [README.md](https://github.com/kalil0321/reverse-api-engineer/blob/562e11efdb6d468d4d105b661ffe4ef4332bae2b/README.md) · Not live-tested.
