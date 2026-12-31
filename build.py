"""Build the site into _site/. Needs Python 3.11 or later and nothing else.

    python scripts/fetch_nhl.py   # refresh the data (optional)
    python build.py
    python -m http.server -d _site
"""
import json
import math
import shutil
import tomllib
from datetime import date, datetime
from html import escape
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "_site"
SITE = tomllib.loads((ROOT / "site.toml").read_text(encoding="utf-8"))
EASTERN = ZoneInfo("America/New_York")
STATUSES = {"live": "Live", "next": "Next up", "planned": "Planned"}
NAV = [("Results vs. expected", "index.html"), ("Games", "games.html"), ("Teams", "teams.html"), ("Methods", "methods.html")]
VIEWS = {"all": "All situations", "5v5": "5-on-5 only"}
WINDOWS = {"season": "Season", "last20": "Last 20 games", "last10": "Last 10 games"}


def load(name):
    return json.loads((ROOT / "data" / f"{name}.json").read_text(encoding="utf-8"))


def signed(value, places=2):
    text = f"{abs(value):.{places}f}"
    return text if float(text) == 0 else ("+" if value > 0 else "\u2212") + text


def share(value, sign=False):
    """Percentages in hockey style: .550, or +.045 with a sign."""
    text = (signed(value, 3) if sign else f"{value:.3f}")
    return text.replace("0.", ".", 1) if abs(value) < 1 else text


def switch(name, options, label):
    buttons = "".join(f'<button data-set="{name}" data-to="{key}" aria-pressed="{"true" if i == 0 else "false"}">{text}</button>'
                      for i, (key, text) in enumerate(options.items()))
    return f'<div class="filter" role="group" aria-label="{label}">{buttons}</div>'


def long_date(iso):
    day = date.fromisoformat(iso)
    return f"{day:%B} {day.day}, {day.year}"


# Feature cards -------------------------------------------------------------

def load_cards():
    """Read the top block of each features/*.md. Only these fields reach the site."""
    cards = []
    for path in sorted((ROOT / "features").glob("[0-9]*.md")):
        text = path.read_text(encoding="utf-8")
        if not text.startswith("---\n") or "\n---\n" not in text[4:]:
            raise SystemExit(f"{path.name}: needs a block between two --- lines at the top")
        block = text[4:].split("\n---\n", 1)[0]
        card = dict((part.strip() for part in line.split(":", 1)) for line in block.splitlines() if ":" in line)
        for field in ("title", "status", "summary"):
            if not card.get(field):
                raise SystemExit(f"{path.name}: missing '{field}'")
        if card["status"] not in STATUSES:
            raise SystemExit(f"{path.name}: status must be one of {', '.join(STATUSES)}")
        if card["status"] == "live" and not card.get("page"):
            raise SystemExit(f"{path.name}: a live card needs a 'page' to link to")
        cards.append(card)
    order = list(STATUSES)
    return sorted(cards, key=lambda c: order.index(c["status"]))


def card_html(card):
    title = escape(card["title"])
    if card["status"] == "live":
        title = f'<a href="{escape(card["page"])}">{title}</a>'
    return (f'<li class="card {card["status"]}"><h3>{title}</h3><p>{escape(card["summary"])}</p>'
            f'<p class="status"><span class="spot" aria-hidden="true"></span>{STATUSES[card["status"]]}</p></li>')


# The rink ------------------------------------------------------------------
# Drawn to scale at 5 units per foot: 200 x 85 ft, blue lines 25 ft from center.

FT, DOT = 5, 23  # DOT: half the space each logo gets


LOGO = 27  # half the height of a logo image, which has its own margin


def place(teams, unit):
    """Exact position along the ice; stacked across it only so labels don't collide."""
    biggest = max(abs(t["diff"]) for t in teams)
    blue = max(1, math.ceil(biggest / 3.4 / unit)) * unit  # the value at each blue line
    placed = []
    for team in sorted(teams, key=lambda t: abs(t["diff"])):
        along = team["diff"] / blue * 25 * FT
        step = 0
        while True:
            across = (step + 1) // 2 * 4 * (1 if step % 2 else -1)
            if all(math.hypot(along - a, across - b) >= 2 * DOT + 2 for _, a, b in placed):
                break
            step += 1
        placed.append((team, along, across))
    return blue, placed


