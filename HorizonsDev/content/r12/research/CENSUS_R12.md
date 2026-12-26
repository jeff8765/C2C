# Round 12 census: what is live today that "Worldwright" touches (CENSUS_R12)

Agent `r12-census`, 2026-12-01. Read only: nothing under `Assets` was changed, the game was not started. Companion
paper: `SAVE_FRONTIER_R12.md` (proposed cut-off **column 34**). Files beside this paper:

| file | rows | what |
|---|---|---|
| `tech_hydro.tsv` | 107 | water / earth-moving / engineering / climate technologies + every tech that unlocks an earthwork; column, era, disabled, what it unlocks |
| `earthworks_buildings.tsv` | 146 | the "no duplicates" list: every live canal, dam, dike, reclamation, aqueduct, irrigation, drainage, bridge, tunnel, harbour work, Earth-climate and terraforming building (hand-curated, 13 categories) |
| `improvements_r12.tsv` | 333 | every improvement: status, tech, column, yields, river-side / irrigated yields, tech yields, what it needs, flags, valid terrains / features, theme mark |
| `builds_r12.tsv` | 373 | every worker build: tech, column, target, terrain / feature change, features it removes (with the column of that removal) |
| `features_r12.tsv` | 147 | yields, health, flags (adds fresh water, needs river, coastal only ...), terrains, theme |
| `terrains_r12.tsv` | 102 | yields, flags (fresh-water terrain, found coast / fresh water), map category, theme |
| `routes_r12.tsv` | 24 | tech, movement, flags (bSeaTunnel) |
| `save_techs_r12.tsv` | 1,462 | (frontier paper) every technology with column / era / disabled |

Theme marks (column `theme`): `water` (irrigation, canal, dam, dike, polder, levee, reservoir, well, qanat, paddy,
drain, marsh, lake, river, fish ...), `terrace`, `forest` (forest, wood, jungle, grove, tree, plant ...), `reclaim`
(reclaim, terraform, restore, green, lush, desert, soil, atmosphere, climate, polder, island). They are keyword
marks to find rows, not judgements.

## 0. What matters for the design (summary)

1. **The early water ladder is already taken and already behind the frontier.** Irrigation (27), Terrace Farming
   (28, pack), Plumbing (30), Hydraulic Mining (31) are Ancient and at or before the proposed cut-off 34. Open from
   column 35: Construction 38, Qanats 39 (pack), Concrete 39, **Canal Systems 41** (Drain Swamp build, Lingqu,
   Dujiangyan, Aqueduct, Chinampa, Gondola Canals), Sanitation 43, Waterwheels 44, Artificial Harbors 45 (pack),
   Engineering 48, Surveying 49, Mine Drainage 50 (pack), Canal Locks 67 (pack), Explosives 69, Geology 70, Steam
   Power 79 (Levee, Seawalls, Reservoir, Dutch Dike), Civil Engineering 85 (Panama / Corinth / Ganges, sea tunnel
   route), Hydroelectricity 85, Coastal Engineering 116 (pack: Afsluitdijk, Delta Works, Polder improvement),
   Solar Geoengineering 147 (pack), Weather Control 161 (the 11 Earth terraform builds), Planetary Climate
   Engineering 162 (pack), Paraterraforming 168, Planetary Terraforming 169 (Green Mars build), Lunar Terraforming
   171 (Green Moon build), Ecosynthesis 176 (pack lakes on Mars), Jovian Terraforming 177. No live technology is
   named for dams, dredging, land reclamation, polders or levees as such - room for the round's own thread.
2. **Most famous map-scale works already exist as CITY World Wonders** (mostly the pack's): 11 canals (Lingqu,
   Grand Canal, Canal du Midi, Erie, Corinth, Ganges, Panama, Suez, South-North Water Transfer, Transaqua +
   Interoceanic Canal Authority), 11 dams / water systems (Dholavira, Shushtar, Upper Harz, Aswan LOW, Hoover, Three
   Gorges, Adams, Akosombo, Snowy Mountains, Itaipu, Dinorwig), 5 dike works (Dutch Dike national, Afsluitdijk,
   Delta Works, Marina Barrage, Northern European Enclosure Dam), 4 reclamation (Jurong, Port of Rotterdam, Palm
   Islands, Khazar Islands), 9 bridges, 2 tunnels. Per the guide these get tied to map works, not duplicated.
   NOT live (no Type contains them; checked by search): Zuiderzee Works as such / Noordoostpolder / Flevoland, Kiel,
   Rhine-Main-Danube, Gota, Caledonian, Volga-Don and Karakum canals, Aswan HIGH Dam, Grand Coulee, Tennessee Valley
   Authority, Kariba, Gezira Scheme, Marib Dam, the Fens drainage, Pontine Marshes, Thames Barrier, MOSE, Chek Lap
   Kok / Kansai airport islands, Three-North Shelter Forest, Loess Plateau.
