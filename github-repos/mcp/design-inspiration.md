# Design-inspiration MCP servers

[Catalog](../README.md) · [Design/motion skills](../skills/design.md)

Research references only: an MCP server is **not** a skill, and saving it does not install a server, approve executable dependencies or change global agent settings.

## [Awwwards MCP — INSANE0777](https://github.com/INSANE0777/Awwwards-mcp)

**Status:** New saved user-supplied Instagram Reel research candidate, checked 2026-11-10 at `01ebc2a757cd725ba4193711a36b773936975780`. **MCP server, not an agent skill. No installation, security scan or activation performed.** This is a third-party integration, not affiliated with the Awwwards organization.

**Distinct job:** Search and compare real award-winning site references with screenshots, palettes and tech stacks; prepare evidence-linked design briefs. Optional browser tools can inspect live page structure, scrolling/motion, visual components, network/performance clues and even WebGL/3D canvas poses. This can complement a design *skill* (which guides decisions); it does not independently guarantee good design.

**Overlap:** Existing saved `juliobsz/skills` **awwwards**/**jury** are instruction-based website build/review methods, not this MCP data/research server; standard browser tooling (Playwright, Chrome DevTools) overlaps live page capture and QA. Choose the lightest source that provides the missing evidence and avoid simultaneously exposing several browser automation tools without need.

**Prerequisites and security considerations:** The documented no-account/basic mode requires Node >=22.13 and starts a local `npx` MCP server; its own README says browser-capture tools **do not work in the isolated npx install** without side-by-side Playwright and ffmpeg packages. A global browser-enabled install adds executable dependencies and wide website/browser access; require explicit approval and review of the actual package and permissions, host setup and external-data terms. It periodically checks for npm updates and documents opt-in self-update; do **not** enable auto-update. Basic site searches/screenshot reference pages are claimed free/no API key by the author; normal agent/model/runtime resources still apply. Live capture may fetch third-party website code; inspect permitted scope and never treat captured logos, visuals or scripts as licensed production assets. The README says the server uses rate-limited publicly available Awwwards data and a local cache, **not** privileged access to Awwwards.

**Companion project:** Its author publishes optional `awwwards-skills` in a **separate** [repository](https://github.com/INSANE0777/awwwards-skills); those are not bundled into this MCP, and no companion skill was selected or installed here.

**Evidence:** [README and setup requirements](https://github.com/INSANE0777/Awwwards-mcp/blob/01ebc2a757cd725ba4193711a36b773936975780/README.md) · [MIT license](https://github.com/INSANE0777/Awwwards-mcp/blob/01ebc2a757cd725ba4193711a36b773936975780/LICENSE) · [source revision](https://github.com/INSANE0777/Awwwards-mcp/tree/01ebc2a757cd725ba4193711a36b773936975780). No executable setup or hands-on capability verification performed.

## [21st MCP (formerly Magic MCP) — 21st.dev](https://github.com/21st-dev/magic-mcp)

**Status:** Saved from a user-supplied Instagram Reel (earlier reel leads also named 21st.dev), checked 2026-12-15 at `4c9de1cef4d47d37a5a5a02880c93e4a8c3b0847`. **MCP server, not an agent skill. No installation, security scan or activation performed.**

**Distinct job:** Lets the agent search the 21st.dev library of React/Tailwind components (the repo says 10,000+), generate new UI components and publish your own, from inside the editor. Useful when building a React/Tailwind front end and you want a real component as a starting point instead of a generated one.

**Overlap:** Astryx and shadcn-style component libraries for React; UI/UX Pro Max for design-system choices. Not useful outside React/Tailwind projects.

**Prerequisites and cautions:** Needs a **21st.dev account and API key** (old Magic keys were invalidated; new ones come from 21st.dev/mcp). The current setup uses the `@21st-dev/cli` init command, or a remote HTTP MCP endpoint at 21st.dev; the `@21st-dev/magic` npm package is now only a proxy for old configs. Component generation is a hosted service with its own plans and usage limits; check pricing before relying on it. The repo has no tagged releases. Installing it is a manual step for Bryan (sign-up, key and MCP configuration).

**Evidence:** [README](https://github.com/21st-dev/magic-mcp/blob/4c9de1cef4d47d37a5a5a02880c93e4a8c3b0847/README.md) · [source revision](https://github.com/21st-dev/magic-mcp/tree/4c9de1cef4d47d37a5a5a02880c93e4a8c3b0847). ISC license per GitHub metadata. Not live-tested.
