# Round 13 "Deep Time" - engine map CLIMATE (changing many Earth plots from Python at run time)

Agent `r13-eng`, 2026-12-05. Read only. Written: this paper and `R13\research\_work_eng\` (`census_eng.py` ->
`census_eng.txt`: every live feature (growth / spread / disappearance), terrain, spawn info, map-changing event and
plot-ruled trigger; `props.py` -> `props.txt`: the two pollution properties).

**Sources.** `T15` = `C:\Users\jeffr\HorizonsStore\engine\c2cbuild15\Sources` (= `rebuilt15b`, rc5). Every line number
below is of T15 unless a paper is named. Round 12 papers are cited, not repeated: `EARTH` =
`content\r12\research\ENGINE_MAP_EARTH.md` (its numbers are of the old rounds-1-7 tree), `PROBES` =
`content\r12\BENCH_PROBES_R12.md` (measured on rebuilt14, 164 x 164 player save), `BUILD15` =
`content\r12\engine\ENGINE_BUILD_R15.md`, `BENCH12` = `content\r12\BENCH_R12.md`. Live Python: `<mod>\Assets\Python`.
PROVEN = source read here (or seen in a recorded run, named); UNVERIFIED = with the bench probe that settles it (probe
ids `Q1..Q9`, collected at the end).

---------------------------------------------------------------------------------------------------------------

## A. The Python calls and what each does in rebuilt15b

| call (Python) | C++ (T15) | what it does | units on the plot | status |
|---|---|---|---|---|
| `CyPlot.setTerrainType(t, bRecalc, bGfx)` | `CvPlot::setTerrainType` 7757-7803 | XOR movement hash, terrain yield delta -> `changeBaseYield` -> `updateYield` (working city's yield follows, 10189-10214), `updatePlotGroup`, `RebuildPlot(false,true)` if bGfx. **If the new terrain's water flag differs, calls `setPlotType(flip, bRecalc, bGfx)` (7797-7800) = the killing path below.** Does NOT remove a feature / improvement / bonus that cannot stand on the new terrain, does not flush any city cache | untouched on a land->land change | PROVEN; 2.5 ms (PROBES P2) |
| `CyPlot.setFeatureType(f, iVariety)` | `setFeatureType` 7821-7970 (`bImprovementSet` false) | variety -1 = by latitude (7830), sight if see-through changes, yield incl. river yield, symbol, **`updateFeatureHealth` + `updateFeatureHappiness` of every city whose 21-plot radius holds the plot (7930-7942)**, removes an improvement that `bRequiresFeature` and invalid complementaries when the feature goes (7945-7956); Personalized-map landmark anger (7840-7864). Never checks `canHaveFeature` | units on a `iTurnDamage` feature are woken (7957-7967) | PROVEN |
| `CyPlot.setPlotType(p, bRecalc, bGfx)` | `setPlotType` 7431-7729 | water<->land: **`erase(true)` (583-605) = every unit `kill(false)`, a city there killed, bonus, all improvement layers, route, feature, the plot's own river edges and id removed**; hash, sight, hills/peak yield, `updatePlotGroup`; terrain: to land `LAND_TERRAIN` (grassland), to water `setClimateAppropriateWaterTerrain(distance, row climate zone)` = salt COAST/SEA/OCEAN in the row's polar / temperate / tropical variant (7487-7528, 2904 ff.); `resetPathDistance`. **Only with bRecalc:** N/W neighbours' river edges onto new water removed (7534-7551), water neighbours re-terrained by distance + `correctWaterTerrains` outwards (7553-7599), the area decision (7631-7716). Always: neighbours `updateYield` + `updatePlotGroup`, `updatePotentialCityWork` over 21 plots, map / player / team land counts. bGfx: `RebuildPlot(true,true)` + feature / route / river symbols | **killed** (no move) | PROVEN; EARTH B.1; 0.725 s seen for a flip under a boat (PROBES P3b, cause unverified) |
| `CyPlot.reshape(p, t)` (r15 E8) | `hzReshape` 1710-1760 | refuses a city plot, a change that `hzWouldRecalculateAreas` (1561-1616), a terrain of the wrong kind; water without a given terrain = fresh lake unless a CARDINAL neighbour is salt (1727-1743); keeps units (`s_iHzKeepUnits`), E3 fresh fidelity, then `hzMoveUnitsOff` (1619-1659: `jumpToNearestValidPlot(false)`, delayed kill if no plot) and `hzRefreshAfterMapChange` (1689-1706: land<->hills drops an improvement / layer that cannot stand; `hzRefreshWaterAround` 1663-1687 = irrigation + plot groups + city fresh-water health within 1, can-construct cache + build list of every city within 3; `hzRefreshCanalValues(2)` 2217-2225 = canal + choke value of 25 plots) | **moved** | PROVEN source; seen working for builds in BENCH12 Stage D (polder by 12 boats: all alive); Python-called reshape not timed (Q2) |
| `CyPlot.canReshape(p, t, team)` | `hzCanReshape` 1819 ff. | the BUILD rules (territory of the team, no resource, no foreign units, shallow water, river-side refusal, `HZ_RESERVOIR_MAX_LAKE`) - for a world event too strict (territory, resource); use `wouldRecalculateAreas` + own rules instead | - | PROVEN |
| `CyPlot.wouldRecalculateAreas(p)` | 1561-1616 | the exact area decision of `setPlotType` as a const test | - | PROVEN |
| `CyPlot.setBonusType(b)` | 8044-8107 | area / map / land counts, plot-group bonus bracket (deferred per owner), `updateYield`, layout dirty, globe layer dirty. No validity test | - | PROVEN |
| `CyPlot.setImprovementType` / `clearImprovements` | 8175-8195 (r10 layers) | as EARTH C.2: an acts-as-city removal runs `verifyUnitValidPlot` | - | PROVEN (EARTH) |
| `setNOfRiver` / `setWOfRiver` | 6808 / 6858 | EARTH A.2: crossings, yields, live redraw (PROBES / pictures PASS); leave irrigation chains, river trade, city fresh-water health stale | - | PROVEN |
| `CyPlot.updateIrrigated`, `updatePlotGroup`, `CyCity.updateFreshWaterHealth` (E8) | | the three stale items of the river setters | - | PROVEN; KP's repair ran them over the whole Giant save in 0.36-0.38 s (BENCH12 r12_D6) |
| `CyMap.recalculateAreas()` | CvMap.cpp 1166-1179 + E2 `hzRepairAreasAfterRecalculation` 1185 ff. | every plot `setArea(-1)`, all areas deleted, flood fill; E2 (final-initialised game only) re-sets home areas from capitals and re-adds buildings' Area / OtherArea maintenance | - | PROVEN source; **3.59 s on 164 x 164, every area id changes** (PROBES P4, rebuilt14 - E2 not yet in game, BUILD15 test 11 never run: Q5) |
| `CyMap.verifyUnitValidPlot()` | CvMap.cpp 665-671 | every plot's `verifyUnitValidPlot` (1476 ff.): invalid units `jumpToNearestValidPlot()` - **kill on failure** | - | PROVEN |
| `CyUnit.setXY(x, y, bGroup, bUpdate, bShow)` | CyUnit.cpp 361 | move a unit to a plot Python chose (no map scan) | - | PROVEN binding; cargo / group behaviour UNVERIFIED (Q3) |

**Hidden repair handle (new finding).** `CyPlot.reshape(-1, -1)` on a NON-city plot changes nothing (no type, no
terrain: 1717-1755 skip) but still runs `hzMoveUnitsOff` + `hzRefreshAfterMapChange` = the full refresh of
`hzRefreshWaterAround` (incl. the can-construct cache + build list of every city within 3, which Python cannot
flush otherwise - `CvPythonCityLoader.cpp` has no `FlushCanConstructCache`) + 25 canal / choke values. It returns True.
PROVEN by source; in game UNVERIFIED (Q2).

**What happens to ...** (water <-> land unless said otherwise)

| item | engine behaviour | source |
|---|---|---|
| units | `setPlotType` / water-flipping `setTerrainType`: deleted. `reshape`: moved to the nearest valid plot - one FULL MAP walk per unit (`CvUnit::jumpToNearestValidPlot` 6285-6372, ~27k `canEnterPlot` tests on 164 x 164). A ship inside a CITY stays valid even when the city loses all water (`isValidDomainForLocation` 6437-6440: any city plot of the team) - it is stuck, not moved | PROVEN |
| improvements, route, bonus, feature, own river edges | erased with the type change (`erase` 596-604); a terrain-only change keeps all of them even when invalid | PROVEN |
| worked plot / city yields | live through `updateYield` -> working city `changePlotYield` + `AI_setAssignWorkDirty` (10189-10214) | PROVEN |
| city caches | feature health / happiness: refreshed by `setFeatureType`. Fresh-water health: stale (only E8 / reshape refresh). Can-construct cache + build list: stale until the city's `doTurn` (EARTH A.2.4; PROBES P2/P3 saw it) unless `reshape` ran within 3. Terrain `iHealthPercent` is NOT city health: it is unit turn damage under the modder option (`getTerrainTurnDamage` 15397-15405) | PROVEN |
| buildings already built | `checkBuildings` (CvCity.cpp 20523 ff., every city turn, 1317) disables a `bFreshWater` building when fresh water is gone (20704-20707) and re-enables it when it returns; **coastal (`bWater`) and river buildings are never re-checked** - a harbour keeps working after its coast is gone | PROVEN |
| culture / ownership | unchanged; owner's `TotalLand` -/+1 (7625-7629); an owned plot stays in the borders as water | PROVEN |
| visibility / fog | `updateSeeFromSight` around plot-type and see-through changes; no per-team terrain memory: a revealed plot shows the CURRENT terrain to every team (`getTerrainTypeExternal` 7732-7749) - fogged plots show the change at once (drawing of fogged plots: exe, Q4) | PROVEN |
| area id | local update (one-plot re-area) or a full `recalculateAreas` (above). With `bRecalc` false NOTHING is done: the plot keeps its old area (wrong kind) until a later `recalculateAreas` | PROVEN |
| AI data on area ids | EARTH B.2: home areas (repaired by E2), area AI strategies / found values rebuilt per turn; no member keeps an area id across turns | PROVEN (EARTH) |
| path caches | movement Zobrist hash XORed by every setter; `resetPathDistance` by `setPlotType` (7530) | PROVEN |
| irrigation / river trade / fresh-water health | stale after river setters (EARTH A.2); `reshape` refreshes within 1; the 2026-11-18 repair is `HzWorldwright._repairOnce` (`Contrib\HzWorldwright.py` 941-986) using the E8 calls - callable pieces, the function itself is once-per-game (record "rep") | PROVEN |

**Lakes vs sea.** Fresh water is a TERRAIN property: `isFreshWater` (2559-2597) = fresh terrain (`TERRAIN_LAKE_SHORE`
distance 1, `TERRAIN_LAKE` distance 2, `bFreshWaterTerrain`), river, city fresh water, a feature `bAddsFreshWater`, or
a fresh water plot within 1. "Lake" for coast rules is AREA SIZE: `CvArea::isLake` (CvArea.cpp 499-502) = water area
below `iOceanMinAreaSize` (26 on Giant, EARTH B.1). A pluvial lake = water plots with LAKE / LAKE_SHORE terrain; a
water plot made by `setPlotType` is salt (row-climate coast) - fix with `setTerrainType(LAKE_SHORE)` after it, or let
`reshape(PLOT_OCEAN, -1)` choose (fresh when no salt cardinal neighbour). Water areas are CARDINAL: a new water plot
touching the sea only diagonally becomes a new one-plot area (a lake by size) (7637-7654).

**Climate zones per row.** `CvMap::m_climateZones[y]` (saved, CvMap.cpp 1395-1405; Python `CyMap.setClimateZone`) picks
the polar / tropical / temperate variant of every water terrain the engine assigns (`setClimateAppropriateWaterTerrain`
2904-2960). C2C_Sol sets them by Earth latitude (`fixEarthClimate`, C2C_Sol.py 1191-1232). A drowned shelf plot in a
polar row becomes COAST_POLAR by itself.

---------------------------------------------------------------------------------------------------------------

## B. Bulk changes: cheapest correct order, cost, drawing

Measured costs (rebuilt14, 164 x 164, PC under other load - upper bounds): `setTerrainType` land->land 2.5 ms,
`setPlotType` water->land local 2.6 ms, land->water local 44 ms incl. neighbour re-terrain (PROBES P2/P3), river edge
0.1-2.3 ms, `recalculateAreas` 3.59 s, whole-map E8 repair 0.36 s, the Sol process ~60 ms per turn mean for ~6 changes
per turn on a small map (BENCH12 r12_D5_sol_b). Expected for one thaw stage of 300 terrain/feature changes + 100
drownings: ~0.8 s + ~4.4 s (+ unit moves, Q1) without a full recalculation; +3.6 s per recalculation (~5 s on 200 x
200 if linear, UNVERIFIED).

Order (each rule PROVEN from the code above):

1. **Terrain / feature first, plot types after.** Terrain-only changes never touch areas; doing them first means the
   plot-type pass sees final land terrains. Remove a feature that cannot stand BEFORE `setTerrainType` (the Sol
   process precedent `_solConvert`, HzWorldwright.py 1374-1384); check `canHaveFeature` / `canHaveImprovement(imp,
   team, True)` / bonus `isTerrain` yourself - the setters do not.
2. **Drown outside-in, by CARDINAL steps from existing salt water.** Each such plot has a salt cardinal neighbour, so
   `reshape(PLOT_OCEAN, -1)` makes the row-climate coast, the area test is local (one water area cardinally) and units
   are moved. A plot `wouldRecalculateAreas` says True for (it opens a strait or cuts a land bridge) is put aside.
3. **Area cuts last, all at once.** For the set-aside plots: move their units yourself (`CyUnit.setXY` to an
   adjacent valid plot, or `kill` NPC animals - design), then `setPlotType(PLOT_OCEAN, False, True)` on each, then ONE
   `CyMap.recalculateAreas()` (E2 repairs maintenance). With bRecalc False the engine skipped: neighbour water
   re-terrain, N/W neighbours' river edges onto the plot - do both in Python (`setTerrainType` by distance;
   `setNOfRiver(False,-1)` on the north plot, `setWOfRiver(False,-1)` on the west plot). Never call `reshape` /
   `wouldRecalculateAreas` between a bRecalc-False change and the recalculation (stale area pointers).
4. **Refresh once per touched neighbourhood**: `reshape(-1, -1)` on one non-city plot per 3 x 3 block around the cut
   plots and the terrain-changed plots near cities (or the E8 calls + accept a one-turn stale build list).
5. **Where in the turn:** `BeginGameTurn` (CvGame::doTurn 5713) runs right BEFORE `CvMap::doTurn` (5738: every plot's
   `doTurn` incl. feature growth and `verifyUnitValidPlot` 745 - a safety net for units Python left on invalid plots)
   and `doSpawns` (5766, sees the new terrain). The human's city caches are flushed only at the end of their turn
   (city `doTurn`), hence step 4.

Drawing (exe behaviour): every changed plot gets its own `RebuildPlot` (heights + textures on type changes, textures
on terrain), and every neighbour the engine re-terrains gets one too. There is NO Python call that batches the redraw:
`RebuildAllPlots` is reachable only from C++ (`CvGame::update` 2229-2234 runs it ~0.5 s after `noteGraphicRebuildNeeded`,
which only the reveal code calls, 11692; `CvMap::setAllPlotTypes` 368-385; debug toggle). Passing bGfx False and
nothing else leaves the old picture until something rebuilds it (UNVERIFIED how long - do not rely on it). Seen so
far: river edges, a polder, a reservoir redraw cleanly live and after reload (BENCH_PROBES section 5 "Earth pictures");
the Sol process laid whole bodies of features / terrains without a drawing fault (BENCH12 r12_D5_art_b). Traps known
from earlier rounds: an improvement ART define with a KFM drawn through the r10 proxy path crashed the game
(`content\r10\DECISIONS_R10.md` 40) - not touched by terrain changes; plot-sized feature models read as slabs (memory
"3D model pipeline"); plots without graphics (paging) are skipped by `shouldHaveGraphics()` and drawn from current data
when paged in. Not seen: hundreds of type changes in one frame, the minimap's terrain texture after them (the DLL only
sets territory colours, `updateMinimapColor` 1422-1431; `MinimapTexture_DIRTY_BIT` is set by `setAllPlotTypes` only)
-> Q4.

---------------------------------------------------------------------------------------------------------------

## C. Per-plot data in the save

| store | C++ | who uses it in the live mod | limits / cost | verdict |
|---|---|---|---|---|
| `CyPlot.setScriptData(str)` | `m_szScriptData` char*, `_strdup` (12840-12844); written for EVERY plot on save (13903, read 13385) | only WorldBuilder: edit box (`CvEventManager.py` 2838), `.WBSave` load (`pyWB\CvWBDesc.py` 1715), the WB plot screen shows it; `SdToolKit.sdObject*` would pickle a dict into it (no live caller on plots) | C string: no NUL bytes (cPickle protocol 0 is ASCII - fine); every plot already writes an (empty) string, data adds only its bytes; reading 27k plots from Python each turn is a needless scan | **hand-over from the map script only** |
| `CyGame.setScriptData` | CvString, saved 8684 | **owned by BugData** (`BUG\BugData.py` 218-223 loads / pickles the whole root into it on every save, `BugEventManager.py` 325-330) | writing it directly breaks every BUG / SdToolKit record | never |
| SdToolKit global (`sdGetGlobal / sdSetGlobal("Horizons", key)`) = a BugData table | inside game script data | HzWorldwright ("worldwright", HzWorldwright.py 247-261: ints packed as key x 1000 + builder), HzGrandeur ("grandeur", 211-232), HzCrescendo ("crescendo", 829-851), HzHistory reads both (1191-1196); EventSigns, Reminders, StrategyOverlay | the table is re-pickled on save only when dirty (`Table.save` BugData.py 111-118); a dict of a few thousand ints is tens of KB | **recommended** |

Recommendation: ONE SdToolKit global `("Horizons", "deeptime")` holding `{"base": {plotIndex: packed}, "stage": n, ...}`
with `packed = plotType + 4 x (terrain + 256 x (feature + 1))` (ints only, like KP). Only changed plots are stored
(the baseline the guide asks for). The map script writes its per-plot baseline into PLOT script data (prefix `HzDT1:`),
`onGameStart` moves it into the record and clears the plot strings (`setScriptData("")`).

---------------------------------------------------------------------------------------------------------------

## D. During map generation

- Order (exe + DLL): `CvMapGenerator::generateRandomMap` (873-888: `beforeGeneration`, `generatePlotTypes` ->
  `setPlotTypes` with bRecalc False + one `recalculateAreas` 931-941, `generateTerrainTypes` 906-921), `addGameElements`
  (177: rivers, lakes, features, bonuses, goodies), `afterGeneration` (927); then `CvGame::setInitialItems` (616-693:
  starting plots, normalisation, free units, found values, Personalized-map landmarks); `doPreTurn0` (587-611: full
  `updatePlotGroups` + `updateIrrigated` + area AI) - so anything the map script changes needs no repair.
- Available in the map script: all `CyMap` / `CyPlot` setters (C2C_Sol already calls `setTerrainType(t, False, False)`,
  `setClimateZone`, and imports pack modules: `HzAtlas` in `afterGeneration`, C2C_Sol.py 1191-1249); `CyGame` exists
  for `getMapRand` and player counts (C2C_Sol.py 943, 1105). No BUG event manager, no SdToolKit record yet.
- Survives into the game and the save: everything on the plots (type, terrain, feature + variety, rivers, bonuses,
  PLOT SCRIPT DATA - plots are initialised before generation, `CvPlot::init` 189, and never reset after), the row
  climate zones. Lost: `CyGame.setScriptData` (BugData's `onGameStart` builds a fresh root WITHOUT loading,
  BugData.py 78-87, and its first dirty save overwrites it), Python module globals (not saved).
- Other map scripts: the pass runs in `onGameStart` (BUG event "GameStart", as HzWorldwright registers it,
  HzWorldwright.py 1773-1781) on the generated Holocene map; it must then repair what the setters leave (E8 calls on
  the touched plots; or set everything before turn 1 - `doPreTurn0` has already run at GameStart: UNVERIFIED order
  of the Python GameStart event vs doPreTurn0, Q6).

---------------------------------------------------------------------------------------------------------------

## E. What the engine already does to the map over time

| mechanism | where | active? | how often / effect |
|---|---|---|---|
| BtS global warming / nuclear winter (C++) | `CvGame::doGlobalWarming` 6438-6702 | **DEAD**: `#ifdef GLOBAL_WARMING`, the define is commented out (`CvGameCoreDLL.h` 226), no `/D` in `fbuild.bff` | - |
| C2C global warming (Python event) | `EVENTTRIGGER_GLOBALWARMING` (CIV4EventTriggerInfos.xml ~15547: weight 20, recurring, `BuildingsRequired BUILDING_POLLUTION_MAJOR_GLOBAL_WARMING`, `iNumBuildingsGlobal 1`, `bProbabilityBuildingMultiply`) -> `EVENT_GLOBALWARMING_1` -> `doGlobalWarming` (CvRandomEventInterface.py 6496-6708) | **ACTIVE** once any city reaches air pollution 1750 (property building, CIV4PropertyInfos.xml; minor 700, moderate 1200) | event lottery (below); scans the whole map twice, melts ice, shifts ice->permafrost->tundra->taiga, green->scrub->desert->dunes, drowns coast with `setPlotType(PLOT_OCEAN, True, True)` (kills units, full area recalculations). **Act III collides with it: replace or gate it (one-line XML trigger change), do not run two warmings** |
| feature growth / spread / disappearance | `CvPlot::doFeature` 12848-12922 from `CvPlot::doTurn` 741 (every plot, every game turn) | ACTIVE | disappearance: `iDisappearance > rand(100 x speed%)`; growth: neighbours' `iGrowth` (+ `iSpread`) x (100 + `FEATURE_GROWTH_MODIFIER` 25)% (route -25%) vs `rand(100 x speed%)`, only where `canHaveFeature`. Live growers: young forest 15, jungle 10, bamboo 20, savanna 15, tall grass 20, cactus 10, mangrove 10, kelp 15, sea grass 15, coral reef 5; old FOREST, swamp, peat bog do not grow; smog / fallout spread and decay (census). **After a thaw, young forest / savanna / tall grass spread onto new taiga / grassland by themselves - free animation of the green-up** |
| terrain-changing events | volcano: 4 triggers (`EVENTTRIGGER_VOLCANO_*`, weight 1-2, PythonCanDo) -> `doVolcanoPlot` / `doVolcanoNeighbouringPlots` / `doVolcanoExtinction` (CvRandomEventInterface.py 6171-6325: setPlotType / setTerrainType True,True); earthquake (improvements only, 5091); hurricane / cyclone / monsoon / tsunami (PythonCanDoCity, weight 1-4; city / improvement damage); forest fire chain (FOREST -> BURNT -> YOUNG via iFeatureChange); blizzard (10 triggers on taiga / tundra / ice, weight 30: improvements / routes); sandstorm (desert / dunes, weight 30); dust bowl (plains, 12); impact crater, coastal reef | ACTIVE | one event lottery per player per turn (below). **Note: blizzard / sandstorm weights follow the terrain - an Ice Age map with more tundra / ice gets more blizzard events by itself** |
| climate notions | `ClimateInfos` (CIV4ClimateInfo.xml): map-generation option only (DLL reads it in `CvInitCore` / map log, no game rule); row climate zones (A); terrain XML has no climate / latitude tag; features have none; spawn infos have latitude / longitude windows (F) | - | - |
| pollution properties | `PROPERTY_AIR_POLLUTION`, `PROPERTY_WATER_POLLUTION` (CIV4PropertyInfos.xml): live on CITIES and PLOTS only (sources: population, buildings, features e.g. jungle -5; city 6 % decay; diffuse city<->plot, plot<->plot); no change propagator to player / game | ACTIVE (property solver every turn, 5736) | Python can read only cities: `CyCity.getProperties().getValueByProperty(iProp)` (CvPythonCityLoader.cpp 416; CyPlot / CyPlayer / CyGame have no `getProperties`). A world emission index = sum over all cities = one call per city (~300 cities late game: cheap) |

