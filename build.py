"""Build the site into _site/. Needs Python 3.11 or later, plus requirements.txt for articles.

    python scripts/fetch_nhl.py   # refresh the data (optional)
    python build.py              # add --drafts to see unfinished articles
    python -m http.server -d _site
"""
import json
import math
import re
import shutil
import sys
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
HAS_ARTICLES = False  # set in main(); the tab appears with the first article
NAV = [("Results vs. expected", "index.html"), ("Articles", "articles.html"), ("Teams", "teams.html"), ("Methods", "methods.html")]
VIEWS = {"all": "All situations", "5v5": "5-on-5 only"}
WINDOWS = {"season": "Season", "last20": "Last 20 games", "last10": "Last 10 games"}

SHOWS = {"team": "Team", "goalies": "Goaltending"}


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
    return f'<div class="choice"><span>{label}</span><div class="filter" role="group" aria-label="{label}">{buttons}</div></div>'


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


def on_ice(along, across):
    """Whether a logo fits inside the boards, rounded corners included."""
    x, y, corner = abs(along) + DOT, abs(across) + DOT, 28 * FT
    past = max(x - (100 * FT - corner), 0), max(y - (42.5 * FT - corner), 0)
    return x <= 100 * FT and math.hypot(*past) <= corner


def place(teams, unit, luck=0):
    """Exact position along the ice; stacked across it only so logos don't collide.

    When a stack would run past the boards, let the logos sit slightly closer together.
    """
    biggest = max(max(abs(t["diff"]) for t in teams), luck)
    blue = max(1, math.ceil(biggest / 3.4 / unit)) * unit  # the value at each blue line
    slots = [side * step for step in range(0, int(42.5 * FT), 2) for side in ((1, -1) if step else (1,))]
    orders = [lambda t: abs(t["diff"]), lambda t: t["diff"], lambda t: -t["diff"]]
    for space in range(2 * DOT + 2, 0, -1):
        for order in orders:
            placed = []
            for team in sorted(teams, key=order):
                along = team["diff"] / blue * 25 * FT
                across = next((c for c in slots if on_ice(along, c) and all(math.hypot(along - a, c - b) >= space for _, a, b in placed)), None)
                if across is None:
                    break
                placed.append((team, along, across))
            else:
                return blue, placed


def rink(teams, unit, show, what, luck, middle="Aligned", upright=False):
    """Place teams by their `diff`. Center ice is 0,0. `upright` turns the ice for phones, with the best teams at the top."""
    blue, placed = place(teams, unit, luck)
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
    reach = luck / blue * 25 * FT  # the shaded band where luck alone would usually leave a team
    (x1, y1), (x2, y2) = xy(-reach, -half_w), xy(reach, half_w)
    parts.append(f'<rect class="luck" x="{min(x1, x2):g}" y="{min(y1, y2):g}" width="{abs(x2 - x1):g}" height="{abs(y2 - y1):g}"/>')
    parts += [line(-reach, "edge"), line(reach, "edge")]
    for end in (-1, 1):
        parts += [circle(end * 89 * FT, 0, 6 * FT, "crease"), line(end * 89 * FT, "goal"), line(end * 25 * FT, "blue")]
        for across in (-22, 22):
            parts += [circle(end * 69 * FT, across * FT, 15 * FT, "ring"), circle(end * 69 * FT, across * FT, 5, "mark"),
                      circle(end * 20 * FT, across * FT, 5, "mark")]
    parts += [circle(0, 0, 15 * FT, "ring center"), line(0, "red"), "</g>", f'<rect class="boards" {boards}/>']

    for value in (-blue, 0, blue):
        along = value / blue * 25 * FT
        label = middle if value == 0 else show(value)
        if upright:
            parts.append(f'<text class="scale" x="{-half_w - 10:g}" y="{-along + 5:g}" text-anchor="end">{label}</text>')
        else:
            parts.append(f'<text class="scale" x="{along:g}" y="{half_w + 28:g}" text-anchor="middle">{label}</text>')
    for team, along, across in sorted(placed, key=lambda p: -p[1]):
        x, y = xy(along, across)
        note = team["note"]
        parts.append(f'<a class="team {team["conference"].lower()}" href="teams.html#{team["abbr"]}" data-team="{team["abbr"]}" aria-label="{escape(note)}"><circle cx="{x:.1f}" cy="{y:.1f}" r="{DOT}"/>'
                     f'<image href="{escape(team["logo"])}" x="{x - 1.5 * LOGO:.1f}" y="{y - LOGO:.1f}" width="{3 * LOGO}" height="{2 * LOGO}" onerror="this.parentNode.classList.add(\'plain\')"/>'
                     f'<text x="{x:.1f}" y="{y + 4.5:.1f}" text-anchor="middle">{team["abbr"]}</text></a>')
    pad = (62, 8, 12, 8) if upright else (8, 8, 8, 40)  # left, top, right, bottom
    box = f"{-w - pad[0]:g} {-h - pad[1]:g} {2 * w + pad[0] + pad[2]:g} {2 * h + pad[1] + pad[3]:g}"
    return f'<svg class="rink {name}" viewBox="{box}" role="group" aria-label="Teams on the ice, by {what}">{"".join(parts)}</svg>'


