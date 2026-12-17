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
