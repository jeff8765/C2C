# Round 16 "Sunward" - content plan (design, nothing installed)

Written by `r16-design`, 2026-12-07. `<mod>`, `HZ`, `R16` as in `AGENT_RULES_R16.md`. `SRC` = the engine source of the
installed `rebuilt18`: `C:\Users\jeffr\HorizonsStore\engine\c2cbuild18\Sources` (read only). Papers behind this plan:
`DECISIONS_R16.md` (0-8), `research\ENGINE_SWARM.md` (E1-E11), `research\CENSUS_SWARM.md` (C1-C6), `LOOK_R16.md`.
A fact carries its file and line, or the word UNVERIFIED.

The tables are the plan's numbers and are written by ONE script, `plan\_work\make_tables_r16.py` (block CONSTANTS):
`plan\items_r16.tsv` (55 rows), `plan\events_r16.tsv` (18), `plan\models_r16.tsv`, `plan\techs_r16.tsv`,
`plan\constants_r16.tsv`, `plan\road_r16.tsv`, `BATCHES_R16.tsv`. Change a number there and run it again.

## The round in ten lines

1. When the first player knows Swarm Orchestration, the script marks every free plot within two plots of the Sun with
   a **Collector Berth** (a faint feature). The berths ARE the limited places: 104 in the player's game.
2. A **Collector Cohort** (a work unit, 6,000 hammers, trained in a space city with a docking bay) flies to a berth and
   lays a **Collector Field**; the unit is used up. The field is a feature on the map and an entry in a ledger.
3. A Cohort can only be trained while its owner has **mass** for it. Mass comes from **Mass Quarries** opened by the
   live Swarm Rigger (and two other live work units) on Mercury and on asteroid rocks.
4. The share of berths filled, by anyone, is the swarm's **stage** (Glitter, Arcs, Rings, The Veil, The Swarm Entire).
   Every stage changes how the fields and then the Sun itself look, and raises what each field yields.
5. A player's fields give **beam points**. A dial in eighths splits them between research, space industry, laser sails
   for round 15's ships, and mirrors and shades for round 12's Mars and Venus.
6. The **Swarm Keystone** goes to the player with the leading share when the swarm is entire. The Dyson Swarm victory
   needs the Coordinator AND the Keystone; a Mastery game gets round 8's Epilogue on the same condition.
7. The capstone technology drops from iCost 6,000,000 to 650,000, the Coordinator from 160,000 to 80,000.
8. Rivals who know the technology buy fields by a scripted pulse, capped so that a human keeps the race.
9. A fifth History tab, **Swarm**: the chart of the Sun, the shares, the stage, mass, the dial.
10. 18 stories on real facts. No new technology. No engine build. One Python module pair and one screen module.

## A. Fields

**The carrier (a fork, question 1).** Decisions 5 and 8.1 name "an improvement (complementary, own land-use mark)
plus a Python-set feature for the look", and decision 6.2 asks me to check the source. The source says no:

| what the decisions hoped for | what SRC says | where |
|---|---|---|
| `bPermanent` for an improvement | the tag exists for victories only | CvInfos.cpp 11145 |
| an own land-use mark | marks are a closed engine enum of 16 names; a new one needs an engine build | CvImprovementInfo.cpp 1188-1205, CvEnums.h 891- |
| a placed improvement nobody can pillage | any `bPillage` unit pillages an improvement on an unowned plot; the newest complementary one goes first | CvUnit.cpp 8746-8790; CvPlot.cpp 9054, 9087-9110 |

**So a field is a FEATURE, placed by a FeatureChange build whose placeholder improvement carries the rules** - round
12's KS pattern, played in the game. The engine places the feature and no improvement
(`CvPlot::changeBuildProgress`, CvPlot.cpp 12080-12154), so nothing stands on the map that pillage could reach
(pillage asks for an improvement or a route), nothing is drawn by the layer code, and a feature of a removed module
loads as "missing" without harm (decision 1). The decisions' intent is kept: rules by an improvement (the placeholder
decides legality), look by a feature.

