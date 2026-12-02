# Humanizer preference correction

The user rejected the inferred final-only output preference, automatic explanations of unfamiliar terms, and duplicate sentence-opening guidance. Natural technical wording refers to English prose, not coding rules. Explanations should be separate in chat only when requested, not inserted into documents, code or comments.

Revision bryan.2 restores original upstream output modes and retains all 26 patterns at a32f24407364c74c812b43c15926d638bee1e072. The brief custom reference retains natural English, useful technical terms and explicit document constraints. This supersedes conflicting preference statements in the earlier Humanizer decision.

Validation: built-in skill-creator validation passed; original output and pattern sections match upstream exactly. Coordinator synthetic checks are saved in tests/fixtures/humanizer/behavior-cases.md. Fresh static SkillSpector review covered all 16 files, retaining its reported concerns and reference-resolution caveats. Reviewed MCP installation succeeded and installed bytes match the reviewed staged package. New-session discovery and future writing quality remain unverified. No global instructions or approval settings changed.
