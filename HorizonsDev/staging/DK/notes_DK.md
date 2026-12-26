# Batch DK - the Chronicle (round 8 "Crescendo", destiny batch) - notes

Author `r8-dk`, 2026-11-15. Brief: `content\r8\AUTHOR_BRIEF_R8.md` (Destinies), `content\ROUND8_GUIDE.md` 1-3, 5.1-5.3,
5.6, 14, 15. `SRC` = `HZ\engine\c2c\Sources`.

## 1. Files

| file | what |
|---|---|
| `Modules\Horizons\Horizons_DK_CIV4BuildingInfos.xml` | 4 stations (Hall NW, 2 markers, finale WW), 8 ordinary buildings, 4 World Wonders, the Epilogue reward (17 entries) |
| `Modules\Horizons\Horizons_DK_CIV4ProjectInfo.xml` | the three-project chain |
| `Modules\Horizons\Horizons_DK_CIV4EventTriggerInfos.xml`, `..._CIV4EventInfos.xml` | 6 chronicle events + the Epilogue, 3 choices each (21 events) |
| `Modules\Horizons\Horizons_DK_CIV4NewConceptInfos.xml` | 2 concept pages (`CONCEPT_HZ_DK_CHRONICLE`, `CONCEPT_HZ_DK_CHRONICLE_ROAD`) |
| `XML\GameText\Modules\Horizons\Horizons_DK_CIV4GameText.xml` | 116 texts (the four technologies' name / pedia / quote / strategy included) |
| `techs_DK.tsv` | the four technologies (advisor, flavours, effect, quote source) |
| `art_DK.tsv` | 40 rows: 4 tech icons, 17 building icons, 6 splashes (Hall, finale, 4 World Wonders), 3 project icons + 3 splashes, 7 event pictures |
| `_work\gen_dk.py` | the generator (ONE table; `--table` prints the table below) |
| `_work\verify_dk.py` | my checker (1,361 checks) |

Run order: `python _work\gen_dk.py` -> `python _work\verify_dk.py` -> `python HZ\content\r8\tools_wip\validate_r8.py HZ\staging\DK`.

## 2. What I made

| name | class | technology | cost | effect |
|---|---|---|---|---|
| Hall of the Ages | station 1, NW | Deep-Time Archives (CT) | 9,310 | +15 research +30 culture, 2 Artist slots, every Museum +2 culture, 3 Great Artist points, +15 tourism +15 education; needs CAPSTONE_TALE and CAPSTONE_BRUSH (1 each, no scaling) |
| The Crafts Remembered | station 2, marker | - | -1 | capital +25 research +50 culture +3 happy; +10 percent Great People everywhere; +3 percent research +5 percent culture empire-wide |
| The Wonders Kept | station 3, marker | - | -1 | capital +25 gold +50 culture +50 tourism; +1 happy in every city; +3 percent gold +5 percent culture empire-wide |
| The Long Chronicle | station 4, finale WW | Ancestral Reconstruction | 150,000 | golden age on completion, +3 happy in every city, +25 percent Great People, +5/+10/+25 percent gold/research/culture empire-wide, +300 research +500 culture, 5 Great Artist points; needs stations 1-3 and a city of more than 40 while it is built; hurry 10000; iConquestProb 0 |
| A Possession for All Time | Epilogue reward (iCost -1) | - | -1 | +2 happy +2 health in every city, +15 percent Great People, +10/+10/+15 percent gold/research/culture empire-wide, +200 research +300 culture |
| Marker Stoneworks | ordinary, Earth | Deep-Time Semiotics | 5,905 | +12 culture, +1 health, +5 tourism |
| Plaque Engravers' Works | ordinary, space | Deep-Time Semiotics | 5,905 | +0.75 culture per citizen, 2 Artist slots |
| The Landscape of Thorns | WW, Earth | Deep-Time Semiotics | 35,430 | +40 culture (doubles), +1 health in every city, every Marker Stoneworks +3 culture, Great Artist points; pop 20 + Marker Stoneworks |
| Language Nest | ordinary, every Sol category | Living Heritage | 8,755 | +2 happy, +20 culture, +10 education |
| Atelier of Living Treasures | ordinary, Earth | Living Heritage | 8,755 | +5 gold +25 culture, 2 Artist slots, Great Artist points, +10 tourism; needs a Museum |
| Hokule'a | WW, Earth, coastal | Living Heritage | 52,530 | +50 culture (doubles), +1 happy in every city, every Language Nest +4 culture, Great Artist points; pop 20 + Language Nest |
| Office for Future Generations | ordinary, every Sol category | Millennial Institutions | 9,805 | -10 percent maintenance, +2 health, +1 happy |
| Perpetual Trust House | ordinary, space | Millennial Institutions | 9,805 | +1 gold per citizen, +10 percent gold |
| The Halberstadt Organ | WW, Earth | Millennial Institutions | 58,830 | +50 culture (doubles), +25 percent culture here, every Office for Future Generations +3 culture, the 10,000 Year Clock +25 culture, Great Artist points; pop 25 + Office |
| Reconstruction Laboratory | ordinary, Earth + space | Ancestral Reconstruction | 10,555 | +30 research +20 culture, 2 Scientist slots, Great Scientist points, +15 education |
| Lineage Archive | ordinary, space | Ancestral Reconstruction | 10,555 | happiness of 5 percent of the population, +0.5 culture per citizen |
| The Book of All Who Lived | WW, space | Ancestral Reconstruction | 63,330 | +200 research +200 culture, +10 percent Great People everywhere, every Reconstruction Laboratory +10 research +5 culture, every Lineage Archive +10 culture, the Encyclopedia Galactica +50 research +25 culture, Great Scientist points; Lineage Archive + more than 80 people while built |
| The Universal Catalogue | project 1 (team) | Deep-Time Semiotics | 47,240 | +5 percent research and culture in every city |
| The Copies on Every World | project 2 (team) | Millennial Institutions | 78,440 | +1 happiness in every city; needs project 1 |
| The Deep-Future Deposit | project 3 (team) | Ancestral Reconstruction | 84,440 | +5 percent research +10 percent culture in every city; needs project 2 |

Events (all `iWeight -1`, not recurring, `bPickCity` + one required building of this batch, world news, choice 1 =
festival turns only, NOT paced): `EVENTTRIGGER_HZ_DK_HALL`, `_CRAFTS`, `_WONDERS` (stations 1-3), `_THORNS`, `_ORGAN`,
`_ALL_WHO_LIVED` (the road's great moments: three of its wonders), `_EPILOGUE` (the finale; every choice grants A
Possession for All Time, plus 20 festival turns / 2 Great Artist specialists / 2 Great Scientist specialists).
Other choices: a permanent commerce bonus on the trigger's own building in that city, or one great person (a UNIT
only where the building is Earth-only - Hall, Thorns, Organ; a free great SPECIALIST where the city may be in space -
markers, Book, Epilogue; batch AO's rule).

Counts: technologies 4 (texts + tsv), stations 4, ordinary buildings 8 (6 of them serve space cities), World Wonders 4
(1 in space) + the finale, event-only building 1, projects 3, triggers 7, events 21, concept pages 2, art rows 40.

## 3. Decisions (and what the coordinator may want to change)

1. **Six chronicle events + the Epilogue, without two popups on the finale's turn.** Guide 5.3 asks one event per
   station and two great moments; the brief asks "6 chronicle events + the EPILOGUE". I gave stations 1-3 an event
   each, made the Epilogue the finale's event (a second finale popup on the same turn would only repeat it), and
   gave the road THREE great moments (Landscape of Thorns, Halberstadt Organ, Book of All Who Lived) - 6 + Epilogue.
2. **Culture condition from batch DA.** Guide 5.2 says "legendary culture"; DA's victory file says
   `CULTURELEVEL_MONUMENTAL` x 3 (spec 1, notes_DA 3.5). `gen_dk.py` READS DA's file and writes the level into the
   finale's Help / Strategy and the concept page ("three cities of Monumental culture"); `verify_dk.py` checks that
   the texts match DA. If the coordinator changes DA to Legendary, re-running `gen_dk.py` follows. (R8-V9 warns
   about DA, not about DK.)
3. **Finale:** on Ancestral Reconstruction (the last Chronicle technology), 150,000 hammers (not the table's 63,330 -
   guide 5.1), no cost-modifier ratings (as the Coordinator), every Sol map category, `ConstructCondition` population
   > 40 (one-time, asked while in the queue), `iConquestProb 0` like the Dyson Swarm Coordinator: a conqueror cannot
   capture it and win with it. Validator WARN "World Wonder without iConquestProb 100" accepted for that reason.
   `bGoldenAge`: one golden age when it is BUILT (`CvCity::setupBuilding`, bFirst branch, SRC CvCity.cpp 14422-14468).
4. **Markers** (`iCost -1`, no technology, `bNeverCapture`, `bNukeImmune`, Help with the exact rule, every Sol map
   category, no instance limit so they stay out of the Mastery wonder count - ENDGAME 10c) carry modest real effects
   in the capital and empire-wide; they are a reward, not a prize. Help texts say "checked every fifth turn" and
   "placed again if the capital is lost", as notes_DA 5 describes the Python.
5. **The reward building** (`BUILDING_HZ_POSSESSION_FOR_ALL_TIME`, "A Possession for All Time", after Thucydides) is
   event-only: validator WARN "no PrereqTech" is deliberate (live precedent: round 4's memorials, round 5's Library
   of Sol). Not a station: no threshold, name not in the `BUILDING_HZ_CHRONICLE_*` family so DA's tables never take
   it for one.
6. **Build beside the live wonders:** the Halberstadt Organ adds culture to the 10,000 Year Clock, the Book of All Who
   Lived adds research and culture to the Encyclopedia Galactica (both `GlobalBuildingExtraCommerces`, effective only
   for their owner). The Hall adds culture to every live Museum. Nothing of theirs is repeated.
7. **Space:** guide 5.3 says "most of them for space cities": Plaque Engravers, Perpetual Trust House, Lineage Archive,
   the Book (space only), Language Nest and Office for Future Generations (every world), Reconstruction Laboratory
   (Earth + space). Every building with a non-Earth category has `iHurryCostModifier 10000` (R8-B14), also the mixed
   ones - so an Earth city cannot buy a Language Nest with gold either. Coordinator: say if mixed buildings should
   keep 100.
8. **No re-homes.** The only candidate the scout named, Historical Recreation (on the capstone), sits behind the
   History Repair Center and the Time Machine - time-travel content, not reconstruction from evidence; left alone.
   No `gp_names` / `hints` (not asked of destiny batches).
9. **Technology effect:** only Living Heritage has one (`iHappiness:1`) - one of four, within "a third".
10. No `VictoryPrereq` anywhere; `VictoryThresholds` (VICTORY_HZ_CHRONICLE 1) on exactly the four stations.
11. **Beside batch CT** (coordinator, 2026-11-15): the live Rosetta Project is CT's re-home onto Deep-Time Archives, and
    CT builds the Glass Memory Vault, Orbital Memory Vault and Lunar Archive there (`staging\CT\notes_CT.md`). DK
    builds none of these subjects: its space buildings are message plates, endowments and lineage archives, and its
    last project (sealed deep-future copies) is an undertaking on a later technology, not an archive building. The
    finale's pedia only names the nickel Rosetta disc as a forerunner; no DK entry names a CT Type.

## 4. Engine facts used (read myself)

* `bWater` on a building = the city must be coastal (`CvCity::isValidBuildingLocation`, SRC CvCity.cpp 18292-18304) -
  Hokule'a.
* `bGoldenAge`: `CvCity::setupBuilding` gives `getGoldenAgeLength() + 1` golden-age turns only on the first real build
  (CvCity.cpp 14422, 14463-14468) - not when a city changes hands.
* `ConstructCondition` / `Greater` / `ATTRIBUTE_POPULATION`: shape copied from the live AX and OH entries.
* Event grants of an `iCost -1` building (`Building` + `iBuildingChange 1`) and great specialists through
  `FreeSpecialistCounts`: live in rounds 4-6 (memory c2c-event-authoring-gotchas; batch AO `emit_event`).
* Everything about victories, markers, Mastery: ENGINE_FACTS_R8_ENDGAME 1b, 8a, 8b, 10; notes_DA 2 and 4.

## 5. Sources of facts and quotations

Quotations (all genuine, sources in `techs_DK.tsv`):
* Deep-Time Semiotics: "This place is a message... and part of a system of messages... pay attention to it! Sending
  this message was important to us." - the WIPP marker message of the Sandia study SAND92-1382 (Trauth, Hora,
  Guzowski, printed November 1993); wording from Wikipedia "Long-term nuclear waste warning messages" (fetched).
