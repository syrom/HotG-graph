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
23. **Season 7 was made like seasons 6 and 9.** The model service refused a test call for lack of credit, so Perplexity Computer read all 10 episodes. Points 18 to 20 apply, with the notes in `seasons/07/notes/`.
24. **Season 10 was made like seasons 6, 7 and 9.** The model service again refused a test call for lack of credit, so Perplexity Computer read all 18 episodes. Points 18 to 20 apply, with the notes in `seasons/10/notes/`.
25. **Season 11 was made like seasons 6, 7, 9 and 10.** The model service again refused a test call for lack of credit, so Perplexity Computer read all 35 episodes. Points 18 to 20 apply, with the notes in `seasons/11/notes/`.
26. **An empty entry under `dates` in `overrides.json` means "no year".** Entries without a year borrow the years of the events they are linked to, which would date a modern historian to the war he wrote about. The empty entry now also stops that borrowing.
27. **Season 5 was made like seasons 6, 7, 9, 10 and 11.** The model service again refused a test call for lack of credit, so Perplexity Computer read all 14 episodes. Points 18 to 20 apply, with the notes in `seasons/05/notes/`.
28. **Season 4 was made like seasons 5, 6, 7, 9, 10 and 11.** The paid model service had refused every test call for these seasons for lack of credit, so Perplexity Computer read all 24 episodes. Points 18 to 20 apply, with the notes in `seasons/04/notes/`.

29. **Season 3 was made like seasons 4, 5, 6, 7, 9, 10 and 11.** Perplexity Computer read all 25 episodes. The model service was not tried again. Points 18 to 20 apply, with the notes in `seasons/03/notes/`.

30. **Season 2 was made like seasons 3, 4, 5, 6, 7, 9, 10 and 11.** Perplexity Computer read all 21 episodes. The model service was not tried again. Points 18 to 20 apply, with the notes in `seasons/02/notes/`.
31. **The legend of the overview image moves to the first free corner.** In season 2 it covered an entry in the upper left. The other seasons keep it where it was.

32. **Season 1 was made like seasons 2, 3, 4, 5, 6, 7, 9, 10 and 11.** Perplexity Computer read all 20 episodes. The model service was not tried again. Points 18 to 20 apply, with the notes in `seasons/01/notes/`.

## Judgements in season 1

The pages lie in three folders of the website: episodes 1 to 3 in `2021/05`, 4 and 5 in `2023/10`, 6 to 20 in `2026/01`. The last folder also holds episodes of other seasons. Only episodes 1 to 20 were read. The supporter filter removed one paragraph of episode 18, which only thanks supporters.

Corrected slips (the quotes stay as spoken):

| Episode | Podcast | Recorded as |
|---|---|---|
| 2 | coronation of Henry the Fowler in 918 | 919 |
| 3, 4 | "Hugh Capet" in 939 and 940 | Hugh the Great |
| 6 | battle of Birten in 938 | 939 |
| 7, 16 | "Mariucca" | Marozia |
| 7 | William of Mainz as uncle of Otto II | half-brother |
| 9 | "Bernward of Halberstadt" | Bernhard |
| 9 | Hermann Billung received in Magdeburg in 971 | 972 |
| 9 | Regensburg burned in 955 | 954, as in 5 |
| 9 | Henry of Carinthia died fighting for Otto II | Henry of Augsburg, as corrected by the podcast in 10 |
| 10 | Brun died in 962 | 965 |
| 10 | Pandulf Ironhead died in 781 | 981 |
| 10 | "Christopheros Skleros" | Constantinos, as in 8 |
| 12 | Boniface VII killed Benedict VII | John XIV, as in 11 |
| 13 | the antipope Philagathos as "John XVII" | John XVI, as corrected by the podcast in 14 |
| 14 | "count Lommo" | Otto of Lomello |
| 15 | Liudolf's rebellion in 955 | 953 to 954 |
| 15 | "Ezzelinos" | House of Ezzonen |
| 17, 18 | "Bernward of Saxony" | Bernhard I |
| 17 | St. Afra in Regensburg (paragraph 53) | Augsburg, as in paragraph 21 |
| 19 | "Bernward" and "Bernard" of Saxony, rebellion of 1021 | Bernhard II |
| 19 | "Adalbero of Utrecht", "Meinward" | Adelbold, Meinwerk |
| 19 | uprising against Otto the Great in 955 | 953 to 954 |

Not recorded, because it cannot be right as told: Richeza as wife of Boleslav the Brave (19; she married his son Mieszko II), the year 1047 for the canonization of Adelheid by Urban II (12), who became pope in 1088, the life dates 937 to 1037 for Boleslav III of Bohemia (18), and the nameless antipope of 996 (13; withdrawn in 14).

Conflicts and open points:

- Bohemia was lost under Otto I in 936 to 937 (2) or in 938 (4). The Bohemian war is shown as 938 to 950.
- Adelheid was imprisoned in 950 (4) or 951 (5). Her birth is calculated as 931 from her age.
- Theophanu was 12 in 972 (8), but 40 when she died in 991 (12). The graph has 960.
- Brun was 5 when his father died (2). This is doubtful, and no birth year was noted.
- Hugh Capet died in 995 as told (12). It is usually dated 996.
- An abbess Mathilda pleads for Henry II in 1002 (17). Matilda of Quedlinburg had died in 999, so it was probably her successor Adelheid. The graph follows the podcast.
- Odo is called the first abbot of Cluny (16), which was Berno. He is recorded as abbot.
- The siege of Trier lasted 9 years or 7 (19). The graph has 1008 to 1015. Adalbero is said to have died in 1015, but no death year was noted.
- The synod of 1014 is said to have created the schism of East and West (18). The relation only says that Henry held the synod.
- The bishopric of Merseburg was founded in 968 and again in 1004. The graph has 968 as founding year.
- The accounts of 939 differ between Widukind and Liutprand (3). The graph follows the podcast's own solution.
- "House of God" is a plan of Henry II, not a thing or a place. It is listed as an event, because no other type fits.
- Relations of later ages to the Ottonians, such as those of the Nazis to Henry the Fowler, carry the later years.
- Accusations and legends are worded as such.

Some names and years are not in the transcripts and were supplied from general knowledge:

- Names: Radim Gaudentius, Pietro II Orseolo, William I of Aquitaine, Siegfried of Augsburg, Werner of Strasbourg, Henry V of Bavaria, Irmgard of Hammerstein, and descriptive names for events, such as the Sybel-Ficker controversy.
- Years: Lothringian campaigns 923 to 925, Henry as duke of Bavaria 948, Liudolf's Italian campaign and death 956 to 957, conversion of Denmark up to 969, Archbishopric of Magdeburg and embassy of Liutprand 968, murder of Nikephoros Phokas 969, Willigis as archbishop 975, birth of Stephen of Hungary 975, Boleslav the Brave as duke 992, removal of Gunzelin and change from John XVIII to Sergius IV 1009, second foundation of Merseburg 1004, start of the siege of Trier 1008, Peace of Bautzen 1018, siege of Hammerstein Castle 1020.

## Judgements in season 2

11 of the 21 episode pages still have addresses from 2021, the others were uploaded again in January 2026 in the same folder as episodes from other seasons. The website's season 2 category holds exactly episodes 22 to 42, and only those were read. The title is the website's own. The page of episode 25 is titled only "Speyer". Episode 41 calls itself "The Duke's Rebuke" when spoken.

Corrected slips (the quotes stay as spoken):

| Episode | Podcast | Recorded as |
|---|---|---|
| 22 | Conrad the Red married to a sister of Otto the Great | son-in-law, as later in the same episode |
| 24 | Hermann of Swabia as stepbrother of Henry III | half-brother; the relation recorded is only the succession in Swabia |
| 26 | Stephen of Hungary died in 1039 (paragraph 34) | 1038, as later in the same episode |
| 28 | "Humbert of Hauteville" | Humphrey of Hauteville |
| 28 | "Sergius V", "Mariucca" | Sergius IV, Marozia |
| 29 | "ex-pope Boniface IX" | Benedict IX |
| 30, 32 | "Honorius III" | Antipope Honorius II |
| 30 | Ezzonen and Hezeliner as two families | one family |
| 31 | Thietmar's plot in 1048 | 1047, as in 27 |
| 31 | battle of Henry the Fowler in 934 | 933 |
| 32 | Gregory VII threatened Henry I of France | Philip I, as in 33 |
| 32 | Otto the Great died in 972 | 973 |
| 33 | "Lambert" of Hersfeld, "Adelheid of Savoy" | Lampert, Adelaide of Susa |
| 35 | Henry IV left Canossa in January 1078 | 1077 |
| 35 | Rainulf of Aversa raised by Nicholas II | Richard of Aversa |
| 36 | Victor III as Henry's pope | Clement III |
| 36 | sack of Rome by the Goths in 408 | 410 |
| 36 | Peace of God in 1082 | 1085 |
| 36 | "Ian Richardson", "Hildebrand of Tours" | I. S. Robinson, Hildebert of Tours |
| 36 | Berthold, former duke of Carinthia | his son, Berthold II of Zähringen |
| 37 | Bertha died five years before 1094 | 1087 |
| 39 | "king Roger of Sicily" | Count Roger I |
| 39 | Frederick I of Swabia died the year before 1105 | 1105 |
| 41 | "Welfenholz" | Battle of Welfesholz |
| 41 | wedding of Henry V and Matilda told under 1113 | 1114 |
| 42 | Otto of Freising as grandson of Henry V | not recorded, he was a grandson of Henry IV |

Not recorded, because the statement cannot be right as told: Robert Guiscard as king of Sicily (28), and Aribo losing his position in 1039 (26).

Conflicts and open points:

- The Hungarian war of Conrad II is dated 1030 (25) and 1028 to 1031 (26). The graph has 1028 to 1031.
- Conrad II stood before Milan in 1036 (25). The second Italian expedition is shown as 1036 to 1038 and the siege as 1037.
- Henry III was 11 in 1027 (23), but 39 when he died in 1056. The graph has 1017. His illness is dated 1046 (26) and 1045 (27, 29).
- Schleswig is a county (24) or a duchy (27). The graph has the county.
- Henry IV set off for Rome in 1082 (34) or 1081 (35). The sieges are shown as 1081 to 1084.
- The ban on lay investiture is told under the synod of 1074 (32) and under 1080 (35). Both are recorded.
- The Saxon War is the war of 1073 to 1075 (31, 32), but episodes 36 and 42 speak of one war of 17 years. The graph has both, as "Saxon War of Henry IV" and "Saxon Wars of 1073-1089".
- Frederick I of Swabia became duke in the account of 1077 (34), though it was 1079. No year was noted.
- Urban II is called the direct successor of Gregory VII (36), but Victor III came between.
- Prague is called an archbishopric (36), which it was not at that time. The relation is worded as said.
- Jerusalem was captured by the Arabs in 636 as told (38). It is usually dated 637 or 638.
- Godfrey of Bouillon is called crowned king (38). He is recorded as first ruler.
- The attacks led by Volkmar and by Gottschalk cannot be told apart (38), and the relation says so.
- Henry V was 21 in 1105 (40), but 39 when he died in 1125 (42). The graph has 1086.
- Adalbert of Mainz's attack on Trifels is only alleged in 41, but stated as fact in 42. The graph follows 42.
- Lampert and Bruno wrote against the king, and the podcast doubts Lampert's strict terms for Canossa. Accusations, including those of Eupraxia, are worded as accusations.
- Legends are worded as such: Duke Ernst in Grippia, the cure of Constantine, Charlemagne's banner and the sleeping emperor.
- Modern historians and mere comparisons have no year.

Some names and years are not in the transcripts and were supplied from general knowledge:

- Names: Pilgrim of Cologne, Rainier of Tuscany, Ernst I and Hermann II of Swabia, Frederick II of Upper Lothringia, Gunhilda, Spytihněv II, Baldwin V and VI of Flanders, Harald Hardrada, Hermann II of Cologne, Guido of Milan, Judith, Solomon, Conrad III of Carinthia, Henry I Count Palatine, Conrad of Pfullingen, Burchard II of Halberstadt, Werner of Magdeburg, Otto of Savoy, Géza I, Sancho Ramírez, Liutold of Eppenstein, Henry of Eppenstein, Alexios I, Robert II of Flanders, Robert Curthose, Coloman, Maximilla, Vladislaus I, Frederick I Archbishop of Cologne, Siegfried Count Palatine, and descriptive names for events, such as the battles of Bar, Mellrichstadt, Flarchheim and Civetot and the synods of Piacenza and the Lateran (1112).
- Years: Liudolf's rebellion 953 to 954, First Crusade 1095 to 1099, death of Otto of Northeim 1083, Battle of Sorbara 1084, end of the war of Henry V and Lothar 1121 and end of the Kulturkampf 1878.

## Judgements in season 3

All 25 episodes were uploaded to the website again in January 2026, in the same folder as episodes from other seasons. The website's season 3 category holds exactly episodes 43 to 67, and only those were read. The title is the website's own.

Corrected slips (the quotes stay as spoken):

| Episode | Podcast | Recorded as |
|---|---|---|
| 43 | Welf reconciled with Henry IV in 1198 | 1098 |
| 43, 44 | "Westenholz", "Welfenholz" | Battle of Welfesholz |
| 43 | Lothar's coronation planned for Christmas 1125 | 13 September 1125, as in 44 |
| 44 | Bernard as founder of the Cistercians | leader, as in 45 |
| 46, 47 | "Richeza" | Richenza of Northeim |
| 47 | vacant sees in December 1138 | 1137 |
| 48 | Gertrud, wife of Konrad II | Gisela of Swabia |
| 48 | "Rudolf", preacher of the massacres | Radulf |
| 50 | last campaign against Roger in 1138, election in 1126, Forchheim in 1078 | 1136 to 1137, 1125, 1077 |
| 50 | leader of the "Ratibor Slavs", "Winzenberg" | Pribislav-Henry of Brandenburg, Winzenburg |
| 51, 59 | Conrad as stepbrother or brother of Barbarossa | half-brother |
| 53 | Lothar's failed effort in 1139 | 1137 |
| 56 | first assembly at Roncaglia in 1155 | 1154 |
| 57 | Treaty of Constance with Hadrian IV | with Eugene III, 1153 |
| 57 | Charlemagne made a saint in 1166 | 1165 to 1166 (29 December 1165) |
| 59 | meeting on the bridge near Dijon in 1164 | 1162 |
| 60 | "Gaivano" | Galvano Fiamma |
| 61 | preliminary peace of Anagni in October 1177 | 1176 |
| 62 | Henry the Lion's refusal in 1174 (paragraph 64) | 1176 |
| 62 | "Berthold of Anhalt" | Bernhard of Anhalt |
| 63 | Montebello in 1176, war cart lost in 1177 | 1175, 1176 |
| 63 | "Louis II" of Thuringia on the journey of 1184 | Ludwig III |
| 63 | Leonardo's Last Supper in Sant'Ambrogio | Santa Maria delle Grazie, as corrected in 64 |
| 67 | "Johann Jakob Meyer" | Johann Friedrich Mayer |
| 67 | Sachsenspiegel from the 12th century | about 1220, as later in the same episode |