# Articles ------------------------------------------------------------------
# Each article is articles/<name>/index.md, with its pictures in the same folder.

def load_articles(drafts=False):
    themes, articles = SITE["themes"], []
    for path in sorted((ROOT / "articles").glob("[!_]*/index.md")):
        where, text = f"articles/{path.parent.name}", path.read_text(encoding="utf-8")
        if not text.startswith("---\n") or "\n---\n" not in text[4:]:
            raise SystemExit(f"{where}: needs a block between two --- lines at the top")
        block, body = text[4:].split("\n---\n", 1)
        article = dict((part.strip() for part in line.split(":", 1)) for line in block.splitlines() if ":" in line)
        for field in ("title", "date", "theme", "summary"):
            if not article.get(field):
                raise SystemExit(f"{where}: missing '{field}'")
        if article["theme"] not in themes:
            raise SystemExit(f"{where}: theme '{article['theme']}' isn't in the themes list in site.toml")
        if "\u00f7" in body:
            raise SystemExit(f"{where}: uses the division sign. Write the formula between $$ marks instead")
        if article.get("draft") == "true":
            if not drafts:
                continue
        elif not re.search(r"^## Related work\s*\n+\s*\S", body, flags=re.M):
            raise SystemExit(f"{where}: needs a '## Related work' section crediting earlier articles on the topic")
        day = date.fromisoformat(article["date"])
        start = day.year if day.month >= 8 else day.year - 1  # a season runs from August to July
        articles.append(article | {"body": body, "folder": path.parent, "season": f"{start}-{(start + 1) % 100:02d}",
                                   "url": f"articles/{path.parent.name}/"})
    return sorted(articles, key=lambda a: a["date"], reverse=True)


def article_body(text):
    """Markdown to HTML. $$...$$ becomes a formula, and a picture's title becomes its caption."""
    import markdown
    from latex2mathml.converter import convert
    formulas = []

    def keep(match):
        formulas.append(f'<div class="formula">{convert(match[1].strip(), display="block")}</div>')
        return f"\n\nFORMULA{len(formulas) - 1}END\n\n"

    html = markdown.markdown(re.sub(r"\$\$(.+?)\$\$", keep, text, flags=re.S), extensions=["extra", "smarty"])
    html = re.sub(r"<p>FORMULA(\d+)END</p>", lambda m: formulas[int(m[1])], html)
    html = re.sub(r'<p>(<img [^>]*?) title="([^"]*)"([^>]*>)</p>', r"<figure>\1\3<figcaption>\2</figcaption></figure>", html)
    return html.replace("<table>", '<div class="scroll"><table>').replace("</table>", "</table></div>")


def teaser(article, root="", level=3):
    return (f'<h{level}><a href="{root}{article["url"]}">{escape(article["title"])}</a></h{level}><p>{escape(article["summary"])}</p>'
            f'<p class="byline">{long_date(article["date"])}<span>{escape(article["theme"])}</span></p>')


