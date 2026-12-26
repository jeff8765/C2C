# Round 13 census: what the live mod already has that "Deep Time" touches (CENSUS_R13)

Agent `r13-census`, 2026-12-05. Read only: core XML + every loaded module of `<mod>\Assets` (rounds 1-12 installed),
loader `HZ\survey\c2c_model.py` (comments dropped, MLF order, merges). Scripts `research\_work_census\`:
`census_r13.py` (all tables), `lookup.py` (column / source of named Types), `builds_r13.py` (map-changing builds),
`codes.py` (batch codes). Tables next to this paper: `terrains_r13.tsv`, `features_r13.tsv`, `climate_events_r13.tsv`,
`climate_buildings_r13.tsv`, `candidate_names_r13.tsv`, `density_col1_30_r13.tsv`, `wonders_col1_30_r13.tsv`,
`megafauna_units_r13.tsv`, and from paper 1 `earth_plots_r13.tsv`. ("col" = tech-tree column of the latest prerequisite
technology; "dead" = gated on a disabled technology.)

## 0. What matters for the design (summary)

1. **The cold and dry palette exists, the "transitional" one does not.** Earth has Ice, Permafrost, Tundra, Taiga,
   Marsh, Muddy, Lush, Desert, Dunes, Salt Flats, Scrub, Barren as terrains and Ice (sea ice), Swamp, Peat Bog,
   Savanna, Oasis, Flood Plains as features. MISSING: any terrain or feature whose name says "exposed shelf / the
   sea will return", a passable-but-named "ice sheet" distinct from polar Ice terrain, an impassable LAND ice (the
   impassable FEATURE_ICE is valid only on polar water), "cold steppe", "pluvial lake" (fresh-water lake terrains
   exist, the name does not), "green Sahara" (Lush + Savanna can stand in). No pack round ever added a terrain; the
   pack added features three times (AN, AS natural wonders; KS Sol stage features - the model).
2. **C2C already has a map-changing global warming** - not in the engine (compiled out) but as a core Python event:
   `EVENTTRIGGER_GLOBALWARMING` -> `CvRandomEventInterface.doGlobalWarming` walks every plot, warms terrain one step
   along Ice -> Permafrost -> Tundra -> Taiga -> Muddy -> Lush -> Grassland -> Plains -> Scrub -> Desert -> Dunes,
   melts sea ice, warms polar water, and **drowns tropical coast land (clearing improvements, resources, routes)
   with no warning**. It fires only after a city holds BUILDING_POLLUTION_MAJOR_GLOBAL_WARMING (air pollution 1750+,
   late game). Act III must replace, wrap or switch it off - it breaks principle 2 of the guide. Its terrain chain
   is a ready-made "warming ladder" for Acts I-II.
3. **Name collisions are many for Act III, few for Act I.** Taken: Sahul (Sahul Crossing), Lion-man, Venus figurines,
   Lascaux, Altamira, Monte Verde, Gobekli Tepe, Qanat, Stepwell, Thames Barrier, Delta Works, Afsluitdijk, MOSE,
   Great Green Wall, Svalbard Seed Vault, Krakatoa (natural wonder), Dust Bowl (events), Montreal Protocol, Paris
   Agreement, L1 sunshade, direct air capture, Pleistocene Park, rewilding. Free: Doggerland, Beringia (as a land
   bridge), Sundaland, Lake Agassiz, Younger Dryas, Black Sea deluge, Storegga, Green Sahara, Mega-Chad, Mezhyrich,
   Chauvet, Cosquer, Nilometer, Frost Fair, Tambora, Samalas, Laki, Year Without a Summer, Little Ice Age, Medieval
   Warm Period, 4.2-kiloyear event, stratospheric aerosol injection. Table in B2.
4. **The early game is crowded**: columns 1-30 hold 794 ordinary buildings, 115 World Wonders, 27 National Wonders,
   197 culture buildings, 363 units. The player knows ALL of columns 1-29. Act I content must therefore be gated
   on the Ice-Age world (a marker), not on technologies - every early technology is already known in the running game.
5. **Megafauna exist and depend on cold terrain.** The core mammoth has a terrain spawn on Ice / Permafrost / Tundra
   (no latitude limit) - more tundra means more mammoths. **Finding:** the pack's own round-8 spawns of Irish Elk
   (latitude 40-65), Woolly Rhinoceros (40-75) and Diprotodon (-40 to -10) are written in real degrees, but the Sol
   map's latitudes run -22..+22 with the Earth pole at about 14 (the installed XML uses "rescaled latitude limits") -
   the first two can never spawn on the player's map (section D).
6. **Round 12 hooks to reuse**: HzWorldwright's counters / hidden marker buildings / `changeHasBuilding` route, its
   once-per-stage message pattern of the Sol process (no popup), its per-plot work record; HzHistory's `note()` API
   and its two hard-coded tabs (a "World" page needs an edit of JK's own file); HzGrandeur's one-question event
   trigger; engine rebuilt15's `PlotTypeChange` builds (Flood Reservoir land -> lake, Empolder / Hydraulic Fill water
   -> land) and the `mapWorkCompleted` event; core Levee / Seawalls / Dutch Dike (col 79), Advanced Floodwall (144),
   pack Storm Surge Barrier (116) as sea defences.
7. **Pipeline**: the map script is installed by `integrate.py install` (backup once, `C2C_Sol.py.pre-horizons.bak`
   is the ORIGINAL 10 KB script of July) and only `uninstall` puts it back; `remove <batches>` never touches it. A
   round-13 map script needs its own versioned revert. Proposed codes: DT (core Python), DM (map script), FD-FK
   (Act I), YA-YJ (Act II), NC-NJ (Act III), DX (guide pages). Section F.

## A. Terrain and feature palette of Earth

### A1. Earth land terrains (all core; yields food/prod/commerce; `move` = movement cost; `health` = iHealthPercent)

| Type | name | yields | move | health | build mod | cult. dist | flags | Earth plots today | class |
|---|---|---|---|---|---|---|---|---|---|
| TERRAIN_GRASSLAND | Grassland | 2/0/0 | 1 | | | | bFound | 2,488 | temperate |
| TERRAIN_LUSH | Lush | 3/0/0 | 1 | | | | bFound | 44 | wet / green |
| TERRAIN_PLAINS | Plains | 1/1/0 | 1 | | | | bFound | 446 | temperate / steppe |
| TERRAIN_SCRUB | Scrub | 1/0/0 | 1 | | 20 | 1 | bFound | 130 | dry margin |
| TERRAIN_BARREN | Barren | 0/0/0 | 1 | | 10 | 2 | bFound | 91 | dry |
| TERRAIN_ROCKY | Rocky | 0/2/0 | 2 | | 50 | 1 | bFound | 93 | - |
| TERRAIN_BADLAND | Badland | 0/1/0 | 2 | -15 | 75 | 1 | bFound | 9 | dry |
| TERRAIN_JAGGED | Jagged | 0/1/0 | 2 | -15 | 75 | 2 | bFound | 37 | - |
| TERRAIN_DESERT | Desert | 0/0/0 | 2 | -10 | 15 | 2 | bFoundCoast bFoundFreshWater | 58 | dry |
| TERRAIN_DUNES | Dunes | 0/0/0 | 4 | -20 | 125 | 3 | bFoundCoast bFoundFreshWater | 30 | dry (dunes) |
| TERRAIN_SALT_FLATS | Salt Flats | 0/0/0 | 1 | -30 | 25 | 2 | bFoundCoast bFoundFreshWater | 9 | dry (salt flat) |
| TERRAIN_TAIGA | Taiga | 1/0/0 | 2 | -5 | 15 | 1 | bFound | 142 | cold (taiga) |
| TERRAIN_TUNDRA | Tundra | 0/0/0 | 3 | -15 | 45 | 2 | bFound | 150 | cold (tundra) |
| TERRAIN_PERMAFROST | Permafrost | 0/0/0 | 3 | -25 | 55 | 3 | bFound | 227 | cold (permafrost) |
| TERRAIN_ICE | Ice | 0/0/0 | 4 | -50 | 100 | 4 | bFoundCoast bFoundFreshWater | 577 | cold (ice sheet; PASSABLE) |
| TERRAIN_MARSH | Marsh | 1/1/0 | 3 | | 50 | 2 | bFoundCoast bFoundFreshWater | 13 | wet (marsh) |
| TERRAIN_MUDDY | Muddy | 1/1/0 | 2 | | 20 | 1 | bFoundCoast bFoundFreshWater | 41 | wet |

Plot types Peak / Hill are TERRAIN_PEAK / TERRAIN_HILL art terrains (0/0/0). bFoundCoast + bFoundFreshWater = a city
there needs coast or fresh water. No Earth land terrain is impassable (no bImpassable).
Art defines: each Type has `ART_DEF_TERRAIN_<same>` (Salt Flats = ART_DEF_TERRAIN_SALT) in
`Assets\XML\Art\CIV4ArtDefines_Terrain.xml`.

### A2. Earth water terrains (all core, map category EARTH AQUATIC)

Coast / Sea / Ocean / Deep Coast / Deep Sea / Trench, each plain, POLAR and TROPICAL (18 Types; coast 2/0/1, the rest
1/0/1), plus TERRAIN_LAKE_SHORE "Freshwater Coast" 3/0/1 and TERRAIN_LAKE "Freshwater Sea" 2/0/1 (both
bFreshWaterTerrain). Infected / Plagued Water are event terrains. On Earth today: OCEAN 1,179, OCEAN_TROPICAL 535,
COAST 383, OCEAN_POLAR 347, SEA 330, COAST_POLAR 313, COAST_TROPICAL 291, SEA_POLAR 274, SEA_TROPICAL 260 (+ deep
and trench rows; `earth_plots_r13.tsv`). "Shallow shelf" for a low-sea Act I = the COAST family (and SEA); there is no
separate continental-shelf water terrain.

### A3. Earth features (core unless said; full rows `features_r13.tsv`)

| Type | name | yields | valid on | notes | role for round 13 |
|---|---|---|---|---|---|
| FEATURE_ICE | Ice | 0/0/0 | COAST/OCEAN/SEA/TRENCH _POLAR | bImpassable, bAddsFreshWater | **sea ice** (0 plots on Sol Earth today) |
| FEATURE_FOREST / _YOUNG / _ANCIENT / _BURNT | Forest family | 0/1/0 .. 1/1/0 | GRASSLAND PLAINS TAIGA LUSH MUDDY | health +25 / +50 | tree line, taiga forest |
| FEATURE_JUNGLE | Jungle | -1/0/0 | GRASSLAND MUDDY LUSH MARSH | health -20 | wet tropics |
| FEATURE_SAVANNA | Savanna | 0/1/0 | DESERT PLAINS GRASSLAND ROCKY SCRUB | health +25 | **green desert** (on Desert!) |
| FEATURE_VERY_TALL_GRASS | Very Tall Grass | 1/0/0 | GRASSLAND PLAINS MARSH LUSH MUDDY ROCKY ... | | steppe grass |
| FEATURE_SWAMP | Swamp | -1/0/0 | MARSH MUDDY LUSH GRASSLAND | bAddsFreshWater, health -50 | wetland |
| FEATURE_PEAT_BOG | Peat Bog | -1/0/0 | TAIGA PLAINS GRASSLAND | bAddsFreshWater, bNoCity | boreal bog |
| FEATURE_OASIS | Oasis | 3/0/2 | DESERT DUNES SCRUB | bAddsFreshWater, no coast/river/adjacent | desert water |
| FEATURE_FLOOD_PLAINS | Flood Plains | 1/0/0 | DESERT DUNES MUDDY PLAINS SCRUB | needs river + flatland, health -40 | Nile floods |
| FEATURE_MANGROVE | Mangrove | 0/0/0 | MARSH LUSH MUDDY COAST_TROPICAL | bCoastalOnly, bNoCity | warm coast |
| FEATURE_CACTUS / BAMBOO / TAR_PIT / CAVES / CRATER | | | | | Tar pit valid on TUNDRA too |
| FEATURE_POLAR_ROCK_* | Polar Outcrop | 0/0/0 | ICE PERMAFROST JAGGED TAIGA TUNDRA | 4 of 6 bGraphicalOnly | ice-sheet scenery |
| FEATURE_VOLCANO_ACTIVE / _DORMANT | Volcano | | BARREN ROCKY BADLAND JAGGED | bNoCity bCountsAsPeak; core eruption events | volcanic winters |
| FEATURE_KELP / SEA_GRASS / CORAL_REEF / REEF | sea features | | coasts | | coast life |

Pack features: 46 natural wonders (`FEATURE_PLATY_HZ_NW_*`, batches AN 28 and AS 18, round 6; Earth, bNoCity) and the
7 Sol stage features of batch KS (round 12, Mars / Moon / Venus only). Pepper2000 has 25 space features. Totals: 154
features (76 core, 53 pack, 25 Pepper2000), 102 terrains (42 core, 60 Pepper2000, **0 pack**).

### A4. Candidates for the guide's states

| guide state | live candidate | gap |
|---|---|---|
| ice sheet | TERRAIN_ICE (passable, move 4, health -50, culture distance 4) | no impassable land ice: FEATURE_ICE is valid only on polar water; making land Ice impassable needs FEATURE_ICE's TerrainBooleans to gain ICE (a core merge) or a new feature |
| permafrost | TERRAIN_PERMAFROST | - |
| tundra | TERRAIN_TUNDRA | - |
| taiga | TERRAIN_TAIGA (+ FEATURE_FOREST, PEAT_BOG) | - |
| cold steppe / mammoth steppe | TERRAIN_PLAINS or SCRUB + VERY_TALL_GRASS | no named terrain |
| marsh | TERRAIN_MARSH, MUDDY + SWAMP / PEAT_BOG | - |
| salt flat (dried lake) | TERRAIN_SALT_FLATS | - |
| dunes | TERRAIN_DUNES | - |
| lush / green desert | TERRAIN_LUSH; SAVANNA on DESERT; OASIS | no "Green Sahara" name |
| pluvial lake | TERRAIN_LAKE_SHORE / LAKE (round 12's Flood Reservoir proves land -> LAKE_SHORE works) | no name |
| sea ice | FEATURE_ICE on polar water | the Sol script places none today |
| **exposed shelf / land bridge** | none | **missing**: needs a new terrain or a feature that carries the name |

### A5. How a module adds a terrain or a feature

- **Feature (the precedent, batch KS of round 12, staging `staging\KS\`)**: `Modules\Horizons\Horizons_KS_CIV4FeatureInfos.xml`
  (FeatureInfo with TerrainBooleans, yields, `ArtDefineTag`), `Horizons_KS_CIV4ArtDefines_Feature.xml` (FeatureArtInfo:
  Button, one or more `<FeatureVariety>` each with a `<ModelFile>` NIF and `VarietyButton`), the NIF / DDS files under
  `Assets\art\Terrain\Horizons\hz_ft_<body>\` (built by `HZ\art3d`, KFM / drawing-crash rule of round 10 applies), text
  under `XML\GameText\Modules\Horizons`. Round 6 (AN, AS) did the same for 46 Earth natural wonders.
- **Terrain**: no pack precedent. The module precedent is Pepper2000: `Modules\Pepper2000\P2K_CIV4TerrainInfos.xml`
  (60 TerrainInfos) + `P2K_CIV4ArtDefines_Terrain.xml` (44 TerrainArtInfos: `Path` blend DDS, `Grid`, `Detail`, `Button`,
  `LayerOrder`, `AlphaShader`, 14 `TextureBlendNN` lines). A new Earth terrain can point at existing textures (e.g.
  the grassland or muddy blend) so that no new art is needed; it adds one entry to every save's terrain class map
  (saves carry class maps, paper 1). UNVERIFIED: whether a terrain re-using another's textures with its own
  LayerOrder draws cleanly at the seams - a picture run would settle it.
- Lighter alternative for "exposed shelf": a land FEATURE named e.g. "Drowning Shelf" on ordinary terrain (the name
  shows in the plot help) - but it takes the plot's one feature slot (no forest on it).

## B. Climate and catastrophe content that exists

### B1. Engine and core logic

- Engine global warming: `CvGame::doGlobalWarming` exists but is compiled out (`CvGameCoreDLL.h` line 226
  `// #define GLOBAL_WARMING`; call site CvGame.cpp 5770-5772). GlobalDefines GLOBAL_WARMING_* are unused.