**The places.** A place is a plot at Chebyshev distance 1 or 2 (`RING_DEPTH` 2) of a `TERRAIN_SUN` plot, with terrain
`TERRAIN_INNER_SOLAR_SYSTEM`, no feature, no improvement, and no city within one plot. The script finds them once per
game and stores them; the player's game has 104 (census C1), a default Giant map 120, a Duel map 72. Fewer than 8:
the round stays dormant on that map. Depth 2 is the whole glow the look paper pictured; depth 1 alone (48) would make
the race a sprint (question 2).

**Why a berth feature.** The engine cannot ask "next to the Sun" of a build. `FEATURE_HZ_SW_BERTH` on every place
makes the build legal exactly there (the placeholder `IMPROVEMENT_HZ_SW_FIELD_SITE` is valid by `FeatureMakesValid`
alone) and shows the player where the places are. The berth has `bNoImprovement 1`: only the field site lists it, so
neither `BUILD_PLACE_ASTEROID` (a live FeatureChange build, valid on this terrain outside borders) nor a Mirror Swarm
can take a place (CvPlot.cpp 3693).

| piece | tags that matter | rests on |
|---|---|---|
| `BUILD_HZ_SW_LAY_FIELD` | PrereqTech `TECH_HZ_SWARM_ORCHESTRATION`, iTime 1000, iCost 0, bKill 1, ImprovementType the field site, FeatureChange `FEATURE_HZ_SW_FILMS_NEW` | CvPlot.cpp 12150-12154 |
| `IMPROVEMENT_HZ_SW_FIELD_SITE` | FeatureMakesValid BERTH only, bOutsideBorders 1, bPlacesFeature 1, bGraphicalOnly 1, iAirBombDefense -1, no PrereqTech | shape of `IMPROVEMENT_HZ_THAW_WORKS` (Horizons_KS) |
| one field per plot | the field features do not make the site valid and have `bNoImprovement 1`; the same feature again is refused | CvPlot.cpp 3693, 4259-4266 |
| not in a rival's territory | `bOutsideBorders`: refused only where another team owns the plot | CvPlot.cpp 4149-4158 |
| no city on a field | field features `bNoCity 1` | CvPlayer.cpp 6359 |
| nothing removes a field | no live build lists our features for removal; iDisappearance 0; bNukeImmune 1 (fallout skips it) | CvPlot.cpp 12096-12118, 12848-12859, 2237 |

**The unit.** `UNIT_HZ_SW_COLLECTOR_COHORT`: a copy of the live Swarm Rigger (all terrain, impassable allowed, seven
space map categories) with iCost 6,000, 24 moves, work rate 2,000, one build. Technology Swarm Orchestration (column
177). Trained where the Rigger is (a Cislunar or Deep Space Docking Bay) and only in a city that holds the free
effect building `BUILDING_HZ_SW_FEEDSTOCK` (section C). It is consumed by the build (delayed kill: the unit is still
readable when the event arrives, CvUnit.cpp 1468-1597 and 11246-11259). Hurry is priced out as for the Rigger.

**The ledger.** `fields: plot index -> [player, turn]` in round 16's own SdToolKit record. Written on
`unitBuildImprovement` (finished, our build): owner and plot are read from the unit (round 12 does the same,
HzWorldwright.py 567-600). The ledger is the truth; the features are its picture. Audit every 10 turns over the
stored places (about 110 plot reads): a ledger field without its feature gets it back; a field feature without an
entry is entered for the plot's owner, else for nobody (it counts for the world's stage, for nobody's beam); a place
that lost its berth and is free again gets a berth; a place that now holds a city or an improvement is no place.

**Cities, owners (rule 11 in exact words, also for C).** The script never sets, replaces or removes a feature on a
city plot or on any of the eight plots around a city. Berths are seeded only where no city stands within one plot. A
city can be founded on a berth: the engine clears the berth (iPopDestroys 0, CvCity.cpp 324-329) and the place is
gone from the count. A city cannot be founded on a field. A city founded BESIDE a berth or a field: the plot keeps
what it shows from then on (a field laid there later stays in its "unfurling" look), it counts in full, and only the
city's owner can build there (the engine's border rule). A field's owner destroyed: the field stays, counts for the
world's stage, feeds nobody's beam. A plot's owner changing: no effect; the ledger names the builder.

