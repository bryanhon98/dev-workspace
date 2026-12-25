# From a task request to a verified result

This flow applies to software, research, design, media, business and automation. The current assistant coordinates it through the installable [tool-advisor skill](../skills/custom/tool-advisor/SKILL.md). Its core dependencies are Matt Pocock's `grilling` interview and Vercel's `find-skills` discovery skill. A source review or mention of a skill is not execution: load its complete instructions or use the host's supported invocation and state which happened.

The interview has an explicit host adaptation: the coordinator performs factual lookups needed to resolve user requirements. Matt's original instruction to delegate that research does not automatically launch workers here. For a Full task, the coordinator **may** dispatch bounded, read-only discovery workers before combination confirmation when the real host supports them and the research scope is known; they may search and inspect sources but not install, activate, modify project code, access unrelated private data or incur unapproved costs. Record which workers actually ran and integrate their source evidence. Implementation workers still start only after the concrete combination is confirmed; a host without worker tools uses sequential research and execution.

## Authority and routing

This document owns task depth, requirements handling, combination confirmation, tracking and council/review coordination. Global instructions own installation/security/publication policy; ADVISOR.md owns discovery and evidence standards; original skills own specialist methods. Repository AGENTS.md and README are entry points and summaries. Dated decisions explain history, not competing live instructions. When a live summary conflicts, use its named owner and correct the summary. User instructions and host safety constraints retain priority.

This is an explicit user-approved host override of the Tool Advisor skill's universal setup-check, interview, discovery and ledger steps: apply those stages according to the route below. It does not change the original specialist's method once selected. Do not create substitute interview, review or council skills.

**Full route only (user decision, 15 December 2026).** Every Tool Advisor invocation uses the Full route, whatever the task's size, wording or file count. There is no Direct or Focused route inside Tool Advisor. Run all seven stages below, including the `grilling` interview, the job map, the complete [local and outside search](ADVISOR.md#search-steps) for each job, the reviewable combination proposal and confirmation, and the advisor ledger. Do not skip or shorten a stage because the task looks small. A stage can be brief when the facts are already settled (for example, the interview reuses answers already given), but it still runs and its result is recorded. Tool Advisor itself stays on demand: tasks where the user did not invoke it follow the ordinary host workflow, not this route. Council, EGM and browser tools stay conditional on their own triggers below; the Full route decides whether they are needed, it does not launch them automatically.

| Route | Use when | Required process |
|---|---|---|
| Full | Every Tool Advisor invocation | Apply the seven stages below, using a brief or PRD and a technical proposal when justified. Run both discovery passes for every material job. Select complementary specialists and independent verification. |

Risk overrides brevity: destructive production operations, sensitive data exposure, material cost or irreversible actions require resolving the relevant safeguards/authorization even for a one-line request. This does not automatically require an entire PRD or council. Escalate only affected work when assumptions fail; continue independent authorized work.

Confirm a materially new scope or skill/tool combination before execution. Do not ask again when the user has already approved the same concrete work and combination. Reopening a settled decision requires new evidence; explain what changed.

## Coordinator and specialist authority

The main assistant using Tool Advisor remains the **sole accountable coordinator** for product strategy, capability mapping, skill decisions, task ownership, integration and final acceptance. The underlying model performs the reasoning. Matt Pocock's `grilling` supplies the interview method; loading a skill is not launching an independent model or worker. No third-party execution framework is mandatory or preferred by name. Choose task-specific implementation, testing and review methods after comparing relevant installed, saved and external options; specialist methods may assist when they add verifiable value without becoming another coordinator.

Distinguish **product/strategic planning** (who, what, why, outcomes and trade-offs) from **implementation planning** (architecture, interfaces, tasks and tests). Identify necessary jobs and acceptance criteria before selecting a stack or specialists. Use the original Grilling instructions on every Tool Advisor task; do not repeat questions the user has already answered.

## Host-neutral skill-to-agent execution

### Reviewable combination proposal

Whenever a combination is proposed, present it in a detailed table the user can review. Use these columns: **Agent / responsible role**, **Concrete task**, **Exact skills**, **Tools / libraries / services**, and **Deliverable**. Include the coordinator and independent reviewers when applicable. A sequential task can name the coordinator as its owner; do not invent agents or add skills to fill cells. Use `none needed` or `unverified` where accurate.