- Core Python global warming (live): trigger EVENTTRIGGER_GLOBALWARMING (weight 20, recurring,
  `iNumBuildingsGlobal` 1 of BUILDING_POLLUTION_MAJOR_GLOBAL_WARMING), events EVENT_GLOBALWARMING_1 / _2,
  callback `CvRandomEventInterface.doGlobalWarming` (line 6496): a whole-map pass scoring ice, forests, cold
  terrain (cooling) against improvements and the three pollution buildings (warming), then per plot a random
  step on the warming ladder in point 2 of section 0; polar coast -> coast -> tropical coast -> (tropical coast next to
  land, no city) drowns the neighbour: features, improvements, resource and route cleared, PLOT_OCEAN; a lake dries to
  Muddy / Salt Flats. The pollution buildings come from PROPERTY_AIR_POLLUTION (CIV4PropertyInfos.xml 671 ff.:
  minor 700, moderate 1200, major 1750).
- Ozone depletion: BUILDING_POLLUTION_MINOR / MODERATE / MAJOR_OZONE_DEPLETION (property buildings, no map effect).

### B2. Events and triggers (`climate_events_r13.tsv`, keyword hits; the list below is the relevant part)

| source | triggers | what |
|---|---|---|
| core | FOREST_FIRE, MASSIVE_FOREST_WILDFIRE | forest burns (Burnt Forest feature) |
| core | FAMINE, SPOILED_GRAIN | food |
| core | HURRICANE, CYCLONE, TSUNAMI (Bronze Working, city on coast), MONSOON, EARTHQUAKE | city disasters |
| core | BLIZZARD (+ 10 route / improvement variants), SANDSTORM (+ 10 variants) | route and improvement damage |
| core | DUSTBOWL, DUSTBOWL_CONT | dust bowl (name taken) |
| core | VOLCANO_ERUPTION_NEW / _ACTIVE / _DORMANT / _EXTINCT, VOLCANO_GOES_DORMANT / _EXTINCT | Python callbacks (`doVolcanoNewEruption` 6260, `doVolcanoExistingEruption` 6272); round 6's HzAtlas guards natural-wonder plots |
| core | MAMMOTH_MIGRATION | needs own plot of TUNDRA / ICE / TAIGA, obsolete at TECH_SEDENTARY_LIFESTYLE (col 19) |
| core | GLOBALWARMING | see B1 |
| pack | HZ_LONG_WINTER (EE, weight 20), HZ_CARAVAN_WINTERS, HZ_EB_E09_MIDWINTER_GREETINGS | winter stories |
| pack | HZ_FIRST_RAIN (OE, 150), HZ_CISTERN_SCANDAL | rain / water |
| pack | HZ_EL_DUST_BOWL (EL, 35) | dust bowl (pack) |
| pack | HZ_KE_E01_HEIGHT_OF_THE_FLOOD, _LAW_OF_THE_DIKE, HZ_KE_E02_EMPEROR_DRAINS_A_LAKE, HZ_KE_E03_ST_ELIZABETHS_FLOOD, HZ_KE_E06_LEVEES_ONLY, _SHIP_IN_THE_DIKE | round 12 Earthworks stories (floods, dikes) |
| pack | HZ_EC_E01_ICE_HOUSE_OF_TERQA | round 11 story (ice house, Bronze Age Syria) |
| pack | HZ_SOLAR_STORM, HZ_VENUS_STORM, HZ_TITAN_MONSOON, HZ_REGOLITH_DUST, HZ_MICROMETEOROID_BREACH | space weather |

