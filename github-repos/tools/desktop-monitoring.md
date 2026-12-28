# Desktop monitoring and control

[Catalog](../README.md)

## [PhoneBox — ersinkoc/phonebox](https://github.com/ersinkoc/phonebox)

**Status (2026-11-26):** User-saved optional desktop companion application; not an agent skill, MCP, installed component or security-approved tool. Source documentation checked at 0fa26aef9456a04bd68b6ce38d7e16f3ec04c840; no runtime or security audit performed.

**Use:** Repurpose an Android phone as a configurable PC dashboard for CPU/GPU/RAM, local coding sessions (Claude Code, Codex, OpenCode), quota information, GitHub activity, media and optional touch controls. The user has a spare Samsung Galaxy S22 Ultra; its Android version should satisfy Android 5+ minimum. Actual pairing and widget compatibility remain untested. Useful for monitoring development and local WanGP workloads. Overlaps myoffice session monitoring, but adds physical dashboard and hardware monitoring; neither is required.

**Setup:** Windows 10/11, Linux or macOS desktop agent plus Android APK from official releases; USB (ADB debugging) or Wi-Fi pairing without ADB. Prefer trusted local Wi-Fi for first read-only pilot. No root or PhoneBox account required; MIT; optional provider services may cost money. Provider quota availability depends on actual login and integration, especially custom API providers such as FreeLLMAPI.

**Security:** Documentation states loopback settings server, paired keys and pinned TLS for USB/Wi-Fi; no project telemetry, but optional integrations access external services and local session data. Some session views can expose prompts/replies on paired phone. Agent permission prompts, macros, shell commands, process controls and other write actions should remain disabled during pilot. Windows release unsigned per checked README; avoid executing remote setup scripts blindly or bypassing security warnings. Review exact release provenance/checksums, APK, installer, permissions and network binding; SkillSpector alone is not an executable audit. Keep phone locked, avoid exposing port publicly, and do not enable ADB unless needed. For desk use, consider battery protection, ventilation, screen timeout/dimming and OLED burn-in.

