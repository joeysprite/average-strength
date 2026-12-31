---
title: Playoff odds
status: planned
summary: The rest of the season played out thousands of times.
---

## Question it answers

Who gets in, and who wins the Cup?

## How the model site does it

Simulated seasons giving title odds.

## Our hockey version

- Simulate remaining games with Game forecasts, including overtime points.
- Apply the NHL's division and wild-card format and tiebreakers.

## Data

- NHL web feed (free, undocumented, already connected).

## Depends on

Game forecasts

## Steps

1. Code the seeding rules and check them against past seasons.
2. Simulate the rest of the season.
3. Show odds by round.

## Done when

- The rules reproduce the last five playoff fields exactly.
- Odds sum correctly in every round.

## Decide first

- How often to rerun?
