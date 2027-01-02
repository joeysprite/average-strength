# Hockey analytics site

- Joe is new to git. Explain git steps in plain words and show changes before pushing.
- Weekly updates based on actual results come first. No game-level forecasts for now; those cards are in `features/later/`.
- Work from the cards in `features/`, one at a time. Read the whole card and settle "Decide first" with Joe before coding. When it ships, set `status: live` and add `page:`.
- Only a card's top block reaches the site. The rest is private planning.
- hoop2vec.net is a model for how the site works. Don't copy its code, text, charts or look.
- Team logos are linked from the NHL's site (`logo` in the standings data). Don't save copies in the repo. If one fails to load, the abbreviation shows.
- Public data only, nothing from work. No automated MoneyPuck downloads without its permission.
- Results vs. expected (xG Pythagorean) is the home page. Goal difference is not a headline metric.
- Every tab needs a section on the Methods page before it ships.
- Never use the ÷ sign. Write formulas with the `formula` helpers in `build.py`, as stacked fractions.
- Never show a model number without a test against a simple baseline.
- Before committing: `python build.py`. Colors and type live in `static/site.css`, the name in `site.toml`.
- Its own site with shared touches: fonts, background, menu and pills follow the portfolio's `custom.scss`. The rink and its red and blue are ours. Don't add the portfolio's teal.
- There is no Games tab. Joe doesn't want one.
- Articles are Joe's own writing and storytelling, grouped by season and filtered by recurring themes. Don't write article text for him: proofread, check numbers and facts, find related work, and ask questions. Suggest edits one at a time and keep his wording. Never publish invented quotes, scenes or facts. The Articles page tells readers AI is used mostly to proofread, so keep that true.
- Before Joe publishes an article, or before building any analysis page, search for published work on the same or a similar topic. Tell Joe what you found, including anything that already answers the question, and credit it under "Related work". Open each source before describing it. Never claim to be first.
