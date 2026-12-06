# skill-approval-card

A Claude Code mod for the dev-workspace skill install flow.

When `install_reviewed` is called, the mod shows the SkillSpector review as a
card in the band above the prompt, on top of other band mods such as the
context bar: a rounded box with "◆ skill install", a colored verdict pill
(GO / YOUR CALL / DON'T INSTALL), one entry per skill (risk, flagged count,
what the skill does, what each finding means) and a recommendation. The card only shows the review: the
decision is Claude's own permission prompt (**Allow once** / **Deny**), which
`install_reviewed` always requires. So Allow and Deny are both one prompt.
The card disappears when the install has run, when another tool is checked,
or when you type your next message.

- The table is built only from the real `review_skill` result, never from text
  the model writes.
- The mod never allows an install by itself: it passes Claude's "ask" on, and
  turns an "allow" into an "ask".
- One review leads to one install prompt. A changed summary or a missing review
  is refused before any prompt.
- Claude's note ("Claude's take") is cut at a whole word after 160 characters.
- "What it does" (0.4.0+): Claude's plain-English summary, sent through
  `explain_review` (`summaries`) and labeled as Claude's. Claude keeps it to
  300 characters; the card cuts at a whole word only past 400. Without a
  summary from Claude, the card shows the skill's own `SKILL.md` description
  instead, as "What it does (from its SKILL.md)", which the review server
  reads from the reviewed files.

The mod only presents the decision. Blocking direct installs (package managers,
writes into skill/plugin folders) stays in `scripts/skill_security_hook.py`.

## Install

At the prompt of a Claude Code terminal session:

```
/plugin install skill-approval-card --marketplace bryanhon98/dev-workspace
```

Answer `y` to add the marketplace, then choose user scope.

## Test

```
claude plugin test plugins/skill-approval-card
```