**The live pieces, untouched (rule 10).**

| live piece | in the new order | why |
|---|---|---|
| `IMPROVEMENT_HZ_MIRROR_SWARM` | left alone, not counted, not converted. A ring plot that holds one (or any improvement) is not a place; if it is ever cleared, the audit gives the plot a berth | counting it would let hammers alone fill the swarm and bypass mass (question 5) |
| `IMPROVEMENT_SOLAR_CONCENTRATOR` | left alone | a yield improvement of the core mod |
| `IMPROVEMENT_SUN_SCOOP` | left alone; the veil features do not forbid improvements, so it stays legal on the Sun | LOOK_R16: nothing is hidden there |
| `UNIT_HZ_SWARM_RIGGER`, `UNIT_HZ_ORBITAL_ASSEMBLY_SWARM`, `UNIT_HZ_BELT_PROSPECTOR` | gain "Open a Mass Quarry" by sparse unit merge entries in round 16's OWN zDepend file | model `zDepend_Horizons_KS_CIV4UnitInfos.xml`; merge losses per `tools\rehome_model.py` |
| Solar Dyson Sphere, Collectors, Relays, Matrioshka, Coordinator's effects | unchanged; the beam adds | brief D |

## B. The swarm's stages

Share = fields of everyone / places (both counted by the audit; a stage never goes down).

| stage | name | from | at 104 places | fields look | the Sun looks | beam per field | in play |
|---|---|---|---|---|---|---|---|
| 0 | - | - | 0 | berths only | bare | - | the places are shown |
| 1 | Glitter | first field | 1 | `FILMS_A`: a scatter of films | bare | 100% | the beam opens, the tab's dial works |
| 2 | Arcs | 15% | 16 | `FILMS_B`: two arcs bowed round the Sun | bare | 110% | |
| 3 | Rings | 40% | 42 | `FILMS_C`: bands; neighbours join into rings | bare | 125% | |
| 4 | The Veil | 70% | 73 | `FILMS_C` | `VEIL_A` on every Sun plot: a light lattice | 140% | |
| 5 | The Swarm Entire | 90% | 94 | `FILMS_C` | `VEIL_B`: the dimmed Sun | 150% | the Keystone is awarded |

