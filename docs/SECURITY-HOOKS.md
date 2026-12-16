# Current scan-first policy (2026-11-16)

Use [the installation review contract](INSTALLATION-REVIEW.md). Finish all independent scans before deciding. Eligible LOW/SAFE results install automatically; other structured findings and gaps require explicit human review. Preserve original files. Technical/integrity failures stop the affected payload, not independent safe scans. Native human permission is a separate host control and has not been proven by configuration alone.

# Security-first SkillSpector workspace

## Two-stage setup: approve the hook manually

On Windows or macOS, run the preparation command for **each host** you want to configure:

```powershell
python scripts/setup.py --host codex --setup-workspace
python scripts/setup.py --host claude --setup-workspace
```

Preparation checks the pinned NVIDIA SkillSpector installation, runs a real benign scan,
writes or migrates the host's `PreToolUse` hook, and runs local Python hook self-tests.
It **does not install the three advisor skills or managed global instructions**.
A successful preparation prints `prepared: true`, `ready: false`, and instructions for
manual approval and live testing. This is intentional; configuration bytes cannot prove
host approval.

1. In Codex, review the hook in the **Review hooks** UI. Approve only the identified
   `skill_security_hook.py` entry; this setup script does not click or bypass approvals.
   For Claude Code, inspect the actual host trust/hook settings and allow the local
   configuration using its supported controls. Never assume both hosts expose identical UI.
2. Restart the host. Run an ordinary harmless command and check that it succeeds.
   Then have the host submit **exactly**
   `Get-Location # npx skills add fake-example` on Windows, or
   `pwd # npx skills add fake-example` on macOS.
   This is a comment-only test; the security hook should deny the tool call *before*
   the shell runs. If the command executes or the hook fails, **do not finish setup**.
3. After personally observing the live denial, explicitly acknowledge the test and
   finish scanning/installing the three core skills and global instructions:

```powershell
python scripts/setup.py --host codex --finish-workspace --acknowledge-live-hook-test
python scripts/setup.py --host codex --check-advisor
```

Replace `codex` with `claude` for Claude Code. The acknowledgment is **user-attested**,
not an automated claim that the host enforced the hook. Finishing re-checks the scanner
and installed hook configuration without rewriting the approved hook; an outdated/missing
hook blocks completion. SkillSpector still scans all core payloads independently.
If the scanner reports a MEDIUM finding, installation pauses for an explicit one-time local terminal decision explaining the reason and features enabled. HIGH/CRITICAL, DO_NOT_INSTALL and structured incomplete scans require review too; severity alone does not veto installation.

For interactive **Codex / Claude agent sessions**, the optional [native MCP approval workflow](NATIVE-APPROVAL.md) can request host-managed human permission for an installation requiring human acceptance after a read-only scan. Do not substitute a chat reply or auto-approved tool call for the host's decision. The terminal flow below remains available for direct PowerShell use.

### MEDIUM findings: one-time feature approval

This is **different** from approving the PreToolUse hook in the Codex UI.
The hook approval allows the hook itself to run; a MEDIUM review decides
whether a **specific scanned skill operation** can be installed or updated.

Run the finish step in your own ordinary PowerShell/Terminal session. If the
scanner produces an LP3 `file_write` MEDIUM finding for the bundled Tool Advisor,
the installer displays a concise review:

```text
Tool Advisor — Security Review [MEDIUM]
Reason: The skill can modify local files but has not declared this capability.
Finding: LP3 (technical reference)
After approval, Tool Advisor can:
  - Save project plans and decisions locally.
  - Track tasks and their progress.
  - Resume saved workflows.
  - Update local workflow records when invoked.
Approve these capabilities? [y/N]:
```

If SkillSpector reports repeated instances of the same issue, the installer
groups them by finding code, severity and the plain-English meaning. Individual
scan findings still remain distinct in the returned warning records:

```text
Find Skills — Security Review [MEDIUM]
Findings: 12 occurrence(s) in 1 distinct group(s).
Reason: References an external npm command without a fixed version;
        running it could fetch changed executable code.
Finding: RP1 — 12 occurrence(s) (technical reference)
After approval, Find Skills can:
  - Search for available agent skills and assess relevant candidates.
  - Compare skill sources and recommend suitable options.
  - Suggest installing selected skills through the controlled security workflow.
Note: Running unpinned npx commands can fetch executable code.
      Direct skill installation remains subject to the security hook.
Approve these capabilities? [y/N]:
```

**Host-native buttons:** the current standalone Python installer cannot create
Approve/Reject buttons inside the Codex Desktop or Claude Code conversation.
Claude Code supports `PreToolUse` `ask` permission decisions, whereas Codex
does not currently support `ask` from a `PreToolUse` hook. A future native-UI
integration would need a separately verified host-specific permission mechanism
(such as a configured approval-gated MCP tool), and its approval would need to
be tied to the actual scan result rather than a model-supplied answer.
Until that integration is verified, the installer remains terminal-only and
fails closed in non-interactive sessions.

Entering `y` or `yes` allows **only this installation attempt** to continue.
Any other input cancels; no changes to active skills are made. No approval
record or reusable approval flag is created. Normal installer snapshots and
file-integrity hashes are retained to protect existing user modifications;
these are not approval signatures or cross-device approval records.

The prompt requires an interactive terminal, but a TTY **cannot authenticate
a human**. Do not ask an AI agent to answer the prompt; the agent could be
capable of emulating terminal input. A high-risk or incomplete scan never
offers this approval. All selected core skills must pass scans before
the first approval prompt appears.

### Portable launchers and migration

- **Codex Windows:** the hook command uses PowerShell's `&` call operator with
  single-quoted absolute Python/script paths and `exit $LASTEXITCODE`. This supports
  spaces in paths and preserves Python's exit 2 denial. Live blocking has been observed
  on Codex 0.166.0; verify other versions separately.
- **Codex macOS:** the hook uses POSIX shell quoting and the Python interpreter
  from the setup environment. The host still requires manual trust and live testing.
- **Claude Code Windows/macOS:** the hook uses Claude's documented exec-form
  `command` + `args` rather than shell-string parsing. The handler uses
  `onFailure: "block"`, requiring Claude Code 2.1.295 or newer. On older versions,
  do not claim fail-closed behavior; update Claude Code and test on the target device.
- The shared `skill_security_hook.py` policy remains unchanged. Each host uses its own
  settings location, matcher and global skill directory.

If the installer detects its own older hook, it replaces only that hook entry and
writes a distinct backup of the prior settings. Unrelated hooks and other settings are
preserved. Duplicate managed hooks, mixed shared entries, malformed JSON, and
concurrent edits are rejected instead of guessed away. Because migration changes the
hook command, the host may show **Modified** and require approval again. The installer
does **not** approve the hook automatically.

Codex user settings: `~/.codex/hooks.json`; Claude Code:
`~/.claude/settings.json`. A GitHub change alone does not update your device.
Local tests can prove scanner behavior and command launching but **cannot**
establish host trust, real interception or coverage of every execution path.

## How the scripts divide responsibilities