Not recorded, because the statement cannot be right as told: Lothar III at a siege of Crema in 1138 (56, he died in 1137), Adrian IV about to excommunicate in early 1160 (56, he died in 1159), Fulk of Anjou as father of Henry II of England (57), Richard's succession at the end of 1189 (64, it was July), the monument to Arminius in the Teutoburg Forest as a work of Bruno Schmitz (66), and the line "Denk ich an Deutschland in der Nacht" as the opening of Heine's "Winter's Tale" (66, it is from another poem).

Conflicts and open points:

- Barbarossa was born in 1120 (51) or 1122 (64), and was 67 when he died in 1190 (65). The graph has 1120.
- Lothar III was 50 in 1125 (43), but 71 when he died in 1137 (46). The graph has 1075, calculated from the first.
- Henry the Proud was 32 at the election of 1138 but 35 when he died in 1139 (47). No birth year was calculated.
- The decision on Lodi is dated 1153 (52) or 1154 (55). The graph has 1153.
- The income from the regalia is 30,000 marks (55) or pounds (56).
- John II's agreement with Antioch is dated 1144 (49), but he died in 1143. The agreement was not recorded.
- The conquest of Rügen is dated 1172 (59). It is shown as 1168 to 1172.
- The stay in Venice of "almost six weeks" (61) was nearer eight by the podcast's own dates.
- The king's feast at Mainz in 1184: the quarrel of Fulda and Cologne is told as it happened, though the podcast says some doubt it (63).
- The disputed election of 1159 is told in the version the podcast finds most convincing or amusing (57).
- Dietrich of Silve-Benite is only probably a son of Barbarossa (61).
- The death of Urban III is told in two ways (64). The shock at the fall of Jerusalem is worded as said.
- The count of Nassau of 1184 (63) and the envoy of 1189 (65) are treated as one person, Rupert of Nassau.
- Conrad of Babenberg, bishop of Passau (47), and the archbishop of Salzburg (57) are treated as one person.
- Legends, rumours and claims are worded as such: the women of Weinsberg, the poisoning of Henry the Proud, the origins of the tournament, the 22,000 baptisms, the sworn founding of the League at Pontida, the meeting at Chiavenna, Alberto da Giussano, the pope's foot on the emperor's neck, the descent from Troy, and the sleeping emperor.
- Modern historians and mere comparisons have no year. The myth episode (66) brings in 19th and 20th century people and events, so some relations of Barbarossa have years long after his death.

Some years are calculated from ages in the podcast: the births of Lothar III (1075), Henry the Lion (1129), Frederick IV of Swabia (1144) and Henry VI (1165).

Some names and years are not in the transcripts and were supplied from general knowledge:

- Names: Judith of Bavaria, Clementia of Zähringen, Theodora Komnene, Eilika of Saxony, Adalbert II of Mainz, Arnold of Mainz, Conrad of Wittelsbach, Conrad of Babenberg, Eskil of Lund, Henry II of Liège, Sebastiano Ziani, William V of Montferrat, Henry of France, Ottokar IV of Styria, Bernhard of Anhalt, Conrad II of Fulda, Gottfried of Aquileia, Raymond III of Tripoli, Hermann IV of Baden, Hermann II of Münster, Gottfried of Würzburg, Berthold III of Zähringen, and descriptive names for events.
- Years: death of Frederick I of Swabia 1105, Bohemian campaign 1125 to 1126, tournament of Würzburg and election of the anti-king 1127, capture of Innocent II 1139 and his death 1143, Corfu and Thebes 1147, peace with Welf VI and Brandenburg 1150, murder of Hermann of Winzenburg 1152, Privilegium Minus 1156, meeting on the Saône 1162, Swabian feud 1164 to 1166, Oath of Würzburg 1165, Brunswick Lion 1166, Saxon war 1166 to 1170, arrest of the Venetians 1171, pilgrimage of Henry the Lion 1172, siege of Ancona 1173, Burgundian coronation 1178, massacre of the Latins 1182, invasion of Greece 1185, Conradin 1268, Tile Kolup 1284 to 1285, Battle of Leipzig 1813, Kyffhäuser Monument 1890 to 1896, and Goslar paintings to 1897.

## Judgements in season 4

All 24 episodes were uploaded to the website again in January 2026, in the same folder as episodes from other seasons. The website's season 4 category holds exactly episodes 70 to 93, and only those were read. The title is the website's own. In episode 93 the podcast calls the same series season 3.

Corrected slips (the quotes stay as spoken):