Event lottery (`CvPlayer::doEvents` 22798-22894): each player, each turn: triggers with weight -1 are tested every
turn; all others only if `rand(EVENT_PROBABILITY_ROLL_SIDES) < era's EventChancePerTurn`; then every trigger with
weight > 0 runs `initTriggeredData` (XML tests, plot pick - a `bPickPlot` / terrain trigger walks the WHOLE map,
21200-21510 - and LAST the `PythonCanDo`, 21519-21521), and one is drawn by weight.

---------------------------------------------------------------------------------------------------------------

## F. Animal spawns

- `CvGame::doSpawns(ePlayer)` (6179 ff.), per NPC player per game turn (5766). Per spawn rule: `enumSpawnPlots`
  (5999-6165) = rule window (tech / obsolete, or turn YEAR between iStartDate / iEndDate), then per candidate plot: no
  other player's unit, owner rules for animals, map category, hills / flat, **latitude window (plot latitude - fixed
  by the map, never by terrain)**, longitude window, fresh water, then BONUS list OR (no feature: TERRAIN list) OR
  (feature: FEATURE list [+ feature-terrain list]), peaks, not in view, SpawnCondition BoolExpr.
- rebuilt15 P6 (`HzSpawnBuckets` 5907-5997): plot-index buckets by terrain / feature / bonus / peak, built ONCE PER
  `doSpawns` CALL (not cached across turns) - so a changed map is seen the next spawn pass, no stale bucket. PROVEN.
