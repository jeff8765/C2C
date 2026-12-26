# Round 8 engine facts: the map - terraforming, improvements, routes, animals, cultures

Research agent `r8-res-world`, 2026-11-14. Nothing outside `HZ\content\r8\` was written; the game was not started.
`MOD` = mod root, `SRC` = `HZ\engine\c2c\Sources` (the installed build's source), `PY` = `MOD\Assets\Python`,
`R` = `HZ\content\r8\research\r8-res-world\` (my scripts and tables, all read-only re-runnable:
`tables.py` -> terrains / features / improvements / builds / routes / spawns / animal_units / tech_eras `.tsv`;
`space_keys.py` + `bld_space_split.py` -> `bld_space.tsv`; `wb_tally.py` -> `snofru_large02.tsv`; `terrain_gaps.py`,
`terrain_refs.py`, `imp_summary.py`, `animal_links.py`, `culture_gaps.py`, `nw_counts.py`, `settlers.py`).
Evidence marks: **READ** = seen in source / live XML; **RUN** = seen in an earlier real game run (notes file named);
**GUESS** = inference, not proven.

---

## 1. Verdict

1. **Map.** C2C_Sol: 17 bodies, all flat land; Mars 25-169 plots, Venus 21-109, Moon 21-145 by size. The player's game
   is the WB map "SM - Snofru Large02_V3": Mars 446 plots (82 hills, 7 peaks), Venus 325, Moon 520. Earth-only map
   scripts have no space terrain: all space content is dead there.
2. **Changing plots - SAFE.** `CyPlot.setTerrainType(t, True, True)` / `setFeatureType` / `setImprovementType` /
   `setBonusType` / `setRouteType` update yields, city totals, graphics. Map category is read live from the terrain.
   Buildings never switch off on terrain / feature / category (construction-only checks). C2C already terraforms:
   11 Earth builds, BUILD_TERRAFORM_MARS -> TERRAIN_GREEN_MARS, BUILD_TERRAFORM_MOON -> TERRAIN_GREEN_MOON (Stellar),
   and the Eden Project's Python mass-terraform.
3. **Terraforming.** SAFE: Mars / Moon to the EXISTING green terrains (same map category, no art, improvements already
   accept them) via live builds + a paced Python process; greenery as FEATURES (native spread via `iGrowth`); stages
   as improvement upgrades. RISKY: a new terrain (Venus) - a save holding it is refused once the files are gone, so an
   uninstall needs a revert script. IMPOSSIBLE without harm: land<->water (ice moons as water) - `erase()` kills units
   AND the city on the plot.
4. **Improvements / routes - SAFE** (patterns RUN in rounds 3 and 7). Gaps: sea Classical-Industrial and late; desert
   mid-eras; tundra / ice none of its own; Earth after Nanotech; Mars / Venus / Mercury / moons after Transhuman;
   nothing needs green terrain. Space routes stop at Transhuman. AI builds the highest-`iValue` route it can.
5. **Animals.** 287 spawn rules, 233 animals, 194 subdued, 43 tamed, all Earth-only; spawns follow the unit's map
   category, so alien life is possible in XML. XML SAFE; art = texture swap of a live skinned model (RISKY).
6. **Cultures - SAFE.** 399 world-unique culture buildings (region + tech + resource in radius) -> culture bonus ->
   units / hero. 70+ known peoples absent, incl. Majapahit and Shawnee (pack civs without a culture).
7. **Wonders / resources.** 68 natural wonders, 135 map resources; glyph cells USED UP. New wonders must enter HzAtlas'
   name tables; terraforming must skip wonder and city plots.
8. **Performance.** A Python pass over 21,600 plots ~0.05 s (RUN); a few terrain changes per turn are negligible.

---

## 2. Details

### Q1. The Solar System map, the player's map, and space on Earth maps

**C2C_Sol revision 3** (`MOD\PrivateMaps\C2C_Sol.py`, 43,224 bytes; rev. 3 changed only Earth-wonder timing,
`HZ\mapfix\v3\CHANGES.md` 1-21, so rev. 2's proof tables hold - READ):
* Square, no wrap; Earth disc in the centre, then ocean rim, orbit ring (TERRAIN_ORBIT, impassable), cislunar space with
  the Moon, inner system (Sun, Mercury, Venus, Mars, near-Earth asteroids, belt), outer system with one giant per
  corner (Jupiter, Saturn, Uranus, Neptune + moons Io, Europa, Ganymede, Callisto, Titan, Enceladus, Umbriel, Triton),
  TNO fringe (Kuiper belt object pairs, sednoids) and Oort cloud (`C2C_Sol.py` 1-14, 116-145).
* **Every space plot is PLOT_LAND**; only the Earth rim and Titan's 2-3 methane plots are water; hills / peaks only on
  Earth (`ENGINE_FACTS_R6.md` A5; `C2C_Sol.py` 680-715).
* Terrains: Moon = LUNAR_REGOLITH / MARE / HIGHLAND / RILLE / DOME; Venus = VENUS / VENUS_LOWLANDS / VENUS_HIGHLANDS;
  Mars = MARTIAN_PLAINS / BARREN / ROCKY / PERMAFROST / DESERT / DUNES + MARTIAN_ICE caps; one terrain each for the
  Sun, Mercury, the giants and their moons; background ORBIT, CISLUNAR_SPACE, INNER_ / OUTER_SOLAR_SYSTEM,
  TRANSNEPTUNIAN_SPACE.

Plots per body, Standard Earth option (`HZ\mapfix\v2\proofs\summary_tables.txt` table 3 - READ; Large Earth takes 15 %
off the Sun and Moon):

| size | Sun | Moon | Merc | Venus | Mars | Jup | Sat | Ura | Nep | Io | Eur | Gan | Cal | Titan | Enc | Umb | Tri |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Duel | 45 | 21 | 9 | 21 | 25 | 37 | 25 | 21 | 21 | 5 | 5 | 9 | 9 | 21 | 5 | 9 | 9 |
| Small | 101 | 61 | 21 | 45 | 69 | 89 | 69 | 45 | 45 | 5 | 5 | 13 | 13 | 25 | 5 | 13 | 13 |
| Standard | 137 | 69 | 25 | 57 | 89 | 101 | 81 | 57 | 57 | 9 | 9 | 21 | 21 | 37 | 9 | 21 | 21 |
| Large | 161 | 89 | 37 | 69 | 97 | 129 | 97 | 69 | 69 | 9 | 9 | 21 | 21 | 45 | 9 | 21 | 21 |
| Huge | 193 | 109 | 37 | 81 | 121 | 149 | 113 | 81 | 81 | 9 | 9 | 25 | 25 | 49 | 9 | 25 | 25 |

Mars on Standard: plains 25, barren 21, rocky 11, permafrost 11, ice 12, desert 5, dunes 4 (table 5 of the same file).

**Terrain data** (`R\terrains.tsv`, from `Modules\Pepper2000\P2K_CIV4TerrainInfos.xml` - READ). Bodies yield 0F 0P 2C,
space 0/0/1. Map categories: Moon terrains LUNAR; Mars MARTIAN; Venus VENUSIAN; Titan TITANIC; Mercury, the giants,
the Galilean moons, Enceladus, Umbriel, Triton, asteroid surface, KBO = SOLAR_SYSTEM + JOVIAN (note: Mercury is
"JOVIAN" too); inner / outer / TNO space SOLAR_SYSTEM; orbit + cislunar CISLUNAR; Sun SOLAR_SYSTEM + PLASMA.
`bFound` 0 on MARTIAN_ICE / DESERT / DUNES, the Sun and the oceans; 1 elsewhere. **Two terraformed terrains already
exist:** `TERRAIN_GREEN_MOON` (LUNAR) and `TERRAIN_GREEN_MARS` (MARTIAN), 1F 0P 2C, bFound 1, art =
`ART_DEF_TERRAIN_GRASSLAND` (Earth's grass texture). No green Venus, Mercury or moon terrain exists. Water space
terrains: METHANE_OCEAN (TITANIC + AQUATIC), LAVA_OCEAN and SUBSURFACE_OCEAN (SOLAR_SYSTEM + JOVIAN + AQUATIC ...).

**Who founds cities where** (`R\settlers.py` over live units - READ):

| unit | how | map categories | tech |
|---|---|---|---|
| Band, Tribe, Settler, Colonist, Pioneer, Airsettler | `bFound` | EARTH | - |
| UNIT_CISLUNARSETTLER / LUNARSETTLER / PLANETARYSETTLER / ONEILLSETTLER | `Actions` MISSION_PLANET_LAND with Python outcome | EARTH + CISLUNAR (+LUNAR, +SOLAR_SYSTEM/MARTIAN/VENUSIAN, +JOVIAN/TITANIC) | Adv. Env. Systems / Lunar Colonization / Planetary Colonization / Deep Space Colonies |
| UNIT_MARSSETTLER, UNIT_VENUS_SETTLER | `bFound` | MARTIAN only / VENUSIAN only | Planetary Manufacturing |
| UNIT_HZ_HABITAT_SEEDSHIP, HZ_COLONY_ARK, HZ_SWARM_SEEDER (batch OU) | MISSION_PLANET_LAND | 8 space categories + EARTH | Orbital Megastructures ... Astroengineering |

The mission rules are in memory `c2c-outcome-mission-python` (not re-derived). A city's buildings are filtered by the
map category of the CITY PLOT's terrain only (`CvCity::isValidBuildingLocation`, CvCity.cpp 18289-18320 - READ).

**Buildings keyed on space** (`R\bld_space_split.py`, live and not disabled; a building may list several categories):

| map category | buildings | of them P2K / FutureBuildings / Horizons |
|---|---|---|
| SOLAR_SYSTEM | 423 | 156 / 98 / 163 |
| CISLUNAR | 355 | 63 / 155 / 122 |
| MARTIAN | 173 | 72 / 41 / 54 |
| LUNAR | 163 | 55 / 42 / 59 |
| JOVIAN | 144 | 5 / 51 / 82 |
| VENUSIAN | 142 | 43 / 41 / 52 |
| TITANIC | 126 | 22 / 42 / 56 |

Terrain prerequisites (`PrereqOrTerrain`, construction only): KBO 31, Neptune 24, asteroid surface 23, Uranus 21,
Jupiter 19, **Mercury 18**, Umbriel 16, TNO space 16, Europa 15, Triton 15, Saturn 15, Callisto 11, outer 11, inner 10,
Ganymede 8, Enceladus 6, Io 6, Sun 5, subsurface ocean 3, Titan 3, lava / methane ocean 2 each, LUNAR_RILLE 1
(BUILDING_HZ_LUNAR_ARK), LUNAR_MARE 1 (BUILDING_HZ_TRANQUILLITY_HELIUM_WORKS); **no live building requires any Martian
or Venus terrain, and none names GREEN_MARS / GREEN_MOON.** Horizons batches with space-keyed buildings: AA 30, OH 29,
IG 24, AB 20, OW 19, RS 19, TD 16, TO 11, OP 9, AX 7, AO 6, others 1-4. No building, civic or trait has a
`TerrainYieldChanges` on a planetary terrain (`R\terrain_refs.py`: the only tags naming them are improvement
`TerrainMakesValids` 183, building `PrereqOrTerrain` 103, feature 33 and bonus 27 `TerrainBooleans`, unit
`TerrainImpassableTypes` / `TerrainPassableTechs` 5, build `TerrainChange` 2) - so a terrain change costs no hidden
building yields.

**The player's map** (memory `c2c-performance-findings`: "SM - Snofru Large02", 21,600 plots, Snail, turn 3310;
`R\wb_tally.py` on `MOD\PublicMaps\SM - Snofru Large02_V3.CivBeyondSwordWBSave` - READ; the save itself may differ,
it was not read): one WorldBuilder map holding Earth AND space (no map script runs; no natural wonders were placed by
script - those came from the Great Survey, ENGINE_FACTS_R6). Space bodies there are big and NOT all flat:

| body | plots | of which hills / peaks | notes |
|---|---|---|---|
| Mars | 446 | 82 / 7 | plains 160, barren 98, ice 72, desert 43, permafrost 38, dunes 35; bonuses: Martian blueberries 11, microbes 2 |
| Venus | 325 | 59 / 0 | VENUS 196, highlands 60, lowlands 69 |
| Moon | 520 | 109 / 0 | regolith 268, rille 122, highland 61, mare 47, dome 22; 12 craters; 38 ore / He-3 / CO2 bonuses |
| Mercury | 45 | 14 / 0 | |
| Titan / Ganymede / Callisto / Io / Europa / Enceladus / Umbriel / Triton | 70 / 52 / 40 / 26 / 23 / 20 / 20 / 12 | | + 6 methane, 5 subsurface-ocean, 2 lava-ocean WATER plots |
| Jupiter / Saturn / Uranus / Neptune / Sun | 194 / 164 / 56 / 44 / 78 | | |

It also holds about 7,100 plots of interstellar / galactic terrain (ORION_ARM, MILKY_WAY, LOCAL_GROUP ...) that no live content reaches
(FTL disabled). No green terrain is on the WB map.

**Space on Earth maps** (READ): the 26 map scripts other than C2C_Sol and the Earth WB maps contain no space terrain;
all space units carry space map categories and the space settlers need a space plot, so nothing space-related can
appear. C2C's "parallel maps" (`XML\GameInfo\CIV4MapInfo.xml` MAP_MOON ... with `PrivateMaps\Multimaps\MM_*.WBSave`,
`PY\Contrib\ParallelMapsInput.py`) initialise a second map only in debug mode (`bDebug or plotsInitialized()`) - not
reachable in normal play. So space content of round 8 reaches only C2C_Sol games and the player's Snofru map.

### Q2. Changing plots at run time

**Python API of this build** (`SRC\CvPythonPlotLoader.cpp` 29-147, `CyPlot.cpp` 358-430 - READ):

| call | signature | DLL call |
|---|---|---|
| `setTerrainType` | `(int eTerrain, bool bRecalculate, bool bRebuildGraphics)` | `CvPlot::setTerrainType` |
| `setPlotType` | `(PlotTypes e, bool bRecalculate, bool bRebuildGraphics)` | `CvPlot::setPlotType` |
| `setFeatureType` | `(int eFeature, int iVariety)` (-1 = variety by latitude) | `setFeatureType(e, v, bImprovementSet=false)` |
| `setImprovementType` | `(int eImprovement)` | `CvPlot::setImprovementType` |
| `setBonusType` | `(int eBonus)` | `CvPlot::setBonusType` |
| `setRouteType` | `(int eRoute)` | `setRouteType(e, bUpdatePlotGroups=True)` |
| tests | `canHaveImprovement(imp, team, bPotential)`, `canBuild(build, player, bTestVisible)`, `canHaveFeature(f)` (never over an existing feature), `canHaveBonus(b, bIgnoreLatitude)` | |
| other | `getUpgradeTimeLeft(imp, player)`, `changeImprovementUpgradeProgress(i)`, `setExtraYield(y, i)` (ADDS i), `setScriptData(str)` | |

**What the engine does** (`SRC\CvPlot.cpp`, READ):

| change | what is recalculated | what is NOT done |
|---|---|---|
| `setTerrainType` (6878-6924) | base yield delta -> `updateYield` -> the working city's yield totals and "reassign citizens" flag (7979-8015); plot group; movement hash; `RebuildPlot` graphics if asked | the feature, improvement, bonus and route stay even if no longer valid for the new terrain; no event fires |
| ... to a WATER terrain from land (or back) | `setPlotType` (6552-6850): **`erase()` (528-547) kills every unit and the CITY on the plot and removes bonus, improvement, route, feature, rivers**; area recalculation (possibly whole map); neighbours' water terrains rewritten | - never do this on a live map |
| `setPlotType` hills / flat / peak (land to land) | yield delta, sight, plot group, graphics; live precedent: fusion nukes (`PY\CvEventManager.py` 1266-1278) | |
| `setFeatureType` (6942-7087) | traceless, may replace a feature in one call; drops an improvement that requires the feature (ENGINE_FACTS_R6 corrections) | landmark caveat with MAP_PERSONALIZED (R6) |
| `setImprovementType` (7296-7485) | counts, plot-group bonus, yields, city health / happiness, AI best-build stale; fires `improvementBuilt` / `improvementDestroyed` to Python; resets upgrade progress | see the R6 warning: never "remove, test, put back" |
| `setRouteType` (7494-7565) | plot group bonuses, yields, `routeBuilt` event | |

* **Map category is live.** `CvPlot::getMapCategories()` returns the terrain's list (13457-13466); `isMapCategory`
  (CvGameCoreUtils.h 385-404) says "match" when either list is empty. Used for: unit entry (`CvUnit::canEnterPlot`,
  CvUnit.cpp 5754-5767), builds (CvPlot.cpp 3301), improvements (2922), bonuses (2850), feature-change builds
  (3448), spawns (CvGame.cpp 5974), and the city's buildings via the city plot (CvCity.cpp 18315). A unit standing on
  a plot whose category it no longer matches is NOT moved (`verifyUnitValidPlot` checks only domain and area,
  CvPlot.cpp 1391-1412); it just cannot re-enter.
* **Buildings never switch off on terrain.** `CvCity::checkBuildings` (CvCity.cpp 20430-20690) re-tests every turn only
  resources, war, civics, power, fresh water, population and banned religion. `PrereqOrTerrain`, `PrereqAndTerrain`,
  `PrereqOrImprovement`, `PrereqOrFeature` (`isValidTerrainForBuildings` 20187-20329) and map categories are checked
  only by `canConstruct`. Terraforming a city's radius therefore keeps every existing building; it only changes what
  can be built next.
* **Improvements are not removed by a terrain change.** Nothing re-tests `canHaveImprovement` after `setTerrainType`;
  the only automatic removal is in `doBonusDepletion` (CvPlot.cpp 855-858, depletion option only). An improvement that
  is invalid on the new terrain stays and works, but cannot be rebuilt or upgraded (upgrade requires
  `canHaveImprovement` of the next stage, 878).

**Live terraforming in C2C** (`R\builds.tsv`, `R\improvements.tsv` - READ):

| build | changes to | tech (era) | carried by | via placeholder improvement valid on |
|---|---|---|---|---|
| BUILD_TERRAFORM_LUSH / GRASS / PLAINS / ROCKY / MUDDY / TAIGA / TUNDRA / PERMAFROST / SCRUB / DESERT / DUNES (11) | the named Earth terrain | Weather Control (Transhuman, column 119) | UNIT_WORKER_ANDROID only | one step each (e.g. ICE->PERMAFROST->TUNDRA->TAIGA, DUNES->DESERT->SCRUB) |
| BUILD_TERRAFORM_MARS | TERRAIN_GREEN_MARS | Planetary Terraforming (Stellar, col. 125) | UNIT_MARTIAN_WORKER | all 7 Martian terrains |
| BUILD_TERRAFORM_MOON | TERRAIN_GREEN_MOON | Lunar Terraforming (Stellar, col. 127) | UNIT_LUNAR_WORKER | all 5 lunar terrains |
| BUILD_YOUNG_FOREST / PLANT_BAMBOO / PLANT_SAVANNA / PLANT_JUNGLE | `FeatureChange` | Guilds / Ecology | Park Ranger | Earth terrains |
| BUILD_PLACE_ASTEROID | improvement with `FeatureChangeTypes` + `bChangeRemove` places FEATURE_ASTEROIDS | Asteroid Belt Probes (Information) | captured asteroid / comet | space terrains |
| BUILD_PARATERRAFORMED_ASTEROID, BUILD_TERRAFORMED_PLANET | real improvements (10/3/3, 20/0/1), no terrain change | Paraterraforming / Ecosynthesis (Stellar) | space workers | asteroid / KBO / planet features |
| 6 more (neutron star, hyperspace, past, future, branespace, galaxy) | - | disabled techs: dead | | |

Plus Python: **PROJECT_EDEN_PROJECT** (Weather Control) terraforms every plot of the builder's team within 50 plots of
the city in one call - `setTerrainType(GRASS/PLAINS/TAIGA..., 1, 1)` and forests on grassland (`PY\CvEventManager.py`
1871-1922, READ); the DLL's global warming also rewrites terrains (CvGame.cpp 6464-6579).

How a terrain build works (READ): `CvPlot::canBuild` (3231-3456) requires the build's placeholder improvement to pass
`canHaveImprovement` (terrain list, map category, land / water / peak rules, `bOutsideBorders` lets it work on unowned
plots) and refuses when the plot already has the target terrain (3433-3442); on completion the placeholder is NOT
placed when the build has a TerrainChange / FeatureChange (9848-9854), a removable feature is cleared, then
`setTerrainType` / `setFeatureType` run (9891-9901). The improvement flags `bPlacesTerrain`, `bPlacesFeature`,
`bExtraterresial` are read and never used (only CvImprovementInfo.cpp read / copy lines). **It works on space terrain**
(TERRAFORM_MARS is exactly that). An existing improvement on the plot (e.g. a Martian farm) survives the terraform.
The AI does not model terrain change: `CvCityAI::AI_findBestImprovementForPlot` (CvCityAI.cpp 10111-10237) values the
placeholder as "nature yield + 0", so it can pick it only where no real improvement scores higher (GUESS: rare; not
seen in a game).

**What the round-6 Great Survey does safely** (`PY\Contrib\HzAtlas.py`, ENGINE_FACTS_R6 corrections - READ / RUN in
round-6 bench runs): one `MAP.plots()` scan; `pPlot.setFeatureType(iFeature, 0)` on free plots (533-543); the
"reserve" choice first `setImprovementType(-1)` then `setFeatureType` (797-829) - with the known side effects of
removing an improvement (pillage path). Candidates: `canHaveFeature` true (so no feature, no improvement unless the
reserve choice cleared it), no bonus, no other `_PLATY_` feature within 2 plots. It is a one-time global trigger whose
firing is its saved "done" flag. No pack Python changes a TERRAIN in a running game so far (no `setTerrainType` /
`setPlotType` in `PY\Contrib`) - round 8 would be the first; the Eden Project is the live C2C precedent.

### Q3. How to show terraforming safely

| way | what breaks | Python needed | verdict |
|---|---|---|---|
| (a1) Mars / Moon plots -> the LIVE `TERRAIN_GREEN_MARS` / `GREEN_MOON` | nothing structural: same map category (MARTIAN / LUNAR), so units, settlers, cities and the 173 / 163 category-keyed buildings are unaffected; +1 food; `bFound` turns on for Martian ice / desert / dunes; Martian mine / farm / colony and all lunar improvements already list the green terrains; 0 buildings need a Martian terrain, 2 Horizons buildings need LUNAR_RILLE / MARE in radius (keep some or accept); look = Earth grass texture | none (live builds) or the paced process below | **SAFE** |
| (a2) Venus -> a NEW terrain type (VENUSIAN) | loads like P2K's terrains; art can reuse a live define (GREEN_MARS reuses grassland); Venus improvements need merge entries to accept it; **save trap: `CvPlot::read` reads the terrain WITHOUT "allow missing" (CvPlot.cpp 10961 vs 10962-10966) and a missing class makes the save "not compatible" (CvTaggedSaveFormatWrapper.cpp 1386-1389)** - removing round 8 then breaks every save with one such plot unless a revert script ran first | process + revert script | **RISKY** |
| (a3) Mercury -> `TERRAIN_ASTEROID_SURFACE` ("mined away") | same categories (SOLAR_SYSTEM + JOVIAN), same yields, bFound 1; 18 buildings need MERCURY in radius and 2 improvements are Mercury-only: build them before the plots go | process or a new build | **SAFE** if the city plot is never changed |
| (a4) any land <-> water change (ice moon "opened" to SUBSURFACE_OCEAN, flooding) | `setPlotType` -> `erase()`: units killed, the city killed, bonus / improvement / route / feature removed, areas recalculated (CvPlot.cpp 528-547, 6552-6850) | - | **IMPOSSIBLE without harm** (engine change to skip `erase` - not small) |
| (b) new FEATURES on the old or green terrain | traceless placement (R6); a feature without `bNoImprovement` leaves improvements valid (CvPlot.cpp 2895); its yields add to the plot (`recalculateBaseYield` 7915-7954); it spreads on its own: `doFeature` (10595-10669) gives every featureless, unimproved plot each turn the chance (sum over its 4 cardinal neighbours that carry the feature of `iGrowth` + `iSpread`) x 1.25 (FEATURE_GROWTH_MODIFIER 25) / (100 x speed%) if `canHaveFeature` - on the player's Snail speed (600 %) a live `iGrowth` of 20 means 25 / 60,000 per neighbour per turn, i.e. practically nothing: a visible spread needs `iGrowth` in the thousands (GUESS: no upper limit in the code; tune in a test); `bCanGrowAnywhere` adds the chance on plots with NO neighbour too (avoid); only one feature per plot (blocks other features and natural wonders) | optional (seed plots) | **SAFE** |
| (c) IMPROVEMENT chains that upgrade | standard; upgrades only advance while the plot is WORKED (or with `bUpgradeRequiresFortify`) (CvPlot.cpp 652-655), and only when the next stage is valid there (878) - so a stage can be gated by tech or by terrain; every upgrade goes through `setImprovementType`, which fires `improvementBuilt` to Python (7463-7466); time = `iUpgradeTime` x speed hammer % x improvement % of the GAME's current era (CvGame.cpp 3181-3193; the game era is the average over all players incl. NPCs - Ancient in the player's game, memory `c2c-performance-findings`) | optional: an `onImprovementBuilt` hook can change the terrain when the last stage appears | **SAFE** (AI values it by yields) |
| (d) mix | - | - | **recommended**, see below |

**Recommended mix.**
1. Mars and the Moon use the existing green terrains. The live builds already let the player terraform plot by plot
   (Stellar era). Round 8 adds content that NEEDS green terrain: improvements valid only on GREEN_MARS / GREEN_MOON,
   buildings with `PrereqOrTerrain` GREEN_*, and features ("lichen mats", "pioneer forest", "meltwater meadows") whose
   `TerrainBooleans` list only the green terrains and that grow by `iGrowth` - the engine then spreads green on its own.
2. A paced planet-wide process (a project / wonder starts it; a turn hook converts N plots per turn of the owner's body:
   `setTerrainType(iGreen, True, True)`), choosing plots next to green ones, skipping city plots, natural-wonder plots
   (`HzAtlas.isNaturalWonderPlot`), water, peaks, and plots whose bonus would lose its terrain if that matters.
3. Venus and Mercury: either features only (aerostat gardens, sunshade fields; Mercury "strip-mine scars") - fully
   save-safe - or (Venus) a new terrain with a mandatory revert step in the uninstall. Mercury: convert to
   ASTEROID_SURFACE (a3).
4. Ice moons: features ("melt shafts", "cryovolcanic vents", "subsurface harbours") + buildings; never water.

**Python for the process** (2.4 syntax; patterns proven by HzAtlas / HzTapestry):
* candidate list per body built once: one `MAP.plots()` pass (about 0.05 s on 21,600 plots, Q8), filter by terrain;
  keep it in a module-level cache, rebuild on load; persist only a progress counter with
  `SdToolKit.sdSetGlobal("Horizons", key, value)` (never `CyGame.setScriptData`, R6 fact 15);
* per turn: pick with `GAME.getSorenRandNum` (keeps the game deterministic), call `setTerrainType(t, True, True)`;
  optionally `setFeatureType(f, -1)` on a few;
* never call during map load; never on water / city plots; re-check `getTerrainType()` before changing (the player's
  workers may have terraformed meanwhile).

**Can a new TERRAIN type be added at all?** Yes (READ): `CIV4TerrainInfos` loads from modules (P2K does; terrains load
before features, routes, improvements and builds: CvXMLLoadUtilitySet.cpp 782-836), every per-terrain array is sized
at load and remapped by name in saves. Needed: a `TerrainInfo` (template in section 3), text keys, and an art define.
Zero-art option: point `ArtDefineTag` at a live define (P2K precedent: GREEN_MARS / GREEN_MOON / MARTIAN_DESERT use
Earth defines). Own look: a `TerrainArtInfo` (XSD-validated: Path, Grid, Detail, Button, LayerOrder, AlphaShader,
TextureBlend01-15, READ in `P2K_CIV4ArtDefines_Terrain.xml`) plus its blend .dds (the live ones are e.g.
`Art/Terrain/Textures/venusblend.dds`; their tile layout was not examined - GUESS that a copy-and-repaint of a live
blend texture works) - the pack has never made one (art risk, UNVERIFIED). Costs: the save trap above; worker AI and automated workers will not seek the terrain; improvements and
buildings must be told about it.

### Q4. Improvements, builds, routes

**Counts** (`R\improvements.tsv`, `R\builds.tsv`): 265 improvements, 302 builds, 21 routes. Live merge entries into
improvements: 13 (batch TR, `BonusTypeStructs` + restated `PropertyManipulators`) - **RUN: "improvement merge entries
work"** (round-7 stage 2b, runs r7s4y / r7s5, memory `tapestry-round`). Merges UNITE per-index lists: bonuses, and
`TerrainMakesValids` / `FeatureMakesValids` (CvImprovementInfo.cpp 1016-1037, READ; terrain-list merge not yet run).

**Buildable improvements by terrain group and era** (`R\terrain_gaps.tsv`; non-military, not placeholders, not disabled):

| group | Prehist. | Ancient | Classical | Medieval | Renaiss. | Industrial | Atomic | Information | Nanotech | Transhuman | Stellar |
|---|---|---|---|---|---|---|---|---|---|---|---|
| sea | fishing boats, whaling boats, kelp | - | - | whaling ships | - | - | offshore platform, sea mill, tidal harness, marine preserve | submerged town | extraction facility | - | - |
| grass / plains / lush | seed camp, cottage | farm, hamlet | village, workshop | town | - | suburbs, factory | manuf. complex, mod. windmill, solar | - | vertical farm | - | - |
| desert / dunes / salt | desert camp, salt gatherer | geoglyph | workshop | - | - | factory | groundwater well, solar, mod. windmill | - | - | - | - |
| tundra / taiga / permafrost / ice | - | - | workshop | - | - | factory | manuf. complex, mod. windmill | - | vertical farm | - | - |
| rocky / badland / jagged | stone tools | mine, quarries | workshop | - | shaft mine | factory | modern mine, well | - | - | - | - |
| marsh | wetlands camp | farm | - | - | - | - | - | - | vertical farm | - | - |
| hills | stone tools | mine, early quarry | - | windmill | shaft mine | - | modern mine | - | - | core mine | - |
| peak | - | - | - | mountain mine, Machu Picchu | - | radio tower | - | - | - | - | - |
| Moon | - | - | - | - | - | - | - | - | 13 (bases, mines, colony habitats S-M-L-XL, hydroponics ...) | lunar arcology | - |
| Mars | - | - | - | - | - | - | - | - | Martian mine, 7 colony improvements | Martian farm | (terraform build only) |
| Venus | - | - | - | - | - | - | - | - | colony solar array | surface mine, aerial farm | - |
| Mercury | - | - | - | - | - | - | - | - | - | solar array, colony | - |
| Galilean / Titan / ice moons | - | - | - | - | - | - | - | - | - | Jovian lunar base -> arcology | - |
| giant planets | - | - | - | - | - | - | - | - | - | - | Jovian scoop, floating city |
| orbit / cislunar | - | - | - | - | - | - | space station 1 | stations 2-3, space solar array | HZ habitat outpost | expansion module, HZ cluster | HZ archipelago |
| inner / outer / TNO space | - | - | - | - | - | - | - | - | solar trading post, HZ outpost | solar concentrator, HZ cluster, HZ mirror swarm | satellite station, arcology moon, HZ archipelago |
| asteroids / KBO | - | - | - | - | - | - | - | asteroid mine | - | - | paraterraformed asteroid |

Resource chains (farm, plantation, pasture, mine ...) are in `ENGINE_FACTS_R7_BONUS.md` 4.3 and are not repeated.
**Gaps**: sea from Classical to Industrial and after Nanotech (fishing boats never upgrade); desert Medieval-Industrial;
tundra / taiga / ice have nothing of their own in any era; marsh and peaks after Industrial; Earth after Nanotech
(only core mine, hybrid forest, Weather Control terraforms); Mars, Venus, Mercury and the ice moons after Transhuman;
**no improvement anywhere requires a green terrain**; nothing for Venus' clouds, Mercury's poles or Titan's seas.

**Military improvements** (`bMilitaryStructure`): abatis/thorn hedge -> wooden palisade -> fort -> command bunker ->
command center; wooden -> stone -> steel watchtower -> radar tower; fortified cave (+cache); aquatic anti-air defence
and aquatic forcefield (Nanotech / Transhuman, sea); cislunar base (CISLUNAR_SPACE), listening node (cislunar / orbit),
solar system base (inner / outer / TNO space). **None on the Moon, Mars, Venus, Mercury or any moon surface.** The AI's
best-build search skips military structures (CvCityAI.cpp 10178); the fort family is a universal trade-bonus
provider (ENGINE_FACTS_R7_BONUS 4.5).

**Routes** (`R\routes.tsv`, READ): Earth trail(1) path(2) road(3) paved road(4, stone) railroad(5) highway(6) electric
railroad(7) maglev(8) vactrain(9) gravity train(10, Transhuman) jumplane(11, Teleportation, Stellar); tunnel
(`bSeaTunnel`). Space: lunar path (1, Nanotech, lunar bulldozer / lunar worker), orbital trajectory (1, Adv. Env.
Systems, cislunar worker), planetary maglev (2, Supersonic Rails, needs plastic; Martian / Venus / lunar workers),
solar trajectory (2, Astrogation Constellation - Transhuman, solar worker). Wormhole / compact / mega wormhole /
hyperlane / aspatial route are on disabled techs. **No space route after Transhuman.** No RouteInfo carries map
categories; a space route is kept in space only because its build sits on space-only workers.
* A new route = `RouteInfo` (iValue, iMovement, iFlatMovement, optional PrereqBonus / PrereqOrBonuses, Yields) +
  `BuildInfo` with `RouteType` + unit merge entries adding the build. Pure XML, SAFE (same loader path as the OT builds).
* AI: `CvPlayer::getBestRoute` (CvPlayer.cpp 7771-7876) picks, per plot, the valid route with the highest
  1000 x iValue (+100 x yield difference - build cost), caches the best route once per player per turn and has a known
  tie problem for equal values (comment 7785-7791) - give a new route a value no live route has on the same terrain.
  Automated workers use the same path (rebuilt3 answers the Python `canBuild` callback in the DLL for non-bonus builds).

**What a new improvement needs so AI workers build it** (READ; ENGINE_FACTS_R7_BONUS 9, `staging\OT\notes_OT.md`):
1. a `BuildInfo` naming it (the AI only considers improvements with a build: `canBuildImprovement` CvPlot.cpp
   2858-2869, `CvWorkerService::GetFastestBuildForImprovementType`), whose `PrereqTech` the team has;
2. `iTime` below 10000 (the fastest-build search starts at 10000; OT notes);
3. the build on the units that can stand there (unit merge entries: `Type`, `Builds`, `<FormationType>FORMATION_TYPE_
   DEFAULT</FormationType>`; units lose 5 tags in a merge - memory `c2c-merge-entry-losses`);
4. a yield worth more than what stands there: value = 10 x food + 8 x production + 6 x commerce (+ bonus terms),
   minus the current improvement's value (CvCityAI.cpp 10214-10229);
5. not `bMilitaryStructure` (skipped) and not `bGraphicalOnly` with a terrain change if the AI should understand it
   (the AI never values the terrain change itself).
Automated workers replace hand-placed improvements worth less unless the player option "leave old improvements" is on.

### Q5. Animals

**Live numbers** (`R\animal_units.tsv`, `R\spawns.tsv`, `R\animal_links.py` - READ): 233 units with `Combat`
UNITCOMBAT_ANIMAL (198 wild in `XML\Units\U_Animals_CIV4UnitInfos.xml`, 43 tamed in `zU_Animals_Tamed`, dogs, the
Megafauna module's cats / mapinguari / war rhino), 24 UNITCOMBAT_SEA_ANIMAL, 194 subdued (`U_Animals_Subdued`).
Wild = sub-combat UNITCOMBAT_WILD (`CvUnitInfo::isWildAnimal`, CvUnitInfo.cpp 2455). **Every animal unit is
MAPCATEGORY_EARTH; no animal exists in space or on another world.** 287 SpawnInfos (286 in `XML\Units\CIV4SpawnInfos.xml`,
1 Megafauna): PREY 139, BEAST 43, PREDATOR 41, BARBARIAN 41, NEANDERTHAL 22, INSECT 1.

**How spawning works** (`CvGame::doSpawns` / `enumSpawnPlots`, CvGame.cpp 5904-6333 - READ), per spawn rule, per turn,
for its NPC player:
* gate: `PrereqTech` / `ObsoleteTech` (any PC team), else `iStartDate` / `iEndDate` by game year; `bTreatAsBarbarian` off
  with "no barbarians";
* a full pass over all map plots; a plot qualifies if no other player's unit is on it, the plot matches the UNIT's map
  categories (5974), a wild animal is not on an owned plot unless `iAnimalIgnoresBorders` (and improvements / cities
  likewise), hills / flatlands flags (`bHills`, `bFlatlands`), latitude (`iMinLatitude` / `iMaxLatitude`,
  `bLatitudeAbs`), longitude (`iMinLongitude` / `iMaxLongitude`, wrapping), `bFreshWaterOnly`, then: a listed bonus on
  the plot, or (no feature) a listed terrain, or (feature) a listed feature + optional `FeatureTerrainTypes`; peaks only
  with `bPeaks`; `bNotInView`; an optional `SpawnCondition` (BoolExpr);
* rate: `iTurns` and / or `iGlobalTurns` (x valid plots / 100), speed-normalised x (hammer% + 666) / 300, civ spawn
  modifier, divided by the `rateOverrideDefineName` define (ANIMAL_SPAWN_MODIFIER); density caps
  `iMinAreaPlotsPerPlayerUnit`, `iMinAreaPlotsPerUnitType` (areas > 49 plots), `iMaxLocalDensity` (7x7, same area);
  a safety valve stops all spawns of a player above MAX_BARB_UNITS_FOR_SPAWNING.
In the player's game Earth is mostly owned (161 cities), so new Earth animals would appear mainly on unowned land and in
space only if their map category allows (space bodies are largely unowned).

**What the player gets** (READ): a kill rolls `KillOutcomes` - OUTCOME_SUBDUE (e.g. okapi 10 %, unit sent to a city
from Sedentary Lifestyle) or OUTCOME_HUNTING_KILL (food / production). A subdued unit carries a `<Buildings>` list it
can join a city as: its own `BUILDING_FOLKLORE_<ANIMAL>` (135 folklore buildings, `XML\Buildings\zFolklore_CIV4BuildingInfos.xml`,
need BUILDING_FOLKLORE_REQUIREMENT, +1 production then commerce shifts by lifestyle tech), and shared families (counts =
links from subdued units): Governor's Pets / Menagerie 346, Enclosure_* 191 (14 enclosure buildings), military / naval
animal mascot 205, Master Hunter 69, Camp_<animal> 45, Feather worker 34, Herd_<animal> 34 (18 herd buildings),
Marine Institute 23, carnival acts 17, Wonders of the Deep 15, Remains_<extinct animal> 12, dog kennels / trainers,
snake pit, traps, fur farm, aviaries, falconry, Zoo, Carnival, Taxidermist. 82 subdued units have an `Action`
MISSION_ANIMAL_COMBAT (arena outcomes), 4 MISSION_BUILD_DOMESTICATED_HERD; 98 carry a `Heritage`
(HERITAGE_FOLKLORE_<ANIMAL>, 208 HeritageInfos in `XML\Civilizations\HeritageInfos.xml`). Round 7 added map
resources, not animals.

**Authoring one new animal** (all XML except the model; template in section 3):
1. wild unit (~90 lines: combats incl. WILD + size / speed / quality sub-combats, MAPCATEGORY, UNITAI_ANIMAL,
   `iAnimalIgnoresBorders`, impassable terrains / features, `KillOutcomes` subdue + hunt);
2. subdued unit (~80 lines + an animal-combat Action block if wanted; `<Buildings>` naming the families it fits);
3. `BUILDING_FOLKLORE_<X>` (+ art define with a button), optional `HERITAGE_FOLKLORE_<X>` (GUESS: HeritageInfos load
   from a module like other classes - not checked);
4. SpawnInfo; texts (two unit names, folklore building, help shares the generic pedia keys); buttons;
5. unit art define: a skinned, animated NIF + KFM. The pack cannot make those (art3d is static). Workable: texture
   swap of a live animal (copy the donor folder byte for byte, repaint the texture under its original name -
   ENGINE_FACTS_R7_BONUS (b), C2C's bison = cow, walrus = sea lion, mammoth = elephant precedent), or a static model.

**Missing well-known animals** (checked against all live unit types): leopard, puma / cougar, coyote / jackal, yak,
takin, gaur / aurochs, water buffalo, Irish elk (Megaloceros), pangolin, hedgehog, hare, bats, kiwi, dodo, albatross,
pelican, condor, stork / crane, hornbill, quetzal, anaconda, Gila monster, axolotl / salamander, piranha,
electric eel, octopus, jellyfish, sperm whale, blue whale, manatee, elephant seal, megalodon, terror bird,
Diprotodon, cave hyena, short-faced bear, scorpion. Donor models that look right after a repaint (GUESS, from body
shape only): leopard / puma <- panther or jaguar; coyote / jackal <- wolf, dingo, fox; yak / takin <- muskox or bison;
aurochs / gaur / water buffalo <- cow or cape buffalo; Irish elk <- stag deer / moose; pangolin <- armadillo / anteater;
dodo <- turkey; condor <- vulture; albatross / pelican <- gull or booby; stork <- flamingo; anaconda <- ball python; sperm / blue whale <- humpback or minke whale; octopus <- giant squid; manatee <- dugong; elephant
seal <- sea lion; megalodon <- great white; terror bird <- ostrich / emu / moa; Diprotodon <- wombat; cave hyena <-
hyena; short-faced bear <- cave bear / grizzly. Space "animals" (Martian / Europan life) are possible in XML (unit
`MapCategoryTypes` MARTIAN etc. + a spawn rule listing those terrains), but nothing like them exists to copy art from.

### Q6. Native cultures

**The system** (READ):
* 399 `BUILDING_CULTURE_<X>` in `Modules\Cultures\Cultures_CIV4BuildingInfos.xml` (special building
  SPECIALBUILDING_C2C_CULTURE, `iMaxGlobalInstances 1` = one per world, `bNoLimit`, `iConquestProb 100`, nuke immune).
* Prerequisites: MAPCATEGORY_EARTH; `PrereqTech` (any era, e.g. Tattoos, Code of Laws, Masonry); `RawVicinityBonus`
  (a map resource in the radius, e.g. Maori = prime timber, Masai = cow); sometimes `PrereqOrFeature` (Masai: savanna),
  `bWater`; and `PrereqInCityBuildings` = the region pair `BUILDING_C_AC_<REGION>` or `BUILDING_C_L_<REGION>`.
  8 regions: African, Asian, European, Middle Eastern, Neanderthal, North American, Oceanian, South American
  (`XML\Buildings\zCultures_CIV4BuildingInfos.xml`).
* Where the region buildings come from: a civilization's `FreeBuildings` give `BUILDING_C_N_<R>` (native) and
  `BUILDING_C_AC_<R>` (the capital); settlers of a civ whose civ has C_N_<R> get PROMOTION_CULTURE_<R>
  (`CvEventManager.freePromotions`, PY\CvEventManager.py 640-656), and a city founded by such a unit gets
  `BUILDING_C_L_<R>` (`onCityBuilt`, 2374-2378). So a culture is buildable in the capital and the settler-founded
  cities of a civilization of its region - by AI and human alike, first come first served.
* Effect: +1 culture and `ExtraFreeBonuses` `BONUS_<X>` (a non-map bonus of BONUSCLASS_CULTURE with its own
  `ART_DEF_BONUS_<X>`, glyph index shared by all culture bonuses) -> the culture's units (404 in
  `Cultures_Cultural_CIV4UnitInfos.xml`, `<BonusType>BONUS_<X>` + normal tech, e.g. UNIT_TEWHATEWHA) and heroes (404 in
  `Cultures_Heroes_CIV4UnitInfos.xml`, world-unique, e.g. UNIT_AL_MANSUR needs BONUS_ABBASID), and a few shared buildings
  that accept any of several culture bonuses (e.g. BUILDING_DANCE_HAKA, `Cultures\zDepend_CIV4BuildingInfos.xml`).
* **The pack's 20 civilizations** (LD 4, AP 8, AQ 8; `Modules\Horizons\Horizons_{LD,AP,AQ}_CIV4CivilizationInfos.xml`)
  each give C_N_ + C_AC_ of their region (Scythia, Phoenicia, Armenia, Georgia = Middle Eastern; Tibet, Vietnam,
  Chola = Asian; Majapahit = Oceanian; Poland, Hungary, Venice, Huns = European; Benin, Nubia, Swahili, Kongo =
  African; Mapuche, Gran Colombia = South American; Shawnee, Haiti = North American). 18 of them have a matching
  culture building already; **Majapahit and Shawnee have none.** LD's merge entries for 8 core civilizations carry no
  FreeBuildings.

**Candidates absent from the mod** (`R\culture_gaps.txt`: no BUILDING_CULTURE_ / BONUS_ / CIVILIZATION_ of the name;
names checked as whole words against every live Type; note existing near-equivalents: CHIPPEWA = Ojibwe, ARAWAK ~
Taino, FUEGIAN ~ Selk'nam, NAZCA = Nasca; Garamantes, Rajput, Soninke, Cossack, Tehuelche, Oromo exist only as UNITS
of other cultures, Chandragupta Maurya as a hero, Yoruba and Sikh as religions, Teotihuacan / Harappan as wonders):
* Oceanian: **Majapahit**, Srivijaya, Balinese, Bugis, Toraja, Lapita, Palauan, Moriori
* North American: **Shawnee**, Muscogee (Creek), Choctaw, Lenape, Mi'kmaq, Powhatan, Calusa, Tlingit, Salish,
  Shoshone, Pawnee, Aleut
* South / Central American: Tiwanaku, Teotihuacan (as a people), Lenca, Guna, Charrua, Marajoara
* African: Yoruba, Igbo, Wolof, Mossi, Kuba, Shona, San, Xhosa, Amhara, Meroitic Kush (KUSHITE exists - choose
  carefully), Dogon, Buganda
* Middle Eastern / Central Asian: Elamite, Urartian, Kassite, Aramean, Palmyrene, Circassian, Sogdian, Tocharian,
  Kyrgyz, Yuezhi, Rouran
* Asian: Goguryeo, Silla, Balhae, Yayoi, Ryukyuan, Tangut (Western Xia), Nanzhao, Jurchen, Pyu, Mon, Lao, Hmong,
  Gupta, Pallava, Pandya, Vijayanagara, Maratha, Ahom
* European: Nuragic (Sardinian), Mycenaean, Frisian, Novgorod
Each needs a region (one of the 8) and a resource in its radius that fits.

### Q7. Natural wonders and map resources after rounds 6 and 7

(`R\nw_counts.py` - READ)
* **68 natural wonders** (`_PLATY_` features, not graphical-only): 22 core, 28 Horizons Earth (AN), 18 Horizons space
  (AS: Io, Europa, Enceladus, Umbriel, Triton, Callisto, Titan, 2 Moon, Mercury, Venus highlands, 2 Mars, Jupiter,
  Saturn, Neptune, Arrokoth, Halley). Features in all: 147.
* **135 map resources** (106 core, 12 P2K, 17 Horizons TR); classes CROP 24, LUXURY 25, PRODUCTION 22, STRATEGIC 20,
  LIVESTOCK 12, SEAFOOD 9, MISC 23. No map resource carries a non-Earth map category.
* **Glyph cells are used up**: round 7's 17 resources took the 17 empty cells 233-249 of `GameFont.tga` /
  `GameFont_75.tga` (`HZ\tools\R7_TOOLS.md` "The font unit"); an index beyond the grid is unverified. New resources
  must SHARE an existing glyph index (harmless, ENGINE_FACTS_R7_BONUS 3.2) or the texture must grow (untested).
* What round 8 must not break:
  1. New natural wonders: name `FEATURE_PLATY_HZ_NW_<NAME>`, `iAppearance -1`, >= 1 food or production (R6
     corrections) - AND add the name to HzAtlas' tables: a `FEATURE_PLATY_HZ_*` that is in neither EARTH_NAMES nor
     SPACE_NAMES is placed "like a space wonder, no quota" (`PY\Contrib\HzAtlas.py` 194-217); the Earth quota per world
     size (Duel 8 ... Large 24, else 28) is in `_earthQuota` (233-243). Non-wonder features (terraform greenery)
     must NOT contain `_PLATY_` (the placer, the reveal popup, the pedia list and `isNaturalWonderPlot` key on it).
  2. The Great Survey has already fired in the player's game (non-recurring global trigger); new wonders reach that
     game only through a new event.
  3. Terraforming must skip natural-wonder plots (their `TerrainBooleans` / models assume the old ground) and city
     plots.
  4. New or changed map resources: re-run the placement simulator (`HZ\content\r7\bonus_probe\sim_bonus.py`, emulates
     the DLL on Sol maps) and keep class / order rules (T1, T3, T7 of ENGINE_FACTS_R7_BONUS). A terraformed plot can
     receive a resource later through `doBonusDiscovery` only if some map resource lists the green terrain (none does
     today).
  5. The core volcano event protects natural-wonder plots through HzAtlas (`canDoNewVolcano`,
     `PY\EntryPoints\CvRandomEventInterface.py` 5986-5992) but may overwrite any other feature on its plot (Earth).

### Q8. Performance

* Python whole-map pass in the player's save: `HzTapestry.prospectReport()` over 21,600 plots (2+ engine calls per
  plot) **0.052 s**; a plain `canHaveBonus` count for 17 resources over all plots 0.31 s (**RUN**, `bench\out\r7s7a\
  bench.log`, `TXB` / `R7 OK TX P3` lines). So about 1-2.5 microseconds per engine call from Python.
* Engine-side trigger scans: 0.7 ms per whole-map plot trigger (RUN, r6save, memory `atlas-bench-findings`).
* The player's whole wait after End Turn is ~17 s (memory `c2c-performance-findings`); a once-per-turn whole-map
  Python scan would add ~0.05 s (0.3 %) - acceptable, but unnecessary: cache candidate plot indices per body (one pass
  on load or first use) and touch a few plots per turn. `setTerrainType` on a land plot costs a yield update, a plot
  group check (cheap when the plot stays connected, CvPlot.cpp 8750-8789) and one plot graphics rebuild - negligible
  for a handful per turn (GUESS on the exact time: not measured).
* Native costs that grow with content (READ, not measured): `doFeature` runs on every featureless plot every turn
  and loops over all 147 feature types (CvPlot.cpp 10611-10668) - +N features = +N cheap checks per plot; each new
  SpawnInfo adds one full-map C++ pass per turn for its NPC player (CvGame.cpp 5962-6064; most plots fail at the first
  tests) - GUESS: well below 1 ms each; measure if more than ~30 animals are added.

---

## 3. Author checklist / templates (taken from live entries that work)

### 3.1 A terrain-changing build (pattern of the live BUILD_TERRAFORM_MARS; example: Mercury strip-mined to rubble)

`Horizons_<B>_CIV4ImprovementInfos.xml` - the placeholder (never placed on the map; it only says WHERE the build works):
```xml
<ImprovementInfo>
	<Type>IMPROVEMENT_HZ_STRIPMINE_MERCURY</Type>
	<Description>TXT_KEY_BUILD_HZ_STRIPMINE_MERCURY</Description>
	<Civilopedia>TXT_KEY_IMPROVEMENT_LAND_WORKED_PEDIA</Civilopedia>
	<ArtDefineTag>ART_DEF_IMPROVEMENT_TERRAFORM_GRASS</ArtDefineTag>   <!-- an EXISTING improvement art define -->
	<PrereqTech>TECH_...</PrereqTech>                                  <!-- same tech as the build -->
	<bExtraterresial>1</bExtraterresial>                               <!-- read, unused; kept for symmetry -->
	<iAdvancedStartCost>-1</iAdvancedStartCost>
	<iAirBombDefense>-1</iAirBombDefense>
	<bOutsideBorders>1</bOutsideBorders>                               <!-- lets it work on unowned plots too -->
	<TerrainMakesValids>
		<TerrainMakesValid><TerrainType>TERRAIN_MERCURY</TerrainType><bMakesValid>1</bMakesValid></TerrainMakesValid>
	</TerrainMakesValids>
	<bPlacesTerrain>1</bPlacesTerrain>                                 <!-- read, unused -->
	<bGraphicalOnly>1</bGraphicalOnly>                                 <!-- keeps it out of the pedia lists -->
