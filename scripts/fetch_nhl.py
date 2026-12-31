"""Save the NHL standings and the past week's games to data/.

Uses the NHL's own web feed. It is public but undocumented, so it can change
without notice. If a download fails, the last saved files are left alone.
"""
import json
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

API = "https://api-web.nhle.com/v1"
DATA = Path(__file__).resolve().parent.parent / "data"


def get(path):
    request = urllib.request.Request(f"{API}/{path}", headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def clean_team(row):
    return {
        "abbr": row["teamAbbrev"]["default"], "name": row["teamName"]["default"],
        "logo": row["teamLogo"], "conference": row["conferenceName"], "division": row["divisionName"],
        "gp": row["gamesPlayed"], "w": row["wins"], "l": row["losses"], "ot": row["otLosses"],
        "points": row["points"], "points_pct": row["pointPctg"],
        "gf": row["goalFor"], "ga": row["goalAgainst"],
        "last10": f'{row["l10Wins"]}-{row["l10Losses"]}-{row["l10OtLosses"]}',
    }


def clean_game(game):
    side = lambda s: {"abbr": game[s]["abbrev"], "name": game[s]["commonName"]["default"],
                      "score": game[s].get("score")}
    return {
        "id": game["id"], "start": game["startTimeUTC"], "state": game["gameState"],
        "schedule_state": game["gameScheduleState"],
        "ending": (game.get("gameOutcome") or {}).get("lastPeriodType"),
        "away": side("awayTeam"), "home": side("homeTeam"),
    }


def main():
    now = datetime.now(ZoneInfo("America/New_York"))
    raw = get("standings/now")["standings"]
    teams = [clean_team(row) for row in raw]

    # The seven days ending yesterday, so every game is finished
    start = (now - timedelta(days=7)).date()
    week = get(f"schedule/{start}")["gameWeek"]
    days = [{"date": day["date"], "games": [clean_game(g) for g in day["games"]]} for day in week]

    # Write only after every download worked
    DATA.mkdir(exist_ok=True)
    standings = {"through": raw[0]["date"], "season": raw[0]["seasonId"], "teams": teams}
    schedule = {"today": now.date().isoformat(), "fetched": now.isoformat(timespec="minutes"), "days": days}
    (DATA / "standings.json").write_text(json.dumps(standings, indent=1) + "\n", encoding="utf-8")
    (DATA / "schedule.json").write_text(json.dumps(schedule, indent=1) + "\n", encoding="utf-8")
    print(f'{len(teams)} teams through {standings["through"]}; {sum(len(d["games"]) for d in days)} games')


if __name__ == "__main__":
    main()
