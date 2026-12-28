# HotG-graph

A browsable knowledge graph of the [History of the Germans](https://historyofthegermans.com) podcast by Dirk Hoffmann-Becking. It turns episode transcripts into people, organizations, places, events and artifacts, and the relations between them. Every relation carries a short quote from the episode it came from.

Each season is its own graph, because each covers a fairly closed period or subject. Season 8, "From the Interregnum to the Golden Bull (1250-1356)", is done: episodes 138 to 163, 960 entities and 2,125 relations.

## Results

| File in `seasons/08/` | Content |
|---|---|
| `hotg-season-08.html` | Interactive viewer in one file. Open it in any browser, no server needed. |
| `hotg-season-08.json` | The graph in [JSON Graph Format v2](https://jsongraphformat.info), described in [docs/DATA_MODEL.md](docs/DATA_MODEL.md) |
| `hotg-season-08.png` | Printable overview of the best-connected entities (matplotlib) |

In the viewer you can:

- search by name or alias, and open any entry to see its dates, episodes and quoted relations
- filter by type, episode, years, number of connections and kind of link
- find the shortest path between two entries, and leave out an entry to get another route
- play the timeline to watch the graph grow year by year; entries without a year are not shown there

## Add a season

A season needs two links: its first and its last episode.

```bash
python -m hotg_graph.new_season --first URL_OF_FIRST_EPISODE --last URL_OF_LAST_EPISODE
python -m hotg_graph.pipeline --season 9 --no-profile
```

The first command reads the season number and title from the website and writes `seasons/09/season.json`. Edit that file to change the source. The second builds the graph and needs model access (see below).

Then check the merged names in `seasons/09/registry.json`, put corrections in `seasons/09/overrides.json`, and run the pipeline again with `--from resolve`.

Season 8 is the only complete run. Reading the transcripts has also been tried with season 9, but no model step has.

### What a season folder holds

| File | Content |
|---|---|
| `season.json` | Input: number, title, subject for the prompts, first and last link |
| `overrides.json` | Hand corrections |
| `gold.json` | Optional test set; without it the quality check is skipped |
| `extractions/` | Model output per episode |
| `registry.json` | Merged names with stable ids |
| `hotg-season-NN.*` | Results |
| `evaluation.json`, `stats.json` | Quality and counts |
| `corpus/`, `logs/` | Transcripts and model logs, not stored in git |

## Use the graph in Python

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
python -m hotg_graph.query 8 find "karl iv"
python -m hotg_graph.query 8 links "Karl IV"
python -m hotg_graph.query 8 path "Karl IV" "Pope Boniface VIII" --avoid "Holy Roman Empire"
```

```python
from hotg_graph.export import from_jgf
from hotg_graph.paths import Season
G = from_jgf(Season(8).graph)   # networkx MultiDiGraph
```

## Run the pipeline

The steps follow the [Claude Cookbook knowledge graph guide](https://github.com/anthropics/claude-cookbooks/tree/main/capabilities/knowledge_graph).

| Step | Module | What it does | Model calls |
|---|---|---|---|
| corpus | `corpus.py` | Lists the season's episodes, reads the number from each page header, stores the text | no |
| extract | `extract.py` | Extracts typed entities, relations, years and quotes per section | yes, for episodes without a stored result |
| resolve | `resolve.py` | Merges name variants, then applies `overrides.json` | only for names not merged before |
| build | `build.py` | Checks quotes, consolidates dates and episode lists, builds the networkx graph (runs as part of profile and export) | no |
| profile | `profile.py` | Writes one summary per entity (optional, not yet run) | yes |
| evaluate | `evaluate.py` | Compares sections with `gold.json` | no |
| export | `export.py` | Writes the JSON, the PNG and the viewer | no |

Model calls need `ANTHROPIC_API_KEY`. Season 8 can be rebuilt without it, because its extracted data is stored here:

```bash
python -m hotg_graph.pipeline --season 8 --no-profile
```

## Known limits

These figures are for season 8.

- Some relations are missing. In the two test sections, the graph found 68% and 56% of the expected relations. Entities scored F1 0.85 and 0.91.
- An AI assistant labelled that test set and hand-checked the merges. No historian has reviewed either.
- Dates come only from the transcripts. 423 entries have no year, and only 7 people have both birth and death years.
- 97 entries have no relation. The viewer hides them by default, but search finds them.

[docs/DECISIONS.md](docs/DECISIONS.md) explains the main choices.

## Tests

```bash
python -m pytest
playwright install chromium && python tests/viewer_check.py 8 /tmp/shots
```

## Rights

The podcast and its transcripts belong to their author. This repository holds extracted facts and short quotes with links to the episodes, not the transcripts. D3 and the Alegreya fonts are bundled under the licences in `viewer/vendor/`.
