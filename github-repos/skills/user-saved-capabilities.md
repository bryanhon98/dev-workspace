# User-saved skill and tool candidates

[Catalog](../README.md) · [Source assessment](../../knowledge/decisions/2026-11-03-four-popular-capability-candidates.json)

All four were added at the user’s request on 3 November 2026 **for library discovery only**. No payloads were installed, activated or added to the default baseline. Source reading is not a security scan or runtime validation. Refresh the relevant source and scan immediately before any later selected installation. Agent Reach and Agent Desktop include executable tools; their instruction files alone do not provide those capabilities.

## [Panniantong/Agent-Reach](https://github.com/Panniantong/Agent-Reach)

Read/search platform content, comments and subtitles when existing research tools cannot retrieve them.

Conditional research access when native search/read cannot retrieve required text/comments/subtitles. CLI/runtime plus channels; not just a prompt. Instagram experimental; no claim of full reel perception. Login/session reuse and transcription provider keys require specific setup.

Last checked revision: `7a38047acf26a729cbb27851e3cb81639da86b29`. [README](https://github.com/Panniantong/Agent-Reach/blob/7a38047acf26a729cbb27851e3cb81639da86b29/README.md) · [Skill instructions](https://github.com/Panniantong/Agent-Reach/blob/7a38047acf26a729cbb27851e3cb81639da86b29/agent_reach/skill/SKILL.md)

## [vercel-labs/agent-desktop](https://github.com/vercel-labs/agent-desktop)

Operate local desktop applications through native accessibility interfaces.

Useful for local desktop GUI tasks; native binary plus OS permissions/session required. Prefer current connectors/browser tools when sufficient. Accessibility tree does not describe 3D canvas geometry; visual verification remains necessary.

Last checked revision: `93ae89e86fb849eeb5fc265b0b8e37eca56aaf72`. [README](https://github.com/vercel-labs/agent-desktop/blob/93ae89e86fb849eeb5fc265b0b8e37eca56aaf72/README.md) · [Skill instructions](https://github.com/vercel-labs/agent-desktop/blob/93ae89e86fb849eeb5fc265b0b8e37eca56aaf72/skills/agent-desktop/SKILL.md)

## [multica-ai/andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills)

Coding guidance: clarify assumptions, simplify, change narrowly and verify goals.

Same revision as prior review. Four sound general coding principles overlap existing guidance/Superpowers; broad activation adds little distinctive capability. Karpathy-inspired, not established as authored/endorsed by him; no reasoning-capability benchmark established.

Last checked revision: `2c606141936f1eeef17fa3043a72095b4765b9c2`. [README](https://github.com/multica-ai/andrej-karpathy-skills/blob/2c606141936f1eeef17fa3043a72095b4765b9c2/README.md) · [Skill instructions](https://github.com/multica-ai/andrej-karpathy-skills/blob/2c606141936f1eeef17fa3043a72095b4765b9c2/skills/karpathy-guidelines/SKILL.md)

## [elvarofficial/teardown](https://github.com/elvarofficial/teardown)

Interactive 3D mechanical simulators, cutaways, exploded views and recorded explainers.

Specialist for interactive machine simulations, cutaways and recorded explainers. Bundled Three.js runtime/build/capture/sound; Node20+, Playwright Chromium, optional ffmpeg/Python. Not a turnkey cloth/book-scroll specialist. Fixed1600x900 overlay and prescribed pale studio style may need explicit adaptation for responsive product sites.

Last checked revision: `a91262ac1109051e014662d42ecb0b7bc1f113b1`. [README](https://github.com/elvarofficial/teardown/blob/a91262ac1109051e014662d42ecb0b7bc1f113b1/README.md) · [Skill instructions](https://github.com/elvarofficial/teardown/blob/a91262ac1109051e014662d42ecb0b7bc1f113b1/SKILL.md)

## [pstack — in-your-own-words](https://github.com/cursor/plugins/tree/398a4386fc824cb5e5aa538b156fccc93c73857a/pstack/skills/in-your-own-words)

**Status (2026-12-02):** User-saved optional skill for explicit understanding confirmation; not installed or selected as a mandatory core skill. Canonical upstream: Cursor's official plugins repository, pstack by Lauren Tan (manifest version 0.15.50). Reviewed pinned revision `398a4386fc824cb5e5aa538b156fccc93c73857a`, complete seven-line SKILL.md, plugin manifest and pstack MIT license. Repository active; no skill-specific runtime test or outcome benchmark verified. Last skill-file change observed 2026-10-13 at `dbf49813a39c1a5389c5e28cb8e4c1c2379e2454`.

**Purpose:** Restate what the agent understands about the user's goals and problem. This is a prompt-only skill, not an interview, executable, memory system or token compressor. Original frontmatter sets `disable-model-invocation: true` for explicit invocation in Cursor; equivalent behavior in Codex/Claude Code requires host-specific verification. No dependencies, network calls, scripts or paid API specified by the individual skill; ordinary model usage still applies. MIT license verified within pstack directory.

**Fit:** Complements Grilling's requirement discovery but overlaps the existing Tool Advisor requirement-understanding confirmation. Consider explicitly invoking the original skill on a consequential task when useful; do not add another mandatory stage or truncate detailed requirements merely to restate the goal. Keep authoritative evidence and approved requirements intact.

**Scope/security:** Save only this individual skill, not the entire pstack collection, its agents, hooks or standalone ports. No installer execution, runtime changes or installation approval. Any future activation must use the existing staged security scan and approval flow. No evidence that the skill improves token usage or task success on this setup.

[Original skill](https://github.com/cursor/plugins/blob/398a4386fc824cb5e5aa538b156fccc93c73857a/pstack/skills/in-your-own-words/SKILL.md) · [Plugin manifest](https://github.com/cursor/plugins/blob/398a4386fc824cb5e5aa538b156fccc93c73857a/pstack/.cursor-plugin/plugin.json) · [License](https://github.com/cursor/plugins/blob/398a4386fc824cb5e5aa538b156fccc93c73857a/pstack/LICENSE).


## [roundtable-bot/cheap-flight-finder](https://github.com/roundtable-bot/cheap-flight-finder)

**Status (2026-12-09):** User-saved optional experimental flight-search skill; catalog only, not installed, approved or part of the mandatory advisor baseline. Official upstream identity and MIT license verified from its public repository. Checked revision `f8b3a483f80860173d97b6575fea45f89fe2b599` (2026-10-13). Both visible commits dated October 13; 1 star, 0 forks/watchers and 0 open issues observed. Community validation and continuing maintenance are weak; no independent benchmark or live fare accuracy verified.

**Purpose and fit:** Compare Google Flights, Skyscanner, Cheapflights, TeaFlight and Trip.com in parallel with consistent trip details, deduplicate itineraries, rank fares and provide search links; optional mistake-fare research. Useful for avoiding manual tab comparison, overlapping general browser agents and travel integrations but adding a specialist workflow. Source instructions and Python/JavaScript search scripts inspected; upstream has a tests directory, but test coverage/results not verified. No duplicate found in catalog search.

**Requirements and limitations:** Browser-capable agent, or Python 3.8+, Node 18+, network access, Playwright and Chromium (~150 MB); without working access it falls back to links. Google script uses public web responses; other scripts extract rendered page text rather than official provider APIs. CAPTCHA, layout changes, incomplete round-trip results, baggage/fees, passenger types and market/currency differences can undermine comparisons; some URLs hardcode US/USD. MYR/Malaysia accuracy untested. TeaFlight script limited to one-way economy. No paid solver required by documentation; ordinary agent usage costs apply.

**Security and next evaluation:** Upstream instructions tell agents to install unpinned Playwright/Chromium without asking and optionally install system dependencies, and attempt automated CAPTCHA solving. Do not adopt these instructions as-is: require explicit dependency approval, pinned/reviewed source, respect provider terms and access controls, use manual verification or mark blocked when needed, and run the existing staged SkillSpector gate before activation. Benchmark against manual searches of identical KUL itineraries in MYR, tracking provider coverage, exact itinerary/total price accuracy and elapsed time; no claim of performance improvement until verified. No code executed, installed or scanned for this catalog addition.

[README](https://github.com/roundtable-bot/cheap-flight-finder/blob/f8b3a483f80860173d97b6575fea45f89fe2b599/README.md) · [Skill](https://github.com/roundtable-bot/cheap-flight-finder/blob/f8b3a483f80860173d97b6575fea45f89fe2b599/skills/cheap-flight-finder/SKILL.md) · [License](https://github.com/roundtable-bot/cheap-flight-finder/blob/f8b3a483f80860173d97b6575fea45f89fe2b599/LICENSE).

## [kkoppenhaver/cc-nano-banana](https://github.com/kkoppenhaver/cc-nano-banana)

Generate and edit images (icons, diagrams, patterns, photo restoration) through Google's Gemini CLI and its nanobanana extension.

Added at the user's request on 12 December 2026 for library discovery only. Not downloaded, scanned or installed; source reading only. Single MIT-licensed skill (SKILL.md, README, LICENSE; 394 stars, last push 20 May 2026). It is a wrapper: it needs the Gemini CLI, the `gemini-cli-extensions/nanobanana` extension (Apache-2.0, 1,147 stars, last push 25 June 2026) and a Gemini API key. Images cost about $0.04 each on the default model, and prompts and edited photos go to Google. The Gemini CLI, the extension and the key were not present on windows-local when checked.

**Security and next evaluation:** The skill tells the agent to always run `gemini --yolo` (auto-approves every Gemini tool action) under `allowed-tools: Bash(gemini:*)`. Its description claims "REQUIRED for all image generation" and forbids other image methods, so it would take over every image request. The README sets `NANOBANANA_GEMINI_API_KEY` but the skill checks `GEMINI_API_KEY`. Before any install: stage and scan the exact revision, reword the trigger, drop or confine `--yolo`, fix the key variable, and ask in chat before installing the CLI and extension.

Last checked revision: `3b136993b1218c3f3bb5d1489b3c1ecb441dc842`. [README](https://github.com/kkoppenhaver/cc-nano-banana/blob/3b136993b1218c3f3bb5d1489b3c1ecb441dc842/README.md) · [Skill instructions](https://github.com/kkoppenhaver/cc-nano-banana/blob/3b136993b1218c3f3bb5d1489b3c1ecb441dc842/SKILL.md) · [License](https://github.com/kkoppenhaver/cc-nano-banana/blob/3b136993b1218c3f3bb5d1489b3c1ecb441dc842/LICENSE)