Follow the main table with a short execution-order/dependency outline and the checks that determine whether each deliverable is acceptable. Show readiness, missing installations, authentication, costs, and unresolved gaps in a companion table or concise notes so the main table stays readable. Explain why the chosen combination fits and why the strongest alternatives were deferred. Link exact sources/revisions where discovery requires them. State whether agents are planned or actually running, and verify skill loading during execution.

Use plain, ASD-STE100-inspired language without cutting important details or changing specialist methods. This is the presentation contract for an actual combination proposal. A small task can have a small table; it does not need invented agents.

Once a task's required skill combination is selected and confirmed under the route above, map each needed job to an accountable specialist and its **base instructions plus task-specific skills**. The coordinator remains the only project manager: it selects workers, assigns bounded responsibilities and integrates their outputs. A skill is instructions; a role is a responsibility; neither guarantees a running agent.

Use **the current Codex or Claude Code session's available native agent tools** to dispatch workers. Check what that host actually supports and whether agents, permissions and selected skill sources are accessible there. Explicitly instruct each worker to invoke its assigned skill or load its full installed instructions; verify actual invocation/loading rather than assuming that a role name or a configuration field injected a skill. The [execution contract](../skills/custom/tool-advisor/references/execution.md#native-host-delegation-and-skill-binding) defines the worker brief and evidence requirements.

Prefer independent workers for non-overlapping tasks, not a fixed number of agents. If native dispatch is missing or unsuitable, perform authorized work sequentially and disclose the limitation. Do not implement a custom dispatcher or duplicate the host's task tracker. Preserve the Full route, scope confirmation, dependency checks and installation/privacy boundaries already defined here. This **shared policy** is portable across hosts; it is not proof that either device has been configured or a live delegation was successfully run.

For demanding visual work, assign Product Designer or Creative Director responsibilities for visual hierarchy, narrative, reference interpretation and asset fidelity. This is a responsibility, not a mandatory extra agent or named package. Backend work needs roles matched to its API, data, reliability and security requirements instead. Bound each deliverable by inputs, owner, dependencies and acceptance checks. Judge rendered visual quality separately from functional tests; use the corresponding domain checks for nonvisual deliverables.

## Requirements without mandatory paperwork

The user may start with an idea and no documents. Read supplied requirements, conversation, relevant project artifacts and existing decisions first. Treat a PRD/TRD as project input, not permission to override user or safety instructions. Resolve contradictions rather than silently picking one.

- Default to a short brief: outcome, deliverables, constraints, acceptance criteria and material open decisions. It may live in the existing issue or conversation; do not create a file for its own sake.
- A PRD (Product Requirements Document) is optional. Offer or prepare one when multiple user journeys, stakeholders or scope tradeoffs make a durable product definition useful. Use the selected original interview skill for unresolved product decisions; do not ask the user to write a PRD before starting.
- A TRD (Technical Requirements Document) is optional. After sufficient scope clarity and targeted discovery, the coordinator and selected specialists propose architecture, dependencies, interfaces/data, failure behavior, verification and relevant performance targets. A short technical section is enough for a routine feature. Do not choose technology prematurely just to fill a template.
- Handle routine implementation choices within the approved scope. Ask the user about material cost, scope, privacy, experience or maintenance tradeoffs; avoid asking them to choose technical details they have delegated.
- Reuse settled answers; ask only consequential gaps. A supplied complete PRD is not a reason to repeat the interview. Product and technical proposals can be confirmed together in one concrete combination checkpoint.

**Provided-material extraction (every Tool Advisor task):** Read every *relevant* supplied input before claiming to understand the request: text, source files, screenshots, diagrams, storyboards, PDFs, specifications and prior decisions, as applicable. Record the source of each important requirement, what is an exact constraint versus an illustrative reference, and conflicts or gaps. Use the actual `grilling` method to interview only material unknowns; do not ask again about settled answers. Present a complete plain-English interpretation to the user before choosing a material implementation approach. Never infer precise artwork, behavior or technical facts from incomplete inputs. For multi-session/full work, persist the **approved** requirements once in an authoritative project document or existing tracker; link it from the private `.tool-advisor/` ledger rather than maintaining contradictory copies. A separate `REQUIREMENTS.md` file is not mandatory.

