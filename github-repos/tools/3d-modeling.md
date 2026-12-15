# 3D modeling tools

## [Sculta — wrong-nebula/sculta](https://github.com/wrong-nebula/sculta)

**Status (2026-12-15):** Optional research candidate. Not installed, tested or scanned. Source checked at `bdf85539a2b4`. GPL-3.0. Project created 2026-12-02, so it is very new; GitHub showed about 26,900 stars.

**Use:** Lets an AI agent build 3D parts (boxes, holes, rounded edges, shells, threads) from short text commands, without opening Blender. Exports GLB, STEP, 3MF, STL and OBJ, and can render preview images. Offers a command-line program, a browser (WASM) build and an MCP server.

**Evidence:** The README says about 1.7 MB against 953 MB for Blender 5.3, a 95.5-100% pass rate against 79.1%, and 3.49 times fewer completion tokens on six modeling tasks. These are the project's own benchmark figures; not independently checked.

**Limits:** Covers mesh modeling, booleans and preview renders. It does not replace the whole of Blender. Export to `.blend` needs a local Blender. The README offers a setup prompt that makes an agent fetch and follow a remote file; do not use it, because it skips the staged security review.

**Source:** Found in [Instagram reel Dgu-YS3B6Dr](https://www.instagram.com/reel/Dgu-YS3B6Dr/) by AI Adventurer. [README](https://github.com/wrong-nebula/sculta/blob/bdf85539a2b458ba50e2acd92ec8a15d3bbc048b/README.md)