| Episode | Podcast | Recorded as |
|---|---|---|
| 71 | Frederick of Swabia died in early 1192 | 1191 |
| 72, 73, 74 | siege of Naples in 1192 | 1191 |
| 73 | "Folignano" | Foligno |
| 75 | election and coronation at Mainz in November 1212 | December 1212, shown as 1212 |
| 78 | Jerusalem Christian until 1241 | 1244, as in 88 |
| 79 | the last Hauteville king died in 1190 | 1189 |
| 79 | fleet to Damietta in 1225 | 1221 |
| 82 | statute for the princes in 1232 | 1231, as in 81 |
| 83 | Conrad IV born in 1227 | 1228 |
| 83 | "Johann von Morra" | Henry of Morra |
| 84 | "Sultan Al Malik", "Ibn Saib" | Al-Kamil, Ibn Sab'in |
| 87 | coronation in Jerusalem in 1228 | 1229 |
| 88 | "Goffredo of Santa Sabina" | Pope Celestine IV |
| 89 | "Rainald of Viterbo" | Rainier of Viterbo |
| 90 | the Guelphs run at Fossalta | the imperial side |
| 92 | "Cadulus" | Cadalus of Parma |
| 93 | "Norbert Cantor" | Norman Cantor |

Two statements were withdrawn by the podcast itself and follow the correction: Pisa did not join the alliance of Genoa and Venice (86, corrected in 87), and Conrad IV was 22, not in his thirties (90, corrected in 91).

Not recorded, because the statement cannot be right as told: Verona as a member of the Lombard League while Ezzelino ruled it (85), the year 1176 for Alessandria (85), the Hundred Years' War starting under Philip IV (92) and Goethe's Italian journey in the 1790s (93, it was 1786 to 1788).

Conflicts and open points:

- Henry the Lion's oath to stay away runs until 1192 (70) or 1193 (71).
- Frederick II was born on 26 December (71, 76) or Christmas Day (72). The graph only holds the year, 1194.
- Innocent III was 38 (75) or 37 (77) when elected. No birth year was calculated from this.
- Episode 85 lists 12 cities of the Lombard League, 86 counts 13.
- The coronation of 1220 is called the last in Rome for 150 years (77). This was not recorded.
- The pretender in 73 is called Jordan and William the Monk. Both names are on one entry.
- Thomas of Aquino, count of Acerra, is called the father of Thomas Aquinas (79). The relation is worded that way; history books give another member of the family.
- "King Peter of Aragon" in Frederick's tomb (83) is a separate entry.
- Legends, rumours and accusations are worded as such: Constance giving birth in a tent, the plot of 1194, the Assassins, experiments on people reported by Salimbene, the blood libel, the marriage to Bianca Lancia on her deathbed, the pope's part in the plot of 1246, the murder charges against John the Moor and Enzo's escape in a barrel.
- Views of historians are worded as views: Hartmut Jericke on the offer of vassalage (72), and Kantorowicz on the boy roaming Palermo (76).
- Modern historians and some chroniclers have no year unless the podcast gives one.

Some years are calculated from ages in the podcast: the births of Isabella of England (1214) and Otto the Child (1204), and the death of Enzo (1271).

Some names and years are not in the transcripts and were supplied from general knowledge:

- Names: Leopold V and VI of Austria, Conrad of Urslingen, Sibylla of Acerra, Peace of Constance, Siegfried II of Eppstein, Berard of Castagna, Pelagius, Gerold of Lausanne, Treaty of Jaffa, Frederick of Isenberg, Jacopo Tiepolo, Gregory of Montelongo, John III Doukas Vatatzes, James of Palestrina, Adelasia of Torres, Wenceslaus I, Walter IV of Brienne, Baldwin II, Elisabeth of Brunswick, Helena of Epirus, Margaret II of Flanders, Edmund Crouchback, Frederick I of Baden, Michael VIII, and descriptive names for events.
- Years: Sutri 1046, Kaiserswerth 1062, Mantua 1064, Dictatus Papae 1075, coronation mantle 1133, Roncaglia 1158, Albigensian Crusade 1209 to 1229, University of Naples 1224, end of the war in Sicily 1231, Decretals 1234, election of Heinrich Raspe 1246, birth of Conradin 1252, Interregnum 1254 to 1273, Provisions of Oxford 1258, coronation of Manfred 1258, end of Ezzelino 1259, Second Barons' War 1264 to 1267, Rudolf in Austria 1276, Avignon 1309 to 1377, Black Death 1347 to 1353, and the years of the popes in 92.

## Judgements in season 5

The website spreads these episodes over four upload folders. Its season 5 category holds exactly episodes 95 to 108, and only those were read. The title is the website's own.

Corrected slips (the quotes stay as spoken):

| Episode | Podcast | Recorded as |
|---|---|---|
| 98 | Boleslaus III of Bohemia lived 937 to 1037 | only the death, 1037 |
| 103, 104 | "Westenholz" | Battle of Welfesholz |
| 103 | "battle of Langensalza" (1075) | Battle on the Unstrut |
| 103 | "Ornulf" of Saxony | Ordulf |
| 104 | "Dobbin", "temple in Radegast" | Demmin, Rethra |
| 105 | "Wagnitz", "Lionstown" | Wakenitz, Löwenstadt |
| 106 | the empress as mother of Henry the Proud | his mother-in-law, Richenza |
| 106 | "Berthold" of Anhalt | Bernhard |
| 107 | Rudolf of Habsburg died in 1290 | 1291 |
| 108 | Legnano and Chiavenna in 1177 | 1176 |

Not recorded, because the statement cannot be right as told: Lusatia on the Saale (95, it is the Spree), and an event of 1066 credited to Thietmar of Merseburg, who died in 1018 (101).

