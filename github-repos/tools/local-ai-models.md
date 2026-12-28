# Running AI models locally

[Catalog](../README.md)

## [Magnitude — magnitudedev](https://github.com/magnitudedev/magnitude)

Local inference engine (the program that runs an AI model) that spreads large models across GPU memory, RAM and SSD.

**Status:** Saved from a user question, checked 2026-12-18 at `57c354bd8bc241ef9ee1d6476bd96a4658724b63`; latest release 0.3.37 (2026-12-17). Catalog only; not installed, scanned or enabled.

**Use:** Running large mixture-of-experts models, which use only a small part of the model for each token, on one computer. Connects to Codex, Claude Code and other agents.

**Speed claims:** The project reports a 66 GB, 2-bit Qwen 3.8 Flash Next on an RTX 3090 with 64 GB RAM. Launch coverage gave 41 tokens per second; later coverage gives 79. No independent test of that setup was found. Other users report much lower speeds than expected on different hardware. Answer quality at 2-bit was not measured in the coverage read.

**Fit:** Not usable for this job on the main Windows PC checked on 2026-12-18 (GTX 950M 2 GB, 12 GB RAM, 21 GB free disk). Reconsider with a much stronger computer.

**Cautions:** Apache-2.0. Very frequent releases; open Windows install and memory issues. The command-line install pipes a remote script into PowerShell; do not run it without review.

**Evidence:** [README.md](https://github.com/magnitudedev/magnitude/blob/57c354bd8bc241ef9ee1d6476bd96a4658724b63/README.md) · [ActuIA coverage](https://www.actuia.com/en/news/magnitude-runs-a-66-gb-ai-model-on-a-24-gb-graphics-card/) · [ComputingForGeeks test](https://computingforgeeks.com/magnitude-inference-engine-install/). Not live-tested.

## [Unsloth — unslothai](https://github.com/unslothai/unsloth)

Desktop app and Python library that runs and trains AI models on your own computer. The team also publishes compressed copies ("quants") of open models.

**Status:** Saved from a [reel](https://www.instagram.com/reel/Dhf9m8zt_lp/), checked 2026-12-29 at `b093dc38e93675b237eeeb4e4112e7279c38d212`; latest release v0.1.943-beta (2026-12-28). Catalog only; not installed, scanned or enabled.

**Use:** Chat with local models, serve them through an OpenAI-compatible API, connect them to Claude Code or Codex, and fine-tune models. Overlaps Magnitude, Ollama and LM Studio.

**Model in the reel:** [Qwen4-35B-A3B GGUF](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF), Apache-2.0. The model dates from 2026-12-03; the 2026-12-28 update adds "Dynamic v3.5" compression to some sizes, not all. An 11.5 GB lookup table (the "engram") stays on the SSD, so downloads are larger than the memory figures.

**Memory (RAM + GPU memory, engram on SSD):** 2-bit 12–16 GB; 3-bit 17–19 GB; 4-bit 21–25 GB. "Runs on 16 GB" means a 2-bit copy with nearly all of that memory free.

**Benchmark claims:** Unsloth's own tests, against other compressed copies of the same model, not other models. On Terminal Bench 4.1 the official FP8 model scores 22.58, the v3.5 2-bit and 3-bit copies 15.85–17.74, and 4-bit `UD-Q4_K_XL` 19.11. The 400+ tokens per second figure is for an RTX 5090. No independent test was looked for.

**Fit:** Plausible but untested on windows-2 (RTX 4070 12 GB, 16 GB RAM, NVMe SSD). First candidate: `UD-IQ3_XXS`, a 28.7 GB download with about 17.2 GB of weights in memory, split between GPU and RAM. 4-bit would be tight.

**Cautions:** The core library is Apache-2.0, but the desktop app and Studio are AGPL-3.0. Beta releases; 566 open issues, including Windows install, sandbox and system-freeze reports. No published security advisories, which does not prove it is safe. "No telemetry" is the vendor's statement. One Windows install method pipes a remote script into PowerShell; do not run it without review. WinGet lists `UnslothAI.Unsloth` according to the project's README.

**Evidence:** [README.md](https://github.com/unslothai/unsloth/blob/b093dc38e93675b237eeeb4e4112e7279c38d212/README.md) · [Qwen4 guide](https://unsloth.ai/docs/models/qwen4) · [Dynamic v3.5 results](https://unsloth.ai/docs/basics/dynamic-3.0-ggufs/unsloth-dynamic-3.5-ggufs). The repository has tests and CI workflows; they were not run here. Not live-tested.
