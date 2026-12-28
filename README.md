# HotG-graph

A browsable knowledge graph of the [History of the Germans](https://historyofthegermans.com) podcast by Dirk Hoffmann-Becking. It turns episode transcripts into people, organizations, places, events and artifacts, and the relations between them. Every relation carries a short quote from the episode it came from.

The first run covers season 8, "From the Interregnum to the Golden Bull (1250-1356)", episodes 138 to 163: 960 entities and 2,125 relations.

## Results

| File | Content |
|---|---|
| `dist/index.html` | Interactive viewer in one file. Open it in any browser, no server needed. |
| `data/graph/hotg-graph.json` | The graph in [JSON Graph Format v2](https://jsongraphformat.info), described in [docs/DATA_MODEL.md](docs/DATA_MODEL.md) |
| `data/graph/hotg-graph-overview.png` | Printable overview of the best-connected entities (matplotlib) |

In the viewer you can search by name or alias, filter by type, episode, years, number of connections and kind of link, and open any entry to see its dates, episodes and quoted relations.

## Use the graph in Python

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
python -m hotg_graph.query find "karl iv"
python -m hotg_graph.query links "Karl IV"
python -m hotg_graph.query path "Karl IV" "Pope Boniface VIII"
```

```python
from hotg_graph.export import from_jgf
from hotg_graph.paths import GRAPH
G = from_jgf(GRAPH / "hotg-graph.json")   # networkx MultiDiGraph
```

## Run the pipeline

The steps follow the [Claude Cookbook knowledge graph guide](https://github.com/anthropics/claude-cookbooks/tree/main/capabilities/knowledge_graph).

| Step | Module | What it does | Model calls |
|---|---|---|---|
| corpus | `corpus.py` | Finds a season's episodes, reads the number from each page header, stores the text | no |
| extract | `extract.py` | Extracts typed entities, relations, years and quotes per section | yes |
| resolve | `resolve.py` | Merges name variants, then applies `config/overrides.json` | only for names not merged before |
| build | `build.py` | Checks quotes, consolidates dates and episode lists, builds the networkx graph (runs as part of profile and export) | no |
| profile | `profile.py` | Writes one summary per entity (optional, not yet run) | yes |
| evaluate | `evaluate.py` | Compares two sections with `data/gold.json` | no |
| export | `export.py` | Writes the JSON, the PNG and the viewer | no |

Transcripts are not stored here, so read them first. The extracted data is stored, so the rest needs no model:

```bash
python -m hotg_graph.pipeline --only corpus --season 8
python -m hotg_graph.pipeline --from resolve --no-profile
```

A full run needs `ANTHROPIC_API_KEY`:

```bash
python -m hotg_graph.pipeline --season 8 --no-profile
```

### Add another season

1. Add the season to `config/seasons.json` with its title, website category and first and last episode.
2. Run `python -m hotg_graph.pipeline --season 9 --no-profile`.
3. Check the merged names in `data/resolution/registry.json` and put corrections in `config/overrides.json`.

Existing ids stay the same, and dates and episode lists are updated across all seasons. Only season 8 has been run so far.

## Known limits

- Some relations are missing. In the two test sections, the graph found 68% and 56% of the expected relations. Entities scored F1 0.85 and 0.91.
- An AI assistant labelled that test set and hand-checked the merges. No historian has reviewed either.
- Dates come only from the transcripts. 423 entries have no year, and only 7 people have both birth and death years.
- 97 entries have no relation. The viewer hides them by default, but search finds them.

[docs/DECISIONS.md](docs/DECISIONS.md) explains the main choices.

## Tests

```bash
python -m pytest
playwright install chromium && python tests/viewer_check.py /tmp/shots
```

## Rights

The podcast and its transcripts belong to their author. This repository holds extracted facts and short quotes with links to the episodes, not the transcripts. D3 and the Alegreya fonts are bundled under the licences in `viewer/vendor/`.
