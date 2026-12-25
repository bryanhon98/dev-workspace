# Knowledge

What Tool Advisor reads, and what has been learned so far.

| File or folder | What it is |
|---|---|
| [BUILD-FLOW.md](BUILD-FLOW.md) | How a Tool Advisor task runs, from request to checked result |
| [ADVISOR.md](ADVISOR.md) | How to find and compare skills and tools |
| [ROUTING.md](ROUTING.md) | Where to look first for each kind of job |
| `capabilities.json` | Words that the search treats as related |
| [decisions/](decisions/README.md) | Dated comparisons and results, one file each |
| [reel-library/](reel-library/CATALOGUE.md) | Tools and lessons from saved Instagram reels |

## Search commands

```sh
python scripts/knowledge.py search "design audit" "accessibility"   # everything saved, short form (--full for one query)
python scripts/knowledge.py external "image to 3d" "3d model"       # skills.sh and GitHub, keywords only
python scripts/knowledge.py tools                           # every saved tool, one line each (then --part 2)
python scripts/knowledge.py reels                           # every idea seen only in reels (then --part 2, or --group NAME)
python scripts/knowledge.py check-read CODE CODE            # confirm that both lists were printed in full
python scripts/knowledge.py installed                       # skills and plugins on this device, and which are not saved
python scripts/knowledge.py show reel-catalogue:insomnia    # one reel entry with all its sources
```

## Reel library

- [CATALOGUE.md](reel-library/CATALOGUE.md): start here. One entry per tool or lesson, merged from every reel about it.
- `catalogue.json`: the source of that page.
- [triage.json](reel-library/triage.json): hidden reels and words, each with a reason. Delete an entry to bring it back.
- [META-PROMPT.md](reel-library/META-PROMPT.md): the prompt that turns saved reels into an import file.
- [REVIEW.md](reel-library/REVIEW.md): what the November import holds and what it lacks; `coverage.json` has its counts.
- `imports/`: the originals, never changed. Because this repository is public, an import publishes only each reel's summary and tool notes; full captions and save dates stay on the importing device in `reel-library/.local/`.

To add reels:

1. Run `python scripts/knowledge.py import-batch "reels-*.json" --name meta-batch`.
2. Add each new reel to an entry in `catalogue.json`, or hide it in `triage.json` with a true reason. Some tool names appear only in the video; [this note](decisions/2026-12-15-reel-names-read-from-video.md) shows how they were found.
3. Run `python scripts/knowledge.py build`, then `verify`. It lists what is left as `uncatalogued_reels`, and the tests fail until that list is empty.