### B3. Buildings about ice, water, climate (`climate_buildings_r13.tsv`; live, with column)

| col | Type | name | kind | src |
|---|---|---|---|---|
| 22 | BUILDING_FARM_CROP_SNOW_FUNGUS | Farm - Crop (Snow Fungus) | ordinary | core |
| 24 | BUILDING_ICEHOUSE | Icehouse | ordinary | core |
| 39 | BUILDING_HZ_QANAT_CHANNEL, BUILDING_HZ_STEPWELL | Qanat Channel, Stepwell | ordinary | pack |
| 39 | BUILDING_HZ_QANAT_OF_GONABAD | Qanat of Gonabad | world | pack |
| 43 | BUILDING_WEATHER_VANES | Weather Vanes | ordinary | core |
| 48 | BUILDING_HZ_RANI_KI_VAV | Rani ki Vav (stepwell) | world | pack |
| 52 | BUILDING_HZ_DIKE_OF_NEZAHUALCOYOTL | Dike of Nezahualcoyotl | world | pack |
| 60 | BUILDING_HZ_BEEMSTER_POLDER | Beemster Polder | world | pack |
| 64 | BUILDING_HZ_WEATHER_GLASS_STATION | Weather Glass Station | ordinary | pack |
| 73 / 74 | BUILDING_HZ_WINTER_RIDING_SCHOOL, BUILDING_HZ_SOCIETAS_METEOROLOGICA_PALATINA | | world | pack |
| 79 | BUILDING_DUTCH_DIKE (national), BUILDING_LEVEE, BUILDING_SEAWALLS, BUILDING_WINTER_CHALET | | | core |
| 88 | BUILDING_NATIONAL_WEATHER_SERVICE | National Weather Service | national | core |
| 93 | BUILDING_HZ_ICE_HOUSE_OF_MADRAS | Ice House of Madras | world | pack |
| 109 | BUILDING_HZ_VOSTOK_STATION (world, pack), BUILDING_VOLCANOLOGY_LAB, BUILDING_WEATHER_STATION (core) | | | |
| 111 | BUILDING_HZ_THAMES_BARRIER | Thames Barrier | world | pack |
| 113 | BUILDING_HZ_MAUNA_LOA_OBSERVATORY | Mauna Loa Observatory | world | pack |
| 115 | BUILDING_SVALBARD_GLOBAL_SEED_VAULT | Svalbard Global Seed Vault | world | core |
| 116 | BUILDING_HZ_DELTA_WORKS, BUILDING_HZ_AFSLUITDIJK (world), BUILDING_HZ_STORM_SURGE_BARRIER (ordinary) | | | pack |
| 117 | BUILDING_HZ_FLEVOLAND_POLDERS | Flevoland Polders | world | pack |
| 125 | BUILDING_HZ_MOSE | MOSE | world | pack |
| 144 | BUILDING_ADVANCED_FLOODWALL (ordinary), BUILDING_PLEISTOCENE_PARK (world, TECH_HZ_DE_EXTINCTION) | | | core |
| 146 | BUILDING_HZ_DIRECT_AIR_CAPTURE_PLANT, BUILDING_HZ_GIGATON_AIR_CAPTURE (world) | | | pack |
| 147 | BUILDING_HZ_L1_SUNSHADE (world, pack), BUILDING_CLIMATE_GEOENGINEERING (core), BUILDING_GREAT_GREEN_WALL (world, core), BUILDING_HZ_CIVILIAN_CLIMATE_CORPS (national, pack) | | | |
| 156-169 | BUILDING_CLIMATE_CONTROLLED_ARCOLOGY, BUILDING_REWILDERNESS (158), BUILDING_HZ_PLANETARY_WEATHER_SERVICE (world 161), BUILDING_HZ_PLANETARY_CLIMATE_OFFICE / _WATCH, BUILDING_HZ_MAMMOTH_STEPPE_RESERVE (world 169) | | | |
| no tech | BUILDING_POLLUTION_*_GLOBAL_WARMING / _OZONE_DEPLETION, BUILDING_PRESENCE_OF_VOLCANO, BUILDING_FOLKLORE_E_VOLCANO, BUILDING_HZ_FLOOD_TABLET | property / marker buildings | | |