</ImprovementInfo>
```
`Horizons_<B>_CIV4BuildInfos.xml`:
```xml
<BuildInfo>
	<Type>BUILD_HZ_STRIPMINE_MERCURY</Type>
	<Description>TXT_KEY_BUILD_HZ_STRIPMINE_MERCURY</Description>
	<PrereqTech>TECH_...</PrereqTech>
	<iTime>2500</iTime>                                  <!-- < 10000; TerrainStructs could add time per terrain -->
	<iCost>30</iCost>
	<bKill>0</bKill>
	<ImprovementType>IMPROVEMENT_HZ_STRIPMINE_MERCURY</ImprovementType>
	<TerrainChange>TERRAIN_ASTEROID_SURFACE</TerrainChange>   <!-- or FeatureChange FEATURE_... -->
	<EntityEvent>ENTITY_EVENT_BUILD</EntityEvent>
	<HotKey>KB_T</HotKey><bCtrlDown>1</bCtrlDown><iHotKeyPriority>0</iHotKeyPriority>
	<Button>Art/Interface/Buttons/...dds</Button>
</BuildInfo>
```
`zDepend_Horizons_<B>_CIV4UnitInfos.xml` (OT pattern, RUN in round 3): `Type`, `Builds` (only the new builds; the
lists are united), `<FormationType>FORMATION_TYPE_DEFAULT</FormationType>`; restate `CivilizationNames`,
`ExtraHoverText`, `iAttackCombatModifier`, `iDefenseCombatModifier` if the live unit has them. Workers that can stand on
Mercury: UNIT_MAGSAIL_WORKER, UNIT_NANOWORKER, UNIT_COSMIC_WORKER. Easy to get wrong: a FeatureChange build also
needs the feature's map categories to match the plot (CvPlot.cpp 3448); the build is refused on a plot already of the
target terrain; the AI does not value the change.

### 3.2 An improvement that exists only on green terrain, growing in stages

```xml
<ImprovementInfo>
	<Type>IMPROVEMENT_HZ_MARTIAN_MEADOW</Type>
	<Description>...</Description><Civilopedia>...</Civilopedia>
	<ArtDefineTag>ART_DEF_IMPROVEMENT_HZ_MARTIAN_MEADOW</ArtDefineTag>
	<PrereqTech>TECH_PLANETARY_TERRAFORMING</PrereqTech>
	<ImprovementUpgrade>IMPROVEMENT_HZ_MARTIAN_PRAIRIE</ImprovementUpgrade>
	<iUpgradeTime>20</iUpgradeTime>                       <!-- x speed hammer % x game-era %; advances only while WORKED -->
	<TerrainMakesValids>
		<TerrainMakesValid><TerrainType>TERRAIN_GREEN_MARS</TerrainType><bMakesValid>1</bMakesValid></TerrainMakesValid>
	</TerrainMakesValids>
	<YieldChanges><iYieldChange>3</iYieldChange><iYieldChange>0</iYieldChange><iYieldChange>1</iYieldChange></YieldChanges>
	<ImprovementPillage>...</ImprovementPillage>
	<iPillageGold>...</iPillageGold>