- Rate: per valid plot 1 in `adjustedSpawnRate`; `iGlobalTurns` adds `iGlobalTurnRate x iPlotNum / 100` (6229-6238);
  rate override = a global define read ONCE at load (`CvSpawnInfo` CvInfos.cpp 7378-7381) - `CyGlobalContext.
  setDefineINT` at run time does not change spawns.
- Census (`census_eng.txt`, 307 rules): TUNDRA in 63 rules, TAIGA 54, GRASSLAND 73, DESERT 53, ICE 5, PERMAFROST 7,
  FEATURE_FOREST 48; 222 rules have latitude windows; the mammoth (`SPAWN_MAMMOTH_TERRAIN`, Megafauna module, loaded)
  and woolly rhinoceros (`SPAWN_HZ_WOOLLY_RHINOCEROS`, round 6) are terrain / latitude rules with no end date.
- **So an Ice Age map changes the fauna by itself** (tundra / steppe animals on more plots, desert animals fewer), and
  the number of spawns scales with the number of valid plots. Turn time: predators were ~40 % of the turn before
  rebuilt15; perf2's P0 / P9 cut the predator phase (BUILD15 6a; BENCH12 "turn time 8.4 s against 13.3 s"). Whether
  a glacial map (more tundra / steppe, larger land with low seas) raises the NPC unit count and the predator phase:
  UNVERIFIED -> Q7 (count NPC units per player after 50 turns, glacial vs Holocene map, same seed).
