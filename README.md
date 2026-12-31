# Average Strength

A hockey analytics site: a Python build, plain HTML pages and live NHL data. Updated weekly from results so far; no forecasts yet.

## See it on your computer

Needs Python 3.11 or later, with no packages to install. On Windows, first run `pip install tzdata`.

```
python scripts/fetch_nhl.py
python build.py
python -m http.server -d _site
```

Then open http://localhost:8000.

## Where things are

| Path | What it is |
|---|---|
| `features/` | One card per feature: the question, plan, data and finish line |
| `features/later/` | Forecasting ideas set aside for now. Not shown on the site |
| `build.py` | Turns data and cards into pages |
| `scripts/fetch_nhl.py` | Downloads standings and the past week's games |
| `data/` | Last saved copy, used if a download fails |
| `static/` | Styles, script, font and icon |
| `site.toml` | Site name and wording |

## Add a feature

Copy `features/_template.md` to a numbered file and fill it in. The title, status and summary appear on the home page; everything below the second `---` stays in the repo.

## Publish

Publishing is off until you turn it on. A private repository needs GitHub Pro for Pages, and the published site is public even though the code isn't.

1. Settings > Pages > Source: **GitHub Actions**
2. Settings > Secrets and variables > Actions > Variables: add `PUBLISH` with the value `true`
3. Actions > Build and publish > Run workflow

It then republishes on every push and each Monday morning. The site is hidden from search engines until `hide_from_search` is `false`.

## Credits

Data from the NHL's public web feed. Not affiliated with or endorsed by the NHL or its teams. Typeface: Archivo, SIL Open Font License. Site structure inspired by [hoop2vec.net](https://hoop2vec.net).
