---
title: Scoring moves
status: planned
summary: How much each trade or signing adds to, or takes from, a team.
---

## Question it answers

Did this move make the team better?

## Scope

Trades and signings only. Call-ups are out of scope (Joe, January 1, 2027).

## Two different questions

- **On paper:** the value coming in minus the value going out, adjusted for minutes. Needs a number for every player.
- **In practice:** how the team did afterward compared with how it would have done without the move.

## Methods worth learning here

- **Machine learning:** ridge regression on shifts separates a player's effect from his teammates'.
- **Causal inference:** compare with similar teams that made no move (difference-in-differences or synthetic control). Teams often trade when things are going badly, so some improvement would have come anyway.

## Main risk

One player changes a team's results by less than normal luck does. Show a range, and expect many moves to be too close to call.

## Related work (found, not yet read in full)

- "Do we have a deal? Evaluating trades in the NHL" (Iyer, 2022)
- Trade Lab, hockeydatamodels.com
- Ocelot Analytics, offseason ledger

## Depends on

Player values, which are on hold in the Players card.

## Decide first

- Which comes first: value on paper, or what happened in practice?
