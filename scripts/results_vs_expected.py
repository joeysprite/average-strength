"""Score every NHL team against its xG Pythagorean expectation.

    python scripts/results_vs_expected.py path/to/all_teams.csv

The expected share is the one in NHL/pythagorean expectation.ipynb (Sports-Analytics repo). The line
follows Joe's December 2022 article.

expected share = xG for^2 / (xG for^2 + xG against^2)
expected points percentage = intercept + slope x expected share, a line fit to this season's teams
gap = points percentage - expected points percentage

The scored points percentage counts a shootout as a tie (1 point each). Official
points are saved for reference and don't affect the gap.

It also works out goals saved above expected: xG against minus goals against, with empty-net
play left out.

The input is MoneyPuck's game-level file for all teams (https://moneypuck.com/data.htm).
Download it by hand: automated downloads need MoneyPuck's permission. Only team
totals are saved to data/, never the file itself.
"""
import csv
import json
import math
import sys
import time
import urllib.request
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path
from statistics import linear_regression

DATA = Path(__file__).resolve().parent.parent / "data"
CODES = {"L.A": "LAK", "N.J": "NJD", "S.J": "SJS", "T.B": "TBL"}
SITUATIONS = {"all": "all", "5on5": "5v5"}  # MoneyPuck's name: ours
MIN_GAMES = 20  # games every team needs before the slope is fitted
MANNED = ("5on5", "5on4", "4on5")  # leaves out "other", where empty-net play falls
WINDOWS = {"season": None, "last20": 20, "last10": 10}


def goal_spread(xg, shots):
    """Variance in goals when each of these shots is a coin flip weighted by its average xG: n x p x (1 - p)."""
    return xg * (1 - xg / shots) if shots else 0


def points_spread(xgf, xga):
    """Variance in one game's points if goals followed each side's xG and nothing else.

    Goals follow a Poisson distribution. Tied games go to overtime: a third end in a shootout
    (one point each, as in the score) and the rest are split evenly.
    """
    ours, theirs = ([math.exp(-x) * x ** n / math.factorial(n) for n in range(20)] for x in (xgf, xga))
    tie = sum(a * b for a, b in zip(ours, theirs))
    win = sum(a * sum(theirs[:n]) for n, a in enumerate(ours)) + tie / 3
    one = tie * 2 / 3  # a shootout or an overtime loss
    return 4 * win + one - (2 * win + one) ** 2


def luck_bands(teams, view, last=None):
    """How far a typical team would land from zero by luck alone, 95% of the time. One band for gaps, one for goals saved."""
    picked = [games[-last:] if last else games for games in teams.values() if games]
    gap = sum(sum(points_spread(*g["all"]) for g in games) / (2 * len(games)) ** 2 for games in picked) / len(picked)
    saved = sum(sum(g["manned"][view][2] for g in games) / len(games) ** 2 for games in picked) / len(picked)
    return {"gap": round(1.96 * math.sqrt(gap), 5), "saved": round(1.96 * math.sqrt(saved), 5)}


def read_games(path):
    """This season's regular-season games, by team, oldest first."""
    rows, season = {}, 0
    with open(path, newline="", encoding="utf-8-sig") as file:
        for row in csv.DictReader(file):
            if row["situation"] not in SITUATIONS and row["situation"] not in MANNED:
                continue
            year = int(row["season"])
            if year > season:
                rows, season = {}, year
            if year < season or int(row["playoffGame"]):
                continue
            team, game_id = CODES.get(row["team"], row["team"]), int(row["gameId"])
            game = rows.setdefault((team, game_id), {"id": game_id})
            if row["situation"] in MANNED:
                numbers = [float(row[c]) for c in ("goalsAgainst", "xGoalsAgainst")]
                numbers.append(sum(goal_spread(float(row[f"{d}DangerxGoalsAgainst"]), float(row[f"{d}DangerShotsAgainst"]))
                                   for d in ("low", "medium", "high")))
                for view in ("all", "5v5") if row["situation"] == "5on5" else ("all",):
                    manned = game.setdefault("manned", {"all": [0, 0, 0], "5v5": [0, 0, 0]})
                    manned[view] = [a + b for a, b in zip(manned[view], numbers)]
            if row["situation"] not in SITUATIONS:
                continue
            view = SITUATIONS[row["situation"]]
            game[view] = (float(row["xGoalsFor"]), float(row["xGoalsAgainst"]))
            if view == "all":
                day = row["gameDate"]
                game["date"] = date(int(day[:4]), int(day[4:6]), int(day[6:8]))
                game["goals"] = (float(row["goalsFor"]), float(row["goalsAgainst"]))
                game["seconds"] = float(row["iceTime"])
    teams = defaultdict(list)
    for (team, _), game in rows.items():
        if len({"all", "5v5"} & game.keys()) < 2:
            raise SystemExit(f"{team} game {game['id']} is missing a situation")
        if game["seconds"] >= 3590:  # skip games with missing periods
            teams[team].append(game)
    for games in teams.values():
        games.sort(key=lambda g: (g["date"], g["id"]))
    return season, dict(teams)


def is_shootout(game):
    return game["goals"][0] == game["goals"][1]