* Living Heritage: "This intangible cultural heritage, transmitted from generation to generation, is constantly
  recreated by communities and groups..." - UNESCO Convention for the Safeguarding of the Intangible Cultural Heritage,
  Article 2.1, adopted 17 October 2003 (ich.unesco.org/en/convention, fetched: beginning of the sentence and date).
* Millennial Institutions: "...it becomes a partnership not only between those who are living, but between those who
  are living, those who are dead, and those who are to be born." - Edmund Burke, Reflections on the Revolution in
  France (1790), pp. 143-144 (Wikiquote, fetched).
* Ancestral Reconstruction: "But the iniquity of oblivion blindly scattereth her poppy, and deals with the memory of
  men without distinction to merit of perpetuity." - Sir Thomas Browne, Hydriotaphia, Urn Burial (1658), ch. V
  (Wikiquote, fetched; the tool truncated after "memory of men...", the rest is the standard text of the sentence).
* "A possession for all time" (Hall pedia, reward pedia, Epilogue): Thucydides 1.22, Crawley's translation ("not as an
  essay which is to win the applause of the moment, but as a possession for all time") - from memory, standard.

Facts (fetched pages unless marked):
* Lincos 1960 (Freudenthal); Arecibo message 16 Nov 1974, 1,679 bits, M13; Voyager records 1977; Pioneer plaques 1972
  / 1973 by Sagan and Drake, 14 pulsars - standard facts, from memory (plan row and scout page say the same).
