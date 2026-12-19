# Codex Desktop appearance mods

[Catalog](../README.md)

## [Codex Prism — XiGuaOhh](https://github.com/XiGuaOhh/codex-prism)

**Type:** Unofficial appearance mod for the OpenAI Codex Desktop app on Windows (Store/MSIX version). Not a skill or plugin; a port of RMvdesi/obsidian-prism.

**Status:** Saved from a user-supplied Notion guide (Traditional Chinese, tested v0.3.3). Checked 2026-12-19 at `4a94e8e2deea678c8abf103efde9b7aed58da2b0`, release v0.3.7 (2026-12-18). GPL-3.0. Created 2026-12-13; about 160 stars. Catalog only; not installed, scanned or enabled.

**Use:** Glass-style UI, wallpapers (images and video), animated pets, smoother typing motion, and a context/cache/speed usage capsule with a usage heatmap. Alt + Shift + P opens its panel.

**How it works:** A logon daemon starts Codex with Chromium's remote debugging port on 127.0.0.1 and injects its scripts into the Codex windows. It says it does not modify Codex files, `app.asar`, credentials or databases. "Live UI updates" download signed UI code that then runs inside the Codex window.

**Cautions:** Unofficial; the author says it cannot guarantee account-terms compliance or zero risk. While the debugging port is open, any local program can drive the Codex window, and Codex can run commands on this PC. Live updates run new author-supplied code inside Codex. Needs Node.js 22+. Lower-risk option: the repo's offline `native-themes.html` exports colours into Codex's own Settings → Appearance without installing Prism.

[Reviewed snapshot](https://github.com/XiGuaOhh/codex-prism/tree/4a94e8e2deea678c8abf103efde9b7aed58da2b0) · [README.md](https://github.com/XiGuaOhh/codex-prism/blob/4a94e8e2deea678c8abf103efde9b7aed58da2b0/README.md) · Not live-tested.
