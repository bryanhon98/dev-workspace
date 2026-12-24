# flight-finder blind check

Why: the 2026-12-12 council found "best flight finder" unproven. All benchmarks so far compared the skill's engines with each other. None compared the skill with a person searching by hand or with the airline's checkout price. This check does that, with the rules fixed before any data is collected.

## Rules (fixed on 2026-12-12, before any data)

- **Routes:** 10 real routes you might actually fly. Vary them: at least 3 not from Kuala Lumpur, at least 3 one-way, at least 3 return, at least 2 with 2 or more passengers, at least 2 long-haul, dates 3 to 10 weeks away.
- **Blind order:** for each route, you search by hand first, about 10 minutes, Google Flights plus the airline's own site (and Skyscanner if you like). Write down your lowest price and its airline before you see the skill's answer. Then run the skill on the same trip, within 30 minutes.
- **Checkout price:** for the cheapest fare each side found, open the airline's own booking page and read the price at the payment step (stop before paying). Record it with the bags that the trip needs, for both sides. (Changed on 2026-12-24, before any data. The first version said no bag, because the old skill could not read bags.) If the airline site cannot be reached, mark the route "not verified" and leave it out of the scoring.
- **Cabin:** check Economy on every route. On at least 3 routes, check Business as well and score it as its own row. (Added on 2026-12-24, before any data.)
- **Same time:** do the manual search, the skill run and both checkout reads within one hour, so price movement does not look like an error.

## Pass rule (both parts must hold)

1. **Accuracy:** on at least 8 of the 10 verified routes, the skill's final price (after its airline check) is within 3% of the checkout price.
2. **Beats or ties manual:** on at least 8 of the 10 verified routes, the skill's final checkout price is no more than 2% above your manual checkout price.

## Kill rule

If the skill misses checkout by more than 3% on 3 or more routes, or your manual search is more than 5% cheaper on 3 or more routes, the claim "best" is dead. Fix accuracy before adding any feature.

## What the result allows us to say

- Both parts pass: "within 3% of checkout and as cheap as a 10-minute manual search, on 10 mixed routes, tested on {date}". Still not "by far".
- Only the accuracy part passes: "reliable, but not cheaper than searching by hand". The skill's value is then effort saved, and we measure minutes and tokens.
- Neither passes: fix first.

Ten routes is a small sample. A pass shows the skill is not obviously wrong; it does not prove 90%. Make no decision to cut any engine until it has been compared on 50 or more searches (the record sheet can grow; no automatic logging is needed).

## Record sheet (copy one row per route)

| # | Route and dates | Passengers | Your manual lowest (RM) and airline | Skill final price (RM) and airline | Checkout, manual pick (RM) | Checkout, skill pick (RM) | Skill vs checkout (%) | Skill vs manual (%) | Notes (blocked sources, self-transfer, minutes, tokens) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | | | | | | | | | |
