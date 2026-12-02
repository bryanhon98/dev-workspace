# Humanizer: two personal preferences

The user approved reducing customization to ASD-STE100-inspired clarity while retaining technical terms/details, and teaching explanations separately in chat only when asked. Document questions, textboxes and page limits belong to each task rather than the global skill. This supersedes the broader bryan.1 and bryan.2 customization decisions.

Revision bryan.3 places the two preferences directly in SKILL.md and removes the separate reference. Original output modes, 26 patterns, code and MIT license remain unchanged from pinned upstream a32f24407364c74c812b43c15926d638bee1e072. README and changelog describe the narrower customization.

Verification: built-in skill-creator validation and static upstream comparison passed. Coordinator behavior checks remain in tests/fixtures/humanizer/behavior-cases.md. Fresh SkillSpector scan covered 15 files, retaining reported concerns and metadata reference caveats. Reviewed MCP installation succeeded; all installed files match the staged package and managed receipt. Fresh-session loading and future output quality are unverified. No global instructions or approval settings changed.