Projects: PROJECT_HZ_MONTREAL_PROTOCOL (col 106), PROJECT_HZ_PARIS_AGREEMENT (123). Techs: TECH_HZ_QANATS (39),
TECH_HZ_STRATOSPHERIC_BALLOONING (115), TECH_HZ_REWILDING (123), TECH_HZ_CARBON_CAPTURE (146),
TECH_HZ_SOLAR_GEOENGINEERING (147), TECH_HZ_PLANETARY_SUNSHADES (170). Space sunshades: Mercury Sunshade (P2K, 170),
Venus Sunshade (pack, 170).

### B4. Candidate names checked against the live mod (`candidate_names_r13.tsv`: Types + English names; text hits)

| candidate | live item (Type, source, col) | verdict |
|---|---|---|
| Doggerland | - (mentioned in two pack pedias: Room 40, Herring Buss) | free |
| Beringia | BUILDING_HZ_BERING_STRAIT_CROSSING (pack World Wonder, col 139, a future crossing) | near (Beringia itself free) |
| Sundaland | - (Culture (Sundanese) is unrelated) | free |
| Sahul | BUILDING_HZ_SAHUL_CROSSING "The Sahul Crossing" (pack WW, col 10) | **taken** |
| Lake Agassiz | - (Louis Agassiz is a great person name) | free |
| Younger Dryas | - | free |
| Black Sea deluge | - | free |
| Storegga | - | free |
| Green Sahara | - | free |
| Mega-Chad | - | free |
| Lake Bonneville | BUILDING_BONNEVILLE_SPEEDWAY (core, salt-flat racetrack) | near (name) |
| Mammoth-bone huts of Mezhyrich | - (pedia mentions only) | free |
| Lion-man | BUILDING_HZ_LION_MAN "Lion-Man of Hohlenstein" (pack WW, col 9) | **taken** |
| Venus figurines | BUILDING_VENUS_OF_WILLENDORF (core WW, col 9) | **taken** |
| Chauvet | - (mentioned in pack folklore pedias) | free |
| Lascaux | BUILDING_LASCAUX_PAINTS (core WW, col 8), BUILDING_EFFECT_LASCAUX_CAVES | **taken** |
| Altamira | BUILDING_PC_CAVE_OF_ALTAMIRA (core WW, col 1, group "prehistoric caves") | **taken** |
| Cosquer Cave | - | free |
| Clovis | text TXT_KEY_PROMOTION_CLOVIS_POINTS only (no live Type); BUILDING_LL_BLACKWATER_DRAW (core, the Clovis type site) | near |
| Monte Verde | BUILDING_LL_MONTE_VERDE (core WW, col 13) | **taken** |
| Gobekli Tepe | BUILDING_GOBEKLI_TEPE (core WW, col 18; the player has built it) | **taken** |
| Jomon pottery | BUILDING_CULTURE_JOMON, UNIT_JOMON_HUNTING_DOGS (mod Cultures) | near |
| Nilometer | - (one pack event text) | free |
| Qanat | TECH_HZ_QANATS (39), IMPROVEMENT_HZ_QANAT / BUILD_HZ_QANAT, BUILDING_HZ_QANAT_CHANNEL, BUILDING_HZ_QANAT_OF_GONABAD (pack) | **taken** |
| Yakhchal | BUILDING_ICEHOUSE (core, 24), BUILDING_HZ_ICE_HOUSE_OF_MADRAS (pack WW, 93), event HZ_EC_E01_ICE_HOUSE_OF_TERQA | near (the word "yakhchal" is free) |
| Stepwell | BUILDING_HZ_STEPWELL (pack, 39), BUILDING_HZ_RANI_KI_VAV (pack WW, 48) | **taken** |
| Frost Fair | - | free |
| Thames Barrier | BUILDING_HZ_THAMES_BARRIER (pack WW, 111) | **taken** |
| Delta Works | BUILDING_HZ_DELTA_WORKS (pack WW, 116) | **taken** |
| Afsluitdijk | BUILDING_HZ_AFSLUITDIJK (pack WW, 116) | **taken** |
| MOSE | BUILDING_HZ_MOSE (pack WW, 125) | **taken** |
| Great Green Wall | BUILDING_GREAT_GREEN_WALL (core WW, 147) | **taken** |
| Svalbard Seed Vault | BUILDING_SVALBARD_GLOBAL_SEED_VAULT (core WW, 115) | **taken** |
| Keeling Curve | BUILDING_HZ_MAUNA_LOA_OBSERVATORY (pack WW, 113); great person Charles David Keeling (pack) | near |
| Vostok ice core | BUILDING_HZ_VOSTOK_STATION (pack WW, 109) | near |
| Tambora | - (Villa Diodati pedia mentions it) | free |
| Krakatoa | FEATURE_PLATY_KRAKATOA (core natural wonder) + BUILDING_WONDER_OF_NATURE_KRAKATOA | taken as a place; an eruption event is free |
| Thera | BUILDING_HZ_AKROTIRI (pack WW, col 27: the town on Thera) | near |
| Samalas | - | free |
| Laki | - | free |
| Year Without a Summer | - | free |
| Dust Bowl | EVENTTRIGGER_DUSTBOWL, _CONT (core), EVENTTRIGGER_HZ_EL_DUST_BOWL (pack) | **taken** |
| Little Ice Age | - (one civic pedia mention) | free |
| Medieval Warm Period | - | free |
| 4.2 kiloyear event | - | free |
| Montreal Protocol | PROJECT_HZ_MONTREAL_PROTOCOL (pack, 106) | **taken** |
| Paris Agreement | PROJECT_HZ_PARIS_AGREEMENT (pack, 123) | **taken** |
| space sunshade | BUILDING_HZ_L1_SUNSHADE (pack WW, 147), TECH_HZ_PLANETARY_SUNSHADES (170), Venus / Mercury Sunshade | **taken** |
| stratospheric aerosol | - (Stratospheric Ballooning tech, stratosphere buildings are unrelated); BUILDING_CLIMATE_GEOENGINEERING (core, 147) is the generic one | free / near |
| direct air capture | TECH_HZ_CARBON_CAPTURE (146), BUILDING_HZ_DIRECT_AIR_CAPTURE_PLANT, BUILDING_HZ_GIGATON_AIR_CAPTURE, IMPROVEMENT_HZ_CARBON_CAPTURE (pack) | **taken** |
| Pleistocene Park | BUILDING_PLEISTOCENE_PARK (core WW, 144); BUILDING_HZ_MAMMOTH_STEPPE_RESERVE (pack WW, 169) | **taken** |
| rewilding | TECH_HZ_REWILDING (123), BUILDING_REWILDERNESS (core, 158) | **taken** |

