"""Save the NHL standings to data/.

Uses the NHL's own web feed. It is public but undocumented, so it can change
without notice. If a download fails, the last saved file is left alone.
"""
import json
import urllib.request
from datetime import datetime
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


def main():
    now = datetime.now(ZoneInfo("America/New_York"))
    raw = get("standings/now")["standings"]
    teams = [clean_team(row) for row in raw]

    DATA.mkdir(exist_ok=True)
    standings = {"through": raw[0]["date"], "season": raw[0]["seasonId"],
                 "fetched": now.isoformat(timespec="minutes"), "teams": teams}
    (DATA / "standings.json").write_text(json.dumps(standings, indent=1) + "\n", encoding="utf-8")
    print(f'{len(teams)} teams through {standings["through"]}')


if __name__ == "__main__":
    main()
