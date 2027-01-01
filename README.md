# Average Strength

A hockey analytics site: a Python build, plain HTML pages and live NHL data. Updated weekly from results so far; no forecasts yet.

## See it on your computer

Needs Python 3.11 or later, then `pip install -r requirements.txt`.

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

## Write an article

1. Copy the `articles/_template` folder and give it a short name, such as `articles/oilers-hot-start`. The name becomes the web address.
2. Write in `index.md`. Put pictures in the same folder.
3. Use a theme from the `themes` list in `site.toml`, or add a new one there.
4. Keep `draft: true` while you work. Run `python build.py --drafts` to see it on your computer.
5. Search for earlier articles on the topic and credit them under `## Related work`. The site won't build a published article without that section.
6. Delete the `draft` line to publish. Drafts stay off the site, but anything uploaded to this public repository can be read on GitHub.

## Where things are

| Path | What it is |
|---|---|
| `features/` | One card per feature: the question, plan, data and finish line |
| `features/later/` | Forecasting ideas set aside for now. Not shown on the site |
| `articles/` | One folder per article |
| `build.py` | Turns data and cards into pages |
| `scripts/fetch_nhl.py` | Downloads standings |
| `scripts/results_vs_expected.py` | Scores teams against their expected goals |
| `data/` | Last saved copy, used if a download fails |
| `static/` | Styles, script, font and icon |
| `site.toml` | Site name and wording |

## Add a feature

Copy `features/_template.md` to a numbered file and fill it in. The title, status and summary appear on the home page; everything below the second `---` stays in the repo.

## Publish

Every push to `main` rebuilds and publishes the site at https://joeysprite.github.io/average-strength/. It also refreshes the NHL standings each Monday morning. The site is hidden from search engines until `hide_from_search` in `site.toml` is `false`.

## Credits

Results from the NHL's public web feed. Expected goals from [MoneyPuck.com](https://moneypuck.com). Not affiliated with or endorsed by the NHL or its teams. Typefaces: Source Sans 3 and Source Serif 4, SIL Open Font License. Site structure inspired by [hoop2vec.net](https://hoop2vec.net).