Kept as told, although history books differ:

| Episode | In the graph | Usually given as |
|---|---|---|
| 95 | Danish raid on Hamburg 839 to 840 | 845 |
| 101 | John as bishop of Oldenburg | bishop of Mecklenburg |
| 108 | Lower Saxony since 1945 | 1946 |

Conflicts and open points:

- The Hevellers had their centre at Brandenburg (95) or Havelberg (97). The graph has Brandenburg.
- The bishop of Prague was under Mainz (96) or Magdeburg (97). The graph has Mainz.
- The plot against Henry III is told for 1047 (99) and 1046 (100). The graph has 1047.
- Poland was united again in 1107 (107) or 1106 (108). The graph gives 1106 to 1107.
- Episode 103 puts Welfesholz (1115) days after Lothar's submission of 1112. The years are kept as told.
- Rumours and claims of chroniclers are worded as such: the crowning of Boleslav the Brave by Otto III, the scene at Chiavenna, the poisoning of Dietrich the Pressured and the bite that gave Frederick the Bitten his name.
- "Division of the Carolingian Empire" and Treaty of Verdun are one entry, as are Holstein and County of Holstein, and Pomerania and Duchy of Pomerania.
- Modern historians and the chroniclers have no year unless the podcast gives one.

Some years are calculated from ages in the podcast, for example the births of Henry the Lion (1129), Henry the Venerable (1215) and Henry of Stade (1102).

Some names and years are not in the transcripts and were supplied from general knowledge. Names: Gaudentius of Gniezno (97), Hermann II of Swabia and Liuthar of the Northern March (98), Clement II (101), Gebhard of Supplinburg (103), Battle of Verchen and Battle of Bornhöved (105), Petrissa (106), and descriptive names for events. Years: birth of Otto III 980, wars with Poland from 1004, Krossen 1005, Sutri 1046, Kaiserswerth 1062, assemblies of Trebur 1066 and 1076, Canossa 1077, coronation of Henry IV 1084, Pleichfeld 1086, Verchen 1164, Bornhöved 1227, and the end of Gero's march in 964.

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

## Judgements in season 7

Corrected slips (the quotes stay as spoken):

| Episode | Podcast | Recorded as |
|---|---|---|
| 129 | Honorius III, for the reconciliation with Frederick II | Gregory IX; Honorius died in 1227 |
| 132 | Honorius III, for the takeover of the Sword Brothers after 1236 | Gregory IX |
| 137 | Charles V withdrew his support in 1515 | Maximilian I; Charles was not yet emperor |

Conflicts and open points:

| Subject | In the podcast | In the graph |
|---|---|---|
| Crusade of Frederick II | cancelled 1225, departure 1226 (129); given up 1226, successful 1227 to 1228 (130); historically 1228 to 1229 | no year |
| Golden Bull of Rimini | 1226, perhaps 1234 or 1235 (129), issued again in 1235 (130) | 1226 to 1235 |
| Crusade of Henry VI | 1195 to 1198 (128), 1197 (129) | 1195 to 1198 |
| Term of Hermann Balk | 12 years from 1230 (130), retired in 1238 (132) | 1230 to 1238 |
| Conversion of Mindaugas | 1250 (131), with his coronation in 1252 (132) | coronation 1252 |
| Merger offer of the Sword Brothers | 1231 (132), 1230 in episode 110 | 1231 |
| Sale of Estonia to the order | 1365 (132), historically 1346 | 1365 |
| Paul von Rusdorf | 1422 to 1441, but "13 years" in office (135) | 1422 to 1441 |
| Start of the papal schism | 1387 (135), historically 1378 | 1387 |
| Battle on the Ice | size and meaning disputed (132) | 1242, described as disputed |

Legends and doubtful reports are worded as such: the castle in the oak tree at Thorn, the high priest Criwe, the penance of Konrad of Thuringia, the Danish flag from heaven, the slap of Anagni.

Assumed to be the same: the defeat of 1249 in Natangia (131) and the Battle of Krücken (130), Mestwin (131) and Mestwin II (134), the bishopric and the later archbishopric of Riga, the rivers Memel and Neman, the battles of Legnica and Liegnitz. The town of Memel and the river are separate entries, and so are Prussia, East Prussia, Royal Prussia and the Duchy of Prussia.

Some names and years were supplied from general knowledge: the end of the conquest of Prussia in 1283 (the podcast gives "almost 60 years"), the start of the first revolt in 1242 (seven years before its end), and descriptive names for events, such as Crusade into the Samland, Settlement of 1343, War over Ermland, War of Albrecht against Poland and Prussian Homage.

Episode 132 also corrects episode 110: the bishop of Riga was Albrecht von Buxhoeveden, not von Buxtehude. Season 6 still has the old name.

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

## Judgements in season 10

Corrected slips (the quotes stay as spoken):