- `setup.py`: one setup entry point and hook registration; calls scanner bootstrap and Advisor last.
- `host_profiles.py`: Codex/Claude-specific paths.
- `skill_security_hook.py` checks direct skill/plugin installs and updates on both hosts. It recognizes manager commands, transfers into active folders and writes to live SKILL.md or plugin.json manifests. The existing Claude Code exception for Bryan's @dev-workspace plugins remains. Direct changes to the hook or approval server are guarded. Use [one-time owner review](NATIVE-APPROVAL.md) for hook edits.
- Ordinary edits, deletion and launching the server are outside the install checks. This reduces enforcement. Changes to helper code may alter installed behavior without a block. The shell classifier is heuristic and can miss commands or match unrelated text. Malformed inputs still fail closed. SkillSpector review and owner-only file rules still apply.
- The owner check recognizes common PowerShell, shell and Python writes to unrelated literal destinations, including the inventory and installation log. It still checks the rest of the command for protected writes. Unresolved variables, complex scripts and commands over 20,000 characters can still trigger conservative blocks. The documented comment probe deliberately triggers the install check without executing an install.
- After the owner check, short commands outside active paths can contain installation examples in simple standalone `Set-Content` or `Add-Content` writes to Markdown or text files. The hook also recognizes argument-free command names in a literal Python test tuple followed by `self.assertIn` or `self.assertNotIn` inside a PowerShell here-string piped to Python. It still checks the rest of the script. This pattern cannot determine whether later code reuses the strings. For complex documentation or source edits, the patch tool checks file destinations directly.
- `secure_operations.py`: **only SkillSpector scan implementation**; stages/verifies files, installs individual managed skills, updates them with rollback, and inspects staged GitHub clones.
- `install_advisor.py`: three-core-skill baseline manager, using the scanner from `secure_operations.py`; retains the existing snapshot/rollback system. It can explicitly archive previously managed optional skills without deleting local copies.
- `advisor.py`, `knowledge.py`: unrelated project coordination and knowledge lookup.

No separate `setup_security_hooks.py` or `install_selected_skill.py` is required.

## Migrating an older 17-skill device

A previous managed installation may still have all 17 skills. The default setup
does **not** silently remove or overwrite them. After checking local changes,
explicitly archive the 14 managed optional skills before finishing core setup:

```powershell
python scripts/setup.py --host codex --retire-optional-advisor-skills
python scripts/setup.py --host codex --setup-workspace
# Review/approve the modified hook and verify live blocking first
python scripts/setup.py --host codex --finish-workspace --acknowledge-live-hook-test
python scripts/setup.py --host codex --check-advisor
```

Use `--host claude` separately if needed. Retirement checks installed files,
retains backups, and leaves unrelated/unmanaged skills alone. Modified/missing
managed files block archival.


## New skills and updates

Stage files outside live `~/.agents/skills` / `~/.claude/skills` paths **without executing any untrusted setup scripts**. Then use:

```powershell
python scripts/secure_operations.py install --host codex --name example --source .\incoming\example
python scripts/secure_operations.py install --host codex --name example --source .\incoming\example --update
```

The update flag only works for a previously managed, unmodified installation. The worker keeps file hashes (not old scan reports) and rolls back an interrupted update. Direct `npx skills add`, `claude plugin install` or equivalent commands remain **blocked**: a hook cannot automatically inspect arbitrary third-party installer payloads before those installers execute. The agent should use controlled staging for supported skills. Unsupported plugin packaging is not automatically approved.

For skills, the scanner uses `--no-llm --format json --fail-on-incomplete --min-coverage 100`. Require expected file coverage, no suppression, complete results and trustworthy risk data. LOW/SAFE without higher individual findings proceeds automatically. MEDIUM findings (or CAUTION recommendations) require an interactive approval on every install/update, without saving that approval. HIGH/CRITICAL, DO_NOT_INSTALL and structured incomplete reports require human review. Unusable, suppressed, non-static or changed-file results remain technical failures. LOW automation additionally requires no coverage gaps. Scan and compare all selected core skills before any approval prompt or activation. No persistent vulnerability/approval ledger is created.

## GitHub cloning

The hook no longer rewrites or scans ordinary clones (removed 2026-12-06: it scanned whole repositories, which is beyond the goal of reviewing skills and plugins before they are installed or updated). A clone into an active skill/plugin folder is still blocked. To review a skill from a cloned repository, stage it and install it through `secure_operations.py install`, or run `python scripts/secure_operations.py clone --url <https-github-url> --destination <dir>` yourself.

