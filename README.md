# HotG-graph

A browsable knowledge graph of the [History of the Germans](https://historyofthegermans.com) podcast by Dirk Hoffmann-Becking. It turns episode transcripts into people, organizations, places, events and artifacts, and the relations between them. Every relation carries a short quote from the episode it came from.

Each season is its own graph, because each covers a fairly closed period or subject. Eleven seasons are done:

| Season | Episodes | Entities | Relations |
|---|---|---|---|
| 1, "The Ottonian Emperors (919-1024 AD)" | 1 to 20 | 677 | 1,545 |
| 2, "The Salians and the Investiture Controversy (1024-1125)" | 22 to 42 | 803 | 1,639 |
| 3, "Frederick Barbarossa and the Early Hohenstaufen (1125-1194)" | 43 to 67 | 943 | 2,018 |
| 4, "Friedrich II and the Late Hohenstaufen (1190-1258)" | 70 to 93 | 924 | 1,887 |
| 5, "Saxony and Eastern Expansion (772-1400)" | 95 to 108 | 752 | 1,418 |
| 6, "The Hanseatic League (1143-1669)" | 109 to 127 | 637 | 1,301 |
| 7, "The Teutonic Knights (1190-1525)" | 128 to 137 | 412 | 830 |
| 8, "From the Interregnum to the Golden Bull (1250-1356)" | 138 to 163 | 960 | 2,125 |
| 9, "The Council of Constance and the Hussite Revolt (1356-1437)" | 164 to 184 | 859 | 1,613 |
| 10, "The Holy Roman Empire in the 15th Century" | 185 to 202 | 824 | 1,442 |
| 11, "The Fall and Rise of the House of Habsburg" | 203 to 237 | 908 | 1,703 |

Season 8 was extracted by a model, seasons 1, 2, 3, 4, 5, 6, 7, 9, 10 and 11 were read by Perplexity Computer, so the counts are not directly comparable. See [Known limits](#known-limits).

## Results

| File in `seasons/01/` to `seasons/11/` | Content |
|---|---|
| `hotg-season-NN.html` | Interactive viewer in one file. Open it in any browser, no server needed. |
| `hotg-season-NN.json` | The graph in [JSON Graph Format v2](https://jsongraphformat.info), described in [docs/DATA_MODEL.md](docs/DATA_MODEL.md) |
| `hotg-season-NN.png` | Printable overview of the best-connected entities (matplotlib) |

In the viewer you can:

- search by name or alias, and open any entry to see its dates, episodes and quoted relations
- filter by type, episode, years, number of connections and kind of link
- find the shortest path between two entries, and leave out an entry to get another route
- play the timeline to watch the graph grow year by year; entries without a year are not shown there

## Add a season

A season needs two links: its first and its last episode.

```bash
python -m hotg_graph.new_season --first URL_OF_FIRST_EPISODE --last URL_OF_LAST_EPISODE
python -m hotg_graph.pipeline --season 12 --no-profile
```

The first command reads the season number and title from the website and writes, for season 12, `seasons/12/season.json`. Edit that file to change the source. The second builds the graph and needs model access (see below).

Then check the merged names in the folder's `registry.json`, put corrections in its `overrides.json`, and run the pipeline again with `--from resolve`.

### Without model access

Seasons 1, 2, 3, 4, 5, 6, 7, 9, 10 and 11 were built without the paid model steps, apart from one section of episode 164. Someone reads the transcripts and writes notes in `seasons/NN/notes/`, one line per fact. The format is described at the top of `src/hotg_graph/notes.py`. Set `"name_merging": "manual"` in `season.json`, then:

```bash
python -m hotg_graph.pipeline --season 9 --only corpus
python -m hotg_graph.notes --season 9
python -m hotg_graph.pipeline --season 9 --from resolve --no-profile
```

The notes step rejects an episode if a quote is not in its transcript. Different names for the same entity must then be joined in `overrides.json`.

### What a season folder holds

| File | Content |
|---|---|
| `season.json` | Input: number, title, subject for the prompts, first and last link |
| `overrides.json` | Hand corrections |
| `gold.json` | Optional test set; without it the quality check is skipped |
| `notes/` | Optional reading notes, used instead of the model |
| `extractions/` | Extracted facts per episode, from the model or the notes |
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
| notes | `notes.py` | Replaces extract: turns reading notes into the same records and checks every quote (run separately) | no |
| resolve | `resolve.py` | Merges name variants, then applies `overrides.json` | only for names not merged before, never with `"name_merging": "manual"` |
| build | `build.py` | Checks quotes, consolidates dates and episode lists, builds the networkx graph (runs as part of profile and export) | no |
| profile | `profile.py` | Writes one summary per entity (optional, not yet run) | yes |
| evaluate | `evaluate.py` | Compares sections with `gold.json` | no |
| export | `export.py` | Writes the JSON, the PNG and the viewer | no |

Model calls need `ANTHROPIC_API_KEY`. Seasons 1 to 11 can be rebuilt without it, because their extracted data is stored here:

```bash
python -m hotg_graph.pipeline --season 8 --no-profile
```

## Known limits

### Season 1

- Perplexity Computer read the transcripts and merged the names. There is no test set, so the number of missing relations is unknown. Season 8's scores do not apply.
- No historian has reviewed it.
- 71 entries have no year. 14 people have both birth and death years, some of them calculated from ages in the podcast.
- Five small groups have no link to the rest: the Vikings with England and Normandy, Denmark with its kings, the Medieval Warm Period with Northern Europe, Emperor Christopher Lekapenos with Bulgaria, and the Teutones with Gaius Marius. All other entries form one connected graph.
- Episode 20 is about how later ages saw the Ottonians. Its historians, politicians and states of the 19th and 20th centuries are part of the graph, so the timeline runs to 1990.
- Clear slips in the podcast were corrected, and several uncertain points were kept. [docs/DECISIONS.md](docs/DECISIONS.md) lists them.

### Season 2

- Perplexity Computer read the transcripts and merged the names. There is no test set, so the number of missing relations is unknown. Season 8's scores do not apply.
- No historian has reviewed it.
- 115 entries have no year. 4 people have both birth and death years.
- Five small groups have no link to the rest: Emperor Frederick II with Conradin and Enzo of Sardinia, Saint Romuald with Vallombrosa Abbey, Ambrose of Milan with Theodosius I, Emperor Constantine I with Pope Sylvester I, and Saint Peter with Simon the Sorcerer. All other entries form one connected graph.
- 24 people, places and events that the podcast only mentions in passing were left out.
- Clear slips in the podcast were corrected, and several uncertain points were kept. [docs/DECISIONS.md](docs/DECISIONS.md) lists them.

### Season 3

- Perplexity Computer read the transcripts and merged the names. There is no test set, so the number of missing relations is unknown. Season 8's scores do not apply.
- No historian has reviewed it.
- 175 entries have no year. 7 people have both birth and death years, some of them calculated from ages in the podcast.
- Two pairs of entries have no link to the rest: Rudolf of Rheinfelden with the assembly of Forchheim, and the House of Schauenburg with Holstein. All other entries form one connected graph.
- Episode 66 is about the afterlife of the Barbarossa myth, so the graph also holds people and events of the 19th to 21st centuries.
- One detail is missing: that Henry the Lion went to Jerusalem in 1172 rather than help prepare a new Italian campaign (episode 62). The pilgrimage itself is in the graph. The paragraph mentions Patreon in passing, and such paragraphs are left out.
- Clear slips in the podcast were corrected, and several uncertain points were kept. [docs/DECISIONS.md](docs/DECISIONS.md) lists them.

### Season 4

- Perplexity Computer read the transcripts and merged the names. There is no test set, so the number of missing relations is unknown. Season 8's scores do not apply.
- No historian has reviewed it.
- 172 entries have no year. 10 people have both birth and death years, some of them calculated from ages in the podcast.
- The Hanseatic League is only mentioned in passing and has no relation. All other entries form one connected graph.
- Two passages are missing: the history of the Codex Manesse (episode 84) and the reburial of Saint Elisabeth with Konrad von Marburg (episode 82). They share a paragraph with a word of thanks to supporters, and such paragraphs are left out.
- Clear slips in the podcast were corrected, and several uncertain points were kept. [docs/DECISIONS.md](docs/DECISIONS.md) lists them.

### Season 5

- Perplexity Computer read the transcripts and merged the names. There is no test set, so the number of missing relations is unknown. Season 8's scores do not apply.
- No historian has reviewed it.
- 194 entries have no year. 4 people have both birth and death years, some of them calculated from ages in the podcast.
- Every entry has a relation, but two small groups (five entries) are not linked to the main graph.
- Henry the Lion's crusade of 1172 (episode 108) is missing. The podcast tells it in the same paragraph as a request for support, and such paragraphs are left out.
- Clear slips in the podcast were corrected, and several uncertain points were kept. [docs/DECISIONS.md](docs/DECISIONS.md) lists them.

### Season 6

- Perplexity Computer read the transcripts and merged the names. There is no test set, so the number of missing relations is unknown. Season 8's scores do not apply.
- No historian has reviewed it.
- 232 entries have no year. Only 4 people have both birth and death years.
- 4 entries have no relation.
- The podcast is unsure or contradicts itself on some points. [docs/DECISIONS.md](docs/DECISIONS.md) lists them.

### Season 7

- Perplexity Computer read the transcripts and merged the names. There is no test set, so the number of missing relations is unknown. Season 8's scores do not apply.
- No historian has reviewed it.
- 125 entries have no year. No person has both birth and death years.
- 3 entries have no relation.
- Three clear slips in the podcast were corrected, and several uncertain points were kept. [docs/DECISIONS.md](docs/DECISIONS.md) lists them.

### Season 8

- Some relations are missing. In the two test sections, the graph found 68% and 56% of the expected relations. Entities scored F1 0.85 and 0.91.
- An AI assistant labelled that test set and hand-checked the merges. No historian has reviewed either.
- Dates come only from the transcripts. 423 entries have no year, and only 7 people have both birth and death years.
- 97 entries have no relation. The viewer hides them by default, but search finds them.

### Season 9

- Perplexity Computer read the transcripts and merged the names. There is no test set, so the number of missing relations is unknown. Season 8's scores do not apply.
- No historian has reviewed it.
- 340 entries have no year. 8 people have both birth and death years.
- 30 entries have no relation.
- Clear slips in the podcast, such as a wrong pope number, were corrected. [docs/DECISIONS.md](docs/DECISIONS.md) lists them.

### Season 10

- Perplexity Computer read the transcripts and merged the names. There is no test set, so the number of missing relations is unknown. Season 8's scores do not apply.
- No historian has reviewed it.
- 278 entries have no year. 12 people have both birth and death years, some of them calculated from ages.
- Every entry has a relation, but 15 small groups are not linked to the main graph. Several episodes are digressions, for example on map making.
- Clear slips in the podcast were corrected, and several uncertain points were kept. [docs/DECISIONS.md](docs/DECISIONS.md) lists them.

[docs/DECISIONS.md](docs/DECISIONS.md) explains the main choices.

### Season 11

- Perplexity Computer read the transcripts and merged the names. There is no test set, so the number of missing relations is unknown. Season 8's scores do not apply.
- No historian has reviewed it.
- 209 entries have no year. 22 people have both birth and death years, some of them calculated from ages in the podcast.
- 20 entries have no relation.
- Clear slips in the podcast, such as a wrong duke number, were corrected. [docs/DECISIONS.md](docs/DECISIONS.md) lists them.

## Tests

```bash
python -m pytest
playwright install chromium && python tests/viewer_check.py 8 /tmp/shots
```

## Rights

The podcast and its transcripts belong to their author. This repository holds extracted facts and short quotes with links to the episodes, not the transcripts. D3 and the Alegreya fonts are bundled under the licences in `viewer/vendor/`.
