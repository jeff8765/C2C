# Review of batch KB (round 12 "Worldwright": 24 World Wonders, 6 National Wonders, 17 markers) - r12-rev-h, 2026-12-01

Reviewer independent of the author. Sources I fetched myself (Wikipedia extracts, Gutenberg / archive.org texts) are in
`C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\b9025dca-9203-468d-bbb2-3606a3ab452b\scratchpad\src` and `...\q`
(scratch; the claim and the page are quoted below so nothing depends on the folder surviving).

Checks before -> after my changes (all re-run after the last edit):

| check | before | after |
|---|---|---|
| `python staging\KB\_work\gen_kb.py --check` | ERRORS 0, WARNINGS 1 (MOSE 121 words) | ERRORS 0, WARNINGS 1 (the same) |
| `python tools\validate_r12.py staging\KB` | ERRORS 4 (cost-column gap of the tool), WARNINGS 18 | ERRORS 0 (tools closed the gap meanwhile), WARNINGS 18 (17 markers without PrereqTech by design + 1 word-count note) |
| `python tools\names_r12.py --batch KB` | 0 clashes | 0 clashes |

## BLOCKER (1, fixed)

**B1. Decision 13 broken: the Zhengguo Canal pedia retold KE's spy episode in full** (`gen_kb.py` T['HZ_ZHENGGUO_CANAL'],
old text "the state of Han ... sent the water engineer Zheng Guo ... the plot was found out and Qin meant to kill its
engineer ..."; KE n6 `EVENT_TRIGGER_HZ_KE_E02_SPY_WHO_BUILT_A_CANAL_1` tells the same, and the wonder and the story unlock at
the same technology, Diversion Weirs). The Marib text also retold "the repairs and last breach" (KE n8) in one sentence,
the Bedford text "the Fen Tigers" (KE n15) in its last sentence. FIXED in the generator:
- Zhengguo: rewritten around the canal itself (route Jing -> Luo west of Mount Zhong, more than 300 li, named after its
  engineer, 40,000 qing of salty land, one zhong per mou, silting, the Han re-cut of 95 BC, two thousand years of rebuilding
  the head). Source: Wikipedia "Zhengguo Canal" (Dawson's Sima Qian translation + the history section). The Sima Qian
  sentence is no longer quoted here: it is KT's quotation of Diversion Weirs, the same technology.
- Marib: "Repairs grew harder ... after a breach around 570 the dam was left in ruins." -> "It held the floods for more than
  a thousand years." (8th c. BC to 570/575 AD, Wikipedia "Marib Dam"). The Qur'an line stays with the wonder (KE notes).
- Bedford: "Fen people who lost their common land broke the new banks again and again." -> "The strip between the two
  rivers still holds the floodwater when the channels are full." (Wikipedia "Old Bedford River": "The area between the two
  Bedford rivers acts as a large washland, which holds floodwater ..."). Also "Francis Russell, Earl of Bedford, and a
  company of investors called the Adventurers" shortened to stay under 120 words.

## FIX (6, all applied)

**F1. Canal Inspectorate quoted the same law as KE n2.** Old text: Law 53 in King's translation; KE
`EVENT_TRIGGER_HZ_KE_E01_LAW_OF_THE_DIKE_1` paraphrases Laws 53 and 54. Now: one sentence on the farmer's duty and Law 55
verbatim in King's translation ("If any one open his ditches to water his crop, but is careless, and the water flood the
field of his neighbor, then he shall pay his neighbor corn for his loss." - checked against avalon.law.yale.edu, the
author's saved copy `_work\sources\avalon_hamcode.html`, exact). The year-name sentence (year 33, canal "Hammurabi is the
abundance of the people") is kept: Wikipedia "Hammurabi" confirms year 33 is named for digging a long canal.

**F2. Tribunal of Waters retold the live Tribunal of the Commons.** The live World Wonder `BUILDING_HZ_TRIBUNAL_OF_THE_COMMONS`
(batch BQ, installed) opens its pedia with "Every Thursday at noon, at the Apostles' Door of Valencia Cathedral, the Water
Tribunal of the Plain of Valencia sits in public ... the verdict is given at once ... UNESCO inscribed it in 2009". KB's
text told the same scene (Thursday, noon, Doorway of the Apostles, Valencian, UNESCO 2009); the author's duplicate search
missed it. Rewritten around the court's history (the huerta and the Turia canals, syndics of nine canals, the syndic of
the canal in question stands aside, Islamic roots and the traditional date 960, James I's formalisation in the 13th
century, written into Spanish law in 1978, one of the oldest courts still sitting) - all from Wikipedia "Water Tribunal of
the plain of Valencia" (which lists nine canals and nine syndics; the live BQ text's "eight canals" is the older count).
The SUBJECT still overlaps: see DECIDE D1.

