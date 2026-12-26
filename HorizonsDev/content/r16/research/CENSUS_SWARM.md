# Round 16 "Sunward" - census of the live swarm, the Sun on the map, pace (`r16-census`)

Read-only research, 2026-12-07. Scratch scripts: `R16\research\_work_census\`. Save copy:
`R16\research\save_copy_r16\save_bc4580.CivBeyondSwordSave` (copy of the player's newest save
`Saves\single\jeffr July 1, BC-4580.CivBeyondSwordSave`, 2026-12-04 15:11; no newer save exists).

Status: DONE 2026-12-07 (all of C1-C6 filled; sections in the order C4, C1, C2, C3, C5, C6).

### Summary for the designer

| finding | value | section |
|---|---|---|
| ring at Giant, player's map (Large Earth) | d1 48 plots, d2 56: **104 plots at d<=2**; Sun disc 109 plots. Standard Earth, Giant: 56 + 64 = 120, Sun 145 | C3 |
| ring terrain | `TERRAIN_INNER_SOLAR_SYSTEM`, bFound 1, with 0-4 cislunar plots in d2; the disc touches the asteroid belt on every size | C3 |
| a field improvement already exists | `IMPROVEMENT_HZ_MIRROR_SWARM` (secondary layer, one per plot); `IMPROVEMENT_SUN_SCOOP` is valid on the Sun's own plots | C1c |
| the player's game | Giant C2C_Sol, Large Earth, Snail, **Mastery game (all 15 victories on)**, turn 1,887, Ancient era, column 32 of 188 | C4 |
| pace | capstone = **1,080 M beakers at Snail = 332 turns at 3.25 M/turn**; Coordinator 960,000 hammers = 96 turns at 10,000/turn | C2 |
| recommendation | capstone iCost 6,000,000 -> **560,000** (3 x column 186): 31 Snail turns at 3.25 M | C2e |

Open questions:
- (r16-eng) Can a `bCanMoveImpassable` worker enter and build on `TERRAIN_SUN`?
- Why does `(6,51)` have a rocky / active-volcano plot in ring d2 of the player's map?
- What research does a real empire make at columns 176-188? Nothing measured; the measured point is 3.25 M at about column 138.

## C4. The player's game

Read from the save copy with `HZ\engine\savetools` (c2csave / save_rows) and my scripts
`_work_census\save_game.py`, `save_plots.py` (InitCore read from the save head, `CvMap`, `CvGame`, `CvPlot`, `CvTeam`).

| item | value | where read |
|---|---|---|
| game created | `m_gameId` 18-11-2026 08:33 (the new game after round 10; not the 2024 game) | CvGame |
| map script | `C2C_Sol` | InitCore `m_szMapScriptName` |
| world size | index 6 = `WORLDSIZE_GIANT`, grid 164 x 164 = 26,896 plots | InitCore `m_eWorldSize`, CvMap `m_iGridWidth/Height` |
| custom map options | ONE stored option, value 1 = **"Large Earth"** (Sun and Moon radius x 0.85). The game predates round 13's second option "World age" (it has no Ice Age) | InitCore `m_aeCustomMapOptions` = [1]; `C2C_Sol.py` `EARTH_OPTIONS` |
| speed | `GAMESPEED_SNAIL` (iSpeedPercent 600, 12,000 turns) | InitCore `m_eGameSpeed` (class map 31, index 2) |
| sea level / climate / era | SEALEVEL_LOW (index 0) / climate 0 / start era 0 | InitCore |
| handicap | player 0 Chieftain (index 1), AIs Noble (index 3) | InitCore `m_aeHandicap` |
| human | slot 0 only (`SS_TAKEN`), America | InitCore `m_aeSlotStatus`; HzHistory data |
| turn | 1,887 of 12,000 (`m_iMaxTurns` 12000); date 4580 BC | CvGame `m_iElapsedGameTurns`, InitCore `m_iGameTurn` |
| cities / population | 59 cities, 398 pop in the whole world | CvGame |
| technology frontier | team 0 (the player): 210 techs, furthest column **32 of 188**, Ancient era (e.g. Seafaring, Scriptures, Brass Working). AIs: 63 techs (col 13) and 95 techs (col 18) for the next two teams | CvTeam `m_pabHasTech` vs `techs.json` (iGridX) |
| victories | all 15 ON, incl. `VICTORY_TOTAL` (Mastery) and `VICTORY_DYSON_SWARM` (index 10) | InitCore `m_abVictories` |
| **Mastery game?** | **YES** (`VICTORY_TOTAL` on). As round 8 found: under Mastery no other victory ENDS the game; the swarm victory is recorded, not game-ending | same; memory `crescendo-round.md` |
| options that matter here | Several Improvements per Tile (`GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS`) ON; Realistic Culture Spread ON; Larger Cities ON; No Tech Trading + No Tech Brokering ON; Barbarian Civs ON; More Resources, More Rivers ON. No Upscaled Research Costs, no Upscaled Building Costs, no Realistic Building Cost | InitCore `m_abOptions` |
| Sun on the map | **YES: 109 `TERRAIN_SUN` plots**, a disc x 7..17, y 51..61 (centre 12,56); 7 plots from the west map edge | CvPlot |
| ring d=1 (touching the disc, Chebyshev distance) | 48 plots, all `TERRAIN_INNER_SOLAR_SYSTEM`, 2 hold `FEATURE_ASTEROIDS` (belt) | CvPlot |
| ring d=2 | 56 plots: 53 inner system, 2 cislunar space, **1 `TERRAIN_ROCKY` with `FEATURE_VOLCANO_ACTIVE` at (6,51)** (an Earth terrain next to the Sun - not made by the map script; cause UNVERIFIED, probably a volcano event; harmless but odd), 3 asteroids | CvPlot |
| ring d=3 | 64 plots: 55 inner, 8 cislunar, 1 outer system, 2 asteroids | CvPlot |
| owners near the Sun | **nobody**: all 168 plots at d 1-3 unowned, no improvement, no bonus. No space plot anywhere is owned (1,259 owned plots, all on Earth) | CvPlot `m_eOwner` |
| Mercury | 29 `TERRAIN_MERCURY` plots, x 5-11, y 89-95, centre about (8,92), unowned; one holds natural wonder `FEATURE_PLATY_HZ_NW_CALORIS` | CvPlot |

Pictures from the save copy (my own drawing, north up): `R16\research\census_sun_giant_save.png` (x 0-34, y 40-100:
the Sun, rings d1 red / d2 purple, asteroids, Mercury at the top left, cislunar space and Earth's ocean rim at the
right) and `R16\research\census_whole_map_save.png` (whole map, owned plots tinted).

What it shows: on the player's map the Sun sits in a narrow band - the asteroid belt (dots) on its west side
(1 plot away), cislunar space on its east side (2 plots away), Earth's ocean rim about 13 plots east. Mercury is
a separate disc 28 steps north of the Sun disc.

So for round 16: the player is ~150 columns and probably thousands of Snail turns from the swarm; everything
must work when it arrives in this game (Giant, Large Earth, Snail, Mastery). The ring is 48 + 56 = **104 plots at
d<=2** on their map, all free. The swarm victory cannot end their game (Mastery); its reward must be felt in play.

## C1. The live swarm road

Loader: `HZ\survey\c2c_model.py` (lxml, comments dropped, module load order, sparse merges), my script
`_work_census\census_r16.py` (all 18 info classes; name search over Type + English name: 237 hits in
`_work_census\out\hits.tsv`; every reference to the core Types in `out\refs.tsv`; full tag dumps in
`out\detail.txt` / `detail_short.txt`). Costs: buildings `iCost` x 6 = hammers at Snail (C2 has the formula);
techs `iCost` x 5 x era 600 % x speed. "P2K" = `Assets\Modules\Pepper2000\P2K_CIV4BuildingInfos.xml` (or the
P2K file of that class); "DS" etc. = `Assets\Modules\Horizons\Horizons_<code>_CIV4...xml`. Map category = the
CITY PLOT's terrain must carry it (`CvCity.cpp` 18396 `isMapCategory(*plot(), kBuilding)`); `PrereqOrTerrain` =
in the city's vicinity (memory `space-production-gap.md`, high confidence).

### C1a. The core: victory, its buildings, the techs (all LIVE)

| Type | file | tech (col) | iCost (Snail hammers) | needs | gives | where |
|---|---|---|---|---|---|---|
| `VICTORY_DYSON_SWARM` | `XML\GameInfo\CIV4VictoryInfo.xml` (marker endgame-redesign) | - | - | building threshold: 1 Coordinator | the win (under Mastery: recorded only) | - |
| `BUILDING_DYSON_SWARM_COORDINATOR` | P2K | `TECH_KARDASHEV_ASCENSION` (188) | 160,000 (960,000) | city pop >= 100; IN CITY Solar Dyson Sphere; EMPIRE 1 Matrioshka Brain + 5 Deep Space McKendree Cylinders; `VictoryPrereq` | `VictoryThresholds` DYSON_SWARM 1; nothing else (iAsset/iPower 100). World Wonder, hurry x100 (`iHurryCostModifier` 10000), conquest 0 | SOLAR_SYSTEM city |
| `BUILDING_SOLAR_DYSON_SPHERE` | P2K | `TECH_ASTROENGINEERING` (184) | 42,829 (256,974) | IN CITY Deep Space Bishop Ring; EMPIRE 3 McKendree | +1,000 gold, +25,000 research (flat building commerce); FreeBuilding Effect (+100 hammers in EVERY city); with Kardashev a `TechCommerceChanges/CommercePercents` 1200 in the first (gold) slot; +100 % production with Antimatter | SOLAR_SYSTEM; World Wonder |
| `BUILDING_EFFECT_SOLAR_DYSON_SPHERE` | P2K | 184 | - (free) | given by the Sphere | +100 hammers per city | all space + Earth |
| `BUILDING_SOLAR_MATRIOSHKA_BRAIN` | P2K | `TECH_STELLAR_COMPUTING` (185) | 47,590 (285,540) | IN CITY McKendree; EMPIRE 1 Solar Dyson Sphere | +50,000 research, +100 culture, 1 free tech, +50 education/turn; +100 % with Computronium | SOLAR_SYSTEM; World Wonder |
| `BUILDING_SWARM_COLLECTOR` | P2K | 184 | 15,000 (90,000) | one of 9 solar-array buildings in city | +2,000 research; bPower | every space category |
| `BUILDING_SWARM_RELAY` | P2K | 185 | 25,000 (150,000) | Collector in city | +3,000 research, +50 % research | every space category |
| `BUILDING_DEEP_SPACE_MCKENDREE_CYLINDER` | P2K | `TECH_PLANET_ENGINEERING` (183) | 9,636 (57,816) | Bishop Ring in city; BONUS_ADVANCED_REPLICATORS | +10 F, +300 P, +20 C | SOLAR_SYSTEM (needed x3 for the Sphere, x5 for the Coordinator) |
| `BUILDING_DEEP_SPACE_BISHOP_RING` | P2K | `TECH_COLONY_ARCOLOGY` (175) | 4,123 (24,738) | O'Neill Cylinder in city; 3 bonuses (ConstructCondition) | +10 F +250 P +10 C, workable radius 3 | SOLAR_SYSTEM |
| `TECH_KARDASHEV_ASCENSION` | `XML\Technologies\CIV4TechInfos.xml` | 188 (alone in its column) | **6,000,000** = 180 M beakers Normal, **1,080 M Snail** | AND Star Lifting, Stellar Computing, Astroengineering, `TECH_HZ_EXISTENTIAL_SECURITY` (180); OR Stellar Engine (186); bTrade 0 | gates 8 buildings (incl. the Coordinator, Ascension Gate), 3 units, 1 civic, 75 Tech*Changes lines | - |
| `TECH_STELLAR_ENGINE` | core techs | 186 | 186,934 (5.61 M / 33.65 M) | - | the OR prerequisite of the capstone | - |
| `TECH_STELLAR_COMPUTING` | core techs | 185 | 179,514 (5.39 M / 32.31 M) | AND Jovian Terraforming, Pulsar Timescale; OR Astroengineering | Matrioshka, Relay, 19 buildings | - |
| `TECH_ASTROENGINEERING` | core techs | 184 | 172,549 (5.18 M / 31.06 M) | AND Star Lifting, Swarm Orchestration, Stellar Commons, Founder Populations; OR Planet Engineering | Sphere, Collector, Swarm Seeder, 10 buildings | - |
| `TECH_STAR_LIFTING` | core techs | 183 | 166,029 (4.98 M / 29.89 M) | AND Statites, Gossamer Structures, Interplanetary Power Beaming, Heliophysics; OR Adaptive Architecture | Sun Scoop build, Swarm Economics civic | - |
| `TECH_HZ_SWARM_ORCHESTRATION` | `Modules\Horizons\Horizons_TX_CIV4TechInfos.xml` | 177 | 134,744 (4.04 M / 24.25 M) | AND Statites; OR Launch Arcology | Swarm Rigger, Collector Kit Freighter, Inner Swarm, 4 DS buildings | - |
| `TECH_HZ_STATITES` | Horizons_TX | 176 | 130,429 | AND Beamed Propulsion; OR Launch Loops | statite buildings (below) | - |
| `TECH_HZ_INTERPLANETARY_POWER_BEAMING` | Horizons_TX | 176 | 130,429 | - | DS beam buildings | - |
| `TECH_HZ_GOSSAMER_STRUCTURES` | Horizons_TX | 169 | 86,834 | - | DS film / foundry, Pathfinder Flight | - |
| `TECH_HZ_MERCURY_DISASSEMBLY` | Horizons_TX | 171 | 93,709 | - | CM Mercury buildings, Mercury Quarry | - |

The July `<!-- endgame-redesign -->` edits (marker counts in the live files): P2K BuildingInfos 207, P2K
ImprovementInfos 60, P2K UnitInfos 7, P2K BonusInfos 4, P2K BuildInfos 1, VictoryInfo 1, plus core building files.
Almost all are re-homed `PrereqTech` lines (salvage of the interstellar content); the swarm items above are its
new content.

### C1b. Round 8's batch DS ("the road", `Horizons_DS_*`, all LIVE)

| Type | tech (col) | iCost | needs | gives |
|---|---|---|---|---|
| `BUILDING_HZ_FILM_DEPOSITION_MILL` | Gossamer (169) | 7,205 | CISLUNAR / SOLAR_SYSTEM city | +40 P; +25 % production of Collector, Relay, Bishop Ring, McKendree, Sphere, Matrioshka, Coordinator in this city |
| `BUILDING_HZ_GOSSAMER_RADIATOR_ARRAY` | 169 | 7,205 | same | +5 % P, +10 % research |
| `BUILDING_HZ_SWARM_FOUNDRY` (National Wonder) | 169 | 14,410 | Film Mill in city; capstones FLASK + MINE | +105 P; GLOBAL +25 % production of the 7 above + Power Grid, Orbit Directorate, Great Star Lift; GP engineer +4 |
| `BUILDING_HZ_SUNWARD_BEAM_STATION` | Interpl. Power Beaming (176) | 8,755 | Sun / Mercury / inner system in vicinity | +40 P, +40 gold, 1 Beamed Power; +5/+5 to each Far-Orbit Terminal |
| `BUILDING_HZ_FAR_ORBIT_BEAM_TERMINAL` | 176 | 8,755 | outer-system terrains in vicinity | +1 P per citizen, +10 % P |
| `BUILDING_HZ_HELIOCENTRIC_POWER_GRID` (World Wonder) | 176 | 52,530 | Beam Station in city | +1 P per citizen, +40 culture, 4 Beamed Power; +20/+20 to terminals, +20 to stations |
| `BUILDING_HZ_CONJUNCTION_ASSESSMENT_CENTER` | Swarm Orch. (177) | 9,105 | - | +50 research, -10 % maintenance |
| `BUILDING_HZ_COLLECTOR_TENDING_YARD` | 177 | 9,105 | - | +50 P, 2 engineers, heals spacecraft |
| `BUILDING_HZ_SWARM_ORBIT_DIRECTORATE` (World Wonder) | 177 | 54,630 | Conjunction Center in city | +200 research, +40 culture; GLOBAL +250 research on every Collector and Relay, +25 on every Conjunction Center |
| `BUILDING_HZ_LIFTED_HYDROGEN_DEPOT` | Stellar Husbandry (185) | 12,155 | - | +1.5 P per citizen, +60 gold, +10 % P with Solar Plasma |
| `BUILDING_HZ_HELIOSEISMOLOGY_STATION` | 185 | 12,155 | - | +120 research, +10 % research |
| `BUILDING_HZ_GREAT_STAR_LIFT` (World Wonder) | 185 | 72,930 | Hydrogen Depot in city; TERRAIN_SUN in vicinity | +3 P per citizen, +60 culture, +2 happy empire, 4 Solar Plasma |
| `BUILDING_HZ_KEPT_SUN` | - | -1 (event) | Epilogue choice 1 | +3 happy empire, +200 culture, +10 % P everywhere, +10 % gold / research / culture everywhere |
| `PROJECT_HZ_DS_PATHFINDER_FLIGHT` (team) | 169 | 57,640 | - | +10 % research |
| `PROJECT_HZ_DS_INNER_SWARM` (team) | 177 | 72,840 | Pathfinder | -10 % maintenance, +10 % gold and research |
| `PROJECT_HZ_DS_LONG_SUN` (team) | 185 | 97,240 | Inner Swarm | +2 happy, +1 world happy |
| `UNIT_HZ_SWARM_RIGGER` | 177 | 7,500 | docking bay (cislunar or deep space) | WORKER: `bCanMoveImpassable`, `bCanMoveAllTerrain`, work rate 1,000; builds Space Solar Array, Solar Concentrator, Mercury Solar Array, **Sun Scoop**, **Statite Mirror Swarm** |
| `UNIT_HZ_COLLECTOR_KIT_FREIGHTER` | 177 + Astroengineering | 16,000 (+15 % per copy) | docking bay etc. | can construct `BUILDING_SWARM_COLLECTOR` in a city (`Buildings` list); may enter rivals' land |
| 6 triggers / 18 events | - | - | Foundry, First Film, Power Grid, Orbit Directorate, Star Lift, **Epilogue** (`EVENTTRIGGER_HZ_DS_EPILOGUE`: Coordinator built, `PythonCanDo=hzSwarmEpilogue`) | stories; Epilogue 1 = Kept Sun + golden age |

Batch EV adds four stories on the core buildings (`EVENTTRIGGER_HZ_SOLAR_DYSON_SPHERE`, `_MATRIOSHKA_BRAIN`,
`_FIRST_SWARM_COLLECTOR`, `_DYSON_SWARM_COORDINATOR`, `Horizons_EV_*`). Civic `CIVIC_HZ_HARVEST_OF_THE_SUN`
(VP, Megastructure Engineering 162): +20 % production of Collector, Relay, McKendree, Sphere, Matrioshka,
Coordinator.

### C1c. Things ON THE MAP near the Sun today (improvements; all LIVE unless marked)

| Type | file | valid on | yields F/P/C (+ tech bumps) | build, tech (col) | built by | notes |
|---|---|---|---|---|---|---|
| `IMPROVEMENT_HZ_MIRROR_SWARM` "Statite Mirror Swarm" | Horizons_OT (+ zDepend GX patch) | `TERRAIN_INNER_SOLAR_SYSTEM` | 0/11/4; +2/2 Solar Ordnance, +2/1 Planetary Megastructures, +4/1 Molecular Assembly, +3/2 Star Lifting, +1/0 Astroengineering, +6/4 Stellar Engine, +5/6 Kardashev = 0/34/20 at the end | `BUILD_HZ_MIRROR_SWARM` Photonic Satellites (166), iTime 3000 | Solar Sail Worker (131), Orbital Assembly Swarm (169), Swarm Rigger (177) | **already a "collector field"**: `bOutsideBorders` 1, `bSecondaryLayer` 1 (round 10 layer), land-use mark `LANDUSE_SPACE_COLLECTOR` and REFUSES that mark (one collector per plot) |
| `IMPROVEMENT_SOLAR_CONCENTRATOR` | P2K (+ GX patch) | inner, outer, trans-Neptunian space | 0/10/5 (+ up to 0/10/7) | Solar Ordnance (170) | Cosmic Worker, Swarm Rigger, Orbital Assembly Swarm | outside borders, secondary layer, mark SPACE_COLLECTOR (does not refuse) |
| `IMPROVEMENT_SUN_SCOOP` | P2K | **`TERRAIN_SUN` itself** | 0/25/1; +20/10 Stellar Engine, +30/20 Kardashev | Star Lifting (183), iTime 2500 | Swarm Rigger, Orbital Assembly Swarm, Cosmic Worker - all `bCanMoveImpassable` | `iUniqueRange` 2; whether a unit can stand on the impassable Sun and finish it: UNVERIFIED here (r16-eng E2) |
| `IMPROVEMENT_DYSON_SPHERE` + `BUILD_DYSON_SPHERE` | P2K | 8 star / galaxy terrains (MILKY_WAY, GALACTIC_CORE, ORION_ARM, STAR_CLUSTER, NEBULA, RED_GIANT, SUN_LIKE_STAR, RED_DWARF) | 5/10/0 (+3 C Stellar Computing, +3 C Stellar Engine) | Astroengineering (184), iTime 4000, iCost 400 | `UNIT_COSMIC_WORKER` (live, Phasing 186) and `UNIT_INTERSTELLAR_WORKER` (DEAD: `TECH_INTERSTELLAR_TRADE` disabled) | **DEAD ON SOL**: none of the 8 terrains exists on the Sol map |
| others on inner space | P2K / Horizons GO, OT | inner system | Place Asteroid, Solar Trading Post, Satellite Station, Arcology Moon, Solar System Base, Propellant Depot, Laser Relay, Habitat Outpost / Cluster / Flotilla | 139-183 | Orbital Assembly Swarm builds all | (full list `out\terrain.txt`) |

### C1d. Other live items on the subject (names the designer must know; details in `out\hits.tsv`)

| group | Types (file code, tech col) |
|---|---|
| Sun in the vicinity (10 buildings need TERRAIN_SUN near the city - so cities are expected beside the ring) | `BUILDING_DEEP_SPACE_SUN_SCOOP`, `..._SUN_SCOOP_POWER_PLANT` (P2K 183), `BUILDING_SOLAR_CORE_PROBE` (P2K WW 185), `BUILDING_HZ_CORONAL_PLASMA_SIPHON` (RS 183), `BUILDING_HZ_CAPLAN_THRUSTER`, `BUILDING_HZ_SHKADOV_THRUSTER` (BQ 186), `BUILDING_HZ_STATITE_POWER_CONSTELLATION` (TD 176), `BUILDING_HZ_SUNWARD_BEAM_STATION`, `BUILDING_HZ_GREAT_STAR_LIFT` (DS), `BUILDING_HZ_SWARM_FEEDSTOCK_YARD` (CM 171) |
| statites | `TECH_HZ_STATITES`; `BUILDING_HZ_POLAR_STATITE` (BQ WW, cislunar), `_STATITE_DAYLIGHT_ARRAY`, `_STATITE_POWER_CONSTELLATION` (TD), `_LIGHT_SAIL_LOFT` (BG), `_POWER_BEAMING_EXCHANGE`, `_HQ_SUNWARD_POWER` + `CORPORATION_HZ_SUNWARD_POWER` (FC); `IMPROVEMENT_HZ_MIRROR_SWARM` |
| sunshades / solettas / mirrors | `TECH_HZ_PLANETARY_SUNSHADES` (177), `TECH_HZ_SOLAR_GEOENGINEERING` (154), `BUILDING_HZ_L1_SUNSHADE` (BX WW, cislunar), `_VENUS_SUNSHADE` (TD), `_SUNLIGHT_BUREAU` (TD), `_SUNSHADE_CRYOGENICS_LAB` (BL), `_WINTER_SOLETTA` (IG WW), `_SUNWARD_LOUVRE_ARRAY` (BZ), `BUILDING_MERCURY_SUNSHADE` (P2K), `BUILDING_MARTIAN_ORBITAL_MIRROR_ARRAY` (P2K, re-homed on `TECH_HZ_ORBITAL_REFLECTORS` 170) |
| laser / light sails, beaming | `TECH_HZ_BEAMED_PROPULSION` (167), `BONUS_HZ_LIGHTSAIL_FILM`, `BUILDING_HZ_LIGHTSAIL_FILM_WORKS`, `_LIGHTSAIL_COURIER_PORT` (RS), `_LIGHTSAIL_REGATTA_CLUB` (BE), `_GREAT_LIGHTSAIL_REGATTA` (OW WW), `_HELIOGYRO_FLEET` (BY WW), `_PHOTON_ROCKET` (PH WW), `BUILDING_FB9_POWER_BEAMING_RELAY`, `BUILDING_SOLAR_POWER_SATELLITE` (core 137), `UNIT_SOLARSAIL_WORKER` (P2K 131) |
| Mercury | `TECH_HZ_MERCURY_DISASSEMBLY` (171); `BUILDING_HZ_MERCURIAN_MASS_DRIVER`, `_SWARM_FEEDSTOCK_YARD` (CM), `_MERCURY_QUARRY` (BY WW 70,155); P2K `BUILDING_MERCURY_COLONY` / `_CITY` / `_ANTIMATTER_FACTORY` / `_COMETARY_BOMBARDMENT` / `_SUNSHADE`, `BUILDING_TERRAFORMED_MERCURY`; FB4 `MERCURY_PHOTOVOLTAIC_BARRENS` / `_THERMOELECTRIC_TERRACES` / `_ASSEMBLER_FIELDS`; improvements `IMPROVEMENT_MERCURY_SOLAR_ARRAY` (P2K 160, 0/8/0), `IMPROVEMENT_MERCURY_COLONY` (P2K 167), `IMPROVEMENT_HZ_REPLICATOR_MINE` (WI 181, 0/20/0); `MISSION_EXPLORE_MERCURY`, `UNIT_MERCURY_REWARD` |
| other "swarm" names (NOT Dyson: robots, nanites) | `BUILDING_HZ_KILOBOT_SWARM`, `_SWARM_ROBOTICS_LABORATORY` (RR), `_PUNCTURE_REPAIR_SWARM`, `_SENTINEL_MOTE_SWARM`, `_MORPHING_RESCUE_SWARM` (BM), `_CONSTRUCTION_SWARM_YARD` (RR), FB6/FB7/FB9/FB12 swarms, `UNIT_HZ_ORBITAL_ASSEMBLY_SWARM` (RR 169), `UNIT_HZ_SWARM_BUILDERS`, `_ASSAULT_DRONE_SWARM`, `_SWARM_GUARDIAN`, `_SWARM_COMMAND_FIGHTER`, `UNIT_NANITE_SWARM`, `CIVIC_AUTONOMOUS_SWARMS` (179), `BUILDING_HZ_SPIRIT_SWARM` (AA marker) |
| OH swarm-city buildings (round 3) | `BUILDING_HZ_SWARM_ACADEMY` (185), `_SWARM_BOURSE` (177), `_SWARM_FABRICATION_COMMONS` (180), `_SUNWARD_HABITAT_SHELL` (184, needs a Swarm Collector), `_SUNWARD_PROMENADE` (159); `UNIT_HZ_SWARM_SEEDER` (OU, Astroengineering, 28,000: founds an orbital city of 100 pop on cislunar / inner / outer / TNO space) |
| swarm civic | `CIVIC_PANDIMENSIONAL` "Swarm Economics" (core, Star Lifting 183, economy: +3/5/5 % yields, +2 trade routes, upkeep extreme, `iAIWeight` 0) |
| the "Dyson tree" (biology, not a collector) | `BUILDING_HZ_DYSON_TREE_GROVE` (OW WW, Adaptive Radiation 181, 36,755; TNO / KBO vicinity + deep-space colony core; +2.5 F per citizen, +40 culture) |
| UNIT_ENERGY_ENTITY "Energy Swarm" | P2K worker on Kardashev (188) |
| DEAD on Sol (map category: their categories exist only on non-Sol terrains or on TERRAIN_SUN, where no city stands) | `BUILDING_INTERSTELLAR_DYSON_SPHERE`, `_DYSON_SHUTTER`, `_DYSON_SPHERE_INDUSTRIAL_QUARTER`, `_DYSON_SPHERE_PORTAL`, `_DYSON_SWARM`, `_MATRIOSHKA_BRAIN`, `_REINFORCED_DYSON_SPHERE`, `_SHKADOV_THRUSTER` (PLASMA / MILKY_WAY), `BUILDING_TRANSTELLAR_DYSON_SPHERE` (INTERSTELLAR) |
| DEAD (disabled tech) | `BUILDING_GALACTIC_CORE_DYSON_SPHERE`, `BUILDING_INTERGALACTIC_CORE_DYSON_SPHERE`, `_INTERGALACTIC_DYSON_SPHERES`, `_INTERGALACTIC_SHKADOV_THRUSTER`, `_INTERSTELLAR_DYSON_SPHERE_HEAT_RECOVERY`, `_TRANSTELLAR_HELIOFORMED_GAS_GIANT`; `UNIT_INTERSTELLAR_WORKER`, `UNIT_BACTERIA_SWARM`, `UNIT_LIFE_SWARM` |

So for round 16: (1) a visible collector field ALREADY exists in the live game - `IMPROVEMENT_HZ_MIRROR_SWARM`
on inner-system plots, secondary layer, one per plot by land-use mark, built by three live work units; and
`IMPROVEMENT_SUN_SCOOP` is valid on the Sun's own plots. The design can build on these (or must say why its own
field replaces them). (2) The swarm's research today is small next to a late empire: Sphere 25,000 + Matrioshka
50,000 + 5,250 per collector-and-relay city (with the Directorate), against the 3.25 M a turn the player's
previous empire made (C2). (3) The Coordinator is gated by the capstone tech, so the capstone's cost IS the pace
of the victory. (4) Ten live buildings want the Sun in a city's vicinity: cities near the ring are a designed
case, and rule 11 (no city plot and none of its eight neighbours changed) will bite there.

## C2. Pace

### C2a. The formulas (read in the installed engine's source, `HorizonsStore\engine\c2cbuild18\Sources`)

- Tech: `CvTeam::getResearchCost` (CvTeam.cpp 2596-2673): `iCost x TECH_COST_MODIFIER (500, GlobalDefines.xml
  line 970) / 100 x speed iSpeedPercent / 100 x era iResearchPercent / 100 x members (100 %)`; a human gets no
  handicap term; `GAMEOPTION_TECH_UPSCALED_COSTS` is off in the player's game. Galactic ("Stellar") era = 600 %.
  So a column-184..188 tech costs **iCost x 30 at Normal, iCost x 180 at Snail, iCost x 300 at Eternity**; the
  result is clamped to MAX_INT (2,147,483,647), so iCost must stay under 7.15 M for Eternity.
- Building: `CvPlayer::getProductionNeeded(BuildingTypes)` (CvPlayer.cpp 7182-7262): `iCost x
  getHammerCostPercent (= iSpeedPercent unless Upscaled Building Costs; Snail 600) x era iConstructPercent (100 in
  every era) x BUILDING_PRODUCTION_PERCENT (100)`; the cost-size / count / materials / complexity modifiers act only
  with `GAMEOPTION_REALISTIC_BUILDING_COST` (off in the player's game). So **hammers = iCost x 6 at Snail**.
- Hurry: every swarm-road building has `iHurryCostModifier` 10000 (gold hurry costs x100) - in practice hammers only.

### C2b. The road in beakers and hammers

| step | Type | Normal | Snail (player) |
|---|---|---|---|
| tech col 183 | Star Lifting (166,029) | 4,980,870 | 29,885,220 |
| tech col 184 | Astroengineering (172,549) | 5,176,470 | 31,058,820 |
| tech col 185 | Stellar Computing (179,514) | 5,385,420 | 32,312,520 |
| tech col 186 | Stellar Engine (186,934) | 5,608,020 | 33,648,120 |
| **tech col 188** | **Kardashev Ascension (6,000,000)** | **180,000,000** | **1,080,000,000** |
| after Astroengineering, the techs the Coordinator needs (Stellar Computing + Stellar Engine + Kardashev; Existential Security col 180 assumed known) | | 190,993,440 | 1,145,960,640 |
| all 84 live techs of columns 176-186 | | 383,380,860 | 2,300,285,160 |
| building | Deep Space Bishop Ring | 4,123 | 24,738 |
| building | 5 x Deep Space McKendree Cylinder | 48,180 | 289,080 |
| building | Solar Dyson Sphere | 42,829 | 256,974 |
| building | Solar Matrioshka Brain | 47,590 | 285,540 |
| **building** | **Dyson Swarm Coordinator (one city, pop >= 100)** | **160,000** | **960,000** |
| building | each Swarm Collector / Relay | 15,000 / 25,000 | 90,000 / 150,000 |

The capstone alone is 32 times a column-186 tech (6,000,000 / 186,934) and 2.8 times ALL 16 techs of columns
184-186 together (508 M Snail beakers).

### C2c. What a strong late empire makes (sources, best first)

| figure | value | source | caveat |
|---|---|---|---|
| the player's previous empire, research | **3.25 M beakers / turn** (and +639,000 gold) | memory `orbitals-round.md`: copy of their save, turn 3310, Snail, Large map, 161 cities, 11,117 pop, "already past Lunar Bases" (Lunar Bases = column 138 today) | old game, older tree; measured ~50 columns before the swarm; research grows after that (by how much: UNVERIFIED) |
| one megacity, fully built, 340 citizens | research 88,206; production 10,388 | memory `firmament-round.md` (round 9 megacity test, after) | one city, bench |
| new cislunar city at its food ceiling with the capstone tech | 444 citizens; production 5,465, research 3,952 | memory `orbitals-round.md` (run `r3eras`) | only core + habitat buildings |
| modelled end-Stellar space city, hammers | 16,000 - 50,000 | memory `space-production-gap.md` | OVERSTATED: flat building yields are not multiplied by % modifiers |
| the July design's "full swarm" | about 300,000 research / turn | memory `sol-endgame-redesign.md` | a design aim, never measured; today's swarm adds 25,000 + 50,000 + 5,250 per collector-and-relay city (with the Directorate) before city modifiers (building commerce IS multiplied) |
| round 15's assumption | ~1.25 Normal turns per tech near the end | `r15\CONTENT_PLAN_R15.md` line 59 | UNVERIFIED there too; at column 185 it implies 5.39 M / 1.25 = **4.3 M beakers / turn** - the same order as the measured 3.25 M |

So I take **3-5 M beakers / turn** as "a strong late empire" at the swarm columns (UNVERIFIED for columns
176-188; a bench or the player's own game will settle it), and **5,000-10,000 hammers / turn** for one
strong space city (the two measured figures).

### C2d. Turns, today's costs

| stretch | at 3.25 M bpt | at 5 M bpt | at 10 M bpt |
|---|---|---|---|
| Kardashev alone, Snail | **332** | 216 | 108 |
| Kardashev alone, Normal | 55 | 36 | 18 |
| Astroengineering -> all techs the Coordinator needs, Snail | 353 | 229 | 115 |
| same, Normal | 59 | 38 | 19 |

| building | at 5,000 h | at 10,000 h |
|---|---|---|
| Coordinator, Snail (960,000) | 192 | **96** |
| Coordinator, Normal (160,000) | 32 | 16 |
| Solar Dyson Sphere, Snail (256,974) | 51 | 26 |
| Matrioshka Brain, Snail (285,540) | 57 | 29 |

(The DS / civic production bonuses - Film Mill +25, Foundry +25, Harvest of the Sun +20 points - ADD to the city's
own production modifier sum, so in a late city with several hundred percent of modifiers they shorten these by
only a few percent.)

The Coordinator needs the capstone FIRST, so today's road from Astroengineering to the victory is sequential:
~353 + ~96 = **~450 Snail turns (~75 Normal)** at 3.25 M beakers and 10,000 hammers - most of it the capstone.
The Snail calendar is no limit (year 2300 AD falls on turn 9,784 of 12,000; `pace.py`), but the player's last
game was at column ~138 by turn 3,310, i.e. tech runs far ahead of the calendar; how many turns a late game is
"still played" is a player matter (UNVERIFIED; the coordinator may know).

Correction to an old note: memory `orbitals-round.md` says "the 180-million-beaker capstone is about 55 turns of
their research"; 180 M is the NORMAL cost - in their Snail game it was 1,080 M, about 332 turns.

### C2e. Recommendation for the capstone (decision 2.7)

**`TECH_KARDASHEV_ASCENSION` iCost 560,000** (= 3 x the column-186 cost 186,934, rounded):
Normal 16.8 M, Snail 100.98 M, Eternity 168 M (far under MAX_INT).

| | 3.25 M bpt | 5 M bpt | 10 M bpt |
|---|---|---|---|
| capstone, Snail turns | 31 | 20 | 10 |
| capstone, Normal turns | 5.2 | 3.4 | 1.7 |
| Astroengineering -> Coordinator researchable, Snail | 51 | 33 | 17 |
| + Coordinator built (10,000 h, today's 960,000) | 147 | 129 | 113 |

Why 3x: it keeps the capstone a visible last wall (three techs' worth, the largest single cost in the tree) while
the remaining time goes to what Part IV wants the player to watch - fields going up and the Coordinator built -
instead of a 300-turn research wait. Alternatives with their arithmetic: 2x = iCost 374,000 (Snail 67 M, 21 / 13 /
7 turns); 5x = iCost 935,000 (Snail 168 M, 52 / 34 / 17 turns; the "750 k - 1 M" told to the player in November is
this band). The second lever is the Coordinator itself (160,000 = 96 Snail turns at 10,000 hammers): if the
round's fields become the real gate, ~60,000-80,000 would bring it to the Sphere / Matrioshka scale (36-48 Snail
turns at 10,000 h). Both numbers are the designer's / coordinator's call; the capstone must be changed from round
16's own files (rule 10: `CIV4TechInfos.xml` is core - the round-15 tech-unit route or a merge entry; r16-eng).

## C3. The Sun and Mercury on the map

Method: `_work_census\sol_geo.py` execs the geometry part of `PrivateMaps\C2C_Sol.py` (v4, lines "layout" ..
`SolGeometry.corner`, verbatim) for every size of `getGridSize` (lines 88-97: 22 / 25 / 28 / 31 / 35 / 38 / 41 / 44
cells of 4 plots) and each "Earth size" option (`EARTH_OPTIONS` line 128: Standard 1.0 / 1.0; **Large Earth: Sun and
Moon radius x 0.85**; Small Earth: Earth radius x 0.92). Ring = plots at Chebyshev distance 1 / 2 / 3 from the
nearest Sun plot (diagonals count 1). Distances "to X" = steps from the Sun disc to the nearest plot of X.
**Check against the real map: the player's Giant / Large Earth game has exactly the emulated figures** (Sun 109,
ring 48 / 56 / 64, Mercury 29 plots 28 steps away, 2 cislunar plots in ring 2) - so the emulation is exact for the
geometry. (Which belt / NEA plots carry `FEATURE_ASTEROIDS` is random: 16 % of the belt, 5 % of the NEA band.)

Placement facts (`SolGeometry.__init__` 239-255): the Sun sits at bearing 200 deg, in the middle of the band left
between cislunar space (+1.75 plots) and the asteroid belt; on every size that band is so narrow that the disc
touches the belt (1 step) and comes 2-4 steps from cislunar space. Mercury (bearing 172 deg) and Venus (250 deg) are
separate discs 15-40 steps away; the west map edge is 4-9 steps from the disc.

### C3a. Option 0 "Standard Earth" (the default; a NEW game would most likely use it)

| size | grid | Sun plots | radius | ring d1 | d2 | d3 | d1 kinds | d2 kinds | to edge | Mercury | Venus | cislunar | belt | Mercury plots | belt plots | belt asteroids | NEA asteroids | asteroid rocks |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Duel | 88 | 45 | 3.75 | 32 | 40 | 48 | inner 24, belt 4, NEA 4 | inner 21, belt 9, NEA 9, outer 1 | 4 | 15 | 19 | 3 | 1 | 9 | 462 | 73 | 27 | 6 |
| Tiny | 100 | 61 | 4.26 | 40 | 48 | 56 | inner 29, NEA 6, belt 5 | inner 23, belt 13, NEA 12 | 4 | 17 | 22 | 3 | 1 | 9 | 624 | 99 | 31 | 9 |
| Small | 112 | 69 | 4.78 | 40 | 48 | 56 | inner 32, NEA 6, belt 2 | inner 26, NEA 11, belt 10, cis 1 | 5 | 17 | 25 | 2 | 1 | 13 | 815 | 130 | 34 | 12 |
| Standard | 124 | 89 | 5.29 | 48 | 56 | 64 | inner 34, NEA 10, belt 4 | inner 29, belt 13, NEA 13, cis 1 | 5 | 19 | 28 | 2 | 1 | 21 | 997 | 159 | 39 | 14 |
| Large | 140 | 109 | 5.97 | 48 | 56 | 64 | inner 35, belt 7, NEA 6 | inner 31, belt 13, NEA 12 | 6 | 23 | 31 | 3 | 1 | 21 | 1,272 | 203 | 42 | 19 |
| Huge | 152 | 137 | 6.48 | 56 | 64 | 72 | inner 38, belt 9, NEA 9 | inner 33, belt 16, NEA 14, cis 1 | 6 | 25 | 33 | 2 | 1 | 25 | 1,500 | 240 | 46 | 22 |
| **Giant** | 164 | **145** | 7.00 | **56** | **64** | 72 | inner 43, NEA 9, belt 4 | inner 36, belt 13, NEA 13, cis 2 | 7 | 26 | 37 | 2 | 1 | 29 | 1,760 | 281 | 50 | 26 |
| Gigantic | 176 | 177 | 7.51 | 64 | 72 | 80 | inner 46, NEA 12, belt 6 | inner 41, belt 14, NEA 13, cis 4 | 7 | 27 | 39 | 2 | 1 | 37 | 1,992 | 318 | 54 | 29 |

### C3b. Option 1 "Large Earth" (**the player's game**)

| size | grid | Sun plots | radius | ring d1 | d2 | d3 | d1 kinds | d2 kinds | to edge | Mercury | Venus | cislunar |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Duel | 88 | 37 | 3.19 | 32 | 40 | 48 | inner 21, NEA 9, belt 2 | inner 18, belt 10, NEA 10, cis 2 | 4 | 15 | 20 | 2 |
| Tiny | 100 | 45 | 3.62 | 32 | 40 | 48 | inner 23, NEA 8, belt 1 | inner 20, NEA 10, belt 8, cis 2 | 5 | 18 | 22 | 2 |
| Small | 112 | 49 | 4.06 | 40 | 48 | 56 | inner 28, belt 7, NEA 5 | inner 24, belt 13, NEA 11 | 4 | 18 | 26 | 3 |
| Standard | 124 | 69 | 4.50 | 40 | 48 | 56 | inner 27, belt 7, NEA 6 | inner 22, belt 14, NEA 12 | 5 | 21 | 28 | 3 |
| Large | 140 | 81 | 5.08 | 48 | 56 | 64 | inner 30, belt 9, NEA 9 | inner 30, belt 14, NEA 12 | 5 | 23 | 32 | 3 |
| Huge | 152 | 97 | 5.51 | 48 | 56 | 64 | inner 33, NEA 8, belt 7 | inner 27, belt 15, NEA 13, cis 1 | 6 | 26 | 35 | 2 |
| **Giant (player)** | 164 | **109** | 5.95 | **48** | **56** | 64 | inner 33, NEA 8, belt 7 | inner 30, belt 13, NEA 11, cis 2 | 7 | 28 | 37 | 2 |
| Gigantic | 176 | 129 | 6.38 | 56 | 64 | 72 | inner 38, NEA 11, belt 7 | inner 32, belt 15, NEA 13, cis 4 | 7 | 30 | 40 | 2 |

Option 2 "Small Earth" (Giant): Sun 145, ring 56 / 64 / 72, all inner system at d1, edge 9, Mercury 25, cislunar
4, belt 2 (all sizes in `_work_census\sol_sizes_opt2.json`).

"inner", "NEA", "belt" are all `TERRAIN_INNER_SOLAR_SYSTEM` (they differ only in which features the script
scatters); "cis" = `TERRAIN_CISLUNAR_SPACE`, "outer" = `TERRAIN_OUTER_SOLAR_SYSTEM`. So **the ring is
`TERRAIN_INNER_SOLAR_SYSTEM` except 0-4 cislunar plots in ring 2 and, by chance, asteroid features on its belt / NEA
plots** (player's map: 2 asteroids in d1, 3 in d2, plus the odd rocky volcano plot of C4).

### C3c. Mercury and the asteroids (Giant)

| item | value |
|---|---|
| Mercury disc | radius max(0.0381 x 82, 1.2) = 3.12 plots -> **29 plots** on Giant (9 Duel/Tiny, 13 Small, 21 Std/Large, 25 Huge, 37 Gigantic); all `TERRAIN_MERCURY`; 25-30 steps from the Sun disc. Player's map: centre about (8,92), plots x 5-11, y 89-95, one with natural wonder `FEATURE_PLATY_HZ_NW_CALORIS`, unowned |
| rule 11 on Mercury | a city on Mercury takes its plot + 8 neighbours = 9 of 29 plots (31 %); a second city on the disc would leave very little; on Duel / Tiny one city covers all but 0-4 plots |
| asteroid belt plots | 1,760 (Giant), `FEATURE_ASTEROIDS` on 16 % = 281; NEA band 1,006-1,039 plots, asteroids 5 % = 50-51 |
| buildable rocks | `TERRAIN_ASTEROID_SURFACE`: max(6, 1.5 % of belt) = 26 on Giant (bFound 1) |

### C3d. What the terrains allow today (`_work_census\terrain_r16.py` -> `out\terrain.txt`)

| terrain (P2K TerrainInfos) | bFound | passable | yields F/P/C | map categories | live improvements valid there (tech col) | features | bonuses |
|---|---|---|---|---|---|---|---|
| `TERRAIN_SUN` | no | **bImpassable 1** (units with `bCanMoveImpassable` exist) | 0/0/2 | SOLAR_SYSTEM, **PLASMA** (only terrain with PLASMA) | **Sun Scoop** (183) | none valid | none |
| `TERRAIN_INNER_SOLAR_SYSTEM` | **yes** | yes, move 1 | 0/0/1 | SOLAR_SYSTEM | **Statite Mirror Swarm** (166), Solar Concentrator (170), Place Asteroid (139), Solar Trading Post (150), Satellite Station (175), Arcology Moon (183), Solar System Base (170), Propellant Depot (143), Laser Relay (151), Habitat Outpost / Cluster / Flotilla (155 / 164 / 175) | `FEATURE_ASTEROIDS` (-> Asteroid Mine 140, Paraterraformed Asteroid 175) | `BONUS_HZ_EXTINCT_COMET`, `_CARBONACEOUS_ASTEROID`, `_EARTH_TROJAN` |
| `TERRAIN_MERCURY` | yes | move 3 | 0/0/2 | SOLAR_SYSTEM, JOVIAN | Mercury Solar Array (160, 0/8/0), Mercury Colony (167, 2/0/7), Replicator Mine (181, 0/20/0) | Caloris (natural wonder) | none |
| `TERRAIN_ASTEROID_SURFACE` | yes | move 3 | 0/0/2 | SOLAR_SYSTEM, JOVIAN | Paraterraformed Asteroid (175) | none | `BONUS_METALLIC_ASTEROID`, `BONUS_ORGANIC_VOLATILES` |
| `TERRAIN_CISLUNAR_SPACE` | yes | move 1 | 0/0/1 | CISLUNAR | Space Solar Array (131), Cislunar Expansion Module, Cislunar Base, Listening Node, Place Asteroid, Propellant Depot, Laser Relay, Habitats | none | Lagrange Point, Minimoon, Graveyard Orbit |

So for round 16: **at Giant the player's ring holds 48 plots at d1 and 104 at d<=2 (default option: 56 / 120)**;
every ring plot can today take a city (bFound) and a Statite Mirror Swarm, and the Sun's own 109 plots can take a
Sun Scoop. A city founded in the ring removes its plot and 8 neighbours from any field plan (rule 11) - one city
at d1 costs up to 9 of 48 places. Mercury is small (29 plots) and far (28 steps) on the player's map: "working it
down" can only be a handful of plots, and a city there freezes a third of it.

## C5. Free names and codes

Method (`_work_census\codes.py` -> `out\codes_used.tsv`): a code counts as TAKEN if it shows up in any of these places:
- an installed `Horizons_XX_` / `zDepend_Horizons_XX_` file anywhere under `Assets`;
- a row in `content\r11..r15\BATCHES_R1*.tsv`;
- a folder in `HZ\staging` / `HZ\final`;
- a quoted two-letter string in `tools\hz_r*.py` / `integrate.py`;
- a code near the word "code" or "batch" in any `DECISIONS_R*.md`. This test is deliberately over-inclusive.

Result: **298 taken, 378 free**. NC is reserved (round 13 Act III, `hz_r13.py`).

| suggested code | status | fits |
|---|---|---|
| **SW** | free | Swarm fields (improvements, builds, units) |
| **SU** | free | Sun stories, screen |
| **ST** | free | Statite / beam items |
| **MF** | free | Mercury feedstock / mass |
| **DY** | free | Dyson victory, capstone patch |
| SS, SF, SC, SL, SP, ME, BW, DD, LL, MM | free | spares |
| DS (round 8 road), CM (Mercury), OT (Mirror Swarm), RS, TD, BQ, OH, OU, EV, SA, SB, SG, SR | TAKEN, near the subject | do not reuse |

### Names round 16 must not duplicate (Type, file code)

| word | already used by |
|---|---|
| "Sunward" | `CORPORATION_HZ_SUNWARD_POWER`, `BUILDING_HZ_HQ_SUNWARD_POWER` (FC), `BUILDING_HZ_SUNWARD_BEAM_STATION` (DS), `_SUNWARD_HABITAT_SHELL`, `_SUNWARD_PROMENADE` (OH), `_SUNWARD_LOUVRE_ARRAY` (BZ), `_SUNWARD_SANATORIUM`, `BUILDING_FB5_SUNWARD_RELAY_MAST`. The round name is fine; any new Type with SUNWARD needs a distinct second word |
| "Statite" | `TECH_HZ_STATITES` (176), `IMPROVEMENT_HZ_MIRROR_SWARM` ("Statite Mirror Swarm"), `BUILDING_HZ_POLAR_STATITE`, `_STATITE_DAYLIGHT_ARRAY`, `_STATITE_POWER_CONSTELLATION` |
| "Swarm" (Dyson sense) | `VICTORY_DYSON_SWARM`, `BUILDING_DYSON_SWARM_COORDINATOR`, `BUILDING_SWARM_COLLECTOR`, `_SWARM_RELAY`, `BUILDING_HZ_SWARM_FOUNDRY`, `_SWARM_ORBIT_DIRECTORATE`, `_SWARM_FEEDSTOCK_YARD`, `_SWARM_ACADEMY`, `_SWARM_BOURSE`, `_SWARM_FABRICATION_COMMONS`, `TECH_HZ_SWARM_ORCHESTRATION`, `UNIT_HZ_SWARM_RIGGER`, `_SWARM_SEEDER`, `PROJECT_HZ_DS_INNER_SWARM`, `BUILDING_INTERSTELLAR_DYSON_SWARM` (dead, but the Type exists), "Swarm Economics" (`CIVIC_PANDIMENSIONAL`) |
| "Collector" | `BUILDING_SWARM_COLLECTOR`, `BUILDING_HZ_COLLECTOR_TENDING_YARD`, `UNIT_HZ_COLLECTOR_KIT_FREIGHTER`, land-use mark `LANDUSE_SPACE_COLLECTOR` |
| "Mirror" / "Soletta" / "Sunshade" | `IMPROVEMENT_HZ_MIRROR_SWARM`, `BUILDING_MARTIAN_ORBITAL_MIRROR_ARRAY`, `TECH_HZ_ORBITAL_REFLECTORS`, `BUILDING_HZ_WINTER_SOLETTA`, `TECH_HZ_PLANETARY_SUNSHADES`, `BUILDING_HZ_L1_SUNSHADE`, `_VENUS_SUNSHADE`, `BUILDING_MERCURY_SUNSHADE` |
| "Light sail" / "Beam" | `TECH_HZ_BEAMED_PROPULSION`, `BONUS_HZ_LIGHTSAIL_FILM`, `BUILDING_HZ_LIGHT_SAIL_LOFT`, four `_LIGHTSAIL_*` buildings, `_GREAT_LIGHTSAIL_REGATTA`, `TECH_HZ_INTERPLANETARY_POWER_BEAMING`, `BUILDING_HZ_POWER_BEAMING_EXCHANGE`, `BUILDING_FB9_POWER_BEAMING_RELAY`, `_FAR_ORBIT_BEAM_TERMINAL`, the Beamed Power bonus |
| Mercury | `TECH_HZ_MERCURY_DISASSEMBLY`, `BUILDING_HZ_MERCURIAN_MASS_DRIVER`, `_MERCURY_QUARRY`, five P2K `BUILDING_MERCURY_*`, `BUILDING_TERRAFORMED_MERCURY`, three FB4 `MERCURY_*`, `IMPROVEMENT_MERCURY_SOLAR_ARRAY`, `_MERCURY_COLONY` |
| Sun scoop / star lifting | `TECH_STAR_LIFTING`, `IMPROVEMENT_SUN_SCOOP`, `BUILDING_DEEP_SPACE_SUN_SCOOP` (+ `_POWER_PLANT`), `BUILDING_HZ_GREAT_STAR_LIFT`, `_LIFTED_HYDROGEN_DEPOT`, `_CORONAL_PLASMA_SIPHON`, the Solar Plasma bonus |
| Kept Sun / Long Sun | `BUILDING_HZ_KEPT_SUN`, `PROJECT_HZ_DS_LONG_SUN` |

Words with no Type in `out\hits.tsv` that fit the subject: "Heliostat", "Perihelion", "Coronagraph", "Photogravitational". Swarm "Ring", "Shell", "Lattice", "Petal", "Tile", "Foil", "Cohort" and "Shepherd" are also free. These come from the subject search only, not a full name scan, so check any name before use.

## C6. Real anchors

Fetched 2026-12-07 with curl (Wikipedia REST summaries / raw wikitext, Crossref API); saved in my scratchpad only.

| anchor | status | fact usable in text / numbers | source |
|---|---|---|---|
| Dyson swarm | proposal (1960) | Dyson's own idea was a swarm of objects on independent orbits, not a solid shell; he linked it to disassembling planets for material | F. J. Dyson, "Search for Artificial Stellar Sources of Infra-Red Radiation", *Science* 1960; en.wikipedia.org/wiki/Dyson_sphere |
| Mercury as the quarry | proposal (2013) | a self-replicating mining / launch cycle takes Mercury apart into a collector swarm (the paper's timescale of decades: UNVERIFIED by me, read the paper) | S. Armstrong, A. Sandberg, "Eternity in six hours...", *Acta Astronautica* 89 (2013) 1-13, doi 10.1016/j.actaastro.2013.04.002 (Crossref) |
| Statite | proposal, patented | a solar-sail craft that "hovers" on light pressure where no orbit is possible; R. L. Forward (US patent 5,183,225, 1993) and C. McInnes | en.wikipedia.org/wiki/Statite |
| Solar sails flown | REAL, flown | IKAROS 2010, LightSail-2 2019, ACS3 2024 (deployed) | en.wikipedia.org/wiki/Solar_sail |
| Space mirrors / solettas | proposal (1923 on) | Oberth 1923; developed in the 1980s; raise or lower sunlight on a spot | en.wikipedia.org/wiki/Space_mirror |
| Power beaming (space solar power) | proposal, small demos | collect in space, beam to receivers | en.wikipedia.org/wiki/Space-based_solar_power; en.wikipedia.org/wiki/Laser_propulsion |
| Matrioshka brain | proposal (1997) | R. J. Bradbury (deceased 2011, may be named); nested shells of computers on a star's whole output | en.wikipedia.org/wiki/Matrioshka_brain |
| Stellar engine | proposal | star's output used for work or thrust; builders = Kardashev Type II | en.wikipedia.org/wiki/Stellar_engine |
| Kardashev scale | proposal (1964) | N. Kardashev (deceased 2019); energy harnessed as the measure | en.wikipedia.org/wiki/Kardashev_scale |
| the Sun's output | REAL | nominal solar luminosity 3.828 x 10^26 W (IAU 2015 B3). Earth intercepts L x R_E^2 / (4 d^2) = 3.828e26 x (6.371e6)^2 / (4 x (1.496e11)^2) = **1.74 x 10^17 W, about 1 / 2.2 billion of the Sun** | en.wikipedia.org/wiki/Solar_luminosity |
| Mercury | REAL | smallest planet, cratered; Caloris Planitia 1,550 km, a third of the diameter (Mercury's mass 3.3 x 10^23 kg: UNVERIFIED, from memory) | en.wikipedia.org/wiki/Mercury_(planet) |

All names above are real scientists (all deceased except McInnes, Armstrong, Sandberg - **living persons: cite
them in Pedia text only, never as item names**, truth rule).
