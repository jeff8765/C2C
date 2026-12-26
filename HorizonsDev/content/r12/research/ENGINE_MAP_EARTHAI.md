# Round 12 "Worldwright" - engine map EARTHAI: what the live mod has for changing the map, and how the AI copes

Author: research agent `r12-eng-earthai`, 2026-12-01. Read only; nothing built, nothing run, nothing under `Assets` touched.
Companion paper: `ENGINE_MAP_EARTH.md` (agent `r12-eng-earth`: rivers, plot-type changes, canals - the mechanics). This
paper owns (1) the census of everything that changes terrain / features today and (2) the AI side of map works.

**Source trees - read this first.**
- `S14` = `C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\c6da7ce4-0fa7-499f-a4cf-8a8d5673dea4\scratchpad\c2cbuild8core\Sources`
  - the build copy from which `rebuilt14` was built (`engine\dll\rebuilt13\RECIPE.txt`, `rebuilt11\RECIPE.txt`: "incremental in
  scratchpad c2cbuild8core"; it contains the round-10 layer code and the rebuilt14 marker "Horizons trait reset calls", and
  NOT rebuilt12's "stranded memory" - exactly the installed state). **All line numbers below are S14 unless marked.**
- `HZ\engine\c2c\Sources` (what `AGENT_RULES_R12.md` calls "the engine source of the DLL the game runs") is NOT that: it
  holds rounds 1-7 only (no `isBuildAdditive`, no trait-reset calls; `engine\NOTES_REBUILT7.md` section 0 says so). Every
  later engine change lives only in the scratchpad copy of another session plus the `apply_*.py` scripts. **Risk for the
  round:** that scratchpad can be cleaned; Stage 4 should first re-create a durable rebuilt14 tree from the recipes
  (rebuilt7 tree + `apply_patches8*` + 9save + 10pack + 11march + 13culture + 14traits) and diff it against S14.
- `PY` = `<mod>\Assets\Python`, `XML` = `<mod>\Assets\XML`, `MOD` = `<mod>\Assets\Modules`.
- Scripts and raw tables: `R12\research\_work_earthai\` (`census.py` -> `..\terraform_builds.tsv`, `terrains.tsv`,
  `features.tsv`; `blds.py` -> `bld_terrain.tsv`; `compet.py`, `wt.py`, `comments.py`). They use the survey loader
  `HZ\survey\c2c_model.py` (MLF-aware module order) with one fix: unit `<Builds>` lists are merged as a UNION over all
  module entries, as the DLL does (`CvUnitInfo.cpp:5334` `CopyNonDefaultsFromVector`), not replaced.
- Round 8 already mapped part of this ground (`content\r8\ENGINE_FACTS_R8_WORLD.md` Q1-Q3, line numbers of the rebuilt7
  tree). I re-read every claim I reuse in S14 and say where round 8 is now out of date.

---------------------------------------------------------------------------------------------------------------------------

## Summary (one screen)

1. **47 live map-changing builds**: 18 with `TerrainChange` (11 Earth "Weather Control" builds, Mars, Moon, 5 dead deep-space
   ones), 12 with `FeatureChange` (4 plantings, 6 reef lighthouse / beacon builds, asteroid, dead galaxy), 1 Python feature
   build (Grow Forest), 10 remove-only builds (vegetation, swamp, rock, fallout, ice, smog), plus 6 improvements whose
   names overlap Act I (Hydro Dam, Polder, Qanat, Terraces, paraterraformed asteroid, terraformed planet - real
   improvements, no map change). 6 are dead (`bDisable` techs). No commented-out terraform content exists.
2. **A terrain / feature build is an improvement build in disguise**: legality comes from a placeholder improvement
   (`canHaveImprovement`), completion skips placing it and calls `setTerrainType` / `setFeatureType`
   (`CvPlot.cpp:11335-11389`). The improvement already on the plot survives; nothing re-tests it.
3. **The AI cannot see what such a build does.** `CvCityAI::AI_findBestImprovementForPlot` (`CvCityAI.cpp:10169-10347`)
   values the placeholder as "current nature yield + 0" (as if an empty improvement were placed and the terrain stayed).
   On every terrain where a terraform build is legal, 10-33 real improvements with positive yields are legal too
   (`compet.py`), so in practice the AI and automated workers never choose one, and if they did it would be by accident
   (ties) and could downgrade land (Lush->Plains, Salt Flats->Dunes). No other AI routine (bonus, irrigation, sea, routes)
   can reach these builds; `AI_betterPlotBuild`'s "clear the feature first" swap can, in edge cases (2.1.4). No Python
   is in the loop (`canBuildFromPython` short-circuit; `CvGameUtils.canBuild` only handles `BUILD_BONUS_*`).
4. **Sol side today: only two builds ever change a Sol plot** (Mars -> `TERRAIN_GREEN_MARS`, Moon -> `TERRAIN_GREEN_MOON`,
   by hand, one plot per worker job, late Galactic). The P2K "Terraformed <body>" wonders and their `BUILDING_EFFECT_*`
   free buildings change NOTHING on the map (yields / research / pollution in the body's cities only). Round 8's 9
   "living worlds" improvements and 11 buildings need the green terrains; the Garden victory counts Green Mars plots.
5. **Terrain gates of space buildings**: `PrereqOrTerrain` / `PrereqAndTerrain` = any plot of the city's radius owned by
   the city's team (`CvCity::isValidTerrainForBuildings`, `CvCity.cpp:20273-20362`), construction-only (and free
   buildings); map category = the CITY PLOT's terrain only (`isValidBuildingLocation`, `:18399`). No live building needs a
   Martian terrain; Moon: 1 needs Rille, 1 Mare; Venus: 1 needs any Venus terrain; 6 need Green Mars, 5 Green Moon.
6. **Features are the safe carrier for staged terraforming** (no save trap, any terrain the feature lists, yields add,
   improvements stay unless `bNoImprovement`); the engine's own spread (`doFeature`) only reaches UNIMPROVED plots and is
   negligible at Snail speed; Python placement (live precedent: `WoodlandCycle.py`, every turn, Earth-wide) is the tool.
7. **Sea workers and land/water builds: a crash today.** Any build that flips a plot between land and water ends in
   `setPlotType` -> `erase()` which kills every unit on the plot with immediate deletion (`CvPlot.cpp:583-601`,
   `CvUnit.cpp:1746`) - including the builder, whose `CvUnit::build` then touches freed memory (`CvUnit.cpp:11208-11210`).
   A polder / reservoir needs an engine path that moves units off first (2.4).
8. **Proposed AI work** (sized in "What I would build"): one map-work valuation hook in `AI_findBestImprovementForPlot`
   (~200 C++ lines) that forecasts the TARGET terrain / feature / river for the plot and its neighbours, with a value
   threshold, a static potential (Phi = the terrain's base-yield sum, so AI terraforming can never cycle), hard vetoes
   against wrecking land; a deferred land / water flip plus the sea-worker local-plot fix (~50 lines); and automation of
   the new builds OFF by default for the human (the per-build switch already exists in the BUG "Automations" tab).

---------------------------------------------------------------------------------------------------------------------------

## PART 1 - What the live mod has for changing the map

### 1.1 Census of map-changing builds

Full table: `R12\research\terraform_builds.tsv` (47 rows; columns: build, kind, to, removes, tech, gridx, era, obsolete,
iTime, iCost (= GOLD cost, `CvPlayer::getBuildCost` `CvPlayer.cpp:7721`), bKill, placeholder improvement, its tech, its
yields, valid terrains / features (= where the build is legal), flags, map categories, live units, dead units, dead
reason, defining file, English name). Files scanned: core `XML\Units\CIV4BuildInfos.xml` and every `*_CIV4BuildInfos.xml` of
the MLF-enabled module folders (Cultures, Pepper2000, 10 Horizons files incl. `zDepend_Horizons_GS`, NotSoGood
AnimalPlacing). Disabled module folders (zWIP, P2K_Multimaps_Test, Bad_Karma, the Alt_Timelines "punk" folders) hold no
TerrainChange / FeatureChange build (grep). No terraform build or placeholder is commented out (`comments.py`: the only
comment hits are the format notes at the top of `CIV4BuildInfos.xml` and the Grow Forest notes).

Grid column = `iGridX` of the merged tech; era as in `CIV4TechInfos.xml`. "Units" lists the live carriers (union of
`<Builds>` over all module entries; dead = unit tech disabled or cost -1).

**A. Terrain changes (`TerrainChange`)**

| build | from (placeholder's `TerrainMakesValids`) -> to | tech (col, era) | time / gold | carriers |
|---|---|---|---|---|
| TERRAFORM_LUSH | Grassland, Muddy -> Lush | Weather Control (161, Transhuman) | 2500 / 700 | Worker Android, HZ Utility Fog Crew, HZ Nanofactory Crew |
| TERRAFORM_GRASS | Plains -> Grassland | same | 2500 / 700 | same |
| TERRAFORM_PLAINS | Lush, Grassland, Scrub, Taiga, Rocky -> Plains | same | 2500 / 700 | same |
| TERRAFORM_ROCKY | Plains, Barren, Jagged -> Rocky | same | 3000 / 700 | same |
| TERRAFORM_MUDDY | Marsh -> Muddy | same | 2500 / 700 | same |
| TERRAFORM_TAIGA / TUNDRA / PERMAFROST | Tundra -> Taiga; Permafrost -> Tundra; Ice -> Permafrost | same | 3000 / 700 | same |
| TERRAFORM_SCRUB / DESERT / DUNES | Desert, Badland -> Scrub; Dunes -> Desert; Salt Flats -> Dunes | same | 3000 / 700 | same |
| TERRAFORM_MOON | 5 lunar terrains -> GREEN_MOON | Lunar Terraforming (171, Galactic) | 2500 / 30 | Lunar Worker, HZ Telerobotic Rover |
| TERRAFORM_MARS | 7 Martian terrains -> GREEN_MARS | Planetary Terraforming (169, Galactic) | 2500 / 30 | Martian Worker |
| TERRAFORM_NEUTRON_STAR, _HYPERSPACE, _PAST, _FUTURE, _BRANESPACE | deep-space terrains | `bDisable` techs (143-152) | | **dead** |

All 11 Earth builds also REMOVE forests, jungle, swamp, bamboo, rock formations, ruins ... (their `FeatureStructs` with
`bRemove`, tech-gated per feature). They form cycles: Grass <-> Plains, Plains <-> Rocky, Grass -> Lush -> Plains -> Grass
(important for any future AI valuation, 2.3.2). Round 8's table (ENGINE_FACTS_R8_WORLD Q2: "UNIT_WORKER_ANDROID only",
"Weather Control column 119", "Stellar") is out of date: the endgame rework moved the columns and round 11 added Horizons
carriers.

**B. Feature changes (`FeatureChange`)**

| build | to | legal on | tech (col, era) | time / gold | carriers |
|---|---|---|---|---|---|
| YOUNG_FOREST | Young Forest (removes jungle, bamboo, swamp, grass, savanna ...) | 8 Earth land terrains | Guilds (51, Medieval) | 1000 / 30 | Park Ranger, Ecologist, work animals, industrial / modern workers, Horizons crews ... |
| PLANT_BAMBOO / PLANT_SAVANNA / PLANT_JUNGLE | Bamboo / Savanna / Jungle (remove forests too) | 6-7 Earth terrains | Ecology (106, Atomic) | 2000-3000 / 30 | same family |
| BEACON_CORAL / _REEF / _GREAT_BARRIER_REEF | reef -> reef-with-beacon feature | the reef feature (water) | Sailing (22, Ancient), obsolete at Engineering | 600 / 10-15 | work boats |
| LIGHTHOUSE_CORAL / _REEF / _GREAT_BARRIER_REEF | reef(-beacon) -> reef-with-lighthouse | the reef features | Engineering (48, Medieval) | 200 / 20-25 | Horizons boats, modern work boat |
| PLACE_ASTEROID | FEATURE_ASTEROIDS | cislunar / inner / outer / TNO space | Asteroid Belt Probes (132, Information) | 2500 / 30 | captured asteroid / comet units |
| PLACE_GALAXY | FEATURE_GALAXY | Local Group, Virgo | Galactiforming (`bDisable`) | | **dead** |

**C. Python feature build**: BUILD_GROW_FOREST (Ecology) places the real improvement IMPROVEMENT_GROW_FOREST (fake yield
0/1/0, valid only on a Young Forest), and `CvEventManager.onImprovementBuilt` (`PY\CvEventManager.py:1196-1220`) removes it
at once and sets a mature forest whose variety depends on terrain / latitude. The only map-changing build that runs Python.

**D. Remove-only builds** (no improvement, no route; they only clear a feature): BURN_VEGETATION (Slash and Burn, 12),
REMOVE_VEGETATION (Bronze Working, 30), DRAIN_SWAMP (Canal Systems, 41), REMOVE_ROCK_FORMATION (Explosives, 69),
SCRUB_FALLOUT (Ecology, 106), CLEAR_FALLOUT_FAST (Ecological Engineering, 125), SANITIZE (smog, Gene Manipulation, 121),
RECLAIM_LAND (all vegetation / swamp / rock, Industrial Ecology, 131), BREAK_ICE (sea ice; carrier only the Construct Ship)
and BREAK_ICE_KILL (Combustion, work boats).

**E. Names that overlap Act I** (real improvements, no map change; listed so that Act I does not duplicate them):
IMPROVEMENT_HYDRO_DAM (Hydroelectricity, riverside flatland, 0/9/4), IMPROVEMENT_HZ_POLDER (batch WN, Coastal Engineering
col. 116, on MARSH, 3/0/1, carries irrigation), IMPROVEMENT_HZ_QANAT (col. 39), IMPROVEMENT_HZ_TERRACES (hills, col. 28),
IMPROVEMENT_PARATERRAFORMED_ASTEROID (10/3/3), IMPROVEMENT_TERRAFORMED_PLANET (20/0/1). An Act-I "polder" that turns
water into land needs another name (e.g. "Reclaimed Land", "Dike") or must become the next stage of the live Polder.

**Player options that touch these builds** (`PY\Afforess\ANewDawnSettings.py:252-259, 317-318`, `Config\RoMSettings.xml:175-179`):
"Allow Terraforming" and "Reforestation" (both default on) call `CvBuildInfo::setDisabled` on TERRAFORM_GRASS / PLAINS /
TUNDRA and on YOUNG_FOREST / PLANT_JUNGLE. That flag is on the shared INFO object and is tested in `CvPlayer::canBuild`
(`CvPlayer.cpp:7643`), so switching it off disables the build for every player, AI included. It is re-applied from the
option at game start / load (`:317-318`). Not a per-player switch - Act I should not copy this pattern.

### 1.2 How a terrain / feature build works in the engine

- **Legality** (`CvPlot::canBuild`, `CvPlot.cpp:3317` ff.): the build's placeholder improvement must pass
  `canHaveImprovement` (`:2958`: terrain list, `bHillsMakesValid`, flatlands, water / peak rules, map category, tech of the
  placeholder, `bOutsideBorders` for unowned plots); then `TerrainChange` refuses a plot that already has the target
  terrain (`:3533-3542`) and `FeatureChange` a plot that already has the target feature or whose map category does not
  match the feature's (`:3544-3553`). Tech, gold, obsolete tech and `isDisabled` are in `CvPlayer::canBuild`
  (`CvPlayer.cpp:7632-7716`); per-unit `hasBuild`, the automation lists and domain in `CvUnit::canBuild`
  (`CvUnit.cpp:11146-11176`).
- **Completion** (`CvPlot::changeBuildProgress`, `:11195` ff.): the placeholder is NOT placed when the build has a
  TerrainChange or FeatureChange (`:11335-11341`); a removable feature is cleared (`plotFeatureRemoved` event, feature
  production to the nearest city); then `setTerrainType(target)` / `setFeatureType(target)` (`:11378-11389`). The build
  never touches the plot's improvement, complementary layers, bonus or route.
- **`setTerrainType`** (`:7021-7067`): base-yield delta -> `updateYield` -> working city's totals and its re-assign flag;
  `updatePlotGroup()` for every alive player (`:7051`, `:10177-10197`); movement hash; `RebuildPlot` graphics if asked
  (both flags default to true, `CvPlot.h:701`; the build completion and the Python calls seen pass true); **if the new terrain's water flag differs from the plot's,
  `setPlotType` is called (`:7061-7064`) -> `erase()` (see 2.4)**. No event to Python, no re-test of improvement / bonus /
  feature validity (round 8 Q2, confirmed in S14).
- **`setFeatureType`** (`:7085-7234`): sight update if see-through differs, upgrade cache reset, yield delta (incl. river
  yield change), `updateFeatureSymbol` (graphics), health / happiness of every city whose 37-plot square holds the plot
  (`:7194-7206`), and ONLY when the plot ends with NO feature: drops a primary improvement that `bRequiresFeature`
  (`:7209-7215`) and round 10's `removeInvalidComplementaries` (`:7216-7219`). Replacing feature A by feature B keeps every
  improvement, even one valid only through `FeatureMakesValid` A.
- **UI**: only the action help knows the target: `CvDLLWidgetData.cpp:2705-2755` adds the target feature's / terrain's
  yields to the forecast and suppresses "improvement will be destroyed" lines (`:2977, 2984`).

### 1.3 Which entries are dead

| dead | why |
|---|---|
| TERRAFORM_NEUTRON_STAR, _HYPERSPACE, _PAST, _FUTURE, _BRANESPACE, PLACE_GALAXY | prerequisite tech `bDisable` (endgame redesign); also no live carrier for four of them |
| units UNIT_INTERSTELLAR_WORKER, UNIT_CHRONOFORM_SHIP | disabled techs |
| (none) | no TECH_DUMMY terraform build; nothing commented out |

Everything else in the TSV is reachable. Note the gates: Earth terraforming at column 161, Mars 169, Moon 171 - all far
beyond today's techs of the running game (SAVE_FRONTIER_R12 proposes cut-off column 34; these builds are already live
content either way, so Act I may rely on them without breaking rule 14).

### 1.4 The Sol side

**Terrains of each body as C2C_Sol revision 3 places them** (`<mod>\PrivateMaps\C2C_Sol.py`, byte-identical to
`HZ\mapfix\v3\C2C_Sol.py`; mixes at `:757-777`, single terrains `:778-783`, Martian caps `:832-840`, methane seas
`:856-859`, belt rocks / KBO pairs `:861-881`). Yields food / production / commerce from the merged TerrainInfos
(`_work_earthai\terrains.tsv`).

| body | terrain(s) as placed (share of the body's non-cap plots) | yields | map category |
|---|---|---|---|
| Moon | Lunar Regolith 35, Mare 25, Highland 20, Rille 12, Dome 8 | 0/0/2 each | LUNAR |
| Venus | Venus 40, Venus Lowlands 30, Venus Highlands 30 | 0/0/2 | VENUSIAN |
| Mars | polar caps = Martian Ice; rest: Plains 32, Barren 28, Rocky 14, Permafrost 14, Desert 7, Dunes 5 | 0/0/2 | MARTIAN |
| Mercury, Jupiter, Saturn, Uranus, Neptune, Io, Europa, Ganymede, Callisto, Enceladus, Umbriel, Triton | one terrain each | 0/0/2 | SOLAR_SYSTEM + JOVIAN |
| Titan | Titan + Methane Ocean (water) plots | 0/0/2 | TITANIC (+AQUATIC for the ocean) |
| Sun | Sun (impassable) | 0/0/2 | SOLAR_SYSTEM + PLASMA |
| belt rocks / KBO | Asteroid Surface / Kuiper Belt Object | 0/0/2 | SOLAR_SYSTEM + JOVIAN |
| background | Orbit (impassable), Cislunar Space, Inner / Outer Solar System, Transneptunian Space | 0/0/1 | CISLUNAR / SOLAR_SYSTEM |
| (terraformed, none on a new map) | GREEN_MARS, GREEN_MOON | **1/0/2** | MARTIAN / LUNAR |

`bFound` is off on Martian Ice / Desert / Dunes (cities cannot stand there). All space bodies are flat land except the
methane seas. The player's running game is a Giant C2C_Sol game (DECISIONS_R12 section 3); round 8's plot counts were
for an older WorldBuilder map ("SM - Snofru Large02_V3") and do not apply. The exact body sizes of the save are
CENSUS_R12 / SAVE_FRONTIER_R12's subject.

**What exists for terraforming Sol bodies today** (all read in live XML / Python):

| content | what it does | how a player gets it | changes the MAP? |
|---|---|---|---|
| BUILD_TERRAFORM_MARS / _MOON | one plot -> GREEN_MARS / GREEN_MOON (+1 food) | Martian Worker (needs a Martian Factory) / Lunar Worker or HZ Telerobotic Rover, cols 169 / 171 | **yes, one plot per job** |
| `TERRAIN_GREEN_MARS`, `TERRAIN_GREEN_MOON` (P2K) | 1/0/2, same map category as the body, art = Earth grassland define | only through the two builds | - |
| BUILDING_TERRAFORMED_MARS (P2K wonder, 1 per game, cost 27,966) | +100 research in its city; FreeBuilding BUILDING_EFFECT_TERRAFORMED_MARS; needs Martian Arcology in the city and 13 Martian buildings empire-wide (`PrereqAmountBuildings`) | Planetary Terraforming | **no** |
| BUILDING_EFFECT_TERRAFORMED_MARS / _LUNA / _VENUS | free building in every city of the owner whose CITY PLOT is of the body's category (map-category check in `isValidBuildingLocation` also guards free buildings, `CvCity.cpp:14793`, `:18399`): Mars = +20 food, +100 gold, +200 research, +10 culture, -50 air and water pollution per turn | via the matching Terraformed wonder | **no** |
| BUILDING_TERRAFORMED_<17 bodies> (P2K) | the same pattern per body | Lunar / Planetary / Jovian Terraforming | **no** |
| FB12: BUILDING_FB12_TERRAFORMING_EXCHANGE, _PARATERRAFORMED_SHELL (FutureBuildings12, CISLUNAR cities) | ordinary late buildings | Planetary Terraforming / Paraterraforming | **no** |
| BUILDING_SELENE_TERRAFORMING_DIRECTORATE (FB2, Earth), BUILDING_HZ_TERRAFORMERS_ICE_WHARF (Horizons BZ) | buildings | Lunar Terraforming | **no** |
| round 8 batch WT (`Horizons_WT_*`): 9 improvements valid ONLY on GREEN_MARS / GREEN_MOON (Pioneer Crust -> Tundra Meadow -> Boreal Woodland, Open Sky Fields -> Steppe Farmstead, Crater Lake, Open Air Township, Frost-Hardy Orchard, Regolith Gardens; 2/0/3 up to 21/3/5); their 8 builds were merged onto UNIT_MARTIAN_WORKER (`zDepend_Horizons_*_CIV4UnitInfos.xml`) | improvements | cols 169-176 | no (they need green land first) |
| buildings with `PrereqOrTerrain` GREEN_MARS (6: Martian Grazing Range, Succession Survey Station, Jezero Succession Reserve, Biocrust Inoculum Works, Topsoil Composting Yards, Open Air Promenade) / GREEN_MOON (5) | need one green plot in the city radius | | no |
| Garden victory step 3 "The Greening of Mars" (`PY\Contrib\HzCrescendo.py:309-357`, data `HzCrescendoData.py:125-138`) | the team must own >= max(12, a quarter of all Martian land plots) GREEN_MARS plots | | reads the map |
| PROJECT_EDEN_PROJECT (core, Weather Control) | `PY\CvEventManager.py:1888-1941`: ONE pass over the 100 x 100 square around the city, every plot of the team: plains / marsh / desert -> grassland or plains, taiga -> plains, tundra -> taiga, permafrost -> tundra, ice -> permafrost (`setTerrainType(t, 1, 1)`), forest on unimproved grassland | the project | yes, Earth only - the live precedent for hundreds of terrain changes in one turn |

So on Sol bodies the map changes today only plot by plot by hand, very late, and only Mars and the Moon. The AI never
does it (2.1). Consequence for Act I: **"terraform Mars in visible stages" must build on GREEN_MARS** (the Garden
victory, 6 buildings, 9 improvements and the AI-facing Terraformed wonders all key on it). Two hard couplings to respect:
- `HzCrescendo._greenCounts` treats any plot whose terrain is not in `MARS_TERRAINS` as a sign the cached Martian plot list
  is stale and rescans the whole map (`:309-339`). A NEW Martian intermediate terrain (e.g. "Lichen Mars") must be added to
  `HzCrescendoData.MARS_TERRAINS` (`:125-134`) or the Garden count rescans the whole map (40,000 plots) once per turn, and
  such plots would never count as green. Features on Martian terrain avoid this entirely.
- A new terrain type in a save is the round-8 save trap (ENGINE_FACTS_R8_WORLD Q3 (a2): `CvPlot::read` refuses a missing
  terrain class). Features of a module are remapped / tolerated like other infos (not re-verified here - UNVERIFIED).

**How space buildings are gated on terrain - what a terrain change on a body locks or unlocks**

- `PrereqOrTerrain` / `PrereqAndTerrain`: `CvCity::isValidTerrainForBuildings` (`CvCity.cpp:20273-20362`) loops
  `plots()` = the city's current radius (`CvCity.h:164-165`, `getNumCityPlots()`), counting only plots whose team is the
  city's team (`:20295`, `:20329`). OR-list: one matching plot is enough; AND-list: every listed terrain must be present.
  Hills / peak are special-cased. Called only from `isValidBuildingLocation` (`:18370-18400`), which is called by
  `canConstructInternal` (`:2696`) and `setFreeBuilding` (`:14793`). **Construction-only**: `checkBuildings` never re-tests
  it (round 8 Q2; in S14 the function has no other caller - grep). A terrain change never switches a built building off;
  it can block building it again (after loss / rebuild) and can block a FREE building granted later.
- Map category of a building: the CITY PLOT's terrain only (`isMapCategory(*plot(), kBuilding)`, `:18399`). Changing a
  Martian city plot to GREEN_MARS keeps MARTIAN, so nothing changes; a terrain of another category on the city plot
  would lock out all 173 Martian-keyed buildings for new construction.
- Live counts (`_work_earthai\bld_terrain.tsv`, merged XML, live entries): **no building requires any Martian terrain**;
  Moon: BUILDING_HZ_LUNAR_ARK (Rille), BUILDING_HZ_TRANQUILLITY_HELIUM_WORKS (Mare); Venus: BUILDING_HZ_VENUS_SPIN_WORKS
  (any of the three Venus terrains); GREEN_MARS 6, GREEN_MOON 5 (they UNLOCK when greening starts); the giants, their moons,
  Mercury (24), KBO (33), asteroid surface (23) carry many - **never change those bodies' terrain**; give them features.
- Rule for Act I's Sol stages: change Mars and the Moon only to GREEN_* (or keep their terrain and add features), keep at
  least one Rille and one Mare plot in each lunar city radius that needs them, never touch Venus terrain if a city lacks
  the Spin Works yet (or use features on Venus).

### 1.5 Features as the carrier for staged terraforming

Facts (S14):
- **Yields**: a feature's `YieldChanges` (+ `RiverYieldChanges` on river plots) add to the plot's base yield
  (`setFeatureType :7163-7185`); `calculateNatureYield(..., bIgnoreFeature)` subtracts them when a build would remove the
  feature (`:9478-9512`). Health / happiness per city in range (`:7194-7206`).
- **Which terrain**: `canHaveFeature` (`:5480-5515`) requires the feature's `TerrainBooleans` to list the terrain
  (`feature.isTerrain`), no peak, no existing feature (unless asked), and an improvement / complementary layer on the plot
  must list the feature in `FeatureMakesValids`; plus the feature's own flags (no city, no bonus, flatlands, coast, river,
  no-adjacent). `setFeatureType` itself checks NOTHING (Python and the completion code can place any feature anywhere).
  Feature `MapCategoryTypes` are tested only for `FeatureChange` builds (`:3548`) and not by `canHaveFeature`.
- **Improvements under a feature**: a feature without `bNoImprovement` leaves every improvement valid
  (`canHaveImprovement :2979`); with `bNoImprovement`, an improvement needs the feature in its `FeatureMakesValids`.
  A feature that replaces another keeps all improvements (1.2). Removing a feature (to NO_FEATURE) drops a primary that
  `bRequiresFeature` and complementary layers that became invalid (`:7208-7220`).
- **Round 10 layers**: a complementary layer blocks native feature growth unless every layer lists the feature
  (`canHaveFeature :5490-5494`); `doFeature` refuses any plot with any improvement unless the feature `bCanGrowAnywhere`
  and the plot is unworked land (`:12103`).
- **Native growth** (`CvPlot::doFeature`, `:12082-12156`, every plot every turn from `CvPlot::doTurn :738`): only on
  FEATURELESS plots (`:12086-12096`); per feature info whose growth or spread is > 0 and `canHaveFeature`: probability =
  sum over the 4 cardinal neighbours carrying that feature of (`iGrowth`, or the neighbour improvement's
  `iFeatureGrowth` if the neighbour is improved, + `iSpread`) (+ `iGrowth` alone with `bCanGrowAnywhere`), x
  (100 + FEATURE_GROWTH_MODIFIER) / 100, x ROUTE modifier on routes, against `rand(100 x speed percent)` (`:12125-12135`).
  Each success sends a DLL message to the owner (`:12141-12151`). The loop runs over ALL feature infos for every
  featureless plot every turn - a new feature with growth > 0 adds a `canHaveFeature` call per featureless plot per turn
  wherever its other gates pass (cheap, but 40,000 plots on a Giant map).
- Disappearance: `iDisappearance` vs `rand(100 x speed percent)` per turn (`:12088-12093`).
- At Snail (round 8: 600 percent speed) a growth of 20 per neighbour is 20 x 1.25 / 60,000 per turn - the engine spread is
  far too slow and too blind (it ignores improved plots, i.e. the worked land) for a visible greening. **Python placement
  is the tool**, and the live mod already does it: `PY\Contrib\WoodlandCycle.py` (registered in `Assets\Config\init.xml:109`)
  every `BeginGameTurn` shuffles all land plots and tries `landPlots / (3 x (era+1))` of them, each passing with
  25 / speed-percent, and walks Young Forest -> Forest -> Ancient Forest / burnt / bamboo (`:40-120`) with plain
  `setFeatureType` calls. A staged "lichen fields -> meadow -> forest" on Mars is the same pattern restricted to a body.
- **Natural wonders as features with their own 3D models** (round 6, `content\r6\ENGINE_FACTS_R6.md` A1-A2, summary 1-8):
  module `*_CIV4FeatureInfos.xml` + `*_CIV4ArtDefines_Feature.xml` (XSD-checked, `TILE_ART_TYPE_NONE` + one model per
  variety) load from `Modules\Horizons`; a carrier feature needs `<iAppearance>-1</iAppearance>` or the start
  "sweetening" plants it near starts (R6 correction; memory atlas-bench-findings); avoid `_PLATY_` in the Type (that
  string marks natural wonders: placement script, reveal popup, Pedia section). The Great Survey placed features with
  `setFeatureType(iFeature, 0)` at run time without trouble (RUN in round 6).
- **So yes**: "lichen fields -> grassland -> forest on Mars" can be three FEATURES (`TerrainBooleans` = the Martian
  terrains and GREEN_MARS; yields per stage; no `bNoImprovement`) that Python advances plot by plot, with the LAST stage
  optionally also switching the terrain to GREEN_MARS (so round 8's content and the Garden victory see it). Constraints:
  one feature per plot (a Martian plot with a feature cannot take another; natural-wonder plots must be skipped:
  `HzAtlas.isNaturalWonderPlot`, `PY\Contrib\HzAtlas.py:1108` - round 6's Olympus Mons and Valles Marineris on Mars, Tycho
  and Shackleton on the Moon, Maxwell Montes on Venus; their `TerrainBooleans` do not list the green terrains), a feature replaces the old one's yields, and the "living worlds"
  improvements stay valid as long as the terrain is green.

### 1.6 Cost of changing hundreds of plots over many turns

Per changed plot (S14, counts of calls, not timings):
- `setFeatureType`: one `updateYield` (+ working city totals), `updateFeatureSymbol` = `RebuildTileArt` + feature entity
  re-create (`:11439-11476`), health / happiness update of every city in the 37-plot square
  (`:7194-7206`), sight update only if see-through changes. No plot-group work.
- `setTerrainType`: `updateYield`, **`updatePlotGroup` for every alive player** (`:7051`, `:10187-10193`, up to
  MAX_PLAYERS incl. NPC players), `RebuildPlot` (terrain texture) if `bRebuildGraphics`. Path caches: the movement hash
  changes (`:7032-7036`), so cached paths through the plot are re-evaluated lazily (UNVERIFIED cost).
- Both mark the city's citizen re-assignment dirty via `updateYield`, and the city AI's best-build cache becomes stale only
  through `setImprovementType` (`CvPlot.cpp:7665`) / tech / buildings - a terrain or feature change does NOT mark it
  (the only `AI_markBestBuildValuesStale` call in CvPlot.cpp is `:7665`); in practice every city is re-evaluated every turn anyway (round 10 A.1).
- Precedents: the Eden Project rewrites up to thousands of terrains in one call (1.4 table); round 8 measured a Python pass over 21,600 plots at about 0.05 s (RUN); WoodlandCycle changes
  dozens of features per turn in every game today. Round 8's own estimate "a few terrain changes per turn are
  negligible" stands; **budget for Act I: at most ~20 terrain changes and ~50 feature changes per turn map-wide** until a
  bench turn-time run says more is free (the plot-group update per terrain change is the term that scales with players).
- Graphics: off-screen plots are cheap (`isGraphicsVisible` / viewport checks); on-screen terrain rebuilds are exe work
  (exe behaviour, UNVERIFIED cost; round 10 found "proxy plots draw, paging only pages in").

---------------------------------------------------------------------------------------------------------------------------

## PART 2 - The AI and map-changing builds

### 2.1 How workers and the city AI choose builds today (round 10's map, updated to S14)

Round 10's `ENGINE_MAP_AI.md` section A is still the right map; rebuilt8 added the layer terms (`ENGINE_AI_BUILD.md`
section 1). What matters for map works:

**2.1.1 The only door is the city's best-build cache.** `CvCityAI::AI_updateBestBuild` (`CvCityAI.cpp:7947`) fills one
best build per city plot (plots owned by us whose working city is this city) from `AI_findBestImprovementForPlot`
(`:10169-10347`). That function loops over **improvements**, not builds (`:10238`): for each improvement it asks
`CvPlot::canBuildImprovement` (the team has the tech of one of its builds) and
`CvWorkerService::GetFastestBuildForImprovementType` (`CvWorkerService.cpp:190-215`: the fastest build of that improvement
that `CvPlayer::canBuild` allows). **A build with no `ImprovementType` can never become a best build.** The live terraform
/ planting builds get in only because each has a placeholder improvement (1.2). A new build without one (e.g.
`ENGINE_MAP_EARTH.md` A.5's river channel with its own `bValid` branch in `canBuild`) is invisible to the worker AI.

**2.1.2 How a placeholder is valued.** Candidate yields = `calculateNatureYield(y, team, bIgnoreFeature)` (the CURRENT
terrain; the feature dropped if the build removes it) + `calculateImprovementYieldChangeForRoute(placeholder, ...)`
(`:10287-10292`) + the yields of complementary layers the candidate would not replace (`:10296-10328`; a placeholder is a
primary candidate, so the current PRIMARY counts as replaced). Value = max(0, V(candidate) - V(current plot yields))
(`:10331`), V = `CvValueService::CalculateCityPlotValue` (linear food / production / commerce weights of the city, x5 or
/5 for a connected / unconnected bonus). Ties: `>=`, the lower improvement index wins (`:10333`). If the winner is the
plot's own improvement there is no build (`:10341-10346`).

So for a terrain / feature build the forecast is "today's terrain, no improvement, placeholder yields 0" - both halves
wrong: the target terrain / feature is ignored, and the improvement the build KEEPS is counted as lost.
- On an improved plot: value = max(0, V(nature) - V(nature + improvement)) = 0 -> never chosen (`AI_bestCityBuild` needs a
  value > 0, `CvUnitAI.cpp:1440`).
- On an unimproved plot: value = V(nature without the removed feature). Every real improvement that adds a yield beats
  it. `compet.py` lists, for each terrain where a live terraform build is legal, the live non-placeholder, non-military
  land improvements valid there by the same tech column: 10-33 per Earth terrain (farms, towns, mines, workshops,
  windmills, solar ...), 10 per Martian terrain except Martian Rocky (1: the Martian mine), 15 per lunar terrain.
  **Conclusion: the AI and automated workers practically never pick a terraform or planting build, and when they do (a
  tie, or a plot where every other candidate is illegal) they are blind to the result** - TERRAFORM_PLAINS on Lush (3F ->
  1F 1P), TERRAFORM_DUNES on Salt Flats, TERRAFORM_ROCKY on Plains carry the same value as an improving one. Never seen in
  a game log (GUESS that it is rare; round 8 read it the same way).
- Other AI forecasts ignore TerrainChange / FeatureChange too: `CvPlot::getYieldWithBuild` (`CvPlot.cpp:13523-13612`, feeds
  `AI_getPlotMagicValue` and workers-needed) and the inline forecasts in `AI_getGoodTileCount`, `AI_countWorkedPoorTiles`,
  `AI_getYieldMultipliers` (round 10 B.5). Only the action help (`CvDLLWidgetData.cpp:2705-2755`) shows the target yields.

**2.1.3 No other AI routine reaches them.** `CvWorkerService::ImproveBonus` and `CvUnitAI::AI_improveBonus` consider only
bonus-providing improvements (placeholders provide none); `AI_irrigateTerritory` only irrigation carriers; route
routines only routes; `AI_improveLocalPlot` is dead for land and sea alike (`pLoopPlot->getPlotCity()`, `CvUnitAI.cpp:20842`,
unchanged since round 10 A.4). Sea workers (`AI_workerSeaMove`, `:6761-6825`) run `AI_improveBonus` three times and the
dead local-plot routine: **AI work boats never build anything that does not provide a bonus** - not the reef beacons /
lighthouses, not a future water map work.

**2.1.4 One side door: `AI_betterPlotBuild`** (`CvUnitAI.cpp:21993-22134`). When the chosen build removes the plot's
feature and has no improvement, or the plot is unworked, or the feature gives no food + production (`:22018-22027`), the
build may be REPLACED by "the fastest build this unit can do that removes the feature" (`:22056-22127`, value
10000 / (build time + 1); the feature's extra time is ignored). That loop considers every build, so a planting /
terraform build that removes the same feature (they remove jungle, swamp, bamboo ...) can be swapped in when the unit has
no faster remover: the worker then plants a forest or changes the terrain where the AI meant "clear the jungle". Most
carriers of plantings also carry REMOVE_VEGETATION / RECLAIM_LAND (iTime 0, always faster), so the exposed case is a unit
whose only removers are plantings (`q3.py`: Park Ranger, Ecologist, Serengeti Ranger, Forest Guardians - their only jungle / swamp / forest removers are
the four plantings). Fix: skip builds
with `getTerrainChange() != NO_TERRAIN || getFeatureChange() != NO_FEATURE` (and Act I's map-work tags) in that loop.

**2.1.5 Python in the loop: none.** Legality: `CvPlot::canBuildFromPython` (`CvPlot.cpp:3254-3303`) answers -1 without
calling Python for every build that is not a `BUILD_BONUS_*` bonus-placing build or stands on a bonus / water plot (round
3 patch); `PY\CvGameUtils.py:30-50` `canBuild` handles only `BUILD_BONUS_*`. Events: completing a terrain / feature build
fires `plotFeatureRemoved` (if a feature was cleared) and `unitBuildImprovement` (`CvUnit.cpp:11253`; the core handler is
commented out, `CvEventManager.py:97`), NOT `improvementBuilt` (the placeholder is never placed). A Python reaction to a
finished map work needs a BUG `addEventHandler("unitBuildImprovement", ...)` (fires on every worker turn, also unfinished -
keep it trivial) or an engine event.

### 2.2 Automated workers of the HUMAN player

Automation runs the same code (`AUTOMATE_BUILD` -> `AI_workerMove` / `AI_workerSeaMove`, round 10 A.5). Restraints that
exist today:
- **"Workers leave old improvements"** (`PLAYEROPTION_SAFE_AUTOMATION`, default off): `AI_bestCityBuild` takes only plots
  that are unimproved, ruins, or whose best build is additive (`CvUnitAI.cpp:1434-1436`); `CvSelectionGroup::groupBuild`
  (`CvSelectionGroup.cpp:3882-3904`) refuses, for AI-controlled groups, a build with an improvement over a non-ruins
  improvement unless it trades the plot's bonus - **only when the new improvement has a pillage link**; placeholders have
  none, so a terrain build passes `groupBuild` on an improved plot. The option protects improvements, not terrain:
  digging a channel or terraforming an UNIMPROVED plot is always allowed.
- **Per-build automation switches** (exist, saved in the game): `CvUnit::canBuild` refuses a build to an automated group
  if `CvPlayer::isAutomatedCanBuild(eBuild)` or the working city's `isAutomatedCanBuild` is false (`CvUnit.cpp:11152-11162`;
  arrays default TRUE for every build, `CvPlayer.cpp:1318-1325`, saved / remapped `:18703`, `:20100`). The player sets
  them in the BUG options "Automations" tab (`PY\BUG\Tabs\ANDAutomationsTab.py:200-252`; per player, and per city when
  "show city automations" is on). Pre-existing quirk (round 10 A.5): the city list is read from the unit's CURRENT plot.
- The global "Allow Terraforming" / "Reforestation" options (1.1) switch builds off for EVERYONE.

What automated workers would do with Act I's works if nothing is added: nothing (2.1.2 / 2.1.3) - or, if the new builds
get placeholder improvements WITH yields, value them as if those yields were an improvement (wrong). With the valuation of
2.3 they would dig where it pays. **Recommendation:** new map-work builds start with automation OFF for the human player
(one Python call per build at game start / first load: `CyPlayer.setAutomatedCanBuild(iBuild, False)`, the binding
`PY\Afforess\AutomatedSettings.py:45` uses; a saved "done" flag via `SdToolKit`), and the pedia / option help says where
to switch them on. Reason: a channel or reservoir is permanent; the player automates workers for routine work, not for
reshaping the land. Also count every map work that erases or replaces an improvement as NOT safe under "leave old
improvements" (extend the `groupBuild` refusal to map works whatever their pillage link).

### 2.3 Where a valuation must go, per map work

**2.3.1 One hook for all map works.** In `CvCityAI::AI_findBestImprovementForPlot`, add a second candidate pass over a
precomputed list of "map-work builds" (every build with `TerrainChange`, `FeatureChange`, or one of Act I's new tags;
built once after XML load - the `isBonusPlacingBuild` house pattern, `CvPlot.cpp:3237`), and skip the placeholder
improvements of those builds in the existing improvement loop (one `continue` on a precomputed per-improvement flag).
Each map work is valued by a forecast of its RESULT:

```
value(eBuild, P) = sum over Q in affected(P, eBuild), Q owned by us and Q.getWorkingCity() == this city:
                       V_city(yieldsAfter(Q)) - V_city(yieldsNow(Q))        // improvements and layers on Q are KEPT
                 + cityTerm   (this city's own plot gains river / fresh water / coast: a fixed V equivalent)
                 - losses     (bonus lost, improvement erased by a plot-type change, feature health / happiness)
yieldsAfter(Q) = getYield(Q) - terrainYield(old) + terrainYield(new) - featureYield(old) + featureYield(new)
                 + river terms if Q gains its first river crossing: YieldInfo iRiverChange (+1 commerce,
                   XML\Terrain\CIV4YieldInfos.xml:46; recalculateBaseYield CvPlot.cpp:9375-9413), feature river yields,
                   improvement RiverSideYieldChange
                 + improvement IrrigatedYieldChange if Q becomes irrigated
```

Only plots of THIS city count (a channel also helps a neighbour city's plots for free; acceptable). The affected set is P
for terrain / feature works; P and the plot across the new edge (+ the irrigation flood within 1 of the edge corners) for
a channel; P and its 8 neighbours for a reservoir / polder. Cost: only plots where a map-work build is LEGAL
(`CvPlayer::canBuild` first) reach the forecast, at most ~9 plots x 3 yields.

Then three filters, all cheap, in the same function:
- **(a) where it pays**: value > H, H = max(a define `AI_MAPWORK_MIN_VALUE`, 25 percent of V_city(yieldsNow(P))); and the
  value is divided by (build turns / 5 + 1) before it competes with improvements, so a 2,500-time terraform does not beat
  a 500-time farm of equal gain.
- **(b) never loops**: a static potential Phi - by default the base-yield sum of the target terrain / feature, which needs
  no XML (numbers in B1); an XML rank could override it later - and the AI takes a terrain / feature work only if Phi(target) > Phi(source). Any AI
  sequence then strictly raises Phi and cannot cycle; the live cycles (Grass <-> Plains, Plains <-> Rocky,
  Grass -> Lush -> Plains -> Grass, 1.1) become one-way. Value alone cannot guarantee this: the city's food / production
  weights (`OutputRatios` from the city's current base yields, `CvCityAI.cpp:7957`) change from turn to turn,
  so "grass is better" and "plains is better" can both come true at different turns. Channels, polders and reservoirs are
  one-way by design: no AI-usable undo build (a human-only "fill" build gets rank -1 = never for the AI).
- **(c) never wrecks its own land** (vetoes): no city plot (already: a placeholder fails `canHaveImprovement` on a city
  plot, `CvPlot.cpp:2971`); no plot whose bonus is invalid on the target terrain (a variant of `canHaveBonus`
  that tests the target terrain) or would be erased; no natural-wonder plot (`_PLATY_` feature, round 6) or landmark; no plot whose
  improvement would be invalid on the target and has value (it would stay but could never be rebuilt or upgraded, round 8
  Q2); for plot-type works no plot with units of another team, none whose change would cut a water area (polder) or leave
  a city without adjacent water, none within 2 plots of a foreign border.

Also: extend `BuildsAnyImprovement` (`CvCityAI.cpp:7771-7778`; used by the "a worker is already building here, force that
build" rule at `:10208-10219`) to map-work builds, so a half-dug channel is not dropped when the cache changes its mind;
and keep map works OUT of `AI_updateWorkersNeededHere` / `ShouldImproveCity` (optional work must not make cities train
workers). Map works on improved plots are still reached through `AI_improveCity` at `CvUnitAI.cpp:2321` (ungated).

**2.3.2 Per map work.**

| work | what the forecast adds | loop guard | wreck vetoes | size |
|---|---|---|---|---|
| the 11 live Earth terraforms + 4 plantings | target terrain / feature yields; improvement kept | Phi rank (cycles exist today) | bonus / natural wonder / invalid improvement | inside the hook; Phi derived from terrain / feature yields (no XML) |
| dug river segment (channel) | +1 commerce on P and Q if they become river plots; feature river yields; improvement riverside yields; irrigation for the plots in the flood; city term if the city plot becomes river / fresh-water side (health, plus a small constant per river / fresh-water building it could then construct) | one-way (no AI fill) | no affected plot with a `bNoFreshWater` improvement; features with `bNoRiver` stay but must not be counted | ~40 lines (it must forecast the edge that `findChannelEdge` would choose: call the same function read-only) |
| polder / reclaimed land (water -> land) | yieldsAfter(P) = nature(target land terrain) + the improvement the AI expects to place next (XML tag on the build naming it, e.g. the live Polder or a farm) minus water yields and any sea improvement / layer lost | one-way | never a bonus plot (erased), never the last water plot next to a city, never one that cuts a water area (P's water neighbours must stay connected through other water: a 3 x 3 ring test), never with foreign units; executed by SEA workers -> 2.4 | ~50 lines |
| reservoir (land -> lake) | P lost (everything erased) vs neighbours gaining fresh water (irrigation, city fresh-water health, `bFreshWater` buildings) and a later hydro building | one-way | P must be unworked or unimproved, no bonus | ~40 lines |
| canal (sea units pass) | no yield; strategic value only | - | - | **no AI digging of canals**: canals come from map wonders (city production, valued normally) whose tiles Python lays |

**2.3.3 Off Earth.** Recommend NOT to make Sol terraforming a worker job for the AI at all: make it a paced Python process
(1.5) started by world projects / wonders that the AI builds through normal production. Trap: `AI_projectValue`
(`CvCityAI.cpp:6312-6400`) gives a Python-only project zero value (it counts only nuke interception, tech share, victory
thresholds, project prerequisites, global happiness / health, commerce modifiers, world happiness / health / trade
routes) - give each stage project a small effect the AI sees (e.g. `iGlobalHealth` 1), or use World Wonder buildings with
`iAIWeight` (round 11 practice). BUILD_TERRAFORM_MARS / MOON then stay what they are: the human's manual tool; the AI's
green plots come from the process.

### 2.4 Sea workers and builds that turn water into land

- A water unit CAN start such a build: `CvUnit::canBuild` checks `hasBuild`, the automation lists, `CvPlayer::canBuild` and
  `pPlot->isValidDomainForAction(*this)` (`CvUnit.cpp:11146-11176`); `CvPlot::canBuild` accepts a water plot if the
  placeholder is a `bWaterImprovement` (the reef beacons are). Nothing in the XML stops it.
- **At completion today the builder is deleted while it is still executing - a crash.** `changeBuildProgress` ->
  `setTerrainType(a land terrain)` -> the water flag differs -> `setPlotType(PLOT_LAND)` (`CvPlot.cpp:7061-7064`) ->
  `erase()` (`:6707-6710`) -> `CvUnit::kill(false, ...)` on every unit of the plot (`:585`) -> `killUnconditional` with
  `bDelay == false` -> `owner.deleteUnit(getID())` (`CvUnit.cpp:1746`; `CvPlayer::deleteUnit` = `removeAt`,
  `CvPlayer.cpp:15274-15277`). Back in `CvUnit::build` the deleted object runs `finishMoves()`, `deselect(true)`, the
  culture / kill / experience branch and the Python event (`CvUnit.cpp:11208-11253`), and `CvSelectionGroup::groupBuild`
  keeps iterating its unit list (`CvSelectionGroup.cpp:3943` ff.). Use after free. Even if it does not crash, every other
  unit on the plot dies, cargo drowns, and `erase()` removes the plot's bonus, improvements, route, feature and rivers.
  The same holds for a LAND worker making a reservoir (land -> water) on its own plot, and for any XML `TerrainChange` to
  a water terrain. (Code reading; not run. Probe P3.)
- **What should happen instead** (the plot-type mechanics are `ENGINE_MAP_EARTH`'s; this is the AI-side requirement): the
  flip must not kill units. The engine has the tool: `CvPlot::verifyUnitValidPlot` (`CvPlot.cpp:1473-1522`) moves every
  unit that is no longer valid for the domain / area with `CvUnit::jumpToNearestValidPlot` (`CvUnit.cpp:6285-6366`: the
  nearest valid plot, own territory / city area preferred; kills only if nothing is found - a full-map scan per unit,
  fine for a few units) and re-splits groups. So: a "keep units" variant of the plot-type change (skip the unit-kill part
  of `erase()`, keep or clear the rest as designed), DEFERRED until `CvUnit::build` has returned (`changeBuildProgress`
  records the pending flip on the plot; `CvUnit::build` applies it as its very last statement and then calls
  `verifyUnitValidPlot()`). The sea worker then moves to the nearest water plot; its mission ends normally.
- **AI route for sea workers.** AI work boats only build bonus providers (2.1.3). Water map works need either (i) the fix
  of `AI_improveLocalPlot` for sea workers that round 10 recommended (`pCity = pLoopPlot->getWorkingCity()` + owner
  check, `CvUnitAI.cpp:20842`; it then reads the same city cache, so the 2.3 hook covers water plots - the cache already
  stores best builds for water plots; land workers skip them through `AI_plotValid`) - about 10 lines, a behaviour change
  for every water improvement (Sea Mills, tidal harnesses: welcome, but measure); or (ii) a dedicated `AI_seaMapWork()`
  step in `AI_workerSeaMove` that visits only plots with a positive cached map-work value (~60 lines). Recommend (i) with
  round 10's speed check (C.2 #3, sea units are few).

### 2.5 The AI risks in one list

1. Placeholder valuation is blind (2.1.2): without a forecast hook the AI never uses Act I.
2. Cycles exist in the live terraform graph (1.1): a value-only fix would make the AI oscillate; needs the Phi rank.
3. Builds without an improvement are invisible to the worker AI (2.1.1): the channel design must carry a placeholder or
   be registered in the map-work list.
4. Water <-> land builds crash today (2.4): the engine must defer the flip and move units.
5. `AI_betterPlotBuild`'s swap can run a map work as a "feature clear" (2.1.4): one-line exclusion.
6. Human automation would reshape land silently: default the new builds' automation switch off (2.2).
7. Speed: the hook adds work only on plots where a map-work build is legal; the list is short (~20 live + Act I's). More
   found work = more worker path searches (round 10 risk 1); an E12-style bench measurement is needed.

---------------------------------------------------------------------------------------------------------------------------

## What I would build

Everything below rides on engine `rebuilt15` (Act I). Line counts are estimates from the code read; "AI patch" items
change AI results by design (no replay parity needed, DECISIONS_R12 section 3).

**B1. Map-work valuation hook (C++, ~200 lines, files `CvCityAI.cpp`, `CvPlot.cpp/.h`, `CvGlobals` or a static table).**
- Precompute after XML load (house pattern `isBonusPlacingBuild`, `CvPlot.cpp:3237`): `isMapWorkBuild(eBuild)` = has
  `TerrainChange`, `FeatureChange`, or Act I's channel / plot-type tag; `isMapWorkPlaceholder(eImprovement)` = the
  improvement of such a build. ~30 lines.
- `CvPlot::getMapWorkYieldDelta(BuildTypes, PlayerTypes, int aiDelta[NUM_YIELD_TYPES], CvPlot* pQ)` - the forecast of
  2.3.1 for one affected plot: terrain / feature swap (~25 lines, reuse the terms of `recalculateBaseYield`
  `:9375-9413`), first river crossing + irrigation (~35 lines, uses `ENGINE_MAP_EARTH`'s `findChannelEdge` read-only),
  plot-type change (~30 lines: water yields out, target land nature + the forecast improvement in).
- In `AI_findBestImprovementForPlot` (`CvCityAI.cpp:10169`): `continue` for placeholders in the improvement loop (1 line);
  a second loop over the map-work builds legal on the plot: sum the deltas over the affected plots of this city, value with
  the city's `OutputRatios`, apply H, the build-time divisor and the vetoes, compete with the improvement winner under the
  same `>=` rule (~60 lines). Loop guard Phi: **no XML needed** - Phi(terrain) = the sum of the terrain's base yields
  (static info data): Grass 2, Plains 2, Lush 3, Rocky 2, Scrub 1, Taiga 1, Tundra / Permafrost / Ice / Desert / Dunes /
  Salt Flats / Barren 0, Badland / Jagged 1, Muddy / Marsh 2 (food + production + commerce of `terrains.tsv`), Martian
  terrains 2, Green Mars 3. The AI takes a terrain work only if Phi rises: every live cycle is cut (Grass <-> Plains,
  Plains <-> Rocky, Lush -> Plains), the useful steps stay (Grass / Muddy -> Lush, Scrub / Taiga -> Plains, Tundra ->
  Taiga, Desert -> Scrub, Barren / Jagged -> Rocky, Mars -> Green Mars). Features the same with the feature's yield sum.
  Zero-gain chain steps (Ice -> Permafrost -> Tundra, Dunes -> Desert) are left to the human. ~15 lines.
- Vetoes of 2.3.1 (c): ~40 lines. `BuildsAnyImprovement` + map works (2 lines). `AI_betterPlotBuild` exclusion (2 lines).
- Risks: (1) more work found -> more worker path searches (round 10 risk 1); (2) a forecast that differs from what the
  completion does (keep one function for both where possible: the channel edge choice, the target terrain); (3) the
  AI digging where the human would not (only the AI's own land; automation default off for the human).
- Cheapest probe (P1): a bench scenario on a NEW small map (no save needed): one AI civ given Weather Control / Ecology /
  the channel tech, plains-grass-desert bands, 40 turns of autoplay; a Python `BeginGameTurn` logger diffs the terrain /
  feature / river arrays per turn. Pass: terraforms happen only where Phi rises, no plot changes twice in the same
  direction pair, no downgrade, channels appear next to farms that then become irrigated; zero `PythonErr.log` lines.

**B2. Water works by sea workers (C++, ~50 lines + `ENGINE_MAP_EARTH`'s plot-type change).**
- Deferred land / water flip: `changeBuildProgress` records "flip pending" instead of calling the plot-type change;
  `CvUnit::build` applies it as its last statement (after the Python event) and calls `verifyUnitValidPlot()`; the
  plot-type change gets a "keep units" path (no unit kill in `erase()`; bonus / improvement / feature handling as the
  EARTH paper designs it). ~30 lines here, the rest is EARTH's.
- `AI_improveLocalPlot` sea fix (`CvUnitAI.cpp:20842`: working city, owner check; only for the sea call `:6793` via a
  parameter) ~10 lines; it lets AI work boats read the city cache, i.e. B1's values for water plots.
- Risk: a crash if any path still erases units under a running build (Python `setTerrainType` from a turn hook is safe:
  no build on the stack). Cheapest probe (P3): on `rebuilt14`, in a COPY of a test game, Python
  `plot.setTerrainType(<land terrain>, True, True)` on a coast plot holding a work boat -> expect the boat to be killed
  silently (proves the erase path without needing a crash); on `rebuilt15` the real polder build by a work boat ->
  the boat must end on the nearest water plot, the plot becomes land, `bench.log` clean.

**B3. Human automation guard (Python, ~30 lines in the Act I Python module).**
- On `GameStart` / first `OnLoad` (flag via `SdToolKit.sdSetGlobal("Horizons", ...)`): for each human player and each
  Act-I map-work build, `setAutomatedCanBuild(iBuild, False)`; text line in the build's pedia: "Automated workers skip
  this work unless enabled in Options > Automations". No engine change. Also (C++, 3 lines) treat map works that erase
  or replace an improvement as unsafe in `groupBuild` under "leave old improvements" whatever their pillage link.
- Probe (P2): same bench map, human civ with automated workers: zero map works with the default; after switching one
  build on, only positive-value works.

**B4. Sol greening as a paced Python process, not a worker job (Python ~150 lines + XML).**
- Stage features on Mars / Moon (and features only on Venus and the ice moons): 2-3 module features per body
  (`TerrainBooleans` = that body's terrains + the green terrain, yields per stage, `iAppearance -1`, no `_PLATY_`, no
  `bNoImprovement`, `iGrowth 0` - Python spreads them), advanced plot by plot from a `BeginGameTurn` hook started by
  world projects / wonders; the last stage switches the terrain to GREEN_MARS / GREEN_MOON (so round 8's 9
  improvements, 11 buildings and the Garden victory see it). Skip city plots, natural-wonder plots, plots whose bonus
  needs the old terrain; keep one Rille and one Mare plot per lunar city that needs them (1.4).
- Budget: ~20 terrain + ~50 feature changes per turn map-wide until measured (1.6).
- AI: the stage projects carry a small real effect so `AI_projectValue` is not 0 (2.3.3).
- Risks: (1) a new TERRAIN type is the round-8 save trap - this design adds none; (2) `HzCrescendo._greenCounts` - none,
  as long as no new Martian terrain is added; (3) turn time of the process; (4) look of the green terrain (Earth
  grassland texture on Mars) - picture session.
- Cheapest probe (P5): on a COPY of the player's Giant save in the bench, a 20-turn run of the process on Mars with
  logging of turn time (mirrored on / off, back to back, memory `c2c-performance-findings`) and one picture of a
  greened Martian city.

**B5. Housekeeping before any engine work (no code):** recreate a durable `rebuilt14` source tree from the recipes in
`HZ\engine\dll\rebuilt*\RECIPE.txt` and diff it against S14 (the only copy today lives in another session's scratchpad),
and correct `AGENT_RULES_R12.md`'s statement that `HZ\engine\c2c\Sources` is the running engine's source.

Total for the AI side of Act I: ~280 C++ lines (B1 200, B2 50 + EARTH's flip, B3 3), ~180 Python lines (B3, B4), XML only
for the new content. Probe order: P3 (rebuilt14, Python only, cheapest), then P1 / P2 on the first rebuilt15 build,
P5 with the Sol content.

---------------------------------------------------------------------------------------------------------------------------

## UNVERIFIED

- That S14 is byte-for-byte the source of the installed `rebuilt14` DLL: inferred from build logs, recipes and two marker
  strings (round-10 layer code and the rebuilt14 trait calls present, rebuilt12's stranded memory absent); not rebuilt
  and compared.
- That the AI never picks a live terraform / planting build in a real game: read from the valuation and the candidate
  counts of `compet.py` (a static approximation of `canHaveImprovement`: terrain lists only, no hills / fresh water /
  bonus / feature rules); no game log was searched for such builds.
- The use-after-free in 2.4: code reading; the exact symptom (crash, silent corruption, or survival) was not observed.
  Probe P3 / B2.
- Whether module FEATURE types are tolerated in a save when the module is later removed (terrains are not, round 8):
  not re-read in `CvPlot::read`.
- Cost of `updatePlotGroup` per terrain change with the running game's player count, of `RebuildPlot` for on-screen
  plots, and of path-cache invalidation through the movement hash: not measured.
- The Eden Project's behaviour in a running game (thousands of `setTerrainType` calls in one turn): read, not run.
- Snail = 600 percent game speed (taken from round 8); the native feature spread figures depend on it.
- `jumpToNearestValidPlot` for a sea worker on a one-plot lake that becomes land: it kills the unit when no valid plot is
  found anywhere (`CvUnit.cpp:6362-6365`); whether a reachable plot "in another area" counts was not traced.
- Whether a sparse merge entry on `BuildInfo` keeps all tags (needed only if Act I overrides live builds by merge; B1
  avoids it by deriving Phi from terrain yields).
- How the exe draws a terraformed Martian plot (Earth grassland texture) and feature models on space terrain: exe
  behaviour, needs a picture session.
- The automation-off default: `CyPlayer.setAutomatedCanBuild` is used by `PY\Afforess\AutomatedSettings.py:45`; its
  effect on a running game's saved array (`CvPlayer.cpp:18703`) after the call was not traced further.