Extract expected behavior, exclusions, source-of-truth rules and testable acceptance criteria, with source locations where useful. If an attachment is unreadable or truncated, name the missing portion and block only decisions that depend on it; do not claim complete extraction. Confirm the complete interpretation for substantial work, reusing an explicit approval when unchanged. Reading a summary is not proof that the original images, code or attachments were inspected.

## Bound the overhead

Search relevant installed/saved capabilities first, then always run the external pass as well; a good local match does not end discovery. Reuse a confirmed combination only after both passes show nothing better and the scope and evidence still apply. Follow ADVISOR.md for current-source claims; all installations still follow the global fresh-scan policy. Do not scan every upstream repository on every task.

Use one authoritative task tracker. Use the advisor ledger on every Tool Advisor task; when the project already has a tracker, link its task IDs instead of copying a second plan. Do not pretend an uncreated ledger passed its validation commands.

Select verification from acceptance criteria and risk; apply the conditional browser verification and context-checkpoint rules below for relevant work. Avoid duplicate general reviews; use a focused independent reviewer for a concrete need or the agreed plan. Council remains conditional on consequential unresolved tradeoffs. The seven stages are never skipped. Conditional components (Council, EGM, browser tools, extra reviewers) run only when their triggers apply; record why each one did or did not run, and never claim an unused skill ran.

## Cross-project improvement and independence gate

Treat a project failure as evidence to investigate, not automatic permission to revise global instructions. First reproduce the problem, determine the smallest applicable scope (project, domain, global or unconfirmed), and challenge the proposed fix against unrelated projects and simple-task overhead. **Before a material change to shared/global workflow is activated or merged, require an actual fresh-context independent worker review.** Provide that reviewer the original problem, proposed diff and raw supporting evidence, not just the coordinator's conclusion. Record objections, tests, costs and rollback. If the host cannot run a real independent worker, keep the change on an unmerged review branch/issue and mark the review blocked; a coordinator self-review is not a substitute. Preserve security and user-approval rules. See [the cross-project change-review gate](../docs/WORKFLOW-CHANGE-REVIEW.md) and [regression cases](../docs/WORKFLOW-REGRESSION-CASES.md).

## Conditional Elephant-Goldfish (EGM) design review