</ImprovementInfo>
```
Each stage needs its own build only if workers should be able to build it directly (OT: one build per stage). Art:
static NIF, `KFM` empty (82 of 173 live improvement art defines; ENGINE_FACTS_R7_BONUS 9). Value against the Martian
farm (15/1/3) and mine, or the AI and automated workers will keep the farm (10F / 8P / 6C rule).

### 3.3 A greenery feature that spreads by itself (zero art: reuse a live define)

```xml
<FeatureInfo>
	<Type>FEATURE_HZ_MARS_LICHEN</Type>                    <!-- never "_PLATY_" -->
	<Description>...</Description><Civilopedia>...</Civilopedia>
	<ArtDefineTag>ART_DEF_FEATURE_VERY_TALL_GRASS</ArtDefineTag>   <!-- static single model (wheat.nif); sharing is live practice -->
	<YieldChanges><iYieldChange>1</iYieldChange><iYieldChange>0</iYieldChange><iYieldChange>0</iYieldChange></YieldChanges>
	<iMovement>0</iMovement>
	<iSeeThrough>1</iSeeThrough>
	<iAppearance>-1</iAppearance>                          <!-- else map generation / start sweetening plants it -->
	<iGrowth>2000</iGrowth>                                <!-- tune: 25 = invisible at Snail speed (Q3 b) -->
	<TerrainBooleans>
		<TerrainBoolean><TerrainType>TERRAIN_GREEN_MARS</TerrainType><bTerrain>1</bTerrain></TerrainBoolean>
	</TerrainBooleans>