- **Look mechanics.** A variety change on the same feature Type does not redraw (CvPlot.cpp 12205-12240; seen in the
  game, `r12\BENCH_R12.md` 779). So each density is its own feature Type, and the variety (one of 8 bearings from the
  Sun's centre) is set once with the Type. All fields show the WORLD's stage: the swarm is one thing in the sky.
- **Veil.** Blended sheet per Sun plot (LOOK_R16: dims the whole Sun at every zoom, where one big model is cut at zoom
  0.8). `bImpassable 1` as decision 5 asks; no `bNoImprovement`. No terrain is swapped. A Sun plot beside a city is
  skipped (rule 11). 5 is entire at 90%, not 100%, so that six lost or blocked places never lock the game.
- **Cost of a stage turn (decision 2.6).** Looks are a queue worked at 40 `setFeatureType` per game turn (round 12's
  own budget, HzWorldwrightData.py SOL "features": 40). The largest job is 109 Sun plots + nothing else (stage 4 or 5)
  or 104 fields (stage 2 or 3): three turns, the veil is seen closing. Every other turn costs a few dictionary reads.
- **News and forecast.** One message to every player who knows the technology at each stage, one Book fact per own
  field milestone (1, 10, 25, 50) and per stage. Forecast in the tab: fields laid in the last 20 turns -> "The Veil in
  about N turns"; none laid: "no work in progress".
- **Meaning.** The multiplier is the reason to care about a rival's fields: every field anywhere raises the yield of
  yours. It is applied in Python to the points, so it costs no marker.

## C. Mass

- **The build.** `BUILD_HZ_SW_OPEN_QUARRY` (PrereqTech `TECH_HZ_MERCURY_DISASSEMBLY`, column 171; iTime 4000, 1,000
  gold, the unit is kept) is again a FeatureChange build: placeholder `IMPROVEMENT_HZ_SW_QUARRY_SITE` valid on
  `TERRAIN_MERCURY` and `TERRAIN_ASTEROID_SURFACE`, FeatureChange `FEATURE_HZ_SW_CUT_A`. Laid by the live Swarm
  Rigger, Orbital Assembly Swarm and Belt Prospector (merge entries). One quarry per plot: the same feature again is
  refused by the engine, and `CUT_B`, `CUT_C` and `FEATURE_PLATY_HZ_NW_CALORIS` are closed by a FeatureStruct with
  PrereqTech `TECH_DUMMY` (CvPlayer.cpp 7673; live pattern in core `CIV4BuildInfos.xml`). The author lists every other
  feature found on the two terrains and decides per feature (natural wonder: closed).
- **Stages by Python.** A to B after 15 turns x speed / 100, B to C after 45: Mass Quarry, Deep Quarry, Hollowed
  Crust. Low dark features (LOOK_R16 iii), no yields, so no worker automation wants them. **Rule 11:** the stage of a
  quarry on a city plot's eight neighbours is never advanced in the picture; it advances in the ledger. Mercury has 29
  plots, the rocks 26 (census C1): about 54 quarry plots in the player's game, far more than are needed.
- **Numbers.** A quarry gives 1 / 2 / 3 mass a turn by stage (not scaled by speed). A Cohort costs
  `MASS_PER_FIELD` 12 x speed / 100 (Snail 72), charged when the unit is built. The stock holds 12 fields' worth, so
  early quarries are not wasted before column 177 and hoarding has an end. Ten deep quarries = 30 a turn = 2.5 fields a
  turn at Normal, 0.42 at Snail: mass, not hammers, sets the pace (section E).
- **The gate.** While a player's mass covers one more Cohort and a berth is open, the pulse keeps
  `BUILDING_HZ_SW_FEED_LEDGER` in the capital; its `FreeBuilding` puts `BUILDING_HZ_SW_FEEDSTOCK` into every space city
  (CvPlayer.cpp 13650-13672, CvCity.cpp 14781-14810, new cities 355-376); the Cohort lists it in `PrereqAndBuildings`
  (CvCity.cpp 1960-2010). The hover text of the greyed unit then names "Collector Feedstock" - the player is told what
  is missing. No `CvGameUtils` callback (decision 6.4). The marker is checked at the owner's pulse and again in
  `unitBuilt`, so two Cohorts finished in the same turn can overdraw by at most one field; the stock then goes
  negative and is paid back first (simple, and never refuses a unit the player already paid hammers for).
- **Ledger.** `quarries: plot index -> [player, turn opened]`, `mass` per player. The feature is the truth for a
  quarry: a quarry whose feature is gone (a city founded on it, a terrain change) is dropped by the audit.
- AIs do not quarry (zero-yield features are not valued; UNVERIFIED for this build, the bench reads it). Rivals pay
  gold instead (section F).

## D. The beam

**Budget.** Points P = own fields x the stage multiplier / 100, rounded down. Alone at an entire swarm of 104: 156.

**The dial.** Eight eighths over four uses; default 8 on research. Earth's sunshade is a fifth name in the data table
with no effect and no row in the tab (`"shade_earth"`, the hook the brief asks for).

| use | points become | carried by | full swarm alone, all on this use | live numbers beside it |
|---|---|---|---|---|
| research | +600 research in the capital per point; +1% research in every city per 4 points | 8 binary markers in the capital (`BEAM_R_B1..B128`): CommerceChanges + GlobalCommerceModifiers | +93,600 and +39% | Solar Dyson Sphere +25,000; Matrioshka +50,000; Collector +2,000; Relay +3,000 and +50% |
| space industry | 1 unit per 4 points: +80 hammers and +1% production in every space city | 6 binary markers in the capital (`BEAM_I_B1..B32`), each with `FreeBuilding` -> `RECTENNA_Bn` in every space city (seven space map categories, so never on Earth) | +3,120 and +39% per space city | a strong space city makes 5,000-10,000 (census C2c) |
| laser sails | each own ship of round 15 in flight gains min(60, points)% of a turn per turn; a whole turn comes off its `T` | Python only: the ledger entry's `T` is lowered and marked `"sw"`; never below 2, never more than 40% off the flight | a 300-turn flight arrives 113 turns sooner | round 15: flights of centuries |
| mirrors and shades | 1 unit per 8 points: +5% on round 12's stages M1, M2 (Mars) and V1, V2 (Venus) | 5 binary markers in the capital (`BEAM_M_B1..B16`), read by rows appended to round 12's `STAGES[..]["bonus"]` | +95% | round 12's bonus rows, cap 250% (raised to 400% while round 16 runs) |

- **Why binary markers.** A marker building's effect survives a recalculation and needs no per-turn code (decision
  2.5). 25 markers encode every value; only the bits that differ are swapped, and only when a player's points or dial
  change. They sit in the capital and are re-seated by the keep step when the capital moves (round 15's pattern).
- **Why these sizes.** The whole swarm on research is worth roughly a fifth of a 3-5 M empire (the +39% adds to city
  modifiers that are already large; the bench measures the true figure and tunes `RESEARCH_FLAT`). That is enough to
  shorten the last columns by a sixth, not enough to make every other research building pointless. Flat hammers are
  not multiplied by percent modifiers (megacity engine facts), so industry carries both a flat and a percent part.
- **The two hooks** change no file of rounds 12 and 15: they edit a list and a record in memory, every session, and
  only if the other module is there (PYTHON_SPEC 7). Without round 16 nothing is appended: removal is clean.
- **AI dial:** research 5, industry 3; fixed.

## E. Victory and pace

- **The gate.** `BUILDING_HZ_SW_KEYSTONE`, iCost -1, `VictoryThresholds VICTORY_DYSON_SWARM 1`. The engine asks every
  building's threshold for a victory (CvGame.cpp 7499-7510), so the win needs the live Coordinator AND the Keystone,
  with no edit of round 8. Python gives it once, at stage 5, to the capital of the HUMAN player with the leading
  share if that share is at least 25% of the places (tie: the earlier first field). If nobody has 25% it waits; when
  no berth is open any more the floor is dropped. It is never taken away. A rival never gets it (section F).
  A team that already holds the Coordinator when round 16 first runs is given the Keystone at once: nothing a player
  earned is taken (round 15's Landfall rule).
- **Mastery.** `HzCrescendo.swarmEpilogue` (HzCrescendo.py 1186-1222) is wrapped at session start: the Epilogue (the
  Kept Sun) waits until the player holds Coordinator and Keystone. `HzCrescendoData.EXTRA_DESTINIES` (401-405) is
  rebound for the session so the destiny report shows three stations: First Collector Field, Swarm Keystone, Coordinator.
- **The capstone.** `TECH_KARDASHEV_ASCENSION` iCost 6,000,000 -> **650,000** (Normal 19.5 M, Snail 117 M, Eternity
  195 M beakers; the column before it costs 186,934). Decision 7.1 asks for 20-30 Snail turns for an empire that holds
  most of a finished swarm with the beam on research:

  | empire's research a turn (UNVERIFIED, census C2c) | beam | Snail turns at 560,000 | at 650,000 | at 720,000 |
  |---|---|---|---|---|
  | 3.25 M | +20% | 25.8 | 30.0 | 33.2 |
  | 4 M | +20% | 21.0 | 24.4 | 27.0 |
  | 5 M | +20% | 16.8 | 19.5 | 21.6 |
  | 5 M | none | 20.2 | 23.4 | 25.9 |

  650,000 puts the whole stated range inside 20-30 (question 3). **Mechanism:** a sparse technology entry {Type,
  iCost} in round 16's own `Horizons_DY_CIV4TechInfos.xml`; `CvTechInfo::copyNonDefaults` (SRC CvInfos.cpp 1577-1752)
  keeps every other tag of the live entry and unites the prerequisite lists. Stage A must prove it in the load log
  and with `hz_validate` and the weave checker on a copy; fallback: a weave generation of round 16 that carries the cost.
- **The Coordinator.** iCost 160,000 -> **80,000** by a sparse building entry (it has none of the tags a building
  merge loses). The work now lies in the fields: 104 Cohorts are 624,000 hammers and 1,248 x speed% mass. 80,000 is
  48 Snail turns in a 10,000-hammer city, 28 with the industry beam full - a last act, not a second swarm.
- **The road in turns** (`plan\road_r16.tsv`; T = 0 when Swarm Orchestration is known). Assumptions: alone at the Sun;
  6 quarries at stage 3 and a full stock at T = 0, 10 quarries later; 5 space cities at 7,500 hammers on Cohorts.

  | step | Normal | Snail |
  |---|---|---|
  | first field (Glitter) | 2 | 6 |
  | Arcs (16 fields) | 5 | 22 |
  | Rings (42) | 18 | 102 |
  | The Veil (73) | 30 | 176 |
  | The Swarm Entire (94), Keystone | 38 | 226 |
  | the 84 technologies of columns 176-186, at 5 M / 3.25 M | 77 / 118 | 460 / 708 |
  | the capstone, beam on research | 3.2 / 5.0 | 19.5 / 30.0 |
  | the Coordinator, industry beam full | 5 | 28 |

  The swarm is entire about half-way through the last eleven columns and then pays for the rest of them; the win
  comes with the capstone, some 500-750 Snail turns after the first field in the player's kind of game. Mass is the
  brake (hammers alone would fill the ring in a third of the time), so `MASS_PER_FIELD` (try 8-20) is the one knob of
  the pace. With rivals holding 45% the human needs fewer fields and reaches stage 5 sooner.

## F. Rivals

- **The pulse.** The same weight -1 trigger as the human's (PYTHON_SPEC 3), tested in C++ on the technology first: an
  AI that does not know Mercury Disassembly or Swarm Orchestration costs nothing, and in the player's usual games no
  rival ever does. Then no AI entry exists, the tab shows one owner, and every rule above works alone (the road table
  IS that case).
- **The rule.** An AI that has known Swarm Orchestration for `AI_LAG` 15 x speed / 100 turns buys one field every
  `AI_PERIOD` 6 x speed / 100 turns if it can pay `AI_GOLD_PERCENT` 10% of the Cohort's hammer cost in gold (600 at
  Normal, 3,600 at Snail). The script sets the field feature on an open berth (own territory first, else unowned, never
  beside a city) and writes the ledger. No unit, no mass, no space city needed: an AI never uses a scripted unit
  action, and an AI without a docking bay would never join (decision 5).
- **The reserve.** `AI_MAX_SHARE` 15% of the places per AI, `AI_TOTAL_SHARE` 45% for all AIs. So 55% stays for
  humans, a human with 25% always leads every AI, and an AI can never hold the Keystone. Their fields raise the stage
  and so the human's own beam: rivals at the Sun are help and pressure at once.
- **Bench start and ranges:** lag 15 (5-30), period 6 (3-12), gold 10% (5-25), share 15% (10-20), total 45% (30-50).
  Round 15's first constants were too strict; the bench run starts with these and a forced-technology AI.
- `AI_ENABLED` 0 switches the rivals off without touching anything else.

## G. The screen

- `HzHistory.registerTab(4, "HzSwarmTab", "Swarm", draw, handle)` (HzHistory.py 2424-2434; codes 0-3 are taken).
- **Page:** left, a chart drawn with the draw control (the Sun's plots as a disc; every place a dot: grey = open
  berth, an owner's colour = field; a ring city as a square); right, the stage with its bar and thresholds, the
  forecast, a row per empire met (fields, share, beam points), own mass (stock, per turn, quarries by stage, "mass for
  N fields"), and the dial: four rows "Research [-] 5/8 [+]" with what each gives now.
- **Clicks.** Text buttons whose widget names are letters only (the exe cuts a name at its first digit:
  `HzSwDialResUp`, `HzSwDialResDown`, ...). "+" takes an eighth from the largest other use, "-" gives it to research
  (or to industry from research). Single player: the handler writes the record, swaps the markers at once and redraws
  (E8, E9). Network game: the same change travels as a mod net message and is applied in `onModNetMessage` on every
  machine (15 lines; ENGINE_SWARM E8 names the live users).
- **Five tabs at 1024.** `drawTabs` lays the tabs right to left from x = 932, each 12 x letters + 40 wide: Book 88,
  Ledger 112, World 100, Voyages 124, Swarm 100 = 524, so the tabs start at x = 408. The title has 408 px and is
  placed by patch 15.1's own rule (centre, else left, else cut with "..."); no code of round 12 or 15 changes. The
  bench pictures the tab at 1024 x 768 and at 1920 (E9's known trap).
- Nothing is computed while the tab is closed.

## H. Stories

18 events in `plan\events_r16.tsv`, each with trigger rule, gift and anchor. Shape: 6 of the work (berths, first
field, tenth field, first cut, the driver, the hollowed world), 6 of the stages and the Keystone (gated exactly by
the stage markers), 4 of the beam (the dial, sails, mirrors over Mars, a shade for Venus), 2 of the rivals. Rules of
rounds 5-15 hold: every event has one free choice, gifts are small beside the beam (research gifts as a percentage of
the current technology, at most 10), no living private person or brand as a name (the 2013 Mercury paper is cited by
journal, not by author), each fact fetched and checked by the author before the text is written (column
`fact_checked`). Stories with a Python rule use ONE function, `hzSunwardStory`, with a table.

## I. Technologies: none new

`plan\techs_r16.tsv`. The tree already has the subject by name: Mercury Disassembly (171) opens the quarry, Swarm
Orchestration (177, which requires Statites) opens Cohort, field, beam and rivals. No use of the dial has its own
technology gate: the fields already limit it, and a lock per use would be a second key to the same door. One
technology is retuned (the capstone's cost). So no weave run is needed; the weave checker only has to accept the
sparse cost entry (Stage A).

## J. The item list

`plan\items_r16.tsv`, 55 rows: 1 unit, 2 builds, 2 placeholder improvements, 10 features, 3 unit merge entries, 1
encyclopedia page, 34 buildings (Keystone 1, First Collector Field 1, stage markers 5, research 8, industry 6 +
receivers 6, mirrors 5, feedstock 2), 2 retune entries. No wonder: the real proposals of this subject are already
wonders or projects of rounds 8 and 14 (Solar Dyson Sphere, Matrioshka, Coordinator). Names and Types were checked
against the live game with `plan\_work\names_r16.py` (1,333 XML files, 38,012 names, 43,925 Types): no clash; the
prefix `_HZ_SW_` is free; the seven reported "taken" Types are the live entries the plan merges into on purpose.

## K. Models and pictures

`plan\models_r16.tsv`: 10 built pieces, 38 files (the film pieces are built once facing east and rotated by the
script into 8 bearings; veils and cuts get pattern offsets), 12 to 160 triangles each. Materials as the look paper
proved: `cutout_nb`, silver and gold, emissive 0.7 for films; a blended sheet for the veils. The optional great ring
is NOT planned (decision 8.4: no stage depends on it). No unit model: the Cohort wears the Rigger's art.
Pictures: about 19 buttons (unit, 2 builds, berth, field, veil, quarry, Keystone, First Field, 6 shared marker
buttons, 5 spare for stage markers) and 6 event pictures shared by the 18 stories. The tab's chart is drawn by code.

## L. Batches

`BATCHES_R16.tsv`. Codes from the census's free list; NC stays reserved.

| code | kind | holds | model batch | agents |
|---|---|---|---|---|
| SW | Python | `HzSunward.py`, `HzSunwardData.py`, the pulse trigger, the fenced blocks | LV (round 15) | 1 author, 1 reviewer |
| SU | Python | `HzSunwardScreen.py` (the tab) | round 15's screen | the SW author, second turn |
| ST | generated XML | 33 markers and effect buildings | LK (round 15) | the tools agent |
| MF | XML + art | unit, builds, placeholders, features, merge entries, page; 38 model files | KS (round 12) | 1 XML author, 1 modeller |
| DY | XML | Keystone, two cost entries | round 8's destiny markers | the MF author |
| SF | events | 18 stories | LS (round 15) | 1 author |
| SP | pictures | buttons, event pictures | LI (round 15) | 1 painter |

Agents after me: Python author, Python reviewer, tools agent (ST generator, `integrate.py` learns the round name
`sunward`, validators, Stage A proof of the two cost entries), XML author, modeller, story author, one reviewer for
XML and stories, painter, bench = **9**, with the coordinator assembling. Order: Stage A proof and SW first (the
bench needs Python and placeholder art only), MF models in parallel, SF and SP last.

## M. Risks and tests

| the bench must prove | how |
|---|---|
| Stage A: the sparse technology entry changes only the cost; the sparse Coordinator entry likewise | load log, Pedia readback of every tag, `hz_validate`, weave check on a copy |
| the build is legal on a berth and nowhere else; refused in a rival's borders; the Cohort is consumed and read in the event | scenario with scripted units |
| a time-lapse from the first field to the win | scripted fields at 5 per turn: every stage look pictured at zoom 0.6 and close; Keystone; Coordinator; victory fires with both, not with one |
| mass gate | Cohort greyed at mass 0 with the right hover text; two Cohorts in one turn |
| a running game | a save past column 177 with live Mirror Swarms on the ring: berths appear around them, nothing of theirs changes; a team that already has the Coordinator keeps its win |
| rule 11 | a city beside the ring before and after seeding: none of its nine plots is ever touched by the script |
| rivals | forced-technology AI: lag, period, payment, caps; then a game where no AI ever knows the technology: zero calls |
| the hooks | a round-15 flight shortened and still landing; M1 running faster with a mirror marker; both absent without error when rounds 12 / 15 are removed |
| removal of round 16 | the save loads with features and buildings missing, round 8's victory works as before, no file of an older round differs |
| turn cost | STATS (calls, seconds, worst call) per pulse and per world step; target under 2 ms a player, under 20 ms a turn with all players (decision 2.6), under 60 ms in the three turns a veil closes |
| recalculation | markers and beam unchanged after a modifier recalculation |

Risks: (1) the look of ring-wide arcs joining across plots needs real frames before the models are called done; (2)
feature movement cost on the ring (set to the terrain's own; a unit crossing the ring must not slow); (3) an AI
worker opening quarries or its automation wanting a zero-yield build (read on the bench; harmless if it does); (4) the
research beam's true weight depends on the empire's existing modifiers - tune `RESEARCH_FLAT` on the bench; (5) the
human-only Keystone in a game where an AI already leads the technology race: the AI can still finish the capstone and
Coordinator but not win this victory - intended, and said in the guide.
Only a person's eyes can judge: whether the Sun at stage 4 and 5 still reads as the Sun; whether berths are faint
enough not to clutter the ring before any field is laid; whether the pace of mass feels like building, not waiting.

## Questions for the coordinator

Each is planned on the recommendation; none stops the work.

1. **Field carrier.** Decisions 5 / 8.1 say a placed improvement with its own land-use mark; the source has no
   permanent improvement, no free land-use mark, and lets anyone pillage it (section A). **Recommend: the field is a
   feature placed by a FeatureChange build (round 12's pattern).** Alternative: a complementary improvement, with an
   audit that re-lays it after every pillage.
2. **Ring depth.** 2 (104 places in the player's game) or 1 (48). **Recommend 2.**
3. **Capstone cost.** 650,000 (20-30 Snail turns over the whole 3.25-5 M range) against the decision's starting point
   560,000 (17-26). **Recommend 650,000.**
4. **Coordinator.** 80,000 (half). **Recommend**; 160,000 unchanged is the alternative if a long last act is wanted.
5. **Live Mirror Swarms on the ring.** Left alone and not counted; their plots are not places. **Recommend.**
   Alternative: count each as a field of its plot's owner at activation (cheap fields for whoever built them).
6. **The Keystone never goes to an AI**, and AIs hold at most 15% each, 45% together. **Recommend**; the alternative
   (an AI can win the Dyson Swarm victory) needs an AI that also plans the Coordinator, which it does not do today.
7. **Round 12's Sol cap** raised in memory from 250% to 400% while round 16 runs, so that the mirror beam is not
   swallowed. **Recommend**; otherwise the mirror use is worth little to a player who already has round 12's bonuses.
8. **Berths forbid other improvements** on about 104 ring plots (needed to keep Place Asteroid off the places).
   **Recommend**; plots that already hold an improvement get no berth.