- No run-time switch for a spawn rule exists (rate read at load; dates are fixed). A drowning plot's animals are moved
  by `reshape` (one map walk each) - killing NPC animals on a drowning plot is cheaper (design).

---------------------------------------------------------------------------------------------------------------

## G. Gating on a world state without per-turn cost

- **Buildings: marker route (round 12, PROVEN live):** a hidden marker building (`iCost -1`, never built, e.g.
  `BUILDING_HZ_MARK_CHANNELS_3`, Horizons_KB_CIV4BuildingInfos.xml 1629-1653) is granted / withdrawn by Python with
  `CyCity.changeHasBuilding(iMarker, bool)` (HzWorldwright.py 883, compares `hasBuilding` first); the content
  building lists it in `PrereqInCityBuildings` (same file, 36-38). For a WORLD state ("the Ice Age world", "epoch X"):
  grant one marker in every city when the state starts (and in new / captured cities: `cityBuilt` / `cityAcquired`
  hooks), withdraw when it ends - cost only on state changes. Rule 14 holds when the marker is granted only by a
  record that a game without the Ice Age never gets (the running game's record has no "ice" flag).
- **Events:** XML gate `BuildingsRequired` marker + `iNumBuildingsGlobal 1` (the live global-warming trigger does
  exactly this) - no Python at all; or `PythonCanDo` reading a cached module flag: called only on event-eligible
  turns, after all XML tests (CvPlayer.cpp 21519), so its cost is near zero. Avoid `bPickPlot` / terrain-list triggers
  for climate stories (whole-map walk per evaluation).
- **Hover text:** `CvGameTextMgr::setPlotHelp` (7778 ff.) is C++ only - no Python hook found in it (7778-9700); it
  prints `Feature/Terrain` by their DESCRIPTION (9012-9018) - the terrain's Help / Civilopedia never appear in the
  hover. So **a terrain's NAME is the warning** ("Glacial Shelf", "Drowning Coast"): PROVEN; new terrains cost art
  (art define + texture) - the map agent's call. Other visible channels from Python: map signs
  (`EventSigns.addSign(pPlot, ePlayer, caption)`, `Contrib\EventSigns.py` 64-79: stored in BugData, re-placed after
  load; one sign per plot and player - cost of hundreds of signs UNVERIFIED, Q8), landmarks (only with the
  Personalized Map option, 9430-9434), messages with a plot (MESSAGE_TYPE_MAJOR_EVENT, as the Sol process does).

---------------------------------------------------------------------------------------------------------------

## H. Sea level: what breaks at a city

| change | effect | source |
|---|---|---|
| a coast plot beside a city becomes land | `isCoastal` is live (plot test): the city stops being coastal at once for NEW buildings / ships (PROBES P2: Chicago 1 -> 0); built harbours etc. stay ACTIVE forever (`checkBuildings` never tests coast); ships in the city stay (valid, stuck) | PROVEN |
| a land plot beside a city becomes water | city becomes coastal at once; with a 1-plot lake 431 of 503 coastal buildings qualify (CENSUS_R12 277; PROBES P3: Detroit 2 -> 7); fresh water if the terrain is fresh | PROVEN |
| a lake beside a city dries | `bFreshWater` buildings disabled at the city's next turn (`checkBuildings` 20704-20707); fresh-water health stale unless refreshed | PROVEN |
| trade routes / plot groups | `setPlotType` updates the plot's and 8 neighbours' groups; a drowned road plot splits a land route (route erased); water routes follow the team's terrain-trade techs (`isNetworkTerrain`, EARTH A.2.2) | PROVEN |
| river side of a neighbour | flooding a plot removes the edges it owns and the N/W neighbours' edges onto it; S/E neighbours' edges stay but stop counting (EARTH B.4; PROBES P3 (47,70) lost its river) | PROVEN |
| canal / choke values | refreshed by `reshape` (E7); stale after `setPlotType` from Python | PROVEN |

Round 12's refusals to copy (all cheap in Python): **never a city plot** (reshape refuses; `setPlotType` would KILL the
city - `erase` 590-594); **no area cut except in the batched step B.3** (one recalculation per stage);
**river-side rule** - do not drown a plot whose loss leaves a cardinal-neighbour city or `bRequiresRiverSide`
improvement without any river side (`hzCanReshape`'s rule, 1785-1817 - re-implement, `canReshape` itself also demands
territory and no resource); **never the last water beside a city that has ships in it or a harbour** (round 12 AI
veto, BUILD15 A1) - for drying lakes; plus round 13's own: **never drown a plot carrying a resource without placing
its water replacement** (erase removes the bonus).