def rink(teams, unit, show, what, upright=False):
    """Place teams by their `diff`. Center ice is 0,0. `upright` turns the ice for phones, with the best teams at the top."""
    blue, placed = place(teams, unit)
    half_l, half_w = 100 * FT, 42.5 * FT
    xy = (lambda a, c: (c, -a)) if upright else (lambda a, c: (a, c))

    def line(along, css):
        (x1, y1), (x2, y2) = xy(along, -half_w), xy(along, half_w)
        return f'<line class="{css}" x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}"/>'

    def circle(along, across, radius, css):
        x, y = xy(along, across)
        return f'<circle class="{css}" cx="{x:g}" cy="{y:g}" r="{radius:g}"/>'

    w, h = (half_w, half_l) if upright else (half_l, half_w)
    name = "tall" if upright else "wide"
    ice = f"{name}-{id(teams)}"
    boards = f'x="{-w:g}" y="{-h:g}" width="{2 * w:g}" height="{2 * h:g}" rx="{28 * FT}"'
    parts = [f'<clipPath id="{ice}"><rect {boards}/></clipPath><rect class="ice" {boards}/>',
             f'<g clip-path="url(#{ice})">']
    for end in (-1, 1):
        parts += [circle(end * 89 * FT, 0, 6 * FT, "crease"), line(end * 89 * FT, "goal"), line(end * 25 * FT, "blue")]
        for across in (-22, 22):
            parts += [circle(end * 69 * FT, across * FT, 15 * FT, "ring"), circle(end * 69 * FT, across * FT, 5, "mark"),
                      circle(end * 20 * FT, across * FT, 5, "mark")]
    parts += [circle(0, 0, 15 * FT, "ring center"), line(0, "red"), "</g>", f'<rect class="boards" {boards}/>']

    for value in (-blue, 0, blue):
        along = value / blue * 25 * FT
        label = "Even" if value == 0 else show(value)
        if upright:
            parts.append(f'<text class="scale" x="{-half_w - 10:g}" y="{-along + 5:g}" text-anchor="end">{label}</text>')
        else:
            parts.append(f'<text class="scale" x="{along:g}" y="{half_w + 28:g}" text-anchor="middle">{label}</text>')
    for team, along, across in sorted(placed, key=lambda p: -p[1]):
        x, y = xy(along, across)
        note = f'{team["name"]}: {show(team["diff"])} {what}, {team["w"]}-{team["l"]}-{team["ot"]}'
        parts.append(f'<a class="team {team["conference"].lower()}" href="teams.html#{team["abbr"]}" aria-label="{escape(note)}" '
                     f'data-note="{escape(note)}"><circle cx="{x:.1f}" cy="{y:.1f}" r="{DOT}"/>'
                     f'<image href="{escape(team["logo"])}" x="{x - 1.5 * LOGO:.1f}" y="{y - LOGO:.1f}" width="{3 * LOGO}" height="{2 * LOGO}" onerror="this.parentNode.classList.add(\'plain\')"/>'
                     f'<text x="{x:.1f}" y="{y + 4.5:.1f}" text-anchor="middle">{team["abbr"]}</text></a>')
    pad = (62, 8, 12, 8) if upright else (8, 8, 8, 40)  # left, top, right, bottom
    box = f"{-w - pad[0]:g} {-h - pad[1]:g} {2 * w + pad[0] + pad[2]:g} {2 * h + pad[1] + pad[3]:g}"
    return f'<svg class="rink {name}" viewBox="{box}" role="group" aria-label="Teams on the ice, by {what}">{"".join(parts)}</svg>'


# Games ---------------------------------------------------------------------

def result(game):
    if game["schedule_state"] in ("PPD", "CNCL", "SUSP"):
        return {"PPD": "Postponed", "CNCL": "Canceled", "SUSP": "Suspended"}[game["schedule_state"]]
    if game["state"] in ("OFF", "FINAL"):
        return {"OT": "Final, overtime", "SO": "Final, shootout"}.get(game["ending"], "Final")
    if game["state"] in ("LIVE", "CRIT"):
        return "Under way at last update"
    if game["schedule_state"] == "TBD":
        return "Time to be set"
    start = datetime.fromisoformat(game["start"].replace("Z", "+00:00")).astimezone(EASTERN)
    return f"{start.hour % 12 or 12}:{start:%M}\u00a0{start:%p}"