def articles_page(articles):
    head = ('<h1>Articles</h1><p class="lede">The people and stories behind the numbers.</p>'
            '<p>I write most of these articles myself. I use AI mostly to proofread, not to generate them.</p>')
    used = [t for t in SITE["themes"] if any(a["theme"] == t for a in articles)]
    pills = "".join(f'<button data-theme="{escape(t)}" aria-pressed="{"false" if t else "true"}">{escape(t) or "All"}</button>' for t in ["", *used])
    seasons = ""
    for season in dict.fromkeys(a["season"] for a in articles):
        items = "".join(f'<li data-theme="{escape(a["theme"])}">{teaser(a)}</li>' for a in articles if a["season"] == season)
        seasons += f'<section class="season"><h2>{season} season</h2><ul class="articles">{items}</ul></section>'
    return f'{head}<div class="filter" role="group" aria-label="Theme">{pills}</div>{seasons}'


def article_page(article, articles):
    more = [a for a in articles if a["theme"] == article["theme"] and a is not article]
    more_html = ""
    if more:
        items = "".join(f"<li>{teaser(a, '../../')}</li>" for a in more)
        more_html = f'<section class="more"><h2>More in {escape(article["theme"])}</h2><ul class="articles">{items}</ul></section>'
    return (f'<article class="story"><p class="byline">{long_date(article["date"])}<span>{escape(article["theme"])}</span></p><h1>{escape(article["title"])}</h1>'
            f'<p class="lede">{escape(article["summary"])}</p>{article_body(article["body"])}</article>{more_html}')


# Pages ---------------------------------------------------------------------