**F3. Chek Lap Kok cargo claim.** "since then [1998] it has been the busiest airport in the world for cargo in most years"
-> "in 2010 it became the busiest cargo airport in the world" (Wikipedia "Hong Kong International Airport": "In 2010, it
surpassed Memphis International Airport to become the world's busiest airport by cargo traffic"). "Two thirds of it land
that had been sea" is right against the 4 km2 island of the page (the plan's "three quarters" uses 3 km2).

**F4. Too strong: The Upper Rhine Correction and Bedford Level** (balance; see the method below). Both wonders are gated
on 6 channel segments in the city, so the city has 10-12 river plots, but the model counts 3. Upper Rhine "river plots +3
commerce" -> **+2** (the plan's value); Bedford "river plots +2 food" -> **+1** (the plan's value). Model ratio after:
1.04 and 1.08 (above the 0.97 floor at which `wonder_rebalance.py apply` would raise them); realistic estimate after: about
1.8 and 1.4 x the era median (before: about 2.3 and 2.0).

**F5. Too weak: Marib Dam and Dike of Nezahualcoyotl.** The model counts 4 plots per terrain in `TerrainYieldChanges`; a
city that meets RS1 has 1-3 Lake Shore plots (a 1-3 plot reservoir) and one that meets RC3 has 3 marsh plots, and the Lake
(deep) entry of Marib rarely exists beside a dug reservoir. Realistic before: about 0.6 and 0.7 x the era median. Added
flat food (the plan already uses flat food on Bahr Yussef, Aswan, Flevoland): **Marib +4 food**, **Dike +3 food**; strategy
lines now start with "food". Model after 1.30 / 1.23, realistic about 0.9 / 0.9.

**F6. Table and help lines follow** (`effect` column of `table_KB.tsv` regenerated; strategy texts of Marib and the Dike).

### Balance method (independent estimate, three neighbours each)

`tools\wonder_rebalance.py value()` (read only) values per-plot tags at a fixed plot count: `RiverPlotYieldChanges` x 3
plots, `TerrainYieldChanges` x 4 plots per terrain entry (CvBuildingInfo order, wonder_rebalance.py 279-283). KB's wonders
create exactly the plots the count is about, so I re-valued each with "worked plots" = min(plots the marker implies, 0.8 x
the model's era population P): CH3 -> 6 river plots, CH6 -> 10-12, RS1 -> 1-3 lake shore, RC3 -> 3 marsh, RC6 -> 6 marsh;
a city's own coast of ONE type (the model sums three coast terrains, 12 plots).

| wonder | model ratio (author) | realistic before | after my change | note |
|---|---|---|---|---|
| Upper Rhine Correction | 1.21 | ~2.3 | model 1.04, real ~1.8 | F4; still the strongest Renaissance item of the batch, gated on CH6 + empire CH12 + river |
| Bedford Level | 1.27 | ~2.0 | model 1.08, real ~1.4 | F4 |
| Zhengguo Canal | 1.34 | ~1.7 | unchanged | NOTE: +2 food on river plots + 20 percent production; acceptable for an empire-12 gate |
| Sennacherib's Canal | 1.32 | ~1.4 (Ancient P 5 caps worked plots) | unchanged | fine |
| Gezira Scheme | 1.24 | ~1.6 | unchanged | fine |
| Rhine-Main-Danube | 1.05 | ~1.4 | unchanged | fine |
| Grand Coulee | 1.25 | ~1.4 | unchanged | fine |
| Marib Dam | 1.03 | ~0.6 | model 1.30, real ~0.9 | F5 |
| Dike of Nezahualcoyotl | 1.01 | ~0.7 | model 1.23, real ~0.9 | F5 |
| Sand Motor | 1.04 | ~0.8 | unchanged | NOTE N2 |
| Hohokam / All-American | 1.34 / 1.15 | ~1.0 / ~0.95 | unchanged | desert entries over-counted, river entries under-counted: they cancel |

Live neighbours compared (same column band, `zDepend`/module XML read): Bahr Yussef vs the live Dujiangyan / Hoover Dam
pattern (`RiverPlotYieldChanges` 1-2 is the live size); Marib vs the round-11 wonders of column 31-35 (flat yields 3-6,
one percent modifier); the NWs' worker speed against live precedents (`iWorkerSpeedModifier` on NWs: Aerial Basket
Ropeways 25, Log Roller System 25, Ecole des Ponts 10, Capstone Wheel 10): Canal Inspectorate 15, Water Board 10, Hydraulics
Laboratory 10 stack to 35 player-wide - within precedent.

## NOTE (11)

- **N1. The added Great People lines and the gold** (accepted by decision 17 subject to review): judged one by one - all fine
  and small (0.5 x tile value per point in the model): Westfriese GE 2, Gezira GE 2, Aswan GE 2, Grand Coulee GE 2,
  All-American GE 2, Flevoland GE 2, Sand Motor GE 2, Chek Lap Kok GM 2 (an airport: merchants fit), Rhine-Main-Danube GM 2,
  Canal Inspectorate GE 2, Water Board GE 1; Bahr Yussef and Zhengguo GE 3 (plan: 2) also fine. Gold 20 on the
  Rhine-Main-Danube Canal: fine (a trade waterway; its model ratio stays 1.05).
- **N2. Sand Motor** is somewhat weak in real play (~0.8; three coast terrains are summed, a city has one). Left: raising it
  would push its model ratio up and the batch has no Atomic coast wonder to compare with. Revisit if bench play shows it unbuilt.
- **N3. Reachability of the river-gated CH6 wonders** (Upper Rhine, Gezira, Rhine-Main-Danube; Zhengguo needs a river city
  and empire CH12): Dig Channel refuses a plot that already has a river on any side (CONTENT_PLAN A.1) and the cap of
  decision 11.2 counts natural edges too (12 in the 5 x 5 square). In a city that already stands on a river, six NEW
  segments inside the radius are possible only away from the river. Plausible, not proven: one bench probe (a river city,
  six channels) would settle it.
- **N4. Markers in play:** cannot be built or bought (`iCost -1`, `CvPlayer::canConstruct`), not captured (`bNeverCapture`),
  not destroyable by spies, no tech / obsolescence / replacement (so the PRIMER 4.1 waiver trap cannot fire), cumulative
  thresholds (a wonder asks for the lowest marker it needs), "Requires 3 channel segments in this city's radius" reads
  well. They show by name in the city screen's special building list ("12 channel segments in your empire" in every
  city) - acceptable; the History screen skips them (`staging\JK\Assets\Python\Contrib\HzHistory.py` 406, cost < 0).