Act III's counter-play is therefore largely built already (sea barriers 111-125, seed vault, carbon capture 146,
sunshade 147, rewilding 123-169): Act III should USE these as the counter-play levers, not add new ones.

## C. Prehistoric and Ancient density, columns 1-30 (`density_col1_30_r13.tsv`; wonders `wonders_col1_30_r13.tsv`)

Live buildings / units whose latest prerequisite technology sits in the column (auto-built or zero-cost buildings
counted apart: 128; "culture" = the C2C culture buildings, iMaxGlobalInstances 1, mostly module Cultures).

| col | era | ordinary (pack) | World W. (pack) | National W. | culture | units (pack) |
|---|---|---|---|---|---|---|
| 1 | Prehist. | 53 (29) | 7 (1) | 0 | 1 | 2 |
| 2 | Prehist. | 22 | 1 (1) | 0 | 0 | 2 |
| 3 | Prehist. | 15 | 0 | 1 | 0 | 8 |
| 4 | Prehist. | 11 (1) | 2 (2) | 0 | 0 | 4 |
| 5 | Prehist. | 25 (1) | 0 | 1 | 1 | 3 |
| 6 | Prehist. | 22 (3) | 1 (1) | 0 | 0 | 0 |
| 7 | Prehist. | 23 (1) | 3 (1) | 0 | 2 | 3 |
| 8 | Prehist. | 47 (1) | 2 | 0 | 4 | 8 |
| 9 | Prehist. | 21 (2) | 5 (3) | 2 | 0 | 12 (1) |
| 10 | Prehist. | 21 (2) | 2 (1) | 1 | 5 | 12 |
| 11 | Prehist. | 17 (1) | 2 | 0 | 6 | 9 (2) |
| 12 | Prehist. | 11 (1) | 3 (1) | 0 | 1 | 1 |
| 13 | Prehist. | 8 | 6 (1) | 1 | 10 | 28 (2) |
| 14 | Prehist. | 25 (4) | 3 (3) | 1 | 1 | 7 (1) |
| 15 | Prehist. | 16 | 5 | 1 | 3 | 10 (1) |
| 16 | Prehist. | 44 | 1 | 5 | 5 | 7 (1) |
| 17 | Prehist. | 6 (1) | 2 (1) | 0 | 11 | 11 |
| 18 | Prehist. | 5 | 5 | 1 | 2 | 9 |
| 19 | Ancient | 1 | 1 (1) | 0 | 0 | 1 |
| 20 | Ancient | 17 | 5 (1) | 1 | 14 | 12 |
| 21 | Ancient | 15 (6) | 3 (1) | 1 | 18 | 4 (4) |
| 22 | Ancient | 68 (1) | 2 (2) | 0 | 17 | 9 (1) |
| 23 | Ancient | 74 (6) | 6 (5) | 0 | 2 | 13 (2) |
| 24 | Ancient | 39 (1) | 9 (2) | 2 | 32 | 37 (1) |
| 25 | Ancient | 58 (4) | 2 (2) | 3 | 25 | 29 (3) |
| 26 | Ancient | 7 (4) | 4 (4) | 0 | 0 | 0 |
| 27 | Ancient | 70 (5) | 7 (3) | 1 | 4 | 2 (2) |
| 28 | Ancient | 30 (4) | 12 (4) | 1 | 6 | 5 (1) |
| 29 | Ancient | 9 (2) | 5 (2) | 2 | 6 | 67 |
| 30 | Ancient | 14 (1) | 9 (4) | 2 | 21 | 48 (5) |
| **sum** | | **794 (81)** | **115 (47)** | **27 (4)** | **197 (12)** | **363 (27)** |

