# Proposed Sites dependency-helper exception

Status: independently reviewed and explicitly approved for activation on 2026-12-01.
The live forward-slash helper invocation passed the guard. Use forward slashes
on Codex hosts that label shell calls Bash, including this Windows host.

## Observed fault and scope

The guard searches the entire command for a mutation word. Consequently `install`
inside `install-dependencies.mjs` triggers the active-directory guard even though
the executable is Node and the installed helper targets the current Site project.
The preceding literal-read fix enables inspection but intentionally does not allow
execution. This candidate addresses only the inspected Sites 1.1.7 entrypoint.

## Reviewed behavior

Read the complete installed helper and its local import closure:
`package-manager.mjs`, `install-report.mjs`, `pnpm-bootstrap.mjs`,
`configure-execution-profile.mjs`, and `workflow-metrics.mjs`.
SHA-256 values are pinned in the hook. Any changed module or version fails closed.

The helper explicitly preserves `package.json`'s `install:ci` script. For the
recognized pnpm starter it invokes project-owned `scripts/install-pnpm.sh`;
otherwise it runs the package manager's script or normal install command.
Package lifecycle scripts and downloaded dependencies can execute code with the
caller's permissions. The module hashes establish the inspected helper's identity,
not the safety or confinement of project code or downloaded packages.

The pinned helper creates temporary install reports and can emit host-owned
duration/package-count metrics when configured. Its supporting bootstrap module
can copy templates and adopt dependency trees; this exception rejects the pending
bootstrap marker and managed-container profile, so it is for an established local
Site dependency install rather than that bootstrap flow.

## Candidate limits

- Exact standalone `node <literal absolute helper path>` with no arguments,
  separators, expansion, redirection, call operator or inline JavaScript.
  Bash commands containing raw backslashes are rejected before normalization,
  preventing shell escaping from selecting a different script than the hashed file.
- Exact user-home curated Sites 1.1.7 location and all six module hashes.
- Absolute, existing, nonlinked project cwd outside active skill/plugin roots;
  regular bounded-size JSON `package.json` and `.openai/hosting.json` files.
- Reject symlinks/junctions throughout validated paths, pending bootstrap,
  explicit environment overrides, Node preload variables and Sites runtime/
  executable overrides.
- Skill-manager commands, active-directory writes, direct native-security-server
  execution and all other existing guards remain intact.

The Site manifest identifies a project, not a trust certificate. Existing policy
already permits ordinary application/build script execution; this candidate does
not add a claim that subprocesses are inspected or sandboxed. It also does not
pin the project's package manifest, lockfile, install scripts, package-manager
binary or normal PATH. Project/dependency execution still requires authorization
and applicable host permissions. Check/use races and host-process environment
differences remain limits of a pre-tool hook. Do not market this as an enforced
per-project capability or a package security audit.

## Alternatives and rollback

A generic exclusion for every `node` command or every plugin script would widen
scope unnecessarily. A new cryptographically bound, native-approved project
installer would be a separate security feature, not a small bug fix. A user-run
terminal fallback remains opt-in only under the existing policy.

Rollback this candidate by reverting its hook/test commit; the preceding literal
read fix can remain. No configuration, installed skill or plugin file changes are
needed. Future Sites versions need fresh source review and a separate hash update.

## Validation

`tests/test_sites_dependency_hook.py` never executes the installer. It checks the
accepted shape, all module changes, invalid project markers, active cwd, changed
effective workdir, environment/preload overrides, links, shell extras, and retained
activation/MCP guards. Link checks use controlled mocks so Windows symlink
privileges are not needed. Ten targeted tests pass. Full suite before the final
Bash correction: 177 tests, three skips and three Windows symlink-privilege errors;
no assertion failures. The final correction was tested by the targeted suite.

Independent reviewer `hook_review_resumed` inspected all six source modules and
verified their hashes. Initial review found a Bash backslash identity mismatch;
the author corrected it and added a regression test. Reviewer rechecked the actual
diff, ran all ten targeted tests and repeated the original inert no-space-path
probe: backslash form blocked, forward-slash form allowed. Final verdict: approved
candidate, no remaining blockers; not authorization to activate. No installer ran.