</FeatureInfo>
```
Leave out `bNoImprovement` (improvements stay buildable), `bCanGrowAnywhere` (would seed itself everywhere) and
`MapCategoryTypes` (empty = everywhere). Growth needs a plot with NO improvement. Own models: art3d static NIF in a
`FeatureArtInfo` with `TILE_ART_TYPE_NONE` and one `FeatureArtPiece` (`Horizons_AS_CIV4ArtDefines_Feature.xml`;
the file is XSD-validated, element order as there), soft-blended ground, no plot-sized plate (memory
`c2c-3d-model-pipeline`).

### 3.4 Adding a terrain to a live improvement (merge entry; union per index)

```xml
<ImprovementInfo>
	<Type>IMPROVEMENT_VENUS_AERIAL_FARM</Type>
	<TerrainMakesValids>
		<TerrainMakesValid><TerrainType>TERRAIN_HZ_VENUS_GARDEN</TerrainType><bMakesValid>1</bMakesValid></TerrainMakesValid>
	</TerrainMakesValids>
</ImprovementInfo>
```
No other tag. The P2K space improvements have no `PropertyManipulators` (nothing to restate); Earth chains do (list in
ENGINE_FACTS_R7_BONUS 4.2). The bonus-list merge is RUN (round 7); the terrain-list merge uses the same code shape
(CvImprovementInfo.cpp 1016-1026) but is UNTESTED - test G-W4.

### 3.5 A new terrain type (only if accepted with its uninstall cost)

```xml
<TerrainInfo>                                            <!-- copy of the live TERRAIN_GREEN_MARS -->
	<Type>TERRAIN_HZ_VENUS_GARDEN</Type>
	<Description>...</Description><Civilopedia>...</Civilopedia>
	<ArtDefineTag>ART_DEF_TERRAIN_LUSH</ArtDefineTag>      <!-- a live define: no new art -->
	<bFound>1</bFound>
	<iBuildModifier>50</iBuildModifier>
	<iCultureDistance>2</iCultureDistance>
	<iHealthPercent>-15</iHealthPercent>
	<iMovement>3</iMovement>
	<Yields><iYield>1</iYield><iYield>0</iYield><iYield>2</iYield></Yields>
	<Button>Art/Interface/Buttons/WorldBuilder/...dds</Button>
	<WorldSoundscapeAudioScript>ASSS_TUNDRA_SELECT_AMB</WorldSoundscapeAudioScript>
	<MapCategoryTypes><MapCategoryType>MAPCATEGORY_VENUSIAN</MapCategoryType></MapCategoryTypes>