---------------------------------------------------------------------------------------------------------------

## I. What an engine patch would buy (not written)

| # | item | benefit | C++ lines |
|---|---|---|---|
| X1 | `CyMap.reshapePlots(list of (index, plotType, terrain), bKeepUnits)`: all changes with units kept, areas decided once (local where possible, else ONE recalculation), then one refresh pass and one `RebuildAllPlots` + minimap dirty | area cuts without Python unit moves, no stale-area window, one redraw instead of hundreds | ~120 |
| X2 | `hzReshape(..., bDeferAreas)` + an explicit `CyMap.recalculateAreas` after (smaller X1) | cut plots get the safe unit path | ~25 |
| X3 | `CyCity.flushCanConstructCache()` (+ `setBuildingListInvalid`) | build list right at once without the `reshape(-1,-1)` trick | ~8 |
| X4 | hover line: in `setPlotHelp`, plot script data starting `HZ:` appends a text key | per-plot forecast ("sea returns in ~N turns") without new terrains | ~15 |
| X5 | spawn switch: `CyGame.setSpawnRuleRate(iSpawn, iPercent)` (not saved; Python re-applies on load) | megafauna decline / Ice Age fauna under the designer's hand | ~25 |
| X6 | `CyPlot.getProperties()` / `CyGame` property totals | read pollution per plot / world without the city sum | ~10 |
| X7 | `CvUnit::jumpToNearestValidPlot`: search rings around the plot before the map walk | unit moves in a drowning stage from O(map) to O(ring) | ~30 |

