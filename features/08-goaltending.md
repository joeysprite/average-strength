---
title: Goaltending vs. chances
status: next
summary: How many goals each team's goalies save compared with the quality of chances they face.
---

## Question it answers

How much of a team's gap comes from its goalies?

## Our hockey version

- **Goals saved per game:** expected goals against minus goals against, scaled so the league average is zero.
- Use 5-on-5, power play and penalty kill. Leave out MoneyPuck's "other" group, which holds empty-net time.
- **Split the gap into three parts that add up to it:** goaltending, finishing, and everything else (close games, overtime, timing). Goaltending and finishing swap goals for xG in the formula, one side at a time, averaged over both orders.

## Evidence so far

282 team seasons, nine full seasons from 2015-16 to 2025-26.

| Part | Share of the differences in gap | Odd vs. even games | Next season |
|---|---|---|---|
| Goaltending | 42% | .25 | .16 |
| Finishing | 40% | .26 | .22 |
| Everything else | 17% | -.03 | -.02 |

- "Everything else" doesn't repeat at all, which is what luck looks like.
- Goaltending and finishing repeat only weakly, so most of a hot or cold run fades.
- This season through December 29: 37%, 25% and 38%.
- The split's goaltending part includes empty-net goals against. The goals-saved number doesn't. Fix before publishing.

## Related work

- HockeyStats.com team cards rank finishing and goaltending against xG.
- EdgeHalla ranks teams by goals saved above expected.
- What this adds: how much of the standings gap each part explains, and how well each holds up.

## Done when

- The three parts add up to the gap for every team.
- The page says how well each part repeats.