- **N5. `TerrainYieldChanges`** has the same nesting as 30 live buildings (e.g. the installed Sahara Forest Project, batch FW):
  the author's UNVERIFIED point about the tag is settled as far as reading the files can settle it.
- **N6. NW global bonuses** name live, era-correct buildings and their real successors (read from the installed XML):
  Irrigation Canals and Canal Basin -> River Administration; Hydro Plant -> Renewable Megacomplex.
- **N7. Mentions of KB subjects in live texts** (not retellings): the live Polder improvement pedia (Beemster 1609-1612,
  Flevoland, water boards), Afsluitdijk (Flevoland), Storm Surge Barrier (Thames Barrier), World Heritage technology and
  Abu Simbel (the High Dam), the live Erie Canal wonder (Canal Commission repeats its dates 4 July 1817 / 26 October 1825).
  Acceptable.
- **N8. All 30 names grepped against every live text** (63,156 keys): no name clash; subjects found only as N7 and F2.
- **N9. Facts re-verified by me** (15 of 30, own fetches): Bahr Yussef, Sennacherib (Jerwan inscription exact), Marib
  (580 m, 14 m, 100 km2, 570 or 575, repairs), Zhengguo, Westfriese (126 km, 800 km2, 1250, 1287), Dike of Nezahualcoyotl
  (1445/1449, 16 km, Atzacoalco-Iztapalapa, ~70 years without failure, broken by Cortes 1521), Bedford Level (1630-1636,
  34 km, 95,000 acres, 1652, Vermuyden not proven as supervisor of the first cut - the text is careful), Upper Rhine (Tulla
  1817, 355 -> 275 km, finished 1870s), Aswan (3,830 m, 111 m, Lake Nasser 479 km, 100,000-120,000 resettled), Grand
  Coulee (1933-1942, FDR 1934, 168 m, over 3,000 relocated), Chek Lap Kok, Tribunal of Waters, Canal Commission (1810,
  tolls repaid the debt in the first year, office abolished 1876), Canal Inspectorate, River Basin Authority (TVA 1933,
  over 125,000 displaced, Lilienthal, DVC 1948). Spot checks of Kiel (1887-1895, 1907-1914, 460 km), Manchester (2 May 1885,
  1 January 1894, third-busiest port, 60 km inland), Thames Barrier (1974 contracts, operational 1982) also agree.
