# Working on this repository

- Never push to `main`. Use a feature branch and a pull request, and merge only with the owner's explicit approval.
- Update README.md and `docs/` in the same change as the code. Track open work in GitHub Issues.
- Do not commit transcripts. `seasons/*/corpus/` and `seasons/*/logs/` are ignored on purpose.
- Do not edit generated files by hand: `registry.json`, `stats.json`, `evaluation.json` and `hotg-season-*` in a season folder. Change the code or the season's `overrides.json` and rebuild.
- Where a season has `notes/`, change the notes and run `python -m hotg_graph.notes`, not the files in `extractions/`.
- `"name_merging": "manual"` in `season.json` keeps `resolve` from calling the model. Seasons 5, 6, 7, 9, 10 and 11 use it.
- Do not delete a `registry.json`. It keeps entity ids stable and avoids paying for merges again.
- `--redo` extracts stored episodes again and pays again.
- `extract`, `profile`, `query ask` and new names in `resolve` call a paid model. Everything else is free.
- One season is one graph. Seasons share code but no data, and a new season must not need a code change.
- Season and episode are always data, never constants. Read the episode number from the page header.
- The viewer title is "History of the Germans - Season N Graph" (`page_title` in `export.py`).
- `shortest_path` in `query.py` and `route` in `viewer.js` follow the same rule. Change them together.
- Entity types are fixed: PERSON, ORGANIZATION, LOCATION, EVENT, ARTIFACT.
- After a change, run `python -m hotg_graph.pipeline --season N --from resolve --no-profile` and `python tests/viewer_check.py N /tmp/shots` for each finished season (5, 6, 7, 8, 9, 10 and 11), then `python -m pytest`, and look at the screenshots.

`HOTG_LLM_BACKEND` selects the model access: `anthropic` (default, needs `ANTHROPIC_API_KEY`) or `pplx` (Perplexity Computer sandbox only). `HOTG_CONCURRENCY` sets how many calls run at once (default 8).