---------------------------------------------------------------------------------------------------------------

## Recommended recipe (one thaw stage; PROVEN calls only)

```python
def thawStage(st):                                   # from BeginGameTurn, on the stage turn only
    M = GC.getMap(); rec = _record()                 # SdToolKit ("Horizons", "deeptime")
    for i, (iTer, iFeat) in st.greening:             # terrain / feature, no plot-type change, cities skipped
        p = M.plotByIndex(i)
        if p.getFeatureType() >= 0 and p.getFeatureType() != iFeat: p.setFeatureType(-1, 0)
        p.setTerrainType(iTer, True, True)
        if iFeat >= 0 and p.canHaveFeature(iFeat): p.setFeatureType(iFeat, i % 3)
        dropInvalidImprovement(p)                    # canHaveImprovement(imp, team, True) else clearImprovements()
    cut = []
    for i in st.drown:                               # sorted by cardinal distance from salt water
        p = M.plotByIndex(i)
        if p.isCity() or strandsRiverSide(p): continue
        if p.wouldRecalculateAreas(PlotTypes.PLOT_OCEAN): cut.append(p); continue
        p.reshape(PlotTypes.PLOT_OCEAN, -1)          # salt row-climate coast, units moved, local area, refresh
        placeShelfBonus(p, rec)                      # e.g. fish where a land bonus was (erase removed it)
    for p in cut:                                    # rare: straits / land bridges, all at once
        moveOrKillUnits(p)                           # CyUnit.setXY to adjacent valid plot; NPC animals: kill
        p.setPlotType(PlotTypes.PLOT_OCEAN, False, True)
        clearNWRiverEdges(p)                         # north.setNOfRiver(False,-1), west.setWOfRiver(False,-1)
    if cut:
        M.recalculateAreas()                         # ~3.6 s on 164x164; E2 repairs home areas / maintenance
        for p in cut: retileWaterAround(p)           # setTerrainType coast / sea by distance, row climate
        for q in refreshPlots(cut): q.reshape(-1, -1)    # non-city plot per 3x3 block: caches + build lists
    rec["stage"] = st.id; _store(rec); announce(st)  # message with plot; signs optional
```

