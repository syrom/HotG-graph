# Data model

Each season has one file, for example `seasons/08/hotg-season-08.json`. It follows JSON Graph Format v2: `graph.nodes` is an object keyed by id, `graph.edges` is a list, and project fields sit under `metadata`.

## Graph

`graph.metadata.seasons` is a list with one entry: the season with its title and episodes (number, title, URL, publication date). A page that holds two episodes, such as 166/167, is stored under the first number, with the second in `episode_to`.

## Nodes

The id is `type:slug`, for example `person:cola-di-rienzi`. It stays the same when the season is rebuilt. Ids are unique within a season. The same name usually gives the same id in another season, but that is not checked.

| Field in `metadata` | Meaning |
|---|---|
| `type` | PERSON, ORGANIZATION, LOCATION, EVENT or ARTIFACT |
| `description` | The most detailed extracted note |
| `notes` | Every extracted note with its episode |
| `aliases` | Other names used in the podcast |
| `dates` | See below |
| `appearances` | List of `season`, `episode` and `source`: `extracted` (found while reading the episode, by the model or in the notes) or `text_match` (an unambiguous name found in the transcript) |
| `mentions` | Number of sections in which the entity was extracted. Seasons 1, 2, 3, 4, 5, 6, 7, 9, 10 and 11 were read by whole episode, except 164, so their numbers are lower |
| `connections` | Number of distinct linked entities |
| `x`, `y` | Layout position |

### Dates

All dates are whole years. `birth` and `death` are used for people, `start` and `end` for every type. Unknown values are `null`. `display` is the text shown to readers, and `calculated` lists years worked out from wording such as "ten years later".

| `basis` | Meaning |
|---|---|
| `lifespan` | Birth and death are known |
| `partial_lifespan` | Only one of them is known |
| `appears` | Person: the years in which they appear in the story |
| `event` | Event: the year or years it took place |
| `narrative` | Other types: the years in which they appear in the story |
| `inferred_from_events` | Estimated from linked events, shown with "c." |
| `unknown` | The transcripts give no year |

## Edges

| Field | Meaning |
|---|---|
| `source`, `target` | Node ids |
| `relation` | Short past-tense phrase, for example "was parent of" |
| `directed` | False for symmetric relations such as marriage |
| `metadata.category` | family, rule_and_office, conflict, alliance_and_politics, church, participation, place, membership, creation or other |
| `metadata.start_year`, `end_year` | Years of the relation, if stated. If the podcast gives only the end ("until 1247") or only the start, both fields hold that one year |
| `metadata.evidence` | List of `season`, `episode`, `paragraph` and verbatim `quote` |

## Corrections in a season's `overrides.json`

Mention corrections come first, then split, merge, rename and drop, in that order.

| Key | Use |
|---|---|
| `retype` | Set the entity type of a name |
| `mention` | One name means someone else in one episode |
| `split` | Take names out of a wrong merge |
| `merge` | Join entities that are the same |
| `rename` | Change the display name |
| `drop` | Remove an entity |
| `same_relation` | Join different wordings of one fact: `source`, `predicate` and `target` to keep, and `also`, the list of other wordings between the same two entities, in either direction |
| `drop_relations` | Remove a wrong relation |
| `dates` | Set or clear dates |
