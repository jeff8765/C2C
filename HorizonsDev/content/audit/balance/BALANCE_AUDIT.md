# Balance audit of buildings (2026-12-12) - are our buildings worth building?

Request (user, 2026-12-12): "make sure most of the buildings are actually worth building rather than just being for
show". This is the `balance` half of the audit (brief: `content\audit\BRIEF.md`). Static only: no game was run, nothing
under `Assets\` was changed. Every number below is produced by `python _work\audit_values.py` (under a minute from
the caches, about 5 minutes with `--reload`); the full tables are in `_work\report_numbers.md`, which that run rewrites.

## Headline

- **Most of our buildings are worth building by this model.** Of the 2,963 buildable buildings of ours (Horizons +
  FutureBuildings: 1,873 ordinary, 238 national wonders, 852 world wonders), **7 % are FOR-SHOW** (below the 25th
  percentile of core C2C buildings of the same class and era). Core C2C itself has 15 % (21 % of core sits below its own p25;
  the other 6 % carry an unmodelled reason). Our median building sits at the
  **52nd percentile** of its core peers (core: 53rd).
- But ours are **flatter**: 38 % sit between the core 25th percentile and median and 39 % between median and 75th
  percentile; few are bad (7 %) and few are great (16 % above the core p75, core 29 %). Round 14 (Cavalcade, median
  43rd percentile, 54 % in the p25-median band) and round 12 (39th) are the weakest rounds; rounds 2, 3, 4 and 6 the
  strongest.
- **DOMINATED: 14 %** (413) - an earlier or same-column, no-more-gated, no-more-expensive building already gives every
  benefit at least as large. Round 14 carries 170 of them (33 % of the round). Buildings stack in C2C, so a dominated
  building still adds value; the flag means "a worse copy of something the player has already", a design smell.
- **NET-NEGATIVE: 1 %** (26) - nearly all heavy-industry / resource producers whose pollution, unhealth and flammability
  outweigh their few yields (batch TG of round 7, RP of round 11, CM of round 8).
- **NEAR-DUPLICATE: 3 %** (101 in 48 groups) - same requirements, same effect profile, every part and the cost within
  10 % (mostly round 9 / 11 / 14 laboratories and observatories).
- **OVERPOWERED: 3 %** (77), mostly by design (round-3 megacity cores valued at 300 citizens, the Legacy national
  wonders of batch HL, round 7 / 8 crime and disease buildings).
- **UNMODELLED: 7 %** (212) - the model cannot price their point (supply chains, prerequisites of many buildings,
  defence tags, culture-unit buildings, victory / space-race tags, Python / event use); listed apart, not called weak.

Proposed fix (counts in "Fix rules" below): RAISE 127, FIX-NEGATIVE 19, RETIRE-OR-MERGE 55, MERGE 95 (48 groups),
CUT 77 (of which 17 are round-3 megacity content to leave alone). About 13 % of our buildings would be touched.

## Method

The screening model of the wonder rebalance (`tools\wonder_rebalance.py`, `content\balance\README.md`) is IMPORTED,
not copied: `value()` gives yield equivalents per turn at the era of the building's technology (era tables U = value of
a worked tile, B = base output per yield, P = population; weights F 1.0 / H 1.1 / C 0.8, gold 0.8, research 1.0,
culture 0.6, espionage 0.4; empire-wide effects x 10 cities x 0.7; per-citizen tags at 300 citizens for space-only
buildings). `_work\audit_values.py` extends it for ordinary buildings and national wonders:

| what | wonder model (Nov 2026) | this audit | why |
|---|---|---|---|
| loaded state | first full entry, PrereqTech of later merges | every entry in load order (core, then MLF module folders), `bForceOverwrite` wipes, sparse merges by `copyNonDefaults` rules (scalars: non-default wins; arrays per element; keyed lists united; PropertyManipulators appended), the four tags a merge loses dropped (`_work\load.py`) | memory c2c-merge-entry-losses; XR rewrote 118 core buildings, TX/LG/... re-home ours |
| properties | 0.02 u per static point, 0.04 u per manipulator point, fixed sign list | through the game's own threshold ladders (`CIV4PropertyInfos.xml` PropertyBuildings): a per-turn source `a` moves the city's steady state by `a / decay` (crime 6 %, pollution 6 %, disease 5 %, education 4 %, tourism and preparedness 3 %; x 0.7 where the property diffuses to plots); value = expected change of the ladder buildings' modelled value over an operating window of city levels (bad properties: 0 .. first rung + 250, never below 0; education 250 .. 35,000 and tourism 25 .. 3,000 by era; preparedness 1,300); static FLAMMABILITY (no decay, no ladder) at 1/3 of the crime slope (AI weights -50 / -150) | properties are how C2C prices crime, disease, pollution, education and tourism; the flat weights could not tell a police station from a +1 crime source |
| properties in space | as on Earth | 0 | all 188 threshold buildings are MAPCATEGORY_EARTH only (memory c2c-megacity-engine-facts) |
| ExtraFreeBonuses | 2 u per bonus | 2 u for wonders, 1 u for others | one copy per trade network is enough |
| GlobalBuildingExtraCommerces | 6 copies of EVERY listed building | all listed buildings together at most 1.5 copies per city | a guild listing 12 buildings counted 72 copies |
| plot yields (Terrain / Plot / River / SeaPlotYieldChanges) | 4 tiles for every listed terrain | tiles of all listed terrains together <= 60 % of the citizens | the Harbor (7 water terrains) counted 28 tiles |
| more tags | - | CommerceChangeDoubleTimes (+25 % of positive commerce), iFreeSpecialist (1 u), Bonus/Tech Happiness / Health (half weight), TechYieldChanges (hundredths, half weight), Unit/Domain free XP, FreePromoTypes, HealUnitCombatTypes, iRevIdxLocal / National, building / unit / combat / domain production modifiers, BonusYieldChanges, iGreatGeneralRateModifier, iPopulationgrowthratepercentage, Specialist / LocalSpecialist yields and commerce, PowerYieldModifiers (x 0.7), bProvidesFreshWater, bPower, iHealRateChange, iLocalDynamicDefense | used by ordinary buildings, ignored by the wonder model |
| upkeep / negatives | counted inside the sum | same, plus an `upkeep` column (gold per turn from negative CommerceChanges gold; core 477, ours 91) | C2C has no separate upkeep tag (CvBuildingInfo.cpp reads only cost and maintenance-modifier tags, lines 2119-2158) |

Cost. `icost` is the XML iCost; `cost` is what the player pays: iCost x 6 (Snail, hammer cost 600 %), because
GAMEOPTION_REALISTIC_BUILDING_COST is off in the player's game (the size / count / materials / complexity modifiers act
only with it, CvPlayer.cpp 7188-7227; `content\r16\research\CENSUS_SWARM.md` C2a). `value_per_1000h` and the baselines
use iCost, as the wonder rebalance did; `payback_turns` = 1.1 x iCost / value at Normal speed (x 6 on Snail).
`house_cost` is the house cost rule (`survey\house_cost_rule.txt`: column of the most advanced tech, x1 ordinary, x2 NW,
x6 WW, frozen columns of `content\r7\cost_columns.tsv` + the round plans); 2,779 of our 2,963 are within 0.8-1.25 x.

Classes. world wonder = iMaxGlobalInstances >= 1, national wonder = iMaxPlayerInstances >= 1, team project = none (no
building uses iMaxTeamInstances; projects are ProjectInfos, not audited), marker-trophy-unbuildable = no iCost,
bAutoBuild, a disabled / missing tech or WONDER_OF_NATURE markers (core 1,312, ours 345). Era = era of the
largest-column tech among PrereqTech + TechTypes.

Baselines (`core_baseline.tsv`). Core peers of the same class and era; left out: core buildings rewritten by our XR
batch (they carry our folded effects), the 436 culture-unit buildings, core buildings off the house cost rule
(iCost < 0.5 or > 2 x the rule: mainly 313 Pepper2000 space buildings costed 0.1-0.4 x, e.g. Cislunar Labs 528 at
column 146), and clones (same value per 1000 and cost, e.g. 18 guilds) counted once. With fewer than 8 peers the
neighbouring eras are pooled.

Flags (thresholds as in the brief, with these choices):
- FOR-SHOW: value per 1000 below the peers' p25, or value <= 5 % of one worked tile; becomes UNMODELLED instead when
  the building has an unmodelled reason.
- OVERPOWERED: above the peers' p95. NET-NEGATIVE: value < 0.
- DOMINATED: compared on the finest XML level (array index, keyed entry, property type, signed so that more = better);
  the other building is of the same class, at the same or an earlier column, costs no more, needs no requirement this
  one lacks (bonus / terrain / feature / religion / civic Types, coast / river, map category), has every benefit >= and
  a total value >=; it is not this building's replacement, prerequisite or dependant; XR-rewritten core buildings are
  not used as dominators (they absorb our buildings by design: Ancient Customs alone "dominated" 153).
- NEAR-DUPLICATE: ours, same class, era and requirements, same value parts, every part and the cost within 10 %.
- SHORT-LIVED: fewer than 4 tech columns until ObsoleteTech or the earliest ReplacementBuildings tech.
  OBSOLETE-ON-ARRIVAL: ObsoleteTech is the building's own tech or a prerequisite of it (certain), or in the same or an
  earlier column (likely).
- UNMODELLED reasons: a tag the model gives 0 (corporations, shrines, victory / space-race, traits, workable radius,
  air / nuke / ZOC / line of sight / investigation and other military-defence tags, ...), culture-unit building,
  prerequisite of >= 3 buildings, supplies a bonus that >= 3 buildings need, named by game Python or event XML,
  marker.

### Blind spots (read before acting on a single row)
- A screening model with one "typical city" per era; percent modifiers use a fixed base output (B). It does not
  simulate the city, the empire size, or which buildings the city already has (stacked percents, saturation of
  happiness / health).
- Properties carry 9 % of our positive value. The sensitivity run (`_work\report_numbers.md`, "Sensitivity") gives a
  FOR-SHOW share of 10 % / 7 % / 7 % / 8 % for ours at property weight 0 / 0.5 / 1 / 2 (core 14 / 14 / 13 / 13 %):
  the headline does not hang on the property model. Single crime / disease buildings can still swing a lot.
- Military value is close to 0 (defence, XP, unit production are weighted for peacetime). Round 9's wardens (BM) and
  other defence buildings look weak partly for that reason.
- Enabling value is not priced: a building that unlocks others (Forge, Factory) or supplies a manufactured bonus
  scores only its own effects; such buildings are UNMODELLED when they enable >= 3.
- Space-only buildings are valued at 300 citizens (round 9 rule); megacity cores (round 3 OH) and orbital wonders
  (OW) therefore show huge values. Core space buildings of Pepper2000 are off the cost rule and out of the baselines.
- Late-era wonder baselines are thin after the cost-rule filter (NAN 22, TRA 20, GAL 33 core wonders).
- Python / event effects, GameText help lines and AI behaviour are not modelled (the `ai` agent's table covers the AI).

## Sanity check (known buildings)

| building | origin | class | era | iCost | value/turn | per 1000 | pct of peers | flags | note |
|---|---|---|---|---|---|---|---|---|---|
| Rock Gatherer | core | ordinary | PRE | 15 | 1.1 | 73.3 | 69 | (prereq of 3) | +1 hammer |
| Olduvai Gorge | Horizons r01 HP | world wonder | PRE | 210 | 8.6 | 41.0 | 60 | - | 6 hammers + 40 % worker speed; at the core WW median (39.3) the wonder rebalance aimed for (40.5) |
| Granary | core (XR) | ordinary | ANC | 125 | 12.4 | 99.2 | 98 | OVERPOWERED | rewritten by XR with folded effects; crime -3 is 7.5 of it |
| Forge | core | ordinary | ANC | 153 | 0.4 | 2.5 | 14 | UNMODELLED (prereq of 23) | +15 % hammers on a 7-hammer base = 1.2; pollution / unhealth / flammability eat it; Tools supply not priced |
| Market | core | ordinary | ANC | 153 | 8.8 | 57.4 | 90 | - | |
| Library | core (XR) | ordinary | CLA | 225 | 22.1 | 98.1 | 99 | OVERPOWERED | +10 research, +5 culture, education 16/turn |
| University | core | ordinary | MED | 368 | 42.7 | 116.0 | 99 | OVERPOWERED | |
| Factory | core | ordinary | IND | 710 | 13.4 | 18.8 | 74 | - | +20 % / +40 % with power |
| Hospital | core | ordinary | IND | 770 | 60.5 | 78.6 | 97 | OVERPOWERED | disease reduction 44 of it |
| Police Station | core (XR) | ordinary | IND | 800 | 92.2 | 115.3 | 100 | OVERPOWERED | crime -50/turn = 71 |
| The Great Library | core | world wonder | CLA | 1350 | 24.0 | 17.8 | 75 | - | |

The model ranks the classic core infrastructure (Library, University, Granary, Hospital, Market, Factory) high, as a
player would; Forge is its known weak spot (enabling value). Olduvai Gorge's story checks out: it costs 14 x a Rock
Gatherer and now gives 7.8 x its value, at the core median for prehistoric wonders.

## Core baseline (value per 1,000 iCost)

| class | PRE | ANC | CLA | MED | REN | IND | ATO | INF | NAN | TRA | GAL |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ordinary median (p25) | 50.0 (20.0) | 19.9 (9.0) | 17.3 (9.4) | 15.4 (3.1) | 12.7 (3.4) | 9.9 (2.9) | 6.6 (0.6) | 6.5 (2.3) | 5.4 (1.6) | 5.0 (2.1) | 9.1 (2.4) |
| national wonder median (p25) | 57.6 (15.2) | 18.0 (-1.2) | 21.0 (11.4) | 73.6 (39.7) | 34.2 (10.1) | 15.7 (9.6) | 9.1 (0.2) | 9.0 (2.4) | 9.9 (4.4) | 5.2 (4.2) | 3.1 (1.6) |
| world wonder median (p25) | 39.3 (24.7) | 14.2 (9.0) | 14.3 (3.8) | 11.3 (8.0) | 9.1 (5.5) | 8.3 (5.9) | 7.7 (4.4) | 4.2 (2.9) | 1.7 (1.4) | 3.1 (0.9) | 4.2 (1.4) |

Counts, p75 and p95 in `core_baseline.tsv`. Core outliers, for context only: 254 core buildings are NET-NEGATIVE (mostly
pollution-heavy industry and resource processors, e.g. the five national smelters of the Ancient era at -1.2 per turn),
362 are above p95 (most are the under-costed Pepper2000 space buildings), 71 core buildings are obsolete in or before
their own column (likely).

## How our content compares

Flags by content group (buildable buildings; culture-unit buildings left out):

| group | n | median pct | FOR-SHOW | DOMINATED | NET-NEG | NEAR-DUP | OVERPOW | UNMODELLED | SHORT-LIVED |
|---|---|---|---|---|---|---|---|---|---|
| core | 3421 | 53 | 15 % | - | 7 % | - | 11 % | 26 % | 1 % |
| FutureBuildings | 327 | 59 | 4 % | 13 % | 0 % | 3 % | 6 % | 8 % | 1 % |
| Horizons r01 | 206 | 53 | 11 % | 4 % | 2 % | 2 % | 5 % | 8 % | 1 % |
| Horizons r02 | 36 | 70 | 6 % | 0 % | 0 % | 0 % | 3 % | 3 % | 0 % |
| Horizons r03 | 64 | 77 | 2 % | 0 % | 0 % | 0 % | 27 % | 17 % | 0 % |
| Horizons r04 | 24 | 66 | 0 % | 12 % | 0 % | 0 % | 0 % | 4 % | 0 % |
| Horizons r06 | 14 | 70 | 0 % | 0 % | 0 % | 0 % | 29 % | 7 % | 0 % |
| Horizons r07 | 308 | 53 | 11 % | 9 % | 4 % | 0 % | 4 % | 7 % | 11 % |
| Horizons r08 | 446 | 51 | 3 % | 8 % | 1 % | 1 % | 1 % | 11 % | 4 % |
| Horizons r09 | 374 | 58 | 5 % | 12 % | 0 % | 7 % | 1 % | 6 % | 0 % |
| Horizons r11 | 563 | 49 | 6 % | 13 % | 1 % | 5 % | 1 % | 3 % | 0 % |
| Horizons r12 | 30 | 39 | 20 % | 0 % | 0 % | 0 % | 0 % | 0 % | 0 % |
| Horizons r13 | 22 | 42 | 9 % | 9 % | 0 % | 5 % | 0 % | 0 % | 0 % |
| Horizons r14 | 509 | 43 | 10 % | 33 % | 1 % | 6 % | 0 % | 3 % | 2 % |
| Horizons r15 | 15 | 52 | 0 % | 13 % | 0 % | 0 % | 0 % | 0 % | 0 % |
| **all ours** | **2963** | **52** | **7 % (195)** | **14 % (413)** | **1 % (26)** | **3 % (101)** | **3 % (77)** | **7 % (212)** | **2 % (70)** |

(Rounds 5, 10 and 16 add no buildable buildings of their own. Absolute counts per cell in `_work\report_numbers.md`.)

Where buildings fall among their core peers:

| group | below core p25 | p25-median | median-p75 | above p75 |
|---|---|---|---|---|
| core | 21 % | 25 % | 25 % | 29 % |
| FutureBuildings | 4 % | 27 % | 54 % | 15 % |
| Horizons r07 | 12 % | 34 % | 34 % | 21 % |
| Horizons r08 | 4 % | 44 % | 35 % | 17 % |
| Horizons r09 | 6 % | 23 % | 63 % | 8 % |
| Horizons r11 | 6 % | 45 % | 35 % | 14 % |
| Horizons r14 | 11 % | 54 % | 22 % | 13 % |
| all ours | 7 % | 38 % | 39 % | 16 % |

By class: ordinary 7 % FOR-SHOW / 21 % DOMINATED / 5 % NEAR-DUP (median pct 48); national wonders 10 % / 1 % / 3 %
(median 65); world wonders 4 % / 1 % / 0 % (median 55 - the wonder rebalance shows). By era: the Classical (17 %) and
Medieval (13 %) eras have the most FOR-SHOW buildings of ours, the Atomic era the least (1 %) but the most DOMINATED
(21 %, with Information).

Batches with the highest FOR-SHOW share (at least 5 buildings):

| batch | n | median pct | FOR-SHOW | what |
|---|---|---|---|---|
| r09 BM (orbital wardens) | 33 | 22 | 15 (45 %) | defence / XP / espionage in space; military valued ~0, properties 0 in space |
| r07 TG (resource processors) | 15 | 16 | 6 (40 %) | 8 of 15 NET-NEGATIVE: pollution + unhealth for +2-4 commerce |
| r14 NH | 13 | 32 | 5 (38 %) | late infill (Acetate Plant: value 10.5 per turn for 9,805 at GAL) |
| r14 NK | 13 | 30 | 5 (38 %) | |
| r14 ZM | 28 | 28 | 10 (36 %) | also 82 % DOMINATED |
| r14 JT, r11 RP, r01 HR, r07 TE, r14 ZK, r11 PA, r07 TW | 13-24 | 30-48 | 24-31 % | |

### Worst offenders (FOR-SHOW of ours, lowest relative to the peer median)

| building | batch | class | era | iCost | value/turn | per 1000 (peer median) | flags |
|---|---|---|---|---|---|---|---|
| Ammonia Synthesis Plant | r07 TF | ordinary | ATO | 990 | -12.0 | -12.2 (6.6) | NET-NEG |
| Rare Earth Separation Plant | r07 TG | ordinary | INF | 1845 | -19.3 | -10.5 (6.5) | NET-NEG, DOMINATED |
| Alumina Refinery | r07 TG | ordinary | IND | 710 | -11.0 | -15.5 (9.9) | NET-NEG, DOMINATED |
| Coke Ovens | r07 TG | ordinary | REN | 555 | -10.0 | -17.9 (12.7) | NET-NEG |
| Railhead Stockyards | r14 ZK | ordinary | IND | 870 | -9.3 | -10.7 (9.9) | NET-NEG, DOMINATED |
| Flotation Mill | r08 CM | ordinary | IND | 870 | -7.2 | -8.2 (9.9) | NET-NEG |
| Blasting Works | r01 HI | ordinary | IND | 740 | -5.0 | -6.8 (9.9) | NET-NEG, DOMINATED |
| Lottery Office | r07 TN | ordinary | REN | 475 | -4.1 | -8.6 (12.7) | NET-NEG |
| Amsterdam Bourse | r01 HR | world wonder | REN | 2730 | -6.8 | -2.5 (9.1) | NET-NEG (crime 18.9) |
| Factory Time Clock | r07 TK | ordinary | IND | 800 | -1.7 | -2.2 (9.9) | NET-NEG (-1 happy for +5 % hammers) |
| Condotta Office | r11 RW | ordinary | MED | 380 | 0.1 | 0.1 (15.4) | 2 gold upkeep eats +20 % military production |
| Spear Hardening Pit / Hafting Bench | r01 HP | ordinary | PRE | 40 / 50 | 0.1 | 2.3 / 2.5 (50.0) | one XP point / +x % for one unit |
| Ballista Range | r01 HC | ordinary | CLA | 243 | 0.3 | 1.2 (17.3) | XP only |
| Ablative Hull Armour, Boarding Drill Hall (and, UNMODELLED for their sensor tags, Debris Catalogue Office, Sentinel Mote Swarm) | r09 BM | ordinary | TRA | 6,655-7,805 | 4.8-6.0 | 0.7-0.8 (5.0) | defence in space |

The full list (40 rows) and all OVERPOWERED / NET-NEGATIVE rows are in `_work\report_numbers.md`; every building has a
row in `building_values.tsv`.

### Overpowered (ours above the core p95)

- **By design, leave alone:** round-3 megacity cores and orbital wonders (Sunward Habitat Shell 311 per 1000, Habitat
  Belt 212, Habitat Constellation 186, Swarm Fabrication Commons 152, Zero-G Assembly Halls 145, Cylinder Archipelago
  119, Tsiolkovsky's Greenhouse, Topopolis): valued at 300 citizens; FutureBuildings7 megaworks (+300 % chains, ~101-103
  vs p95 100); the round-6 outbound wonders (Lunar Ark, Starshade, Sailbeam, Daedalus) and FB10 wonders sit above a
  thin late-wonder baseline (TRA p95 8.9).
- **Worth a look:** the Legacy national wonders of batch HL (House of Tablets 199 per 1000 vs p95 85, Roman Engineers
  128 vs 67, Pioneers of Computing 76 vs 25, Museum of Flight 69 vs 25, Megalithic Trail 123 vs 85, Frontiers of
  Physics: a free tech) - capstone-style rewards on purpose (capstone buff, 2026-11-18), but far above any core NW;
  round 7 / 8 / 11 crime and disease buildings (Settlement Upgrading Office 74 vs 44, Legal Aid Office 81 vs 50, Union
  Hiring Hall 76, Assize Court 108 vs 81, Police Radio Room, Board of Health, Vaccination Station, Child Guidance Clinic,
  Special Branch Office, Coroner's Office, Infirmary, Isolation Hospital, Judge Advocate's Office) - each removes
  15-20 crime and / or disease per turn (steady state about 175-280 points), which the ladder model prices close to a
  core Police Station (-50 crime); Gutenberg's Press and
  Tower of the Winds (FreeBuilding in every city).

### Patterns

- **"Commerce-only infill", mostly round 14:** 9 FOR-SHOW buildings whose whole value is CommerceChanges (6 of round
  14, 3 of round 7; median iCost 280, 2.2 per turn, 7 per 1000 vs a peer median of 17); 7 more are yields only (5 of
  round 14; median 2,305 hammers for 4.4 per turn). Round
  14's 509 buildings have the lowest median percentile of the big rounds (43) and 33 % are DOMINATED: many duplicate a
  core building of an earlier column (Bibliographic Institute vs City College: 1,685 for 5.2 vs 870 for 22.3; Railhead
  Stockyards vs Business School; Boundary Stone Field vs Seal Maker), or an earlier one of ours (Regalia Treasury =
  Pageant House, Athletes' Village vs Exhibition Hall, Jantar Mantar vs Ulugh Beg Observatory).
- **Heavy industry pays for its pollution in nothing:** resource processors of rounds 7 (TG, TF), 8 (CM), 11 (RP) and
  14 (ZK) give +2-4 commerce or +1-2 hammers and add air + water pollution (+5 each), -1 to -3 health and flammability.
  They exist to supply a manufactured resource; where 3 or more buildings need that resource the row is UNMODELLED
  (46 of ours), otherwise the supply does not show.
- **Defence and espionage buildings** (r09 BM, FB "Ion Point-Defense Grid", r01 HT Hydrophone Station, r14 ZM
  Anti-Ballistic Missile Battery with 2 gold upkeep) score almost nothing in peacetime; the model gives military
  value close to 0, so read these rows as "no peacetime use", not as proof they are useless.
- **Early military "flavour" buildings** of round 1 (Spear Hardening Pit, Hafting Bench, Ballista Range): one XP point
  or a small unit-production bonus; value 0.1-0.3 per turn.
- **Laboratory / observatory clones** (rounds 9, 11, 14): 48 NEAR-DUPLICATE groups, largest: Lyot Coronagraph, Night
  Lights Survey, Protein Crystal Lab, Quantum Repeater Telescope (one profile); Metamaterial Optics Lab, Orbiting Guide
  Star, Superheavy Element Lab; Card Catalogue Hall, Primate Research Centre, Strategic Studies Institute.
- **SHORT-LIVED** (70, 35 in round 7): mostly replaced by a building whose tech sits at or before their own column
  (round 7's weave moved techs; e.g. Plasterer's Workshop, Geographer's School, Farrier). (Correction 2026-12-13: the two "likely
  OBSOLETE-ON-ARRIVAL" buildings, Electric Bus Depot and Replicator Containment Facility, name DISABLED obsolete
  techs that can never be researched - a false positive; the audit now ignores disabled ObsoleteTechs.)

## Fix rules (proposed, not applied) - `fix_proposal.tsv`

In the style of the wonder rebalance: keep the house cost, change effects. First rule that applies per building.

| rule | buildings | what | size |
|---|---|---|---|
| RAISE | 127 (ordinary 74, WW 31, NW 22) | FOR-SHOW without an unmodelled reason: scale the building's own effects up to the core era median of its class (the wonder tool's `scale()`; percent caps, fill with the main yield) | +2,405 value per turn in total |
| FIX-NEGATIVE | 19 (ordinary 17, WW 2) | NET-NEGATIVE: halve the pollution / unhealth sources or add the missing yield, then treat as RAISE | +279 |
| RETIRE-OR-MERGE | 55 (ordinary 53) | FOR-SHOW and DOMINATED: retire, or fold its flavour into the dominating building's text | - |
| MERGE | 95 in 48 groups | NEAR-DUPLICATE: keep one per group, give the others a distinct effect or retire them | - |
| CUT | 77 (60 outside OH / OW) | OVERPOWERED: cut to the core p75 - recommended only for the Earth ordinary buildings (crime / disease group, Grand Boulevard, Disarmament Depot); megacity / space / capstone / Legacy content is by design | -17,000 per turn outside OH / OW |
| no change | 305 DOMINATED buildings no rule above takes | stacking makes them useful; differentiate when touched next | - |

## Join with the AI coverage table

`building_values.tsv` has one `v_<Tag>` column per value part (XML tag names; `value_by_tag.tsv` sums them for ours and
core). A first read of `ai\ai_tag_coverage.tsv` as it stands: 80.0 % of our positive modelled value sits in tags the AI
SCORES (core 87.6 %), 15.6 % in PARTIAL tags (core 10.5 %) and 3.9 % in IGNORED tags (core 1.2 %). The largest
not-fully-scored value of ours: PropertyManipulators (PARTIAL), iGreatPeopleRateChange (PARTIAL), TechYieldChanges
(IGNORED; mostly the round-3 habitat cores), SpecialistCounts (PARTIAL), iGreatPeopleRateModifier (PARTIAL), bGoldenAge
(IGNORED), iMaintenanceModifier / iGlobalMaintenanceModifier (IGNORED). The coordinator owns the real join.

## What a later bench run should measure

1. The property model: steady-state crime / disease / pollution / education of a mid-game city before and after one
   crime building (e.g. Legal Aid Office) - does -50 crime per turn really remove ~6 crime buildings' penalties?
2. Whether the NET-NEGATIVE processors raise pollution enough to trigger smog / groundwater rungs in a real city.
3. The two OBSOLETE-ON-ARRIVAL candidates: can they be built at all on the player's usual tech path?
4. Military value of defence buildings in an AI war (not priced here).

## Files

- `building_values.tsv` - every building type (8,449): identity, class, era, tech column, cost (Snail), iCost, house
  cost and ratio, upkeep, value per turn, per 1000, payback, percentile and peer p25 / median / p95, flags, gates,
  life, obsolete-on-arrival, unmodelled reasons, related buildings (dominator, duplicates), main parts, `v_<Tag>` per
  value part.
- `core_baseline.tsv`, `fix_proposal.tsv`, `value_by_tag.tsv`.
- `_work\audit_values.py` (model, flags, tables), `_work\report.py` (summary tables -> `_work\report_numbers.md`),
  `_work\load.py` (merged game state, cache `_work\cache\game.pickle`), `_work\inventory.py` (loaded files in load
  order), `_work\refs.py` (Python / event references), `_work\census.py` (tag census, or `census.py <Type>` to print a
  merged entry). `_work\cache\batch_round.json` (from `tools\integrate.py` BATCHES) and `cost_cols.json` (from
  `tools\hz_r7.cost_columns_view` with the round patches) come from `python _work\export_meta.py` (read-only; rerun
  it if the batch list or a tech plan changes).
- Regenerate: `python _work\audit_values.py` (from the caches) or `python _work\audit_values.py --reload` (re-read the
  installed XML).

## Addendum 2026-12-13: model fix and the building raise

- Property model: the operating window is now sampled at 200 points instead of 10 (the ladder is a step function; 10
  samples made 12 points of crime swing a building by up to 20 value). Before the raise this gave, for ours: FOR-SHOW
  208 (7 %), DOMINATED 412, NET-NEGATIVE 23, NEAR-DUPLICATE 87 (48 -> 42 groups), OVERPOWERED 79; the tables above are
  the 2026-12-12 run.
- Disabled ObsoleteTechs are ignored (see the correction above).
- The user decided to buff the weak buildings and keep the strong ones (`content\balance\raise\README.md`,
  `WATCHLIST.md`). After the raise was installed, ours: FOR-SHOW 0, NET-NEGATIVE 0, DOMINATED 355 (12 %; none of the
  raised buildings), OVERPOWERED 79 (unchanged), median percentile 55 (core 54).