| Episode | Podcast | Recorded as |
|---|---|---|
| 186 | Siegfried II of Eppstein died in 1249 | Siegfried III |
| 189 | Pope John XXII, deposed at Constance | John XXIII |
| 191 | Cecilia of Sweden, daughter of Eric XIV | his sister; the same episode calls John III her brother |
| 192 | Ludwig II as husband of Mechthild | Ludwig I of Württemberg |
| 197 | Ludwig IV for Ludwig the Rich | Ludwig the Rich, who was Ludwig IX |
| 201 | Conradus Clavus | Claudius Clavus |

Kept as told, although history books differ:

| Episode | In the graph | Usually given as |
|---|---|---|
| 189, 190 | King Ruprecht founded the University of Heidelberg in 1386 | the elector Ruprecht I |
| 195 | contract for the Fugger Chapel in 1506 | 1509 |
| 201 | the Catalan Atlas was a present for Charles VI (no year given to this relation) | Charles V |
| 202 | Kolman Helmschmied charged for an armour in 1550 | he died in 1532; his son Desiderius was then active |
| 202 | Leo X paid for the ceiling of the Sistine Chapel | Julius II |

Conflicts and open points:

- The sons of Hans Fugger are first called Jakob and Anton, later Andreas and Jakob (194). The graph has Andreas and Jakob.
- The deaths "1506 and 1510" of Ulrich and Georg Fugger (195) are recorded as Georg 1506 and Ulrich 1510.
- The Wittelsbachs gained Holland in 1347 (196) or 1345 (198). Both relations are kept.
- The "Bavarian War" (185) may be the same as the "Princes' War in Southern Germany" (197). The podcast does not say, so they are separate entries.
- The Burggraf who attacked Rothenburg in 1407 is not named (193). He is recorded as Frederick I of Brandenburg, who was then Burgrave Frederick VI.
- The siege behind the Hussite Cherry Festival in Naumburg is placed in the Saxon Brothers' War as "most likely" (200).
- Kaspar Hauser as a prince of Baden (191) is marked as a rumour. Doubtful claims about Gutenberg's birth year (187) and Martin Behaim's voyages (201) are not recorded.

Many years are calculated from ages or lengths of time in the podcast, for example the births of Jacqueline of Bavaria (1401), Eberhard im Barte (1445), and Ernst and Albrecht of Saxony (1441 and 1443), and the start of the Saxon Brothers' War (1447).

Some names are not in the transcripts and were supplied from general knowledge: Barbara Gonzaga (192), the brothers of Karl I of Baden (191), Elisabeth of Bavaria-Landshut (197), Anne of Austria (200), and descriptive names for events, such as War of the Thuringian Succession (186), Princes' War in Southern Germany (197), War over Holland, Treaty of Delft and Eighty Years' War (199). The year 1519 for the election of Charles V (194) was supplied too.

## Judgements in season 11

Corrected slips (the quotes stay as spoken):

| Episode | Podcast | Recorded as |
|---|---|---|
| 206 | Albrecht IV as husband of Mechthild and founder of the University of Freiburg | Albrecht VI (210 has it right) |
| 207 | Merseburg on Lake Constance | Meersburg |
| 208 | Sigismund's order to Ernst and Albrecht | Ernst and Leopold |
| 217 | Margaret of York as mother of Mary of Burgundy | her stepmother (219 names Isabella of Bourbon) |
| 221 | Duke François II of Burgundy | François II of Brittany |
| 227 | "battle of Thérouanne" | Battle of Guinegate |
| 233 | Ludovico Sforza as father-in-law of Maximilian | uncle of Bianca Maria Sforza |
| 234 | "Knight, Death and the Devil" as a woodcut | described without the technique; it is an engraving |

Kept as told, although history books differ:

| Episode | In the graph | Usually given as |
|---|---|---|
| 204 | Privilegium Minus 1158 | 1156 |
| 222 | conquest of Naples in autumn 1494 | early 1495 |
| 223 | Reformatio Sigismundi 1437 | 1439 |
| 226 | the Gossembrot family as bankers of Nuremberg | Augsburg |
| 232 | siege of Rhodes 1479 | 1480 |

Conflicts and open points:

- Wilhelm Tell and Arnold von Winkelried are marked as legendary. The Bundesbrief is dated 1291 to 1308, because the podcast gives both.
- The war between Ernst and Leopold IV starts in 1407 as an estimate. Episodes 206 and 208 give 1409 and 1408 for the same settlement.
- The siege of the Hofburg is 1462 (211) or 1463 (216). The graph has 1462.
- Georg of Podiebrad was excommunicated in 1466 (213) or 1468 (216). Both are kept.
- Chièvres died in 1520 (235) or 1521 (236). The graph has 1521.
- Margaret of Austria became regent in 1507 (230) or 1506 (235). The election of Charles V cost 1 million (233) or 825,000 in total (235).
- The Great Enterprise was agreed in 1521 (237) or 1523 (236).
- Two names use another common form than the podcast: Karl of Egmont for "Charles of Egmont" (230) and Treaty of Pressburg for "treaty of Bratislava" (231).
- Mary Tudor, Queen of France, and Mary I of England are two people. So are Emperor Francis I and Francis I of France.
- When episodes give different spans for an event, the longer one was set by hand for the Council of Constance (1414 to 1418), the War of the Burgundian Succession (1477 to 1492), the War of the Brothers (1462 to 1463) and the Imperial Reform (1425 to 1555).

