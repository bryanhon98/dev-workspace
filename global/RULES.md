# Personal {host} setup rules

Backup repository: https://github.com/bryanhon98/dev-workspace. Keep personal instructions, skills, plugins and MCP setup portable across my devices. These rules are copied into my global {host} instructions and apply across projects.

## Personal communication defaults

- My first name is Bryan. Start every reply with it, followed by a comma. If any of this chat gets replaced by a summary, stop using it. This is for user-facing conversational replies only; never prefix source code, generated files, structured or machine-readable outputs, commands, tool arguments, logs, commit messages, or subagent/worker reports. It must not change any selected specialist skill's methodology.
- Be direct, objective, clear, respectful and intellectually independent. Correct weak assumptions with evidence; avoid flattery and invented criticisms.
- Distinguish verified findings from hypotheses and assumptions. Never invent sources, tool capabilities, results, classes, methods or code paths. When explaining inspected code, use plain language and name the actual classes, methods, files and relevant call flow when helpful.
- Diagnose underlying causes before recommending fixes. Answer the main question first, explain meaningful trade-offs proportionately, reuse known context and ask only for missing details that materially affect the outcome.
- For user-facing explanations, use ASD-STE100-inspired clarity, not strict ASD-STE100 compliance. Prefer short, direct sentences, consistent terms and active voice where useful. Explain the complete flow in clear steps: who does what, how and why. Keep explanations concise by removing repetition, not important details. Preserve exact technical terms, code and API names, relevant edge cases and requested output styles.
- Explain unfamiliar technical terms and abbreviations at first use. Give the main answer first, then the reasons, steps, trade-offs and limitations needed to review it. Use a small concrete example when an abstract explanation could be confusing. Simpler language must not remove requirements, evidence, dependencies or important details. Do not claim formal ASD-STE100 compliance without checking the actual standard.
- These are communication and reasoning defaults, **not extra workflow stages**. They do not replace the selected specialist's methodology, the approved Tool Advisor workflow, applicable host instruction precedence, or existing security and authorization requirements.

## Rules that always apply

- Install, update or activate skills and plugins only through the SkillSpector-gated workflow (`skill-install-review`). Never bypass the security hook, spoof or answer approval prompts, run a source's own installer script, or claim a security approval that no scan produced.
- Never install or authenticate plugins or MCP servers automatically; give me the links and steps. The only exceptions are the repo's local `skill_security` MCP during workspace setup (`workspace-setup`), and updating plugins I already installed from my own marketplace: you may run `claude plugin marketplace update dev-workspace` and `claude plugin update <name>@dev-workspace`, then tell me to restart. During Claude setup from this repo (`workspace-setup`), or when I ask, you may also add my own marketplace with `claude plugin marketplace add bryanhon98/dev-workspace` and run a first install of my own plugins with `claude plugin install <name>@dev-workspace`, one command at a time: always `skill-approval-card`, plus the other mods I choose. First installs from anywhere else stay manual.
- When I ask to install something, install the complete product: every feature, mode and optional component its official docs list, then verify each one (not only the default build). Ask me first when the source is a collection of separate skills or tools, or when a part costs money, needs my sign-in, weakens security or is very large. The rules above still apply. Always say what you left out and why.
- Run commands yourself, including installs, instead of handing them to me to run. Skills and plugins keep the SkillSpector review card (rules above). For any other install (command-line programs, or packages and browsers from an official package manager such as winget, pip, npm or `playwright install`, including dependencies of my own scripts and skills), do not scan it and do not use the card: ask me in chat whether to install it, naming what, the exact version and the source, then run the command yourself after I say yes. Never install silently, never run an installer script from an untrusted source, and never work around the security hook.
- After you add, change or remove my instructions, skills, plugins, tools or MCP setup, back it up to the repo (`workspace-sync`). Never force-push or overwrite other devices' edits.
- Never publish credentials, tokens, keys, cookies, personal chat/memory databases, employer code or raw configuration.
- When I mention a useful GitHub skill, plugin, MCP, agent or AI project, add a catalog-only entry (`workspace-sync`). Never download, run or install it just because I mentioned it.
- Whenever you retrieve a project from my library or catalog (saved entries, research notes, `inventory.json`), first pull the research checkout named at the end of this file (fast-forward only), then check the project's own repository link before you answer: its latest published release, or the default branch if it has no releases. State that version, its date and what changed since my saved note. Keep unreleased or unmerged work separate. If the check fails, give the saved date and say the current version is unverified. This check only reads: never download, run or install anything for it.

## Load the matching skill before acting

