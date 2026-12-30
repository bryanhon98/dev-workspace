# Reel catalogue

One entry per tool or lesson, merged from every reel import: **453 entries**, 99 already saved in this repository and 354 still only seen in reels.

Descriptions restate what the reels claim. **Nothing here has been checked, installed or approved.**
The reel link is the one most focused on that entry; "+N" counts the other saved reels that mention it.
Edit [catalogue.json](catalogue.json), then run `python scripts/knowledge.py build`. Hidden reels and words (336) are listed with reasons in [triage.json](triage.json).

- [Coding workflow and discipline](#coding-workflow-and-discipline) (33)
- [Saving tokens and usage limits](#saving-tokens-and-usage-limits) (25)
- [Memory and second brain](#memory-and-second-brain) (17)
- [Running many agents](#running-many-agents) (34)
- [Claude Code mods and built-in features](#claude-code-mods-and-built-in-features) (29)
- [Website design skills](#website-design-skills) (44)
- [UI components and inspiration](#ui-components-and-inspiration) (21)
- [Web animation and 3D](#web-animation-and-3d) (22)
- [Making video with code](#making-video-with-code) (21)
- [AI video, image and voice](#ai-video-image-and-voice) (21)
- [Reading and learning from video](#reading-and-learning-from-video) (8)
- [Rebuilding and reverse-engineering software](#rebuilding-and-reverse-engineering-software) (12)
- [Security and privacy](#security-and-privacy) (14)
- [Web access, browsers and connectors](#web-access-browsers-and-connectors) (19)
- [Free replacements for paid apps](#free-replacements-for-paid-apps) (21)
- [Local AI models and hardware](#local-ai-models-and-hardware) (11)
- [Marketing, SEO and social media](#marketing-seo-and-social-media) (16)
- [Business, research and decisions](#business-research-and-decisions) (16)
- [Phones and mobile apps](#phones-and-mobile-apps) (6)
- [Trading (information only, high risk)](#trading-information-only-high-risk) (9)
- [Where to find more skills](#where-to-find-more-skills) (9)
- [Know-how: getting more from Claude](#know-how-getting-more-from-claude) (24)
- [Know-how: software and design basics](#know-how-software-and-design-basics) (21)

## Coding workflow and discipline

- **Agent Skills (Addy Osmani)** — 24 engineering skills that walk Claude through define, plan, build, test, review and ship, and push back when tests are skipped. Saved as `addyosmani/agent-skills`. [reel](https://www.instagram.com/reel/DfSrlfSEgPx/) +9
- **Anthropic AI-Native SDLC Playbook** — Six stages (plan, design, build, test, deploy, maintain). Each writes one file that feeds the next, and a person approves the deploy. [reel](https://www.instagram.com/reel/DdyauoHzFTa/)
- **Anthropic Code Review plugin** — Four agents review a pull request and drop findings below 80 out of 100 confidence. [reel](https://www.instagram.com/p/Deenh9zE__9/) +3
- **BMAD Method** — A full agile method for AI-driven development. [reel](https://www.instagram.com/reel/DgCyDvchtP-/) +1
- **Claude Code Setup (official)** — Scans your project and recommends which skills, hooks, subagents and MCP servers to add. [reel](https://www.instagram.com/reel/Df0EQDniqx8/) +4
- **Claude Octopus** — Sends a task to up to 12 AI models so they cross-check the work. Saved as `nyldn/claude-octopus`. [reel](https://www.instagram.com/reel/DfUwa4xSTmX/) +2
- **CLAUDE.md Management (official)** — Updates CLAUDE.md with what was learned in a session. [reel](https://www.instagram.com/reel/DfAUsdwMkCp/)
- **Claudex Loop** — Claude and Codex plan and build in a loop, checking each other. Saved as `chaseai-yt/claudex-loop`. [reel](https://www.instagram.com/reel/Dcw20sWpLgs/)
- **Codex plugin for Claude Code** — Lets Codex review Claude's work with /codex:review and /codex:adversarial-review. [reel](https://www.instagram.com/reel/DXGQ6-2t11w/)
- **Context7** — Gives Claude the current documentation for a library, so it stops writing code for old versions. [reel](https://www.instagram.com/reel/DgNf0lJon20/) +3
- **ECC (Everything Claude Code)** — A very large bundle of agents, skills, commands and a security scan for Claude Code. *Note: Reels advise installing only a few pieces; star and hackathon claims were not verified.* Saved as `affaan-m/ecc`. [reel](https://www.instagram.com/reel/DfKHFc9DaUN/) +7
- **Elephant-Goldfish Model** — Makes Claude defend its plan before it writes any code. Saved as `google/elephant-goldfish-model`. [link shown](https://egm.dev) [reel](https://www.instagram.com/reel/DfgNcnAiV9b/)
- **Expo + Expo Go** — Builds an iPhone and Android app, tests it on your phone by QR code, then builds it for the store. *Note: Free plan has a monthly build limit; Apple's developer account costs $99 a year.* [reel](https://www.instagram.com/reel/DekDZSCpvJb/)
- **GSD** — Fixes quality loss in long chats by splitting work into research, planning and building phases. [reel](https://www.instagram.com/reel/DgCyDvchtP-/) +1
- **gstack** — Turns Claude Code into a startup team with a CEO, a designer and a QA lead. [reel](https://www.instagram.com/reel/Dfry-L2Cvbk/) +2
- **Harness-2 (Google Research)** — A framework in which an agent tests and rewrites its own prompts, tools and skills, and keeps what scores better. [reel](https://www.instagram.com/reel/DezA8SenyWV/) +2
- **Hookify (official)** — Turns a plain-English rule such as "warn me before deleting files" into an active hook. [reel](https://www.instagram.com/reel/DfAUsdwMkCp/)
- **I Have ADHD** — Puts the next action first, in short numbered steps, instead of long replies. Saved as `ayghri/i-have-adhd`. [reel](https://www.instagram.com/reel/Dfa0HnVJqUl/) +9
- **Improve System (BuildPartner)** — Reads your saved Claude chats, finds repeated manual work and corrections, and writes skills for them. [reel](https://www.instagram.com/reel/DeAne_MjMoi/) +2
- **Karpathy rules** — One rules file based on Andrej Karpathy's advice: think first, keep it simple, make only the edits asked for, work to a clear goal. [reel](https://www.instagram.com/reel/DfH96xeqX-9/) +7
- **Matt Pocock's skills** — Interviews you (Grill Me) until the plan is clear, turns it into a spec and small tickets, builds each with a fresh agent, then reviews against the spec. Includes /tdd, which writes the test first. Saved as `mattpocock/skills`, `grill-me`. [reel](https://www.instagram.com/reel/Dfa0HnVJqUl/) +9
- **Open Code Review (Alibaba)** — Reviews code with fixed rules (null errors, thread safety, XSS, SQL injection) plus an agent, and can block a merge on GitHub. [reel](https://www.instagram.com/reel/DeRmBnKArLJ/)
- **Ponytail** — Makes Claude act like a lazy senior developer: reuse what exists and write only the code that is needed (one reel shows a date picker going from 400 lines to 23). Saved as `ponytail`. [reel](https://www.instagram.com/reel/Dfa0HnVJqUl/) +12
- **pstack** — Lauren Tan's workflow: 23 playbooks for bug fixes, performance, pull requests and features, several models can compete on a fix, and the agent tests like a user with screenshots as proof. Saved as `cursor/plugins`. [reel](https://www.instagram.com/reel/DeOWWyHCofX/) +1
- **shadcn improve** — Reads the whole project, finds what is broken, slow or not needed, and writes a plan for each fix. Saved as `shadcn/improve`. [reel](https://www.instagram.com/reel/DfnsqGEv-OA/)
- **skill-distill** — Turns a task Claude has done well into a skill that a cheap local model can repeat. [reel](https://www.instagram.com/reel/DgIr1xQjFmY/)
- **SkillOpt (Microsoft)** — Overnight, Claude practises tasks you keep repeating and drafts better instructions. A change is kept only if it passes held-back tests. [reel](https://www.instagram.com/reel/DfkTAvZkw9m/) +1
- **SuperClaude Framework** — Adds 30 specialised commands, personas and methods to Claude Code. [reel](https://www.instagram.com/reel/DeoJIzdPaqO/)
- **Superpowers** — Makes Claude brainstorm, plan, write tests first, build and review instead of jumping into code. Saved as `superpowers`. [reel](https://www.instagram.com/reel/DgNf0lJon20/) +10
- **Task Observer** — Watches your sessions and corrections in the background, then drafts new skills or updates old ones. Some reels instead show it as a daily task overview from Calendar, Gmail, Notion and Slack. *Note: The two descriptions do not match; check the repository for what it really does.* Saved as `rebelytics/one-skill-to-rule-them-all`. [reel](https://www.instagram.com/reel/Df0EQDniqx8/) +6
- **Untangle Codebase** — Cleans up messy code by finding duplicated logic, needless wrappers and temporary workarounds. [reel](https://www.instagram.com/reel/DfajoIxDy6c/)
- **VibeWise** — Locks the code until you understand the design, using checkpoints, explanations and diagrams. [link shown](https://github.com/nykooi1/vibe-wise) [reel](https://www.instagram.com/reel/DfOx_UIuO3D/) +1
- **Website legal checklist** — What to ask Claude to check so a website does not break the rules: privacy and cookie policy, refund policy, consent boxes, data deletion, analytics only after consent, accessibility, fake reviews and unproven claims. *Note: Not legal advice; rules differ by country.* [reel](https://www.instagram.com/reel/DfTyMi_BefU/)

## Saving tokens and usage limits

- **/skill-doctor** — Built-in command that lists each skill, how often it is used and what it costs on every message. [reel](https://www.instagram.com/reel/DfcsW0YDlw3/) +1
- **agent-desktop (Vercel)** — Lets an AI agent see and use desktop apps on Windows, macOS and Linux by reading the app structure instead of screenshots, so it costs fewer tokens. *Note: The 84% saving is the reel claim; the project page does not state it. It can control your apps, so limit what it may touch.* [link shown](https://github.com/vercel-labs/agent-desktop) [reel](https://www.instagram.com/reel/DfPX0wiu88a/)
- **Answer Me With HTML** — Replaces a wall of text with one clear HTML page and diagrams. [reel](https://www.instagram.com/reel/DekwK6fFX74/)
- **AnyDoc** — Converts Word, Excel and PowerPoint files to Markdown to save tokens. Saved as `firecrawl/anydoc`. [reel](https://www.instagram.com/reel/DeKv-iWIOOM/)
- **Billion Context** — Folds older parts of a long chat into detailed, searchable summaries instead of one generic summary. [reel](https://www.instagram.com/reel/DgNrjxSOUij/) +1
- **book-to-skill** — Turns a PDF, EPUB or document folder into a skill with chapter indexes that load only when needed. [reel](https://www.instagram.com/reel/DefhrijDXvj/)
- **Caveman** — Makes Claude reply in very few words, so replies use fewer tokens. *Note: Claims range from 30% to 65%; one tester measured about 30-50%.* Saved as `juliusbrussee/caveman`. [reel](https://www.instagram.com/reel/DfAGTK_twa5/) +8
- **Claude API skill** — Audits CLAUDE.md, skills and prompts for outdated rules that make newer models worse and dearer. [reel](https://www.instagram.com/reel/Dd15NcHvlNl/)
- **Claude Code Usage Monitor** — Shows a live bar of how fast you use your limit and warns you before you reach it. [reel](https://www.instagram.com/reel/DfAGTK_twa5/)
- **claude-usage** — Shows which sessions used the most tokens. [reel](https://www.instagram.com/reel/DfAGTK_twa5/)
- **code-review-graph** — Maps your project so Claude goes straight to the right files. [reel](https://www.instagram.com/reel/DfAGTK_twa5/)
- **Codebase Memory MCP** — Loads a whole repository into a knowledge graph that the agent can query. [reel](https://www.instagram.com/reel/Dct6Op3n6Zd/) +3
- **Context Mode** — Keeps raw tool output out of the chat to save context. Saved as `context-mode`. [reel](https://www.instagram.com/reel/DdXp8kCPveW/) +1
- **Free Claude Code proxy** — Points Claude Code at free or local models such as DeepSeek, Kimi, GLM, NVIDIA NIM or Ollama. *Note: Uses Claude Code with other models; quality claimed at 80-90%.* [reel](https://www.instagram.com/reel/DYfHXdPvBzQ/)
- **FreeLLMAPI** — Pools free tiers from 600+ models and switches when one runs out, leaving a handoff note. *Note: Your prompts go through third-party providers.* Saved as `tashfeenahmed/freellmapi`. [reel](https://www.instagram.com/reel/DfTB2aCiCd1/) +2
- **Graft** — Maps the codebase so agents spend less (claimed about 4 times cheaper and 3 times faster). [reel](https://www.instagram.com/reel/Dct6Op3n6Zd/) +3
- **Graphify** — Builds a saved map of your codebase so Claude does not re-read every file each session. Saved as `graphify`. [reel](https://www.instagram.com/reel/DfFYC7TCmuZ/) +12
- **Headroom** — Compresses what the agent reads (logs, lock files) before it reaches Claude. *Note: Claimed savings range from 20% to 50%.* [reel](https://www.instagram.com/reel/Df0EQDniqx8/) +7
- **MarkItDown (Microsoft)** — Turns PDF, Word, slides and spreadsheets into clean text, so Claude does not pay for page images as well as text. [reel](https://www.instagram.com/reel/DfSMsi5jj9J/) +1
- **NVIDIA free inference endpoints** — Free API key on build.nvidia.com for models such as GLM, Nemotron and DeepSeek. [reel](https://www.instagram.com/reel/DcV6uClTPB2/) +1
- **OmniRoute** — One gateway to hundreds of AI models, many of them free, that switches model when a limit runs out. *Note: Your prompts go through third-party providers.* Saved as `diegosouzapw/omniroute`. [reel](https://www.instagram.com/reel/Df0EQDniqx8/) +10
- **Repomix** — Packs a whole repository into one AI-friendly file and scans it for passwords and tokens. [reel](https://www.instagram.com/reel/DeoJIzdPaqO/)
- **rtk** — Trims test and build output to what matters before Claude reads it. Saved as `rtk-ai/rtk`. [reel](https://www.instagram.com/reel/DfAGTK_twa5/) +4
- **TokenEconomizer** — Learns from past sessions in a repository to make Claude Code cheaper. [reel](https://www.instagram.com/reel/Dg7soJiRXfL/)
- **Visual Explainer** — Turns terminal output into styled HTML pages. [link shown](https://github.com/nicobailon/visual-explainer) [reel](https://www.instagram.com/reel/DfcFOcHiPgh/)

## Memory and second brain

- **Agent Memory** — Persistent memory across agent tasks. [reel](https://www.instagram.com/reel/Ddl4bemIeyC/)
- **Base** — Builds a knowledge graph of your rules, behaviour and projects. [reel](https://www.instagram.com/reel/DcT55p0Rnhn/)
- **Basemode** — A memory system for Claude Code with rules, domains and a local dashboard. [reel](https://www.instagram.com/reel/De95N60JYG2/)
- **Claude Obsidian** — Turns what you read into a linked second brain in Obsidian. [link shown](https://github.com/AgriciDaniel/claude-obsidian) [reel](https://www.instagram.com/reel/DfTRiosCq6u/)
- **claude-mem** — Saves each session and loads the project context back automatically next time. Saved as `claude-mem`. [reel](https://www.instagram.com/reel/Df0EQDniqx8/) +8
- **Crew** — A shared logbook so Claude Code and Codex know what the other one did. [reel](https://www.instagram.com/reel/Dekp8SZlDn2/)
- **GBrain** — Long-term memory of projects, people and meetings for Hermes. [reel](https://www.instagram.com/reel/DertHe1RiL5/)
- **Honcho** — Long-term memory for the Hermes agent. [reel](https://www.instagram.com/reel/DdrQGLcT-3O/)
- **Mem Palace** — Gives Claude permanent memory across sessions. [reel](https://www.instagram.com/reel/DdWlww2IO5x/)
- **NotebookLM with Claude** — Saves each chat into NotebookLM and pulls it back later. notebooklm-py is an unofficial Python API for it. [reel](https://www.instagram.com/reel/Dbm200gvDsG/) +1
- **Obsidian as a second brain** — Point Claude Code at an Obsidian vault with Raw, Wiki and Output folders. Claude turns raw notes into linked pages and reuses them later. [reel](https://www.instagram.com/reel/DfkiOlaNf2f/) +4
- **Obsidian Skills** — Teaches Claude Obsidian's real formats (links, Bases, Canvas) so notes do not come out broken. *Note: One reel's install line says obsidianmd; the saved official repository is kepano/obsidian-skills.* Saved as `kepano/obsidian-skills`. [reel](https://www.instagram.com/reel/DggoyxahUAa/) +1
- **OpenViking** — A context database for agents. *Note: Named only in a list of seven agent repositories.* [reel](https://www.instagram.com/reel/DeqmrMLulD0/)
- **Orbit Agents** — A memory layer with a 3D knowledge graph and pre-built agents. *Note: Paid credits after a free amount.* [reel](https://www.instagram.com/reel/DfAGlmIIot7/)
- **Search Sessions** — Fast search over all your past Claude Code sessions. [reel](https://www.instagram.com/reel/DezXrsjDkkE/)
- **Shared Notion base for agents** — Claude Code and Codex read the same live Notion pages so they can work at the same time. [reel](https://www.instagram.com/reel/DdRCQVVSIHT/)
- **YouTube to NotebookLM** — Chrome extension that sends whole YouTube channels into NotebookLM. [reel](https://www.instagram.com/reel/DejL_hVhIxH/)

## Running many agents

- **Agency Agents** — 232 specialist agents across 16 areas in one repository. Saved as `msitarzewski/agency-agents`. [reel](https://www.instagram.com/reel/DfX1yFIh9XT/) +4
- **Agent Huddle** — A small corner widget showing every Claude Code agent you have running, with permission prompts. [reel](https://www.instagram.com/reel/Dfphrw3griE/)
- **Agent Standup** — Shows Claude Code, Codex and Vibe sessions as a live team call, reading the session files at no token cost. [reel](https://www.instagram.com/reel/Del2GAdgZ6Z/)
- **Alook** — An open-source Discord-like chat for people and coding agents, run locally. [reel](https://www.instagram.com/reel/DeW9C7sRmHM/)
- **Chief of Staff** — Runs a team of agents in the background for one big goal. [reel](https://www.instagram.com/reel/DfVABp6hald/) +2
- **Claude Arena** — Many Claude agents solve the same problem in a tournament and the survivor answers. *Note: Uses a lot of tokens by design.* [reel](https://www.instagram.com/reel/Det4-txNPgW/)
- **Claude Duet** — Anthropic's separate agent app that works in the background and asks before sending, paying or deleting. *Note: Waitlist, US Pro and Max only at the time of the reel.* [reel](https://www.instagram.com/reel/De0gn1tjjvh/)
- **Claude Squad** — Manages several terminal agents in separate workspaces. [reel](https://www.instagram.com/reel/DeoJIzdPaqO/)
- **Claw Code** — A Rust rewrite of Claude Code that works with local models or free APIs. *Note: "100x faster" is an unchecked claim.* Saved as `ultraworkers/claw-code`. [reel](https://www.instagram.com/reel/DXWK5DnypZI/)
- **Cloudflare Computer** — A saved file system for agents, so they know where they left off without a full Linux container. *Note: Preview.* [reel](https://www.instagram.com/reel/Db2FJERS0N_/)
- **Cua Spaces** — Gives each agent job its own throwaway computer that you can watch and take over. [reel](https://www.instagram.com/reel/De0cO32AAzq/)
- **DeepSeek Harness** — Open-source, customisable agent harness. *Note: Named only in a list.* [reel](https://www.instagram.com/reel/Dcw20sWpLgs/)
- **DeerFlow (ByteDance)** — Turns one question into a finished project: research, code, charts and reports by helper agents. [reel](https://www.instagram.com/reel/De4DkBqDH-R/)
- **HerdR** — Terminal multiplexer for running several agents. [reel](https://www.instagram.com/reel/Dcw20sWpLgs/)
- **Hermes Agent** — Open-source personal assistant that runs all the time, with its own memory, skills and chat apps; works with any model. *Note: One reel puts it low for security trust; run it on a separate machine.* Saved as `nousresearch/hermes-agent`. [reel](https://www.instagram.com/reel/Dcry4zypaOR/) +6
- **Jarvis for Claude Code** — Voice assistant with a glowing screen that reads your calendar, email and Slack aloud. *Note: Needs an ElevenLabs key.* Saved as `adewaskar/jarvis`. [reel](https://www.instagram.com/reel/DdMCUhWAwjg/) +5
- **MausBot** — Free coordinator for your existing Claude Code, Codex and Grok plans, with approvals. [reel](https://www.instagram.com/reel/DeUoYh4td0V/) +1
- **mobile-agent-testers** — Runs your app on 20 iOS and Android phones at once in GitHub Actions, each with a Claude agent acting as a different user, then reports broken flows, translation, layout and accessibility problems. [link shown](https://github.com/pierridotite/mobile-agent-testers) [reel](https://www.instagram.com/reel/DgWD474RiMX/)
- **myoffice** — Shows each agent as a person in an office, so you can see who is done and who is waiting for you. Saved as `myoffice`. [link shown](https://github.com/Charonyuu/whatsmyagentdoing) [reel](https://www.instagram.com/reel/DfVfbkVCB6d/) +1
- **oh-my-claudecode** — 19 specialised agents that work together through /team. [reel](https://www.instagram.com/reel/Dd4LrTSsx0i/)
- **Omarchy** — A Linux setup by DHH with coding agents built in. *Note: Named only in a list.* [reel](https://www.instagram.com/reel/Dcw20sWpLgs/)
- **Opcode** — A desktop window for Claude Code: resume sessions, custom agents, token costs and checkpoints. [reel](https://www.instagram.com/reel/DeoJIzdPaqO/)
- **Open Duet** — Create agents with memory, schedules and their own computer. [reel](https://www.instagram.com/reel/DfNECrty1vg/)
- **OpenChamber** — Workspace for OpenCode agents: set a goal, compare five models side by side and merge the results. [reel](https://www.instagram.com/reel/DenP7kUD3Az/)
- **OpenClaw** — Personal assistant that runs in the background and in WhatsApp or Telegram. *Note: Runs commands without asking by default.* [reel](https://www.instagram.com/reel/DeUoYh4td0V/) +1
- **OpenCode** — Open-source coding agent that works with many models. [reel](https://www.instagram.com/reel/DcFr5UYNM7Y/) +4
- **OpenJarvis (Stanford)** — Personal AI that runs on your own computer, with a spoken morning digest. [reel](https://www.instagram.com/reel/De7z-exNXI5/)
- **Orca** — An AI code editor for running agents, an alternative to VS Code. [reel](https://www.instagram.com/reel/Dcw20sWpLgs/) +1
- **Paperclip** — Set one company goal and hire AI agents with roles, budgets and shifts, all in one dashboard. Saved as `paperclipai/paperclip`. [reel](https://www.instagram.com/reel/DeySpppiAM9/) +1
- **Reason Network** — Encrypted messages between coding agents on different machines, for example Claude asking Codex for a review. [reel](https://www.instagram.com/reel/De1s_Rmqmz0/)
- **RuFlo** — Runs swarms of Claude agents under "queen" managers and sends simple tasks to cheaper models. Saved as `ruvnet/ruflo`. [reel](https://www.instagram.com/reel/Deffz7nReN9/) +1
- **Superset** — Desktop app that runs many coding agents in separate workspaces, with alerts and scheduling. [reel](https://www.instagram.com/reel/DeeJnumCnp2/)
- **T3 Code** — Controls Claude Code and Codex from any computer or your phone. [reel](https://www.instagram.com/reel/DgNJdLjB5Mq/)
- **wshobson agents** — Marketplace of specialised subagents. Saved as `wshobson/agents`. [reel](https://www.instagram.com/reel/DbQ01VuPNng/)

## Claude Code mods and built-in features

- **Agent Flow** — Live tree of what each subagent is doing. [reel](https://www.instagram.com/reel/DeSPqJPJM3j/)
- **Auto-handoff** — Writes a short brief before Claude compacts and continues in a fresh session. [reel](https://www.instagram.com/reel/Dfd2Ic8FTP5/) +2
- **Background sessions** — claude --bg starts a job, claude agents lists jobs, and attach or logs opens one. [reel](https://www.instagram.com/reel/Degov5oJoF1/)
- **Blast Radius** — Stops a risky delete and lists the files it would remove, including ones Git does not track. Saved as `blast-radius`. [reel](https://www.instagram.com/reel/Deu2y6rj40u/)
- **Cache Tax** — Warns when the prompt cache goes cold and can keep it warm, so one message does not re-read the whole chat. Saved as `cache-tax`. [reel](https://www.instagram.com/reel/DeUDrCLhi3H/)
- **CC Arcade** — Small games inside Claude Code. [reel](https://www.instagram.com/reel/DeSPqJPJM3j/)
- **cctop** — Task-manager view of context use, cache, rate limits and subagents. [reel](https://www.instagram.com/reel/DeSPqJPJM3j/)
- **Claude Apps** — Anything you build in Claude can be installed as a Mac or Windows app with its own window. [reel](https://www.instagram.com/reel/DgWYr7wuzeF/) +1
- **Claude Cloud Sessions** — Claude works on its own remote computer, so jobs finish with the laptop closed. *Note: Sessions start fresh, so skills and plugins must be saved in GitHub.* [reel](https://www.instagram.com/reel/Den-zqUhdxh/)
- **Claude Code Projects** — Paste a list of tasks and Claude runs each as a cloud thread on its own branch with a pull request. [reel](https://www.instagram.com/reel/DeqCklPlIh-/)
- **Claude Mods (the feature)** — Describe a change in plain words and Claude Code builds it: sessions that message each other, custom dashboards, a guard that holds dangerous commands, or a router that sends easy jobs to a cheap model. *Note: Install only mods you trust; a mod has full access to your machine.* [reel](https://www.instagram.com/reel/DfPZc7_tB4-/) +6
- **Claude Motion (official)** — Type /motion with a document and Claude builds an editable animated explainer from code. *Note: No generated footage of people.* [reel](https://www.instagram.com/reel/DeRjHf_E78n/) +2
- **Claude Skins** — Themes for Claude Code: seven built in, or your own colours. *Note: Looks only.* Saved as `skins`. [reel](https://www.instagram.com/reel/DesR_j9FM3K/)
- **Claude upgrades, late 2026** — Ten updates in one reel: Claude Apps, MCP 2.0, code mode, /ship, whiteboards, sheets, data dashboards, meeting notes, Fable Advisor and a monthly recap. [reel](https://www.instagram.com/reel/DgMJbHzBm3a/)
- **claude-hud** — Shows what Claude is doing live. [reel](https://www.instagram.com/reel/DbQgCnwERZr/)
- **Code mode** — Claude writes one small script that makes many tool calls at once, instead of sending every call and result through the chat. Saves most when a tool has many actions. [reel](https://www.instagram.com/reel/Df5QaemDt53/) +4
- **Context Lens** — Shows context use and an estimate of turns left under the prompt. [reel](https://www.instagram.com/reel/DeSPqJPJM3j/)
- **Insomnia** — Keeps a Mac awake with the lid closed while agents run. *Note: macOS only.* [reel](https://www.instagram.com/reel/DfMdnRpNuLJ/) +1
- **lot-map** — A live map of what Claude Code is doing, in a pane beside the chat. [link shown](https://github.com/alexeyw/lot-map) [reel](https://www.instagram.com/reel/DfquVj0y5VM/)
- **Mod packs (Hamza, Yeonwoo Sung)** — Chat-full bar, delete guard, Spotify lyrics, sticky notes, timeline and a loop detective. [reel](https://www.instagram.com/reel/Dfc5R2dgdzu/)
- **prismantis** — Shows charts, flowcharts and coloured tables instead of walls of text. Saved as `prismantis`. [reel](https://www.instagram.com/reel/Dfc5R2dgdzu/)
- **Project Artifact** — A private status page that stays up to date for a project. [reel](https://www.instagram.com/reel/DfAUsdwMkCp/)
- **Prompt Master** — Checks a prompt against 35 common failure points before Claude answers. Saved as `nidhinjs/prompt-master`. [reel](https://www.instagram.com/reel/DdZP9vAhUK8/)
- **Prompt Master mod** — Reads a rough idea, asks what is missing and rewrites it as a proper prompt. [reel](https://www.instagram.com/reel/DfkG9Q0B015/) +1
- **Receipts** — Weekly usage receipt made from your session files. [reel](https://www.instagram.com/reel/DfAUsdwMkCp/)
- **Reflect** — Saves your corrections as permanent rules in CLAUDE.md. [reel](https://www.instagram.com/reel/DesR_j9FM3K/)
- **Secret Redactor** — Replaces API keys with [REDACTED] until a tool really needs them. [reel](https://www.instagram.com/reel/DeSPqJPJM3j/)
- **Terminal Browser** — Opens a real browser panel beside the chat. *Note: Mac and Linux only.* [reel](https://www.instagram.com/reel/DesR_j9FM3K/)
- **You Should Know** — A second AI watches the session and flags skipped tests, unrun migrations and costs hidden in long replies. [reel](https://www.instagram.com/reel/Dfd2Ic8FTP5/) +2

## Website design skills

- **Anti Slop** — Stops an agent from shipping the AI default look, such as a sparkle logo, beta pill or fake terminal. [link shown](https://github.com/miqdadbadjuber/anti-slop) [reel](https://www.instagram.com/reel/Devo6nQjeBt/)
- **Apple Design skill** — Turns Apple's interface principles into rules Claude can audit and fix a page against. Saved as `apple-design`. [reel](https://www.instagram.com/reel/Dfl5cRYgUOM/) +3
- **Astryx (Meta design library)** — Meta's open-source component library, claimed to be used in 13,000 internal apps. *Note: The caption does not name it; matched to the saved entry by its description.* Saved as `meta/astryx`. [reel](https://www.instagram.com/reel/DfhvvymIsTj/) +1
- **Awesome Claude Design** — 68 ready-made design systems for Claude. Saved as `voltagent/awesome-claude-design`. [reel](https://www.instagram.com/reel/DdXFyD1AX3T/)
- **Awwwards MCP** — Lets the agent collect references from award-winning sites before it builds. Saved as `insane0777/awwwards-mcp`. [link shown](https://github.com/INSANE0777/Awwwards-mcp) [reel](https://www.instagram.com/reel/DfhuN7yAX8P/)
- **Better-than-default website recipe** — Start from pictures, get several designs, pick one and refine it. Another reel (Tracewood) starts from a flat first build and improves it in a repeated loop. [reel](https://www.instagram.com/reel/DghwwgUBuPk/) +1
- **Brand Identity** — Designs a logo, fonts and colours together as one system. Saved as `fatihaydost/brand-identity-skill`. [link shown](https://github.com/fatihaydost/brand-identity-skill) [reel](https://www.instagram.com/reel/DfhuN7yAX8P/)
- **Brandkit** — Turns a rough idea into a full brand board. [reel](https://www.instagram.com/reel/DbD5zDoBGXM/)
- **Design DNA** — Extracts a site's visual style and reusable design tokens. [reel](https://www.instagram.com/reel/DfLi28gJp7A/)
- **Design Extract** — Point at any website and reuse its colours, fonts and spacing. [reel](https://www.instagram.com/reel/DfVVhQ6gGC-/) +1
- **Design Motion Principles** — Adds sensible timing and easing to interface motion. Saved as `kylezantos/design-motion-principles`. [reel](https://www.instagram.com/reel/DdXFyD1AX3T/)
- **DESIGN.md collections** — Ready design systems (Apple, Stripe, Linear, Notion and others) as one file Claude can read. A Chrome extension can make one from any site. Saved as `voltagent/awesome-design-md`. [reel](https://www.instagram.com/reel/DcfGk1SRmaA/) +7
- **Designer Skills Pack** — Works out what to make and how it should work before any visuals. [reel](https://www.instagram.com/reel/DfPvzSav6s0/)
- **Dimensional Drawing** — Draws components as technical spec sheets. Saved as `enesozturk/dimensional-drawing`. [link shown](https://github.com/enesozturk/dimensional-drawing) [reel](https://www.instagram.com/reel/DfhuN7yAX8P/)
- **Emil Kowalski's skills** — Rules for good interface animation, plus Apple-style interface principles (instant response, natural motion). Saved as `emilkowalski/skills`. [link shown](https://github.com/emilkowalski/skills) [reel](https://www.instagram.com/reel/DfhuN7yAX8P/) +5
- **extract-design-system** — Pulls colours, type and spacing from a site into design tokens. Saved as `arvindrk/extract-design-system`. [reel](https://www.instagram.com/reel/Dehiqp7jRkL/)
- **Frontend Design (official)** — Helps Claude pick a visual direction that fits the product instead of purple gradients. [reel](https://www.instagram.com/reel/DfPvzSav6s0/) +9
- **Genjutsu** — Claude skill for interface motion and full landing pages. [reel](https://www.instagram.com/reel/DeMQYDSz3i-/) +4
- **Google Stitch** — Describe an app, get the screens, then send the design to Claude Code through MCP. [reel](https://www.instagram.com/reel/DZ2wiBNF6DU/) +1
- **Google's free AI tools** — Pomelli (website to social posts), Opal (small AI apps), Antigravity (coding) and MixBoard (image boards). [reel](https://www.instagram.com/reel/Dbde8q6TR0G/)
- **Hallmark** — Builds a page from a set of design themes, then checks it in a real browser for signs that it looks AI-made. Saved as `nutlope/hallmark`. [reel](https://www.instagram.com/reel/DfVFkDwtC92/) +9
- **Impeccable** — Design commands and anti-pattern rules that polish a page, with live editing in the browser. Saved as `impeccable`. [link shown](https://github.com/pbakaus/impeccable) [reel](https://www.instagram.com/reel/De9xtatjg1h/) +15
- **jakubkrehel design skills** — Six skills: Better Interface (ranked review), Explain Interface (how a site was built), Variant (several versions), Interface Review, Build Design (Figma or image to UI) and Better Accessibility. [link shown](https://github.com/jakubkrehel/skills) [reel](https://www.instagram.com/reel/DfVTwF2iVF_/)
- **Kestrel** — One command designs a portfolio in three concepts, builds it and tests it on desktop and mobile. [reel](https://www.instagram.com/reel/De9NILOAWg6/)
- **Lexington Themes** — Tailwind and Astro themes with a design file you can give to Claude. *Note: Paid bundle.* [reel](https://www.instagram.com/reel/Dez5qiDD3kp/)
- **make-interfaces-feel-better** — Teaches shadows, spacing and hover states that make a page feel finished. [reel](https://www.instagram.com/reel/DenEb8tjHiC/)
- **MotionSites** — Claude skill and web builder for cinematic landing pages, plus a library of animated templates and prompts. [link shown](https://github.com/Motionsites-AI/claude-skill) [reel](https://www.instagram.com/reel/DfKuVtDBr2K/) +2
- **Oil UI** — Builds several design directions side by side so you can pick one. *Note: There is a separate paid Pro version.* Saved as `oil-oil/oil-ui`. [link shown](https://github.com/oil-oil/oil-ui) [reel](https://www.instagram.com/reel/DfhuN7yAX8P/)
- **Open Design** — Makes websites, apps, decks and dashboards from design systems, using any coding agent or free model. [reel](https://www.instagram.com/reel/DcFr5UYNM7Y/) +1
- **Paper** — A design canvas made for agents: capture a live site as editable layers and let Claude edit it. [reel](https://www.instagram.com/reel/DeRy5O9IIb6/)
- **React Best Practices (Vercel)** — Vercel's performance rules for React and Next.js code. Saved as `vercel-react-best-practices`. [reel](https://www.instagram.com/reel/DeAQNq_J4_z/)
- **Runable** — Builds and publishes an interactive page from a prompt. [reel](https://www.instagram.com/reel/DfBOvaHoT_B/)
- **scroll world** — Helps Claude build an Apple-style scrolling site. [reel](https://www.instagram.com/reel/DcyugSio18y/)
- **scroll-craft** — Scrolling-website repository for Claude. *Note: Named only in a list.* [reel](https://www.instagram.com/reel/De9wT1OhYOs/)
- **Skill UI** — Turns a website's design system into rules Claude can follow. [reel](https://www.instagram.com/reel/DbyJNRdPyCj/)
- **Skills by Elaya** — Asks who the page is for, what they should do and why they are not buying yet, then builds the landing page. [reel](https://www.instagram.com/reel/DfOJxegPQmA/) +1
- **Spatial Sites** — Gallery of cinematic websites you can download. [reel](https://www.instagram.com/reel/Dg8GTrIhev_/)
- **Stageshow** — Makes animated product demos and bento grids for a landing page. Saved as `benjitaylor/skills`. [link shown](https://benji.org/stageshow) [reel](https://www.instagram.com/reel/DfhuN7yAX8P/)
- **Taste Skill** — Gives Claude an art direction and real photos, then checks its own screenshots and fixes the biggest problems. Saved as `leonxlnx/taste-skill`. [link shown](https://github.com/Leonxlnx/taste-skill) [reel](https://www.instagram.com/reel/DfVFkDwtC92/) +13
- **UI UX Pro Max** — Large design library (styles, colours, fonts and rules) that Claude searches while building. Saved as `ui-ux-pro-max`. [link shown](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) [reel](https://www.instagram.com/reel/DfHs_zkB-zi/) +9
- **Unslop** — Finds what makes a finished screen look AI-made and redesigns it. Saved as `heydamir/unslop`. [link shown](https://github.com/heydamir/unslop) [reel](https://www.instagram.com/reel/DfMB84QAtoL/) +3
- **UX/UI Agent (Senior Design Architect)** — /design-code turns a rough idea into a page with tokens, reusable components and accessibility. *Note: Several reels use the same demo page.* [reel](https://www.instagram.com/p/DXhWr2agNnE/) +5
- **Vercel agent-skills collection** — Vercel's own set of skills for React, web design checks and deployment. Saved as `vercel-labs/agent-skills`. [reel](https://www.instagram.com/reel/De3S2C3P7yb/) +1
- **Web Design Guidelines (Vercel)** — Checks code against Vercel's interface rules. Saved as `web-design-guidelines`. [reel](https://www.instagram.com/reel/DflqFezBi7N/) +2

## UI components and inspiration

- **21 design resource sites** — One reel lists 21 sites: Minimal Gallery, Kage, AppShot Gallery, Component Gallery, Refero Styles, Jiro, VibePrompt, Aceternity UI, Magic UI, Motion Primitives, Kinetics, MicroKit UI, Uiverse, mapcn, Liquid Glass, Kitbitz, 3dicons and others. [reel](https://www.instagram.com/p/DeTdabkG7hK/) +1
- **21st.dev** — Components your agent can search and install through Magic MCP. Saved as `21st-dev/magic-mcp`. [reel](https://www.instagram.com/reel/DfSwAPyD3Sn/) +5
- **Aceternity UI** — 200+ animated parts for landing pages. [reel](https://www.instagram.com/p/DeTdabkG7hK/)
- **Coconut UI and Bklit UI** — Ready transitions, and fully animated dashboard charts. [reel](https://www.instagram.com/reel/DbL96sdolN8/)
- **Cult UI** — 150+ free animated shadcn components. [reel](https://www.instagram.com/reel/De9CZNaANU2/)
- **Getlayers** — Library of website templates with prompts to paste into an AI builder. [reel](https://www.instagram.com/reel/DeXZ__MuNl-/) +3
- **Mobbin with Firebase, RevenueCat and Stripe MCPs** — Real app screens for reference, then the database and subscriptions handled through MCP. [reel](https://www.instagram.com/reel/DenAHoEOKco/) +1
- **Navbar, footer and section galleries** — Galleries for single page parts: navbar.gallery, footer.design, cta.gallery, 404s.design, unsection.com, bentogrids.com and 60fps.design. [reel](https://www.instagram.com/reel/Ddc6sqzMSn5/)
- **OriginKit** — Customisable animated 3D web components. [reel](https://www.instagram.com/reel/DcbmdBdOItH/)
- **Prompt libraries for websites** — Copy-paste website prompts: SceneAI, Scrolltide, cast.ai and Relay. [reel](https://www.instagram.com/reel/DdO-gzeuWGW/) +3
- **React Bits** — Copy-paste animated React components and backgrounds. [reel](https://www.instagram.com/reel/DePLcw_Dbwo/)
- **React Vibe** — Motion-first React components you copy in. [reel](https://www.instagram.com/reel/DfKX6GzI_Zr/)
- **shadcn/ui** — Clean components you copy into your project and own. An MCP server lets Claude add them. [reel](https://www.instagram.com/p/DeTdabkG7hK/) +2
- **Sites with strong motion** — pear.no, cosmos.so, inkwell.linch and igloo.inc, plus portfolio sites, for ideas. [reel](https://www.instagram.com/reel/DdzpkF4BDP7/) +2
- **Skiper UI** — Uncommon animated components. *Note: Part free, part paid once.* [reel](https://www.instagram.com/reel/Dex8Hu5S-O0/)
- **Thinking Orbs** — Nine small loading animations for AI states such as thinking or searching. [reel](https://www.instagram.com/reel/DdgPH-poGbJ/)
- **transitions.dev** — Polished transitions for modals and dropdowns. [reel](https://www.instagram.com/reel/DenEb8tjHiC/)
- **tweakcn** — Visual theme editor for Tailwind and shadcn. [reel](https://www.instagram.com/reel/De--q5Cm9tG/)
- **Uiverse** — Thousands of community-made interface elements to copy. [reel](https://www.instagram.com/p/DeTdabkG7hK/)
- **Vanta.js** — Animated 3D backgrounds such as clouds and waves. [reel](https://www.instagram.com/reel/Ddh2J6Zppgb/)
- **Vengeance UI** — Animated sections and landing pages, free. [reel](https://www.instagram.com/reel/Dex8Hu5S-O0/)

## Web animation and 3D

- **Anime.js** — One light library for most web animation. [reel](https://www.instagram.com/p/DeTdabkG7hK/) +1
- **Animos** — Web animation templates made in the browser. [reel](https://www.instagram.com/reel/DeHcIA9M1zR/)
- **Blender MCP** — Lets Claude control Blender to build scenes, characters and animation. Saved as `ahujasid/mcp-for-blender`. [reel](https://www.instagram.com/reel/Dgz9N6Mhup0/) +1
- **Cursor-following 3D character** — A recipe: image, then video, then a Framer component that follows the cursor. [reel](https://www.instagram.com/reel/DcbGu4zMc8Q/)
- **Gather (be-of-dao.com)** — Browser playground that turns photos into particles that react to sound. *Note: No export.* [reel](https://www.instagram.com/reel/De4bF5VONmP/)
- **GSAP** — Advanced timelines and scroll animation; official skills teach Claude to use it. Saved as `gsap-core`. [reel](https://www.instagram.com/reel/DfLi28gJp7A/) +3
- **Hairline** — Creates clean line-drawn isometric animations from a prompt, as one HTML file. *Note: Reels 260 and 277 describe a similar skill without naming it.* Saved as `lucasmarkes/hairline`. [reel](https://www.instagram.com/reel/Dgyt8olot9m/) +3
- **Hunyuan3D** — Turns one photo into a detailed 3D model. [reel](https://www.instagram.com/reel/Dgz9N6Mhup0/)
- **img2threejs** — Turns one photo into an interactive 3D model made of code. [reel](https://www.instagram.com/reel/DeKJZ_AS_c_/)
- **Lenis** — Very smooth page scrolling. [reel](https://www.instagram.com/reel/DePLcw_Dbwo/)
- **MapAnything** — Turns a few photos or a video into a full 3D scene. [reel](https://www.instagram.com/reel/Dgz9N6Mhup0/)
- **Motion (formerly Framer Motion)** — Easy animations for React websites. [reel](https://www.instagram.com/reel/DfSwAPyD3Sn/) +4
- **Motion Design and Animate skills** — Skills that improve timing, easing and animation flow. [reel](https://www.instagram.com/reel/DfLi28gJp7A/)
- **Narva AI for architects** — Turns a floor plan and textures into realistic room views with different lighting. [reel](https://www.instagram.com/reel/DSatVWBjEkY/)
- **Poly Haven** — Free library of textures, materials and lighting. [reel](https://www.instagram.com/reel/Dgz9N6Mhup0/)
- **Prompt Motion** — Collection of animations with the exact prompt behind each one. [reel](https://www.instagram.com/reel/DfSMsi5jj9J/) +2
- **reanimate** — Takes apart any animation, rebuilds it in your own code, films the copy and compares it frame by frame. [link shown](https://github.com/NiazMorshed2007/reanimate) [reel](https://www.instagram.com/reel/DgDeUtvsTqo/)
- **room-from-photos** — Give Claude photos of your room and it builds a 3D room you can rearrange in the browser. *Note: The reel does not name it; matched by its features. Small project with a Russian guide and a short English part.* [link shown](https://github.com/irina196618-rgb/room-from-photos) [reel](https://www.instagram.com/reel/De0E_SykTnW/)
- **StringTune** — Scroll animations for a website, set up through Claude Code. [reel](https://www.instagram.com/reel/Dd30poYhlfP/)
- **Teardown** — Turns one photo of a machine into a 3D model you can spin and take apart in the browser. Saved as `elvarofficial/teardown`. [reel](https://www.instagram.com/reel/DfLmQwWp5E8/) +1
- **Three.js** — 3D scenes in the browser, including interactive 3D dashboards from real shop data. Saved as `cloudai-x/threejs-skills`. [reel](https://www.instagram.com/reel/Dgg5M5SOyV7/) +3
- **UniRig** — Adds a skeleton to a model so it can be posed and animated. [reel](https://www.instagram.com/reel/Dgz9N6Mhup0/)

## Making video with code

- **Anatomy** — Turns a flat image or an idea into a layered 3D or interactive diagram that explains how something works. [reel](https://www.instagram.com/reel/DfVABp6hald/) +5
- **Annotated Illustrations (Ian)** — Explores a codebase and draws a simple hand-drawn map of how it works. Saved as `ian-xiaohei-illustrations`. [reel](https://www.instagram.com/reel/DdiMCgRz2dA/)
- **Archify** — Turns one sentence, or a codebase, into an interactive architecture diagram you can click through, showing services, databases and how files depend on each other. Saved as `tt-a1i/archify`. [link shown](https://github.com/tt-a1i/archify) [reel](https://www.instagram.com/reel/De6hmHyDS4Z/) +3
- **Awesome Opus 5.5 Videos** — About 500 motion clips made by Claude, with the prompts behind them. [reel](https://www.instagram.com/reel/DfuwbgzOL6s/) +1
- **Claude Animated Shorts** — Makes 55-70 second vertical cartoon shorts on your own PC. [link shown](https://github.com/mromidev/claude-animated-shorts) [reel](https://www.instagram.com/reel/DfWWhmLHIO_/)
- **Diagram Design** — Clean diagram templates for Claude Code. [reel](https://www.instagram.com/reel/Dfk2uNxMGkp/) +2
- **huashu-motion** — Lets agents make product launch films from code, with music and a browser editor. [reel](https://www.instagram.com/reel/DfSxvIbCltc/) +1
- **HyperFrames** — HeyGen's open-source video engine: writes the script, designs the scenes and renders motion graphics on your own computer. Saved as `heygen-com/hyperframes`. [reel](https://www.instagram.com/reel/DfdNBt1iN0C/) +8
- **Hypit** — Rebuilds the format of a trending reel (captions, b-roll, effects) so you can swap the host, hook or product. *Note: You pay the model costs.* [reel](https://www.instagram.com/reel/DenC99pp7OS/) +2
- **Lemo-Opuscar** — Makes animated films entirely from code in dozens of styles. Saved as `lemo-opuscar`. [reel](https://www.instagram.com/reel/DfcLoDvEgMg/) +2
- **Motion studio stack** — 20 repositories for a full animation pipeline in Claude Code: Remotion, Motion Canvas, GSAP, Rive, Three.js, React Postprocessing, Tone.js and FFmpeg. [reel](https://www.instagram.com/reel/Dgg5M5SOyV7/) +1
- **Motion.so connector** — Connects Claude to a service that makes promo videos. [reel](https://www.instagram.com/reel/DfAKl1jxBbd/)
- **motionmaxxing** — Agent skill that turns rough AI motion graphics into designer-looking films with staged checks. [reel](https://www.instagram.com/reel/Dgw_REyM9Op/) +1
- **onetake** — Makes one continuous camera move. The same reel lists Collage B-roll and Claude Animation Base. [reel](https://www.instagram.com/reel/DeY3eWhElMO/)
- **OpenMontage** — Open-source video studio run by agents: shoots, cuts and exports. Saved as `calesthio/openmontage`. [reel](https://www.instagram.com/reel/DfX1yFIh9XT/) +8
- **Paper Lab** — 12 agents turned 64 research papers into playable simulations, with other agents checking them against the papers. [reel](https://www.instagram.com/reel/De5rNo7A2yl/)
- **raea** — Lets Claude Code make videos, 3D and games on your own graphics card. [reel](https://www.instagram.com/reel/DfnnQVCACfm/)
- **rea-video** — Breaks a video down shot by shot and tells you how to remake it. Saved as `juneyaooo/rea-video`. [reel](https://www.instagram.com/reel/DfnsqGEv-OA/)
- **ReelMimic** — Studies a reference video and makes a new one with the same shot lengths, beat and colours. *Note: Takes 1-3.5 hours per 30-60 seconds.* [reel](https://www.instagram.com/reel/Deibz1qFJBr/)
- **Remotion** — Builds full videos in React, with official skills for Claude. Saved as `remotion-dev/remotion`. [reel](https://www.instagram.com/reel/Dgg5M5SOyV7/) +2
- **Stack Diagram** — Turns one sentence about your tech stack into an architecture diagram with official logos. [link shown](https://github.com/caru-ini/stack-diagram) [reel](https://www.instagram.com/reel/DfRPWLOkZm-/)

## AI video, image and voice

- **Coucou** — Free dictation and a note-taker for calls. [reel](https://www.instagram.com/reel/Dfa5nZSIMeS/)
- **Earshot** — Creates a fitting sound effect with code. Saved as `leonxlnx/earshot`. [reel](https://www.instagram.com/reel/Df4YHpkDppm/)
- **Generate skill** — Claude picks the image or video model, finds the cheapest provider and saves the results, with spending limits. [reel](https://www.instagram.com/reel/DdolgdJjHMc/)
- **Genjutsu open-source workflow** — Free GitHub tool that swaps the person in a clip for a new character and keeps the scene and sound. *Note: The tool is free, but each Seedance video costs money. Use only with the person's consent.* [link shown](https://github.com/sirioberati/Genjustsu-Open-Source-Workflow) [reel](https://www.instagram.com/reel/DgN5IJwKPap/)
- **Handy** — Free offline speech-to-text for Mac. [reel](https://www.instagram.com/reel/DfIM7fyIZXI/)
- **Higgsfield** — Paid platform that generates and edits images and video; connects to Claude. *Note: Paid; "unlimited" offers are promotions.* [reel](https://www.instagram.com/reel/DbFGx85MQpa/) +3
- **Hunyuan Video** — Open-source image-to-video model you can run locally. *Note: One reel notes about 60 GB of memory for local use.* [reel](https://www.instagram.com/reel/DeuI4iMgq9l/)
- **LTX 2.5** — Open-source video model by Lightricks that runs on your own computer and keeps characters consistent. [reel](https://www.instagram.com/reel/DeXXn3Ggbpj/) +2
- **Omni Flash timelapse prompt** — Prompt for a 10-second building timelapse. Reel 244 does the same with Seedance and a reference image. [reel](https://www.instagram.com/reel/DdrdBZLo08N/) +1
- **Open Generative AI (formerly Open Higgsfield)** — One open-source studio for around 200 image, video and lip-sync models. *Note: The app is free, but generation needs a paid MuAPI key.* [reel](https://www.instagram.com/reel/DfcZ-awsIXj/) +9
- **Openjutsu** — Swaps the person in a video for your character. *Note: Use only with the person's consent.* [reel](https://www.instagram.com/reel/DfYzkbVkiQz/)
- **Openverse** — Claude searches and downloads from 5 million openly licensed audio clips. *Note: Check each clip's licence.* [reel](https://www.instagram.com/reel/Df4YHpkDppm/) +1
- **OpenWhispr** — Hold a hotkey and talk, and it types for you, even offline. Replaces Wispr Flow. [reel](https://www.instagram.com/reel/Dg61zlHJTWF/) +3
- **Real SFX** — Looks at your footage, finds where sound is needed and adds clips from your own library. [reel](https://www.instagram.com/reel/Df4YHpkDppm/)
- **UniFace** — Python library that finds faces and landmarks and estimates age, emotion and gaze. *Note: Privacy risk; the EU bans emotion recognition in schools and workplaces.* [reel](https://www.instagram.com/reel/DfHivX5sqHQ/) +1
- **Voicebox** — Local voice studio: clone a voice, dictate with a hotkey, and an MCP server for agents. *Note: Clone only voices you have permission to use.* [reel](https://www.instagram.com/reel/DeeDxoviDEE/) +1
- **VoiceStudio** — Clones or designs a voice, dubs video, transcribes and narrates audiobooks on your own computer. *Note: Clone only voices you have permission to use.* [reel](https://www.instagram.com/reel/DfSXw02oCz4/) +10
- **Wan 2.2 with ComfyUI** — Claude Code drives a free video model on your own graphics card. *Note: Runs on your own graphics card.* [reel](https://www.instagram.com/reel/Dg8TO5mBwvl/) +2
- **Weekly AI launch roundup** — Six launches, including Kyutai Pocket TTS (small voice model for a normal processor), Grok Imagine 2, Muse Code and Qwen3.8-Max. *Note: News, not one tool.* [reel](https://www.instagram.com/reel/Db0vxQexdJI/)
- **Weekly AI news (SANA-WM and others)** — Names SANA-WM, PentAGI, Reflection Beam, Gemini 4 Argon, Locally Uncensored and DeepSeek V4.1-Flash. *Note: News, not one tool.* [reel](https://www.instagram.com/reel/Deo925ayzJ9/)
- **Weekly open-source roundup** — Names Tencent Hy-MT2 (offline translator), Qwen Image 2.1 Turbo and Xiaomi MiMo. *Note: News, not one tool.* [reel](https://www.instagram.com/reel/DeW9C7sRmHM/)

## Reading and learning from video

- **Claude Academy** — Anthropic's free official courses with certificates. [reel](https://www.instagram.com/reel/DegpqGhPy7u/)
- **Claude Code learning resources** — claude-code-best-practices, Understand Anything, Claude Code System Prompts and Awesome Claude Code. [reel](https://www.instagram.com/reel/DezlFWyivmy/)
- **Claude Video (/watch)** — Lets Claude watch a YouTube video through its transcript and screenshots, then answer or turn it into a skill. Saved as `watch`, `bradautomates/claude-video`. [reel](https://www.instagram.com/reel/DfXcY28peC5/) +7
- **DeepTutor** — Tutor that splits a subject into steps, quizzes you, repeats only what you got wrong and can make narrated video lessons. *Note: The reel does not name it; matched by its features and licence.* [link shown](https://github.com/HKUDS/DeepTutor) [reel](https://www.instagram.com/reel/DfSlY7hDlGp/)
- **Doomscroller** — Turns your saved Instagram reels into workflows Claude can run. [reel](https://www.instagram.com/reel/Df7epBulaN6/) +1
- **LearnHarness** — Teaches you instead of only giving the answer. [reel](https://www.instagram.com/reel/DfkBMFcsTkt/)
- **Teach** — Builds lessons and cheat sheets and tracks your progress. [reel](https://www.instagram.com/reel/DfVABp6hald/) +1
- **Understand Anything** — Turns a codebase into an interactive knowledge graph you can ask questions. [reel](https://www.instagram.com/reel/DgCyDvchtP-/) +1

## Rebuilding and reverse-engineering software

- **API Anything** — Turns what you do on a website into direct API calls, so agents do not need a browser. Saved as `api-anything`. [reel](https://www.instagram.com/reel/DeON0MOB5oi/)
- **ArtCraft suite** — Free Rust versions of Photoshop (PhotoCraft), Word, Excel, PowerPoint and other Adobe apps. *Note: Early beta; features are missing.* Saved as `storytold/photocraft`. [reel](https://www.instagram.com/reel/DeQB4aDOA0x/) +4
- **Ask the agent to build a CLI** — When a tool has no MCP server, tell the agent to build itself a command-line tool for it. [reel](https://www.instagram.com/reel/Db1P-TOSkZl/)
- **CLI-Anything** — Creates a command-line tool for desktop apps such as Blender or OBS, so Claude can control them without screenshots. [reel](https://www.instagram.com/reel/Dg5RXMJAXeW/) +4
- **Craft Anything** — Rebuilds a website, game or app in Rust and keeps comparing it with the original. *Note: Respect the original's copyright.* [reel](https://www.instagram.com/reel/Df2auq3Ecu8/) +2
- **fast-anything** — Finds the slowest functions in an app and rewrites only those in Rust. [reel](https://www.instagram.com/reel/DgL6rAvImS3/)
- **Floorplan** — Draws a plain-English map of your whole app and traces what happens step by step. *Note: Reel 166 describes the same thing without naming it.* [reel](https://www.instagram.com/reel/DfKC9sgoA6Z/) +2
- **REA (Reverse Engineer Anything)** — Traces how an app or website works so you can understand it or rebuild a feature. *Note: Copying someone's design or code can break their terms or copyright.* Saved as `rea`, `reverse-engineer-anything`. [reel](https://www.instagram.com/reel/DfxKTJVBoHh/) +4
- **Replica** — 11 skills that study an app you use, rank user complaints and rebuild the functions without copying its brand. Saved as `jakeschincariol/replica-skill`. [reel](https://www.instagram.com/reel/DfabJKwk2gw/) +4
- **Reverse API Engineer** — Records the requests a website makes and writes an API client for it. *Note: Many sites forbid this in their terms.* Saved as `kalil0321/reverse-api-engineer`. [reel](https://www.instagram.com/reel/DeuPC8oPU8v/) +1
- **rust-anything** — Rewrites a Python or Node app in Rust one piece at a time, teaching you Rust as it goes. [reel](https://www.instagram.com/reel/DgNo_lQsni8/) +1
- **Scan (foglamp.dev)** — One prompt turns a repository into an interactive map. [reel](https://www.instagram.com/reel/Da6Jl_jSEqW/)

## Security and privacy

- **20 attacks to test your app against** — Real attacks to check a vibe-coded app for, such as a flood of requests, an overlong username that passes a password check, a regex that freezes the site and look-alike letters that steal accounts. *Note: The reels describe only some of the 20. Test only apps you own.* [reel](https://www.instagram.com/reel/DfzvrBasat7/) +1
- **bla** — Feeds false trails to an AI that tries to reverse-engineer your app. [reel](https://www.instagram.com/reel/DfgXrSDNn8b/)
- **Claude-BugHunter** — Built from 681 real bug reports, for bug bounty work. *Note: Authorised targets only.* [link shown](https://github.com/elementalsouls/Claude-BugHunter) [reel](https://www.instagram.com/reel/DgGW7g2DDEX/)
- **Claude-Red** — 78 security-testing skills loaded on demand. *Note: Authorised testing only.* [reel](https://www.instagram.com/reel/DdSaxEKjhg_/)
- **Cloudflare Security Audit skill** — Maps an app, sends agents to hunt for holes, then a sceptic agent tries to disprove each finding. Saved as `cloudflare/security-audit-skill`. [reel](https://www.instagram.com/reel/DfgXrSDNn8b/) +10
- **Cybersecurity skill lists** — Ranked list: Claude Cybersecurity, OWASP Skill, AgentGuard, BugHunter, Trail of Bits skills and others. [reel](https://www.instagram.com/reel/Dew5OaVgfmG/) +2
- **Geo Sleuth** — Works out where a photo was taken from bridges, mountains and plants. *Note: Privacy risk; do not use it to locate private people.* Saved as `oldcircle/geo-sleuth`. [reel](https://www.instagram.com/reel/DeLYeCADkqg/)
- **remove-your-data** — Files opt-outs and deletion requests with people-search sites and checks again weekly. Saved as `k7cfo/remove-your-data`. [link shown](https://github.com/k7cfo/remove-your-data) [reel](https://www.instagram.com/reel/DgT-ZT6sWLb/) +1
- **RuView** — Detects presence and movement from changes in Wi-Fi signals, without a camera. *Note: Privacy risk in shared homes.* [reel](https://www.instagram.com/reel/DgJjsG2OOfD/)
- **Security Guidance (official)** — A second Claude checks each change for risky code. *Note: Uses your Claude plan limits. Checked 2026-12-15, see github-repos/plugins/development.md.* [link shown](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/security-guidance) [reel](https://www.instagram.com/reel/DeRmssytHV_/) +2
- **SkillSpector (NVIDIA)** — Scans a skill for prompt injection, data theft and malicious code before you install it. Saved as `skillspector`. [reel](https://www.instagram.com/reel/DfMtnDUyef_/) +3
- **Strix** — AI agents attack your own running app and show working proof of each hole. *Note: Use only on systems you own or may test.* [reel](https://www.instagram.com/reel/Dfgg5UnN6xQ/) +3
- **trufflehog** — Finds leaked API keys and passwords in code. [reel](https://www.instagram.com/reel/DfgXrSDNn8b/)
- **watermarks-remover** — Finds and removes hidden data and invisible characters that mark a file as AI-made. Saved as `watermarks-remover`. [reel](https://www.instagram.com/reel/DfmkQTJt7lZ/)

## Web access, browsers and connectors

- **Agent Reach** — Lets Claude read YouTube, Reddit, X, Instagram and other platforms without API keys. *Note: Check each platform's terms.* Saved as `panniantong/agent-reach`. [reel](https://www.instagram.com/reel/DfSMsi5jj9J/) +7
- **agent-browser (Vercel)** — Drives a real browser for Claude. [reel](https://www.instagram.com/reel/DbQgCnwERZr/)
- **Browser Use** — Browser agent that opens pages, clicks and fills forms. [reel](https://www.instagram.com/reel/DeCZn6JMmYf/) +3
- **Chrome DevTools MCP** — Lets Claude see console errors, network requests and the page in Chrome. Saved as `chromedevtools/chrome-devtools-mcp`. [reel](https://www.instagram.com/reel/Dd4LrTSsx0i/)
- **Chrome MCP** — Connects Claude to your open Chrome tabs. [reel](https://www.instagram.com/reel/DfciJ5tSxEz/) +1
- **Composio** — Connects Claude to 1,500+ apps at once. [reel](https://www.instagram.com/reel/DfdVA14ShoG/) +2
- **EasySpider** — Click-to-scrape tool with no code. [reel](https://www.instagram.com/reel/DcbxXZnFYRh/)
- **Firecrawl** — Reads any website as clean text, including brand colours and competitor pages. Saved as `firecrawl/firecrawl`. [reel](https://www.instagram.com/reel/DfdVA14ShoG/) +5
- **Google Workspace CLI** — Controls Google Workspace from the terminal. [reel](https://www.instagram.com/reel/De9wT1OhYOs/) +1
- **Jev and Jev Ultrafast** — A model that returns decisions (category, urgency, score) with a confidence level instead of text. A browser-agent version is claimed to be far faster and cheaper than Claude. *Note: Benchmarks come from the reels only.* [reel](https://www.instagram.com/reel/DdrNuZNETR2/) +4
- **Laya** — A free local alternative to Jev for small decisions such as lead scoring. Saved as `nandhakishorm/laya`. [reel](https://www.instagram.com/reel/DeNNEKkCZfX/) +1
- **n8n with Claude** — n8n MCP gives Claude knowledge of 2,000+ n8n nodes. Another reel builds a workflow from example JSON files. [reel](https://www.instagram.com/reel/DemNWrcvzCI/) +2
- **Obscura** — Open-source headless browser (one with no window) built for AI agents and web scraping; lighter than running Chrome. *Note: The reel promotes getting past bot protection; respect each site's rules.* Saved as `obscura`. [link shown](https://github.com/h4ckf0r0day/obscura) [reel](https://www.instagram.com/reel/DfOnojTRLbF/)
- **Page Agent (Alibaba)** — An agent inside your web page that users control in plain language. [reel](https://www.instagram.com/reel/DeT7eDXvFvB/)
- **Perplexity connector** — Live web research inside Claude. [reel](https://www.instagram.com/reel/DfdVA14ShoG/) +6
- **Playwright** — Lets Claude control a browser, fill forms, take screenshots and test an app. Available as a CLI and an MCP server. Saved as `microsoft/playwright`. [reel](https://www.instagram.com/reel/DfdVA14ShoG/) +11
- **PostHog** — Finds bugs and where customers drop off. [reel](https://www.instagram.com/reel/DfdVA14ShoG/) +2
- **Scrapling** — Scraper that survives page redesigns and mimics browsers. *Note: Getting past bot checks can break a site's terms.* Saved as `d4vinci/scrapling`. [reel](https://www.instagram.com/p/DedkCc6olmo/) +1
- **x402** — Lets an AI pay for services by itself. *Note: Real money with no person in the loop; set strict limits.* [reel](https://www.instagram.com/reel/DfbFmcdPSRg/)

## Free replacements for paid apps

- **AppFlowy** — Open-source Notion alternative where you keep your data. [reel](https://www.instagram.com/reel/Dg61zlHJTWF/) +3
- **Argus** — Shows and records what your PC is doing, so you can find the app that slowed it down. Saved as `ray-lea/argus`. [link shown](https://github.com/Ray-lea/Argus) [reel](https://www.instagram.com/reel/Dg4y_K1RoFU/)
- **Cal.diy / Cal.com** — Open-source booking page in place of Calendly. [reel](https://www.instagram.com/reel/Dfa2lDQpVBF/) +2
- **Cap** — Screen recording, in place of Loom. [reel](https://www.instagram.com/reel/Dg61zlHJTWF/) +3
- **Chatwoot** — Site chat and WhatsApp in one inbox, in place of Intercom. [reel](https://www.instagram.com/reel/Dg61zlHJTWF/) +3
- **Cicada** — Translates a live call so each person hears their own language, then writes the notes. [reel](https://www.instagram.com/reel/DgFw8w-xrJD/) +1
- **Concat** — Free offline video editor with captions and background removal. [reel](https://www.instagram.com/reel/DezcvtZD_uo/)
- **Evolution API** — Free WhatsApp API for your own app. *Note: Uses WhatsApp Web, so the number can be banned; use a spare number.* [reel](https://www.instagram.com/reel/De4YmP0Db6O/)
- **free-for-dev** — List of free hosting and service tiers for developers. [reel](https://www.instagram.com/reel/DcbxXZnFYRh/)
- **Indra OCR** — Turns scanned PDFs and tables into text offline in seconds. *Note: Weak on handwriting; free for personal use only.* [reel](https://www.instagram.com/reel/De6qVe1uDzY/)
- **Meetily** — Meeting notes made fully on your own machine. [reel](https://www.instagram.com/reel/DeT7eDXvFvB/)
- **Onyx** — Self-hosted AI chat. *Note: Named only in a list.* [reel](https://www.instagram.com/p/DedkCc6olmo/)
- **OpenCut** — Free video editor in place of CapCut, in the browser or on your computer. [reel](https://www.instagram.com/reel/DcAOVBqMq4F/)
- **OpenProject** — Project management in place of Asana. [reel](https://www.instagram.com/reel/Dfa2lDQpVBF/) +2
- **OpenSEO** — Keyword, rank and backlink tracking in place of Semrush. *Note: Data is pay-as-you-go.* [reel](https://www.instagram.com/reel/DeIB9ztu6k2/) +6
- **PPT Master** — Turns Word or PDF into an animated PowerPoint. [reel](https://www.instagram.com/reel/DgCyDvchtP-/) +1
- **public-apis** — List of 2,500+ public APIs in 51 categories, marked by whether each needs a key. Saved as `public-apis/public-apis`. [reel](https://www.instagram.com/reel/Dgcc5bDInnl/) +2
- **Recordly** — Turns raw screen recordings into polished demos with automatic zooms, in place of Screen Studio. [reel](https://www.instagram.com/reel/Dc_cSU9TbCD/)
- **twin** — One mouse and keyboard across Windows, Mac and Linux, with a shared clipboard. [reel](https://www.instagram.com/reel/DggHtP9TVQF/)
- **wacrm** — Shared WhatsApp team inbox with AI replies, contacts and a sales pipeline. [reel](https://www.instagram.com/reel/Dg1_8QUB8Ob/)
- **WeKnora** — Replaces Notion AI using a local model. [reel](https://www.instagram.com/reel/Derv5JKxwPs/)

## Local AI models and hardware

- **AirLLM** — Runs 70B and larger models on a 4 GB graphics card by loading one layer at a time. *Note: Slow (minutes per answer) and needs a lot of disk space.* [reel](https://www.instagram.com/reel/DeW7JHrgsXb/) +2
- **Ajax** — PewDiePie's uncensored model, a tune of Qwen 3.5 with refusals reduced. *Note: Fewer safety limits.* [reel](https://www.instagram.com/reel/DeMob02jVEy/)
- **ANR (Apex Neural Rendering)** — Free frame generation for games on older NVIDIA, AMD and Intel graphics cards, so they look smoother. *Note: Beta. The full source code and a licence are not published yet.* [link shown](https://github.com/apex-compute/ANR) [reel](https://www.instagram.com/reel/Dfw-Tx7DMld/)
- **Colibri** — Runs very large AI models on a home PC by streaming only the active part into memory. *Note: Slow compared with a hosted model.* [reel](https://www.instagram.com/reel/DgP1_cKMV9w/) +2
- **GPU Unlock** — Removes the half-speed limit on AI cores in GeForce cards, so AI work runs faster. *Note: Linux only. Changes how the driver behaves; read the risks first.* [link shown](https://github.com/Zagitta/gpu-unlock) [reel](https://www.instagram.com/reel/Dfkj_pkibT1/) +2
- **HomeDroid** — Turns an old Android phone into a home server for your own films (Jellyfin), photos (Immich), smart home and websites, without root access. *Note: Beta, installed from an APK file instead of the Play Store.* [link shown](https://github.com/sudiptacmd/homedroid) [reel](https://www.instagram.com/reel/DgZPZaxtT2Y/)
- **LM Studio, Ollama and Bionic** — Run private models on your own computer; pick one that fits your memory. [reel](https://www.instagram.com/reel/DXWK5DnypZI/) +1
- **Mesh LLM** — Splits a large model across several computers you own. [reel](https://www.instagram.com/reel/DfNECrty1vg/)
- **Nanbeige** — Free open model for coding and agent work. [reel](https://www.instagram.com/reel/DfNECrty1vg/)
- **WebAI** — Runs open models inside your browser. [reel](https://www.instagram.com/reel/DfNECrty1vg/)
- **Wi-Fi fix prompt** — Claude runs a speed test, finds what is using the connection and checks the router. You type the router password yourself. [reel](https://www.instagram.com/reel/DgJavFHs_lN/) +1

## Marketing, SEO and social media

- **/ads** — Researches competitors' ads and rewrites yours. [reel](https://www.instagram.com/reel/DfcqHdVBrOD/)
- **Blotato** — Connects Claude to your social accounts for posting. *Note: Paid service.* [reel](https://www.instagram.com/reel/DcO9N3HsE_U/)
- **Claude SEO** — Full technical SEO audit; pairs with Google Search Console. Saved as `agricidaniel/claude-seo`. [reel](https://www.instagram.com/reel/DgBVPFEOaA3/) +2
- **Content Principles** — Reviews a reel script against short-form research and points at the weak line. [reel](https://www.instagram.com/reel/De4ibTakWus/)
- **Harvey** — Finds business leads, writes a cold email and two follow-ups, and waits for your approval. *Note: Follow anti-spam rules.* [reel](https://www.instagram.com/reel/DenWmsGkzvK/)
- **Humanizer** — Finds signs of AI writing and rewrites the text without changing the facts. Saved as `humanizer`. [reel](https://www.instagram.com/reel/DgN7BUkBFhB/) +6
- **Instagram agent skill** — 13 skills that plan, write, caption, reply to and audit Instagram posts. Saved as `jakeschincariol/instagram-agent-skill`. [reel](https://www.instagram.com/reel/DgBVPFEOaA3/) +2
- **Kapso** — Connects Claude to WhatsApp's official API to answer messages and book appointments. *Note: Reply windows, opt-in and templates apply.* [reel](https://www.instagram.com/reel/DgKFD6PoBut/) +1
- **Marketing Psychology** — Applies 70+ principles such as loss aversion and charm pricing. [reel](https://www.instagram.com/reel/DfVABp6hald/) +1
- **Marketing Skills (Corey Haines)** — 50+ skills for copy, SEO, ads and email. Saved as `coreyhaines31/marketingskills`. [reel](https://www.instagram.com/reel/Dfl5cRYgUOM/) +4
- **Meta Ad Library with Claude** — Study which competitor ads run longest, then adapt the idea to your brand. [reel](https://www.instagram.com/reel/DfcqHdVBrOD/) +2
- **Notfair** — Audits a website and produces a marketing report covering SEO, AI search, ads and content. [reel](https://www.instagram.com/p/Cka0Ep_yXq9/) +4
- **Reel Radar** — Finds reels in your niche that beat the creator's normal numbers. [reel](https://www.instagram.com/reel/DgUdZh-Tqqp/)
- **SEO basics after an AI build** — Submit the site in Search Console, add a sitemap, keywords and page titles; an AI-built site is not indexed by itself. [reel](https://www.instagram.com/reel/DdgNt4EhcUA/) +2
- **social-media-skills** — One creator's own pack of social media skills. [reel](https://www.instagram.com/reel/DbQgCnwERZr/)
- **YouTube agent and virality skills** — Eleven skills that help run a YouTube channel (scripts, titles, thumbnails, edit lists, Shorts), plus one that rewrites viral ideas for your audience. [link shown](https://github.com/Jakeschincariol/youtube-agent-skill) [reel](https://www.instagram.com/reel/DgFKz76yf7L/)

## Business, research and decisions

- **Ambition** — Asks for a bigger, better version of the request and finds the goal behind it. [reel](https://www.instagram.com/reel/DfU_DgPij6F/) +2
- **ARIS (Auto-Research-In-Sleep)** — Claude and a second AI review your research paper and code overnight, run experiments and improve it in up to four rounds. *Note: Built for machine learning research; experiments need a GPU, and the score comes from an AI reviewer.* [link shown](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep) [reel](https://www.instagram.com/reel/DfS59iqk6yP/)
- **AutoResearch (Karpathy)** — Claude runs many small experiments by itself and keeps the improvements. [reel](https://www.instagram.com/reel/DXGQ6-2t11w/)
- **Business Skills** — Creates a 90-day growth plan with marketing, operations and finance sections. [reel](https://www.instagram.com/reel/DXl8RmoAqX5/) +5
- **Career Ops** — Job search agent: scans job boards, scores each job against your CV, tailors your CV and cover letter, and tracks applications. You press Submit. [link shown](https://github.com/career-ops-hq/career-ops) [reel](https://www.instagram.com/reel/DgCyDvchtP-/) +1
- **Claude connectors for daily work** — Connect Claude to calendar, email, Slack and Notion for a daily overview. [reel](https://www.instagram.com/reel/DeV1fyFiA8A/)
- **Claude for Financial Services** — Anthropic's example agents for pitch decks, valuation and month-end work. *Note: Data connectors are paid services.* [reel](https://www.instagram.com/reel/DeYHyOAOirx/)
- **Court skill** — Puts an idea on trial: one Claude argues for it, one against, and twelve Claude jurors vote with a reason each. *Note: The reels do not name the repository; matched by the 12 jurors and the COURT name.* [link shown](https://github.com/alexyc9381/court-skill) [reel](https://www.instagram.com/reel/DfcGHQFvmOb/) +1
- **Founder Skills** — 11 skills for researching an idea, competitors, pricing and planning. [reel](https://www.instagram.com/reel/DfpE0rBvEwT/)
- **Hormozi skills** — Business advice based on Alex Hormozi's public videos and playbooks. [reel](https://www.instagram.com/reel/DYWcL19xFLf/) +4
- **last30days** — Checks Reddit, X, YouTube and Hacker News for what people are saying now. Saved as `mvanhorn/last30days-skill`. [reel](https://www.instagram.com/reel/DfSMsi5jj9J/) +6
- **LLM Council** — Five advisers with different views and a chairman, to stop Claude just agreeing with you. Saved as `karpathy/llm-council`. [reel](https://www.instagram.com/reel/DZGTgwDlcrF/) +1
- **MiroFish** — Simulates a crowd of customers to predict how people will react to a launch. *Note: A simulation, not real customers.* [reel](https://www.instagram.com/reel/DdriJi7gDwp/) +3
- **Open financial and map dashboard (God's Eye View)** — Live map of flights and ships. [reel](https://www.instagram.com/reel/DdEoYyrPTbF/)
- **Roast Room** — A simulated board of business figures debates your decision and votes. *Note: Imitations, not the real people.* [reel](https://www.instagram.com/reel/Dew8QdCBmzR/)
- **Scientific Agent Skills** — 160+ skills for research work. [reel](https://www.instagram.com/reel/Ddl4bemIeyC/)

## Phones and mobile apps

- **Artemis (Google)** — Turns plain English into real phone automation on an Android device: opens apps, moves through the flow and reports the result. Useful for testing your own app. *Note: Google says it finishes over 99% of the AndroidWorld benchmark tasks; not tested here.* [link shown](https://github.com/google/artemis) [reel](https://www.instagram.com/reel/DfQIC9zj2Oj/)
- **Bird (Claude calls your phone)** — Claude Code phones you. *Note: Sponsored post with no details.* [reel](https://www.instagram.com/reel/DfeFZ70O_Lv/)
- **mirroir-mcp** — Lets Claude Code see an iPhone screen and tap, swipe and type. Saved as `jfarcand/mirroir-mcp`. [reel](https://www.instagram.com/reel/DgTe_fsgg79/)
- **Poki** — Uses an iPhone by itself: reads the screen, then taps, types and swipes in real apps. Installed once from a computer with one prompt. *Note: Runs on your own AI model account and can act in any app you open to it.* [link shown](https://github.com/JosssphZhou/poki) [reel](https://www.instagram.com/reel/DgN5-o_SG1C/)
- **Terminal Phone** — Shows a simulator or real iPhone in the terminal so Claude can test an app. [link shown](https://github.com/govijr/terminal-phone) [reel](https://www.instagram.com/reel/DgLwEzGu7t9/)
- **xtool** — Builds, signs and installs an iPhone app from Windows or Linux, without a Mac. *Note: Apple sign-in uses private methods; a spare Apple ID is advised.* Saved as `xtool-org/xtool`. [reel](https://www.instagram.com/reel/DgwsJwIilfd/) +1

## Trading (information only, high risk)

- **awesome-claude-trading** — Teaches quantitative trading with Claude as a tutor, with strategies and backtests. [reel](https://www.instagram.com/reel/DgwHrSbJNLL/)
- **Kronos** — Open model trained on price candles that predicts the next move. *Note: Predictions are unproven.* [reel](https://www.instagram.com/reel/DeyLvhbjkyW/)
- **Liquid and Quiver Quant** — Market data plus politicians' and insiders' disclosed trades. *Note: Paper-trade first.* [reel](https://www.instagram.com/reel/DeAYuSDIweJ/) +1
- **Self-improving trading agent** — Turns plain-English rules into code, tests them on five years of data and studies the losing trades. *Note: Good backtests do not mean future profit.* [reel](https://www.instagram.com/reel/DeNnxp5v_Fu/)
- **Stock research agents** — Three agents summarise reports, research the market and help with valuation. [reel](https://www.instagram.com/reel/Dbu9FKyMz5A/) +1
- **Trader skill pack** — 11 skills that scan charts, track news, set exits and replay past sessions. *Note: Paper trading by default; its own odds are near a coin flip.* [reel](https://www.instagram.com/reel/DgjzIgKt3lK/) +2
- **Trading-bot success stories** — Grok on Robinhood or Polymarket, and an arbitrage bot. *Note: Extreme profit claims with no proof; treat as hype.* [reel](https://www.instagram.com/reel/DefZBu2APrH/) +3
- **TradingAgents** — Simulated trading firm in which agents argue for and against a trade. *Note: Use a demo account.* [reel](https://www.instagram.com/reel/DeXbYPXxYGM/)
- **TradingView MCP** — Connects Claude Code to TradingView to read and draw charts. *Note: You can lose money; nothing here is advice.* [reel](https://www.instagram.com/reel/DexhQTzAoJc/) +1

## Where to find more skills

- **12 repositories for AI engineers** — OpenClaw, n8n, Ollama, Langflow, Dify, LangChain, Open WebUI, RAGFlow, CrewAI and others. [reel](https://www.instagram.com/reel/Det5MSrAdKw/) +1
- **22-skill list** — A short line on each skill, from gstack to social-media-skills. [reel](https://www.instagram.com/reel/DbQgCnwERZr/)
- **30-plugin list** — Longest list of plugins by name; most have their own entry here. *Note: Names only, no descriptions.* [reel](https://www.instagram.com/reel/DgCyDvchtP-/) +2
- **Anthropic Skills and plugin marketplace** — Official example skills and reviewed plugins. Saved as `anthropics/skills`. [reel](https://www.instagram.com/reel/DgCyDvchtP-/) +2
- **awesome-claude-skills (Composio)** — Collection with a file organiser, invoice organiser and meeting analyser. [reel](https://www.instagram.com/reel/De3S2C3P7yb/)
- **awesome-harness-engineering** — Reading list on building agent harnesses. [reel](https://www.instagram.com/reel/Ddl4bemIeyC/)
- **find-skills (Vercel)** — Describe what you need and it searches the skills.sh directory. *Note: Scan anything it suggests before installing.* Saved as `find-skills`. [reel](https://www.instagram.com/reel/De9t3OEi0W9/) +12
- **Skill Creator (Anthropic)** — Builds and tests your own skills. Saved as `anthropic-skill-creator`. [reel](https://www.instagram.com/reel/DbQgCnwERZr/) +1
- **Star-ranked skill lists** — Top-ten lists, best one first. They repeat the same names: Ponytail, Matt Pocock, Superpowers, Impeccable, Hallmark. *Note: Stars do not show quality or safety.* [reel](https://www.instagram.com/reel/Dfk2uNxMGkp/) +6

## Know-how: getting more from Claude

- **Advisor and effort settings** — Run on Sonnet with Opus as adviser, lower /effort for simple jobs, and use /usage to see what costs most. [reel](https://www.instagram.com/reel/DfQ5Iq1gyIj/) +4
- **AI stacks by type of user** — Five small sets: one tool to think, one to make and one to run things. [reel](https://www.instagram.com/reel/DfM2BbGDmM5/)
- **Choosing a model** — Opus for coding and hard thinking, Sonnet on medium for writing and routine work, Haiku for bulk jobs, research and file work. *Note: Model names change often.* [reel](https://www.instagram.com/reel/Dfmi1XJkoBX/) +5
- **Claude to Codex handover** — Share the session link so the other agent can continue when a limit runs out. *Note: Anyone with a shared link may see the chat.* [reel](https://www.instagram.com/reel/DdrbYn1tzew/)
- **CLAUDE.md and GOTCHA.md** — CLAUDE.md says how the project should behave; GOTCHA.md lists things that look normal but break. Keep CLAUDE.md under about 200 lines. [reel](https://www.instagram.com/reel/Dd0gP70olE2/)
- **Compacting and fresh chats** — Auto-compact makes summaries of summaries. Keep permanent rules in CLAUDE.md, write a handoff file, and use /clear for a new topic. [reel](https://www.instagram.com/reel/Df5Mzn1lCdn/) +5
- **Delete code with Claude** — After a feature, ask Claude for dead code, duplicates and unused routes. Commit first and protect webhooks and scheduled jobs. [reel](https://www.instagram.com/reel/Deb0R3wt9el/) +1
- **Files before agents** — Give an agent a folder structure first: role, knowledge, evals, handover and logs, so it does not forget. [reel](https://www.instagram.com/reel/Db7Vx2Hhf9c/) +1
- **Five layers of Claude Code** — CLAUDE.md for memory, skills for knowledge, hooks for guardrails, subagents for delegation, plugins for sharing. [reel](https://www.instagram.com/reel/DeKfFcqAJ8Z/) +1
- **Loop with a stop rule** — Set the goal, a score to reach and a maximum number of rounds, then let Claude build, check and fix. [reel](https://www.instagram.com/reel/DfS0h0Nqyi4/) +2
- **MCP and ACP** — MCP connects an agent to tools; ACP connects an editor to an agent. [reel](https://www.instagram.com/reel/De48CTVsT7o/) +2
- **Name check for lost context** — Ask Claude to start every reply with your name. When it stops, the chat has lost early instructions. *Note: A rough signal, not proof.* [reel](https://www.instagram.com/reel/DeC1HWrKvhj/)
- **One Claude with a skill per job** — Write a skill for each repeated task instead of building many agents; interview first, then keep one playbook with proof checks. [reel](https://www.instagram.com/reel/DfUR5AcAvZG/) +1
- **Plan with the big model, build with a cheap one** — The top model writes the plan and reviews; cheaper models do the work. [reel](https://www.instagram.com/reel/DabiEB1vHU0/) +1
- **Planning files before coding** — Six to eight short files: requirements, tech stack, app flow, UI, database, plan. [reel](https://www.instagram.com/reel/DfM3SYdBpAg/) +2
- **Prompt shortcuts** — ELI5, pre-mortem, steel man, red team and first principles. [reel](https://www.instagram.com/reel/Dec1xW2ucNw/)
- **Prompting newer models** — Ten changes from Anthropic's guide: old prompts for older models can make new ones worse. [reel](https://www.instagram.com/reel/DfnNdhBj5yA/)
- **Seven agent types** — Tool, skills, sequential, parallel, router and human-approval agents, and when to use each. [reel](https://www.instagram.com/reel/DeP9kTAFBZZ/)
- **Start cheap, check, then escalate** — Tests of six tasks: the cheapest model first with a check was about 10 times cheaper than always using the top model. A router that learns was cheaper still. *Note: One creator's small test.* [reel](https://www.instagram.com/reel/DeOaTjWMOe2/) +2
- **Start the usage window early** — Schedule a small message at 6 AM so the five-hour limit resets earlier in your workday. [reel](https://www.instagram.com/reel/DfCRr86jGEK/)
- **Three-line status replies** — Green for verified, yellow for untested, red for guessed, plus one next step. [reel](https://www.instagram.com/reel/DeUcSl_DDJi/)
- **Useful commands** — /btw for a side question, /recap, double Esc or /rewind to undo, /branch to try another way, Ctrl+S to keep a prompt, /init, /memory, /mcp and /review. [reel](https://www.instagram.com/reel/DfVHCFZOMx5/) +3
- **What a harness is** — Tools, a loop, context, permissions and subagents around the model. The same model scores differently in different harnesses. [reel](https://www.instagram.com/reel/Dds27dKtVo6/) +1
- **Why Anthropic built its own version control** — Coding agents made so many merges that Git slowed down. git-ai is an open copy of the idea. [reel](https://www.instagram.com/reel/DeoXYcovvum/)

## Know-how: software and design basics

- **20 graphic design styles** — Names and examples from minimalism to handwritten. [reel](https://www.instagram.com/reel/Dcl9lNHuG5c/)
- **App speed checklist** — 31 things to ask Claude to fix in a slow app, such as image formats, duplicate API calls, slow database queries, caching, long lists, loading scripts late and testing on slow phones. [reel](https://www.instagram.com/reel/DfMYnLZyQOE/)
- **Backend path of one message** — API, database, cache, live updates, queue, load balancer, containers and monitoring. [reel](https://www.instagram.com/reel/Dekr4F9s_qa/) +1
- **Bloom filter** — Checks quickly whether a username might be taken, using little memory. [reel](https://www.instagram.com/reel/DeaPeWKBnnn/)
- **CDN** — Copies content to servers near the user so it loads faster. [reel](https://www.instagram.com/reel/DelJbWhAoEV/)
- **CI/CD** — Test every change automatically; release with approval, or release automatically. [reel](https://www.instagram.com/reel/DeV26lugt21/)
- **Free app launch stack** — Free plans that together launch an app: Clerk for logins, Resend for email, Neon for the database, Cloudflare R2 and Pages for files and hosting, and Vercel to deploy. *Note: Each free plan has limits; check them before launch.* [reel](https://www.instagram.com/reel/DfK9eIYReiS/)
- **How a company AI grows** — Starts as one API call, then adds a prompt, RAG, tools, permissions, guardrails, cache and monitoring as things break. [reel](https://www.instagram.com/reel/DfOcoq2hovW/) +2
- **HTTPS** — One method proves identity; a faster one encrypts the data. [reel](https://www.instagram.com/reel/Del9VDJDxuI/)
- **Login attacks** — Check risk before the slow password check, so bots cannot overload the login. [reel](https://www.instagram.com/reel/DehHBxYCuC5/)
- **N+1 queries** — One query per row makes a page slow; use one join or a batch. Fail a test when the query count jumps. [reel](https://www.instagram.com/reel/DemflOoDsK-/) +1
- **Outbox pattern** — Save the order and the message in one transaction so nothing is paid but not shipped. [reel](https://www.instagram.com/reel/DeXhY3uja44/)
- **Race conditions** — Two buyers, one seat: lock the row, update only if available, and add a unique rule. [reel](https://www.instagram.com/reel/DeUOuq2x8gY/)
- **RAG explained** — Split documents, turn them into vectors, search, then answer from the best pieces. Real systems also need ranking, updates and measurement. [reel](https://www.instagram.com/reel/DeWnBdbACDc/) +4
- **RAG, KAG or CAG** — Search documents, use a knowledge graph, or load everything into a long context; when each fits. [reel](https://www.instagram.com/reel/DekDoblMNkA/)
- **Redis uses** — Cache, leaderboards, rate limits and short-lived data; Kafka for events you must keep. [reel](https://www.instagram.com/reel/DfylCPNoZpy/)
- **Safe database changes** — Test migrations on staging, keep tested backups, and have undo steps before touching production. [reel](https://www.instagram.com/reel/Deug6pAOzo4/)
- **Scaling a database** — Faster queries and indexes first, then a cache, read replicas, splitting and more servers. [reel](https://www.instagram.com/reel/DdrQDsas4Kk/) +1
- **Supabase or your own Postgres** — Supabase is managed Postgres with logins and storage; running your own means doing the backups and updates. [reel](https://www.instagram.com/reel/Dd4LrTSsx0i/) +3
- **UX laws** — Closure, figure and ground, banner blindness, Parkinson's law, connectedness and choice overload, with examples. [reel](https://www.instagram.com/reel/Del7XTgsuwI/)
- **Website animation ideas** — Hover effects, loaders, 3D motion, entrance reveals, small interactions and parallax. [reel](https://www.instagram.com/reel/DdoJhaTzms7/)
