# Round 11 - census of the live game per tech column and era (2026-11-28)

What a player can get today: core XML plus every module the game loads (Horizons rounds 1-10 included), per tech grid
column (iGridX 1-164) and per era. Per-column numbers: `census_r11.tsv` (section 1 = columns, section 2 = eras +
total, section 3 = unit upgrade edges with gaps of 15+ columns). Read-only; nothing in the game was changed.

## Method

- **Files.** The loader of `tools\build_names_r7.py` / `survey\c2c_model.py`: every core XML file under `Assets\XML`
  first, then the module leaf folders that the MLF files switch on, in listed order: Alt_Timelines\Lara_Croft,
  Alt_Timelines\Megafauna, Cultures, Pepper2000, FutureBuildings, Horizons, Thunderbrd\Traits, NotSoGood. Not loaded
  (bLoad 0): the 11 Alt_Timelines "punk" folders, the 6 Bad_Karma folders, P2K_Multimaps_Test, zWIP.
- **Merge rule.** Same Type again = sparse merge of the tags the later entry carries; `bForceOverwrite` 1 replaces the
  entry; `ReplacementID` entries skipped. The FIRST definer stays the origin, so the 118 core buildings that
  `zDepend_Horizons_XR` force-overwrites still count as core (hz_ columns = defined by the Horizons module).
- **Attribution.** Each item goes to the column / era of its tech: buildings and units PrereqTech + `TechTypes`
  (highest iGridX wins); improvements: the lowest live build, or the improvement's own PrereqTech if that is later;
  bonuses TechReveal (else TechCityTrade); civics, projects, religions, corporations, promotions TechPrereq; event
  triggers the highest AndPreReqs tech, or the earliest live OrPreReqs tech if that is later. No tech = row "none".
  A column's era = the era most of its techs have; per-era rows use each item's own tech era.
- **Excluded** (not counted anywhere): 120 techs (bDisable / TECH_DUMMY; all Cosmic, Transcendent and Future techs
  are disabled, so those eras are empty); items whose tech is disabled: 374 buildings, 20 units, 181 promotions,
  3 civics, 22 improvements, 15 bonuses; 851 buildings with iCost <= 0 (property levels, Wonders of Nature, event-only
  memorials, saga trophies - given, never built; the 180 bAutoBuild buildings all fall under these two rules); 101 improvements with
  bGraphicalOnly (terraform / plant / placing actions, internal) and 2 with no live build (goody huts); 5 event
  triggers with no Events and 1 with iPercentGamesActive 0. Every enabled tech is reachable (fixpoint check).
  Comments are dropped by the parser. No building or unit is bGraphicalOnly, none uses dependency tags.
- **Counted though gated otherwise:** 206 promotions that need a combat game option, 10 units with PrereqGameOption,
  resource / map-category / culture gates. Units of a culture or one civilization (843: all 808 of the Cultures
  module incl. 406 heroes, plus 35 more) are counted in `units` but left out of **generic units** (= iCost > 0, not
  culture-unique, not hero, not animal), which every ratio and every unit thin spot below uses.
- **Building classes** from the engine (CvGameCoreUtils.cpp 339-352): world wonder = iMaxGlobalInstances != -1,
  national = iMaxPlayerInstances (or team) != -1, else ordinary. The 424 culture buildings
  (SPECIALBUILDING_C2C_CULTURE) are world-unique but kept in their own column `bld_culture`, not in world wonders.
  Checked: The Great Library / Colossus / Oracle = world, Heroic Epic / National Epic / Palace = national.
- **Wonder field** (for "fields" below): the wonder's highest `Flavors` entry (FLAVOR_X -> field; GROWTH with 3+
  happiness / health becomes happiness/health); 319 wonders without flavours scored by their yields (commerce and
  yield changes, percent modifiers x 0.25, happiness / health x 2, free XP -> military, religion tags -> religion).
- **Map resources** = bonuses outside the classes CULTURE, MANUFACTURED, WONDER, GENMODS (147; the same set as the
  bonuses with an iPlacementOrder). The other 806 are in `bonuses_other`.
