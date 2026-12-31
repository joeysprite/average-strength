---
title: Game forecasts
status: planned
summary: A win chance and projected score for every upcoming game.
---

## Question it answers

Who is likely to win tonight, and how sure are we?

## How the model site does it

Projected score, spread and win chance, with the edge broken into strength, site and rest, injuries and matchup.

## Our hockey version

- Break the edge into team strength, home ice and rest, and starting goalie.
- Show overtime chance: a loss there still earns a point.
- Hockey is close to a coin flip most nights, so expect modest win chances.

## Data

- NHL web feed (free, undocumented, already connected).
- Starting goalies: usually confirmed the same day. No source chosen.

## Depends on

Power ratings. Goalies improves it.

## Steps

1. Turn the rating gap into goals for each side.
2. Turn those into regulation, overtime and win chances.
3. Save every forecast before the game starts.

## Done when

- Forecasts are well calibrated on past seasons: 60% favorites win about 60%.
- They beat always picking the home team.

## Decide first

- Publish before the starting goalie is known, then update?
