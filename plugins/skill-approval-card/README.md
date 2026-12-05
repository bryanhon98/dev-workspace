# skill-approval-card

A Claude Code mod for the dev-workspace skill install flow.

When `install_reviewed` is called, the mod shows the SkillSpector review as a
card in the band above the prompt, on top of other band mods such as the
context bar: a rounded box with "◆ skill install", a colored verdict pill
(GO / YOUR CALL / DON'T INSTALL), one entry per skill (risk, flagged count,
what it means) and a recommendation. Claude's own question dialog keeps one
short line and asks "Install {skills}?" with **Allow all** / **Deny** / Other.
The card disappears when the dialog is answered or closed.

- The table is built only from the real `review_skill` result, never from text
  the model writes.
- Only the exact answer **Allow all** allows the install. Deny, Other text, or
  closing the dialog refuses it.
- One review allows one install. A changed summary or a missing review is
  refused without asking.
- **Allow all** installs every listed skill together, or none if anything fails.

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