The Prehistoric columns 1-18 average 3 World Wonders each; the pack already put 47 World Wonders into 1-30. Special
groups among them: SPECIALBUILDING_GROUP_PREHISTORIC_CAVES (6), _LEGENDARY_LANDSCAPES (7), _ANCIENT_WAYS (8),
PUNK_MEGAFAUNA (1). Act I should add few wonders, each tied to the Ice-Age world (not another early tech wonder).

## D. Megafauna (`megafauna_units_r13.tsv`)

Wild animal units (no tech, spawned for the NPC animal players) with their spawn rules (`*_CIV4SpawnInfos.xml`;
lat = plot latitude, abs unless the rule says bLatitudeAbs 0; T = terrains, F = features; obs = obsolete tech):

| unit | src | spawn rules (brief) |
|---|---|---|
| UNIT_MAMMOTH | core | MAMMOTH_TERRAIN: Ice / Permafrost / Tundra, no latitude, global every 5,000 turns (scaled); BONUS1-3 spawns near mammoth resources; all obs TECH_TRIBALISM or TECH_SEDENTARY_LIFESTYLE |
| UNIT_CAVEBEAR, UNIT_CAVE_LION | core | lat 4-12, longitude from -60; obs TECH_CHIEFDOM / TECH_SEDENTARY_LIFESTYLE |
| UNIT_ELASMOTHERIUM "Giant Rhinoceros" | core | lat 8+, Savanna; obs TECH_TRIBALISM |
| UNIT_GLYPTO, UNIT_GROUNDSLOTH, UNIT_SABRETOOTH, UNIT_DIREWOLF | core | the Americas (longitude to -60); Savanna / Forest; obs Sedentary Lifestyle / Classical Lifestyle |
| UNIT_COW "Aurochs" | core | everywhere; obs TECH_RENAISSANCE_LIFESTYLE |
| UNIT_BISON, UNIT_CARIBOU, UNIT_MUSKOX (Taiga / Tundra, lat 6+), UNIT_MOA, UNIT_THYLACINE | core | no Ice-Age obsolescence |
| UNIT_HZ_IRISH_ELK | pack (round 8, WA) | lat 40-65 (bLatitudeAbs 0), Grassland / Plains / Tundra, Forest; obs TECH_AGRICULTURE |
| UNIT_HZ_WOOLLY_RHINOCEROS | pack (WA) | lat 40-75, Tundra / Permafrost / Grassland / Plains; obs TECH_SEDENTARY_LIFESTYLE |
| UNIT_HZ_DIPROTODON | pack (WA) | lat -40 to -10, longitude 60+, Grassland / Plains / Scrub + Savanna / Forest; obs TECH_CHIEFDOM |
| (no unit) | - | **no mastodon, no giant deer beyond the Irish Elk, no terror bird, no cave hyena** |

**Latitude finding.** The engine compares `CvPlot::getLatitude()` (|minutes / 60|, CvPlot.cpp 6571-6574) or
`getLatitudeRaw()` with the rule's limits (CvGame.cpp 6101-6103). In the player's save CvMap holds TopLatitude 22 /
BottomLatitude -22 (paper 1): C2C_Sol.py `edgeLatitude()` (lines 602-638) scales the grid so that Earth's pole sits at
the pole value of the installed bonus XML - the "rescaled latitude limits", pole about 14. So no plot of Earth reaches
latitude 40: **Irish Elk and Woolly Rhinoceros never spawn on the Sol map, Diprotodon only in the band -14..-10**.
Stock C2C spawns (cave bear 4-12 ...) are written for the rescaled scale. UNVERIFIED in game (no spawn log read);
an Act I that relies on these beasts must rescale the three rules (lat 40 -> about 6-9 on this scale). Act I's
colder world also widens the MAMMOTH_TERRAIN and MUSKOX spawn ground automatically (terrain-keyed).

What the player gets: hunting / subduing an animal gives a SUBDUED unit (UNIT_SUBDUED_MAMMOTH etc., all 21 of the list
above incl. the pack's three) that can build into a city: Remains - <animal>, Camp (<animal>) (TECH_TRACKING, col 8),
Herd, Zoo, Taxidermist, governor's pets, military standard; and grants Heritage (HERITAGE_FOLKLORE_MAMMOTH ...,
`XML\Civilizations\HeritageInfos.xml`) - the "Folklore - <animal>" buildings. Tamed mammoths / rhinos (col 29,
TECH_SPECIALIZATION) and mammoth riders / war mammoths (Alt_Timelines: col 18 Megafauna Domestication, 54, 67) exist.
Pack: BUILDING_HZ_MAMMOTH_IVORY_CARVER (col 9), Folklore / Remains of Irish Elk and Woolly Rhinoceros, Mammoth Steppe
Reserve (169). Core: Dig Site (Mammoth Fossils) (72), Breeding Program (Mammoth) (106), Pleistocene Park (144).
Event EVENTTRIGGER_MAMMOTH_MIGRATION (B2).

