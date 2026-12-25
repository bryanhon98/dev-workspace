# Project history and filtering benchmark

**The revised workflow used 3,225 fewer tokens on the three turns after compaction (4.95%). Both workflows returned all 54 answers correctly.** The archive helped most when the conversation was unavailable. It recovered all 60 saved decisions by ID. The previous checkpoint helper recovered only the latest decision.

## What changed in each task

| Task | Previous answer turn | Revised answer turn | Change | Correct in each run |
|---|---:|---:|---:|---:|
| Inspect Git changes | 22,848 | 20,664 | −2,184 | 18/18 |
| Diagnose a test log | 20,550 | 20,724 | +174 | 18/18 |
| Look up route targets | 21,799 | 20,584 | −1,215 | 18/18 |
| Total | 65,197 | 61,972 | −3,225 | 54/54 |

These are reported input plus output tokens for the answer turns. Input fell from 64,970 to 61,745, including 59,928 cached tokens in each group. Output was 227 tokens per group. The savings apply to this sample. The number of tokens billed or counted against an allowance may differ.

- **Git.** The previous command showed a zero-context diff for the source directory. The revision scoped the diff to five known files and selected changed policy lines. Only narrow a diff this way when the files and question are known.
- **Test log.** The previous ripgrep pattern already isolated the relevant failure lines and counts. The general log filter included more diagnostic lines. Keep exact searches for familiar formats. Use the general filter for mixed logs and verify any missing evidence.
- **Routes.** Both looked up the same five IDs. Returning just the ID and target removed unrelated fields. The model token difference exceeded the field savings, so other session variation contributed.

## How much text reached the model

| Local token estimates | Previous | Revised |
|---|---:|---:|
| Git evidence | 2,161 | 125 |
| Test evidence | 81 | 191 |
| Route evidence | 200 | 34 |
| Filtered evidence only | 2,442 | 350 |
| Evidence, labels, checkpoint and any history excerpt | 2,598 | 693 |

The complete supplied evidence shrank by **73.3%**, including 163 tokens of history excerpts across the revised runs. These local estimates use the o200k_base encoding and exclude questions and system instructions. They overlap the measured totals. Adding them to the totals would count the same text twice.

## What survived compaction

Each pair received the same synthetic journal, with 48 distractor entries, a past incident, three control facts and a current checkpoint. After a short acknowledgement, the test requested manual compaction using the [Codex app server](https://developers.openai.com/codex/app-server/). All six sessions confirmed completion with a contextCompaction item. The next turn supplied the latest checkpoint and task evidence. The revised runs also retrieved one excerpt by issue ID from a previous checkpoint or an explicit history record.

| Exact matches after compaction | Previous | Revised |
|---|---:|---:|
| Past incident, including decision, rejected option, cause and fix | 18/18 | 18/18 |
| Controls omitted from both handoffs | 9/9 | 9/9 |
| Current revision, constraint, open issue and next check | 12/12 | 12/12 |
| Task evidence | 15/15 | 15/15 |

The previous workflow already answered every question. This test found no improvement in answer accuracy and cannot establish retention in a long conversation. The revised handoff independently supplied all 18 historical facts from disk. The previous handoff supplied none of them from disk.

## Recovery with no conversation

A separate local test wrote 60 consecutive five-line checkpoints, each containing one unique decision. It reloaded the helper three times and searched by exact ID. A match required the entire original decision line. Only the active checkpoint and each version's own history were available.

| Result on every pass | Previous | Revised |
|---|---:|---:|
| Decisions recovered | 1/60 | 60/60 |
| Previous checkpoints on disk | 0 | 59 |
| Active note tokens, excluding digest | 45 | 45 |

This measures recovery of saved text after replacement. It excludes model memory, project files, paraphrases and any separate manual decision log. Writing all checkpoints took 0.84 seconds before and 1.58 seconds after. Revised median lookups took 46–54 ms per pass. Local search time and storage grow with history.

## Limits

The three pairs used one run per setup per task, with the same model (gpt-6.3-astra) and existing global instructions. A test harness saved and retrieved synthetic notes and supplied evidence. The experiment did not measure autonomous decisions about what to save, extra tool turns or the effect of changing the global instructions. Manual compaction used a short journal. The [automatic compaction threshold](https://developers.openai.com/codex/config-reference/) was unchanged and was never reached.

Across both model turns, totals were 122,711 and 118,267 tokens. The identical initial prompts had different reported totals (57,514 and 56,295). Generated summaries can also vary. The app server reported no separate increase in cumulative usage at compaction, so compaction cost cannot be isolated. The post-compaction comparison is the most relevant observation here. It cannot predict a monthly saving.

See the [project history guide](../PROJECT-HISTORY.md) for normal use, privacy limits and recovery.
