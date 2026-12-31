---
title: Goalies
status: planned
summary: Goals saved above expected, with an honest range around each number.
---

## Question it answers

How much is the goalie worth, and how much is luck?

## How the model site does it

No equivalent. This is where a hockey site can differ most.

## Our hockey version

- Goals saved above expected, per 60 minutes.
- Shrink small samples toward average and show the range.
- Connects to the goalie project your Sports-Analytics repo names as next.

## Data

- Shot-level xG (from the NHL's shot locations, or MoneyPuck with credit).
- NHL web feed (free, undocumented, already connected).

## Depends on

An xG source

## Steps

1. Rebuild goals above expected per goalie.
2. Measure how well one half-season predicts the next.
3. Set the shrinkage from that result.

## Done when

- Every goalie shows a range, not only a point.
- The page states how repeatable the number is.

## Decide first

- Part of the player pages, or its own page?
