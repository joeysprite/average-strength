---
title: Goaltending
status: live
page: index.html
summary: Goals saved above expected for each team, next to its results.
---

## Question it answers

This team is beating expectations. Is its goaltending driving that, and is it improving?

## Decided by Joe (January 1, 2027)

- One switch on the home page: Team or Goaltending.
- Team is results vs. expected. Goaltending is goals saved above expected, and nothing else.
- Splitting the gap into parts was tried and removed. See `later/gap-walk.md`.

## How it works

- xG against minus goals against, at 5-on-5, on the power play and on the penalty kill.
- Empty-net goals are left out. So is 3-on-3 and 4-on-4, which MoneyPuck groups with them.
- Shown per game on the rink. The table adds the total and the season, last 20 and last 10 side by side.

## Evidence

Nine full seasons from 2015-16 to 2025-26.

- Goals saved per game has a correlation of .63 with the gap.
- First half to second half: .21. Save percentage predicts second-half goals saved about as well (.19).

## Related work

- HockeyStats.com team cards rank teams by goals saved above expected.
