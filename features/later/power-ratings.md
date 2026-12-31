---
title: Power ratings
status: planned
summary: How many goals better than an average team, adjusted for schedule.
---

## Question it answers

If two teams met on neutral ice, who should win and by how much?

## How the model site does it

One number per team: points per 100 possessions better than average, split into offense and defense, plus schedule strength.

## Our hockey version

- Unit: goals per game better than average. Hockey has no clean possession count.
- Version 1: regress goal difference on team, opponent and home ice, shrunk toward average.
- Version 2: use expected goals (xG) and 5-on-5 play instead of goals.
- Take out empty-net goals, or test whether doing so helps.

## Data

- NHL web feed (free, undocumented, already connected).
- Goals by game back to 2015-16, to match your Pythagorean notebook.
- MoneyPuck xG: its automated downloads need permission, per your Sports-Analytics README. Either ask, or build our own xG from the NHL's shot locations.

## Depends on

Nothing

## Steps

1. Download past game results.
2. Fit version 1.
3. Test it on past seasons: fit through game 41, predict the rest.
4. Add ratings to the Teams page and the rink.

## Done when

- It beats points percentage and plain goal difference at predicting later games.
- If it doesn't, the page says so.

## Decide first

- MoneyPuck permission, or our own xG model?
- How much should last season count in October?
