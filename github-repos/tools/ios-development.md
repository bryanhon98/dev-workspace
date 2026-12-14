# iOS development without a Mac

[Catalog](../README.md) · [Full evidence register](../reviews.json)

Research options, not installation approvals. Use only the selected capability when needed; no blanket activation is recommended.

## [xtool](https://github.com/xtool-org/xtool)

A command-line tool that does the Xcode jobs you need for a small iOS app: build a SwiftPM package into an iOS app, sign it, and install it on an iPhone over USB. It runs on Linux and macOS. On Windows it runs inside WSL (Windows Subsystem for Linux), not natively. An agent such as Claude Code could write the Swift code and run `xtool new` and `xtool dev` to build and launch it.

Added at the user's request on 15 December 2026 for library discovery only. It first came in as a lead from an Instagram reel. Not downloaded, scanned or installed; this entry is from reading the source only. It is an application, not an agent skill. MIT licence, about 18.2k stars, latest release `1.24.0` (26 October 2026), last push 14 December 2026. A 2.0 beta adds hot reload, Xcode project builds and macOS apps.

**Requirements on Windows:** WSL, plus USB passthrough to WSL with USBIPD (an iTunes relay is the documented alternative), and `usbmuxd`. You must download `Xcode.xip` yourself from Apple's site, signed in with an Apple ID, and `xtool setup` extracts the iOS SDK from it.

**Security and accounts:** `xtool auth` offers two sign-in modes. The API key mode uses Apple's public App Store Connect API and needs a paid Apple Developer Program membership. The password mode works with any Apple ID (email, password and 2FA) but uses private Apple APIs, and the docs suggest a throwaway Apple ID. Apple can change or block private APIs at any time. Before any install: confirm the WSL and USBIPD setup, choose the sign-in mode and Apple ID, and ask in chat before installing xtool, WSL packages or USBIPD.

**Overlap:** Nothing in the current setup builds iOS apps. Mirroir MCP (in [device-control MCP tools](../mcp/device-control.md)) automates an iPhone but needs a Mac, and does not build apps.

Last checked revision: `27c3022a2c029a18c3ce25915b4233caf823d6a0`. [README](https://github.com/xtool-org/xtool/blob/27c3022a2c029a18c3ce25915b4233caf823d6a0/README.md) · [Linux/Windows installation](https://github.com/xtool-org/xtool/blob/27c3022a2c029a18c3ce25915b4233caf823d6a0/Documentation/xtool.docc/Installation-Linux.md) · [License](https://github.com/xtool-org/xtool/blob/27c3022a2c029a18c3ce25915b4233caf823d6a0/LICENSE.md) · [Docs site](https://xtool.sh)
