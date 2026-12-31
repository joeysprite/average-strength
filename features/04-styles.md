---
title: Team styles
status: planned
summary: How teams play, not how well: open or tight, physical or not, who shoots from distance.
---

## Question it answers

What kind of team is this?

## How the model site does it

Three groups of traits (offense, defense, personnel). A chart lets visitors choose any two traits. Beside it, teams are listed under plain labels such as fast or slow, and each trait has its extremes.

## Our hockey version

- Keep the idea of choosing two traits. Use our own layout and labels.
- A trait earns a place only if it repeats within a season and says little about how good the team is.
- Suggested first five, each between two plain labels:
  - **Open or tight:** shot attempts by both teams per game.
  - **Physical or not:** hits per game.
  - **Slap shots or not:** share of shots on goal that are slap shots.
  - **Blocks shots or lets them through:** share of opponents' attempts blocked.
  - **Many or few penalties:** penalties taken plus drawn per game. The two move together (.78), so they are one trait.
- Four ways to look at them:
  - **Map:** any two traits, all 32 teams.
  - **Movement:** play the season day by day, as in Part 4 of the Pythagorean notebook. Each team's last 20 games.
  - **Fingerprint:** all five traits for one team, then and now.
  - **Closest matches:** the teams with the most similar five traits.

## Data

- NHL team statistics by game. Free, and can update every Monday without a manual step.
- Later: shot locations from NHL play-by-play, for close or distant shots and shots off the rush.

## Evidence so far

All 32 teams, 2023-24 to 2025-26, compared with that season's league average. 1 is a perfect match and 0 is none.

| Trait | Odd vs. even games | Home vs. road | Next season | Link to points |
|---|---|---|---|---|
| Hits | .90 | .68 | .59 | -.06 |
| Slap shot share | .78 | .64 | .66 | -.03 |
| Attempts, both teams | .77 | .53 | .51 | .00 |
| Opponents' attempts blocked | .72 | .66 | .63 | .11 |
| Penalties taken | .66 | .64 | .60 | -.10 |
| Penalties drawn | .63 | .46 | .56 | .14 |

Left out:

- **Own attempts** (.50 link to points) and **attempts allowed** (-.55): they measure strength more than style.
- **Snap shot share:** .85 for odd vs. even games but -.18 for home vs. road, so it seems to reflect how each arena records shots.
- **Giveaways** (.16 home vs. road) and **takeaways** (.31): the same problem.

**Do teams fall into types?** No sign of it. Sorting teams into two to five groups worked no better than on random data, so the page shouldn't label teams as types.

**Do styles change during a season?** Compared the change from games 1-41 to 42-82 with the same games in random order. 1.00 means no more change than chance.

| Trait | Change vs. chance | More than chance? |
|---|---|---|
| Hits | 1.66 | Yes |
| Attempts, both teams | 1.25 | Yes |
| Slap shot share | 1.19 | Yes |
| Penalties taken | 1.12 | Unclear |
| Opponents' attempts blocked | 1.11 | Unclear |
| Penalties drawn | 1.01 | No |

## Depends on

Nothing.

## Steps

1. Download this season's team statistics each week.
2. Calculate the traits and compare each team with the league.
3. Build the map, movement, fingerprint and closest matches. A prototype exists.
4. Add a Styles section to Methods.
5. Later: shot locations, and past seasons.

## Done when

- Every trait shown has a repeatability number on the Methods page.
- The page claims nothing about who wins because of style.

## Decide first

- Are these the right five, or is something missing?
- Which of the four views matter most?
- This season only, or past seasons too?