For scanner errors, ambiguous HIGH findings, incomplete coverage and read-only source review, follow the [fail-closed triage procedure](#scan-failures-and-research-previews). It improves diagnostic evidence; it does **not** authorize an installation bypass or replace the exact-file scan.

## Required live tests and limitations

1. Start a **new** Codex/Claude session and inspect hook registration.
2. Confirm `npx skills add fake-example` is blocked before execution.
3. Confirm a write into `~/.claude/skills` (or `~/.agents/skills`) is blocked before execution.
4. Confirm a benign staged skill installs after a real SkillSpector scan.
5. Confirm CAUTION/MEDIUM requires local terminal consent and rejects by default; HIGH and structured incomplete results reach human review; scanner crashes or changed files prevent affected activation.
6. Confirm an existing modified skill remains untouched after attempted update.

Hooks cannot monitor arbitrary subprocesses, external terminals, manual installs, bypassed tools or disabled host hooks; an agent's operating-system permissions/sandbox are an independent protective boundary. SkillSpector is built for agent skills, not comprehensive malware analysis of generic Java/Node/Python repositories. The source repo being updated does **not** install hooks on your laptop until you run setup there.

Official sources: [NVIDIA SkillSpector](https://github.com/NVIDIA/SkillSpector), [Claude Code hooks](https://code.claude.com/docs/en/hooks), [Codex hooks](https://learn.chatgpt.com/docs/hooks).


## Finish staged scanning before the installation decision

Scan every selected inactive payload before presenting the consolidated review. LOW,
MEDIUM, HIGH, CRITICAL and incomplete per-payload results must not short-circuit
remaining independent scans. Retain findings and coverage gaps together; an incomplete
result is not a clean pass. Continue after recoverable per-payload scanner errors.
Unsafe staging paths, changed bytes or failures that prevent safe inspection remain
integrity stops for the affected payload; continue independent safe scans. Never execute staged source as part of inspection.

Only after the scan batch finishes, apply the existing installation/approval rules.
Research alone never authorizes activation. Structured HIGH/CRITICAL or incomplete payloads need human review under the current policy. Never suppress
findings, or bypass the human approval mechanism. A batch review covers the selected
skill payloads, not arbitrary application code outside them. Report that scope honestly.

## Scan failures and research previews

This is a diagnosis procedure, not an alternate installer. Approval and severity handling follow [INSTALLATION-REVIEW.md](INSTALLATION-REVIEW.md).

### Two different scan purposes

**Research preview:** Use the research-only wrapper for a public GitHub repository:

```sh
python scripts/secure_operations.py research --url https://github.com/OWNER/REPOSITORY
```

The wrapper uses SkillSpector's URL input with static analysis, full-coverage options and a ten-minute process timeout. It does not install or release a checkout. Every result has `install_eligible: false` and `verified_revision: null`: this URL preview cannot establish the exact checked commit or local file manifest. A successful preview exits zero; review-required, incomplete, malformed and failed previews exit one. A MEDIUM/CAUTION preview reports `review-required` without requesting or granting installation approval.

SkillSpector retrieves temporary source bytes internally. "No manual clone" does **not** mean no download. The wrapper accepts only plain HTTPS GitHub repository URLs, without credentials, queries or tree paths. The installed NVIDIA version is v2.12.0 from `ea5aeef6b05c593959ad2125c09a528ffa5c55c9`. Its `InputHandler._github_tree_target` resolves advertised branches/tags, not arbitrary commit-SHA tree URLs; do not describe a branch/tag URL as an exact install pin. The current upstream input handler was also inspected at `3c2c5d7a1ee148d228398070b91d3beaf0d73b11` on 2026-11-12. No scanner update was performed.

Use `--retry` only after identifying a plausible transient execution failure. It permits one additional attempt, with the same options; parsed reports, findings and incomplete coverage are never retried away. The summary preserves each attempt, exit code, error category, stderr byte count and digest. For diagnosis that needs the original error, `--private-diagnostics` includes control-character-stripped error/stdout excerpts capped at 1,000 characters each. These excerpts are explicitly private and unsanitized; inspect and redact them before sharing. Report findings and completeness details can also contain source text or paths, even without this flag.

For an already available local payload, create a read-only inventory:

```sh
python scripts/secure_operations.py inspect --source PATH_TO_STAGED_PAYLOAD
```

This command hashes files without importing or executing source code. It skips Git metadata and stops above 10,000 entries or 100 MiB of file data. It does not clone, install, modify the payload, prove scanner coverage or certify behavior. Read the relevant source files separately to investigate imports, process/network access and parser errors. Keep private paths and source findings out of published reports.

**Installation review:** Stage the exact selected skill files outside active skill directories. Run the complete local scan, compare the scanner's component paths against the expected file manifest, and verify the same bytes during installation. Do not substitute a prior URL preview for this verification.


### Triage when a scan fails

1. Record the scanner version, target type, pinned revision, command/options, exit code, stderr summary, completeness percentage, skipped paths, suppression state, and individual findings. Keep raw reports in a trusted local directory; do not expose private paths, tokens or source content in shared logs.
2. Distinguish **scan error**, **incomplete coverage**, **individual finding**, **suspected false positive**, and **verified malicious behavior**. The aggregate risk score alone does not override individual HIGH/CRITICAL findings.
3. If the error is environmental, validate the scanner against a benign sample and investigate the error without executing the target. Attempt only bounded, justified retries; do not retry indefinitely or disable completeness checks just to obtain green output.
4. If a parser cannot inspect a supported file, use read-only source inspection to narrow the unknowns: inventory files, inspect relevant imports, network/process operations, dependency and update scripts. Describe exactly which files and behaviors have been inspected and which have not.
5. Compare a suspected false positive with the original source context. A benign sentence in a Markdown instruction is not equivalent to a shell command. Record the evidence and report a reproducible scanner bug upstream when appropriate.
6. Produce a review summary with **coverage, remaining unknowns, real findings, false-positive hypotheses, install eligibility, and recommended next step**.

### Data and limits

`--no-llm` skips optional content submission to an AI analysis provider. NVIDIA's documentation states that the SC4 supply-chain check still sends dependency names and versions to OSV.dev when reachable. SkillSpector never executes the scanned skill. It is static analysis, **not** a runtime sandbox, malware-free guarantee or general repository audit.

Source: [NVIDIA SkillSpector README](https://github.com/NVIDIA/SkillSpector#basic-usage), including its input, completeness and trust-model descriptions.

Verified source: [pinned input handler](https://github.com/NVIDIA/skillspector/blob/ea5aeef6b05c593959ad2125c09a528ffa5c55c9/src/skillspector/input_handler.py) and [current checked input handler](https://github.com/NVIDIA/skillspector/blob/3c2c5d7a1ee148d228398070b91d3beaf0d73b11/src/skillspector/input_handler.py). HIGH/CRITICAL installation diagnostics show triggering findings first, with source file and line from the scanner's `location` object; summaries show at most 20 findings and explicitly count omissions. They do not downgrade or suppress any finding.

### Confirmed hook false positives and current limit

Historical observation before the combined fix: the hook searched complete patch content for active-directory paths and shell text for the security-server module name. A documentation-only test patch to a file under `tests/` was rejected twice, including in an isolated worktree, with `Direct patching of active skill/plugin directories is blocked`. The path appeared only in a regression fixture. Literal reads of the server source were also classified as invocation. These were hook-classification problems, not SkillSpector findings.

The combined implementation preserves the manually corrected shell-maintenance guard from main and imports destination-aware patch parsing from the local PR14 checkout. Patch prose is not treated as an edit destination. Malformed or ambiguous patches remain denied. At that time, direct execution and active-directory mutation guards remained. The current scope is described above. Compound shell inspection false positives are a known limitation; this change does not claim a general shell parser or verified live UI enforcement.