* Sebeok, Communication Measures to Bridge Ten Millennia, 1984, Battelle Office of Nuclear Waste Isolation, for the
  Human Interference Task Force (Wikipedia "Thomas Sebeok", via search).
* WIPP marker study: Sandia 1993, expert panels; Landscape of Thorns by Michael Brill (BOSTI; died 2002), drawings by
  another artist (not named, possibly living); the adopted plan uses berms and granite monuments (search results:
  osti.gov SAND92-1382 record, Hyperallergic, a blog; Wikipedia). WIPP depth about 650 m, defence transuranic waste -
  from memory.
* Japan 1950 Law for the Protection of Cultural Properties; "preservers of important intangible cultural properties";
  yearly grant of 2 million yen; crafts: ceramics, textiles, lacquerware, metalwork, papermaking (Wikipedia "Living
  National Treasure (Japan)"). I REMOVED "from 1955", "South Korea 1962" and "UNESCO 1993", which the pages did not
  confirm; kept "South Korea has its own system" and "UNESCO has published guidelines" (Wikipedia "Living National
  Treasure (South Korea)").
* Kohanga reo: first in Wainuiomata 1982, more than 300 three years later, Fijian / Samoan / Tongan / Rarotongan
  copies (Wikipedia "Kohanga reo"). Punana Leo: organisation 1983, first preschool 1984 at Kekaha, Kauai, "voice nest"
  (Wikipedia "Punana Leo").
* Hokule'a: launched 8 March 1975; sailed 1 May - 4 June 1976 Honolua Bay (Maui) - Papeete, navigator Mau Piailug,
  name = star of gladness, Arcturus; Malama Honua 2014-2017 (Wikipedia "Hokule'a"). PVS founded 1973 by Ben Finney
  (anthropologist), Herb Kawainui Kane (artist), Tommy Holmes (sailor) (Wikipedia "Polynesian Voyaging Society"). Finney
  1933-2017, co-edited Interstellar Migration and the Human Experience (1985, UC Press, with Eric M. Jones) (Wikipedia
  "Ben Finney").
* Hebrew revival, Ben-Yehuda in Jerusalem 1881 - from memory, standard.
* Ise every 20 years since 690, 62nd in 2013; Kongo Gumi 578-2006; Long Now 1996; Hungary's commissioner 2008; Wales'
  Act 2015 - from memory, standard (the plan row states the same).
* Franklin: codicil 1789, 1,000 pounds to Boston (and Philadelphia), 200 years, loans to young workmen, Boston's
  technical school opened 1908 (Wikipedia "Benjamin Franklin Cummings Institute of Technology"; Philadelphia's equal
  share from memory).
* Halberstadt: ORGAN2/ASLSP (Cage 1987, from ASLSP 1985), St. Burchardi, start 5 Sep 2001 with a rest, first sound 5 Feb
  2003, end 5 Sep 2640, 639 years = cathedral organ about 1361 to 2000, sandbags on the pedals (Wikipedia "As Slow as
  Possible").
* Fyodorov, Philosophy of the Common Task 1906 / 1913 by his disciples - from memory, standard. Tsiolkovsky "spent
  three years attending a Moscow library" where Fyodorov worked (Wikipedia "Konstantin Tsiolkovsky"); I removed the
  claim that Fyodorov's ideas shaped him.
* Gerasimov 1907-1970, facial reconstruction, Yaroslav the Wise 1938, Ivan the Terrible 1953 (Wikipedia "Mikhail
  Mikhaylovich Gerasimov").
* Neanderthal draft genome 2010 (Paabo, Leipzig; Nobel 2022), Denisovans from a finger bone 2010, griefbot chatbots
  2016, Richard III found 2012 in Leicester and identified by mtDNA 2013 - from memory, standard.
* Crypt of Civilization: Oglethorpe University (Brookhaven, near Atlanta), sealed May 1940, to open 8113 (Wikipedia).
  UNESCO Memory of the World 1992 - from memory, standard. World Heritage Convention 1972 - from memory, standard.
* Otlet and La Fontaine, Repertoire Bibliographique Universel, Brussels 1895, more than 15 million cards by 1934
  (Wikipedia "Paul Otlet").
* LOCKSS: Stanford University Libraries 1999, "Lots of Copies Keep Stuff Safe" (Wikipedia "LOCKSS").
* "More than a hundred billion people have lived" - demographers' estimates (Population Reference Bureau: about 117
  billion) - from memory; the text says only "more than a hundred billion".
* The web-search budget of the session ran out mid-way; the remaining checks were done by fetching encyclopedia pages
  directly, as the brief allows.

## 6. Doubts / for the coordinator

* Marker effects and the reward's numbers are my judgement (the envelope: Departure Halls, the Library of Sol, the
  Registry of Sol-Born Nations); the reviewer may want them smaller.
* Event bodies of the great moments are told as happening in the player's city (an old woman who heard the first
  note; the hundred-billionth page) - game fiction around real objects, as rounds 4-6 did.
* `iHurryCostModifier 10000` on the mixed Earth + space buildings (decision 7).
* The Hall is Earth-only, like the live wonders it boosts; the capstones TALE / BRUSH are presumably Earth buildings.
* Concept page titles "Destiny - The Chronicle" / "Destiny - The Road of the Chronicle": batch DA's "Five Destinies"
  pages may want a shared prefix; easy to change in `CONCEPTS`.

## 7. Proof

* `python _work\gen_dk.py` -> `gen_dk: 17 buildings (FINALE 1, MARKER 2, NW 1, REG 8, REWARD 1, WW 4), 3 projects, 7
  triggers, 21 events, 2 concepts, 116 text entries, 40 art rows; victory culture rule: three cities of Monumental
  culture`
* `python _work\verify_dk.py` -> `verify_dk: 1361 checks, 0 failures`
* `python HZ\content\r8\tools_wip\validate_r8.py HZ\staging\DK` -> `ERRORS: 0   WARNINGS: 2` (finale iConquestProb 0
  and the reward without PrereqTech, both deliberate, section 3).

## 8. Revert

Delete `Assets\Modules\Horizons\Horizons_DK_*` and `Assets\XML\GameText\Modules\Horizons\Horizons_DK_CIV4GameText.xml`.
Caution: without DK the Chronicle victory has only its culture condition left (no building threshold) - batch DA must
then be removed too, or every team with three Monumental cities wins (ENDGAME 1b; DA's tools refuse that state).
