# Humanizer: natural writing with technical detail

User decision: update Humanizer from upstream and customize it to avoid overexplaining or sounding like an AI. Earlier corrections explicitly retained useful technical terms, requested ASD-STE100-inspired clarity and required answers to stay in existing form fields. This is a skill-specific preference, not a change to global instructions.

Source: [blader/humanizer](https://github.com/blader/humanizer/tree/a32f24407364c74c812b43c15926d638bee1e072), observed 2026-12-02; upstream version remains 4.0.0. Previous managed installation matched its receipt without local modifications. Upstream changes improve informal voice handling, examples and validation.

Decision: keep the existing skill name and all 26 patterns. Add local revision bryan.1, final-only pasted output and a short conditional reference for audience, detail and format. Preserve the MIT license and unchanged upstream code. Original upstream snapshot is in skills/external/humanizer; deployable customization is in skills/custom/humanizer. The two are explicitly distinguished in inventory.

Validation: built-in skill-creator validator passed. Package consistency checks passed (26 patterns, 5,491-word entrypoint, consistent upstream version labels, linked reference, unchanged license). Coordinator self-tests cover technical prose, short replies, form limits, informal voice, code/caveat preservation, impossible constraints and non-trigger scope; see tests/fixtures/humanizer/behavior-cases.md. These are not independent trials or evidence that every future answer will sound natural. Upstream executable validation commands were not run during static inspection.

Deployment: the reviewed MCP installer returned success, followed by exact byte comparison of all 16 installed files. Fresh-session discovery and human prompt display are not independently proven by a successful tool return. No global approval settings were changed.

Maintenance: retain custom metadata and the reader-and-detail reference during future upstream updates; compare exact revisions, test affected behavior and rescan before activation. To roll back, recover the prior reviewed source from Git history, stage it, and use the same controlled update process. Do not manually overwrite active skills or reuse old scan approval for changed bytes.
