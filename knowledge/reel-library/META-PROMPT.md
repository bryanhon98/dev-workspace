# Prompt for Meta: convert saved Instagram reels into `reel-batch-v1`

Give Meta your Instagram export of saved reels with the prompt below. Send the JSON file(s) it produces back to Claude or Codex, which run:

```sh
python scripts/knowledge.py import-batch "reels-YYYY-MM-DD*.json" --name meta-YYYY-MM --dry-run   # check first
python scripts/knowledge.py import-batch "reels-YYYY-MM-DD*.json" --name meta-YYYY-MM             # save
```

The importer rejects files that break the format, drops reels already in the library, removes sentences that only ask for comments, follows or saves, and saves the rest with hashes. Each tool's `job` field is what lets Tool Advisor find a tool by what it does.

````text
I am attaching my Instagram export of saved reels. Read every reel link in it and build a research file about the AI tools, skills, plugins, MCP servers and workflows the reels mention.

RULES
1. One record per reel. Do not merge reels. Do not skip any reel: if you cannot open one, still output a record with "access": "not_accessible".
2. Never cut text short. No "..." and no sentences that stop in the middle. If a field is long, keep it complete.
3. Never guess. If you did not see or hear something in the reel, leave it out. Mark how you got the information in "access".
4. Copy tool names, GitHub links and websites EXACTLY as they appear on screen or in the caption. Do not invent or "fix" links. If the reel shows no link, use an empty list.
5. Claims are the creator's claims, not facts. Record them as claims.
6. For every tool, write "job": one plain sentence saying what problem the tool solves for the user, in everyday words (for example "cuts how many tokens long tool outputs use", not "context optimization platform"). Base it only on what the reel shows or says.
7. Leave out comment bait. Never write in "summary", "notes", "job" or "claims" that the creator asks viewers to comment, follow, like, save or send a DM to get a link, guide or prompt. If the reel names no tool, read the on-screen text, GitHub pages and web addresses in the video before you give up, then write "The reel names no tool." in "notes".
8. Output ONLY valid JSON, as a downloadable file named reels-YYYY-MM-DD.json. If the output is too long for one reply, split it into numbered files (reels-YYYY-MM-DD-part-1.json, part-2, ...) and keep each record whole. Every part uses the same format. Never end a file in the middle of a record.

FORMAT
{
  "format": "reel-batch-v1",
  "generated_at": "YYYY-MM-DDTHH:MM+08:00",
  "source_file": "<name of the export file I gave you>",
  "total_reels_in_export": <number>,
  "records_in_this_file": <number>,
  "part": "1 of 1",
  "reels": [
    {
      "reel_id": "<the code in the URL, e.g. Dg6gSXgBDJb>",
      "url": "https://www.instagram.com/reel/<reel_id>/",
      "saved_at": "<date from the export, or null>",
      "collection": "<collection name from the export, or null>",
      "creator": "<@handle, or null>",
      "access": "watched | caption_only | not_accessible",
      "topic": "ai_tools | design | video | marketing | other_ai | off_topic",
      "summary": "<2-4 complete sentences: what the reel shows and says>",
      "caption": "<full caption text, or null>",
      "tools": [
        {
          "name": "<exact name as shown>",
          "kind": "skill | plugin | mcp | app | library | model | service | unknown",
          "job": "<one plain sentence: the problem it solves for the user>",
          "links_shown": ["<exact URL or repo shown on screen or in caption>"],
          "claims": ["<each claim the creator makes about this tool, one per item, complete sentences>"],
          "cost_mentioned": "<free / paid / price as stated, or null>"
        }
      ],
      "workflow_steps": ["<steps shown, in order, if the reel teaches a workflow; else empty list>"],
      "notes": "<anything uncertain, e.g. 'name hard to read at 0:12', or null>"
    }
  ]
}

Before you finish, check: the number of records equals the number of reel links in the export; every record has a reel_id; every tool has a job; no text field ends with "..." or mid-sentence.
````