</TerrainInfo>
```
Plus: merge entries for every Venus improvement that should work on it (3.4); a build or the Python process to create
it; an uninstall step that turns every such plot back (`setTerrainType(TERRAIN_VENUS, True, True)`) BEFORE the
files go, because a save holding an unknown terrain is refused.

### 3.6 The paced terraforming process (Python 2.4 sketch; hook pattern of `Contrib\HorizonsBench.py` 59-94)

```python
# Contrib\HzGreening.py - registered by an <init module="HzGreening"/> line in Assets\Config\init.xml (core edit)
def init():
	import CvEventInterface                     # exactly as HorizonsBench._install (86-94)
	em = CvEventInterface.getEventManager()
	em.addEventHandler("BeginPlayerTurn", onBeginPlayerTurn)
	em.addEventHandler("OnLoad", _reset)

_cand = None                                   # {body: [plot index, ...]} rebuilt after load, never saved

def onBeginPlayerTurn(argsList):
	iTurn, iPlayer = argsList
	# only for players whose process is running (e.g. a world-unique project / building flag) -> return early otherwise
	# progress counters: SdToolKit.sdGetGlobal / sdSetGlobal("Horizons", key, value) - never CyGame.setScriptData
	# pick N plots with GAME.getSorenRandNum among cached candidates; for each, re-check getTerrainType(), not isCity(),
	# not HzAtlas.isNaturalWonderPlot(p), not isWater(); then p.setTerrainType(iGreen, True, True)