**Sources:** [README](https://github.com/ersinkoc/phonebox/blob/0fa26aef9456a04bd68b6ce38d7e16f3ec04c840/README.md), [privacy policy](https://github.com/ersinkoc/phonebox/blob/0fa26aef9456a04bd68b6ce38d7e16f3ec04c840/PRIVACY.md), [guide](https://github.com/ersinkoc/phonebox/blob/0fa26aef9456a04bd68b6ce38d7e16f3ec04c840/docs/GUIDE.md), [releases](https://github.com/ersinkoc/phonebox/releases/latest), [demo](https://ersinkoc.github.io/phonebox/).

No installation, activation, device change, inventory or baseline change authorized by this catalog entry.

## [Argus — Ray-lea/Argus](https://github.com/Ray-lea/Argus)

**Status (2026-12-15):** Optional Windows application, not a skill. Not installed or tested. Source checked at `dec6d37c7575`; stable release 0.8.0 (2026-12-07). AGPL-3.0. Project created 2026-10-12.

**Use:** Replacement for Windows Task Manager. Keeps up to 30 days of history, so you can see which app slowed the PC earlier; shows what is locking a file, which app uses a port, and disk health. Supports Windows 10 22H2 and 11. Speed figures are the developer's own.

**Privacy:** Its privacy policy says no usage tracking and that data stays on the PC. It checks GitHub for updates daily by default and can fall back to third-party download mirrors; Settings → Updates → Download source → GitHub only stops that.

**Limits:** Young project with about 145 open issues. A user reports the program has no Windows code signature (#564). Another reports freezes during Modern Standby sleep (#562). Others report high GPU power and memory use (#563, #539). Leave three options off: Task Manager replacement (antivirus programs may flag it), kernel sensors (installs the PawnIO driver) and the privileged service.

**Setup:** winget package `Ray-lea.Argus`. Not covered by SkillSpector, which scans skills only.

[README](https://github.com/Ray-lea/Argus/blob/dec6d37c7575e5ddd979758cdac750ebd8629aa4/readme/README.en.md) · [Privacy policy](https://github.com/Ray-lea/Argus/blob/dec6d37c7575e5ddd979758cdac750ebd8629aa4/PRIVACY.md) · [Known issues](https://github.com/Ray-lea/Argus/blob/dec6d37c7575e5ddd979758cdac750ebd8629aa4/docs-en/known-issues.md)

## [vercel-labs/agent-desktop](https://github.com/vercel-labs/agent-desktop)

User-saved on 3 November 2026 for library discovery only. Not installed, scanned or activated; refresh the source and scan before any install. [Source assessment](../../knowledge/decisions/2026-11-03-four-popular-capability-candidates.json).

Operate local desktop applications through native accessibility interfaces.

Useful for local desktop GUI tasks; native binary plus OS permissions/session required. Prefer current connectors/browser tools when sufficient. Accessibility tree does not describe 3D canvas geometry; visual verification remains necessary.

Last checked revision: `93ae89e86fb849eeb5fc265b0b8e37eca56aaf72`. [README](https://github.com/vercel-labs/agent-desktop/blob/93ae89e86fb849eeb5fc265b0b8e37eca56aaf72/README.md) · [Skill instructions](https://github.com/vercel-labs/agent-desktop/blob/93ae89e86fb849eeb5fc265b0b8e37eca56aaf72/skills/agent-desktop/SKILL.md)

## [Hover — promptadvisers/hover](https://github.com/promptadvisers/hover)

**Status (2026-12-26):** Catalog-only desktop application; not a skill. Not downloaded, run, installed or security-audited. Documentation checked at `cfbc3a775b2f6aa10e6754c69a2ff5c31719b101`; latest release 0.9.13 (2026-12-25). MIT. Repository created 2026-12-18, about 155 stars, one main developer (Mark Kashef's video project).

**Use:** Floating bar that controls desktop apps by voice or text: click, type, open tabs, research, make images. Asks before sensitive actions; moving the mouse pauses it. Can use a Claude Code or Codex sign-in, an API key or a local model (the project warns that automated use of a subscription sign-in is subject to the vendor's terms). Also offers a local MCP bridge so those agents can request desktop actions. Overlaps the computer-use tools in the Claude desktop app and [agent-desktop](https://github.com/vercel-labs/agent-desktop): that one lets an agent operate apps, while Hover is an app you speak or type to yourself.

**Windows:** Marked experimental by the project. CI checks build and launch; one contributor reported a test click. Typing, voice and physical takeover are unverified; tab, display and system commands are not available. Installers have no publisher signature. macOS 14+ is the tested platform.

**Limits:** Open macOS reports, not reproduced here: often replies with text or stops without acting ([#13](https://github.com/promptadvisers/hover/issues/13), on 0.8.10), desktop control stops after permission approval ([#31](https://github.com/promptadvisers/hover/issues/31)), and window detection fails with TextEdit or Finder on 0.9.10 ([#32](https://github.com/promptadvisers/hover/issues/32)).

**Cost and privacy:** The app is free; voice (Gemini or Fish Audio), Google Decision 2, research (Firecrawl) and API models are billed by their providers. Window titles, control labels and on-screen text may go to the chosen model even with screenshots off. Leave YOLO mode and the phone companion off in any pilot.

**Sources:** [README](https://github.com/promptadvisers/hover/blob/cfbc3a775b2f6aa10e6754c69a2ff5c31719b101/README.md), [security policy](https://github.com/promptadvisers/hover/blob/cfbc3a775b2f6aa10e6754c69a2ff5c31719b101/SECURITY.md), [verification log](https://github.com/promptadvisers/hover/blob/cfbc3a775b2f6aa10e6754c69a2ff5c31719b101/docs/VERIFICATION.md), [releases](https://github.com/promptadvisers/hover/releases).

## [Smooth — fursonek/smooth](https://github.com/fursonek/smooth)

**Status (2026-12-29):** Windows application, not a skill. Installed on windows-2 at Bryan's request. Release 0.6.0 (2026-12-26), documentation checked at `f8599a83c721`. GPL-3.0, written in Rust. Repository created 2026-12-24, about 10,400 stars. No security audit.

**Use:** Replaces the Windows 11 taskbar, Start menu, Alt+Tab and quick settings with a floating bar. Adds clipboard history, a home panel with timer, to-do list and calendar, and AI plan limits.

**Privacy:** Its README says no telemetry and no account. It checks GitHub for updates a few times a day by default (Settings → About). Weather, calendars and GitHub activity use the network only after they are turned on.

**Limits:** Very new; the author calls it early. Unsigned. The author has only run it on Windows 11 x64 build 26300. Open reports include missing tray icons, file drag-and-drop problems and Snipping Tool window capture (#1445, #1447). PowerToys also uses global shortcuts, so conflicts are possible.

**Setup:** Download `smooth.exe` from the release and compare it with `SHA256SUMS.txt`. `--try` runs it beside the normal taskbar, `--install` installs it for the current user, `--restore` brings the Windows taskbar back and `--uninstall` removes it. Connecting Claude Code for AI limits changes the Claude Code status line setting; it is optional.

[README](https://github.com/fursonek/smooth/blob/f8599a83c7216d11eca02cb884f4af203839281f/README.md) · [Changelog](https://github.com/fursonek/smooth/blob/f8599a83c7216d11eca02cb884f4af203839281f/CHANGELOG.md) · [Open issues](https://github.com/fursonek/smooth/issues)
