---
title: Results vs. expected
status: live
page: index.html
summary: Which teams have more points than their expected goals say they should, updated weekly.
---

This is the site's top metric and its home page.

## Question it answers

Which teams are outperforming, or underperforming, their expected goals (xG)?

## How the model site does it

No equivalent. It leads with a power rating.

## Our hockey version

- **Expected share:** xG for² / (xG for² + xG against²).
- **Expected points percentage:** a regression line fit to this season's 32 teams, points percentage (shootouts as ties) against expected share. Each view has its own slope, refit weekly.
- **Gap:** points percentage minus expected points percentage. Zero is the league average.
- The last 20 and last 10 games use the season's slope. Until every team has played 20 games, the slope is 1.
- The line follows Joe's December 2022 article, which used win percentage (Joe, January 1, 2027). The notebook in Sports-Analytics keeps the slope at 1, so its gaps differ slightly from the site's.
- **Luck band:** shaded area around the red line where luck alone would leave a typical team 95% of the time. One for results and one for goaltending, wider over fewer games. Over 282 past team seasons, teams outside it at game 41 stayed on the same side afterward 81% (results, 16 teams) and 78% (goaltending, 27 teams) of the time, against 60% and 51% inside it.
- Views: season to date, last 20 games, last 10 games, and movement since last week.
- Say plainly what a gap can mean: goaltending, finishing, close-game results or luck. The notebook's notes list these.

## Data

- MoneyPuck game-level file for all teams. Free for non-commercial use with credit. Automated downloads need permission, so it is downloaded by hand once a week.
- Save it as `data/raw/all_teams.csv`. That folder must never be uploaded.
- Only team totals go in the repository.
- Shootout winners, from the NHL.

## Depends on

Nothing.

## Steps

1. Done: `scripts/results_vs_expected.py`, checked against the notebook's code on invented games.
2. Done: the home page, with the toggle, three windows, rink and table. Numbers appear once real data is added.
3. Done: run on the real file through December 29, 2026. All 32 teams matched the notebook in every view, before the change to a fitted slope.
4. Done: card set to live.
5. Add the column to the Teams page.
6. Ask MoneyPuck for permission to automate the weekly download.

## Done when

- Points, xG and expected share match the notebook.
- The weekly update is one download and one command.
- The page credits MoneyPuck and shows the date of the data.

## Decided

- A toggle switches between all situations and 5-on-5 only. All situations shows first.
- Shootouts count as ties in the score. Official points are shown for reference only.
