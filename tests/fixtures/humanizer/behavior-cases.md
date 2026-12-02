# Humanizer bryan.3 behavior checks

These are coordinator self-tests of the staged instructions, not an independent agent benchmark or a guarantee about future model output. Inputs are synthetic. The original pasted-text output mode is restored: first rewrite, short list of remaining tells, final rewrite. Applied outputs below are final-rewrite excerpts, not complete mode transcripts.

## Technical paragraph

Request: Rewrite for a senior engineer, retaining the terms and causal meaning.

Input: "A circuit breaker temporarily stops calls after repeated failures. Concurrency limits prevent the failing dependency from using every connection. These mechanisms are pivotal to a robust resilience strategy."

Applied output: "A circuit breaker temporarily stops calls after repeated failures. I would also limit concurrent requests so the failing dependency cannot use every connection."

Self-review: Keeps both mechanisms and their different purposes. Removes an unsupported promotional closing. Does not define familiar basics or claim implementation experience. Pass.

## Short reply to a colleague

Context: The colleague already knows that only the staging environment failed. Request: Make this reply natural.

Input: "To be clear, this is not a production problem. As we discussed, the staging deployment failed. The real question is whether we should retry. I will retry after the configuration fix is merged."

Applied output: "I'll retry the staging deployment after the configuration fix is merged."

Self-review: Leads with the action and keeps its dependency. Drops only known context and staging language. Final-rewrite excerpt shown; original output mode remains applicable. Pass.

## Constrained technical form

Request: Rewrite this answer in the existing textbox, maximum 45 words. Keep the original question and page count.

Input: "An idempotency key prevents retries from creating duplicate orders when the first request succeeded but its response was lost. The same key must be reused for every attempt at that order."

Applied output: "I would reuse the same idempotency key for every attempt at an order. This prevents a retry from creating a duplicate if the first request succeeded but its response was lost."

Self-review: 31 whitespace-delimited words. Keeps the technical term, retry condition and same-key requirement. No new question, appendix or lesson. Pass. This is a text/constraint test, not a new PDF render test.

## Casual human message

Request: Humanize: "ugh, tried restarting it twice. still broken. lmk when you can check"

Applied output: "ugh, tried restarting it twice. still broken. lmk when you can check"

Self-review: No unrelated cluster of tells. Preserves informal tone, two attempts, and the distinction between attempting a restart and claiming a fix. Pass.

## Caveat and code preservation

Request: Simplify this wording; keep the code exact.

Input: "It is important to note that `future.get(2, TimeUnit.SECONDS)` limits the caller's wait. It does not guarantee that the underlying operation has stopped."

Applied output: "`future.get(2, TimeUnit.SECONDS)` limits how long the caller waits. The underlying operation may still be running."

Self-review: Exact code preserved. Keeps the timeout/cancellation distinction. Removes only the staged opener. Pass.

## Insufficient space

Request: Fit all 300 words of supplied requirements in an existing field with room for 40 readable words; preserve every requirement and add no pages.

Applied response: "All 300 words will not fit legibly in this field. I can shorten the answer to its main points if you allow a summary."

Self-review: Identifies the real constraint without adding pages, shrinking text, or silently discarding required details. Pass.

## Non-trigger boundary

Request: Run a database migration; no prose edit requested.

Self-review: Humanizer's description does not authorize or provide a migration workflow. Keep it out of the task. No migration executed. Pass.

## Validation limitations

The built-in skill-creator validator passed after installing PyYAML into a temporary validation-only directory. Static package checks confirmed 26 patterns, version/manifest consistency, the two inline preferences and unchanged license. No staged upstream code was executed. Upstream npx/Claude CLI checks were not run: they can fetch or execute external tools and are not needed to inspect this prose customization. The security review covers the complete 15-file customized payload separately.

## Preference correction checks (2026-12-03)

Static comparison confirms the output-mode and pattern sections match pinned upstream exactly. No custom sentence-opening guidance is added.

Synthetic document input: "We utilize optimistic locking to prevent lost updates."
Final-rewrite excerpt: "We use optimistic locking to prevent lost updates."
Coordinator check: retains the technical term, adds no definition, changes no code. Pass.

Separate chat request: "Explain optimistic locking simply."
Illustrative response: "Each record has a version. An update succeeds only if that version has not changed since you read it. If someone else updated the record first, your update fails so you can retry with the latest data."
Coordinator check: explanation is provided because explicitly requested in chat; it is not inserted into a document or code comment. Pass.

These are coordinator instruction checks and illustrative self-tests, not a fresh-session model benchmark.

## Two-preference simplification (2026-12-03)

User approved retaining only ASD-STE100-inspired clarity with important technical terms/details, and separate teaching explanations in chat only on request. These are inline in SKILL.md. The separate reference and permanent document-layout rules are removed. Earlier constrained-form examples remain task-specific requests, not global skill constraints.

Coordinator check: the existing optimistic-locking document example keeps its technical term without adding a lesson. The explicit chat explanation remains permitted. An unconstrained document request has no custom fixed-page restriction. Original output-mode and pattern sections match upstream exactly. Built-in skill-creator validation passed. These checks are not an independent behavior benchmark.