Probes for the bench (Stage 2), cheapest first:
- **Q1** time one stage on a copy: 300 `setTerrainType` + 100 outside-in `reshape(PLOT_OCEAN,-1)` with 0 / 5 / 20 units on
  the drowning plots (unit walk cost); turn time of the next turn.
- **Q2** `reshape(-1,-1)` on a plot near a city whose coast just changed: returns True, nothing changes, the build list
  is right at once; its cost (25 canal values).
- **Q3** `CyUnit.setXY` of a loaded transport and of a stack: cargo and group follow, no assert.
- **Q4** pictures: 100+ type changes in one turn live (frame 3 s after), fogged plots, the minimap, then reload.
- **Q5** BUILD15 test 11 on rebuilt15b: `recalculateAreas` keeps every player's maintenance sum (E2), time on 164 and
  200 maps; AI plays 5 turns after it.
- **Q6** new game: order of Python `GameStart` vs `doPreTurn0`; plot script data written by the map script readable
  at GameStart and after a save / reload.
- **Q7** NPC unit count and predator phase after 50 turns, glacial vs Holocene map, same seed.
- **Q8** 200 `EventSigns.addSign` on one turn: cost, save size, reload.
- **Q9** a cut plot through the B.3 path with a unit moved by Python: no unit lost, areas count right after the
  recalculation, `wouldRecalculateAreas` sane on the next stage.