3. **The live mod already reshapes land, late:** Drain Swamp (41, removes swamp / peat bog), Young Forest (51),
   plant Jungle / Bamboo / Savanna and Grow Forest (106), Remove Rock Formation (69), "Reclaim Land" (131 - despite
   its Type it only removes any feature), the 11 Earth terraform builds (161, terrain -> desert, dunes, grassland,
   lush, muddy, permafrost, plains, rocky, scrub, taiga, tundra), Terraform Mars -> TERRAIN_GREEN_MARS (169),
   Terraform Moon -> TERRAIN_GREEN_MOON (171). There is NO build that turns water into land or land into water,
   and no river build. Venus has no terraform build or green terrain (only the Venus Sunshade / Biotic Atmosphere
   / Artificial Venus Rotation buildings).
4. **Live improvements on the theme:** Farm (20, needs irrigation or fresh water), Village Tank (27, pack), Terraces
   (28, pack, hills), Qanat (39, pack, hills, carries irrigation), Fish Weir (38), Salt Pans (41), Watermill (44,
   river side), Breakwater (45, pack), Hydro Dam (85, river side, flatland), Centre-Pivot Irrigation (104), Groundwater
   Well (107), **Polder (116, pack, flatland, +3 food)**, Crater Lake (176, pack, Mars / Moon). 8 improvements carry
   irrigation. Forts (36) and the later bases have bActsAsCity.
5. **What a dug river or a new lake unlocks for a city** (engine rules, section 5): a river on the CITY tile opens
   110 live buildings (62 ordinary, 3 national, 45 World Wonders; 45 of them the pack's); fresh water at the city
   tile 32 more; a lake beside the city counts as "coast" for 431 of the 503 coastal buildings (those with
   iMinAreaSize 0; the other 72 need a water area of 10+ tiles). A city that gets its first coast or river gains a
   lot - the AI's city-site and build values change with it.
6. **Totals** (section 1): 1,462 techs (1,342 enabled, 518 the pack's), 7,760 buildings (6,526 buildable, 2,248 the
   pack's), 2,415 units, 333 improvements (208 live), 373 builds, 24 routes, 147 features, 102 terrains, 982
   bonuses (161 live map resources), 366 civics, 1,037 event triggers, 2,355 events, 90 projects. All counts match
   the class maps in the player's save (section 1), i.e. the census sees exactly what the game loads.
7. **Batch codes** (section 7): 217 codes used; proposed 30 free ones: Act I `KA`-`KN` (+ `KX` guide), Act II `JK`-`JS`,
   Act III / pay-back `VK`-`VW`. **Font cells** (section 8): 32 free bonus glyph cells (-86..-76, -54..-51, -17..-1),
   15 religion and 10 corporation TGA indexes, 8 property cells.
8. **Size**: pack art 5,673 files / 273.5 MB (movies 165 MB, buttons 59 MB, terrain 27 MB); whole `Assets` 8,924
   files / 2,114 MB. Round 11 bench: the player's save sits at 3,042 MB virtual (stop line 3,846 MB, margin ~800 MB);
   round 11 cost +40..90 MB and ~+1 s per turn (section 9).

## 1. Method and totals

Loader: `HZ\survey\c2c_model.py` (lxml, comments dropped, module leaf folders from the MLF files in listed order,
sparse merge of a repeated Type, `bForceOverwrite` replaces, `ReplacementID` entries skipped) - the same loader as
rounds 7-11. Core files = every `*CIV4<X>Infos.xml` under `Assets\XML` (base file first), then every loaded module.
Loaded module leaves: Alt_Timelines\Lara_Croft, Alt_Timelines\Megafauna, Cultures, Pepper2000, FutureBuildings,
Horizons, Thunderbrd\Traits, NotSoGood (unchanged since round 11). Script: `_work_census\census_r12.py` (8 s).

"Live": technology not `bDisable` / TECH_DUMMY; a building or unit whose PrereqTech or any TechTypes entry is a
disabled or unknown tech is dead; buildings also need iCost > 0 (the 868 with iCost <= 0 are property levels,
Wonders of Nature, effect and memorial buildings - given, never built); an improvement is live if it is not
bGraphicalOnly and has a build whose tech is live; a route if it has a live build; bonuses by TechReveal; civics and
projects by TechPrereq; event triggers with iPercentGamesActive != 0. "Pack" = the entry is DEFINED in
`Modules\Horizons` (core entries the pack merges into stay core).

| info class | entries | live | pack (live) | save class map (turn 1487) |
|---|---|---|---|---|
| technologies | 1,462 | 1,342 | 518 | 1,462 |
| buildings, all | 7,760 | 6,526 | 2,248 | 7,760 |
| - ordinary | 5,538 | 4,445 | 1,365 | |
| - National Wonders | 462 | 418 | 185 | |
| - World Wonders | 1,336 | 1,239 | 674 | |
| - culture buildings (SPECIALBUILDING_C2C_CULTURE) | 424 | 424 | 24 | |
| - with iCost <= 0 (given) | 868 | 860 | 162 | |
| units | 2,415 | 2,395 | 406 | 2,415 |
| - trainable (iCost > 0) | 1,883 | 1,867 | 371 | |
| improvements | 333 | 208 | 73 | 333 |
| builds | 373 | 340 | 76 | 373 |
| routes | 24 | 19 | 3 | 24 |
| features | 147 | 147 | 46 | 147 |
| terrains | 102 | 102 | 0 | 102 |
| bonuses | 982 | 967 | 90 | 982 |
| - map resources (not CULTURE / MANUFACTURED / WONDER / GENMODS) | 163 | 161 | 45 | |
| civics | 366 | 363 | 183 | 366 |
| event triggers | 1,037 | 1,036 | 551 | 1,037 |
| events | 2,355 | 2,355 | 1,524 | 2,355 |
| projects | 90 | 90 | 65 | 90 |

Building kinds by the engine's rule (world = iMaxGlobalInstances != -1, national = iMaxPlayerInstances or
iMaxTeamInstances != -1), as round 11's census. Of the 208 non-live improvements: 101 bGraphicalOnly (terraform /
plant / place-bonus actions), 24 without a live build (goody huts, dead-era bases). Against round 11's census
(1,140 techs, 5,963 buildable, 2,215 units): round 11 added 202 techs, 572 buildings, 180 units, 68 civics.