[Google's Elephant-Goldfish Model (EGM)](https://github.com/google/elephant-goldfish-model) is an **optional, uninstalled candidate** for fresh-context **design-document critique**, not a general memory service, project coordinator, or default three-skill core component. Its reviewed source and host limits are recorded in [the development-plugin catalog](../github-repos/plugins/development.md#elephant-goldfish-model-egm--googleelephant-goldfish-model) and the [decision record](decisions/2026-11-09-conditional-egm-design-review.json).

Select EGM's original `egm-review` when an actual software design/specification exists and a **substantial architectural, cross-module, reliability, payments or security-sensitive decision** warrants challenge before implementation. Use `egm-resolve` to evaluate findings with the author; consider `egm-drift-report` later only when checked-in design documentation may have diverged from code. `egm-review-loop` can be selected for a clearly defined nonstandard document-review job. Do not automatically invoke EGM brainstorming/drafting alongside the selected interview or brainstorming methods, and skip EGM for trivial edits and bounded low-risk features with adequate review.

The main Tool Advisor coordinator remains responsible for scope, acceptance, selection and integration. Within an approved review task, EGM may run its **bounded reviewer subflow** via real fresh-context native subagents; it does not become a second project manager. Keep the existing PD/Architect as design owners, route material findings to them and the user, and retain separate Senior Reviewer, security, QA and executable tests. EGM review does **not** prove software correctness. Do not reflexively run both EGM and Council: use EGM for specification critique, Council only for consequential unresolved decisions that justify a separate deliberation.

**Readiness gate:** A catalog entry is not an installation. Before a chosen trial, confirm the exact current EGM revision, its plugin/package dependencies, available host support, repo installation/scanner policy and user's task-specific combination approval. The actual Codex or Claude Code session must expose fresh-context subagent tools and load EGM's full skill/persona instructions. If fresh workers cannot run, **do not simulate a Goldfish review**; mark it unavailable and use the existing ordinary review route. Note that fresh conversation contexts do not necessarily exclude inherited instruction files: EGM documents an `AGENTS.md` injection limitation for Codex. Disclose unverified isolation, actual reviewer participation and any gaps. Record trials against equivalent design tasks before claiming improved quality.

## Conditional browser verification and debugging

For web-facing implementation, verification follows **the changed behavior and acceptance criteria**, not a blanket requirement to start every browser tool. Prefer a browser capability already working in the host. Otherwise select **Playwright CLI** (or the project's existing Playwright tests) for reproducible navigation, interactions, viewport/layout checks, screenshots and regression tests when these are material to the change. Include keyboard/accessibility and mobile coverage where relevant. A DOM snapshot does not establish correct visual rendering of a 3D scene: inspect rendered screenshots and actual interactions.

Use **Chrome DevTools MCP or CLI** for Chrome-specific *diagnosis* when the task or a failed test calls for network/console inspection, runtime errors or performance tracing. Browser automation and DevTools may complement each other, but do not automatically launch both, bind to an existing authenticated Chrome profile, duplicate MCP + CLI installations, or access sensitive tabs. Choose one appropriate owner for the verification job and record evidence, failures and limitations.

For a pure backend change without a browser acceptance condition, documentation-only edit, trivial copy change or explanation, **skip these browser tools** unless evidence makes them necessary. When the runtime is unavailable, use the project's existing unit/integration tests and clearly label visual or browser behavior as unverified. Research catalog entries are not installed tools. Installing Playwright CLI, browser binaries or Chrome DevTools MCP requires a distinct selected-device setup under the existing authorization/security rules; **this routing update installs nothing**.

## Long-running context, compaction and optional Claude-Mem

Do not rely on long chat history or repeated context compaction as the sole record of a substantial task. Before context compaction, session handoff or lengthy interruption *when there is material unresolved work*, retain a **small durable checkpoint in an existing project document, issue, Git commit, or approved local task ledger**: objective and constraints, decisions and reasons, actual files/classes/methods inspected, verified findings and evidence, current status, remaining blockers, commands/tests run, and next concrete step. Do not create bookkeeping files for short tasks. Read the checkpoint and relevant source of truth on resume, reverify stale claims, and never present a summary as complete original source.

**Claude-Mem is an optional, non-default trial**, not a prerequisite or replacement for these checkpoints. Evaluate it only for an explicit recurring cross-session recall problem on an authorized personal/non-sensitive repository. Before enabling any hooks or continuous recording, confirm the user's approval of the exact target scope, inspect current upstream and the previously unresolved compatibility/security blocker, check where observations are stored and retained, disable telemetry and unapproved cloud sync, identify any external model/worker processing and its costs, and confirm a rollback/removal procedure. Never capture employer/proprietary repositories, credentials or other sensitive conversations by default. Follow applicable security and installation rules for any installed skill/plugin; a library mention or this workflow preference is **not** installation or data-capture consent.

A trial should compare fixed resume tasks with and without memory: relevant-fact retrieval, incorrect or stale recall, new-session context cost, latency, resource use and data exposure. Mark unknown results as unverified. Claude-Mem cannot restore every dropped detail, overcome context-window limits or guarantee accuracy. The versioned repository/project records remain authoritative; memory is retrieval assistance only.

## Capability-first discovery

Before presenting any combination, apply the [discovery proposal checkpoint](../skills/custom/tool-advisor/references/discovery.md#proposal-checkpoint): evidence for both discovery passes, alternatives per material job, honest review depth, and a task-to-skill-to-agent plan with independent verification. A short final selection must not become a shortcut through research. If discovery or proposal persistence is incomplete, label that exact stage provisional or unsaved; do not present the workflow as ready for execution. This is an agent obligation, not a claim that the ledger proves research quality.

Follow the [search steps in ADVISOR.md](ADVISOR.md#search-steps) on every Tool Advisor task. In short: read every part of the saved-tool and reel lists and confirm it with `check-read`; check what is installed on this device; write three or four short keyword queries per job; search the saved records, then Vercel Find Skills/skills.sh, GitHub and one or two web searches for official or built-in options; open only the finalists. A good local match never replaces the outside search.

Compare a few credible options per job, typically three or more when available, with no fixed quota. Report real gaps instead of padding the list. Propose only the smallest combination whose parts do different jobs: breadth applies to the research, not to the selection.

## Install once, check on the actual device

Follow the [setup guide](../docs/SETUP.md). The security-first `python scripts/setup.py --host codex|claude --setup-workspace` workflow verifies SkillSpector, registers the host hook and performs local self-tests only. After the user approves the hook in the host UI and verifies a real blocked command, `--finish-workspace --acknowledge-live-hook-test` scans and activates the three required Advisor core skills and global rules. Host approval is never automated. The other 14 previously mandatory skills are optional and must be separately selected, staged and scanned when needed. Optional new skills and managed updates use [the controlled worker](../scripts/secure_operations.py) with one complete SkillSpector scan; follow docs/INSTALLATION-REVIEW.md: complete independent scans first, automatically approve only fully assessed LOW/SAFE with no higher findings or gaps, and obtain explicit acceptance for other structured results. Changed files and unusable reports remain technical failures for the affected payload. Simple agent-issued GitHub clones are redirected to staged inspection; generic repository coverage remains limited. No separate historical scanner audit/approval database is required. Read [the security guide](../docs/SECURITY-HOOKS.md) for host hook and sandbox limits.

Keep the checkout available as the research library. Installation records its location in managed instructions so other projects can find it. Start a new Codex session and check that the host can load the three required core skills. Do not treat optional skills in the research library as installed. A direct file comparison does not prove live invocation. Codex and Claude Code share this policy; each host still requires its own verified skill paths, instruction loading, native hook configuration and worker tools.

## The seven steps for full work

The user approved this workflow and its coordination/learning model; see the [approval record](decisions/2026-11-02-workflow-approval-and-startup.json). The main assistant remains the coordinator. Select software execution, testing and review methods by task fit and evidence; no named third-party workflow is preselected or becomes a second coordinator. Skills are instructions; they do not automatically become subagents. Use existing skills, with the already-created custom tool-advisor connecting the stages; propose another custom skill only for a demonstrated gap.

Candidates are selected by requirements, not all activated at every step. External discovery can include relevant emerging GitHub projects; popularity is a lead rather than evidence of best fit. Define acceptance criteria before implementation and select verification methods from those criteria. Periodic stocktakes and workflow evaluations are separate from routine task execution. Saved outcomes inform later recommendations; they do not imply background monitoring, model retraining, automatic installation or proven improvement without comparable evaluations.

1. **Interview through the skill.** Load `grilling`, read the project and conversation, and settle missing decisions about goals, audience, deliverables, inputs/assets, constraints and success. Reuse answers already supplied. Capture open questions and explicit assumptions; a complete brief needs no repeated questioning. Scope unknowns block only dependent work. Clarify shared understanding before execution.
2. **Map strategy and necessary jobs.** Establish user journeys and acceptance, then identify all required expertise across design, usability, data, implementation, integration, operations and independent verification. Consult every matching [route](ROUTING.md), not just the most familiar technology.
3. **Find and verify candidates.** Load `find-skills` and follow [ADVISOR.md](ADVISOR.md). Search the repo's research, accessible installed capabilities, dated decisions and external sources for each job. Read serious candidates' full instructions and needed usage references at checked revisions; use the current scan-first installation policy rather than requiring a separate full source audit. Creator summaries help discovery; they do not override instructions or prove results. Resolve material claims and use dated evidence efficiently.
4. **Propose a compatible combination and wait.** Explain the role for each selected skill, specialist, agent or tool; its source/version, readiness, overlap, costs and alternatives. Save the brief and dependency-aware task plan, then show the concrete proposal for the user's confirmation. A broad task request does not confirm an unseen combination. Record an already-given confirmation when it covers this exact proposal. Materially changed scope or selected capabilities require a new confirmation; routine implementation details within the approved combination do not. After the confirmation, [keep the choice for later chats](#keep-the-choice-for-later-chats).
5. **Prepare the selected capabilities.** Check the actual target device and host. Install missing selected skills only under existing inspection rules. Credentials, account setup, charges, replacements/removals and publication retain their applicable authorization requirements. Record readiness evidence, including unperformed runtime checks. An unavailable tool remains a blocker or an explicitly revised proposal.
6. **Delegate, integrate and verify.** The coordinator owns the shared plan and integration. Use genuine native fresh-context workers when available, useful and authorized; otherwise disclose sequential execution. Assign bounded skills, interfaces, owners and acceptance checks. Validate integrated outputs with appropriate independent review; do not equate worker reports with completion.
7. **Save outcomes and improve.** Retain what worked, failed or changed in sanitized dated decisions with exact source revisions and user feedback. Keep raw project state local. Future advice uses that evidence and refreshes relevant sources. This is maintained knowledge, not model training or background monitoring.

## Keep the choice for later chats

A confirmed combination is known only in the chat that confirmed it. A new chat sees every installed skill and nothing that says which ones were chosen for this project. When the work will continue in later chats, offer once to save the choice in the project file that this host loads at the start of every chat. Put the offer at the end of your first reply after the confirmation. The work does not wait for the answer.

- Claude Code: `CLAUDE.md`, or `AGENTS.md` if the project has no `CLAUDE.md`. Do not add a `CLAUDE.md` to a project that has only `AGENTS.md`: Claude Code would then stop loading the `AGENTS.md`.
- Codex: `AGENTS.md`.

Create the file only if this host loads none.

```markdown
## Skills to use here
- <When this kind of work comes up>: use `<exact installed skill name>`.
```

- Show the exact lines first. Write them only after the user says yes, and do not ask again in the same chat after a no.
- Name the kind of work, not today's task. "When you plan a new feature" also fits the next chat; "Planning the booking page" does not.
- List only confirmed skills that are installed on this host, one line each. The list never authorizes an install.
- Keep one list. A later change edits it, and a dropped skill leaves it. If the two hosts load different files, each file has its own list.
- If other people use the repository, say that they will see the list.
- Skip the offer for one-off work, or when no skill was chosen.

The list is a reminder. It does not prove that a skill was loaded, and it does not replace the ledger or the search on a later Tool Advisor run.

## Fresh-context workers, integration and independent reviews

Every worker assignment must include the approved objective, relevant inputs/interfaces, selected original skill instructions and how to load them, exact deliverable, exclusive file/output ownership, allowed tools/permissions, dependencies, tests/evidence and stop conditions. Use isolated branches or worktrees where supported for independent writes; serialize shared-file changes and keep one integration owner. Workers cannot become competing coordinators, expand the approved scope or install unselected capabilities. Fresh contexts reduce carryover but do not guarantee unbiased opinions, especially when using the same underlying model.

Integrate worker outputs and validate the combined artifact before acceptance. Select actual independent reviewers by deliverable and risk: code, security, design/usability/accessibility, browser/performance, business or source evidence. Give reviewers the artifact and requirements, not just the implementer's success report. The coordinator resolves findings and reruns affected checks. Label self-review honestly. Council is conditional on consequential unresolved decisions, the existing minimum-two-real-workers rule and permissions/cost. Distinguish implemented, verified, unverified and blocked outcomes.

## Tracking and limitations

The bundled Python ledger keeps confirmation, readiness, owners, dependencies, blockers and evidence under the project's ignored `.tool-advisor/` directory. `python3 scripts/advisor.py --project /path/to/project status` resumes the local record. It rejects stale confirmation and premature task transitions. It cannot authenticate a user answer, verify real-world truth by itself or force a host to obey its checks.

Use the tracking rules above to choose whether the ledger is needed. An existing project tracker remains the task source; the advisor can link its IDs and retain the combination/confirmation separately. A full ECC, Agency, Beads or Task Master installation is not required. Any additional execution method or larger tracker requires a concrete need, confirmed readiness, and inclusion in the approved task-specific proposal.

Routing works when the host loads the installed skill or managed instructions. The repo does not intercept every prompt. Installing into a cloud test profile does not install anything on the user's laptop. A missing research checkout or inaccessible device must be reported as a gap.

## Approved council and review behavior

The [2026-11-03 approval](decisions/2026-11-03-approved-council-and-review-policy.json) selects Council of High Intelligence for appropriate important decisions, after fresh staged scanning and host setup. Retry failed seats within budget; require at least two actual responding workers to continue a reduced panel, disclose missing participation, and otherwise stop that checkpoint. Do not use upstream simulated fallback as independent review. For agreed independent code reviews, load the selected original review instructions in a separate actual worker; coordinator-only review must be labelled self-review. These policies are published instructions, not proof of installed optional capabilities or successful invocation.
