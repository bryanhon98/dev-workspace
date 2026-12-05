# skill-approval-card

A Claude Code mod for the dev-workspace skill install flow.

When `install_reviewed` is called, the mod shows the SkillSpector review as a
plain-language table (Skill, Risk, Flagged, What it means) with a
recommendation. Below it, Claude's own question dialog asks
"Install {skills}?" with **Allow all** / **Deny** / Other.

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
