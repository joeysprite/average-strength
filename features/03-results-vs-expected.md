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
- **Gap:** points percentage (shootouts as ties) minus the expected share, minus the league average of that difference. Zero is typical for the league. Overtime losses earn a point, so without that last step most teams would look like outperformers.
- Same method as `NHL/pythagorean expectation.ipynb` in the Sports-Analytics repository. The site's numbers must match the notebook's.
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
3. Done: run on the real file through December 29, 2026. All 32 teams match the notebook in every view.
4. Done: card set to live.
5. Add the column to the Teams page.
6. Ask MoneyPuck for permission to automate the weekly download.

## Done when

- Every team matches the notebook to three decimals.
- The weekly update is one download and one command.
- The page credits MoneyPuck and shows the date of the data.

## Decided

- A toggle switches between all situations and 5-on-5 only. All situations shows first.
- Shootouts count as ties in the score. Official points are shown for reference only.
