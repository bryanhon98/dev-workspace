# Task tracking for the installable advisor

[Catalog](../README.md)

Checked 2026-11-02. The selected core is the original tool-advisor skill, its small Python project ledger and the host's available worker tools. One coordinator owns the shared state. Existing project trackers remain the task source. This is a source-based fit decision, not a comparative runtime benchmark.

## [Superpowers — subagent-driven development](https://github.com/obra/superpowers)

Useful optional software execution workflow, with plan-scoped progress, task briefs and implementation/review loops. Keep separate durable advisor decisions because its temporary workspace is cleaned up. It is not required for noncoding tasks.

Source reviewed: [2ce8aa1](https://github.com/obra/superpowers/blob/2ce8aa15d05bd57213e6f746f953aafb7ded7a8b/skills/subagent-driven-development/SKILL.md).

## [Planning with Files — OthmanAdi](https://github.com/OthmanAdi/planning-with-files)

Relevant general planning alternative, but the current package has hooks, helpers, exact plan markers and host paths. Defer as a mandatory core dependency.

Source reviewed: [Codex skill at b6580cd](https://github.com/OthmanAdi/planning-with-files/blob/b6580cd24af1d8a95ab268794456e05608a1afd3/.codex/skills/planning-with-files/SKILL.md).

## [Task Master — eyaltoledano](https://github.com/eyaltoledano/claude-task-master)

Real Node CLI/MCP task runtime with dependencies and orchestration. Useful when already in the project or when that runtime is warranted. AI commands need a provider/API or supported CLI integration. License is MIT plus Commons Clause.

Source reviewed: [Orchestrator at c0c98d3](https://github.com/eyaltoledano/claude-task-master/blob/c0c98d367c55296bfe69e65680625b6db437af02/packages/claude-code-plugin/agents/task-orchestrator.md).

## [Beads — gastownhall](https://github.com/gastownhall/beads)

Real durable issue graph, atomic claim and dependency-aware ready work. Useful for shared projects across agents/sessions. Default embedded Dolt uses a single writer; server mode supports concurrent writers. Adds binary/database maintenance.

Source reviewed: [Packaged skill at 2a00540](https://github.com/gastownhall/beads/blob/2a00540985c9d17302389d248f67e797b4491335/internal/templates/skills/beads/SKILL.md).

## Task Observer

Workflow observation and staged skill improvement, not the needed task ledger. Preserve the prior not-selected decision. Reel descriptions also conflate this name with cross-app aggregation.

Source reviewed: Historical review of rebelytics/one-skill-to-rule-them-all at 56e890712273ce231b478adc56ee2eb81101c3d6; not refreshed here.

## How this was checked

Review scope: an authorized read-only research agent read the complete Superpowers SDD SKILL.md; complete Planning with Files Codex SKILL.md and selected generic sections; complete Task Master README, orchestrator and license; complete Beads README, packaged SKILL.md and license. Supporting runtimes/scripts/dependencies were not fully audited or executed. Superpowers, Planning with Files and Beads declare MIT; model/tool usage and integration costs remain task-dependent and unmeasured.

Planning with Files' Codex variant contains shell hooks and assumes host paths; session-history access instructions differ in explicitness between variants. Do not import it blindly. Beads' former steveyegge repository redirects to gastownhall/beads. Task Master's context-size estimates are upstream claims, not measurements made here.

The local core records the brief, proposal digest, real user confirmation evidence, roles, readiness, task dependencies, actual actors, blockers, results and verification. A changed brief or combination invalidates confirmation. The ledger enforces its own state transitions but cannot authenticate the user, launch a model or prove output quality. The assistant still checks real artifacts and respects host permissions. It publishes only sanitized lessons, not the project's raw task state.
