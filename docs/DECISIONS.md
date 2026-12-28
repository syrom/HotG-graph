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
18. **Season 9 was read by Perplexity Computer, not by the extraction model.** The model service completed one section of episode 164 and then refused further calls for lack of credit. Perplexity Computer read the other sections and wrote the notes in `seasons/09/notes/`. `model` and `section_models` in each extraction file name the source. The program checks every quote against the transcript.
19. **Names in season 9 were merged by hand.** The program joins only identical names, and `overrides.json` holds the rest. Different wordings of one fact, often from different episodes, are joined with `same_relation`.
20. **Clear slips in the podcast are corrected.** The quotes stay as spoken. See the lists below.
21. **Season 6 was made like season 9.** The model service again refused calls for lack of credit, so Perplexity Computer read all 19 episodes. Points 18 and 19 apply, with the notes in `seasons/06/notes/`.
22. **Very long paragraphs are split.** Episode 113 has a paragraph of 3,343 words that also thanks supporters, so point 12 would have removed most of the episode. `corpus.py` cuts paragraphs over 500 words at sentence ends before it filters. Seasons 8 and 9 have no paragraph that long.

## Judgements in season 6

Conflicts and open points:

| Subject | In the podcast | In the graph |
|---|---|---|
| Olaf yard in Novgorod | 111 corrects the origin of the name given in 109 | named after Olaf II of Norway |
| Embargo against Norway | 1284 (113), 1285 (126) | 1284 to 1285 |
| Crisis in Lübeck | 1405 to 1416 (121), 1406 to 1418 (122) | 1405 to 1418 |
| Reply of the League to Edward IV | 1468 (109), 1469 (118, 119), once 1479 (118) | 1469 |
| Luther at the Diet of Worms | 1522 (123), 1521 is correct | no year |
| Sack of Antwerp | 1576, once 1574 (125) | 1576 |
| Bernd Pal | born 1437, but "32" in 1477 (119) | born 1437 |
| Albrecht II of Mecklenburg | still active in 1389 (118), historically died in 1379 | as in the podcast |
| Klaus Störtebecker | beheaded in 1401 by legend, active until 1413 (118) | active 1400 to 1413, the execution marked as legend |
| Barbarossa's charter for Hamburg, 1189 | a forgery | described as such |

Assumed to be the same: "Eric Ploughpenny" (110) and Eric IV of Denmark (115), "Hans Benecke" (127) and Paul Beneke (118), Livonian Sword Brothers and Livonian Brothers of the Sword, "Council of the Realm" (124) and the Danish royal council, "St. Mary of the Germans" (109) and St. Mary's Church in Visby (118). "Hartwich" (110) and "Hartwig" (126) of Stade are one entry, because the podcast treats them as one man. Historically, two archbishops of that name are mixed.

Some names and years are not in the transcripts and were supplied from general knowledge: Louis II of Flanders (117), Count's Feud (124), Buddenbrook House (124), Altarpiece of Kalanti (127), the start of the Danish-Hanseatic War in 1426 (the podcast gives its length and end), and descriptive names for other events. The Wendish Monetary Union is dated 1370, because it was formed "immediately after" the Peace of Stralsund. The coup in Bremen is dated 1366, because it followed the uprising of September 1365.

## Judgements in season 9

Corrected slips:

| Episode | Podcast | Recorded as |
|---|---|---|
| 164 | Hussite Revolt from 1415 | 1419 to 1437 |
| 165 | Benedict XIII, for the pope in Rome | Boniface IX |
| 166 | Boniface escaped to Provence | Benedict XIII |
| 166 | John XXII, in 1413 | John XXIII |
| 166 | Clement V | Clement VI |
| 182 | Sigismund died in 1347 | 1437 |

Conflicts and open points:

- The death of Elisabeth of Bosnia is given as 1387 (episode 169) and 1386 (184). 1387 is kept.
- The marriage of Elisabeth of Luxemburg and Albrecht V is given as 1421 (179) and 1422 (184).
- The year of Barbara of Cilli's wedding is left open, because the podcast calls it unclear. Her alleged affairs are marked as rumours.

Assumed to be the same: "John Lakfi" (184) and Istvan Lackfi (169), "Baron Rosenberg" (176) and Ulrich of Rosenberg, Duchy of Sachsen-Wittenberg and Electorate of Saxony, County and Duchy of Luxemburg. Usti near Tabor (178) and Aussig, also called Usti (182), are kept apart.

Some names are not in the transcripts and were supplied from general knowledge: Ladislaus the Posthumous, Elisabeth of Pomerania, Decree of Kutná Hora, Frederick III of Hohenzollern, Battle of Sudomer, Defence of Rheden Castle and Battle of Nekmer. "War of the Seven Saints" is shown as War of the Eight Saints.

## Quality checks for season 8

| Check | Result |
|---|---|
| Entities, section ep144-1 | precision 0.81, recall 0.91, F1 0.85 |
| Entities, section ep160-1 | precision 1.00, recall 0.84, F1 0.91 |
| Relations found, ep144-1 and ep160-1 | 0.68 and 0.56 |
| 60 random relations read against the transcripts | 59 supported, 1 wrong and removed |
| Extracted years found literally in the episode | 573 of 608; the other 35 were worked out from the wording |

An AI assistant labelled the test set, before seeing the model output for those sections, and read the 60 relations. Two sections are a small sample, and no historian has reviewed the results.

## Quality checks for season 6

| Check | Result |
|---|---|
| Quotes found in the transcript | all; the notes step rejects others |
| 60 random relations read against the transcripts | all supported, a few loosely worded |
| Entities and relations missed | not measured, no test set |

As for season 9, this is Perplexity Computer checking its own work, and no historian has reviewed the results.

## Quality checks for season 9

| Check | Result |
|---|---|
| Quotes found in the transcript | all; the notes step rejects others |
| 60 random relations read against the transcripts | all supported, a few loosely worded |
| Entities and relations missed | not measured, no test set |

Perplexity Computer read the 60 relations, which are its own work, so this is not an independent check. No historian has reviewed the results.