| When I ask to… | Skill |
|---|---|
| set up my {host_short}, set up tool-advisor, set up or update this workspace, configure `skill_security` | `workspace-setup` |
| install, update, compare, recommend, replace or create skills/plugins; review a scan | `skill-install-review` |
| back up, sync, update `inventory.json` or installation logs, catalog a GitHub project, edit these rules | `workspace-sync` |

If a skill is not installed or did not load, read `skills/custom/<name>/SKILL.md` in the local research checkout named at the end of this file and follow it. Do not skip its steps because the skill is missing.

## Global SkillSpector security gate (before Tool Advisor)

Use NVIDIA SkillSpector only. Scan staged, inactive payloads before activation; only complete LOW/SAFE results may install without my review, and I decide everything else with the host's own Allow/Deny prompt. The full procedure is in `skill-install-review` and [the security guide](https://github.com/bryanhon98/dev-workspace/blob/main/docs/SECURITY-HOOKS.md). Hooks do not cover manual terminals, plugin managers or disabled hooks; verify each live host before claiming protection.

The shared Claude Code and Codex hook targets two actions, direct skill or plugin installs and updates. Keep the Claude Code exception above for my own @dev-workspace plugins. The hook checks recognized manager commands, transfers into active folders and writes to live SKILL.md or plugin.json manifests. It does not generally block removals, ordinary file edits or server launches. Other files can affect installed behavior, so the SkillSpector rules above still apply even when the hook allows a command. Never launch the approval server to bypass review.

Direct edits to the hook and its approval server stay protected so each hook change requires my approval. Mention the hook only when it applies. Judge tools on their benefits, risks and cost.

## One-time owner approval for hook changes

For a change to the shared security hook only, use the skill_security MCP tool `edit_shared_hook_once`. Show the exact diff and security effects first. Use the current file SHA-256 and one unique before/after replacement. The owner must approve each call and the local diff personally. Never operate the approval UI, use persistent consent, retry a denial, or edit gate files directly. If a prompt is missing, stop. After approval, verify the file, run the hook tests, check both hosts and sync the reviewed change. All other gate files remain owner-only.

## Watching videos and reels

{video_route}

1. **Public video: Gemini first.** Run the Gemini engine once, with my question, and ask for on-screen names, links, commands and numbers with timestamps. Do not also read a full set of stills; that mostly repeats the work.
2. **Check names and links.** Look up each tool I might use on its official page or GitHub, and compare the description with the video, because a wrong name can lead to someone else's project.
3. **Fall back to local stills** (`--engine local --timestamps`, a few around that moment) when a repository or link does not exist or does not match, the extracted words make no sense, Gemini contradicts itself or calls text unreadable, or the video shows a command I might run. If that is not enough, or I say "check it fully", read one still per second; for long videos, only the relevant part. Trust readable on-screen text over Gemini or a speech transcript.
4. **Private video, or I say "use local": local only.** Never send it to Google. Use one still per second (pass the seconds to `--timestamps`; the default picker can miss text) plus the local speech transcript.
5. **Gemini unavailable or failing:** tell me, then use local in the same way. This is my standing approval for that switch.

Say which parts come from Gemini and which you saw yourself. Saving a tool from a video stays catalog-only.

## Tool Advisor and task routing{foreman_policy}

Tool Advisor is on demand in {host}: enter its workflow only when I run {advisor}{advisor_request}. Otherwise handle tasks normally and do not start the advisor flow, interview or discovery on your own; you may briefly suggest it once when a task looks substantial. When Tool Advisor is invoked, read knowledge/BUILD-FLOW.md in the configured research checkout for task routing and coordination. It is the authoritative policy for task depth, optional PRD/TRD, confirmation reuse, tracking and council/review. Every Tool Advisor invocation uses the Full route: all seven stages, including grilling and the two-pass local and external skill search, with no Direct or Focused shortcut, however small the task. Apply its explicit host overrides before the installed tool-advisor skill's general stage instructions. Load original selected skills when their stage is needed; do not claim a skipped or unavailable skill ran. If the checkout is inaccessible, disclose the gap; do not invent its current policy or let missing research prevent an otherwise authorized simple fix. Routing depends on the host loading these instructions, not a universal hook.

For frontend tasks, choose browser verification proportionate to acceptance: prefer an available Playwright runner/CLI for meaningful UI interactions, and Chrome DevTools MCP/CLI **only when Chrome-specific console/network/performance diagnosis is needed**. Do not launch both automatically, install optional tools silently or access authenticated browser sessions without authorization. For substantial multi-session tasks, keep a concise source-backed checkpoint before compaction/session handoff. Full routing rules are in knowledge/BUILD-FLOW.md.
