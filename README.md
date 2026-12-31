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

## Weekly update

1. Download the game-level file for all teams from [MoneyPuck's data page](https://moneypuck.com/data.htm) by hand. Automated downloads need their permission.
2. Save it as `data/raw/all_teams.csv`. That folder is never uploaded.
3. Run:

   ```
   python scripts/results_vs_expected.py data/raw/all_teams.csv
   python build.py
   ```

4. Commit and push `data/results_vs_expected.json` and `data/shootout_winners.json`.

Scores follow the method in [Sports-Analytics](https://github.com/joeysprite/Sports-Analytics/blob/main/NHL/pythagorean%20expectation.ipynb). To check the code, run `python -m unittest discover tests`.

## Where things are

| Path | What it is |
|---|---|
| `features/` | One card per feature: the question, plan, data and finish line |
| `features/later/` | Forecasting ideas set aside for now. Not shown on the site |
| `build.py` | Turns data and cards into pages |
| `scripts/fetch_nhl.py` | Downloads standings and the past week's games |
| `scripts/results_vs_expected.py` | Scores teams against their expected goals |
| `data/` | Last saved copy, used if a download fails |
| `static/` | Styles, script, font and icon |
| `site.toml` | Site name and wording |

## Add a feature

Copy `features/_template.md` to a numbered file and fill it in. The title, status and summary appear on the home page; everything below the second `---` stays in the repo.

## Publish

Publishing is off until these are set. GitHub Pages needs this repository to be public, or a GitHub Pro account.

1. Settings > Pages > Source: **GitHub Actions**
2. Settings > Secrets and variables > Actions > Variables: add `PUBLISH` with the value `true`
3. Actions > Build and publish > Run workflow

It then republishes on every push and each Monday morning. The site is hidden from search engines until `hide_from_search` is `false`.

## Credits

Results from the NHL's public web feed. Expected goals from [MoneyPuck.com](https://moneypuck.com). Not affiliated with or endorsed by the NHL or its teams. Typeface: Archivo, SIL Open Font License. Site structure inspired by [hoop2vec.net](https://hoop2vec.net).
