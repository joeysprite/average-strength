---
title: Players
status: planned
summary: Skater value at 5-on-5 and on special teams.
---

## Question it answers

Which skaters help their team most?

## How the model site does it

A filterable table of impact, value, offense, defense and box-score stats.

## Our hockey version

- Start with rates per 60 minutes and individual xG.
- Then a regularized plus-minus model, which needs shift data.
- Filter by position, team and minutes.

- **Assist web:** pick a player, a line or a defense pairing and get a still picture. Joe's reference is a basketball "career assist web" from @michsthoops (https://x.com/michsthoops/status/2135460058955997530): the player in the middle, a line to each teammate he sets up, a count on each teammate, former teammates faded, and a top-five list below. Use the idea, with our own design.
- Hockey gives up to two assists on a goal, so keep first and second assists apart.
- Show both directions: who he sets up, and who sets him up.
- For a line or pairing: connections among its members, plus where the rest of their goals come from.
- A web for every player, with filters: power play, penalty kill, 5-on-5, overtime, playoffs (Joe, January 1, 2027).
- The NHL feed has what the filters need: scorer and assists, players on the ice for each side, period, and whether it's a playoff game. One game checked so far.
- Related work: still needed. Two earlier finds had links that don't open, so don't cite them.

## Data

- NHL play-by-play and shift data.
- NHL web feed (free, undocumented, already connected).

## Depends on

Card 03. Next after it, on hold until then. The impact model also needs shift data.

## Steps

1. Rates table with a minutes cutoff.
2. Collect shifts.
3. Fit the impact model.

## Done when

- Impact holds up from one season to the next better than plus-minus does.

## Decide first

- Is the impact model worth it before the rates table has been live for a while?