def games_table(games, records):
    if not games:
        return '<p class="empty">No games on this date.</p>'
    rows = []
    for game in games:
        done = game["state"] in ("OFF", "FINAL")
        cells = ""
        for us, them in (("away", "home"), ("home", "away")):
            team, other = game[us], game[them]
            won = done and team["score"] > other["score"]
            score = team["score"] if done else ""
            record = records.get(team["abbr"], "")
            cells += (f'<td class="side{" won" if won else ""}"><span class="who">{escape(team["name"])}</span> '
                      f'<span class="rec">{record}</span></td><td class="num score{" won" if won else ""}">{score}</td>')
        rows.append(f'<tr><td class="when">{result(game)}</td>{cells}</tr>')
    return ('<div class="scroll"><table class="games"><thead><tr><th>Status</th><th>Away</th><th><span class="sr">Away score</span></th>'
            f'<th>Home</th><th><span class="sr">Home score</span></th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>')


# Pages ---------------------------------------------------------------------

def page(filename, title, body, updated):
    links = "".join(f'<a href="{href}"{" aria-current=page" if href == filename else ""}>{label}</a>' for label, href in NAV)
    name = escape(SITE["name"])
    full = name if filename == "index.html" else f"{title} | {name}"
    robots = '<meta name="robots" content="noindex">' if SITE["hide_from_search"] else ""
    (OUT / filename).write_text(f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{full}</title><meta name="description" content="{escape(SITE["description"])}">{robots}
<link rel="icon" href="static/icon.svg"><link rel="stylesheet" href="static/site.css"></head>
<body><a class="skip" href="#main">Skip to content</a>
<div class="bar"><header><p class="names"><a class="owner" href="{escape(SITE["portfolio_url"])}">{escape(SITE["portfolio_name"])}</a><span aria-hidden="true">/</span><a class="brand" href="index.html">{name}</a></p><nav aria-label="Main">{links}</nav></header></div>
<main id="main">{body}</main>
<footer><p>{updated} Part of <a href="{escape(SITE["portfolio_url"])}">{escape(SITE["portfolio_name"])}'s portfolio</a>.</p><p>Results from the NHL. Expected goals from <a href="https://moneypuck.com">MoneyPuck.com</a>. Team logos are trademarks of the NHL and its teams, shown to identify them. Not affiliated with or endorsed by either.</p></footer>
<script src="static/site.js"></script></body></html>
""", encoding="utf-8")


def rinks(teams, *args):
    return rink(teams, *args) + rink(teams, *args, upright=True)


def home(teams, cards, scored):
    """The top metric: points percentage against xG Pythagorean expectation."""
    coming = f'<section id="features"><h2>What\'s here and what\'s coming</h2><ul class="cards">{"".join(card_html(c) for c in cards)}</ul></section>'
    title = "Past the red line, you're beating your expected goals"
    if not scored:
        return f"""<section class="hero"><h1>{title}</h1>
<p class="lede">This page compares each team's points with its expected goals. The first weekly numbers haven't been added yet.</p>
<p><a href="methods.html">How the comparison works</a></p></section>{coming}"""

    named = {t["abbr"]: t for t in teams}
    ice = tables = ""
    for view, view_name in VIEWS.items():
        for window, window_name in WINDOWS.items():
            table = scored["views"][view][window]
            tag = f'class="view" data-view="{view}" data-window="{window}"'
            placed = [named[abbr] | {"diff": row["gap"]} for abbr, row in table.items()]
            ice += f'<div {tag}>{rinks(placed, 0.01, lambda v: share(v, True), "points percentage vs. expected")}</div>'
            tables += (f'<div {tag}><h2>{window_name}, {view_name[0].lower() + view_name[1:]}</h2>'
                       f'{expected_table(table, named, window == "season")}</div>')
    top, row = max(scored["views"]["all"]["season"].items(), key=lambda item: item[1]["gap"])
    return f"""<section class="hero"><h1>{title}</h1>
<p class="lede">Each logo sits at its team's points percentage minus what its expected goals (xG) suggest. {escape(named[top]["name"])} are furthest above this season, at {share(row["gap"], True)} in all situations through {long_date(scored["through"])}.</p>
<div class="switches">{switch("view", VIEWS, "Expected goals from")}{switch("window", WINDOWS, "Games counted")}</div>
{ice}
<p class="readout" aria-live="polite">Pick a team to see its number.</p>
<p class="key">Only the distance from the red line matters. Teams are spread across the ice so their logos don't overlap.</p></section>
<section>{tables}
<p class="after">Zero is typical for the league. A positive gap can come from goaltending, finishing, close wins or luck, so it isn't the same as being good. <a href="methods.html">How this works</a></p></section>{coming}"""


def expected_table(table, named, season):
    head = [("Rank", 1), ("Team", 1), ("Games", 0), ("Points %", 0), ("Expected %", 0), ("Gap", 0), ("Change this week", 0),
            ("xG for", 0), ("xG against", 1), ("Official points %", 0)]
    weekly = season and any(row.get("change") is not None for row in table.values())
    skip = set() if weekly else {6}
    rows = ""
    for rank, (abbr, row) in enumerate(sorted(table.items(), key=lambda item: -item[1]["gap"]), 1):
        moved = row.get("change")
        cells = [(rank, rank), None, (row["gp"], row["gp"]), (row["pct"], share(row["pct"])), (row["expected"], share(row["expected"])),
                 (row["gap"], f'<b>{share(row["gap"], True)}</b>'), (moved or 0, "" if moved is None else share(moved, True)),
                 (row["xgf"], f'{row["xgf"]:.2f}'), (row["xga"], f'{row["xga"]:.2f}'), (row["official"], share(row["official"]))]
        rows += "<tr>" + team_cells([c for i, c in enumerate(cells) if i not in skip], named[abbr]["name"]) + "</tr>"
    return sortable([h for i, h in enumerate(head) if i not in skip], rows)


# Formulas are MathML, which browsers draw as proper stacked fractions.

def formula(body):
    return f'<div class="formula"><math display="block"><mrow>{body}</mrow></math></div>'


def frac(top, bottom):
    return f"<mfrac><mrow>{top}</mrow><mrow>{bottom}</mrow></mfrac>"


def words(text):
    return f"<mtext>{text}</mtext>"


def squared(body):
    return f"<msup>{body}<mn>2</mn></msup>"


XGF2, XGA2 = (f"<msubsup><mi>xG</mi><mtext>{side}</mtext><mn>2</mn></msubsup>" for side in ("for", "against"))
EQ, PLUS, MINUS = "<mo>=</mo>", "<mo>+</mo>", "<mo>\u2212</mo>"


def methods_page(scored, names):
    example = ""
    if scored:
        abbr, row = max(scored["views"]["all"]["season"].items(), key=lambda item: item[1]["gap"])
        raw = row["pct"] - row["expected"]
        num = lambda value: f"<mn>{value}</mn>"
        league = raw - row["gap"]
        f, a = f'{row["xgf"]:.2f}', f'{row["xga"]:.2f}'
        example = (f'<h3>Worked example: {escape(names[abbr])}</h3><p>Through {long_date(scored["through"])}, in all situations, they average {f} xG for and {a} against per game.</p>'
                   + formula(words("Expected share") + EQ + frac(squared(num(f)), squared(num(f)) + PLUS + squared(num(a))) + EQ + num(share(row["expected"])))
                   + f'<p>They have earned {share(row["pct"])} of their available points. The league average difference is {share(league, True)}.</p>'
                   + formula(words("Gap") + EQ + num(share(row["pct"])) + MINUS + num(share(row["expected"])) + (MINUS if league >= 0 else PLUS) + num(share(abs(league))) + EQ + num(share(row["gap"], True)))
                   + '<p class="fine">Numbers are rounded, so the last digit can be off by one.</p>')
    return f"""<h1>Methods</h1><p class="lede">What each tab shows, where its numbers come from and what they can't tell you.</p>
<nav class="jump" aria-label="On this page"><a href="#expected">Results vs. expected</a><a href="#games">Games</a><a href="#teams">Teams</a><a href="#updates">Updates</a><a href="#name">Why \u201cAverage Strength\u201d?</a></nav>
<div class="methods">
<section id="expected"><h2>Results vs. expected</h2>
<p><b>What it asks.</b> Has a team earned more or fewer points than the quality of its chances, for and against, would suggest?</p>
<p><b>Expected goals (xG).</b> Each shot is given a probability of becoming a goal. A shot with a 10% chance counts as 0.10. Adding them up gives a team's xG. These come from MoneyPuck's model, not ours.</p>
<p><b>Expected share.</b> We use the Pythagorean formula, which estimates how often a team should win from what it creates and allows:</p>
{formula(words("Expected share") + EQ + frac(XGF2, XGF2 + PLUS + XGA2))}
<p><b>Points percentage.</b> A team can earn at most two points a game:</p>
{formula(words("Points %") + EQ + frac(words("points earned"), "<mn>2</mn><mo>\u00d7</mo>" + words("games played")))}
<p>We count a shootout as a tie, one point each. Overtime results count as usual. Official points percentage has its own column and isn't used in the score.</p>
<p><b>Gap.</b> The difference between the two, compared with the league average of that difference:</p>
{formula(words("Gap") + EQ + words("Points %") + MINUS + words("Expected share") + MINUS + words("league average"))}
<p>Overtime losses still earn a point, so without the last step most teams would look like they were beating expectations.</p>
{example}
<p><b>The switches.</b> \u201c5-on-5 only\u201d changes the xG, not the points. Points always come from the whole game, so that gap also includes special teams, overtime and empty-net goals. The last 20 and last 10 games are each team's own most recent games.</p>
<p><b>What it can't tell you.</b> A gap doesn't say why. Goaltending, finishing, close-game results and luck all end up in it. It isn't adjusted for schedule strength, and a 10-game gap can swing on a single result. It describes what has happened and isn't a forecast.</p>
<p><b>How it held up in the past.</b> We checked the nine full 82-game seasons from 2015-16 to 2025-26, 282 team seasons in all, splitting each at game 41. A team's gap in the first half had a correlation of only .32 with its gap in the second half, so most of a gap tends to fade. On its own, expected share predicted second-half results about as well as the standings did (.56 against .59).</p>
<p>The method comes from <a href="https://github.com/joeysprite/Sports-Analytics/blob/main/NHL/pythagorean%20expectation.ipynb">this notebook</a>, which also tests it on past seasons. The site's version is <a href="https://github.com/joeysprite/average-strength/blob/main/scripts/results_vs_expected.py">here</a>.</p></section>
<section id="games"><h2>Games</h2>
<p>Final scores from the NHL's schedule for the seven days before the last update. Records are current, not as of each game. Nothing on this tab is estimated.</p></section>
<section id="teams"><h2>Teams</h2>
<p>The NHL's own standings, ranked by official points percentage. Shootout wins count as wins here, so the order can differ from Results vs. expected. Goals for and against are the NHL's totals divided by games played. They aren't adjusted for opponents.</p></section>
<section id="updates"><h2>Updates</h2>
<p>Scores and standings refresh each Monday morning. Expected goals are added by hand once a week, because MoneyPuck asks for permission before automated downloads. The two can be a few days apart, so each tab shows its own date.</p></section>
<section id="name"><h2>Why \u201cAverage Strength\u201d?</h2>
<p>The site is run by a guy named Joe who is average at everything; a true generalist. An average Joe, in other words. He tries not to take himself too seriously, and sports are not the real world.</p>
<p>The name fits the numbers too. The league average is the yardstick for our main metric: zero means a team is getting about the results you'd expect, and everything else is measured from there.</p>
<p>It's also a play on \u201ceven strength,\u201d hockey's term for when both teams have the same number of skaters on the ice.</p></section></div>"""


def sortable(head, rows):
    cols = "".join(f"<th{' class=num' if i != 1 else ''}>" + (label if up is None else f'<button data-col="{i}" data-up="{up}">{label}</button>') + "</th>"
                   for i, (label, up) in enumerate(head))
    return f'<div class="scroll"><table class="teams"><thead><tr>{cols}</tr></thead><tbody>{rows}</tbody></table></div>'


def team_cells(cells, name):
    """Second cell is the team; the rest are (sort value or None, text)."""
    return "".join(f'<th scope="row" data-v="{escape(name)}">{escape(name)}</th>' if i == 1 else
                   f'<td class="num"{"" if cell[0] is None else f" data-v={cell[0]:.5f}"}>{cell[1]}</td>' for i, cell in enumerate(cells))


def games_page(schedule, records):
    tabs, panels = [], []
    for day in schedule["days"]:
        when, now = date.fromisoformat(day["date"]), day is schedule["days"][-1]
        tabs.append(f'<a href="#d{day["date"]}"{" aria-current=date" if now else ""}><span>{when:%a}</span>{when:%b} {when.day}</a>')
        panels.append(f'<section class="day" id="d{day["date"]}"><h2>{when:%A}, {when:%B} {when.day}</h2>{games_table(day["games"], records)}</section>')
    return f'<h1>Games</h1><p class="lede">Results from the past week and current team records.</p><nav class="days" aria-label="Choose a date">{"".join(tabs)}</nav>{"".join(panels)}'


def teams_page(teams, through):
    head = [("Rank", 1), ("Team", 1), ("Games", 0), ("Record", None), ("Points", 0), ("Points %", 0),
            ("Goals for", 0), ("Goals against", 1), ("Difference", 0), ("Last 10", None)]
    rows = ""
    for rank, t in enumerate(sorted(teams, key=lambda t: (-t["points_pct"], -t["diff"])), 1):
        cells = [(rank, rank), (None, None), (t["gp"], t["gp"]), (None, f'{t["w"]}-{t["l"]}-{t["ot"]}'), (t["points"], t["points"]),
                 (t["points_pct"], f'{t["points_pct"]:.3f}'), (t["gf"] / t["gp"], f'{t["gf"] / t["gp"]:.2f}'),
                 (t["ga"] / t["gp"], f'{t["ga"] / t["gp"]:.2f}'), (t["diff"], signed(t["diff"])), (None, t["last10"])]
        rows += f'<tr id="{t["abbr"]}" data-conf="{t["conference"]}">{team_cells(cells, t["name"])}</tr>'
    return f"""<h1>Teams</h1><p class="lede">Ranked by share of available points won, through {long_date(through)}. Goals are per game.</p>
<div class="filter" role="group" aria-label="Conference"><button data-conf="" aria-pressed="true">All</button><button data-conf="Eastern" aria-pressed="false">Eastern</button><button data-conf="Western" aria-pressed="false">Western</button></div>
{sortable(head, rows)}"""


def main():
    standings, schedule, cards = load("standings"), load("schedule"), load_cards()
    teams = [t for t in standings["teams"] if t["gp"]]
    if not teams:
        raise SystemExit("No team has played yet, so there is nothing to place on the rink")
    for team in teams:
        team["diff"] = (team["gf"] - team["ga"]) / team["gp"]
    scored = load("results_vs_expected") if (ROOT / "data" / "results_vs_expected.json").exists() else None
    records = {t["abbr"]: f'{t["w"]}-{t["l"]}-{t["ot"]}' for t in teams}

    shutil.rmtree(OUT, ignore_errors=True)
    shutil.copytree(ROOT / "static", OUT / "static")
    stamp = datetime.fromisoformat(schedule["fetched"])
    updated = f"Updated {long_date(schedule['today'])}, {stamp.hour % 12 or 12}:{stamp:%M} {stamp:%p} Eastern."
    page("index.html", "Results vs. expected", home(teams, cards, scored), updated)
    page("games.html", "Games", games_page(schedule, records), updated)
    page("methods.html", "Methods", methods_page(scored, {t["abbr"]: t["name"] for t in teams}), updated)
    page("teams.html", "Teams", teams_page(teams, standings["through"]), updated)
    print(f"Built {len(list(OUT.glob('*.html')))} pages and {len(cards)} feature cards in {OUT}")


if __name__ == "__main__":
    main()
