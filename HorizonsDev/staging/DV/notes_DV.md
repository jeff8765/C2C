# Batch DV - the Voyage (round 8 "Crescendo", destiny batch): notes

Author `r8-dv`, 2026-11-15. Reviewer: `r8-rev-destiny`. Survey the stars, send the precursors, send four of the
twelve ships (round 6's six worldships, this batch's six seedships), wait for word of landfall, build the Beacon of the
Daughter Worlds; its Epilogue grants The Long Conversation.

## 1. Files and run order

| file | content |
|---|---|
| `Modules\Horizons\Horizons_DV_CIV4BuildingInfos.xml` | 22 buildings: 5 stations, the Epilogue's reward, 7 ordinary, 3 World Wonders, 6 Departure Halls |
| `Modules\Horizons\Horizons_DV_CIV4UnitInfos.xml` | 6 seedships, one `<Action>` each (AX's `MISSION_HZ_DEPART`, own outcome, embedded Python) |
| `Modules\Horizons\Horizons_DV_CIV4ArtDefines_Unit.xml` | 6 unit art defines (core Seedship model, scale 0.65, own buttons) |
| `Modules\Horizons\Horizons_DV_CIV4OutcomeInfos.xml` | `OUTCOME_HZ_SEEDSHIP_DEPART` (AX's outcome shape, own message) |
| `Modules\Horizons\Horizons_DV_CIV4ProjectInfo.xml` | the megaproject chain, 3 team projects |
| `Modules\Horizons\Horizons_DV_CIV4EventTriggerInfos.xml` / `..._EventInfos.xml` | 6 chronicle events + `EVENTTRIGGER_HZ_DV_EPILOGUE`, 20 choices |
| `Modules\Horizons\Horizons_DV_CIV4NewConceptInfos.xml` | 2 concept pages |
| `XML\GameText\Modules\Horizons\Horizons_DV_CIV4GameText.xml` | 157 keys (the five technologies' four texts included) |
| `techs_DV.tsv`, `art_DV.tsv` (52 rows) | technology rows; picture requests |
| `_work\gen_dv.py` | THE table; writes everything above plus `py_check\<PythonName>.py` and `py_check\table.txt` |
| `_work\verify_dv.py` | batch checker (640 checks), design restated, compares the seedships with AX's staged files |
| `py_check\` | `check_py.py` + `stub_test.py` copied from AX (only ship table, news text, keys and stack expectations changed), `run_py24.ps1` unchanged, the 6 blocks, outputs |

Run: `python _work\gen_dv.py` -> `python _work\verify_dv.py` -> `python py_check\check_py.py` (runs the stub test in
Python 3 and in the game's python24.dll from the 32-bit PowerShell) -> `python HZ\content\r8\tools_wip\validate_r8.py
HZ\staging\DV`. Last results: `self-check OK`; `verify_dv: 640 checks, all passed`; `check_py`: 122 static checks +
297 stub checks, `CHECK RESULT: all checks passed`, python24.dll and Python 3 result files identical;
`validate_r8: ERRORS: 0 WARNINGS: 8` (section 6); `names_r8.py --batch DV`: 0 clashes.

## 2. Types other batches need (DA's data generator, the civic "Beyond the Cradle")

Seedship units: `UNIT_HZ_SEEDSHIP_LALANDE_21185`, `UNIT_HZ_SEEDSHIP_GLIESE_1061`, `UNIT_HZ_SEEDSHIP_LUYTENS_STAR`, `UNIT_HZ_SEEDSHIP_WOLF_1061`, `UNIT_HZ_SEEDSHIP_GLIESE_1002`, `UNIT_HZ_SEEDSHIP_TRAPPIST_1`

Their Departure Halls: `BUILDING_HZ_DEPARTURE_LALANDE_21185`, `BUILDING_HZ_DEPARTURE_GLIESE_1061`, `BUILDING_HZ_DEPARTURE_LUYTENS_STAR`, `BUILDING_HZ_DEPARTURE_WOLF_1061`, `BUILDING_HZ_DEPARTURE_GLIESE_1002`, `BUILDING_HZ_DEPARTURE_TRAPPIST_1`

Stations: `BUILDING_HZ_VOYAGE_CARTOGRAPHY`, `_PRECURSORS` (built National Wonders), `_FLEET_AWAY`, `_LANDFALL` (markers,
granted by HzCrescendo.py), `_FINALE` (World Wonder); each carries `VictoryThresholds VICTORY_HZ_VOYAGE 1`; no
`VictoryPrereq` anywhere. Epilogue trigger `EVENTTRIGGER_HZ_DV_EPILOGUE`; its reward `BUILDING_HZ_VOYAGE_LONG_CONVERSATION`
(event-only, no threshold). Outcome `OUTCOME_HZ_SEEDSHIP_DEPART`; Python modules `HzDvDepart<Star>`; news key
`TXT_KEY_HZ_DV_DEPARTURE_NEWS` (read only by the Python, like AX's).

## 3. What the batch holds

| Type (BUILDING_ / UNIT_ / PROJECT_) | name | class | technology | cost | effect |
|---|---|---|---|---|---|
| HZ_VOYAGE_CARTOGRAPHY | Institute of Stellar Cartography | station 1, NW | Exo-Earth Imaging (CL) | 9,310 | +60 research, +20 culture, +10 % research, 3 Scientist posts, Great Scientist points; needs capstones LENS + WING (1 each, no scaling) |
| HZ_VOYAGE_PRECURSORS | Precursor Probe Program | station 2, NW | Interstellar Precursors | 14,410 | +80 research, +20 espionage, 2 Engineer + 2 Scientist posts, Great Engineer points, +10 research on every Dust Laboratory; needs station 1 |
| HZ_VOYAGE_FLEET_AWAY | The Fleet Is Away | station 3, marker | - | -1 | +1 happiness in every city, +250 culture in the capital |
| HZ_VOYAGE_LANDFALL | Word of Landfall | station 4, marker | - | -1 | +2 happiness and +10 % culture in every city |
| HZ_VOYAGE_FINALE | Beacon of the Daughter Worlds | finale, WW | Interstellar Laser Links | 150,000 | golden age, +3 happiness and +10 % research +15 % culture everywhere, +500 culture, 2 settled Great Scientists + 2 Great Artists; needs stations 1-4 |
| HZ_VOYAGE_LONG_CONVERSATION | The Long Conversation | Epilogue reward | - | -1 | +2 happiness, +2 health, +10 % research and culture, +25 % great people everywhere |
| HZ_INTERSTELLAR_DUST_LAB | Interstellar Dust Laboratory | ordinary, orbital | Interstellar Precursors | 7,205 | +35 research, +10 % research, 1 Scientist |
| HZ_REHEARSAL_HABITAT | Rehearsal Habitat | ordinary, orbital | Worldship Societies | 8,755 | +3 happiness, +1 health, +20 culture, crime -10 |
| HZ_FOUNDER_REGISTRY | Founder Lineage Registry | ordinary, orbital | Worldship Societies | 8,755 | +3 health, +20 research, 2 Doctors, disease -10 |
| HZ_OPTICAL_DEEP_SPACE_TERMINAL | Optical Deep Space Terminal | ordinary, orbital | Interstellar Laser Links | 9,105 | +30 research, +20 espionage, +1 trade route, 1 Scientist |
| HZ_MAGSAIL_PROVING_GROUND | Magnetic Sail Proving Ground | ordinary, orbital | Interstellar Deceleration | 9,805 | +40 production, +10 % production, 1 Engineer |
| HZ_EMBRYO_CRYOBANK | Embryo Cryobank | ordinary, orbital | Embryo Colonization | 9,805 | +30 food, +2 health, +15 research |
| HZ_SEEDSHIP_FITTING_DOCK | Seedship Fitting Dock | ordinary, orbital, needs the Worldship Yard | Embryo Colonization | 9,805 | the six seedships +30 % production here, +20 production, 2 Engineers |
| HZ_TAU_MISSION | TAU Mission | WW, deep space, needs a Dust Lab | Interstellar Precursors | 43,230 | +60 research, +30 culture, +15 % research, GS points, +40 research on the Institute, +10 on every Dust Lab |
| HZ_LONG_REHEARSAL | The Long Rehearsal | WW, orbital, needs a Rehearsal Habitat | Worldship Societies | 52,530 | +60 culture, +4 happiness, +25 % great people, Great Artist points, +2 happiness in every city with a Rehearsal Habitat |
| HZ_RENDEZVOUS_LASER | Rendezvous Laser Array | WW, deep space, needs a proving ground | Interstellar Deceleration | 58,830 | +1 production per citizen, +40 culture, GE points, +10 gold +10 research on every proving ground |
| 6 x HZ_DEPARTURE_<STAR> | <Star> Departure Hall | event-only (AX rule) | - | -1 | city +n/4 happiness, +8n culture, +8n research, 3 GS points; every city +1 happiness, +2 % research |
| PROJECT_HZ_DV_NEAR_STAR_CENSUS | Census of the Near Stars | team project 1 | Interstellar Precursors | 57,640 | +5 % research everywhere |
| PROJECT_HZ_DV_FOUNDERS_CHARTER | The Founders' Charter | team project 2 (needs 1) | Worldship Societies | 70,040 | +2 happiness everywhere |
| PROJECT_HZ_DV_LASER_NETWORK | Interstellar Laser Network | team project 3 (needs 2) | Interstellar Laser Links | 72,840 | +10 % culture everywhere |

Seedships (n = citizens who leave as wardens; at least 100 stay; voyage at about 4.5 % of light speed):

| unit | star, ly | technology | cost | n | culture burst | voyage |
|---|---|---|---|---|---|---|
| LALANDE_21185 | Lalande 21185, 8.3 | Embryo Colonization | 12,000 | 10 | 6,000 | ~200 years |
| GLIESE_1061 | Gliese 1061, 12.0 | Interstellar Deceleration | 14,000 | 12 | 7,000 | ~280 |
| LUYTENS_STAR | Luyten's Star, 12.3 | Ecosynthesis | 17,000 | 12 | 8,000 | ~290 |
| WOLF_1061 | Wolf 1061, 14.1 | Planet Engineering | 19,000 | 14 | 9,000 | ~340 |
| GLIESE_1002 | Gliese 1002, 15.8 | Artificial Planets | 20,000 | 16 | 10,000 | ~380 |
| TRAPPIST_1 | TRAPPIST-1, 40.7 | Stellar Computing | 21,000 | 18 | 11,000 | ~970 |

Ecosynthesis requires Embryo Colonization and Planet Engineering requires Interstellar Deceleration in the plan, so
the later ships come after the technologies their texts rely on. All cheaper and smaller than every worldship (AX:
16,000-66,000 hammers, 20-40 citizens).

Chronicle (iWeight -1, not recurring, every game, bPickCity + BuildingsRequired + iNumBuildings 1, unpaced, pure XML,
world news for rivals, three free-of-price choices each, at least one without gold or culture): CARTOGRAPHY (station
1), PRECURSORS (2), FLEET_AWAY (3), LANDFALL (4), FIRST_SEEDSHIP (any of the six seedship halls), STOPPED_BY_LIGHT (the
Rendezvous Laser Array: a test sail braked by the reflected beam), EPILOGUE (the finale; both choices grant The Long
Conversation, one adds 20 festival turns, the other 50,000 culture). No `iTechPercent`, no food effects, no chains;
building bonuses only where the trigger requires exactly that building.

Concept pages: `CONCEPT_HZ_DV_VOYAGE` "Destiny: the Voyage" ("The Voyage" is the victory's name), `CONCEPT_HZ_DV_VOYAGE_ROAD`
"The Road of the Voyage".

## 4. The seedships are batch AX's worldships (the brief: copy the proven pattern)

`verify_dv.py` section 2 compares each seedship element by element with AX's staged worldship in the same position:
same elements in the same order; only Type, its three text keys, the art define, the outcome Type, `PrereqTech`, `iCost`
(always lower), the culture `Adapt` constant and `PythonName` differ. Each Python block is AX's block with eight exact
substitutions (news key, ship text key + the six news arguments, the two population tests, `changePopulation`, the hall
Type, the two display strings) and nothing else - proven by applying the substitutions to AX's block and comparing the
whole text. Mission: AX's live `MISSION_HZ_DEPART` (no new mission). Outcome: AX's tags and flags, own Type and message.
Art define: AX's with own button and the core Seedship scale 0.65 (AX 0.85), so a seedship looks smaller.
Python checks: every API call bound with the right argument count, Python 2.4 screen, stub test (49 cases per ship +
stacks) identical in python24.dll and Python 3. Everything AX's notes say about Depart (food store cut, no clamp in
`changePopulation`, AI never trains or departs, `bNeverCapture` halls, gold can still hurry at 100x) holds unchanged.
Halls keep AX's formula and rule (iCost -1, no technology, no world limit, destroyed on capture) and the Type form
`BUILDING_HZ_DEPARTURE_<STAR>` batch DA collects.

## 5. Decisions

* Station 1 and 2 may stand on Earth or in an orbital city (the capstones are Earth wonders; the AI can build them);
  everything else of the road is orbital or deep space. All non-Earth buildings `iHurryCostModifier 10000`, also the
  two stations (they can be orbital).
* The finale has `iConquestProb 0` like the Dyson Swarm Coordinator (a captured Beacon is destroyed, not handed to the
  conqueror with its threshold). Its golden age (`bGoldenAge`), happiness, research, culture and four settled great
  specialists make it worth 150,000 where the victory is off.
* Markers carry modest effects (the guide allows; they reward the road). Their Help states the exact condition of
  PYTHON_SPEC_R8 2.1 / DA's notes (re-granted while the condition holds if the capital falls).
* Time: the texts say plainly that the crossings take generations (200 to 970 years at a few percent of light speed),
  that news takes as many years as the star is light-years away, and that the game folds the generations into the 40
  turns of Word of Landfall.
* Embryo colonisation's ethics are named as disputed in the technology and in the first-seedship event.
* The Voyage is human-led (DECISIONS_R8): the AI never trains or departs a ship, so no AI reaches station 3.
  At most three teams can ever complete it (four of twelve world-unique ships each).

## 6. Validator warnings (all intended)

`validate_r8`: 8 warnings - the finale without `iConquestProb 100` (Coordinator precedent, above); "no PrereqTech" on
the Epilogue reward and the six halls (event-only, AX / QZ rule). An earlier run warned R8-U6 for the TRAPPIST-1 ship
(21,000 against one live unit of cost column 134); it no longer appears after the plan's latest cost columns.

## 7. Overlaps checked (staged batches searched for every subject)

* Batch DK staged the World Wonder "Hokule'a" (Polynesian Voyaging Society, 1976). My first design had a "Wayfinders'
  College" built on that voyage: replaced by **The Long Rehearsal** (a generation-long sealed rehearsal of a worldship
  society), and the Worldship Societies pedia no longer retells the voyage (it names Finney only as the editor of the
  1985 book). Round 7's "Wayfinders' Lodge" (TC) is unrelated now.
* JA's project "Gaia Star Survey" and CL's "Habitable Worlds Observatory" are only mentioned in the Institute's pedia,
  as sources of its charts. Biosphere 2 (used by DF, NT, WT) is not used here. No other staged batch uses TAU,
  Forward's staged sail, the magnetic sail, DSOC, Stardust, the Mayflower Compact, Haldane, Cocconi-Morrison or the six
  stars.

## 8. Sources (all fetched 2026-11-15 unless marked)

Quotations:
* Interstellar Precursors: Jimmy Carter's message on the Voyager Golden Record (1977), first sentence - Wikipedia,
  "Voyager Golden Record" (opening verified there; the end of the sentence as widely printed).
* Worldship Societies: the Mayflower Compact (11 November 1620 Old Style, aboard ship off Cape Cod, 41 of 101 passengers
  signed) - Wikipedia, "Mayflower Compact" (phrase "covenant and combine ourselves together into a civil Body
  Politick"; spelling modernised in the quote, "for our better ordering and preservation" from Bradford's text).
* Interstellar Laser Links: Cocconi and Morrison, Nature 184 (1959), last sentence - Wikipedia, "Giuseppe Cocconi".
* Interstellar Deceleration: Newton, Principia, Law I, Motte's translation - Wikisource (1846 edition).
* Embryo Colonization: Haldane, Daedalus (lecture 4 February 1923) - Wikiquote, "J. B. S. Haldane".

Facts: Wikipedia "Heliopause (astronomy)" (Voyager 1 25 Aug 2012 at 121 AU, Voyager 2 5 Nov 2018 at 119 AU); "TAU
(spacecraft)" (JPL 1987-1990, 1 MW reactor, ion drive ~10 years, 1,000 AU in 50 years, 1.5 m telescope, parallax);
APL Interstellar Probe: Mission Concept Report December 2021, McNutt et al., Acta Astronautica 196 (2022), heliopause
about 16 years after launch (EGU22-6802 abstract, search result); "Generation ship" (Hein et al. JBIS 2012, world ship >
100,000 people; Smith 2014 "tens of thousands"; Goddard 1918); arXiv 1806.03856 (Marin and Beluffi, HERITAGE, 98 people,
6,300 years); "Ben Finney" (co-founded the Polynesian Voyaging Society 1973; ed. with Eric Jones, Interstellar Migration
and the Human Experience, UC Press 1985); projecthyperion.org (i4is; 250 years, 1,000 +/- 500 people; Chrysalis first
prize 2025); "Deep Space Optical Communications" (first light 14 Nov 2023; 11 Dec 2023 video from 31 million km at
267 Mbit/s; Hale Telescope receiver, Table Mountain transmitter; 467 million km July 2024); "Interstellar travel"
(Forward's laser sails: rendezvous at Alpha Centauri, 100 km and 30 km sails, 7,200 GW and 26,000 GW, 21 % c, 41
years); "Magnetic sail" (Andrews and Zubrin 1988-1990, loop of ~100 km radius, 1,980 N for a 500 t coil at 1 AU;
Freeland 2015: from 5 % c in about 19 years); "Embryo space colonization" (Crowl, Hunt, Hein, JBIS 65, 2012; robots raise
the children; ethical objections); "Embryo cryopreservation" (Zoe Leyland 1984; 2025 birth from an embryo frozen in
1994); "Artificial womb" (Haldane's ectogenesis 1923; Philadelphia lambs 2017, up to 28 days); "Stardust (spacecraft)"
(capsule 15 Jan 2006; seven interstellar particles, Science 2014); "Mars-500" (520 days, 3 June 2010 - 4 Nov 2011, six
men, IBMP Moscow); "Gaia (spacecraft)" (19 Dec 2013 - 2025; DR2 1.3 billion stars); "Habitable Worlds Observatory"
(at least 25 potentially habitable worlds, 2040s); "Gliese Catalogue of Nearby Stars" (1957, 915 stars within 20 pc;
CNS3 1991, 3,803 stars; Jahreiss); "Hokule'a" (checked only to find the overlap).
Stars: Wikipedia "Lalande 21185" (8.30 ly, Ursa Major, Lalande 1801, b 2019/2020 ~2.7-3.0 Earth masses 12.9 d, c 2021
~14 Earth masses ~8 years, van de Kamp and Gatewood claims unconfirmed, binoculars); "Gliese 1061" (11.98 ly,
Horologium, RECONS 1997, Red Dots 13 Aug 2019, three planets, d in the habitable zone ~13 d, no flares); "Luyten's Star"
(12.35 ly, Canis Minor, Luyten and Ebbighausen 1935, planets 2017, b 2.89 Earth masses 18.65 d, Sonar Calling GJ 273b
October 2017 from Ramfjordmoen, reply 2042 at the earliest, 1.2 ly from Procyon); "Wolf 1061" (14.1 ly, Ophiuchus, Max
Wolf 1919, UNSW/HARPS December 2015, c 3.41 Earth masses 17.9 d near the inner edge, d 217 d); "Gliese 1002" (15.8 ly,
Cetus, two Earth-mass planets in the habitable zone 2022, quiet star, ANDES/ELT); "TRAPPIST-1" (40.66 ly, Aquarius,
Gillon / University of Liege, 2016 and 2017, seven planets, up to four habitable, JWST: no atmosphere on b, ~7.6 Gyr,
slightly larger than Jupiter).
From the plan's notes, not re-fetched (search allowance used up): Maccone's book of 2009 on gravitational-lens links;
Starshot (2016) planning a laser link home; Melbourne as the place of the 1984 birth.

## 9. Not sure / for the reviewer

1. Seedship voyage times (200-970 years) assume ~4.5 % of light speed for an embryo ship lighter than a worldship (a
   design figure, stated as such in the help text).
2. The Fitting Dock's 30 % only matters in the yard city (as round 7's Worldship Provisioning Yard does for AX's ships).
3. Stations 1 and 2 cost the plain table (9,310 and 14,410) - cheap for destiny stations, but the rule is the table.
4. The concept page says the Mastery screen lists a fulfilled destiny: that is batch DA's screen patch.
5. Without batch DA (markers never granted) the road stops at station 2; without AX installed the seedships' yard and
   mission are missing (AX is live, so this only matters for a broken install).

## 10. Probes wanted in the game

V1 load: PythonErr.log empty, `getInfoTypeForString` > -1 for the six units, `OUTCOME_HZ_SEEDSHIP_DEPART`, halls and
stations. V2 Depart a seedship in a yard city of 300: population -n, hall present, culture burst, timer, news line in
another player's log (AX steps X3-X5 with these Types). V3 grant stations 1-4 by Python, build the finale: victory at
the end of the turn where the victory is on; in a Mastery save the Epilogue popup that turn and The Long Conversation in
the Beacon's city. V4 one chronicle event each through `initTriggeredData` (popup names city and building).