- **N10. Prerequisites:** every item at column 27 or later (earliest Canal Inspectorate, Writing 29); no wonder depends
  on anything that obsoletes. Art requests complete: 30 icons + 30 splashes + 5 marker icons + 12 aliases.
- **N11. Validator warnings** left: 17 x "no PrereqTech" on the markers (round-8 pattern), 1 x word count of the levelled-hills
  marker's pedia; MOSE pedia 121 words (one over).

## DECIDE (coordinator)

- **D1. Tribunal of Waters vs the live Tribunal of the Commons.** I removed the retold scene (F2), but the subject is the same
  court. Recommendation: keep it (the live item is a space-age wonder that uses Valencia only as a prologue; a water court
  is exactly this NW). Alternative: re-subject to the Council of Wise Men of the plain of Murcia (UNESCO 2009 jointly).
- **D2. KT pedias preview the KB wonder of the same technology almost verbatim** (Windmill Drainage ~ Beemster Polder: the
  1610 breach, Leeghwater, 1612, the grid; River Regulation ~ Upper Rhine Correction: Tulla 1817, the same "completely new
  appearance"; River Basin Planning ~ Grand Coulee + River Basin Authority: 1933-1942, over 3,000 displaced, salmon, DVC
  1948; Building with Nature ~ The Sand Motor: 2011, 128 hectares, Ter Heijde - Kijkduin; Desert Reclamation ~
  All-American Canal). Recommendation: accept for now (a tech text naming what it brings is Civ style), but have KT trim
  the duplicated figures when it next touches the texts.

## Changed files (all through `staging\KB\_work\gen_kb.py`, then the generator re-run)

`staging\KB\_work\gen_kb.py` (ITEMS: Marib yields, Dike yields, Bedford riverplot, Upper Rhine riverplot, four effect strings;
T: Marib, Zhengguo, Bedford, Chek Lap Kok, Canal Inspectorate, Tribunal of Waters pedias; Marib and Dike strategies) ->
regenerated `Modules\Horizons\Horizons_KB_CIV4BuildingInfos.xml`, `XML\GameText\Modules\Horizons\Horizons_KB_CIV4GameText.xml`,
`_work\table_KB.tsv` (and its other outputs). The author's `factcheck_KB.md` / `notes_KB.md` were not edited: this file
is the record.
