# Working on this repository

- Never push to `main`. Use a feature branch and a pull request, and merge only with the owner's explicit approval.
- Update README.md and `docs/` in the same change as the code. Track open work in GitHub Issues.
- Do not commit transcripts. `data/corpus/` and `data/logs/` are ignored on purpose.
- Do not edit generated files by hand: `data/resolution/registry.json`, `data/graph/*`, `data/evaluation.json`, `dist/index.html`. Change the code or `config/overrides.json` and rebuild.
- Do not delete `data/resolution/registry.json`. It keeps entity ids stable and avoids paying for merges again.
- `extract`, `profile`, `query ask` and new names in `resolve` call a paid model. Everything else is free.
- Season and episode are always data, never constants. Read the episode number from the page header.
- Entity types are fixed: PERSON, ORGANIZATION, LOCATION, EVENT, ARTIFACT.
- After a change, run `python -m hotg_graph.pipeline --from resolve --no-profile`, `python -m pytest` and `python tests/viewer_check.py /tmp/shots`, and look at the screenshots.

`HOTG_LLM_BACKEND` selects the model access: `anthropic` (default, needs `ANTHROPIC_API_KEY`) or `pplx` (Perplexity Computer sandbox only).