- Spot checks by hand: column 34 (TECH_CLASSICAL_LIFESTYLE) has 4 buildings in the XML, all property levels with
  no iCost (education / tourism levels) -> 0 counted; column 44 TECH_HZ_PUPPETRY: 2 buildings in Horizons_CS = 2
  counted; GreatWonders file: 392 entries, 5 relics without iCost excluded, 386 world wonders + 1 culture building.
- Scripts (temporary scratch, may be cleared): `census.py` (loader), `analyze.py` (TSV + thin spots), `md_tables.py`
  in `C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\cb4473c3-3690-4ff2-91bc-4f570f7faf1c\scratchpad\census`.

## Whole-game totals (live)

1,140 techs in 163 columns (column 163 is empty), 316 of them Horizons. 5,963 buildings: 4,171 ordinary, 364
national, 1,004 world wonders, 424 culture buildings (1,567 = 26 % from Horizons; 439 of the 1,004 world wonders).
2,215 units (1,688 trainable; 788 generic; 226 Horizons): land 1,947, sea 212, air 49, immobile 7. 1,123 promotions,
298 civics in 18 categories, 199 improvements, 147 map resources (+806 other bonuses), 64 projects, 35 religions,
31 corporations, 969 event triggers (377 of them quest-style iWeight -1). Ratios over all techs: 4.9 buildings,
0.69 generic units and 0.88 world wonders per tech; median column: 3.67 buildings, 0.40 units, 0.80 wonders per tech.

## Per era

Buildings in the ratio = ordinary + national + world. Units = all live units (generic in brackets).

| era | cols | techs | ordinary | national | world | culture | units (generic) | promos | civics | impr. | map res. | projects | relig. | corps | events | bld/tech | units/tech | WW/tech |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Prehistoric | 1-18 | 105 | 392 | 14 | 50 | 52 | 140 (54) | 122 | 14 | 24 | 95 | 0 | 4 | 0 | 88 | 4.3 | 0.51 | 0.48 |
| Ancient | 19-33 | 124 | 437 | 14 | 79 | 156 | 240 (56) | 55 | 30 | 23 | 13 | 1 | 11 | 0 | 79 | 4.3 | 0.45 | 0.64 |
| Classical | 34-44 | 78 | 195 | 12 | 98 | 69 | 192 (61) | 59 | 28 | 10 | 0 | 2 | 10 | 0 | 58 | 3.9 | 0.78 | 1.26 |
| Medieval | 45-55 | 82 | 144 | 23 | 87 | 73 | 244 (63) | 28 | 24 | 10 | 2 | 3 | 3 | 0 | 45 | 3.1 | 0.77 | 1.06 |
| Renaissance | 56-69 | 106 | 207 | 35 | 106 | 58 | 287 (81) | 34 | 35 | 7 | 7 | 4 | 1 | 0 | 79 | 3.3 | 0.76 | 1.00 |
| Industrial | 70-84 | 112 | 324 | 40 | 92 | 12 | 101 (49) | 37 | 18 | 11 | 1 | 2 | 3 | 0 | 53 | 4.1 | 0.44 | 0.82 |
| Atomic | 85-104 | 141 | 358 | 38 | 124 | 4 | 215 (136) | 57 | 29 | 19 | 7 | 12 | 2 | 0 | 72 | 3.7 | 0.96 | 0.88 |
| Information | 105-122 | 110 | 260 | 27 | 69 | 0 | 66 (48) | 29 | 19 | 12 | 3 | 12 | 1 | 0 | 29 | 3.2 | 0.44 | 0.63 |
| Nanotech | 123-136 | 109 | 612 | 43 | 65 | 0 | 75 (72) | 33 | 20 | 28 | 4 | 4 | 0 | 0 | 24 | 6.6 | 0.66 | 0.60 |
| Transhuman | 137-149 | 96 | 541 | 56 | 86 | 0 | 55 (49) | 35 | 26 | 24 | 8 | 13 | 0 | 0 | 27 | 7.1 | 0.51 | 0.90 |
| Stellar | 150-164 | 77 | 483 | 57 | 127 | 0 | 55 (50) | 17 | 37 | 31 | 7 | 11 | 0 | 0 | 15 | 8.7 | 0.65 | 1.65 |
| (no tech) | - | 0 | 218 | 5 | 21 | 0 | 545 (69) | 617 | 18 | 0 | 0 | 0 | 0 | 31 | 400 | - | - | - |
| **all** | 1-164 | 1140 | 4171 | 364 | 1004 | 424 | 2215 (788) | 1123 | 298 | 199 | 147 | 64 | 35 | 31 | 969 | 4.9 | 0.69 | 0.88 |

(Era C2C_ERA_GALACTIC displays as "Stellar". Corporations all have no tech prerequisite in their XML; their
prerequisites are bonuses / buildings.)

## Civics per category

| category | live civics | Horizons | earliest-latest column | at column 137+ |
|---|---|---|---|---|
| HZ_FOREIGN | 12 | 12 | 15-156 | 2 |
| HZ_JUSTICE | 12 | 12 | 28-138 | 1 |
| HZ_PURPOSE | 14 | 14 | 22-154 | 5 |
| IMMIGRATION | 14 | 6 | 35-156 | 3 |
| LANGUAGE | 14 | 5 | 1-159 | 2 |
| GARBAGE | 15 | 4 | 10-155 | 3 |
| WORKFORCE | 16 | 5 | 4-161 | 4 |
| AGRICULTURE | 17 | 6 | 20-159 | 3 |
| MILITARY | 17 | 5 | 9-160 | 3 |
| RELIGION | 17 | 5 | 5-162 | 3 |
| CURRENCY | 18 | 6 | 22-161 | 4 |
| POWER | 18 | 5 | 9-164 | 4 |
| WELFARE | 18 | 6 | 20-158 | 3 |
| ECONOMY | 19 | 5 | 8-159 | 4 |
| GOVERNMENT | 19 | 6 | 14-160 | 5 |
| RULE | 19 | 4 | 24-154 | 5 |
| SOCIETY | 19 | 6 | 13-162 | 5 |
| EDUCATION | 20 | 6 | 3-159 | 4 |

Every category also has one civic with no tech (its default). Within a category the civics spread evenly over
the eras (1-4 per era).

## Thin spots

(Round 11 may fill only spots at live column 25 or later - DECISIONS_R11 3; the Prehistoric gaps and columns 4-8, 21 are out of
reach, so are the early animal-mount and Outrigger edges unless the new unit itself sits at column 25+.)

**Columns, buildings.** No 5-column window falls below half the median buildings per tech. The weak columns:
- Single-tech era-gate columns with 0 buildings: 34 (Classical Lifestyle), 45, 70, 85, 105 (and 56, 123 with 1).
- Fewest buildings per tech among columns with 3+ techs: **44** (Classical, 4 techs, 4 buildings, 0 wonders),
  **29** (Ancient, 10 techs, 15), **32** (10, 18), **114** (Information, 5, 9), **4** (Prehistoric, 7, 13), **21** (10, 19),
  **31** (10, 20), **84** (Industrial, 3, 6), **97** (Atomic, 3, 6), **104** (3, 6), also 118 and 121 (3, 6). Median 3.67.
- The Ancient core (columns 21-32, ten techs each) has the most techs per column and 1.5-2.0 buildings per tech.

**Columns, units** (generic units; median 0.40 per tech; 38 columns have none). The worst, all with 0 units:
**152** (Stellar, 10 techs), **41** (Classical, 8), **43** (7), **131** (Nanotech, 7), **6** (Prehistoric, 6), **33** (6),
**63** (Renaissance, 6), **102** (Atomic, 6), then **50, 60, 69, 78, 82, 114** (5 techs each). Five-column windows
below half the median: **4-8** (5 units / 34 techs), **41-45** (1 / 28), **80-85** (2 / 31), **113-117** (7 / 36).
By era: Industrial (0.44) and Information (0.44) are the thinnest, Atomic the richest (0.96).

**World wonders.** Median 0.80 per tech. Thinnest stretches: columns **1-11** (25 wonders / 69 techs = 0.36) and
**112-116** (13 / 36); per 10-column block the low points are 1-10 (23 / 62 techs), 101-110 (45 / 63),
**111-120 (36 / 63)**, 121-130 (42 / 76), against 84 in the best blocks. Columns with 5+ techs and no wonder: 3, 5.
By era: Prehistoric 0.48, Nanotech 0.60, Information 0.63, Ancient 0.64 wonders per tech; Stellar has 1.65.

**Wonder fields per era** (bold 0 = no world wonder of that field in the era):

| era | production | science | culture | gold | military | religion | growth | happy/health | espionage | other |
|---|---|---|---|---|---|---|---|---|---|---|
| Prehistoric | 7 | 1 | 17 | 10 | 8 | **0** | 3 | 4 | **0** | **0** |
| Ancient | 4 | 7 | 22 | 10 | 9 | 10 | 10 | 5 | 1 | 1 |
| Classical | 1 | 14 | 18 | 9 | 21 | 20 | 7 | 6 | 2 | **0** |
| Medieval | 4 | 15 | 23 | 23 | 4 | 7 | 7 | 1 | 3 | **0** |
| Renaissance | 6 | 26 | 23 | 25 | 9 | 5 | 8 | 3 | 1 | **0** |
| Industrial | 6 | 16 | 33 | 16 | 5 | **0** | 10 | 2 | 4 | **0** |
| Atomic | 2 | 34 | 35 | 23 | 10 | **0** | 7 | 4 | 5 | 4 |
| Information | 4 | 35 | 7 | 16 | 1 | **0** | 1 | 1 | **0** | 4 |
| Nanotech | 9 | 12 | 5 | 17 | 1 | **0** | 10 | 6 | 2 | 3 |
| Transhuman | 14 | 20 | 7 | 20 | 4 | **0** | 10 | 8 | 1 | 2 |
| Stellar | 18 | 26 | 27 | 21 | 5 | **0** | 16 | 12 | 1 | 1 |

Gaps: no religion wonder after the Renaissance (6 eras); no espionage wonder in Prehistoric and Information (1-5
elsewhere); military only 1 each in Information and Nanotech; production 1 in Classical, 2 in Atomic; science 1 in
Prehistoric; culture 5-7 in Information-Transhuman; growth and happiness/health 1 each in Information;
happiness/health 1 in Medieval. The Information era is thin in almost every field except science and gold.

**Unit lines** (generic trainable units; upgrade graph = live `UnitUpgrades`; full list of 225 edges with a gap of
15+ columns in TSV section 3). Largest military gaps between a unit and its upgrade:
- Animal-mount line: Llama Rider 18 -> Autogyro / Armored Car 88 (70); Llama Archer 37 -> same (51); Bison Rider 18 ->
  Cuirassier 58 (40); Bear Rider 18 -> Bear Knight 52 -> Autogyro 88; Pack Llama 16 -> Adventurer 54 (38).
- The Information gap: Modern Infantry 92 -> Exoarmored 118 / Chrome 125 / Tesla Infantry 129 (26-37); Special Forces
  96 -> HT Sniper 130 (34); Modern Paratrooper 98 -> Dropship 132; Modern Hovercraft 98 -> Hitech Hovercraft 132;
  Modern Armor 101 -> Droid Tank 132 (31); Rocket Artillery 101 -> Hover Artillery 124; Modern Machine Gun 92 ->
  Unmanned MG 119; Stealth Bomber 108 -> Orbital Bomber 133; Landing Ship 92 -> Fusion Transport 124; Missile Cruiser
  100 -> Fusion Cruiser 129; Nuclear Submarine 100 -> Fusion Submarine 128. The units of columns ~92-101 wait 25-35
  columns for their next step.
- Navy: Battleship 94 -> Fusion Battleship 144 (50); Nuclear Carrier 98 -> Fusion Carrier 140 (42); Outrigger 14 ->
  Longship 47 (33); Lapita Canoe 22 -> Caravel 54 (32).
- Late armour: Plasma Armor 119 -> Diamondoid Tank 153 (34); Thermobaric Tank 116 -> Dreadnought 144 (28); Cislunar
  Infantry 125 -> Swarm Guardian 155 (30).
- Civilian: Worker-animal and early workers (25) -> Industrial Worker 75 (50); Medic 76 -> Medical Lab Tech 124 (48);
  Bulldozer 79 -> Clones 126 (47); Entertainer 49 -> Celebrity 92 (43); Workboat Modern 72 -> Construct Ship 113 (41).

Lines that end early (last unit, no live upgrade, far before column 164): diesel navy ends at 88-106 (Assault Ship,
CG Cutter, Hospital Ship II, Modern Frigate); Drone and UAV 108; Precision Attack Missile and Unmanned Machine Gun 119;
Scout Mech 120; FF Destroyer I and Fusion Transport 124; Plasma Thrower 125; Shockwave APC 127; Fusion Submarine 128;
Fusion Cruiser, Tesla Infantry 129; HT Sniper, Siege Droid, Walker Artillery 130; Dropship, Droid Helicopter, Hitech
Hovercraft 132; Levitation Artillery 133. Nukes (ICBM 95 ... Poison Nova 133) have no upgrades by design.

Groups and classes (last new generic unit; "tail" = columns to 164): siege group ends at **133** (tail 31, nothing in
Transhuman / Stellar); mounted/armour only 2 units in Transhuman and 1 in Stellar (last 153); naval 2 and 1 (last
156); melee ends 87 and archers 58 (replaced by gun lines, by design). Classes with a stretch of 20+ columns
without a new unit: GUN 119-144, HOVERCRAFT 98-132, STRIKE_TEAM 96-130, ROCKET_LAUNCHER 48-89, SPY 29-58 and 89-109,
THROWING 40-64-87, TRADE 94-127, ENTERTAINER 92-126, WORKER 95-116, SEA_WORKER 22-47 and 88-113, SETTLER 37-124.
Classes that stop 30+ columns before the end: SUBMARINE 128, STEALTH 125, MISSILE 119, AIR_RECON 108, JET_FIGHTERS
101, BOMBERS 100, WHEELED 101, DIESEL_SHIPS 106, HUNTER 95, HELICOPTER / TRACKED / HOVERCRAFT 132, STRIKE_TEAM 130.
Domains: no land, sea or air stretch of 20+ columns without a new military unit; the first air-group unit is at 67
(balloon, land domain), the first DOMAIN_AIR unit at 86. Missionaries end at 47, great captains at 58.

**Civic categories with few choices:** the three Horizons categories FOREIGN and JUSTICE (12 each, JUSTICE has one
civic after column 138), PURPOSE (14); among core ones LANGUAGE and IMMIGRATION (14, LANGUAGE only 2 at 137+) and
GARBAGE (15). All others have 16-20.

**Other kinds.** Map resources stop early: 95 of 147 are Prehistoric, 13 Ancient, 0 Classical, 1-8 per later era. Religions
stop after the Information era (35 total, 0 from Nanotech on). Projects: 0 Prehistoric, 1-4 per era up to the
Industrial era, 11-13 from Atomic on except Nanotech (4). Event triggers: 45-88 per era up to Atomic, 15-29 from
Information on. Promotions with a tech: 17 in Stellar, 28-57 per era from Medieval on (617 have no tech).

## Caveats

- Other gates are not modelled: resource, building, map-category (Earth / space), culture, game-option, civic and
  religion prerequisites; a counted item may be unbuildable in a given game. Obsolete techs are ignored.
- Units with no tech sit in row "none" (animals, missionaries, executives, great people, 545 in all).
- The wonder-field rule is a simple flavour rule; Wonders that are mainly happiness or health but carry a GOLD or
  CULTURE flavour are filed under that flavour.
- Module selection follows the MLF files as `c2c_model.module_leaf_dirs` reads them (the tool chain's rule since
  round 1); the per-column numbers are independent of load order except for merged tags.