def shootout_winners(teams):
    """Winners by game, looked up from the NHL once and then saved."""
    path = DATA / "shootout_winners.json"
    winners = json.loads(path.read_text()) if path.exists() else {}
    needed = {g["id"]: g["date"] for games in teams.values() for g in games if is_shootout(g)}
    for game_id, day in sorted(needed.items()):
        if str(game_id) in winners:
            continue
        request = urllib.request.Request(f"https://api-web.nhle.com/v1/schedule/{day}", headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(request, timeout=30) as response:
            week = json.load(response)["gameWeek"]
        for game in (g for d in week for g in d["games"] if g["id"] in needed):
            if (game.get("gameOutcome") or {}).get("lastPeriodType") == "SO":
                home, away = game["homeTeam"], game["awayTeam"]
                winners[str(game["id"])] = (home if home["score"] > away["score"] else away)["abbrev"]
        if str(game_id) not in winners:
            raise SystemExit(f"The NHL schedule doesn't list game {game_id} as a shootout")
        time.sleep(0.3)
    path.write_text(json.dumps(winners, indent=1, sort_keys=True) + "\n")
    return winners


def points(game, team, winners):
    """(shootouts as ties, official)"""
    if is_shootout(game):
        return 1, 2 if winners[str(game["id"])] == team else 1
    if game["goals"][0] > game["goals"][1]:
        return 2, 2
    late = 1 if game["seconds"] > 3600 else 0  # an overtime loss earns a point
    return late, late


def record(games, team, winners):
    """Official wins, losses, and overtime or shootout losses."""
    wins = sum(points(g, team, winners)[1] == 2 for g in games)
    late = sum(points(g, team, winners)[1] == 1 for g in games)
    return f"{wins}-{len(games) - wins - late}-{late}"


def fit_slope(table):
    """Slope of this season's line: points percentage against expected share, one point per team.

    Until every team has played MIN_GAMES, the slope stays at 1, because a line through
    so few games mostly follows luck.
    """
    if min(row["gp"] for row in table.values()) < MIN_GAMES:
        return 1.0
    shares = [row["share"] for row in table.values()]
    if max(shares) == min(shares):
        return 1.0
    return linear_regression(shares, [row["pct"] for row in table.values()]).slope


def score(teams, view, winners, last=None, slope=None):
    """Every team's numbers. With no slope given, fit one. The line always passes through the league average."""
    table = {}
    for team, games in teams.items():
        games = games[-last:] if last else games
        if not games:
            continue
        n = len(games)
        xgf, xga = (sum(g[view][side] for g in games) for side in (0, 1))
        earned = [points(g, team, winners) for g in games]
        table[team] = {
            "gp": n, "xgf": xgf / n, "xga": xga / n, "share": xgf ** 2 / (xgf ** 2 + xga ** 2) if xgf or xga else 0.5,
            "pct": sum(p[0] for p in earned) / (2 * n), "official": sum(p[1] for p in earned) / (2 * n),
            "record": record(games, team, winners),
        }
        allowed, faced = (sum(g["manned"][view][i] for g in games) for i in (0, 1))
        table[team] |= {"faced": faced / len(games), "allowed": allowed / len(games), "saved": (faced - allowed) / len(games)}
    slope = fit_slope(table) if slope is None else slope
    intercept = sum(row["pct"] - slope * row["share"] for row in table.values()) / len(table)
    for row in table.values():
        row["expected"] = intercept + slope * row["share"]
        row["gap"] = row["pct"] - row["expected"]
    return table


def build(teams, winners):
    through = max(g["date"] for games in teams.values() for g in games)
    week_ago = through - timedelta(days=7)
    before = {team: [g for g in games if g["date"] <= week_ago] for team, games in teams.items()}
    views, lines, bands = {}, {}, {}
    for view in SITUATIONS.values():
        slope = fit_slope(score(teams, view, winners))  # the last 20 and last 10 games use the season's slope too
        views[view] = {name: score(teams, view, winners, last, slope) for name, last in WINDOWS.items()}
        bands[view] = {name: luck_bands(teams, view, last) for name, last in WINDOWS.items()}
        row = next(iter(views[view]["season"].values()))
        lines[view] = {"slope": round(slope, 5), "intercept": round(row["expected"] - slope * row["share"], 5),
                       "fitted": min(r["gp"] for r in views[view]["season"].values()) >= MIN_GAMES}
        if any(before.values()):
            then = score(before, view, winners)
            for team, row in views[view]["season"].items():
                row["change"] = row["gap"] - then[team]["gap"] if team in then else None
    return through, views, lines, bands


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    season, teams = read_games(sys.argv[1])
    if len(teams) != 32:
        raise SystemExit(f"Expected 32 teams in {season}, found {len(teams)}: {', '.join(sorted(teams))}")
    through, views, lines, bands = build(teams, shootout_winners(teams))
    rounded = {v: {w: {t: {k: round(x, 5) if isinstance(x, float) else x for k, x in row.items()} for t, row in sorted(table.items())}
                   for w, table in windows.items()} for v, windows in views.items()}
    out = {"season": season, "through": through.isoformat(), "lines": lines, "bands": bands, "views": rounded}
    (DATA / "results_vs_expected.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    top = max(rounded["all"]["season"].items(), key=lambda item: item[1]["gap"])
    print(f"{season}-{(season + 1) % 100:02d} through {through}. Furthest above expected: {top[0]} {top[1]['gap']:+.3f}")


if __name__ == "__main__":
    main()