def page(filename, title, body, updated, tab=None, summary=None):
    root = "../" * filename.count("/")
    tab = tab or filename
    portfolio = escape(root + SITE["portfolio_url"] if SITE["portfolio_url"].startswith("..") else SITE["portfolio_url"])
    (OUT / filename).parent.mkdir(parents=True, exist_ok=True)
    links = "".join(f'<a href="{root}{href}"{" aria-current=page" if href == tab else ""}>{label}</a>' for label, href in NAV if href != "articles.html" or HAS_ARTICLES)
    name = escape(SITE["name"])
    full = name if filename == "index.html" else f"{title} | {name}"
    robots = '<meta name="robots" content="noindex">' if SITE["hide_from_search"] else ""
    (OUT / filename).write_text(f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{full}</title><meta name="description" content="{escape(summary or SITE["description"])}">{robots}
<link rel="icon" href="{root}static/icon.svg"><link rel="stylesheet" href="{root}static/site.css"></head>
<body><a class="skip" href="#main">Skip to content</a>
<div class="bar"><header><p class="names"><a class="owner" href="{portfolio}">{escape(SITE["portfolio_name"])}</a><span aria-hidden="true">/</span><a class="brand" href="{root}index.html">{name}</a></p><nav aria-label="Main">{links}</nav></header></div>
<main id="main">{body}</main>
<footer><p>{updated} Part of <a href="{portfolio}">{escape(SITE["portfolio_name"])}'s portfolio</a>.</p><p>Results from the NHL. Expected goals from <a href="https://moneypuck.com">MoneyPuck.com</a>. Team logos are trademarks of the NHL and its teams, shown to identify them. Not affiliated with or endorsed by either.</p></footer>
<script src="{root}static/site.js"></script></body></html>
""", encoding="utf-8")


def rinks(teams, *args):
    return rink(teams, *args) + rink(teams, *args, upright=True)


def home(teams, cards, scored, articles):
    """The top metric: points percentage against xG Pythagorean expectation."""
    latest = f'<section class="latest"><div class="head"><h2>Latest article</h2><a href="articles.html">All articles</a></div>{teaser(articles[0])}</section>' if articles else ""
    coming = f'{latest}<section id="features"><h2>What\'s here and what\'s coming</h2><ul class="cards">{"".join(card_html(c) for c in cards)}</ul></section>'
    title = "On the red line, standings and expected goals line up"
    if not scored:
        return f"""<section class="hero"><h1>{title}</h1>
<p class="lede">This page compares each team's points with its expected goals. The first weekly numbers haven't been added yet.</p>
<p><a href="methods.html">How the comparison works</a></p></section>{coming}"""

    named = {t["abbr"]: t for t in teams}
    ice = tables = leads = keys = ""
    spans = {"season": "this season", "last20": "over the last 20 games", "last10": "over the last 10 games"}
    heads = (f'<span class="view" data-show="team">{title}</span>'
             '<span class="view" data-show="goalies" hidden>On the red line, goalies allow as many goals as expected</span>')
    for view, view_name in VIEWS.items():
        windows = scored["views"][view]
        for window, window_name in WINDOWS.items():
            table, band = windows[window], scored["bands"][view][window]
            inside = lambda row, key: "Inside the luck band" if abs(row[key]) <= band[key] else "Outside the luck band"
            at = "at 5-on-5" if view == "5v5" else "in all situations"

            def team_note(abbr):
                name, row = named[abbr]["name"], table[abbr]
                return (f'{name} {spans[window]}: {share(row["gap"], True)}. Points {share(row["pct"])}, expected {share(row["expected"])}. '
                        f'xG {row["xgf"]:.2f} for, {row["xga"]:.2f} against{" at 5-on-5" if view == "5v5" else ""}. Record {row["record"]}. {inside(row, "gap")}.')

            def goalie_note(abbr):
                name, row = named[abbr]["name"], table[abbr]
                trend = ", ".join(f"{label} {signed(windows[w][abbr]['saved'])}" for w, label in (("season", "season"), ("last20", "last 20"), ("last10", "last 10")))
                return (f'{name} goalies {spans[window]}{" at 5-on-5" if view == "5v5" else ""}: {total(row)} goals saved above expected in {row["gp"]} games. '
                        f'Per game: {trend}. {inside(row, "saved")}.')

            for show in SHOWS:
                tag = f'class="view" data-view="{view}" data-window="{window}" data-show="{show}"{"" if (view, window, show) == ("all", "season", "team") else " hidden"}'
                key, note = ("gap", team_note) if show == "team" else ("saved", goalie_note)
                placed = [named[abbr] | {"diff": row[key], "note": note(abbr)} for abbr, row in table.items()]
                top, best = max(table.items(), key=lambda item: item[1][key])
                name = escape(named[top]["name"])
                outside = sorted((abbr for abbr in table if abs(table[abbr][key]) > band[key]), key=lambda abbr: -abs(table[abbr][key]))
                size = share(band[key]) if show == "team" else f"{band[key]:.2f} a game"
                who = escape(", ".join(named[abbr]["name"] for abbr in outside)) or "none"
                keys += f'<p {tag}><span class="swatch"></span><b>Shaded: could be luck</b> (up to {size} either way). Outside it: {who}.</p>'
                if show == "team":
                    lead = ("Teams on the plus side have more points than their expected goals (xG) suggest. Teams on the minus side have fewer. "
                            f"The {name} are furthest ahead {spans[window]}, at {share(best[key], True)} {at}, through {long_date(scored['through'])}.")
                    ice += f'<div {tag}>{rinks(placed, 0.01, lambda v: share(v, True), "points percentage against expected", band["gap"])}</div>'
                    body = expected_table(table, named, window == "season")
                else:
                    lead = ("Goals saved above expected: the xG a team's goalies faced, minus the goals they allowed. Plus side is better. "
                            f"{name} goalies lead {spans[window]}, at {total(best)} {at}, through {long_date(scored['through'])}.")
                    ice += f'<div {tag}>{rinks(placed, 0.05, lambda v: signed(v) + " a game", "goals saved above expected per game", band["saved"], "As expected")}</div>'
                    body = goalie_table(windows, window, named)
                leads += f"<span {tag}>{lead}</span>"
                tables += f'<div {tag}><h2>{window_name}, {view_name[0].lower() + view_name[1:]}{"" if show == "team" else ": goaltending"}</h2>{body}</div>'
    return f"""<section class="hero"><h1>{heads}</h1>
<p class="lede">{leads}</p>
<div class="switches">{switch("show", SHOWS, "Show")}{switch("view", VIEWS, "Chances from")}{switch("window", WINDOWS, "Games")}</div>
{ice}
<div class="band">{keys}</div>
<p class="readout" aria-live="polite">Pick a team to see its numbers, then switch to Goaltending to see if its goalies are driving them.</p>
<p class="key">Only the distance from the red line matters. Teams are spread across the ice so their logos don't cover each other.</p></section>
<section>{tables}
<p class="after"><span class="view" data-show="team">A positive gap isn't the same as being good. Zero is typical for the league. <a href="methods.html#expected">How this works</a></span><span class="view" data-show="goalies" hidden>Empty-net goals are left out. <a href="methods.html#goaltending">How this works</a></span></p></section>{coming}"""


def total(row):
    text = f'{row["saved"] * row["gp"]:+.1f}'
    return "0.0" if text in ("+0.0", "-0.0") else text.replace("-", "\u2212")


def goalie_table(windows, window, named):
    table = windows[window]
    head = [("Rank", 1), ("Team", 1), ("Games", 0), ("Goals saved above expected", 0), ("A game, season", 0), ("A game, last 20", 0), ("A game, last 10", 0),
            ("xG against", 1), ("Goals against", 1)]
    rows = ""
    for rank, (abbr, row) in enumerate(sorted(table.items(), key=lambda item: -item[1]["saved"]), 1):
        cells = [(rank, rank), None, (row["gp"], row["gp"]), (row["saved"] * row["gp"], f"<b>{total(row)}</b>")]
        cells += [(windows[w][abbr]["saved"], signed(windows[w][abbr]["saved"])) for w in WINDOWS]
        cells += [(row["faced"], f'{row["faced"]:.2f}'), (row["allowed"], f'{row["allowed"]:.2f}')]
        rows += "<tr>" + team_cells(cells, named[abbr]["name"]) + "</tr>"
    return sortable(head, rows)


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
        num = lambda value: f"<mn>{value}</mn>"
        f, a = f'{row["xgf"]:.2f}', f'{row["xga"]:.2f}'
        line = scored["lines"]["all"]
        start, slope = line["intercept"], f'{line["slope"]:.2f}'
        example = (f'<h3>Worked example: {escape(names[abbr])}</h3><p>Through {long_date(scored["through"])}, in all situations, they average {f} xG for and {a} against per game.</p>'
                   + formula(words("Expected share") + EQ + frac(squared(num(f)), squared(num(f)) + PLUS + squared(num(a))) + EQ + num(share(row["share"])))
                   + f'<p>This season\'s line has an intercept of {share(start, True)} and a slope of {slope}.</p>'
                   + formula(words("Expected") + EQ + num(share(start).replace("-", "\u2212")) + PLUS + num(slope) + "<mo>\u00d7</mo>" + num(share(row["share"])) + EQ + num(share(row["expected"])))
                   + f'<p>They have earned {share(row["pct"])} of their available points.</p>'
                   + formula(words("Gap") + EQ + num(share(row["pct"])) + MINUS + num(share(row["expected"])) + EQ + num(share(row["gap"], True)))
                   + '<p class="fine">Numbers are rounded, so the last digit can be off by one.</p>')
    slopes = ""
    if scored:
        full, even = (scored["lines"][view] for view in ("all", "5v5"))
        now = (f'The slope is now {full["slope"]:.2f} in all situations and {even["slope"]:.2f} at 5-on-5. ' if full["fitted"] else "The slope is 1 for now. ")
        slopes = (f'<p><b>The slope.</b> {now}We refit it with each weekly update. With only 32 teams it is a rough estimate, so until every team has played 20 games we use 1. '
                  'The last 20 and last 10 games use the full season\'s slope and reset only the league average, because a line through so few games mostly follows luck.</p>')
    articles_note = """<section id="articles"><h2>Articles</h2>
<p>Articles mix the numbers with the people and stories behind them, so they include opinion. Numbers in an article are from the day it was published and don't change with the weekly updates.</p></section>"""
    return f"""<h1>Methods</h1><p class="lede">What each tab shows, where its numbers come from and what they can't tell you.</p>
<nav class="jump" aria-label="On this page"><a href="#expected">Results vs. expected</a><a href="#line">The regression line</a><a href="#luck">The luck band</a><a href="#goaltending">Goaltending</a><a href="#idea">Where the idea came from</a><a href="#teams">Teams</a>{'<a href="#articles">Articles</a>' if HAS_ARTICLES else ""}<a href="#updates">Updates</a><a href="#name">Why \u201cAverage Strength\u201d?</a></nav>
<div class="methods">
<section id="expected"><h2>Results vs. expected</h2>
<p><b>What it asks.</b> Has a team earned more or fewer points than the quality of its chances, for and against, would suggest?</p>
<p><b>Expected goals (xG).</b> Each shot is given a probability of becoming a goal. A shot with a 10% chance counts as 0.10. Adding them up gives a team's xG. These come from MoneyPuck's model, not ours.</p>
<p><b>Expected share.</b> We use the Pythagorean formula, which estimates how often a team should win from what it creates and allows:</p>
{formula(words("Expected share") + EQ + frac(XGF2, XGF2 + PLUS + XGA2))}
<p><b>Points percentage.</b> A team can earn at most two points a game:</p>
{formula(words("Points %") + EQ + frac(words("points earned"), "<mn>2</mn><mo>\u00d7</mo>" + words("games played")))}
<p>We count a shootout as a tie, one point each. Overtime results count as usual. Official points percentage has its own column and isn't used in the score.</p>
<h3 id="line">The regression line</h3>
<p><b>Expected points percentage.</b> We fit a regression line through this season's 32 teams, with expected share across and points percentage up. The line shows the points percentage that usually goes with each expected share this season. Overtime losses still earn a point, and the line accounts for that.</p>
{formula(words("Expected %") + EQ + words("intercept") + PLUS + words("slope") + "<mo>\u00d7</mo>" + words("expected share"))}
<p><b>Gap.</b> How far a team is from the line. The league average is zero:</p>
{formula(words("Gap") + EQ + words("points %") + MINUS + words("expected %"))}
{slopes}
{example}
<p><b>The switches.</b> \u201c5-on-5 only\u201d changes the xG, not the points. Points always come from the whole game, so that gap also includes special teams, overtime and empty-net goals. The last 20 and last 10 games are each team's own most recent games.</p>
<p><b>What it can't tell you.</b> A gap doesn't say why. Goaltending, finishing, close-game results and luck all end up in it. It isn't adjusted for schedule strength, and a 10-game gap can swing on a single result. It describes what has happened and isn't a forecast.</p>
<p><b>How it held up in the past.</b> We checked the nine full 82-game seasons from 2015-16 to 2025-26, 282 team seasons in all, splitting each at game 41. A team's gap in the first half had a correlation of only .31 with its gap in the second half, so most of a gap tends to fade. On its own, expected share predicted second-half results about as well as the standings did (.56 against .59).</p>
<p>The formula comes from <a href="https://github.com/joeysprite/Sports-Analytics/blob/main/NHL/pythagorean%20expectation.ipynb">this notebook</a>, which also tests it on past seasons. The site's version is <a href="https://github.com/joeysprite/average-strength/blob/main/scripts/results_vs_expected.py">here</a>.</p>
<h3 id="goaltending">Goaltending</h3>
<p>The Goaltending switch shows goals saved above expected: how many more, or fewer, goals a team's goalies allowed than the chances they faced would suggest.</p>
{formula(words("Goals saved") + EQ + "<msub><mi>xG</mi><mtext>against</mtext></msub>" + MINUS + words("goals against"))}
<p>The rink uses the number per game, so a full season can be compared with the last 20 or last 10 games. The table also has the total.</p>
<p>We count 5-on-5, power play and penalty kill. Empty-net goals are left out, along with time at 3-on-3 and 4-on-4, because MoneyPuck groups those together. That's why xG against here is a little lower than in the Team view.</p>
<p><b>How it connects to the gap.</b> Over nine past seasons, a team's goals saved per game had a correlation of .63 with its gap. When a team is beating expectations, goaltending is a good first place to look.</p>
<p><b>How it held up in the past.</b> Over the same 282 team seasons, first-half goals saved had a correlation of .21 with second-half goals saved. First-half save percentage predicted second-half goals saved about as well (.19). Most of a hot or cold run fades.</p>
<p><b>What it can't tell you.</b> It covers a team's goalies together, not each one. It also depends on MoneyPuck's xG model, and its <a href="https://moneypuck.com/about.htm">published list of inputs</a> doesn't mention screens. A team that makes shots harder in ways the model misses will look like it has better goalies.</p>
<p>Goals saved above expected is a standard goalie statistic. <a href="https://hockeystats.com/about/team-cards">HockeyStats.com</a> also ranks teams by it.</p>
<h3 id="luck">The luck band</h3>
<p>A shot with a 10% chance either goes in or it doesn't, so goals bounce around xG even when nothing unusual is happening. The shaded band shows how far luck alone would leave a typical team from the red line, 95% of the time. It gets wider over fewer games, because luck has less time to even out.</p>
<p><b>Team.</b> We work out how much a team's points would vary in each game if goals followed the two teams' xG and nothing else. Ties go to overtime, and a third of those to a shootout.</p>
<p><b>Goaltending.</b> Each shot is a weighted coin flip. For a group of similar shots:</p>
{formula(words("Variance") + EQ + words("shots") + "<mo>\u00d7</mo><mi>p</mi><mo>\u00d7</mo><mo>(</mo><mn>1</mn>" + MINUS + "<mi>p</mi><mo>)</mo>")}
<p>Here <i>p</i> is the average chance of scoring. We do this for low, medium and high danger shots and add them up.</p>
<p><b>How to read it.</b> Inside the band means we can't rule out luck. It doesn't prove the result was luck. With 32 teams, one or two would land outside by chance alone.</p>
<p><b>How it held up in the past.</b> We checked the same 282 team seasons, comparing each team's first 41 games with the rest of its season.</p>
<div class="scroll"><table><thead><tr><th>Halfway through the season</th><th class="num">Teams</th><th class="num">Same side of the line afterward</th></tr></thead><tbody>
<tr><th scope="row">Results, outside the band</th><td class="num">16</td><td class="num">81%</td></tr>
<tr><th scope="row">Results, inside</th><td class="num">266</td><td class="num">60%</td></tr>
<tr><th scope="row">Goaltending, outside the band</th><td class="num">27</td><td class="num">78%</td></tr>
<tr><th scope="row">Goaltending, inside</th><td class="num">255</td><td class="num">51%</td></tr></tbody></table></div>
<p>A coin flip would be 50%. Few teams were outside the band, so those percentages are rough. Even for them, only about a third of the gap carried over.</p>
<h3 id="idea">Where the idea came from</h3>
<p>Joe learned about Pythagorean expectation in a Coursera course. Thinking it over afterward, he had the idea of using expected goals in place of actual goals. He published it in December 2022 as <a href="https://medium.com/@joeferstle/going-into-2023-which-nhl-teams-will-fade-who-could-surge-fcb884c53271">Going into 2023, which NHL teams might fade? Who could surge?</a>, using MoneyPuck's data and the same expected share formula.</p>
<p>The article also fit a regression line to that season's teams and measured each team's distance from it, as this site does. One thing has changed: the article used win percentage, and the site uses points percentage.</p>
<p>The following April he <a href="https://medium.com/@joeferstle/revisiting-my-mid-season-nhl-predictions-516b78c0a243">checked how his picks turned out</a>. By his count, three of the five teams went the way he expected. The Bruins were the big miss: picked to fade, they finished with the league's best record.</p>
<h3>Related work</h3>
<ul class="related">
<li><a href="https://cafetactiques.com/2023/04/15/creating-an-expected-points-model-inspired-by-pythagorean-expectation/">Ben Griffis (2023)</a> put expected goals into a Pythagorean formula for soccer and compared the result with teams' actual points, a few months after Joe's article.</li>
<li><a href="https://www.stapledtothebench.com/defensive-pairs/">Stapled to the Bench (2024)</a> used expected goals with a hockey version of the formula to rate defensive pairs.</li>
<li><a href="https://medium.com/@amritvignesh/nhl-expected-points-f6a017ebe8e7">Amrit Vignesh (2024)</a> compared NHL teams' points with expected points from MoneyPuck's data, using a Poisson model in place of the Pythagorean formula.</li>
<li><a href="https://cursd.com/league/nhl">CURSD</a> ranks NHL teams by luck this season, and <a href="https://thehockeynews.com/news/latest-news/which-nhl-teams-are-due-for-positive-or-negative-regression-in-the-months-ahead">Ryan Lambert (2026)</a> looked at which teams are due to rise or fall. Both use expected goals.</li>
<li>Earlier work on the formula in hockey: <a href="https://www.degruyterbrill.com/document/doi/10.2202/1559-0410.1181/html">Cochran and Blackstock (2009)</a> and <a href="https://arxiv.org/abs/1208.1725">Dayaratna and Miller (2013)</a> tested it on the NHL, <a href="https://dcsportsdork.com/2013/09/25/how-should-we-calculate-expected-points-in-the-nhl/">DC Sports Dork (2013)</a> subtracted the league average gap, and <a href="https://hockey-graphs.com/2015/09/18/exceeding-pythagorean-expectations-part-5/">Arik Parnass (2015)</a> looked for what helps teams beat the expectation.</li>
</ul>
<p>We haven't found an earlier article that puts expected goals into the formula for NHL teams, but we may have missed one. If so, we'd like to credit it.</p></section>
<section id="teams"><h2>Teams</h2>
<p>The NHL's own standings, ranked by official points percentage. Shootout wins count as wins here, so the order can differ from Results vs. expected. Goals for and against are the NHL's totals divided by games played. They aren't adjusted for opponents.</p></section>
{articles_note if HAS_ARTICLES else ''}
<section id="updates"><h2>Updates</h2>
<p>Standings refresh each Monday morning. Expected goals are added by hand once a week, because MoneyPuck asks for permission before automated downloads. The two can be a few days apart, so each tab shows its own date.</p></section>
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
    global HAS_ARTICLES
    standings, cards, articles = load("standings"), load_cards(), load_articles("--drafts" in sys.argv)
    HAS_ARTICLES = bool(articles)
    teams = [t for t in standings["teams"] if t["gp"]]
    if not teams:
        raise SystemExit("No team has played yet, so there is nothing to place on the rink")
    for team in teams:
        team["diff"] = (team["gf"] - team["ga"]) / team["gp"]
    scored = load("results_vs_expected") if (ROOT / "data" / "results_vs_expected.json").exists() else None

    shutil.rmtree(OUT, ignore_errors=True)
    shutil.copytree(ROOT / "static", OUT / "static")
    stamp = datetime.fromisoformat(standings["fetched"])
    updated = f"Updated {long_date(stamp.date().isoformat())}, {stamp.hour % 12 or 12}:{stamp:%M} {stamp:%p} Eastern."
    page("index.html", "Results vs. expected", home(teams, cards, scored, articles), updated)
    if articles:
        page("articles.html", "Articles", articles_page(articles), updated)
    for article in articles:
        page(article["url"] + "index.html", escape(article["title"]), article_page(article, articles), updated, "articles.html", article["summary"])
        shutil.copytree(article["folder"], OUT / article["url"], dirs_exist_ok=True, ignore=shutil.ignore_patterns("*.md"))
    page("methods.html", "Methods", methods_page(scored, {t["abbr"]: t["name"] for t in teams}), updated)
    page("teams.html", "Teams", teams_page(teams, standings["through"]), updated)
    print(f"Built {len(list(OUT.rglob('*.html')))} pages and {len(cards)} feature cards in {OUT}")


if __name__ == "__main__":
    main()
