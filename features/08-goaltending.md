---
title: Goaltending vs. chances
status: live
page: index.html
summary: How many goals each team's goalies save compared with the quality of chances they face.
---

## Question it answers

How much of a team's gap comes from its goalies?

## Our hockey version

- **Goals saved per game:** expected goals against minus goals against, scaled so the league average is zero.
- Use 5-on-5, power play and penalty kill. Leave out MoneyPuck's "other" group, which holds empty-net time.
- **Split the gap into three parts that add up to it:** goaltending, finishing, and everything else (close games, overtime, timing). Goaltending and finishing swap goals for xG in the formula, one side at a time, averaged over both orders.

**Decided by Joe (January 1, 2027):** it's a separate switch on the home page, because it explains the difference between results and performance.

## Evidence so far

282 team seasons, nine full seasons from 2015-16 to 2025-26.

| Part | Share of the differences in gap | Odd vs. even games | Next season |
|---|---|---|---|
| Goaltending | 38% | .23 | .15 |
| Finishing | 35% | .22 | .25 |
| Everything else | 27% | .02 | .03 |

- "Everything else" barely repeats in all situations. At 5-on-5 it includes special teams, and carries into the next season about as much as goaltending (.13 each).
- Goaltending and finishing repeat only weakly, so most of a hot or cold run fades.
- Goaltending and finishing leave out empty-net play.

## Related work

- HockeyStats.com team cards rank finishing and goaltending against xG.
- EdgeHalla ranks teams by goals saved above expected.
- What this adds: how much of the standings gap each part explains, and how well each holds up.

## Done when

- The three parts add up to the gap for every team.
- The page says how well each part repeats.