## 2. Tech tree: columns and eras

1,342 enabled techs in columns 1-181 (column = iGridX; a column's era = the era most of its techs have).
120 disabled: 52 Transcendent, 51 Cosmic, 15 Galactic, 1 Future, TECH_DUMMY.

| era | columns | n columns | enabled techs |
|---|---|---|---|
| Prehistoric | 1-18 | 18 | 105 |
| Ancient | 19-34 | 16 | 130 |
| Classical | 35-46 | 12 | 93 |
| Medieval | 47-60 | 14 | 112 |
| Renaissance | 61-77 | 17 | 137 |
| Industrial | 78-95 | 18 | 147 |
| Atomic | 96-119 | 24 | 180 |
| Information | 120-137 | 18 | 126 |
| Nanotech | 138-151 | 14 | 120 |
| Transhuman | 152-166 | 15 | 113 |
| Stellar (C2C_ERA_GALACTIC) | 167-181 | 15 | 79 |

Column 35 holds one tech (TECH_CLASSICAL_LIFESTYLE, the Classical gate); columns 33-34 are pack techs only.

### Water, earth-moving, engineering and climate techs (selection; all 107 rows in `tech_hydro.tsv`)

| col | era | Type | pack | unlocks today (earthworks buildings / improvements / builds) |
|---|---|---|---|---|
| 20 | Ancient | TECH_AGRICULTURE | | Rice Paddy |
| 27 | Ancient | TECH_IRRIGATION | | Irrigation Canals, Reservoirs of Dholavira (WW), Village Tank |
| 28 | Ancient | TECH_HZ_TERRACE_FARMING | HZ | Terrace, Rice Terrace, Ifugao Rice Terraces (WW), Terraces improvement |
| 28 | Ancient | TECH_HZ_THE_ARCH | HZ | Cloaca Maxima (WW) |
| 30 | Ancient | TECH_PLUMBING | | - |
| 31 | Ancient | TECH_HYDRAULIC_MINING | | - |
| 38 | Classical | TECH_CONSTRUCTION | | Brick Bridge, Trajan's Bridge (WW), Fish Weir |
| 39 | Classical | TECH_HZ_QANATS | HZ | Cistern, Qanat Channel, Stepwell, Qanat of Gonabad (WW), Qanat improvement |
| 39 | Classical | TECH_CONCRETE | | - |
| 41 | Classical | TECH_CANAL_SYSTEMS | | Drain Swamp build, Aqueduct, Chinampa, Gondola Canals, Lingqu Canal (WW), Dujiangyan (WW), Salt Pans |
| 41 | Classical | TECH_WATERPROOF_CONCRETE | | - |
| 43 | Classical | TECH_SANITATION | | Sewer System |
| 44 | Classical | TECH_WATERWHEELS | | Noria, Watermill, Waterworks of Shushtar (WW) |
| 45 | Classical | TECH_HZ_ARTIFICIAL_HARBORS | HZ | Harbor Mole, Breakwater |
| 48 | Medieval | TECH_ENGINEERING | | Covered Bridge, Zhaozhou Bridge (WW) |
| 48 | Medieval | TECH_CIVIL_SERVICE | | The Grand Canal (WW) |
| 49 | Medieval | TECH_SURVEYING | | - |
| 50 | Medieval | TECH_HZ_MINE_DRAINAGE | HZ | Drainage Adit, Upper Harz Water Management System (WW) |
| 51 | Medieval | TECH_GUILDS | | Young Forest build |
| 67 | Renaissance | TECH_HZ_CANAL_LOCKS | HZ | Canal Basin, Canal du Midi (WW), Erie Canal (WW) |
| 69 | Renaissance | TECH_EXPLOSIVES | | Remove Rock Formation build |
| 70 | Renaissance | TECH_GEOLOGY | | - |
| 75 | Renaissance | TECH_HZ_ENCLOSED_DOCKS | HZ | Wet Dock, West India Docks (NW) |
| 79 | Industrial | TECH_STEAM_POWER | | Reservoir, Levee, Seawalls, Dutch Dike (NW), Truss Bridge |
| 83 | Industrial | TECH_AGRICULTURAL_ENGINEERING | | Aswan Low Dam (WW) |
| 83 | Industrial | TECH_MODERN_SANITATION | | Bazalgette's Sewers (WW) |
| 85 | Industrial | TECH_CIVIL_ENGINEERING | | Corinth / Ganges / Panama Canal (WW), ROUTE_TUNNEL (bSeaTunnel) |
| 85 | Industrial | TECH_HYDROELECTRICITY | | Hydro Plant, Hydro Dam improvement, Hoover Dam, Three Gorges Dam (WW) |
| 87 | Industrial | TECH_FOREIGN_POLICY | | Suez Canal (WW), Interoceanic Canal Authority (NW) |
| 104 | Atomic | TECH_HZ_GREEN_REVOLUTION | HZ | Centre-Pivot Irrigation |
| 106 | Atomic | TECH_ECOLOGY | | plant Jungle / Bamboo / Savanna, Grow Forest |
| 107 | Atomic | TECH_MODERN_SEISMOLOGY | | Modern Earthworks, Groundwater Well |
| 110 | Atomic | TECH_CLIMATE_MODELS | | - |
| 116 | Atomic | TECH_HZ_COASTAL_ENGINEERING | HZ | Afsluitdijk, Delta Works, Storm Surge Barrier, Polder improvement |
| 125 | Information | TECH_ECOLOGICAL_ENGINEERING | | Marina Barrage (WW), Clear Fallout build |
| 131 | Information | TECH_INDUSTRIAL_ECOLOGY | | "Reclaim Land" build (= remove any feature) |
| 134 | Information | TECH_MARINE_ARCHITECTURE | | Energy Island, Khazar Islands (WW), Hong Kong-Zhuhai-Macao Bridge (WW) |
| 147 | Nanotech | TECH_HZ_SOLAR_GEOENGINEERING | HZ | Climate Geoengineering, The L1 Sunshade (WW) |
| 151 | Nanotech | TECH_HZ_EXPLOSIVE_EXCAVATION | HZ | - |
| 156 | Transhuman | TECH_HZ_ARTIFICIAL_MAGNETOSPHERES | HZ | Martian Magnetic Shield (WW), Mini-Magnetosphere Canopy |
| 158 | Transhuman | TECH_GAIA_ECOLOGY | | Rewilderness, Venus Biotic Atmosphere |
| 161 | Transhuman | TECH_WEATHER_CONTROL | | 11 Earth terraform builds |
| 162 | Transhuman | TECH_HZ_PLANETARY_CLIMATE_ENGINEERING | HZ | The Martian Polar Mirror (WW) |
| 168 | Stellar | TECH_PARATERRAFORMING | | Paraterraformed Shell Deck, Paraterraformed Asteroid |
| 168 | Stellar | TECH_HZ_VOLATILE_IMPORT | HZ | Comet Steering Station, The Snow Line Aqueduct (WW) |
| 169 | Stellar | TECH_PLANETARY_TERRAFORMING | | Terraform Mars build (GREEN_MARS), Terraformed Mars / Venus / Mercury (WW) |
| 170 | Stellar | TECH_HZ_PLANETARY_SUNSHADES | HZ | Venus Sunshade, Mercury Sunshade (WW) |
| 171 | Stellar | TECH_LUNAR_TERRAFORMING | | Terraform Moon build (GREEN_MOON), Terraformed Luna and 9 more moons (WW) |
| 176 | Stellar | TECH_ECOSYNTHESIS | | Hellas Lake District (WW), Crater Lake improvement |
| 177 | Stellar | TECH_JOVIAN_TERRAFORMING | | Terraformed Jupiter / Saturn / Uranus / Neptune (WW) |

None of these techs is disabled except the Cosmic TECH_GALACTIC_ENGINEERING / TECH_GALACTIC_ECOLOGY (col 140, dead).

## 3. Improvements, builds, routes, features, terrains

Full rows in the TSVs. On the theme (live):

- **Improvements (208 live, 73 the pack's).** Water: Wetlands Camp (9), Fishing Boats (14), Farm (20: bRequiresIrrigation
  + bFreshWaterMakesValid, +1 food irrigated), Village Tank (27, pack), Fish Weir (38, pack, water), Qanat (39, pack,
  hills), Salt Pans (41, pack, water), Watermill (44, river side: bRequiresRiverSide), Breakwater (45, pack, water),
  Tide Mill (48), Artificial Reef / Shellfish Parks (79), Hydro Dam (85, river side + flatland, 0/9/4),
  Centre-Pivot (104, bNoFreshWater + irrigation), Groundwater Well (107), Polder (116, pack, flatland, 3/0/1),
  offshore energy (123-134), Crater Lake (176, pack, extraterrestrial, 12/0/10). Terraces: Terraces (28, pack,
  hills, +1 food irrigated). Forest: Lumberjack (19), Orchard (23), Plantation (38), Lumbermill (43), Forest Preserve
  (81), Grow Forest / Treefarm (106), Hybrid Forest (148), Boreal Woodland and Frost-Hardy Orchard (174-176, pack,
  space). Reclaim / green: Desert Camp (9), Pioneer Crust (169, pack), Paraterraformed Asteroid (168), Terraformed
  Planet (176).
- Needs (live improvements): bRequiresRiverSide 2 (Watermill, Hydro Dam); bFreshWaterMakesValid 9 (Seed Camp, Cottage,
  Farm, Hamlet, Village, Workshop, Town, Suburbs, Vertical Farm); bRequiresIrrigation 3 (Desert Camp, Farm,
  Centre-Pivot); bCarriesIrrigation 8 (Farm, Village Tank, Terraces, Qanat, Centre-Pivot, Groundwater Well, Polder,
  Vertical Farm); bWaterImprovement 26; bHillsMakesValid 12; bRequiresFlatlands 28; bPeakMakesValid 3.
- **Builds that change the map** (`builds_r12.tsv`, column `changes` / `removes_features`): see section 0 point 3.
  Feature removal by ordinary builds: forest / jungle / bamboo / mangrove at Bronze Working (30), swamp / peat bog at
  Canal Systems (41). Coral beacons / lighthouses (22 / 48) place features on reefs.
- **Routes (19 live).** Trail 3, Path 22, Road 37, Paved Road 44, Railroad 80, **ROUTE_TUNNEL 85 (Civil Engineering,
  bSeaTunnel)**, Electric Railroad 100, Highway 101, Maglev 123, Vactrain 145, Gravity Train 158, Jumplane 173; space
  routes (Pepper2000, pack HZ_HOP_NETWORK / DEPOT_LANE / TETHER_RELAY 169-170). 5 wormhole-type routes have no live build.
- **Features (147: 76 core, 25 Pepper2000, 46 pack).** Water: Oasis (adds fresh water, no river / coast / adjacent),
  Flood Plains (needs river, flatland, 1/0/0, health -40), Swamp and Peat Bog (add fresh water, -1 food, health -50),
  Ice (adds fresh water, impassable), Mangrove (coastal only, no city). Forest family: Forest, Young Forest, Ancient
  Forest, Burnt Forest, Jungle, Bamboo, Savanna. Natural-wonder features (PLATY_*, the pack's PLATY_HZ_NW_*) carry
  bNoCity / bNoImprovement.
- **Terrains (102, none the pack's).** Earth land 17 (Grassland, Lush 3/0/0, Plains, Barren, Rocky, Badland, Jagged,
  Desert, Scrub, Dunes, Salt Flats, Taiga, Tundra, Permafrost, Ice, Marsh, Muddy); Earth water 20 (Coast / Sea / Ocean /
  Deep / Trench x polar / tropical; **Lake 2/0/1 and Lake Shore 3/0/1, both bFreshWaterTerrain**); Infected / Plagued
  Water; Peak / Hill as plot types; the Sol bodies' terrains (Pepper2000 module: Mercury, Venus x3, Jovian / Saturnian
  moons, Martian x7, Lunar x5, GREEN_MARS 1/0/2 and GREEN_MOON 1/0/2 as the only "terraformed" terrains). Marsh,
  Muddy, Desert, Dunes, Salt Flats, Ice and Martian Ice / Desert / Dunes carry bFoundCoast + bFoundFreshWater (a city
  there needs coast or fresh water).

## 4. Earthworks buildings - the "no duplicates" list (`earthworks_buildings.tsv`, 146 rows)

Hand-curated from 300 keyword candidates (`_work_census\cen\earthworks_candidates.tsv`) plus a second and third
keyword pass; false friends removed (locksmiths, menageries, palms, reclamation = recycling plants, docks,
hydroponics, molecular labs). Each row: category, Type, name, kind, source, status, tech, column, era, cost, needs
(river / coast / fresh water / terrain / map category / bonus), one-line effect from the XML tags.

| category | rows | World | National | ordinary | notable (column) |
|---|---|---|---|---|---|
| canal | 14 | 10 | 1 | 3 | Irrigation Canals 27, Lingqu 41, Grand Canal 48, Canal du Midi 67, Erie 67, Corinth / Ganges / Panama 85, Suez 87, South-North Water Transfer 125, Transaqua 169 |
| dam / hydro / reservoir | 14 | 11 | 0 | 3 (1 given) | Dholavira 27, Shushtar 44, Upper Harz 50, Reservoir 79, Aswan Low 83, Hoover / Three Gorges / Hydro Plant 85, Adams 86, Akosombo 98, Snowy Mountains 103, Itaipu 123, Dinorwig 129 |
| dike / flood defence | 9 | 4 | 1 | 4 | Dutch Dike (NW) / Levee / Seawalls 79, Afsluitdijk / Delta Works / Storm Surge Barrier 116, Marina Barrage 125, Advanced Floodwall 144, Enclosure Dam 157 |
| land reclamation / artificial land | 6 | 4 | 0 | 2 | Causeway 63, Jurong Island 90, Port of Rotterdam 102, Palm Islands 124, Khazar Islands / Energy Island 134 |
| aqueduct / water supply | 11 | 4 | 0 | 7 | Cistern / Qanat Channel / Stepwell / Qanat of Gonabad 39, Aqueduct 41, Noria 44, Viaduct 53, Goldfields 83, Modern Waterworks 110, Great Man-Made River 129, Snow Line Aqueduct 168 |
| irrigation / terraces | 9 | 2 | 0 | 7 | Rice Paddy 20, Terrace / Rice Terrace / Ifugao 28, Chinampa / Dujiangyan 41, Great Chinampa 51, space terraces 144 / 151 |
| drainage | 5 | 2 | 0 | 3 | Covered Drains 21, Cloaca Maxima 28, Sewer System 43, Drainage Adit 50, Bazalgette's Sewers 83 |
| bridge | 21 | 9 | 0 | 12 | Rope 5 ... Stone 24, Trajan's 38, Zhaozhou 48, Iron Bridge 72, Brooklyn 83, Golden Gate 87, Bosphorus 101, Akashi Kaikyo 108, Hong Kong-Zhuhai-Macao 134, Living Root Bridges 151 |
| tunnel | 3 | 2 | 0 | 1 | Channel Tunnel 112, Subterranean Tunnel Network 139, Transatlantic Tunnel 145 |
| harbour works | 4 | 0 | 1 | 3 | Harbor Mole 45, Wet Dock / West India Docks 75, Dredge Yard 95 |
| earth-moving | 1 | 0 | 0 | 1 | Modern Earthworks 107 |
| climate / greening (Earth) | 7 | 3 | 1 | 3 | Great Green Wall / Climate Geoengineering / L1 Sunshade / Civilian Climate Corps 147, Sahara Forest Project 153, Rewilderness 158, River Restoration Authority 169 |
| terraforming (Sol bodies) | 42 | 24 | 0 | 18 (4 given, 1 dead) | Super-Greenhouse Works 169, Martian Magnetic Shield 156, Martian Polar Mirror 162, Comet Steering 168, Venus / Mercury Sunshade 170, Artificial Venus Rotation 175, Hellas Lake District 176, the 17 "Terraformed <body>" World Wonders (Pepper2000) 169-177, the given "Effect - Terraformed Mars / Venus / Luna" buildings |

Where they stand against the cut-off: everything above column 34 except Irrigation Canals (27), Rice Paddy (20),
the Terrace trio (28), Dholavira (27), Cloaca Maxima (28), Covered Drains (21) and the early bridges (5-24).
Typical needs: the canals and dams want `river` (bRiver) or `coast` (bWater); the sea works want coast; Qanat /
Great Man-Made River / Great Green Wall want desert-type terrain; the Sol terraforming wonders want their map
category. Effects of the Earth wonders are mostly commerce / trade-route / great-people / health lines; none of them
changes a plot today (Khazar Islands has plot yields, Great Green Wall and Qanat of Gonabad terrain yields).

## 5. What river, fresh water, a lake or coast unlock

Engine rules (`HZ\engine\c2c\Sources`):
- `CvCity::isValidBuildingLocation` (CvCity.cpp 18292-18323): bWater -> the city must be coastal by
  `isCoastal(iMinAreaSize)`, OR (if bRiver is also set) on a river; bRiver alone -> `plot()->isRiver()` on the CITY
  tile; bFreshWater -> `plot()->isFreshWater()` of the city tile.
- `CvPlot::isCoastalLand(iMinWaterSize)` (CvPlot.cpp 1702-1719): any adjacent water plot whose AREA has at least
  iMinWaterSize tiles - a lake counts (comment at 1721: "Lakeshore tiles can qualify as coastal").

Counts over the 6,526 buildable buildings:

| requirement | buildings | kinds | pack | column spread |
|---|---|---|---|---|
| bRiver (river at the city tile) | 110 | 62 ordinary, 3 national, 45 World | 45 | 32 at col <= 34, 38 in 35-77, 40 at 78+ |
| bFreshWater | 32 | 29 ordinary, 3 World | 7 | 6 / 6 / 20 |
| bWater (coastal) | 503 | 146 ordinary, 12 national, 108 World, 237 culture | 153 | 168 / 185 / 150 |
| - of these iMinAreaSize 0 (a 1-tile lake suffices) | 431 | | | |
| - iMinAreaSize 10 | 72 | | | |
| - bWater + bRiver (river OR coast) | 15 | e.g. Grand Canal, Dutch Dike, Transaqua, the Nets | | |
| bProvidesFreshWater (gives it) | 19 | Town Well 24, Cistern / Qanat Channel / Stepwell 39, Aqueduct 41, Artesian Well 53, Reservoir 79, Tube Well 104, Modern Waterworks 110 ... | 9 | |
| PrereqOr/AndTerrain naming LAKE / LAKE_SHORE | 1 | (a Prehistoric cave site) | | |

Examples behind bRiver: Laundry Hut 7, Salmon / Eel / Prawn nets 8, Duck farm 16, Terrace 28, Trajan's Bridge 38,
Covered Bridge 48, Viaduct 53, Dutch Dike 79, Brooklyn Bridge 83, Hoover / Three Gorges Dam 85, Large Suspension
Bridge 110, River Administration 132. Behind bFreshWater: Clay Pit 6, Plumber's Workshop 30, Fountain 42, Water Tower
70, Public Restrooms 83. Improvements: a river side opens Watermill (44) and Hydro Dam (85); fresh water opens Farm
without irrigation and the cottage line (Cottage 12 -> Hamlet 24 -> Village 38 -> Town 51 -> Suburbs 81).

## 6. Units

Not asked in detail; 2,415 units (2,395 live, 406 the pack's). Workers that would carry new map builds: the live
worker classes are listed in round 10's papers (`content\r10\ENGINE_MAP_*.md`); new builds go onto workers by a
worker merge entry (PRIMER_R11 4.11).

## 7. Free two-letter batch codes

Used so far (staging folders + `tools\integrate.py` BATCHES rounds 1-10 + `content\r11\BATCHES_R11.tsv`, all 58 rows
incl. planned ones): **217 codes**. First letters by use: R 25, T 24, C 20, B 15, A 12, G H L P U 8, D O Q Z 7, E I M W 6,
N X 5, F S 4, J V Y 3, **K 2** (KY round-8 guide, KZ round-11 guide). Script `_work_census\codes.py`.

Proposed 30 codes for round 12, in families that hold few old codes and none adjacent to them:

| act | codes | old codes in the family |
|---|---|---|
| Act I Earthworks (14) | KA KB KC KD KE KF KG KH KJ KK KL KM KN, **KX** = round 12 guide pages (after KY r8, KZ r11) | KY, KZ |
| Act II Skylines (8) | JK JL JM JN JP JQ JR JS | JA JB JC (projects) - kept away from them |
| Act III Chronicle + pay-back (8) | VK VL VM VN VR VT VU VW | VA VB VP (civics) - kept away |

All 30 are free in every source above. (If a 31st is needed: KP, KQ, KR ... are free too.)

## 8. Free cells in the two game font textures

Read from the LIVE `Assets\res\Fonts\GameFont.tga` (528 x 640) and `GameFont_75.tga` (428 x 520), same geometry as
`tools\core_units.py` (bonus i = row 17 + i // 25, column i % 25; a cell counts as free only if empty in BOTH files);
script `_work_census\fonts.py`. Bonus glyph cells 0-249 are all used (the textures end at row 26). Free for new map
resources: **32 negative indexes**: -86..-76 (row 13 cols 14-24, 11 cells), -54..-51 (row 14 cols 21-24, 4 cells -
WM took -68..-55, live glyphs at -75..-69) and -17..-1 (row 16 cols 8-24, 17 cells). Rows 15 and 16 cols 0-7 are
the 33 extra symbols and never written. Religions: TGA indexes **35-49** free (15); corporations **40-49** free (10;
round 11's JC took 31-39); property row 12: cells **17-24** empty (8; 5 is a reserved white square, 16 Preparedness).
Round 12 would need glyphs only for new map resources; 32 is ample.

## 9. Size of the installed game (memory budget)

- Pack art (`Assets\Art\**\Horizons`): **5,673 files, 273.5 MB**: movies (wonder pictures, .dds) 1,002 / 165.2 MB;
  buttons 3,744 / 59.0 MB; terrain (bonus, improvement, natural-wonder models) 273 / 26.8 MB (147 dds, 126 nif);
  event images 510 / 16.0 MB; leader heads 58 / 2.7 MB; units 46 / 2.2 MB (22 nif); team colours 40 / 1.6 MB. By type:
  5,525 .dds / 261.5 MB, 148 .nif / 12.0 MB. Pack XML: 483 files / 12.2 MB in `Modules\Horizons`; pack Python
  `Hz*.py`: 7 files / 273 KB.
- Whole `Assets`: 8,924 files / 2,114 MB, of it the core FPK packs C2C0-3 + C2CPatch0 898 MB.
- Round 11's bench (`content\r11\BENCH_R11.md` B1, `TIMING_R11.md`): the player's turn-1500 save loads to **3,042 MB
  virtual** (largest free block 967-986 MB), a new Giant C2C_Sol game settles at 2,920 MB; the stop line is 3,846 MB
  virtual or a free block under ~250 MB - **margin about 800 MB**. Round 11 itself cost +36..56 MB virtual at load
  (+55..90 MB peak in the timing runs) and about **+1 s per turn** in the player's game (8.6-9.5 s vs 7.7 s on a quiet
  PC, +11..23 %), blamed on the bigger info tables (1,462 techs / 7,760 buildings / 2,415 units). Art the game does
  not draw on screen costs no memory until used; info entries cost memory and turn time always.

## What I would build

From the census, for the coordinator's version 1 (no files written for it):
1. **Earthworks thread**: 20-30 new techs at columns 36-150, woven into the main tree beside the live water techs
   (Canal Systems 41, Engineering 48, Canal Locks 67, Steam Power 79, Civil Engineering 85, Coastal Engineering 116,
   Weather Control 161, Planetary Terraforming 169) - nothing at 34 or earlier. The first channel build fits Canal
   Systems (41) or a new "Channel Digging" tech at 36-40; dams / reservoirs after Hydroelectricity (85); polders after
   Coastal Engineering (116) where the pack's Polder improvement already sits; green Venus after Planetary Sunshades
   (170).
2. **Map works tied to the live city wonders** (no duplicates): Grand Canal 48, Canal du Midi / Erie 67, Panama /
   Corinth 85, Suez 87, Afsluitdijk / Delta Works 116, Hoover / Three Gorges 85, Itaipu 123, Palm / Khazar Islands
   124 / 134, Great Man-Made River 129, Great Green Wall 147, Hellas Lake District 176. New map wonders only where no
   wonder exists: Zuiderzee polders (Flevoland), Kiel Canal, Aswan High Dam, Grand Coulee, Thames Barrier, Gezira,
   Three-North Shelter Forest, Loess Plateau (each verified as absent by Type search, section 0.2).
3. **Data for the AI and the engine work**: a dug river at a city opens up to 110 buildings and a lake 431 coastal
   ones, so the AI's value for a channel / reservoir next to a city must count them (ENGINE_MAP_EARTH's business).
4. Codes KA-KN / KX, JK-JS, VK-VW; 32 glyph cells if new map resources are wanted.

Risks seen in the census: Venus has no terraform terrain (a "green Venus" needs a new terrain or reuses
GREEN_MARS-like art); the core build Type BUILD_RECLAIM_LAND is a feature remover, so a new land-reclamation build
needs another name; ROUTE_TUNNEL (bSeaTunnel) already lets land units cross water at column 85 - a canal design must
not clash with it.

## UNVERIFIED

- Ship passage through forts / bActsAsCity plots: only the pathing helper at CvGameCoreUtils.cpp 3594 was seen (a
  plot that acts as a city is valid in a water path); the full movement rule is ENGINE_MAP_EARTH's to settle.
- The earthworks list is keyword-based plus hand curation: a work whose Type and English name contain none of ~120
  keywords would be missed (three passes found 10 extra; more may exist under unusual names).
- "Live" ignores other gates (resources, map category, culture, civics, game options); a counted item may still be
  unbuildable in a given game.
- Effect lines read only the common XML tags (yields, commerce, happiness / health, trade, property manipulators by
  name); special tags and Python effects are not summarised.
- The font check judges a cell by alpha <= 24 / opaque white, as `core_units.py` does; whether the exe draws a
  negative-index glyph at the small font size was never seen (PRIMER_R11 4.10).