## E. Round 12 hooks this round would extend

### E1. History screen (`Assets\Python\Contrib\HzHistory.py`, 2,788 lines; HzHistoryText.py words; HzHistoryData.py tables)

- Wiring: one line `<events module="HzHistory"/>` in `Assets\Config\init.xml` (BUG creates the class), four fenced
  blocks in `Screens\CvMainInterface.py` (button), hot key Alt+Ctrl+H, SCREEN_ID 120.
- Two tabs, hard-coded: `drawTabs()` (line 2398) loops over (1 "HzHistTabLedger", 0 "HzHistTabBook"); `self.tab`
  0 / 1; `drawPage()` (2427) branches to drawBook / drawLedger; `handleInput()` (2569 ff.) maps widget names. **A
  "World" page means editing JK's file** (a third tuple in drawTabs, a branch in drawPage, a widget name in
  handleInput, a drawWorld method) - there is no tab registry another module could add to.
- Data: read when the screen opens (replay messages, cities, building years via rebuilt15's
  `getBuildingLedger`, statistics histories, SdToolKit records of rounds 8 and 11, event history), plus its own record
  in BugData table "HzHistory" (`{"v":1,"p":{player:{"civ","from","era","ev":[(turn,kind,a,b,c)],"types","evseen"}}}`,
  capped at RECORD_CAP). **Public API for other modules: `HzHistory.note(iPlayer, workType, x, y)`** (line 668; adds a
  K_WORK entry, human seats only) - a climate stage could be noted the same way with a new kind.

### E2. HzWorldwright.py (1,783 lines, batch KP) and HzWorldwrightData.py (generated by `staging\KP\_work\gen_kp.py`)

- Wiring: `<events module="HzWorldwright"/>` in init.xml; KE's story triggers call `hzWorldwrightStoryTurn` through a
  fenced wrapper in `EntryPoints\CvRandomEventInterface.py`.
- Events: BeginGameTurn, BeginPlayerTurn, BeginActivePlayerTurn, GameStart, OnLoad, buildingBuilt, projectBuilt,
  cityBuilt / Acquired / Lost / Razed, improvementBuilt / Destroyed, unitBuildImprovement, **mapWorkCompleted**
  (rebuilt15: [iBuild, iPlayer, iX, iY] after a PlotTypeChange / iRiverChannel build).
- State: ONE SdToolKit value ("Horizons", "worldwright") (pickled by BugData): work record, repair turn "rep",
  automation choices "aut" (the save shows 11 works switched for player 0), Sol process state.
- Counters + **marker buildings** (D.MARKERS, 17 BUILDING_HZ_MARK_* - city markers at a city threshold, empire markers
  in every city); granted / withdrawn idempotently by `changeHasBuilding` on recount. This is the gating tool for
  round 13 ("an epoch marker in every city while the epoch lasts"; "Ice-Age world" marker).
- The Sol process (section 5 of its header): staged terrain / feature change per body, rate per game speed, plot
  order without random numbers, at most D.SOL features / terrains per turn ({'features': 40, 'terrains': 15}),
  ONE message per stage (MESSAGE_TYPE_MAJOR_EVENT, no popup) with its first changed plot, body plots found by a
  chunked scan, a resting stage reads nothing. **This is the closest existing model for Act I's thaw stages.**
- Story pacer slot: game turn % 48 == 8 x rank + shift; shifts taken 0 (r7), 2 (r11), 3 (r12), 4 (r8); free 1, 5, 6, 7.
  Round 6's HzAtlas uses its own period / slot per story (storyTurn, line 1199).

### E3. The one-question pattern (HzGrandeur, round 11, batch LG)

An event trigger (EVENTTRIGGER_HZ_LG_SURVEYORS) whose PythonCanDo `hzGrandeurCanAsk` is True only for a human seat,
outside World Builder, once the precondition holds and no other round's question takes the turn; its two events are
the answers (`canSend` / `doSend` / `doDecline`, help text `getAskHelp`); the answer goes into the SdToolKit record;
"not now" = never again; no human seat = the default without asking. A three-answer question (Living / Gentle /
Still) = three events on one trigger. Its pulse trigger (EVENTTRIGGER_HZ_LG_PULSE, iWeight -1, PythonCanDo always False)
is how a module gets a per-player doTurn call without a popup.

### E4. Earthworks builds a sea-level act could reuse (`builds_r13.py`; engine rebuilt15 tags)

| build | col | tech | change |
|---|---|---|---|
| BUILD_HZ_DIG_CHANNEL | 27 | TECH_IRRIGATION | iRiverChannel 1 |
| BUILD_HZ_FLOOD_RESERVOIR | 34 | TECH_HZ_EARTHEN_DAMS | PlotTypeChange PLOT_OCEAN, TERRAIN_LAKE_SHORE |
| BUILD_HZ_EMPOLDER | 52 | TECH_HZ_DIKES_AND_SLUICES | PLOT_LAND, TERRAIN_MARSH (water -> land) |
| BUILD_HZ_LAND_FILL "Hydraulic Fill" | 81 | TECH_HZ_STEAM_DREDGING | PLOT_LAND, TERRAIN_PLAINS |
| BUILD_HZ_CUT_AND_FILL | 101 | TECH_HZ_SOIL_MECHANICS | PLOT_LAND (levelling) |
| BUILD_HZ_GREEN_THE_DESERT | 108 | TECH_HZ_DESERT_RECLAMATION | TERRAIN_SCRUB |
| BUILD_HZ_THAW_GROUND / SOW_LICHEN / ROOF_A_VALE | 162-168 | | Sol features |

Sea-capable pack builders: UNIT_HZ_URINATORES (41), UNIT_HZ_MUD_MILL (60), UNIT_HZ_BUCKET_DREDGER (85),
UNIT_HZ_SUCTION_DREDGER (101, 16 builds), UNIT_HZ_GADITAN_HIPPOS (33). Polder improvement IMPROVEMENT_HZ_POLDER
(TECH_HZ_DIKES_AND_SLUICES). Empolder / Hydraulic Fill are the natural counter-play to a drowning shelf.

### E5. Pack Python modules (all in `Assets\Python\Contrib`)