```
Easy to get wrong: work only in turn events (never during load or map generation); never touch water / land type;
never `setScriptData` on CyGame; keep it deterministic (`getSorenRandNum`, not `random`); a new `<init>` line is a
core-file change (backup / uninstall like HzAtlas' core patches). An event-based alternative (recurring trigger with
`iWeight -1` and a `PythonCallback`) avoids the core edit, but whether it fires every turn without a popup or a log
line was not checked (GUESS: it shows the event; R6 C11-C13, memory `c2c-event-authoring-gotchas`). The pack's live
game modules (HzAtlas, HzTapestry) are reached only through `CvRandomEventInterface` wrappers and screen hooks; the
one live `<init>` registration is HorizonsBench (`Assets\Config\init.xml` 110-111).

### 3.7 A new route

`RouteInfo` copied from a live space route (`P2K_CIV4RouteInfos.xml`) with its own `iValue` (none of the live values
on the same terrain), `iMovement` / `iFlatMovement`, optional `PrereqBonus`, `Yields`; `BuildInfo` with `RouteType`,
`PrereqTech`, `iTime` < 10000; unit merge entries giving the build to the space workers of that body.

### 3.8 One animal (from UNIT_OKAPI / UNIT_SUBDUED_OKAPI / SPAWN_OKAPI_NATIVE / BUILDING_FOLKLORE_OKAPI)

* wild unit in a module `*_CIV4UnitInfos.xml`: `Combat` UNITCOMBAT_ANIMAL; `SubCombatTypes` UNITCOMBAT_WILD + animal
  class + combat style + speed / motility / quality / group / size / heals-as; `MapCategoryTypes` (EARTH, or a space
  category for alien life); `DefaultUnitAI` + `UnitAIs` UNITAI_ANIMAL; `iAnimalIgnoresBorders`; `bOnlyDefensive` for prey;
  `iCost -1`; `TerrainImpassableTypes` / `FeatureImpassableTypes`; `iCombat`, `iAggression`, `bBlendIntoCity`, XP,
  withdrawal; `UnitMeshGroups` with `EarlyArtDefineTag`; `FormationType` FORMATION_TYPE_ANIMAL; `KillOutcomes`
  OUTCOME_SUBDUE (`UnitType` subdued unit, `bUnitToCity` gated on a tech, yields) + OUTCOME_HUNTING_KILL.
* subdued unit: `Capture` itself, `Combat` UNITCOMBAT_SUBDUED, civilian sub-combats, `UNITAI_SUBDUED_ANIMAL`,
  `bMilitaryTrade`, `bOnlyDefensive`, `<Buildings>` (folklore + the families that fit), `iCost -1`, two mesh groups
  (animal + ART_DEF_UNIT_SETTLER_MALE), optional `Heritage`, optional MISSION_ANIMAL_COMBAT action.
* `BUILDING_FOLKLORE_<X>` as the okapi's (map category, `PrereqInCityBuildings` BUILDING_FOLKLORE_REQUIREMENT,
  `FreeBuilding` itself, +1 production, `TechCommerceChanges`), art define + button.
* SpawnInfo: `UnitType`, `PlayerType` (PREY / PREDATOR / BEAST_PLAYER), `iTurns`, density tags, `iStartDate`,
  `rateOverrideDefineName` ANIMAL_SPAWN_MODIFIER, latitude / longitude, `FeatureTypes` / `TerrainTypes` / `BonusTypes`.
* unit art define (texture swap of a donor, ENGINE_FACTS_R7_BONUS (b)), texts, buttons.

### 3.9 One culture (from BUILDING_CULTURE_MAORI / BONUS_MAORI / UNIT_TEWHATEWHA)

1. `BonusInfo` BONUS_<X>: `BonusClassType` BONUSCLASS_CULTURE, `Civilopedia` TXT_KEY_BONUS_CULTURE_PEDIA,
   `ArtDefineTag` ART_DEF_BONUS_<X> - **the bonus art define must exist** (a missing one crashes at start,
   ENGINE_FACTS_R7_BONUS T4); glyph index shared with the other culture bonuses.
2. `BuildingInfo` BUILDING_CULTURE_<X> exactly as the Maori one (section Q6): `bNoLimit`, SPECIALBUILDING_C2C_CULTURE,
   MAPCATEGORY_EARTH, `PrereqTech`, `RawVicinityBonus` (a MAP resource), optional `PrereqOrFeature` / `bWater`,
   `PrereqInCityBuildings` C_AC_<R> + C_L_<R>, `iCost`, +1 culture, `ExtraFreeBonuses` BONUS_<X> x1, `iConquestProb 100`,
   `iHurryCostModifier 200`, `bNukeImmune`, `iMaxGlobalInstances 1`; art define with a button.
3. 1-2 units with `<BonusType>BONUS_<X></BonusType>` (+ tech, upgrades into the normal line) and optionally a hero
   (`iMaxGlobalInstances 1`, UNITCOMBAT_HERO); unit art can reuse a live define.
4. Texts: building, pedia, bonus, units.
5. Optional: add BONUS_<X> to shared culture buildings by building merge entries (restate the 4 tags a building merge
   loses - memory `c2c-merge-entry-losses`).

---

## 4. Tests needed in the game

| id | test | look at |
|---|---|---|
| G-W1 | Python `setTerrainType(GREEN_MARS, True, True)` on 20 Mars plots of a test city (worked, unworked, with farm / mine / habitat, with bonus, with a natural wonder next door) | plot yields and city totals change at once; improvements stay; the city screen and map redraw (no white / black plot, `resmgr.log` clean); a Mars settler and Martian worker can still enter; buildings of the city unchanged |
| G-W2 | live BUILD_TERRAFORM_MARS / MOON by a worker in a Stellar test civ | the build is offered, completes, terrain changes, the farm under it survives; AI player with automated workers for 30 turns: does it ever choose the placeholder? |
| G-W3 | a spreading feature with `iGrowth` 2000 on 30 green plots, Snail and Normal speed, 50 turns | spread rate; no spread onto improved / city plots; model shows on grassland art |
| G-W4 | merge entry adding a terrain to IMPROVEMENT_VENUS_AERIAL_FARM (3.4) | `canHaveImprovement` true on the new terrain AND still true on the three Venus terrains |
| G-W5 | new terrain type (if chosen): new game, save, reload; then remove the files and load the save | load with files: clean; without files: confirm the "not compatible" refusal, then confirm the revert script makes the save loadable |
| G-W6 | the paced process for 100 turns on a copy of the player's save | turn time back to back with the baseline (expect < 0.1 s more); no change to city plots, water, wonder plots; determinism (two runs, same digest) |
| G-W7 | a space animal (MARTIAN map category) spawn rule | spawns only on unowned Mars plots; NPC AI moves it; subdue works; no spawn on Earth |
| G-W8 | one new culture | buildable only in a city of a civ of its region with the resource in radius; bonus appears; its unit trainable; AI builds it in a 100-turn AI game |
| G-W9 | a new route on a space body | AI / automated workers build it over the older route and not where an equal-value route stands |
| G-W10 | Mercury plots to ASTEROID_SURFACE next to a Mercury city | the city keeps its buildings; Mercury-only buildings no longer offered once no Mercury plot is in radius; units of SOLAR_SYSTEM / JOVIAN categories move as before |

