# Decisions

Where this project differs from the suggested path or the cookbook guide, and why.

1. **Interactive viewer in addition to matplotlib.** Matplotlib gives a fixed picture, which cannot be browsed or filtered. networkx holds the model and computes the layout, matplotlib draws the overview, and a single HTML file provides browsing.
2. **Claude Sonnet instead of Haiku for extraction.** A pilot on episode 143 compared both, and Sonnet was chosen. The model is set by `HOTG_EXTRACTION_MODEL`.
3. **Episodes are split into sections of about 1,500 words.** Whole episodes are too long to extract in detail.
4. **Every relation needs a verbatim quote.** Relations whose quote is not in the transcript are dropped (8 of 2,334). This makes each claim checkable.
5. **Dates come only from the transcripts.** Calculated, estimated and corrected years are marked or listed in `overrides.json`. The Battle of Sempach is set to 1386 because the podcast's "70 years later" gives 1385. People without life dates show the years in which they appear.
6. **Hand corrections on top of model merging.** The model merged some distinct entities, such as the Dominicans and Franciscans. Corrections live in one file per season and are applied again on every run.
7. **Rule-based descriptions for now.** The model-written summary step exists but has not been run or tested, because model credit ran out. Descriptions are the most detailed extracted note instead.
8. **Episode lists combine two sources.** Model mentions are complemented by a text search for unambiguous names, and each entry says which source it has.
9. **Inverse relations are folded.** "Was son of" and "was father of" become one "was parent of" edge, so family links are not counted twice.
10. **One graph per season.** Each season covers a fairly closed period or subject, and a single graph would be overloaded. Every season has its own folder, registry and corrections. The cost is that an entry lists only the episodes of its own season.
11. **JSON Graph Format v2 for export.** It is an open format with a published schema and holds nested evidence. The tests validate against that schema.
12. **No transcripts in the repository.** They are third-party text. Paragraphs thanking supporters are removed before extraction.
13. **Two links define a season.** The website's own season label supplies the number, title and list of pages. Dates cannot give the order, because the site re-posted many early episodes in 2026, so episode numbers do.
14. **Stored episodes are not extracted again.** A rerun costs model calls only for new episodes, unless `--redo` is given.
15. **Shortest path avoids hubs.** Among equally short paths, the one through less-connected entries is shown, because a shared link to the Holy Roman Empire says little. Only links that pass the filters count.
16. **Timeline range.** It covers the shortest span that holds 85% of the dated events, so a few far-off dates do not stretch it. The year filter overrides it. Entries fade three years after their last known year.
17. **No family tree for now.** The transcripts give too few family links, and the main dynasties are easy to look up elsewhere.

## Quality checks for season 8

| Check | Result |
|---|---|
| Entities, section ep144-1 | precision 0.81, recall 0.91, F1 0.85 |
| Entities, section ep160-1 | precision 1.00, recall 0.84, F1 0.91 |
| Relations found, ep144-1 and ep160-1 | 0.68 and 0.56 |
| 60 random relations read against the transcripts | 59 supported, 1 wrong and removed |
| Extracted years found literally in the episode | 573 of 608; the other 35 were worked out from the wording |

An AI assistant labelled the test set, before seeing the model output for those sections, and read the 60 relations. Two sections are a small sample, and no historian has reviewed the results.