| module | round / batch | how it is called | state |
|---|---|---|---|
| HzAtlas.py | 6 / AY | CvRandomEventInterface wrappers (canDoNewVolcano guard, Great Survey, story pacer) via apply_core_patch_ay | none found (no SdToolKit value) |
| HzTapestry.py | 7 / TX | wrappers (Old Books, Prospectors, story pacer) | none found |
| HzCrescendo.py (+Data) | 8 / DA | pulse trigger EVENTTRIGGER_HZ_DA_PULSE, story pacer (wrappers_DA.py) | SdToolKit ("Horizons", "crescendo") |
| HzFirmament.py | 9 / BA | wrappers (Lodes survey) | none found |
| HzGrandeur.py (+Data) | 11 / LG | pulse EVENTTRIGGER_HZ_LG_PULSE, stories, the Surveyors question | SdToolKit ("Horizons", "grandeur") |
| HzWorldwright.py (+Data) | 12 / KP | BUG events module (init.xml) + story wrapper | SdToolKit ("Horizons", "worldwright") |
| HzHistory.py (+Text, +Data) | 12 / JK | BUG events module (init.xml) + 4 blocks in CvMainInterface.py | BugData table "HzHistory" |

All are Python 2.4, defensive (each hook catches its own exceptions, logs the first failure), and never use
CyGame.setScriptData. The save's script data shows the keys "Horizons" -> Global -> worldwright / crescendo /
grandeur and "HzHistory" (paper 1, `_work_census\out\save.json`).

## F. The pipeline and what round 13 needs from it (from `HZ\tools\R12_TOOLS.md`; no edits made)

- **Batch codes.** Used: 229 (staging folders, integrate BATCHES rounds 1-10, BATCHES_R11.tsv, BATCHES_R12.tsv, batch
  tables; `_work_census\codes.py`, `out\codes.txt`). Proposed, all free:
  DT = round-13 core Python (climate engine, Act I-III state), DM = map-script change (C2C_Sol), DX = round-13 guide
  pages; Act I: FD FE FF FG FH FI FJ FK (F family holds only FA FB FC FW); Act II: YA YB YC YD YF YG YH YJ (Y: YE YP YS);
  Act III: NC ND NE NF NG NH NI NJ (N: NA NB NS NT NV). Further free: K family KC KD KF-KO KQ KR KU-KW, Q, V, W, X ...
- **Python modules.** A pack Python file is registered in the round's `PACK_FILES` (round 12: `tools\hz_r12.py`,
  owner batch per file); staged as `staging\<B>\Python\<path>` or `staging\<B>\Assets\<path>` (not both); install
  copies it without a backup, `remove` / `uninstall` delete it. Wiring into the game is a tools-side core-patch script
  per batch (`TOOL_PATCHES`, `check | apply | revert --root R`, fenced blocks, anchors exactly once, line ends kept,
  `*.pre-horizons.bak` rule): the init.xml `<events module=.../>` line (after WoodlandCycle and after any other
  horizons block) and wrappers appended to `EntryPoints\CvRandomEventInterface.py` in a fixed order ("crescendo,
  firmament, grandeur, worldwright, tapestry, atlas"). `EXTRA_WATCH` lists files outside Assets\Python a script
  changes (Config\init.xml, XML\Schema ...). Uninstall reverts round-12 core patches by their scripts BEFORE restoring
  the `.bak` files.
- **Map script.** `assemble.py map=v3` (default since round 6) copies `HZ\mapfix\<which>\C2C_Sol.py` into
  `final\PrivateMaps`; `integrate.py install` -> `install_map()` (integrate.py 2163-2174) copies it over the live
  `PrivateMaps\C2C_Sol.py`, making `C2C_Sol.py.pre-horizons.bak` only if none exists (today's .bak = the original
  10,131-byte script of 2026-07-12; the live file = `mapfix\v3` byte for byte, sha1 f0e06824...). `uninstall` restores
  every `.bak` under Assets and PrivateMaps (3276). `remove <batches>` never touches the map script. `check` prints
  `map script: same / CHANGE / new`.
- **What the tools must be taught for round 13 (list, no edits):**
  1. A round-13 registry (`content\r13\BATCHES_R13.tsv` + `tools\hz_r13.py`): codes, acts, PACK_FILES of the new
     modules, TOOL_PATCHES (init.xml line, CvRandomEventInterface wrappers for the climate question and story pacer),
     the cut-off column (decision pending; paper 1 proposes 34).
  2. `integrate.py`: R13 batches; remove-order rules (round 12 cannot go while 13 is in, as rounds 9-12 do); acts
     installable one by one.
  3. **Map script per act**: a `mapfix\v4` (Ice-Age start, Act I) chosen by assemble only when Act I is gathered;
     `remove` of the Act I map batch must put `mapfix\v3` back (today only uninstall reverts, and to the July
     original); `check` should name which version is live.
  4. `validate_r13.py`: new terrain / feature art-define checks (TerrainArtInfo textures exist, LayerOrder), marker
     gating (every Act I item requires the Ice-Age marker; every epoch item its epoch marker), the nothing-before-the-
     save rule against the new cut-off, name clash list from `candidate_names_r13.tsv`, R12-PY / HOOK rules extended
     to the round-13 wrappers, story slot uniqueness (free residues 1, 5, 6, 7).
  5. `names_r13.py` with this census's no-duplicates list (section B4).
  6. `test_stage.py`: a map-changing Python module needs a plot fingerprint (terrain / feature / plot type per plot)
     before and after a stage, and `remove` must restore a test game's map? (UNVERIFIED need: a stage changes only the
     install, not saves; the bench game would carry the changed map.)
  7. HzHistory.py is JK's file: a "World" tab is a new version of a pack file (an owner change or a JK revision), or a
     small tab hook added to it once.
  8. The core global-warming event (B1): if Act III replaces it, a core patch of `CvRandomEventInterface.doGlobalWarming`
     or of EVENTTRIGGER_GLOBALWARMING (merge entry, weight 0 / iNumBuildingsGlobal) - another TOOL_PATCH or module XML.

## UNVERIFIED / open

- Whether the pack's Irish Elk / Woolly Rhinoceros have ever spawned in the player's game (needs a unit census of a
  save: CvUnit types per NPC player; not done - the save tools can read units if needed).
- Whether a module terrain re-using another terrain's textures draws cleanly (picture run).
- Feature columns `appearance` / `growth` and the later ones in `features_r13.tsv` are raw XML values; I did not
  check every tag name against the schema (iWarmingDefense etc. are not used by this paper's conclusions).
- Keyword search (B2, B3) can miss items whose Type and name share no keyword (e.g. a drought story named after a
  person); the candidate check searched Types, English names AND all English game text.
