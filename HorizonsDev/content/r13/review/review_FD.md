# Review of batch FD (round 13 "Deep Time", Act I: 24 Ice Age stories, 8 World Wonders, 2 National Wonders) - r13-rev, 2026-12-05

Reviewer independent of the author. Every figure below was re-read from a page I fetched myself on 2026-12-05
(`content\r13\review\rev_fetch.py`, English Wikipedia plain-text extracts through the API plus any URL; saved in
`content\r13\review\src\`; `g.py <file> <regex>` prints the context). The author's own copies in `staging\FD\_work\src`
were not used. Second sources were tried for the weakest claims: Britannica refuses scripts (403), nature.com needs
JavaScript, USGS moved its page (404); the National Park Service page on the White Sands footprints was read
(`u_nps_whsa.txt`). Where two Wikipedia pages disagree I treated that as "disputed" and took the figure out.

| check | before | after |
|---|---|---|
| `python staging\FD\_work\gen_fd.py --check` | self-check OK; popup words 97-110 | self-check OK; popup words 95-110 |
| `python tools\validate_r13.py staging\FD` | ERRORS 0, WARNINGS 0 | ERRORS 0, WARNINGS 0 (output `content\r13\review\validate_FD_after.txt`, same three round-13 notes) |
| generator re-run (writes) | - | done; Types, text keys, art ids unchanged; `stories_FD.tsv` and `markers_for_DT.tsv` unchanged, so DT needs no re-run |

## Verdict

**Shippable after the fixes below.** No blocker. The gate holds from both ends (section 2). Eleven text fixes, all
applied through `_work\gen_fd.py`: one wrong place (Missoula), four statements stronger than the sources, three
disputed claims that the text told as settled, three figures where the sources disagree. Later the same day F12-F14
(the three former judgement calls) were applied on the team lead's instruction; still ERRORS 0.

## 1. Facts

### FIX (applied through `_work\gen_fd.py`; the `facts` column of each story / the source note says the same)

| # | item | was | now | why (my fetch) |
|---|---|---|---|---|
| F1 | T1 The ice dam breaks | "a tongue of ice blocked the Clark Fork river in what is now Montana" | "... in what is now northern Idaho" | `w_Glacial_Lake_Missoula`: the ice dam stood "in the Idaho Panhandle (at the present-day location of Clark Fork, Idaho, at the east end of Lake Pend Oreille)"; the LAKE flooded the valleys of western Montana. A wrong place. |
| F2 | T1 The village by Lake Hula | "a woman was buried with her hand on a puppy" | "an old person was buried with a hand on a puppy" | `w_Ain_Mallaha` says "her hand", `w_Natufian_culture` "an elderly human and a four-to-five-month-old puppy": the sources disagree on the sex, so it is not claimed. |
| F3 | T1 Two roads south | Paisley coprolites told as settled; "How did people get there so early?" | "..., though some doubt the dating." (the rhetorical question cut for room) | `w_Paisley_Caves` has a section "Coprolite controversy": dates questioned "on the basis of morphology and possible leaching contamination by exogenous human DNA". |
| F4 | T2 Rye in the cold | rye sown 13,000 years ago, "among the oldest signs of cultivation anywhere" | "... though the grain was still wild; others doubt it, since no cultivated cereals follow for thousands of years." | `w_Abu_Hureyra` itself: Akkermans and Schwartz find the claim "difficult to reconcile with the absence of cultivated cereals at Abu Hureyra and elsewhere for thousands of years afterwards". The author had cut the dispute for want of a source; the source page carries it. Brief: disputed things are told as disputed. |
| F5 | T3 Where the giants went | "At the end of the ice age ... in Australia from about 50,000 years ago"; "Why is one of the longest arguments in science." | "In the last ice age ..."; "Why is a long-running argument." | 50,000 years ago is the middle of the last glacial, not its end; `w_Quaternary_extinction_event` (now "Late Pleistocene extinctions") says "long-running controversy" - "one of the longest in science" was the author's. "as people arrived" -> "as people spread there" (the page: "coinciding in time with the migration of modern humans into these regions"). |
| F6 | T3 The lake in the Tenere | "the people left for a thousand years, returning as cattle herders" | "the shore stood empty for a thousand years, until other people came with cattle" | `w_Gobero`: the second occupation (from 5200 BC) is "by a group known as the Tenerians" - another people, not the Kiffians returning. |
| F7 | T4 The wave from the north | "some think the wave swept its last islands, others that they were already almost empty" | "perhaps the wave swept over its last low islands; at least they were abandoned at about that time" | `w_Doggerland`: impact "controversial"; the 2014 study: only low islands were left "but supported the view that the area had been abandoned at about the same time as the tsunamis". Nothing says "already almost empty". |
| F8 | T5 Lake Megachad | "then the largest lake on Earth" (also the story's working title) | "one of the largest lakes on Earth"; working title (comments / art table only, not shown in game) "The lake without a far shore" | `w_African_humid_period` says "then the largest lake on Earth" but gives 330,000 km2 elsewhere; `w_Lake_Mega-Chad` (= "Lake Chad") gives about 400,000 km2; the Caspian Sea (a lake) has about 371,000 km2 today. The figures do not settle the superlative. Trigger Type and art id unchanged. |
| F9 | NW Cantre'r Gwaelod pedia | Borth forest "submerged some 4,000 to 5,000 years ago" | "drowned thousands of years ago as the sea rose" | `w_Cantre_r_Gwaelod`: "between 4,000 and 5,000 years ago"; `w_Borth`: "Radiocarbon dating suggests the trees date from about 1500 BCE". The two pages disagree. |
| F10 | T3 Fifty years of spring | "a record of more than 100,000 years" | "a record of the last 100,000 years" | `w_Greenland_ice_cores`: "covering the last 100,000 years". |
| F11 | WW Xianren Cave pedia | "some ten thousand years before agriculture" | "thousands of years before agriculture" | `w_Xianrendong_Cave`: pottery 20,000-19,000 BP, agriculture "dated to 10,000 to 8,000 BC" - a gap of about 7,000-10,000 years. |
| F12 | WW Ohalo II pedia + tech reason | "the site holds the earliest known evidence of small-scale plant cultivation"; "left the oldest evidence of small-scale cultivation" | "its excavators read the weeds among its wild grain as among the earliest evidence of small-scale plant cultivation"; "left some of the oldest evidence ..." | Former For-the-author 1, applied on the team lead's instruction (2026-12-05): the claim rests on one team's reading of the weed seeds (`w_Ohalo_II`). |
| F13 | T3 Where the giants went (body rewritten) | "... in the Americas about 13,000 years ago, both times as people spread there. Why is a long-running argument. One side blames hunting ...; the other the climate ..." | "... in Australia from about 50,000 years ago, after people had arrived, and in the Americas about 13,000 years ago, as the ice melted and hunters spread, though footprints show that people had been there thousands of years before. Scholars weigh the causes differently. Some blame hunting, the overkill; others the warming climate, which shrank the land the great beasts needed. ..." (108 words) | Former For-the-author 2, applied on the team lead's instruction: no longer contradicts T0's White Sands footprints (23,000-21,000 years); both causes kept, weighed differently (`w_Quaternary_extinction_event`). |
| F14 | WW Cave of Swimmers pedia | "Today the paintings are thought to date from as early as 8000 BC, the start of the African Humid Period" | "The paintings are several thousand years old, from the African Humid Period" | Former For-the-author 3, applied on the team lead's instruction: "as early as 8000 BC" rests on `w_Cave_of_Swimmers` alone. |

F12-F14 were applied with `content\r13\review\fix_fd2.py` (backup of the generator before them:
`content\r13\review\gen_fd_before_F12.py`). After them: generator re-run, self-check OK, popup words 95-110;
`validate_r13.py staging\FD` ERRORS 0, WARNINGS 0 (`validate_FD_after.txt` rewritten). Types, keys and art ids unchanged.

### Confirmed (my fetch; claim -> page)

- **Wonders.** Ohalo II: SW shore of the Sea of Galilee, about 23,000 BP, six charcoal rings of brushwood huts, "hundreds
  of species", earliest small-scale cultivation "some 11,000 years before the onset of agriculture", burned after a few
  generations, found 1989 when the lake fell 9 m (`w_Ohalo_II`). Xianren: Wannian County, Jiangxi; 2012 Science; 20,000-
  19,000 BP from surrounding sediments; scorch marks; mobile foragers (`w_Xianrendong_Cave`). Chauvet: above the former bed
  of the Ardeche; 2016 study, 37,000-33,500 and 31,000-28,000, most black drawings earlier; lions, leopards, bears, hyenas;
  pair of woolly rhinos butting horns; bear prints and "nests"; rediscovered 18 December 1994 (`w_Chauvet_Cave`).
  Mezhyrich: 1965, farmer enlarging his cellar, mammoth jaw; 4 huts; some 15,000 years; bone "map", ochre-painted skull
  "drum", amber and fossil shells; Rosava / Ros (`w_Mezhyrich`). Sungir: 200 km east of Moscow, Vladimir, Klyazma;
  32,050-28,550 BCE; GI 5 pollen; more than 13,000 beads, 10,000 hours; children possibly a sacrifice (`w_Sungir`). Shigir:
  24 January 1890, 4 m, Middle Urals; 2.8 m reconstruction; carved c. 11,500, wood 12,000; "twice as old as Egypt's Great
  Pyramid" (`w_Shigir_Idol`). Cave of Swimmers: Gilf Kebir, SW Egypt; Almasy October 1933; editor's disowning footnotes;
  "as early as 8000 BC"; Rhotert / Le Quellec: dead souls (`w_Cave_of_Swimmers`). Star Carr: 9335-9275 to 8525-8440 BC;
  oldest structure; earliest carpentry in Europe; nearly 200 antler points; 21 skull-caps (`w_Star_Carr`). Yana: found 2001
  after thaw and erosion; about 32,000 cal BP; north of the Arctic Circle; "more than twice the age of any previously
  known human settlement of the Arctic"; Ancient North Siberians (`w_Yana_Rhinoceros_Horn_Site`). Cantre'r Gwaelod: Black
  Book, Maes Gwyddno, Mererid's well; Seithenyn, one of two princes in charge of the dyke, a drunkard, open floodgates;
  bells (`w_Cantre_r_Gwaelod`).
- **Stories.** Willandra: deep fresh water 50,000-19,000, people from 40,000, lunettes on the eastern shores. White Sands:
  about 60 footprints, Ruppia 23,000-21,000, doubts, pollen + OSL agree, sloth and Columbian mammoth tracks, Lake Otero
  (`w_White_Sands_National_Park`; NPS page agrees on Lake Otero and the footprints). Beringia: up to 1,000 km wide; at most
  a few thousand; isolated about 25,000 years ago (`w_Settlement_of_the_Americas`); bridge covered about 11,000 YBP; Hulten
  1937. Cosquer: 37 m; shore several km south, sea up to 100 m below; 65 stencils (27,000), 177 animals, 9 seals, 3 great
  auks, jellyfish; four fifths submerged; entrance found 1985. Missoula: dozens of floods 15,000-13,000; largest about 10
  km3 per hour (alternatives up to 17); Bretz 1923, "initially disregarded", 40-year debate. MWP-1A: 14,700-13,500, 16-25
  m in 400-500 years, source debated; Sundaland about half its maximum. Younger Dryas: 3 C / 2-6 C / up to 10 C in a few
  decades; ended with warming over about 50 years; AMOC consensus, Agassiz meltwater historically most supported,
  volcanism; Dryas octopetala abundant in Scandinavian sediments, rare in the Bolling-Allerod. Impact hypothesis: 2007
  PNAS, "widely rejected by most relevant experts due to lack of clear evidence". Ahrensburg / Stellmoor: tunnel valley
  25 km NE of Hamburg, mostly October, 650 reindeer, pine shafts, bows, intact reindeer with arrowheads in the chest
  "probably sacrifices", land now under the North and Baltic Seas. GRIP: 3029 m to bedrock at Summit, 1992. Bass Strait:
  40,000 / 8,000 / Flinders Island until about 4,000. Black Sea: 110 / 103 / 125 m; 1997; 7,600 then 8,800 years
  (c. 6800 BCE); Noah; controversial. Agassiz: perhaps 440,000 km2, about the Black Sea, larger than any lake today;
  outlets; 8,200 drainage; 8.2 event 3.3 C in under 20 years, about 150 years. Storegga: 6225-6170 BCE, 3,500 km3, 29 km
  inland, 600 km of coast (2021). Megachad: at least ten times, 1,000 by 600 km, more than 180 m, Benue / Niger;
  Bodele "the largest single source of dust on Earth". Atlit Yam: 8-12 m, 8100-7900 BP, submerged by about 7000 BP,
  well 1.5 x 5.5 m used as a refuse pit after salinisation, spotted 1984 surveying for wrecks. Bouldnor: about 11 m, 1999
  lobster, about 8,000 years ago, Solent a river valley. Wrangel: mainland about 10,000 years ago; 500-1,000 / 300-1,000;
  until about 4,000 years ago, "post-dating ... the Great Pyramid of Giza by several centuries"; olfactory receptor genes
  nonfunctional.

## 2. The gate (rule 14): no FD building or story can come alive without the Ice Age marker - PROVEN from both ends

**FD's end (XML as generated).** All ten BuildingInfos carry `PrereqInCityBuildings` = `BUILDING_HZ_MARK_ICE_AGE`
(Cantre'r Gwaelod: ICE_AGE AND DROWNED_LAND) - read with an XML parser. Engine, `c2cbuild15\Sources\CvCity.cpp`
`CvCity::canConstructInternal` lines 2900-2914: every PrereqInCityBuilding must be `isActiveBuilding` in the city, the
only waivers being `withExtraBuilding` (evaluation only), `bIgnoreBuildings` (the only caller passing it true is `CvPlayer::found`, `CvPlayer.cpp` 6417-6421, and only for
buildings with `NewCityFree` - none of FD's) and **an obsolete prerequisite** (`isObsoleteBuilding`). The
marker cannot become obsolete: `CvTeam.cpp` 6075-6085 counts a building obsolete only through its own ObsoleteTech or its
SpecialBuilding's, and DT's marker (`staging\DT\Modules\Horizons\Horizons_DT_CIV4BuildingInfos.xml`) has neither. The
marker cannot be built: `iCost -1`, `CvPlayer::canConstructInternal` line 6813 (`getProductionCost() == -1` -> false).
The 24 triggers: `iWeight -1`, `PythonCanDo canDoHzDeepTimeStory`, no plot / terrain / feature / building tags (tag
census of the generated file). The trigger's PythonCanDo runs after the city pick (`CvPlayer.cpp` 21142 vs 21519).

**DT's end (`staging\DT\Python\Contrib\HzDeepTime.py`).** The marker is wanted only `if rec.get("ice")` (`_wanted`, line
1492). `rec["ice"]` is set to 0 in `_activate` (714) and to 1 only by `_readMapScript` (676), which needs plot 0's script
data to start with `HzDT1H:` - written only by `mapfix\v4\C2C_Sol.py` line 1368, inside `iceAgePass`, which returns at
once unless the map option is Ice Age and `TERRAIN_HZ_SHELF` exists; nothing under `Assets` or `PrivateMaps` writes that
string (grep). A running game's map exists already, so the record says ice 0 for ever (`_activate` runs once:
`_ensure` only while `rec["v"]` is unset). Stories: `storyCanDo` (1682) returns False for an Act I state
(`s["act"] == 1`, all of T0-T5 in `HzDeepTimeData.STATES`) when `view["ice"]` is 0; "during" needs the state running and
"after" needs it in `seen`, and a non-ice activation only ever puts `act == 2` states into `seen` / `past` (the loop at
`_activate`), while `_schedule` skips Act I states without ice (793). All 24 FD triggers are in `HzDeepTimeData.STORIES`
with states T0-T5 (checked by import). DROWNED_LAND needs `rec["dr"]` >= 6 drowned owned plots whose baseline is water;
FD's Cantre'r Gwaelod also requires ICE_AGE, so it is closed whatever Act II/III later do.

**Residual:** none for FD. (Stories that reach `TECH_CLASSICAL_LIFESTYLE` before their state are skipped for good -
the accepted pattern of KE.)

## 3. Event mechanics (PRIMER_R11 events section; memory c2c-event-authoring-gotchas) - clear

- Scope: every EventInfo `bPickCity 1`; effects only `iGold` + `iRandomGold` + `bGameSpeedScale`, `iCulture`,
  `FreeSpecialistCounts` 1 (Priest / Artist / Scientist / Engineer) - KE's tags. No `iFood`, `Properties`,
  `iTechPercent`, `BuildingExtra*`, `AdditionalEvents`, `<Tech>`, population, negative gold (tag census: 13 tags only).
- Rewards: gold 30+15 (T0-T2) / 35+20 (T3-T5), culture 60 / 80 - under KE's era-0 ceilings (gold 60, culture 120,
  `gen_ke.py` GOLD_GAIN_MAX / CULTURE_MAX) and under KE's lowest table row (70+40, 120).
- Repeat / stack: triggers not recurring; DT allows one DT story per player per turn on its lane (turn % 8 == 5) and
  rank x 8 turns after the state's begin. Nothing stomps.
- Answerable: every story has a choice without culture (gold or a specialist), 2-3 choices each, all real trade-offs
  (one-off gold vs culture vs a permanent specialist).
- `iMinPopulation` 1/1/2/2/3/3 by state; world news names `%s1_civ_adjective` and `%s2_city`, popups `%s2_city` only
  (generator check).

## 4. Wonders: numbers, duplicates, technology fit - clear

- Costs are the house rule at each column, identical to the live wonders of the same column in
  `research\wonders_col1_30_r13.tsv` (col 2: 90, 5: 180, 6: 210, 8: 270, 10: 336, 11: 372, 12: 408, 14: 480; NWs col 3:
  40 = core Captured Fire, col 7: 80). World Wonders at 1.01-1.15 x the Prehistoric median (`wonder_rebalance.py`
  value model) - inside 1.0-1.6. The two NWs (value 6.6 / 3.4) are weaker than live NWs of their columns (Captured
  Fire at 40 hammers: health, happiness, culture 5, production +10 percent). No global effects, no per-pop yields.
- Duplicates: no live building of any of the ten names (`_work\dupcheck_fd.txt`, re-grepped by me in `Assets` XML):
  Chauvet, Star Carr, Cosquer, Stellmoor and Ain Mallaha appear only as passing mentions in other pedias (see N2).
- Technology fit: each reason is real (Gathering / Ohalo's plants, Cooking / scorched pots, Natural Pigments / charcoal
  and ochre, Bone Working / bone houses, Bead Making / beads, Woodworking / larch, Pictographs / rock art, Ritual Masks /
  frontlets, Sewing / needles, Oral Tradition / legend). All columns 2-14 = Prehistoric, allowed for FD only (decision 16).

## 5. Texts - clear after the fixes

ASCII, no percent, no markup (generator check); popups 95-110 words, pedias in 60-120; museum voice; no living person
named; every story names the real place in the telling and the player's city only as "their own" lake / shore / road.

## NOTE (no change needed)

- N1. Art defines `ART_DEF_BUILDING_HZ_*` / `ART_DEF_MOVIE_HZ_*` are not in FD (left to the art tools, as KB): the tools
  agent must create them before install, or the validator of the install stage will flag them.
- N2. Passing overlaps with live pedias: Star Carr (core `TXT_KEY_TECH_CARPENTRY_PEDIA`), Stellmoor bows (core
  `TXT_KEY_UNIT_RED_FOX_ARCHER_PEDIA`, `TXT_KEY_BUILDING_GREAT_HOLMEGAARD_HUNT_PEDIA`), Ain Mallaha (pack MA
  `TXT_KEY_UNIT_HZ_WILD_HARVESTERS_PEDIA`), Chauvet (pack WA folklore pedias), Cosquer (core Harpoon Making). Brief
  mentions, consistent with FD; acceptable. The core `TXT_KEY_BONUS_MAMMOTH_PEDIA` calls the Wrangel mammoths "dwarf"
  (`w_Woolly_mammoth`: "not small enough to be considered island dwarfs") - core text, not ours; FD does not repeat it.
- N3. In the running game the ten wonders show in the Civilopedia with "Requires an Ice Age world" - the KB pattern.

## For the author (judgement calls; nothing here blocks)

Points 1-3 are DONE (applied by the reviewer as F12-F14 on the team lead's instruction, 2026-12-05); kept below for
the record. Point 4 stands (YA's Cave of Swimmers retelling is item 1 of `review_YA.md`).

1. Ohalo II pedia: "the earliest known evidence of small-scale plant cultivation" is stated flatly by `w_Ohalo_II`; it is
   one team's reading of the weed seeds. Consider "what its excavators read as the earliest ...".
2. T3 "Where the giants went": "in the Americas about 13,000 years ago, both times as people spread there" sits beside
   T0's White Sands footprints of 23,000-21,000 years. Consistent with the source, but a reader of both stories may stumble;
   "both times in the age when people spread there" or "after people had come" would avoid it.
3. Cave of Swimmers "as early as 8000 BC" rests on `w_Cave_of_Swimmers` alone (no second source reached). It is hedged
   ("thought to", "as early as"); keep or soften to "from the wet millennia of the African Humid Period".
4. Coordinator: the author's note that YA must not retell Gobero, Megachad and the Cave of Swimmers stands; and FD's
   factcheck_FD.md still lists the pre-review wording of F1-F11 (the generator's facts column and this review are current).
