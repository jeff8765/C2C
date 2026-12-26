# Round 12 "Worldwright" - engine map EARTH (rivers, plot type / terrain, canals at run time)

Agent `r12-eng-earth`, 2026-12-01. Read only; written: this paper and `R12\research\_work_earth\` (`census.py` ->
`census.txt`: live builds that change terrain / features, canal-type improvements, everything named canal / dam /
polder / terrace / qanat; `patch_heads.txt`: what each of our engine patch scripts says it does).

**Source and line numbers.** `HZ\engine\c2c\Sources` is the git checkout v44.BETA.8419 with our rounds 1-7 applied in
place (`git status`: 21 files modified). The later rounds (r10 `apply_patches8core1/core2/ai/gfx/det`, `9save`,
`10pack`, `11march`, `13culture`, `14traits`) are SCRIPTS applied to a build copy (`--src=<copy>`); the full
`rebuilt14` tree does not exist on disk (searched HZ and `HorizonsStore`). The brief's "Sources = source of
rebuilt14" is therefore only true together with those scripts. Every line number below is of the checkout as it is
today; where an r10+ script changes a function I discuss, I say so (checked by grep of the scripts: only the r10 scripts
touch `setImprovementType` / `erase` / `processArea` / `canBuild` / yields; none touches rivers, `setPlotType`,
`setTerrainType`, `recalculateAreas`, `changeBuildProgress`, `CvUnit::build`, `canEnterPlot` or canal code).

---------------------------------------------------------------------------------------------------------------

## A. Rivers at run time

### A.1 How a river is stored

- A river is a set of plot EDGES, two flags per plot (`CvPlot.h` 660-664, members 973-974):
  `m_bNOfRiver` = a river runs along this plot's SOUTH edge (the plot is north of it), flow `m_eRiverWEDirection`
  EAST or WEST; `m_bWOfRiver` = a river runs along this plot's EAST edge, flow `m_eRiverNSDirection` NORTH or SOUTH
  (asserts in `setNOfRiver` / `setWOfRiver`, CvPlot.cpp 5968 / 6018; comment in `more_rivers.py` 102).
- Derived, cached per plot: `m_abRiverCrossing[8]` (lazy array, CvPlot.h 1029) and `m_iRiverCrossingCount`
  (958). `updateRiverCrossing(eDir)` (CvPlot.cpp 9254-9393) sets a CARDINAL crossing from the one edge flag between
  the two plots, and a DIAGONAL crossing from the two edges that meet at the shared corner (with "water counts as a
  river end" rules, 9325-9371). Both plots must be land (9269): **a river edge between land and water never counts.**
- `isRiver()` = crossing count > 0 (1941-1944): a plot "is on a river" if ANY of its 8 crossings is set, i.e. a corner
  touch is enough. `isRiverSide()` = a CARDINAL crossing (1926-1938; watermills, `RiverSideYieldChange`).
- River ID: `m_iRiverID` (955) + `CvMap::m_iNextRiverID`. Only the map generator reads it, to refuse branching
  (`CvMapGenerator::doRiver` 290-296). Game rules never read it. A dug channel may leave it -1.
- Per-area counter `CvArea::m_iNumRiverEdges` (changed in the two setters and in `processArea` 10758-10765); read only
  by the map generator (CvMapGenerator 263-264) and `CvPlayer::startingPlotDistanceFactor` (CvPlayer.cpp 2083).
- Flow direction has NO game rule: the DLL reads it only in the plot help text (CvGameTextMgr.cpp 8204-8221), in the
  movement Zobrist hash, and in `isRiverCrossingFlowClockwise` (1892-1923), which is `DllExport` and called by no DLL
  code - so it is for the exe's river drawing. A wrong flow direction can only look wrong, never play wrong.

### A.2 The setters and what each one updates

`CvPlot::setNOfRiver(b, eDir)` (5942-5983) and `setWOfRiver` (5992-6033), when the flag changes:

| updated | how |
|---|---|
| plot-group bonus count | `updatePlotGroupBonus(false)` before / `(true)` after the write (5949-5951) |
| river crossings | `updateRiverCrossing()` on this plot and on all 8 neighbours (5953, 5956-5960) |
| base yield (river yield, feature river yield) | inside `changeRiverCrossingCount` (7839-7886): when a plot BECOMES or STOPS being a river plot, `YieldInfo.RiverChange` and the feature's `RiverYieldChange` are added / removed from `m_baseYields` -> `updateYield()`. Correct by construction (same terms as `recalculateBaseYield` 7915-7954) |
| plot yields + working city | `updateYield()` on this plot and the 8 neighbours (5954, 5959) - covers every plot that touches either end corner of the edge |
| area river-edge count | 5962-5965 |
| movement hash | flow direction XOR (5970-5977) - the step-cost cache (CvPlot.cpp 4362) keys on it |
| drawing | `updateRiverSymbol(true, true)` (5981): destroys and re-creates the river entity of this plot and of all neighbours (bAdjacent), forces tree offsets, `RebuildRiverPlotTile` ("cut out canyons"), re-contours adjacent rivers, `setLayoutDirty` (10048-10108). The DLL side of a live redraw exists and runs |

What the setters do NOT update (each verified by reading the callee list above):

1. **Irrigation chains** (`m_bIrrigated`, the propagation of irrigation along `bCarriesIrrigation` improvements).
   `updateIrrigated` (6138-6176) is called only from `setArea` (5820), `setOwner` (6460), `setImprovementType` (7429),
   7667, `CvCity::changeFreshWater` (20341-20346), `CvTeam::changeIrrigationCount` (CvTeam.cpp 3355-3362, whole map)
   and `CvGame::doPreTurn0` (593, new games only). The plot itself and its neighbours see the new fresh water at once
   (`isFreshWater` 1776-1814 and `isIrrigationAvailable` 1854-1859 are computed live, no cache), so a farm next to
   the channel is irrigated immediately; a CHAIN of farms further away is extended only at the next trigger.
2. **Plot groups / trade connection along the river.** `isRiverNetwork` / `isTradeNetworkConnected` (5430-5553) read
   `isRiver()` live, but the plot groups are only rebuilt by `updatePlotGroup()`, which the river setters never call.
   A new river link between two cities is not a trade connection until something else on those plots calls
   `updatePlotGroup` (route, owner, terrain, improvement bonus change) or a full `updatePlotGroups()` runs (tech /
   vassal / deal paths: CvTeam.cpp 787, 1421, 1648, 4036, 4865, 4896; CvPlayer.cpp 2264, 2818, 11905, 23561, 23660).
   **Not on load**: `CvGame::onFinalInitialized` (CvGame.cpp 485-583) recomputes plot-group HASHES only (518), the full
   rebuild is in `doPreTurn0` (591) for new games.
3. **City fresh-water health.** `CvCity::m_iFreshWaterGoodHealth` is a cache set by `updateFreshWaterHealth`
   (CvCity.cpp 8061-8075), called only at city init (378), `changeFreshWater` (20345) and `recalculateModifiers`
   (22387). A channel dug past a city does not give it the fresh-water health until one of those runs.
4. **Building prerequisites** (`bRiver`, `bFreshWater` in `CvCity::isValidBuildingLocation` 18292-18316) read the plot
   live, but `CvCity::canConstruct` results are cached in `m_bCanConstruct`, flushed in `CvCity::doTurn` (1278) and on
   building / religion / bonus changes - so a river building shows up in the build list from the next turn on (or at
   once if anything else flushes). Existing buildings are never re-validated when a river or coast goes away.
5. **Features.** `canHaveFeature` (5355-5387: `isRequiresRiver`, `isNoRiver`) is only asked when a feature is placed
   or grows; flood plains are neither created by a new river nor removed when one goes.
6. **Improvements.** `canHaveImprovement` (river side 3007-3008, 3041-3064) is only asked by builds and upgrades; a
   watermill whose river disappears stays. A new river makes `bRequiresRiverSide` builds legal at once.
7. **Culture distance** (Realistic Culture Spread): `CvCity` culture distance adds a river-crossing penalty
   (CvCity.cpp 6510-6515); it is recomputed when the city recomputes distances, not by the setter (UNVERIFIED how
   often; harmless).
8. **Canal / choke values** (Super Forts, `CvPlot::calculateCanalValue` 4114 ff.): computed once per game
   (`CvGame::ensureChokePointsEvaluated` 11510-11520, version 2), never for map changes. The C2C authors' own comment
   (CvGame.cpp 536-540) names "terra-forming leading to water<->land transformations" as a future reason to recompute.

### A.3 Python, WorldBuilder, and the pack's earlier river edit

- Python (`CvPythonPlotLoader.cpp`): `isNOfRiver / setNOfRiver / isWOfRiver / setWOfRiver` (81-84), `getRiverWEDirection
  / getRiverNSDirection` (85-86), `get/setRiverID` (111-112), `isRiver / isRiverSide / isFreshWater` (24-27),
  `isRiverCrossing` (133). Map: `recalculateAreas`, `resetPathDistance`, `calculatePathDistance` (CyMapInterface.cpp
  88-91); `CyMapGenerator().doRiver(plot, eDir)`. NOT exposed: `updateIrrigated`, `updatePlotGroup`, any city
  fresh-water refresh, `calculateCanalValue`. A Python workaround for irrigation exists: `CyTeam.changeIrrigationCount
  (+1)` then `(-1)` runs `CvMap::updateIrrigated` twice (CvTeam.cpp 3355-3362) - fine for a probe, not for content.
- WorldBuilder (C2C's is Python): `Screens\Worldbuilder\WorldBuilder.py` 311-330 + `placeRiverNW .. placeRiverSE`
  (397-480) only call `CyPlot.setWOfRiver / setNOfRiver` with a direction - exactly the setter path of A.2. That the
  river then draws live in the game is exe behaviour reported in the brief (I did not see a run); it means the
  `updateRiverSymbol` path is the one the exe expects.
- **The pack's own edit (2026-11-18), `HZ\bench\scenarios\more_rivers.py`**: run in the real game on a COPY of the
  player's save (`bench\out\rivers1-3\bench.log`): it called only `CyMapGenerator().doRiver(plot,
  NO_CARDINALDIRECTION)` (318 sources, 1.6 s for 2,090 - 1,157 = 933 new edges on a 164 x 164 map) and
  `setWOfRiver / setNOfRiver(False, ...)` to strip off-Earth edges (none needed); then `saveGame`. Run 3 loaded the
  edited save and counted the same 3,441 river tiles / 2,090 edges -> **rivers live entirely in the plot's saved data**
  (CvPlot::read 10927-11095 reads `m_iRiverID`, `m_iRiverCrossingCount`, both flags, both directions, the crossing
  array, `m_baseYields`). Nothing went wrong in the log; but it refreshed nothing of A.2 items 1-3 either, and no
  picture of the live redraw was taken (the save was reloaded, so the player saw rivers created from saved flags).
  Items 1-2 stayed stale in that save until the next trigger (load does not rebuild them, see A.2).

### A.4 Geometry a dug segment must obey

Read from the engine's own generator `CvMapGenerator::doRiver` (281-421) and `updateRiverCrossing`:

- A river is a walk along the CORNER grid; each step sets one edge flag on the plot that owns the edge (north step:
  `setWOfRiver(N)` on the plot west of the edge; east step: `setNOfRiver(E)` on the plot north of it, etc., 302-367).
- The generator never sets an edge whose two plots are not both land (311, 328, 344, 360), stops when the next corner
  touches water (`hasCoastAtSECorner` 384-387, the "mouth"), and refuses to start where another river ID already is
  (290-296: no branching at generation). Rivers therefore normally have one dead end (the source) and end at water.
- `setPlotType(PLOT_OCEAN)` removes the edges of a plot turning to water and the N/W neighbours' edges onto it
  (6657-6672): the engine actively keeps "no river edge on water".
- What the EXE draws for (a) a junction (three or four edges at one corner - the generator can produce these when a
  later river runs into an earlier one, `doRiver` stops at the other river only if that plot's ID differs), (b) a
  one-edge river touching nothing, (c) flows that disagree at a corner: **exe behaviour, UNVERIFIED.** The generator
  output (sources = dead ends, rivers ending on other rivers) draws sanely in every game, so "extend an existing river
  or start at fresh water, flow away from the source, end at water or at another river" is the safe family.

### A.5 Where a build completes, and the smallest clean "creates a river edge" effect

- Path: `CvUnit::build` (CvUnit.cpp 11174-11250) -> `CvPlot::changeBuildProgress(eBuild, workRate, PlayerTypes)`
  (CvPlot.cpp 12773-12786) -> `changeBuildProgress(..., TeamTypes)` (9708-9907). On completion, in this order: bonus
  placement (9733-9846), improvement unless the build is a feature / terrain pseudo build (9849-9854), route
  (9856-9859), feature removal (9864-9889), `TerrainChange` (9892-9896), `FeatureChange` (9897-9901). Back in
  `CvUnit::build`: culture claim, `bKill`, experience, then the Python event `unitBuildImprovement` (11248).
- Legality: `CvUnit::canBuild` (11141-11171) -> `CvPlayer::canBuild` (tech, gold) -> `CvPlot::canBuild` (3231-3456).
  `CvPlot::canBuild` returns true only if at least one effect is valid (`bValid`: improvement, route, feature
  removal, terrain change, feature change); a build with none of them is never legal - **a river build needs a
  `bValid` branch of its own.**
- The Python `canBuild` callback is NOT a usable hook: our round-3 performance patch (CvPlot.cpp 3143-3189) answers
  -1 without calling Python for every build whose type does not start with `BUILD_BONUS_` (and for water / bonus
  plots). A Python-gated river build would have to be named `BUILD_BONUS_...` - a hack; a C++ rule is cleaner.
- `CvBuildInfo` (CvInfos.h 3800-3880, read in CvInfos.cpp 12316-12412) has `TerrainChange`, `FeatureChange`,
  `ImprovementType`, `RouteType`, `PlaceBonusTypes`, `TerrainStructs`, `MapCategoryTypes`, `PrereqBonusTypes`; no
  river, plot-type or canal tag. The schema is `Assets\XML\Schema\C2C_CIV4UnitSchema.xml` (124, 176: `TerrainChange`).

**Proposal A (C++).** One new build tag `<iRiverChannel>1</iRiverChannel>` (int, 0 = none; reserve 2 for "remove"
later). Completion in `changeBuildProgress` right after `FeatureChange`: `digRiverChannel(ePlayer)`. Legality in
`CvPlot::canBuild`: a new branch "river channel" that sets `bValid` only if `findChannelEdge()` finds an edge.

`findChannelEdge()` - the rule, no player choice needed:
1. The worker's plot P must be land, not peak, not a city plot (a city plot would be fine for the river but the
   build list of a city tile is the city's - keep it simple), and `!isRiverSide()` (P has no cardinal river edge yet).
2. Candidate edges = P's four sides whose other plot Q is land (the engine's own "land on both sides" rule).
3. A candidate is CONNECTED if one of its two end corners touches fresh water: an existing river edge at that corner,
   or a fresh-water lake plot (`isWaterAndIsFresh`) or ANY water plot at that corner (a channel may run inland from
   the sea - it is still a river in the engine; or require fresh water only: designer's choice, see What I would
   build).
4. Pick the connected candidate with the best score: prefer the side that touches an existing river (extends it), then
   the side whose other plot Q is not yet a river plot (spreads fresh water to a new plot), then the side towards the
   owner's nearest city; ties by direction order N, E, S, W (deterministic, no random draw - no game-state RNG use).
5. Flow direction: AWAY from the connected corner towards the open corner when the connection is a river SOURCE side
   (the channel continues the river downstream) - but if the connected corner is water (lake / sea), flow TOWARDS
   that water (the channel drains into it; a mouth). For an existing river touching the corner, copy that river's
   direction sense: if the existing edge flows into the shared corner, the new edge flows out of it, and vice versa.
   This keeps "one source, one mouth" in every case except where the channel links two waters (then flow towards
   the larger area; cosmetic).

Two-build alternative (no scoring): `BUILD_CHANNEL_NS` / `BUILD_CHANNEL_WE` (tag value 1 = the plot's east edge, 2 =
its south edge - exactly the plot's own two flags, no neighbour writes). The worker then has to stand on the right
side of the edge; more buttons, simpler code (about 40 lines less). I recommend the single scored build: the
player's request is "rivers a civilization digs", not edge editing.

`digRiverChannel` then does, in this order (everything A.2 leaves stale):
`setWOfRiver / setNOfRiver` on the owning plot (P or the W / N neighbour), `setRiverID` (copy the neighbour's ID or
`getNextRiverID` + increment), then `updateIrrigated()` on the plots of `rect(1,1)` around both end corners (each
call is a small flood; 6 plots), `updatePlotGroup()` on P and Q (as `setPlotType` does at 6723-6727), and for every
city whose plot is within 1 of the edge: `updateFreshWaterHealth()` + `FlushCanConstructCache()`. Size: about 140
lines (tag + read + checksum 15, canBuild branch 10, findChannelEdge 60, digRiverChannel 45, help text 10).

---------------------------------------------------------------------------------------------------------------

## B. Plot type and terrain at run time

### B.1 `CvPlot::setPlotType(eNew, bRecalculate = true, bRebuildGraphics = true)` (CvPlot.cpp 6552-6850)

In order of execution:

| step | lines | note |
|---|---|---|
| **`erase()` if water <-> land** | 6564-6567, body 528-547 | **kills EVERY unit on the plot with `kill(false)` = immediate delete (CvUnit.cpp 1468 ff., ends in `owner.deleteUnit`), kills a city there (`pCity->kill`), removes bonus, improvement (r10: `clearImprovements()`), route, feature, both river edges, river ID** |
| movement hash | 6569-6576 | the path step-cost cache stays correct |
| sight | 6578-6582 | `updateSeeFromSight` before / after |
| base yield | 6584-6604 | hills / peak yield delta |
| `updatePlotGroup()` | 6606 | this plot |
| terrain | 6608-6649 | only if the terrain's water flag no longer matches: to land -> `LAND_TERRAIN` = `TERRAIN_GRASSLAND` (GlobalDefines.xml 88); to water -> `setClimateAppropriateWaterTerrain(1..3)` = COAST / SEA / OCEAN of the row's climate - **always salt water**, never `TERRAIN_LAKE_SHORE` |
| step finder reset | 6651 | `CvMap::resetPathDistance` (FAStar `ForceReset` of the step finder) |
| river edges onto a new water plot | 6657-6672 | N / W neighbours' edges removed (the plot's own were erased) |
| neighbour water re-terrain | 6677-6720 | every water neighbour gets the coast / sea / ocean terrain its new distance to land asks for; `correctWaterTerrains` (2223 ff.) carries it outwards. **A fresh `TERRAIN_LAKE` (iDistanceToLand 2) next to new land becomes salt `TERRAIN_COAST`** (6709-6711 and `correctWaterTerrain`). `TERRAIN_LAKE_SHORE` (distance 1) survives |
| yields, plot groups | 6723-6727 | `updateYield` + `updatePlotGroup` on the 8 neighbours |
| city work potential | 6729-6737 | `updatePotentialCityWork` over the 21-plot radius |
| map / player / team counters | 6739-6750 | `CvMap::changeLandPlots`, `changeNumBonusesOnLand`, owner's and team's `changeTotalLand` |
| **areas** | 6752-6838 | see B.2 |
| graphics | 6841-6849 | `RebuildPlot(x, y, true, true)`, feature / route / river symbols, layout dirty |

NOT done by `setPlotType`: canal / choke values (A.2 item 8); validity of an improvement or bonus that STAYS (land
<-> hills / peak: a farm needing flatlands stays on a new hill; a hill-only bonus stays on a levelled plot); the
units are killed, not moved. Coastal and lake tests are live (CvPlot 1702-1773; CvArea 499-502: lake = water area
with fewer tiles than `iOceanMinAreaSize`, 26 on Giant), so a city becomes / stops being coastal at once for new
builds and ships; existing harbours etc. are never re-validated (A.2 item 4).

`setTerrainType` (6878-6924): XOR hash, terrain yield delta, `updatePlotGroup`, `RebuildPlot(.., false, true)`, and -
**important** - if the new terrain's water flag differs from the plot's (`iDistanceToLand > 0` = water, CvInfos.h
4384) it calls `setPlotType(isWater() ? PLOT_LAND : PLOT_OCEAN)` (6918-6921), terrain kept. So **the existing build
tag `TerrainChange` already turns water into land (a land terrain on a water plot) and land into water (a water
terrain on a land plot)**, through the same `erase()`. Census (`census.txt`): no live build does it today (every live
`TerrainChange` is a land terrain on land; the P2K ones are space terrains); `IMPROVEMENT_SANITIZE_WATER` is a
`bPlacesTerrain` placeholder without a build. Note also: `CvPlot::canBuild` checks a terrain-change build only for
"not the same terrain" (3433-3442) and `CvPlayer::canBuild` (CvPlayer.cpp 7630-7721) has no border rule for it - the
live terraform builds get their legality and border rules from their placeholder improvement
(`IMPROVEMENT_TERRAFORM_*`, `bPlacesTerrain`, via `canHaveImprovement` and 3339-3358). Round-12 builds should do the
same (a placeholder improvement per build).

`setFeatureType` (6942 ff.): yield delta incl. the feature's river yield, symbol, removal of improvements that
require the feature (7066-7072); no area / plot-type effects.

### B.2 Areas: local update or `CvMap::recalculateAreas`

`setPlotType` with `bRecalculate` decides (6752-6838):
- to water: the cardinal water neighbours must all be in ONE water area; to land: all 8 land neighbours in ONE land
  area; else full recalculation.
- else the "ring" test: walk the 8 neighbours and count changes of area; more than 2 = the plot joins or splits
  something (a polder closing a strait, a reservoir cutting a land bridge) -> full recalculation.
- else LOCAL: `setArea(-1)` (and delete the old area if it was this one plot), then the neighbour's area or a new
  one-plot area. Cheap: two `processArea` calls + `updateIrrigated` + `updateYield` of one plot.

`CvMap::recalculateAreas` (CvMap.cpp 1165-1177) + `calculateAreas` (1620-1642): `setArea(-1)` on every plot, DELETE
every `CvArea` (`m_areas.removeAll()`), flood fill per new area, `setArea(id)` on every plot (CvPlot 5804-5824 ->
`processArea(-1)` / `processArea(+1)`, `updateIrrigated()` with an FAStar `create` / `destroy` per plot, `updateYield()`).

**Cost on 200 x 200 (40,000 plots), from the code:** `processArea` (10746-10853) loops `MAX_PLAYERS` = 51
(CvDefines.h 90) x (unit power + `plotCount` x (2 + 56 unit-AI types; CvEnums.h `NUM_UNITAI_TYPES`)) plus 51 teams:
about 3,000 `plotCount` calls per plot and direction, about 240 million for the map (each a call plus a walk of the
plot's unit list), plus 40,000 each of `updateIrrigated`, `updateYield` and `gDLL->callUpdater()`. Estimate: **2 to 6
seconds** of frozen game in the player's Giant game (UNVERIFIED - probe P4 measures it).

**What a full recalculation loses** (fields of `CvArea`, CvArea.h 168-214, that `processArea` does not rebuild):
- `m_abHomeArea` - set ONLY when a capital moves (CvPlayer.cpp 11499-11503 -> `CvArea::setHomeArea` 809-819). After a
  recalculation no area is anyone's home area, so `getTotalAreaMaintenanceModifier` (821-828) applies the civics'
  `OtherAreaMaintenanceModifier` (raw grep of the live civic XML, comments not blanked: 78 non-zero
  `iOtherAreaMaintenanceModifier`, 69 non-zero `iHomeAreaMaintenanceModifier`) to EVERY city, and the home / other area
  civic savings (CvCity.cpp 7545-7580) flip. Persists until a capital moves.
- `m_aiMaintenanceModifier` (buildings' `AreaMaintenanceModifier` / `OtherAreaMaintenanceModifier`, added by
  `CvPlayer::processBuilding` 7565-7575) and `m_aiCleanPowerCount` (Python) - gone until a full
  `CvGame::recalculateModifiers` (which clears and re-adds them: `CvArea::clearModifierTotals` 189-210).
- AI-only, rebuilt per turn: `m_aeAreaAIType` (`CvTeamAI::AI_doTurnPre` 163 -> `AI_updateAreaStragies`),
  `m_aiBestFoundValue`, `m_aTargetCities`; spawn counts are a lazy cache (-1 default, CvArea.cpp 1198-1211).
- Area IDs change. I found no class member that keeps an area id across turns (members of CvPlayer(AI), CvTeam(AI),
  CvCity(AI), CvUnit(AI), CvSelectionGroup, path generator); the plot's `m_pPlotArea` is reset in `setArea`.

The live Python callers (`CvRandomEventInterface.py` 6189-6239 / 6300 volcano events, `CvEventManager.py` 1285-1294
fusion nukes, WorldBuilder `WBPlotScreen.py` 621-641) all pass `bRecalculate = True`: a volcano rising in a strait
between two islands already triggers a full recalculation and the home-area loss today (rare).

### B.3 Caches keyed on plot or area (ours and C2C's)

| cache | keyed on | after a plot-type / terrain / river change |
|---|---|---|
| step-cost cache (CvPlot.cpp 4362) | plot movement hash | correct: every setter XORs the hash |
| FAStar step finder | - | reset by `setPlotType` (6651) |
| plot / border danger caches | turn | rebuilt per turn |
| `CvCity::m_bCanConstruct` | city | flushed per city turn (A.2 item 4) |
| Python `canBuild` shortcut (our perf round 3, CvPlot.cpp 3143-3189) | build name, bonus, `isWater()` read live | correct |
| raw-vicinity bonus cache (our perf patch, CvCity.cpp 20990) | city | a bonus erased by a polder / reservoir: stale until the city's next bonus recount (UNVERIFIED how soon; same as any bonus removal by an event) |
| march memory (rebuilt11, `apply_patches11march.py`) | unit id, waypoint | self-healing (a failed short path triggers the full evaluation) |
| stranded memory (`apply_patches12stranded.py`; per the guide never installed) | group, plot | would reuse "not stranded" 3-5 turns on a plot that became isolated - harmless |
| r10 layers (`apply_patches8core*`) | plot | water <-> land: `erase` -> `clearImprovements()`; land <-> hills: layers not re-validated (as the primary) |
| r10 proxy plots (drawing, `apply_patches8gfx.py`) | plot | after `RebuildPlot` of a plot with complementaries: UNVERIFIED |
| Super Forts canal / choke values | plot, once per game | stale (A.2 item 8) |
| `CvCity::m_iFreshWaterGoodHealth` | city | stale (A.2 item 3) |

### B.4 Rules a water -> land or land -> lake change must follow

Water -> land (polder):
1. A water plot with land on at least one side that is NOT the last water between two land areas or two seas
   (ring test: no full recalculation; B.5 helper).
2. Shallow water only: terrain `iDistanceToLand == 1` (coast, polar / tropical coast, `TERRAIN_LAKE_SHORE`).
3. Terrain: `setPlotType` gives grassland; the build then sets the polder terrain (recommend `TERRAIN_MARSH`, so the
   live `IMPROVEMENT_HZ_POLDER` - a marsh improvement, `Horizons_WN_CIV4ImprovementInfos.xml` - is the natural second
   step; or grassland directly - designer's choice).
4. Units: the builder is a SEA unit standing on the plot (a land worker cannot act on water: `CvUnit::canBuild` ->
   `isValidDomainForAction`, CvPlot.cpp 5577-5590). **Today `erase()` deletes it inside `changeBuildProgress`, and
   `CvUnit::build` then calls `finishMoves()`, `deselect()`, `plot()`, `kill()` on the deleted object (CvUnit.cpp
   11205-11248): use after free.** The change must move units, not kill them (B.5).
5. Remaining water: neighbours re-terrain to coast; a fresh lake next to the polder must stay fresh (B.5).
6. Fresh water of the new land comes for free (`isFreshWater` live).

Land -> lake (reservoir):
1. Flat land, no city, owner = builder's team, an escape plot for the builder.
2. Terrain: `TERRAIN_LAKE_SHORE` (fresh, distance 1), set AFTER `setPlotType` (which gives salt coast), and only if
   the resulting water area is a lake or joins fresh water. A reservoir touching the sea joins the sea: refuse.
3. Rivers: the plot's own edges and the N / W neighbours' edges onto it are removed (6657-6672, erase); the S / E
   neighbours' edges onto it live on THEIR plots and keep their flags, but `updateRiverCrossing` no longer counts an
   edge with water on one side (9269): the river now "ends in the lake" (drawing: exe, UNVERIFIED). The live
   `IMPROVEMENT_HYDRO_DAM` and `IMPROVEMENT_WATERMILL` need a river side (`bRequiresRiverSide`, census): a reservoir
   can strand one; refuse, or accept the loss (design).
4. No full area recalculation (ring test): a reservoir never cuts a land area in two.

Land <-> hills / peak: no `erase`, no area work, sight and yield handled; the live mod already does it from Python
(volcano, fusion nukes). Missing only: re-validate the plot's improvement(s) and bonus.

### B.5 Patch points

- `CvPlot::erase(bool bKillUnits = true)` and `setPlotType(..., bool bKeepUnits = false)`: with `bKeepUnits` the units
  are not killed; after the type change `verifyUnitValidPlot()` (1391-1440) jumps them to the nearest valid plot.
  `CvUnit::jumpToNearestValidPlot` kills on failure, so `canBuild` must require an escape plot for the builder
  (another water plot adjacent for a sea builder, a land plot for a land builder).
- `CvPlot::wouldRecalculateAreas(PlotTypes eNew) const`: the decision block 6754-6821 as a const helper, used by
  `setPlotType` and by the new builds' legality.
- After any full recalculation in a running game (`CvMap::recalculateAreas` when `isFinalInitialized`): re-set every
  living player's home area from its capital (`setHomeArea(ePlayer, NULL)`) and re-add the buildings' area
  maintenance (loop cities x buildings) - or run the existing full `recalculateModifiers` (slow, complete). This also
  repairs the old Python callers.
- Lake fidelity: in 6677-6720 and `correctWaterTerrain`, a water plot whose terrain `isFreshWaterTerrain()` stays
  fresh (LAKE -> LAKE_SHORE when it becomes adjacent to land) instead of salt coast.
- Order inside `changeBuildProgress`: the plot-type change runs BEFORE `TerrainChange` (else `setTerrainType` flips the
  plot itself with default flags), and units are moved before `CvUnit::build` touches its unit again.

---------------------------------------------------------------------------------------------------------------

## C. Canals

### C.1 What lets a ship onto a land plot today

`CvUnit::canEnterPlot` (CvUnit.cpp 5745 ff.), domain switch 5837-5845, for `DOMAIN_SEA`: the move is refused when
`!isWater() && !canMoveAllTerrain() && !pPlot->isCanMoveSeaUnits() && (!pPlot->isFriendlyCity(*this, true) ||
!pPlot->isCoastalLand())`. So a ship may enter a land plot if:

1. **`isCanMoveSeaUnits()`** (CvPlot.cpp 5396-5399): the plot's improvement has `bCanMoveSeaUnits` (C2C tag,
   CvImprovementInfo.cpp 911; the constructor default `true` at 76 is overwritten by the optional-tag reader's
   default `false`, CvXMLLoadUtility.h 119). **No live improvement sets it** (census). No team test at all: with such
   an improvement ANY ship - also an enemy's - could enter. The tag's only build rule is "coastal land"
   (`canHaveImprovement` 2986-2987: `isCanMoveSeaUnits() && !isCoastalLand()` = invalid).
2. **A friendly city or `bActsAsCity` improvement on coastal land** (`isFriendlyCity(unit, true)` 5088-5125 via
   `isCity(true, team)`: own team, open borders, vassal; refused with a visible potential enemy defender). Live
   `bActsAsCity` improvements: Fort, Wooden Palisade, Abatis, Command Bunker / Center, two fortified caves, Aquatic
   Forcefield, and five P2K space bases (census). This is BtS's "fort = one-tile canal" (Super Forts).
3. `canMoveAllTerrain` units.

`isCoastalLand(-1)` (1702-1719) = any adjacent water plot. **A chain is passable only while every tile of it touches
water.** A two-tile isthmus of forts works today; a canal through inland plots does not (neither forts nor a
`bCanMoveSeaUnits` improvement can stand / be entered there).

### C.2 Path finder, plot groups, AI

- Path validity: `ContextFreeNewPathValidFunc` (CvGameCoreUtils.cpp 3158 ff.) -> `CvSelectionGroup::canEnterOrAttackPlot`
  (CvSelectionGroup.cpp 2918-2935) -> `CvUnit::canEnterPlot`: a plot a ship may enter is a plot the path finder uses;
  the only sea-specific step rule is "no diagonal water-to-water move between two land corners" (3190-3196), which
  does not apply to moves from / to a land plot. Human go-to and AI paths therefore follow a canal chain.
- `CvReachablePlotSet::canMoveBetweenWithFlags` (CvReachablePlotSet.cpp 292-315): with `MOVE_ALLOW_ADJACENT_COASTAL`, a
  sea group may step from water onto coastal land but not onward from a land plot that is not a friendly city -
  reachable-set floods (AI target search) stop at a `bCanMoveSeaUnits` tile that is not acts-as-city.
- AI naval planning is area-based: `CvUnitAI.cpp` has 47 `area() ==/!= area()` tests; a ship's targets are in its
  own water area, and a ship standing in a canal tile is in a LAND area (its `area()` and the area unit counters of
  `processArea` / unit moves). The AI builds one-tile canals: `AI_fortTerritory(bCanal)` (CvUnitAI.cpp 21085-21110)
  values `bCanMoveSeaUnits` builds (+2000) and acts-as-city forts on plots with a Super Forts canal value
  (`CvPlayerAI::AI_getPlotCanalValue` 25528). Whether the AI sends fleets through a multi-tile canal into another
  sea: UNVERIFIED (expected: only when a path search is asked for a target that some area test lets through). Worker
  and naval AI are `r12-eng-earthai`'s.
- Trade network: a canal tile is land; `isNetworkTerrain` (5450-5462) counts only water owned by the team (or terrain
  trade). Two seas joined by a canal are NOT one trade network unless the canal tiles carry a route, a city or a
  RIVER (`isRiverNetwork`, A.2). A river channel along the canal is therefore the natural "trade" half of a canal.
- Removal: when an acts-as-city improvement goes, `setImprovementType` calls `verifyUnitValidPlot` (7453-7456) and
  ships jump away; for a `bCanMoveSeaUnits` improvement it does not - ships would sit stranded on land.

### C.3 Does the live mod have a canal?

No canal improvement, route or build (census: improvements / builds / routes named CANAL: none; `bCanMoveSeaUnits=1`:
none; the one sea route flag is `ROUTE_TUNNEL bSeaTunnel` = LAND units under water). Canals exist only as BUILDINGS
and wonders: `BUILDING_GONDOLA_CANALS`, `BUILDING_IRRIGATION_CANALS`, and the pack's own wonders `BUILDING_HZ_GRAND_CANAL`,
`_SUEZ_CANAL`, `_PANAMA_CANAL`, `_LEGACY_CANALS`, `_GANGES_CANAL`, `_LINGQU_CANAL`, `_CORINTH_CANAL`, `_ERIE_CANAL`,
`_CANAL_BASIN`, `_CANAL_DU_MIDI` (plus dams, terraces, qanats, levee, reservoir, Dutch dike: `census.txt`). The live
mod also already has `IMPROVEMENT_HZ_POLDER` (marsh, primary), `IMPROVEMENT_HZ_TERRACES` (hills, complementary
`bSecondaryLayer`) and `IMPROVEMENT_HZ_QANAT` - improvements, none of which changes the map.

### C.4 What a canal patch touches (the tag exists: `bCanMoveSeaUnits`)

1. `canHaveImprovement` 2986-2987: allow `bCanMoveSeaUnits` on land that is coastal OR has a cardinal neighbour with
   a `bCanMoveSeaUnits` improvement (the chain grows from the coast, one tile at a time). About 8 lines.
2. `canEnterPlot` 5841: a canal tile admits a ship only if the plot is unowned or `isFriendlyCity`-style friendly
   (own team, open borders, vassal) - a new `CvPlot::isCanalOpenTo(TeamTypes)`. Keep `isValidDomainForAction`
   team-free (it is used for builds and unit placement). About 15 lines.
3. Cardinal moves only between a canal tile and its neighbours (a real canal has no diagonal banks) - optional, in
   `canEnterPlot` / path validity. About 10 lines.
4. `setImprovementType` 7453: also `verifyUnitValidPlot` when the old improvement had `bCanMoveSeaUnits`. 1 line.
5. Trade: optional - `isNetworkTerrain` true for the owner on a canal tile, and `updatePlotGroup` when a canal
   improvement is placed / removed (the mutator only updates groups when bonus trade changes). About 8 lines.
6. AI: hand-over (`r12-eng-earthai`).
With r10 layers: `isCanMoveSeaUnits` is "ANY layer" in `ENGINE_MAP_CORE.md` A.6 - unchanged by this.

---------------------------------------------------------------------------------------------------------------

## D. Interplay with round 10's stacked improvements

Rules from `r10\ENGINE_MAP_CORE.md` C.2-C.4 and A.2: a tile has one primary (layer 0) and up to two complementary
(`bSecondaryLayer`) improvements; builds with `TerrainChange` / `FeatureChange` never place their improvement
(CvPlot.cpp 9849-9854), and their placeholder improvements (`bPlacesTerrain`, `bGraphicalOnly`) are "pseudo
improvements" that may never be `bSecondaryLayer` (C.4: a load error).

| work | improvement? | why |
|---|---|---|
| river channel | **none** | edge flags only; coexists with anything on both plots; carries a placeholder improvement only for border / terrain legality, like the terraform builds |
| polder (water -> land) | **none** (pseudo build) | the plot is new land with no improvement; the follow-up is an ordinary build (live `IMPROVEMENT_HZ_POLDER` on marsh, or a farm) |
| reservoir (land -> lake) | **none** (pseudo build) | `erase` / `clearImprovements` clears all layers; the plot is water afterwards |
| raise / level hills | **none** (pseudo build) | layers stay but must be re-validated (r10's per-layer re-validation helper of `doBonusDepletion`, `ENGINE_MAP_CORE.md` A.2) |
| canal tile | **primary** (layer 0) | it is the tile's land use (no farm on a canal); not `bActsAsCity` (r10 forbids that on complementaries anyway, C.3); complementary layers may stay on it (watchtower, windmill) unless the designer gives it a refusing land-use mark |
| terraces | already a complementary (`IMPROVEMENT_HZ_TERRACES`) | no map change needed |

---------------------------------------------------------------------------------------------------------------

## What I would build (engine `rebuilt15`)

All items are new code paths; none changes the save format (plot type, terrain, rivers, areas, improvements are all
already in `CvPlot::read/write` and `CvMap`/`CvArea` saves). New XML tags live only in info classes (read at load,
part of the info checksum, never saved), so **older saves load in rebuilt15, and rebuilt15 saves load in rebuilt14
as long as the content does not differ** (content changes are the usual remapped-enum story). New tags need
`Assets\XML\Schema\C2C_CIV4UnitSchema.xml` entries at install time.

| # | item | functions | C++ lines | risk |
|---|---|---|---|---|
| E1 | **Safe reshape**: `erase(bool bKillUnits)`, `setPlotType(.., bKeepUnits)`, `verifyUnitValidPlot` after the change; refuse city plots | CvPlot.cpp 528, 6552 | 25 | medium: unit jumps mid-`CvUnit::build` (the builder is moved, not deleted; `build` continues on the moved unit) |
| E2 | **Area guard + repair**: `wouldRecalculateAreas(eNew) const` (refactor of 6754-6821); after a full `recalculateAreas` in a running game re-set home areas from capitals and re-add buildings' area maintenance | CvPlot, CvMap.cpp 1165 | 70 | low |
| E3 | **Lake fidelity**: fresh water terrains stay fresh in 6677-6720 / `correctWaterTerrain`; a new water plot in a lake area gets `TERRAIN_LAKE_SHORE` | CvPlot | 30 | low |
| E4 | **Build tag `PlotTypeChange`** (PLOT_LAND on shallow water = polder, PLOT_OCEAN on flat land = reservoir, PLOT_HILLS / PLOT_LAND = raise / level): read, checksum, copyNonDefaults; `canBuild` branch with B.4 rules (shallow water, escape plot, no recalc, no city, lake-only reservoir, own territory via the placeholder improvement); completion in `changeBuildProgress` BEFORE `TerrainChange`; re-validation of improvement layers and bonus after land <-> hills; help text | CvInfos, CvPlot, CvGameTextMgr | 130 | medium (one probe each) |
| E5 | **Build tag `iRiverChannel`** (Proposal A, A.5): `findChannelEdge`, `digRiverChannel` incl. the refreshes of A.2 items 1-3 | CvInfos, CvPlot, CvCity | 140 | medium: drawing is the exe's |
| E6 | **Canal chain** (C.4 items 1-5) on the existing tag `bCanMoveSeaUnits` | CvPlot, CvUnit | 45 | medium: AI navigation, ships counted in land areas |
| E7 | **Local canal / choke refresh** after a reshape or a canal (recompute `calculateCanalValue` / `calculateChokeValue` for plots within 3) | CvPlot | 15 | low (cost: a few path distances) |
| E8 | **Python**: `CyPlot.updateIrrigated`, `updatePlotGroup`, `canDigRiverChannel`, `digRiverChannel`, `wouldRecalculateAreas`, `reshape(plotType, terrain)`; `CyCity.updateFreshWaterHealth` | Cy* | 40 | low |

Total about 500 lines. E1-E3 are worth having even without new content (they repair today's volcano / WorldBuilder
paths).

**Cheapest probes, Python only, before any C++** (bench scenario in the style of `bench\scenarios\more_rivers.py`, on
a COPY of the player's save, `ctl:autoplay=0`, edits in `onStart`, pictures with the bench's `shot()`; run only by the
bench agent):

- **P1 river dig, live redraw** (risk E5): on 4 plots near a city of the active player call `setWOfRiver` /
  `setNOfRiver` for (a) one edge extending an existing river downstream, (b) an edge making a junction, (c) an
  isolated edge touching nothing, (d) an edge with reversed flow; picture WITHOUT reload, then save, reload, picture.
  Read back `isRiver`, `isRiverSide`, yields, `isFreshWater`, the city's health. Proves the drawing and A.2.
- **P2 polder** (risk E1/E4): on a coast plot with NO units, beside own land, not closing a strait: time
  `setPlotType(PLOT_LAND, True, True)` + `setTerrainType(TERRAIN_MARSH, True, True)`; check area ids and tile counts of
  the land and water areas, `CyMap.getLandPlots`, the nearby city's `isCoastal`, picture; save, reload, compare.
- **P3 reservoir** (risk E3): a flat plot beside a river, no units, no city: `setPlotType(PLOT_OCEAN, ...)` then
  `setTerrainType(TERRAIN_LAKE_SHORE, ...)`; check `isLake`, the neighbours' `isFreshWater`, what happened to an
  adjacent `TERRAIN_LAKE` (if one is found on the map), the river edges around it, picture.
- **P4 full area recalculation** (risk E2): sum of all cities' `getMaintenanceTimes100` per player, then time
  `CyMap().recalculateAreas()`, then the sum again. Gives the cost on the Giant map and proves (or kills) the
  home-area loss. Never save that game.
- **P5 unit on a reshaped plot** (confirms the E1 crash risk safely): DO NOT call `setPlotType` under a unit in the
  player's game copy - the source already shows the delete. Instead check in P2 that a ship on an ADJACENT plot is
  unaffected. The crash path itself is only tested after E1 exists (a work boat completing a polder build).
- **P6 canal** (risk E6): give a fort (acts-as-city) to two adjacent coastal land plots across an isthmus and move a
  ship through by `pushMission(MISSION_MOVE_TO)`; then the same with one fort NOT touching water (expected refusal).

---------------------------------------------------------------------------------------------------------------

## UNVERIFIED

- Exe drawing of a river edge added at run time (WorldBuilder evidence is the brief's, not a run I saw), of junctions,
  isolated edges, reversed flows, and of a river ending at a new lake (A.4, B.4). Probe P1 / P3.
- That `RebuildPlot` redraws a water <-> land change cleanly in a running game incl. neighbouring water colours and
  r10 proxy plots of complementary improvements. Probes P2 / P3.
- The cost of `recalculateAreas` on the Giant map (estimate 2-6 s) and the size of the maintenance jump. Probe P4.
- How soon the raw-vicinity bonus cache and the Realistic Culture Spread distances follow a map change.
- Whether the AI sends ships through a multi-tile canal (C.2); the naval AI is `r12-eng-earthai`'s.
- That the r8-r14 patch scripts change nothing else in the functions named here: checked only by grepping the scripts
  for the function names (A, header), not by applying them to a copy.
- That the volcano events ever pick a water plot (the trigger XML has no plot-type filter; `doVolcanoPlot` handles
  water) - irrelevant to the design, relevant to "this already happens in the player's game".