Many years are calculated from ages or lengths of time in the podcast, for example the births of Rudolf I (1218), Albrecht V (1397), Matthias Corvinus (1443), Joanna of Castile (1480), Juan of Spain (1479) and Germaine de Foix (1488).

Some names and years are not in the transcripts and were supplied from general knowledge. Names of people: Joan of Pfirt, Meinhard III of Tyrol and Ludwig of Brandenburg (204), Michael Szilágyi (212), Yolande of Savoy (215), Jakob von Sierck (223), Ruprecht of the Palatinate and Elisabeth of Bavaria-Landshut (228), Frans van Busleyden (229), Georges d'Amboise (230), Richard von Greiffenklau, Albrecht of Brandenburg and Martin Luther (233), Philibert of Orange, Francesco II Sforza and Giovanni delle Bande Nere (236, 237). Names of events and treaties: Treaty of Wiener Neustadt (212), Battle of Nancy (215), Treaty of Arras (218), Peace of Olomouc (220), Treaty of Senlis and Diet of Hall (221), Battle of Frastanz (227), Battle of the Spurs (230), Battle of Bicocca (236) and Peace of Cambrai (237). Years: Concordat of Vienna 1448 (209), death of Ladislaus Postumus 1457 (210), capture of Otranto 1480 (232) and Battle of Mühlberg 1547 (234).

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

## Quality checks for season 7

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

## Quality checks for season 10

| Check | Result |
|---|---|
| Quotes found in the transcript | all; the notes step rejects others |
| 60 random relations read against the transcripts | all supported, a few loosely worded |
| Entities and relations missed | not measured, no test set |

As for season 9, this is Perplexity Computer checking its own work, and no historian has reviewed the results.

## Quality checks for season 11

| Check | Result |
|---|---|
| Quotes found in the transcript | all; the notes step rejects others |
| 60 random relations read against the transcripts | all supported, a few loosely worded |
| Years of all relations compared with the dates of the people and events they link | 4 events had too short a span and were corrected |
| Entities and relations missed | not measured, no test set |

As for the other seasons read this way, this is Perplexity Computer checking its own work, and no historian has reviewed the results.

## Quality checks for season 5

| Check | Result |
|---|---|
| Quotes found in the transcript | all; the notes step rejects others |
| Episodes covered | 95 to 108 only, 14 of 14 |
| 60 random relations read against the transcripts | all supported |
| Years of all relations compared with the dates of the people and events they link | 3 dates corrected, 9 borrowed years removed |
| Entities and relations missed | not measured, no test set |

As for the other seasons read this way, this is Perplexity Computer checking its own work, and no historian has reviewed the results.

## Quality checks for season 4

| Check | Result |
|---|---|
| Quotes found in the transcript | all; the notes step rejects others |
| Episodes covered | 70 to 93 only, 24 of 24 |
| 60 random relations read against the transcripts | all supported, one year corrected |
| Years of all relations compared with the dates of the people and events they link | reviewed, 8 entries set to "no year" |
| Entities and relations missed | not measured, no test set |

As for the other seasons read this way, this is Perplexity Computer checking its own work, and no historian has reviewed the results.

## Quality checks for season 3

| Check | Result |
|---|---|
| Quotes found in the transcript | all; the notes step rejects others |
| Episodes covered | 43 to 67 only, 25 of 25 |
| 60 random relations read against the transcripts | all supported, one reworded as a story |
| Entries and relations linked twice in opposite directions, and names listed twice | reviewed, 16 names merged, 35 pairs of relations joined |
| Years of all relations compared with the dates of the people and events they link | reviewed, 11 entries set to "no year", 4 given a corrected span |
| Entities and relations missed | not measured, no test set |

As for the other seasons read this way, this is Perplexity Computer checking its own work, and no historian has reviewed the results.

## Quality checks for season 2

| Check | Result |
|---|---|
| Quotes found in the transcript | all; the notes step rejects others |
| Episodes covered | 22 to 42 only, 21 of 21 |
| 60 random relations read against the transcripts | all supported |
| Entries and relations linked twice in opposite directions, and names listed twice | reviewed, about 12 pairs joined in the notes |
| Years of all relations compared with the dates of the people and events they link | reviewed, 4 entries set to "no year", 2 given a corrected span |
| Entries without a link | none left; 24 passing mentions were left out |
| Entities and relations missed | not measured, no test set |

As for the other seasons read this way, this is Perplexity Computer checking its own work, and no historian has reviewed the results.

## Quality checks for season 1

| Check | Result |
|---|---|
| Quotes found in the transcript | all; the notes step rejects others |
| Episodes covered | 1 to 20 only, 20 of 20 |
| 60 random relations read against the transcripts | all supported |
| Entries and relations listed twice | reviewed; 3 pairs of names and 34 relations with several wordings joined in `overrides.json`, 6 relations turned round in the notes |
| Years of all relations compared with the dates of the people and events they link | reviewed, 2 entries given a corrected span |
| Entries without a link | none |
| Entities and relations missed | not measured, no test set |

As for the other seasons read this way, this is Perplexity Computer checking its own work, and no historian has reviewed the results.
