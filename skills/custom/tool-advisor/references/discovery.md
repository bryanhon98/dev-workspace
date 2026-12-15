# Discovery and combination contract

The full search rules live in one place: **Search steps** in `knowledge/ADVISOR.md` of the configured research checkout. Read them there and follow them. This file holds the short version, for when the checkout cannot be read, and the checks to pass before you show a proposal.

## Search, short version

1. Read every part of `python scripts/knowledge.py tools` and `reels`. Pick by meaning for each job. Confirm with `check-read` and the code at the end of each part.
2. Run `python scripts/knowledge.py installed` and look at the session's own skills, tools and connectors.
3. For each job, write three or four keyword queries of two to five words. Do not use full sentences or private details.
4. Run `python scripts/knowledge.py search` with those queries for saved records and earlier decisions.
5. Run `python scripts/knowledge.py external` with the same queries for skills.sh and GitHub. Then run one or two web searches for official products, hosted services, built-in features and vendor instructions. Do this even when a local match looks good.
6. Open the official instructions of the finalists only, about three per job when that many exist. Check operating system, host, cost, login and last update.

If the checkout cannot be read, say so, search skills.sh, GitHub and the web directly with the same kind of keywords, and label the result provisional: the saved library was not searched. Load the installed `find-skills` skill for its registry guidance. Its install commands and star-count preferences do not override the user's install rules or task fit.

## Proposal checkpoint

Do not present a settled recommendation until all of these are true:

1. `check-read` reports complete, or the missing part is named.
2. Each job has a search log row: cards picked, queries, result counts, finalists opened, and the choice or the gap.
3. Each job has an owner with the reason it won and why the strongest alternative lost. A list of names is not a comparison.
4. Every fact that could rule a choice out was read at the official source, or is marked `unverified`.
5. The saved proposal matches the one you show. If saving failed, say so. Do not reuse an old digest.

If something is missing, keep researching or label the recommendation provisional and name the gap. Do not ask the user to repeat requirements or to authorize research they already requested. The ledger checks structure, not research quality.

## Proposal contents

Show the brief, the role table, the ordered tasks, the gaps and, when a ledger is used, its digest. For each choice give the source and revision, the state (`ready`, `needs-install` or `unverified`), setup effort, logins, costs, overlap with what is installed, and the independent check. Source presence alone is not `ready`.

Prefer working installed capabilities and a small combination whose parts do different jobs. Name one coordinator and one owner for each decision. Replacing or removing a tool needs its own explicit choice and a way back.

Ask the user to accept or revise that concrete proposal, then wait. Confirmation does not authorize undisclosed charges, destructive changes, logins or publishing. Reuse an earlier approval only for the same scope and combination. Never create an approval from a worker report.
