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
