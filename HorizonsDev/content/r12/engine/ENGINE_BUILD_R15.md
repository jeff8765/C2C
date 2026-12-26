# Engine `rebuilt15` - build paper (round 12 "Worldwright", engine engineer `r12-eng`)

Written as the work goes. Paths: `HZ` = `<mod>\HorizonsDev`, `R12E` = `HZ\content\r12\engine`,
`T15` = `C:\Users\jeffr\HorizonsStore\engine\c2cbuild15` (my working tree), `T14` = `...\c2cbuild14` (read only).
Every line number below is of `T14` (= `T15` before my scripts); the research papers' numbers are of other trees
(AIPERF, EARTH: `HZ\engine\c2c\Sources` = rounds 1-7 only; EARTHAI: the old scratchpad `c2cbuild8core`) and were not
used.

## 0. The source tree (2026-12-01 17:33)

- `T14` copied to `T15` with robocopy (998 files, 1.33 GB; 228 GB free on C:). The partial `.git` folder of the copy
  (no HEAD) is not a repository; ignore it.
- `T14\Build\FinalRelease\CvGameCoreDLL.dll` sha1 = `dcd90ab698c50ce86c18455b317208a7db37e548` = the installed
  `rebuilt14` (DECISIONS_R12 1: `dcd90ab698c5`). 63 objects (unity build, FASTBuild database `CvGameCoreDLL.fdb`).
- Every earlier patch script was run with `--check` against a scratch COPY of `T14\Sources` (so that a script without a
  real check mode could not touch the tree):

| script | result |
|---|---|
| `apply_perf_patches.py` (r1) | 10 applied; 3 "NOT APPLICABLE" = anchors superseded by round 2 (the same three items are "applied" in `apply_perf_patches2.py`) |
| `apply_perf_patches2/3/4.py`, `apply_patches5/6/7/7g.py`, `9save`, `10pack`, `11march`, `13culture`, `14traits` | all items "applied already" |
| `apply_patches7m.py` | applicable (never built - correct) |
| `apply_patches12stranded.py` | **applicable** (rebuilt12 never part of the line - correct) |
| r10 `apply_patches8ai`, `8core2`, `8det`, `8gfx` | all applied (32 / 110 / 9 / 45) |
| r10 `apply_patches8core1.py` | 29 applied, 3 anchors not found (3a, 4a, 4e), 2 "applicable" (4f, 4h): the spots core2 / gfx rewrote afterwards; consistent with the rc3 recipe |
| r10 `8ctl1`, `8probe`, `8trace` | not applied (control / probe / trace builds, never in the line - correct) |

- Marker strings in `T15\Sources`: "Horizons trait reset calls" 8 hits, "Horizons march memory" 8, `changeImprovementInLayer`
  16, `isBuildAdditive` 13, "Horizons stranded memory" 0. **Conclusion: `T15` started as exactly the `rebuilt14` source.**

## 1. The scripts

All in `R12E`; shared machinery `r15patch.py` (anchored edits: an anchor is a run of source lines compared with white
space collapsed, it must occur exactly once - inside a named function where given - or NOTHING is written; every
inserted block carries the item marker `Horizons r15 <id>`; an item already in the tree reports "applied already";
an item found in some of its files but not all is refused as an unknown state).

| script | items | needs |
|---|---|---|
| `apply_patches15perf.py` | P1-P8, PY | rebuilt14 source |
| `apply_patches15earth.py` | E1-E8 | rebuilt14 source (perf or not); inside the script E3/E5 need E1, E4 needs E1+E3, E7 needs E1+E6, E8 needs E1+E4+E5 (refused otherwise) |
| `apply_patches15earthai.py` | A1-A6 (A4 = rc3, A5 = rc4, A6 = rc5) | earth E1, E4, E5 in the tree (`--check` names what is missing) |

    python <script> --src=<copy>\Sources [--check] [--only=P1,P3 | --skip=P7] [--list]

`build15.sh <tag>` builds `T15` (FinalRelease, FBuild -j6, log `T15\build<tag>_FinalRelease.log`, last line `exit=<n>`).
Order for the release candidate: perf, earth, earthai. Proof of the tree: fresh copy of `T14\Sources` + the three scripts
= `T15\Sources` byte for byte (section 6).

## 2. Items, what they change, deviations from the papers

### Perf (AIPERF items 1-8 + the History bindings; P0 and P9 from decision 12)

**P0 best route "computed: none"** (decision 12; BENCH_PROBES 1(c) finding 1, ~27 % of the turn) - `CvPlayer.h/.cpp`
`getBestRoute` (T14 7773-7796), `reset` (1003), `CvTeam::setHasTech` (5208), `cvInternalGlobals::updateReplacements`,
`CvGame::onFinalInitialized` (541). The path heuristic (CvGameCoreUtils.cpp 2444) calls the PLAIN form
`getBestRoute()` (no plot, bConnect, no builder) on every A* node; for a team with no route build the cache
`m_eBestRoute` never held (NO_ROUTE = "not computed") and `getBestRouteInternal` (a loop over all build infos) ran twice
per call. For the plain form the answer depends only on the team's technologies and the build infos (`isRouteValid` with
no plot: tech prerequisite / obsolete tech), so a "none" answer is remembered per player together with an epoch (moved
by every `setHasTech` of any team, by info replacements, by a player reset and after every load / new game) and the
player's team. The original steps stay in order (a route cached by a plot-bound call is still tried first); `m_eBestRoute`
and `m_eBestRouteBuild` take the same values as before. Exact. Neighbouring caches checked: `m_canHaveBuilder` (a map
with real "computed" entries), the plot-bound `getBestRoute(pPlot)` calls and `CvPlot::getBestRouteForYields` (answers
depend on the plot): none has this flaw.

**P9 research choice** (decision 12: "an exact fix of the research choice, if small and safe") - `CvPlayerAI.h/.cpp`
`AI_techBuildingValue` (5484): per technology a sorted list of the buildings it requires (`isTechRequiredForBuilding`:
PrereqAndTech, PrereqAndTechs, the special building's tech) or carries a tech-keyed tag for (TechCommerceChanges,
TechYieldChanges, TechCommerceModifiers, TechYieldModifiers, TechSpecialistChanges); the 7,829-building walk runs over
that list only. Every other building added nothing in the old loop (its `iTempValue` stays 0; the culture-building
counter it bumped is never read). Same value, same `bEnablesWonder`; only the player's can-construct memo is filled less.
Lists lazy, dropped after load / replacements. What it does NOT cut, and the sized notes:
- `AI_baseBonusVal` (0.64 s, mostly right after a technology): each recompute walks all 2,456 units and 7,829 buildings
  for one resource, most of them adding nothing. An exact cut = per resource the lists of units / buildings that read it
  (OR / AND prerequisite bonuses, bonus production modifiers, the ~15 bonus-keyed building tags of the 230-line building
  part, 9083-9309) - about 120 lines plus a careful audit of that building part's side paths (`canConstruct`,
  `findPathLength` memos, the "just non-trade buildings" second pass). Not built in rebuilt15: too large to call "small
  and safe" today; a candidate for rebuilt16 with its own digest test. AIPERF Fix 3 stays out (it keeps the reset on a
  new technology, where the cost is).
- `AI_safety` (item 10): with P0 most of its cost (the heuristic's route lookup, 64 % of the predator phase) is gone;
  the remaining fix changes which random numbers are drawn (spirit parity, not exact) - left out ("only if clean").
  Measure the predator phase on perf2 first.
- The property solver (0.83 s): P3 removes the context construction (17.8 % of the new-turn phase in the profile); the
  remaining `gatherAndSolve` walk is map-sized and exact-only changes are not in sight.

**P1 dependents lists** - `CvBuildingInfo.h/.cpp` (static `hzGetDependents(eBuilding)`, `hzInvalidateDependents()`),
`CvGlobals.cpp` (invalidated after `doPostLoadCaching` and in `updateReplacements`), `CvCityAI.cpp`
`AI_scoreBuildingsFromListThreshold` (the "EnablesOthers" loop, T14 4165) and `CalculateAllBuildingValues` "PreLoop"
(12471). The loops walked all 7,829 buildings for each enabling building; now the ascending list of the buildings Y with
X in Y's PrereqInCityBuildings or PrereqOrBuildings, or Y's ConstructCondition `getInvolvesGOM({X} + X's free bonuses)`.
Exactness: `evaluateChange` answers BECOMES_TRUE only through a `BoolExprHas` leaf matching an override (BoolExpr.cpp
446-462); every other node type turns REMAINS inputs into REMAINS outputs (Constant 397, Is 572, Comp 1043, Not 639,
And 693, Or 765, BEqual 836, If 908, IntegrateOr 1003 - all ten subclasses of `BoolExpr.h` read), and `getInvolvesGOM` is
true for any expression holding such a leaf. Same Ys, same ascending order, same sums. Deviation: the list is built
lazily (first AI valuation after a load) and dropped when info replacements are re-resolved
(`cvInternalGlobals::updateReplacements`, called at game start / load / Ctrl+Shift+R), because a replaced building info
can carry other prerequisites - the paper put it into `doPostLoadCaching`, which would have missed replacements.

**P2 doDelayedDeath** - `CvSelectionGroup.cpp` `doDelayedDeath` (432): a non-empty group with no unit for deletion
returns false before `units_safe()` copies the unit list. Exact.

**P3 property solver** - `CvPropertySolver.h/.cpp`. Contexts whose target list holds only the source (every plot's
"plot -> city on the same plot" propagator of the four properties on the ~40,000 plots without a city) are not built:
their predict and correct outputs are 0 for Spread, Gather and Diffuse (CvPropertyPropagator.cpp 245-285, 342-388,
456-535) and a 0 change touches nothing (`CvProperties::changeValueByProperty` returns at once, 202-208).
**Deviation (a trap the paper did not see):** `PropertyPropagatorContext::doCorrect` (T14 143-159) PUSHES its targets'
predictions onto the solver's `cache1` without clearing it, and `getCorrect` reads `aiPredictedAmount[0..N-1]` - the
FRONT of a vector holding the predict pass's leftover and every earlier context's pushes (a C2C bug: after the first few
contexts every context reads the same stale values). Simply dropping contexts would shift that front and change crime /
pollution / disease numbers. The new correct pass rebuilds the identical front: the predict leftover (`[0]` when the
original last context was a dropped one, else the last kept context's predictions, which is what `cache1` holds), then in
the original order every context's pushes - a dropped context's push is its source's predicted value (its solver entry,
else its current value: the entry its own zero change would have made) - kept up to the longest read (the largest target
count). Exact, bug included on purpose (fixing it would change the property numbers of every game; a candidate for a
later, announced change). Size grew from ~30 to ~110 lines because of this.

**P4 AI_outcomeMission** - `CvUnitAI.cpp` (14657): `if (aMissions.empty()) return false;` before the MAX_INT
reachable-plot flood. Same answer. **Not bit-exact in one corner:** the flood also filled the 2-entry reachable-set cache
(`CvReachablePlotSet.cpp` 186-247, cleared per unit update, 231 of CvUnitAI.cpp); a later search of the same unit update
with the same flags then got a proxy of the big set, whose `stdext::hash_map` has another bucket count, so equal-valued
plots may be met in another order. Spirit parity (accepted rule, memory "spirit, not exact parity").

**P5 cheap-first scans** - `CvCity.cpp` `isActiveBuilding` (14286: array lookup before the disabled-list scan),
`recalculatePopulationgrowthratepercentage` (20221) and `doPromotion` (20250) over the city's ledger (std::map by type,
kept in step with `m_bHasBuildings` by `alterBuildingLedger` and the reader, 17494 / 24322-24342: same buildings, same
ascending order, so the float sum of logs is bit-identical; doPromotion walks a copy of the keys);
`CvPlayer.cpp` `recalculatePopulationgrowthratepercentage` (26836) over a static descending list of the buildings with a
global growth rate (`CvBuildingInfo::hzGetGlobalGrowthBuildings`, invalidated like P1). Exact.

**P6 spawn buckets** - `CvGame.cpp` `enumSpawnPlots` (5905) / `doSpawns` (6080): `struct HzSpawnBuckets` built once per
`doSpawns` call at the first rule with lists (plot indices by terrain, feature, bonus, peak); such a rule runs the
unchanged per-plot tests over the sorted union of its buckets. A list entry outside the info range (e.g. NO_BONUS, which
would match every plot without a bonus) falls back to the full walk. Exact (same plots, same order, same shuffle).

**P7 production boost** - `CvCityAI.cpp` `AI_getBuildingProductionValue` (15111-15117): `iBoost = min(100, ...)` in 64
bits, product in 64 bits. AI change on purpose.

**P8 election index** - `CvTeamAI.cpp` `AI_chooseElection` (936-938): `getVoteOutcome(eVote)` of the option's vote
type; the inner local renamed `ePlayerVote`. AI change on purpose.

**PY bindings** - `CyPlayer.getEventOccuredTurn(iEvent)`, `CyPlayer.isTriggerFired(iTrigger)`,
`CyCity.getBuildingLedger()` (section 4). Not done from UI_MAP F6: `CyGame.getReplayMessagesFrom` (needs a wide-string
conversion per message; the existing per-message calls work).

(Superseded by decision 12 and P9 above - kept for the record:) Items 9-10 were first left out. Run
`r12_tA` of BENCH_PROBES_R12 shows `CvPlayerAI::AI_baseBonusVal` at 20.4 % self time in the AI-civ phase of one turn
and the predator phase at 4.6 s mean: both look relevant - the coordinator's ruling is needed before I write them.
Note for that ruling: the `AI_baseBonusVal` time of r12_tA sits under `CvPlayer::doResearch -> doMultipleResearch` (a
technology was completed, then the next one chosen); a technology gain empties all resource values
(`CvTeam.cpp` 5292 -> `AI_updateBonusValue()`), and AIPERF Fix 3 KEEPS that reset - so Fix 3 as written would not remove
the cost seen there. A cheaper `AI_baseBonusVal` itself (or a per-turn cap on recomputes) would be the item to write.

### Earth (EARTH E1-E8, decision 8)

**Changes from decisions 11.2 and 12 (after the map probes):** `hzRefreshWaterAround` updates the fresh-water health of
every city on the plots within 1 (a dug river touches them; probe P1 saw it stale even over a reload) and flushes the
can-construct cache AND the build list (`setBuildingListInvalid`) of every city within 3 plots (probes P2 / P3 saw them
stale until the city's next turn); it runs after every reshape and on both plots of a dug edge. `hzReshape` to water
without a given terrain gives a fresh lake unless a cardinal neighbour is salt water (setPlotType alone makes salt coast,
probe P3; the reservoir build's own TerrainChange is set after the plot type, as before). The caps
`HZ_CHANNEL_EDGES_PER_CITY` (E5, canBuild) and `HZ_RESERVOIR_MAX_LAKE` (E4, hzCanReshape) are global defines (section
4). A finished channel / reclaim / reservoir build fires the new Python event `mapWorkCompleted` (section 4; plumbing in
E1: `CvEventReporter::hzMapWork`, `CvDllPythonEvents::reportHzMapWork`).

**E1 safe reshape** - `CvPlot.h/.cpp`: `erase(bool bKillUnits = true)`; `setPlotType` keeps the units while the static
counter `s_iHzKeepUnits` is above 0 (set only by `hzReshape`; a 4th parameter broke the `boost::bind(CvPlot::setPlotType,
...)` of CvGame.cpp 1510 - the first rc1 compile failed on it; old callers unchanged); new `hzWouldRecalculateAreas(ePlotType)` (the decision block of setPlotType 6895-6963 as a const
test), `hzReshape(ePlotType, eTerrain)` (refuses a city plot, a whole-map area rebuild, and a terrain of the wrong kind;
keeps the units, then `hzMoveUnitsOff` = `verifyUnitValidPlot` but with `jumpToNearestValidPlot(false)` and a DELAYED kill
when no plot is found, so a unit is never deleted under a running call), `hzRefreshWaterAround()` (rect 1: irrigation,
plot groups, cities' fresh-water health and can-construct cache) and `hzRefreshAfterMapChange` (land <-> hills: an
improvement / complementary layer that can no longer stand is removed; resources are not re-validated - E4 refuses
plots with a resource). A new water plot without a given terrain beside fresh water gets the fresh terrain of distance 1.

**E2 area repair** - `CvMap.h/.cpp` `recalculateAreas` (1166) calls `hzRepairAreasAfterRecalculation()` (only when the
game is final-initialised): home areas from the capitals, and the buildings' Area / OtherArea maintenance modifiers
(same players and conditions as `CvCity::processBuilding` 5162-5168 -> `CvPlayer::processBuilding` 7567-7578; the other
area modifiers move with the city plot in `processArea` 12301-12336). Not repairable: Python's `CyArea.changeCleanPowerCount`
totals (one random event, `CvRandomEventInterface.py` 5638). Unguarded on purpose (decision 8: also repairs volcano /
WorldBuilder rebuilds).

**E3 lake fidelity** - `setClimateAppropriateWaterTerrain` (2204): while a reshape runs (`s_iHzFreshWaterFidelity`), a plot
whose terrain is fresh water gets the fresh-water terrain of the infos for its new distance (largest `iDistanceToLand`
not above it: LAKE_SHORE 1, LAKE 2) instead of salt coast / sea / ocean. Deviation: guarded to reshapes only, so the
live Python / event paths behave exactly as today (the quality bar: no new tag, no change).

**E4 PlotTypeChange** - `CvInfos.h/.cpp` (`CvBuildInfo::getPlotTypeChange()`, read by hand, copied on merge, in the
checksum only when set), `CvPlot::canBuild` (a new `bValid` branch -> `hzCanReshape`), `changeBuildProgress` (no
placeholder improvement; the change itself), `CvUnit::build` (depth counter around `changeBuildProgress`; the pending
change applied right before the Python event `unitBuildImprovement`, so Python already sees the new plot).
`hzCanReshape(ePlotType, eTerrain, eTeam)` rules: target LAND / HILLS / OCEAN (never peaks); never a city plot, a
resource plot, a plot outside the builder team's territory, a plot with foreign units, a whole-map area rebuild.
Water -> land: shallow water (terrain distance 1) beside land, a land terrain or none, another water plot adjacent (the
sea workers' way out). Land -> water: flat land only, the TerrainChange must be a FRESH water terrain (decision 8), it may
join only fresh water (a salt cardinal neighbour refuses), it must keep a land plot adjacent, and (decision 18.1, rc2; rc1
was stricter) it is refused only if a CARDINAL neighbour that needs a river side - a city plot, or an improvement in any
layer with `bRequiresRiverSide` - has a river on its side towards the flooded plot and NO other river side left (every
side of the flooded plot stops counting: erase / setPlotType drop the flags, `updateRiverCrossing` ignores an edge with
water on one side). A reservoir beside a city that keeps another river edge, or beside a city with no river on that side,
is legal. River side is cardinal, so diagonal neighbours are not tested (a diagonal city may lose a corner touch of the
river, i.e. `isRiver()`, but keeps its river sides). Land <-> hills: a land terrain or none.
**Deviation:** the deferred flip (EARTHAI B2) is in E4, not in the earthai script: without it the earth script alone would
delete a sea worker inside its own `CvUnit::build` (EARTH B.4 4; EARTHAI 2.4). A build carries at most one of
PlotTypeChange / iRiverChannel (the PlotTypeChange branch returns before the channel is dug).

**E5 iRiverChannel** - `CvBuildInfo::getRiverChannel()` (int, 1 = dig; read by hand), `canBuild` branch (own territory
and `hzFindChannelEdge` finds an edge), completion `hzDigRiverChannel()`. Edge rule (no random number): the worker's
plot is land, not a peak, not a city, none of its four sides a river yet; a side whose other plot is land and one of whose
end corners touches a river edge or a fresh-water plot; best = the other plot is a city of the plot's owner (+8), the
side extends a river (+4), the other plot is not on a river yet (+2); ties N, E, S, W. Flow: into the fresh water; away
from a corner a river flows into (continues downstream); into a river's source corner; two waters joined: into the lake.
River id: a neighbour's, else a new one (only the map generator reads it). Refresh: `hzRefreshWaterAround` on both plots
of the edge. Deviation from EARTH A.5: the side must touch FRESH water or a river (not any water) - "extends existing
fresh water" (guide).

**E6 canals** (tag `bCanMoveSeaUnits`, no live improvement uses it): `canHaveImprovement` (3073) also beside a canal tile
(cardinal); `CvUnit::canEnterPlot` (5841) a ship passes a canal tile only if `hzIsCanalOpenTo(team)` (unowned / own team /
open borders / vassal-master) - else the old friendly-city rule; `changeImprovementInLayer` (7672) ships leave a removed
canal (`verifyUnitValidPlot`, as forts) and the plot group is updated when a canal comes or goes; `isNetworkTerrain`
(5590) a canal tile carries the owner's trade. Not done: cardinal-only moves along a canal (EARTH C.4 item 3, optional:
the path finder's diagonal rule would need its own change; a canal may be entered diagonally).

**E7 canal / choke values** - `hzRefreshCanalValues(2)` after a reshape and after a canal change (paper: 3; the plots
whose neighbourhood changes are within 1, 2 is a margin, each refresh can run path searches).

**E8 Python** - section 4.

### Earth AI (EARTHAI B1-B3)

**A1 valuation hook** - `CvInfos.h` (`hzIsMapWork`, `hzIsNewMapWork`), `CvCityAI.h/.cpp`: in
`AI_findBestImprovementForPlot` (10169) the improvement loop skips a map-work build (and any canal improvement) and the new
`hzConsiderMapWorks` lets every legal map work (`canHaveBuilder` + `CvPlayer::canBuild`) compete before the "same
improvement" reset (which would drop a map-work winner, both improvements being NO_IMPROVEMENT). `hzMapWorkValue` =
V(after) - V(now) + effects on this city's other plots and the city: polder = target land terrain + the best land
improvement the team can build there; reservoir = the lake terrain, irrigation for this city's improved neighbours without
fresh water, city term (2-food equivalent) for fresh water and for a first coast; channel = river yields / feature river
yields / river-side improvement yields on the plots touching the edge's corners, irrigation around the edge, city term for
a first river and for fresh water; live terrain / feature works = target yields. Filters: value > max(1, V(now) / 4),
then divided by `1 + buildTime / 500`, must be strictly better than the improvement winner. Vetoes: landmark features
(`_PLATY_`), resources (plot and terrain works), the AI never levels / raises hills, never within 2 plots of a foreign
border (plot works), never the last water beside its city, never a reservoir on worked improved land or over river works,
never a terrain the plot's improvement is not valid on, never a `bNoImprovement` feature over an improvement; the
potential rule (target base-yield sum strictly higher) for terrain and feature works. **"Human" = `isHumanPlayer(true)` (decision 18.6,
rc2): a seat under AI autoplay counts as human, and while autoplay runs (no human at the seat, `isHuman()` false) NO map
work is planned on its land at all - the AI never digs, floods or reclaims on the player's land. For a human owner
(automated workers) only PlotTypeChange / iRiverChannel builds take the new path; the live terraform and planting builds keep
today's valuation for the human** (deviation: the paper put all map works through the hook for everyone; this keeps the
player's automation unchanged for live content). Also: canals never chosen by the city AI nor by `AI_fortTerritory`
(CvUnitAI 21243); `BuildsAnyImprovement` keeps a half-done map work; `AI_betterPlotBuild` returns a map work unchanged and
never offers one as a feature remover (21999); `AI_updateWorkersNeededHere` ignores map-work best builds (11413).

**A2 sea workers** - `AI_improveLocalPlot(iRange, pIgnoreCity, bool bHzWorkingCity = false)`: the sea call
(`AI_workerSeaMove`, 6793) reads `getWorkingCity()` (the old `getPlotCity()` never matched a work plot). Land calls
unchanged (deviation from EARTHAI B2 (i): only the sea call, as the paper itself recommended).

**A3 safe automation** - `CvSelectionGroup::groupBuild` (3891): under "leave old improvements" an AI-controlled group never
runs a PlotTypeChange build on a plot with an improvement (non-ruins) or a complementary layer.

## 3. XML schema lines (content side - NOT written into Assets)

`Assets\XML\Schema\C2C_CIV4UnitSchema.xml` (the loader validates; a module file with the tags fails without these):

    <ElementType name="PlotTypeChange" content="textOnly"/>                    (beside line 125, FeatureChange)
    <ElementType name="iRiverChannel" content="textOnly" dt:type="int"/>
    ...
    <ElementType name="BuildInfo" content="eltOnly">
        ...
        <element type="TerrainChange" minOccurs="0"/>
        <element type="FeatureChange" minOccurs="0"/>
        <element type="PlotTypeChange" minOccurs="0"/>                         (new, right after FeatureChange)
        <element type="iRiverChannel" minOccurs="0"/>                          (new)
        <element type="PlaceBonusTypes" minOccurs="0"/>
        ...

Values: `PlotTypeChange` = `PLOT_LAND` | `PLOT_HILLS` | `PLOT_OCEAN` (anything else: a load assert, read as none).
`iRiverChannel` = 1. Content rules the engine relies on: the terrain of a polder / land fill comes from the build's
`TerrainChange` (marsh / plains, decision 8; none = the define LAND_TERRAIN, grassland); a reservoir's `TerrainChange`
MUST be a fresh-water terrain (TERRAIN_LAKE_SHORE) or the build is never legal; a placeholder improvement (optional) is
never placed and decides only the extra legality (`canHaveImprovement`: terrain lists, water / land, borders) - for a
sea-worker build it must be a water improvement; a canal is an ordinary improvement with `bCanMoveSeaUnits`.

## 4. Python-visible API (exact signatures)

| call | returns | notes |
|---|---|---|
| `CyPlayer.getEventOccuredTurn(int iEvent)` | int | turn of the player's latest occurrence of the event INCLUDING expired entries; -1 if none / index out of range (P-PY) |
| `CyPlayer.isTriggerFired(int iTrigger)` | bool | `CvPlayer::isTriggerFired`; False out of range (P-PY) |
| `CyCity.getBuildingLedger()` | list of `(iBuilding, iBuiltBy, iYearBuilt)` | every building the city has, ascending by type; the year is the game year (as `getBuildingOriginalTime`) (P-PY) |
| `CyPlot.reshape(int iPlotType, int iTerrain)` | bool | safe plot-type / terrain change (-1 = keep): units moved, never a city plot, never a whole-map area rebuild, fresh water kept fresh, irrigation / trade / city fresh water / canal values refreshed. NO legality rules of builds (use `canReshape`) (E8) |
| `CyPlot.canReshape(int iPlotType, int iTerrain, int iTeam)` | bool | the PlotTypeChange build rules for that team (E8) |
| `CyPlot.wouldRecalculateAreas(int iPlotType)` | bool | would `setPlotType` rebuild the whole map's areas (E8) |
| `CyPlot.findRiverChannelEdge()` | `(iSide, iFlow)` | CardinalDirectionTypes (0 N, 1 E, 2 S, 3 W) of the edge a channel dug from this plot takes, `(-1, -1)` if none (E8) |
| `CyPlot.digRiverChannel()` | bool | dig that edge now (no legality beyond the edge rule: no territory test) (E8) |
| `CyPlot.updateIrrigated()`, `CyPlot.updatePlotGroup()` | None | the engine refreshes the river setters leave stale (E8; for the Act I one-time repair after load) |
| `CyCity.updateFreshWaterHealth()` | None | (E8) |

Old calls unchanged: `CyPlot.setPlotType(p, bRecalc, bGraphics)` still kills units on a water <-> land change (use
`reshape`). Python must never call `reshape` from inside a unit's own build event on that plot expecting the old plot
(the build's change is already applied when `unitBuildImprovement` fires).

**Python event of a finished map work (rc1 / rc2; for the KP author; confirmed for decision 18.7).** Which events fire when a build finishes:
- every build, finished or not, every worker turn: `unitBuildImprovement` (args `pUnit, iBuild, bFinished`) - the core
  handler is commented out (`CvEventManager.py` 97); a BUG handler would run on EVERY worker turn, so do not use it for
  counting.
- `improvementBuilt` - only when an improvement is PLACED; map works never place one (their placeholder, if any, is never
  placed). So nothing told Python about a finished channel / reclaim / reservoir before rc1.
- NEW `mapWorkCompleted`, args `(iBuild, iPlayer, iX, iY)`: fires once when a build with `iRiverChannel` or
  `PlotTypeChange` has finished AND the map has changed (the edge is dug; the plot is reclaimed / flooded, its terrain set, its units already moved off - the worker may stand
  on another plot when the event fires).
  `iX, iY` = the plot the worker stood on; `iPlayer` = that plot's owner after the change (a map work is only legal in
  the builder team's own territory, so this is the builder or a team mate); for a channel use
  `CyPlot.findRiverChannelEdge()` BEFORE the dig if the side matters (after the dig the plot has a river side and the call
  answers (-1, -1)). Order inside `CvUnit::build`: map change -> `mapWorkCompleted` -> `unitBuildImprovement(bFinished
  = True)`. Not fired for `CyPlot.reshape` / `digRiverChannel` called from Python, nor for the live TerrainChange /
  FeatureChange builds. Register it like any BUG event, e.g. `CvEventInterface.eventManager.addEventHandler("mapWorkCompleted",
  onMapWork)` (as `Contrib\AutoSave.py` 14 does); the handler gets ONE argument, the list `[iBuild, iPlayer, iX, iY]`
  (`BugEventManager._handleDefaultEvent` calls `eventHandler(argsList)`). With no handler the event is dropped silently.

**Global defines (decision 11.2; names confirmed as below, read with exactly these strings in `CvPlot::hzChannelCapReached` and `CvPlot::hzCanReshape`; read at every legality test, so a changed define works without a build):**

| define | type | meaning |
|---|---|---|
| `HZ_CHANNEL_EDGES_PER_CITY` | int | Dig Channel (any build with `iRiverChannel`) is refused when the 5 x 5 square centred on the builder's nearest own city ON THE SAME LAND AREA already holds this many river edges or more (natural or dug; each edge counted once, as the north / west flag of one plot of the square). Missing or negative = no cap; 0 = no channel near any own city. No own city on that land = no cap. Designer's value 12. |
| `HZ_RESERVOIR_MAX_LAKE` | int | a `PlotTypeChange PLOT_OCEAN` build (reservoir) is refused when the water area it makes or joins would then have more plots than this (1 + the tiles of the fresh-water area it touches cardinally). Missing or negative = no cap; designer's value 3 (a lone reservoir = 1, beside a 2-plot lake = 3). `CyPlot.reshape` / `canReshape` from Python: `canReshape` applies the cap, `reshape` does not. |
| `HZ_MAPWORK_AI_LOG` | int | rc3 (A4): > 0 writes one line per considered map work of the city AI to `Logs\HzMapWorkAI.log` (section 6d); rc4 (A5) adds one `... SLOT unit ID` line per worker the works slot sends (section 6e). Missing or 0 = off. A debug switch for the bench, not for play. |

Read with `GC.getDefineINT(name, -1)`; the defines go into any `*GlobalDefines*.xml` the loader reads (author `r12-ka`).

## 5. Test list for the bench owner (cheapest first; PASS in brackets)

Perf build `rebuilt15-perf`:
1. Load the newest save copy, 5 turns of autoplay (run A recipe), `PythonErr.log` empty, no assert box. [loads, turns end,
   same number of cities / units order of magnitude]
2. Turn time A/B against rebuilt14 back to back on the same save and PC load (run A recipe, 12 turns each), phases split
   as in BENCH_PROBES 1(a). [AI-civ phase and "barbarians + new turn" phase not slower; expected lower; predators phase
   unchanged unless P4 helps]
3. P3 exactness: a 1-turn digest of crime / water pollution / air pollution / disease of every city and of ~1,000 sampled
   plots, rebuilt14 vs rebuilt15-perf, same save, same turn (no autoplay needed; read after `CvGame::doTurn` - e.g. at
   BeginPlayerTurn of player 0 of the next turn). [identical]
4. P1 / P5 / P6 exactness: from the same save, digest per city of `canConstruct` over all buildings and the chosen
   production after one turn; NPC units spawned per player per turn over 5 turns. [identical as SETS over two runs per
   build - memory c2c-address-order-parity: the game itself is not bit-replayable]
5. History calls (Python console or a scenario line): `gc.getPlayer(0).getEventOccuredTurn(e)` for a story event the
   player had long ago (>= 0), `isTriggerFired`, `gc.getPlayer(0).getCity(id).getBuildingLedger()[:5]`. [values, no error]
6. P7 / P8 (behaviour): FIRMAMENT stage-5 diag scenario (`bench\scenarios\firmament_aidiag.py`) - top building values of
   habitats now within ~3x of the direct value; Concord long run - no re-vote of a passed article. [as stated]

Perf build `rebuilt15-perf2` (perf + P0 + P9) - the turn-time build:
6a. Run C's recipe (autoplay, profile windows) on perf2: the predator phase (6.7 s mean in run C) should lose most of
    `getBestRouteInternal` (64 % of that phase); `CvPlayer::getBestRoute` self time near 0. [predators much faster; no
    other phase slower]
6b. P0 exactness: from the same save, the moves of the animal players over 3 turns (unit positions per turn) as SETS,
    perf vs perf2, two runs each. [same sets]
6c. P9: AI civ research choices after a completed technology over ~20 turns, perf vs perf2. [same technologies chosen]

Release candidate `rebuilt15-rc1` (perf + earth + earthai), needs the schema lines and test XML on a test stage:
7. Untagged XML: the asset checksum in the game's log equals rebuilt14's on the live Assets; the newest save loads; 3
   turns. [same checksum; loads; turns end]
8. Polder by a work boat on a coast plot beside own land (test build `PlotTypeChange PLOT_LAND`, `TerrainChange
   TERRAIN_MARSH`, a water placeholder): the plot is marsh, the boat ends on the nearest water plot, other units on the plot
   moved, a TERRAIN_LAKE neighbour stays fresh (LAKE_SHORE), no assert, save / reload same. [as stated]
9. Reservoir by a land worker beside a river (PLOT_OCEAN + TERRAIN_LAKE_SHORE), rc2 rule: refused when the cardinal
   neighbour is a city / watermill whose ONLY river side is the edge to the plot; legal beside a city that keeps another
   river edge or has no river on that side (the city then becomes coastal / fresh at once); the plot is a fresh lake,
   neighbours fresh water, a farm beside it irrigated at once. Under AI autoplay of the player's seat: no map work at all
   on the player's land (decision 18.6).
9a. (rc2, decision 18.1) `CyPlot.canReshape(PLOT_OCEAN, TERRAIN_LAKE_SHORE, team)` on a river plot cardinally beside an
    own city whose plot has ANOTHER river edge (or no river on the side towards the plot): True, and the reservoir build
    completes - the city becomes coastal / fresh-water at once. [LEGAL]
9b. (rc2, decision 18.1) the same beside a city (or watermill) whose ONLY river side is the edge to that plot: False; the
    build button is not offered. [REFUSED]
9c. (rc2, decision 18.6) a copy of the player's save with the new works' technologies, the player's seat under AI autoplay
    (TIMING_R11's P recipe) for 10+ turns: no channel, reservoir or reclaimed plot appears on the player's land (terrain /
    river diff of the player's plots per turn; no `mapWorkCompleted` with the player's id), while AI civs with the techs
    may dig on their own land. [nothing on the player's land]
10. Channel (iRiverChannel 1) beside an own city whose plot has no river, one plot from a river end: the edge along the
    city plot is dug, the city is a river city at once (bRiver buildings in the build list next turn at the latest), health
    line shows fresh water. Picture: the river draws without reload (exe behaviour, P1 probe).
11. A whole-map area rebuild from Python (`CyMap().recalculateAreas()` on a COPY): total maintenance of every player the
    same before and after (E2). [same sums]
12. Canal: two canal tiles inland from a coast (test improvement with bCanMoveSeaUnits), own ship passes, a ship of a
    civ without open borders is refused, the second tile is only legal beside the first.
13. AI: one AI civ with the channel / polder techs, 40 turns autoplay on a small map, terrain / river diff per turn
    (EARTHAI probe P1). [map works only where the potential rises, no plot changed back, channels next to farms, no
    canal by the AI, PythonErr empty]
13a. Caps and event: with `HZ_CHANNEL_EDGES_PER_CITY` 1 a channel near a river city is refused; a reservoir beside a
    3-plot lake is refused with `HZ_RESERVOIR_MAX_LAKE` 3; each finished channel / polder / reservoir build logs one
    `mapWorkCompleted [iBuild, iPlayer, iX, iY]` from a test handler; a polder city's build list shows the lost coastal
    buildings at once (no turn needed).
14. Human automation: automated workers with the new builds switched OFF (Python default of Act I) do no map work; with
    one switched on, only positive-value works; under "leave old improvements" no PlotTypeChange on an improved plot.

## 6. Build record

**Build environment findings (read before building from `T14` again):**
- `T14\Build\deps` is a partial stub (34 files: no `rc.exe`, no STL headers, no `deps.v4.txt`) and `T14\Tools` has no
  `deps.exe`. `InstallDeps.bat` therefore DELETES the copy's deps ("Dependencies outdated, updating to v4!") and cannot
  unpack them; the build then fails at once ("Failed to spawn process for ...CvGameCoreDLL.res", as r10 D11). Fix used:
  `HZ\engine\c2c\Tools\deps.exe -y -o<T15>\Build` (12,717 files incl. `deps.v4.txt`). `T14` itself was not touched.
- The FASTBuild database in `T14\Build\FinalRelease` was made in the old scratchpad tree; in `T15` FBuild reports
  "Database has been moved ... clean build will occur" - the first build of a fresh copy is a full one.
- A build started from a Bash tool call with `nohup ... &` dies with the tool's shell; start it with the tool's
  background mode (or a detached process). The FBuild / link processes survive a dead wrapper shell.

**rebuilt15-perf** (`R12E\dll\rebuilt15-perf\`, RECIPE.txt, sha1.txt, scripts\): `T14` + `apply_patches15perf.py` (all
items). Proof: fresh copy of `T14\Sources` + the script = `T15\Sources`, 857 files, 0 differing. Flag
`PROFILE_DONE.flag` seen 18:11:00; build 18:13:06 - 19:03:51 (63 objects in ~5 min, link 46 min), `exit=0`; warnings the
same as rebuilt14's (C4244 CvPlayer.cpp 7228, LNK4089). DLL 10,416,128 bytes, sha1
`7ea0f67d758a72c6c0d7782c7985dc6569ec2fe0`; PDB sha1 `25f6c5449fed872aca9711bbe109a5e5e29a3090`. `engine\pecompare.py`
against rebuilt14: exports 1302 = 1302, imports equal, "compatible at the interface level". Not installed.

**rebuilt15-perf2** (`R12E\dll\rebuilt15-perf2\`): `T14` + the perf script with P0 and P9 (all items). Proof: fresh
`T14\Sources` + the script = `T15\Sources`, 857 files, 0 differing. Build 19:12 - 20:26 (link ~70 min on a busy PC),
`exit=0`, warnings as rebuilt14. DLL 10,416,128 bytes, sha1 `be2df6ba0abd0ac67a99811720823e54f4b6b403`; PDB sha1
`363154296ac30e3c19a9079fdcf338351bda5c37`. pecompare: compatible at the interface level. Not installed. This is the
build for turn-time measurements (no map-work code).

**rebuilt15-rc1** (`R12E\dll\rebuilt15-rc1\`): `T14` + perf + earth + earthai. The first try (20:27) failed: a
`boost::bind(CvPlot::setPlotType, _1, PLOT_HILLS, true, true)` in `CvGame.cpp` 1510 cannot bind a 4-parameter
`setPlotType`; the earth SCRIPT was changed (E1 keeps units through the static counter `s_iHzKeepUnits`, the signature
stays) and the tree was re-made from a fresh `T14\Sources` + the three scripts. **Final proof: fresh copy of
`T14\Sources` + `apply_patches15perf.py` + `apply_patches15earth.py` + `apply_patches15earthai.py` = `T15\Sources`, 857
files, 0 differing** (38 files changed against rebuilt14, +2,038 / -38 lines). Build 20:30 - 21:38, `exit=0`, warnings as
rebuilt14. DLL 10,440,704 bytes, sha1 `0c6dca52a0e05fdc03784735e73d98ecf3160121`; PDB sha1
`4c512734b06efaca9d9ab918631c684f17be106f`. pecompare vs rebuilt14: compatible at the interface level. Not installed.
Content using the new tags needs the schema lines of section 3 first. **Superseded by rc2** (rc1 has the stricter
reservoir rule and treats an autoplay seat as an AI).

**rebuilt15-rc2** (`R12E\dll\rebuilt15-rc2\`, RECIPE.txt, sha1.txt, scripts\ = the three scripts + `r15patch.py` +
`build15.sh` as built, byte-identical to `R12E`) - THE release candidate. Changes against rc1, both from DECISIONS_R12 18:
1. **18.1 exact reservoir rule** (earth E4, `CvPlot::hzCanReshape`; new helpers `hzNeedsRiverSide`, `hzRiverSidesExcept`
   replace `hzHasRiverOnSides`): a PLOT_OCEAN build is refused only if one of the four CARDINAL neighbours needs a river
   side (a city plot, or an improvement in any layer with `bRequiresRiverSide`), carries a river on its edge towards the
   flooded plot, and has no other river side (an edge with a river whose other plot is land and not the flooded plot).
   A neighbour with no river on that side, or with another river edge, does not refuse. Diagonal neighbours are not
   tested (river SIDE is cardinal). The placeholder's own `bRequiresRiverSide` (XML) still demands a river on the flooded
   plot itself.
2. **18.6 autoplay seat is human** (earthai A1): `hzMapWorkValue` (`bAI = !isHumanPlayer(true)`), the improvement loop
   of `AI_findBestImprovementForPlot` (`isHumanPlayer(true)` decides "only new map works by forecast") and
   `hzConsiderMapWorks` (`isHumanPlayer(true)`; and when that seat is under autoplay - `isHuman()` false - it returns at
   once: no map work is planned on that player's land, so its AI-driven workers dig, flood and reclaim nothing).
Nothing else changed. Build: a first start at 21:44 ran on a tree the scripts had NOT been applied to (PowerShell's
`$s` / `$S` are one variable; `--src` received a script name) and was stopped during the link
(`build15rc2_aborted_FinalRelease.log`, kept for the record); the tree was then re-made (fresh `T14\Sources` + the three
scripts) and built 21:49 - 22:35, `exit=0`, warnings as rebuilt14. **Proof (re-run after the build with the copies in
`scripts\`): fresh `T14\Sources` + the three scripts = `T15\Sources`, 857 files, 0 differing** (38 files changed against
rebuilt14, +2,077 / -38 lines). DLL 10,440,704 bytes, sha1 `df91ef0b6f4871854f3d405eecc80e4c3c8c9853`; PDB sha1
`38d27a6b6bffdd200f8ca423f47b1cc3a4f65f14`. pecompare vs rebuilt14: exports and imports equal, "compatible at the
interface level". Not installed. Bench order (BENCH_BRIEF_R12): perf2 for turn time, then rc2 on an Act I stage.

**rebuilt15-rc3** (`R12E\dll\rebuilt15-rc3\`, RECIPE.txt, sha1.txt, scripts\): rc2 + earthai item A4 only (section 6d).
Proof: fresh `T14\Sources` + the three scripts = `T15\Sources`, 857 files, 0 differing (38 files changed against
rebuilt14, +2,130 / -38 lines). Build 08:15 - 09:00 (incremental: only the unity object holding `CvCityAI.cpp` was
recompiled), `exit=0`, no compiler warning, LNK4089 as rebuilt14. DLL 10,440,704 bytes, sha1
`06eabc32a5417109b8e5555db18a166a1d338c5d`; PDB sha1 `87f59f8f4aef831959ba3bce7cacb683429b64fb`. pecompare vs
rebuilt14: compatible at the interface level. Not installed. Tests R1-R5 in section 6d.

**rebuilt15-rc4** (`R12E\dll\rebuilt15-rc4\`, RECIPE.txt, sha1.txt, scripts\, build15rc4_FinalRelease.log): rc3 + earthai
item A5 only (section 6e). Proof (also re-run after the build with the copies in `scripts\`): fresh `T14\Sources` + the
three scripts = `T15\Sources`, 857 files, 0 differing (38 files changed against rebuilt14, +2,337 / -40 lines; A5 +207 / -2
in `CvUnitAI.cpp`). Build 16:30 - 17:33 (incremental: only `Unity15.obj` recompiled, link 63 min), `exit=0`, no compiler
warning, LNK4089 as rebuilt14. DLL 10,444,800 bytes, sha1 `a88cfc815fd0880e542bcd41fbd02b16e8ff94c9`; PDB sha1
`b84cc073bf49e7e867f66486e460d2616a23aecf`. pecompare vs rebuilt14: compatible at the interface level (imports as rc3).
Not installed. Tests F1-F8 in section 6e. If it passes, it goes in under the new name `rebuilt16` (decision 23.4).

**rebuilt15-rc5** (`R12E\dll\rebuilt15-rc5\`, RECIPE.txt, sha1.txt, scripts\, build15rc5_FinalRelease.log): rc4 + earthai
item A6 only (section 6f). Proof (also re-run after the build with the copies in `scripts\`): fresh `T14\Sources` + the
three scripts = `T15\Sources`, 857 files, 0 differing (39 files changed against rebuilt14, +2,375 / -41 lines; A6
`CvUnitAI.cpp` +34 / -1, `CvWorkerService.cpp` +4). Build 19:44 - 20:30 (incremental: `Unity15.obj` and `Unity17.obj`,
45 min 46 s), `exit=0`, no compiler warning, LNK4089 as rebuilt14. DLL 10,444,800 bytes, sha1
`6e189f3f0a7f057b31167e02575c158d945f4553`; PDB sha1 `c67421a2d1d022f5033edc586d60d3ea39afd634`. pecompare vs rebuilt14 and
vs rc4: compatible at the interface level. Not installed. Tests C1-C2 in section 6f; installed as `rebuilt15b` if they
pass (decision 24.2).

## 6b. Stage C: Chicago's one can-construct difference (2026-12-02)

Bench (BENCH_R12 Stage C): after 12 autoplay turns from the same save, Chicago (36,76) of player 0 lists
`BUILDING_CHILD_LABOR_CREW` as constructible under perf2 and not under rebuilt14, in every run; 34 other cities equal.
The digest reads `CyCity.canConstruct(b, False, False, False)` = `CvCity::canConstruct` with default flags = the CACHED
path (`m_bCanConstruct`, CvCity.cpp 2523-2572), which in turn asks `CvPlayer::canConstruct` with default flags = the
player's cached "DefaultParam" entry (CvPlayer.cpp 6686-6705).

**The building** (`Assets\XML\Buildings\Regular_CIV4BuildingInfos.xml`): PrereqTech Cooperation + Tool Making + Shelter
Building; `PrereqOrCivics` CIVIC_COMMUNAL with `bRequiresActiveCivics`; `PrereqBonuses` (= PrereqOrBonuses) raw fish /
raw meat / eggs / mushrooms / kava / cocoa; `PrereqOrBuildings` Childcare Hut / Day Care Center / High-Tech Cultural
Enrichment; map category Earth; no ConstructCondition, no property / population gate, no obsolete tech, no replacement,
no limit. Its answer therefore depends on: the player's techs and civic (player part, 6714-6944), the city's bonuses
(`hasBonus`), the three prerequisite buildings (`isActiveBuilding`, skipped when the TEAM has them obsolete), and the
generic population-employment test (`getNumPopulationEmployed`).

**What each perf item can do to that answer (source read, both trees):**
- P1, P5 (a-d), P2, P3, P4, P6, P0, PY: no path. P1 calls `canConstructInternal` for exactly the same buildings in the same
  order (no cache write); P5a reorders two pure tests; P5b/c walk the same buildings; P0 / P2 / P3 / P4 / P6 never touch
  construction; the bench saw properties, spawns, animal moves and research identical.
- P9 (cache timing only): rebuilt14's research choice called `CvPlayer::canConstruct(b)` (default flags) for every
  building, so it FILLED the player's DefaultParam cache entries at research time; perf2 fills the entry for Child Labor
  Crew only at the city's first query. A different answer needs a player-part input that changes later in the same turn
  WITHOUT a cache clear. For this building the player part reads only techs (a new tech -> `changeTechScore` ->
  `clearCanConstructCache`, 11735), the civic (`setCivics` clears, 14569), team obsolescence (tech), and limits it does
  not have. So P9 cannot explain it for THIS building - unless a technology with tech score 0 arrives (then
  `changeTechScore(0)` may not clear: UNVERIFIED) or the civic changes by another path.
- **P7 and P8 change AI decisions by design** - and under autoplay player 0's cities and civics are run by the AI. A
  production building valued differently (P7) can make Chicago complete a different building in one of the 11 turns
  before the end digest (the digest compares only the LAST production of each city, not the buildings completed), and a
  different election (P8) can change a civic. Either changes the inputs above (e.g. a Childcare Hut completed earlier, a
  food bonus traded, Communal adopted) and the cached answer follows the new state. This would be a different game
  history - the intended effect of P7 / P8 - not a wrong or stale answer.

**My reading (not yet proven):** neither DLL is computing wrongly; the most likely cause is a different history of Chicago
through P7 (or P8). If the probe below shows Chicago's buildings / bonuses / civics EQUAL in both DLLs while the answers
differ, the cause is cache timing and I will trace it further (then: which answer the cache-free call gives is the
right one; a stale entry in either build would be a C2C cache bug that P9 only makes visible). No rebuild until then.

### Chicago probe (for the bench owner: one run per DLL, same save copy, same recipe as r12_C, read at `digestEnd`)

Add to `scenarios\r12_perf_digest.py` (Python 2.4, tabs), called for the city at (36,76) at the end, and once per turn
from `onTurn` (k >= 1) for the history lines:

```python
def chicagoProbe(iTurn, bEnd):
	c = GC.getMap().plot(36, 76).getPlotCity()
	if c is None or c.isNone():
		log("CHI %d no city" % iTurn)
		return
	p = GC.getPlayer(c.getOwner())
	t = GC.getTeam(p.getTeam())
	b = GC.getInfoTypeForString("BUILDING_CHILD_LABOR_CREW")
	log("CHI %d cached %d fresh %d pcached %d pfresh %d" % (iTurn,
		c.canConstruct(b, False, False, False), c.canConstruct(b, False, False, True),
		p.canConstruct(b, False, False, False), p.canConstruct(b, False, False, True)))
	log("CHI %d communal %d pop %d prod %s" % (iTurn, p.isCivic(GC.getInfoTypeForString("CIVIC_COMMUNAL")),
		c.getPopulation(), c.getProductionName().encode("ascii", "replace")))
	for s in ("BONUS_RAW_FISH", "BONUS_RAW_MEAT", "BONUS_EGGS", "BONUS_MUSHROOMS", "BONUS_KAVA", "BONUS_COCOA"):
		log("CHI %d bonus %s %d" % (iTurn, s, c.hasBonus(GC.getInfoTypeForString(s))))
	for s in ("BUILDING_CHILDCARE_HUT", "BUILDING_DAY_CARE_CENTER", "BUILDING_HIGH_TECH_CULTURAL_ENRICHMENT"):
		e = GC.getInfoTypeForString(s)
		log("CHI %d prereq %s has %d obsolete %d" % (iTurn, s, c.hasBuilding(e), t.isObsoleteBuilding(e)))
	if bEnd:
		have = [GC.getBuildingInfo(i).getType() for i in xrange(GC.getNumBuildingInfos()) if c.hasBuilding(i)]
		log("CHI END buildings %d %s" % (len(have), " ".join(have)))
```

(All calls exist in rebuilt14's Python interface - checked in the `.def` lists; wrap the body in try / except and
log the exception name if one raises.) What decides it:
- `CHI END buildings` differ between the DLLs, or `communal` / a `bonus` / a `prereq` line differs on some turn -> a
  different history (P7 / P8 by design): perf2 is right for its game, rebuilt14 for its game; test 4 is then judged on
  the ~34 cities whose history is the same, and I will add that caveat to test 4.
- everything equal, but `cached` differs from `fresh` in one DLL -> that DLL holds a STALE cache entry; `fresh` is the
  right answer. If the stale one is rebuilt14 (fresh 1, cached 0), perf2 is right (P9 only stopped an early fill of a
  stale entry); if it is perf2, I fix it (rebuilt15-perf3 / rc3).

## 6d. rc3: why the AI never chose a map work, and item A4 (2026-12-02)

Stage D (BENCH_R12, runs r12_D4_ai / _c / _d, diagnosis r12_D4_plan): 0 map works by any AI in 160 civ-turns on the save
and 60 turns on a new map with every technology and extra workers; ~350 legal map-work plot-build pairs on AI land, none
the cached best build. The hook WAS reached - `hzConsiderMapWorks` runs in `AI_findBestImprovementForPlot` for every
owned work plot of an AI city whose best-build cache is rebuilt (only a unit already building on the plot, a city plot,
or a human seat under autoplay return earlier; `canHaveBuilder` is re-evaluated every turn, CvPlayer.cpp 3689) - but it
could not win, for three reasons in A1's own scoring:
1. **Wrong footing (the main cause).** The improvement loop values a candidate on an UNIMPROVED plot with its FULL plot
   value (`currentPlotValue` is 0 when the plot has no improvement, CvCityAI.cpp ~10205, value ~10331), A1 gave a map work
   only its GAIN (after - now). On every unimproved plot any farm, mine, solar panel or sea mill beat it - which is exactly
   the best-build census of r12_D4_plan.
2. **Threshold.** "gain > a quarter of the plot's present value": on a developed plot (the only place the gain footing
   could have won) a river's +1 commerce or one irrigated farm's +1 food is far below a quarter of the plot.
3. **Divisor.** "/ (1 + build time / 500)" divided the 1,200-time channel by 3 and the longer works by 4-7.
(Not causes: the placeholder `continue` only removes the placeholder from the improvement loop; `BuildsAnyImprovement`
only forces a build already under way; workers do take a map-work best build through `AI_bestCityBuild` / sea workers
through A2 - nothing there filters builds without an improvement.)

**Item A4** (`apply_patches15earthai.py`, ~110 lines, all in `CvCityAI.cpp`):
- score = V(now) + gain - currentPlotValue, i.e. the improvement loop's footing (full value on an unimproved plot, the gain
  on an improved one); required gain >= the value of 1 food; then x 3 / (3 + build time / 500) (channel 1,200: x 0.55);
  must beat the improvement winner strictly. On unimproved plots a map work therefore wins only when its result plus its
  side gains beats the best improvement by the discount - rarely; on improved plots it wins when its gain is real, and
  `AI_bestCityBuild` still ranks those small values behind the cities' ordinary improvement work (workers are not drawn
  away);
- purpose rules for the AI (decision 18.6's human rule unchanged): a **channel** only where it irrigates an improved plot
  of the city or brings the river to a riverless city; a **reservoir** only where the adjacent city gains fresh water it
  lacks (its first coast now counts 4 food-equivalents instead of 2, for the coastal buildings of decision 6); a
  **polder / land fill** only where land is short (fewer land than water plots in the city's radius) - on top of A1's
  vetoes (last water beside a city, foreign border within 2, landmark features, resources, never hills for the AI, never
  on worked improved land for a reservoir). All three are one-way; no loop possible;
- **debug log**: global define `HZ_MAPWORK_AI_LOG` (int; missing or 0 = off). When > 0, every map work that is legal on a
  plot whose best build is recomputed writes one line to `Logs\HzMapWorkAI.log` (the exe writes logs only with
  `LoggingEnabled = 1` in the ini, as for every C2C log; each line is followed by an empty line):
  `turn T player P city NAME plot (X,Y) BUILD_TYPE gain G score S vs BUILD_TYPE|none V -> CHOSEN|no`
  (gain 0 = vetoed or no purpose; score 0 = gain below 1 food).

**rebuilt15-rc3** = rc2 + A4 only (`R12E\dll\rebuilt15-rc3\`). Proof: fresh `T14\Sources` + the three scripts =
`T15\Sources`, 857 files, 0 differing (38 files changed against rebuilt14, +2,130 / -38). Build record below in section 6.

**Tests for the bench (rc3):**
- R1 (log): `HZ_MAPWORK_AI_LOG` 1 (a define in any loaded GlobalDefines file, as decision 18.3), r12_D4_ai_d's recipe for 20
  turns: the log has lines; the lines with `CHOSEN` exist and every CHOSEN line's gain is >= the 1-food value and its
  purpose holds on the map (channel beside an improved dry plot or a riverless city; reservoir beside a city without fresh
  water; polder in a water-rich city). [lines present, purposes hold]
- R2 (AI works): r12_D4_ai_d (new map, every technology, extra workers, 60 turns): at least a few `mapWorkCompleted` by
  AI players; no plot changed twice; no canal, no hill levelled, no work on the last water plot of a city; terrain works
  only where the base-yield sum rises. [some works, all rules hold]
- R3 (not drawn away): same run - AI cities' improvement counts at turn 60 not lower than rc2's run of the same recipe
  (count of improved worked plots per city), and map works <= ~1 per city per 20 turns. [ordinary improvements first]
- R4 (human land, decision 18.6): 9c again on rc3 - nothing on the player's land under autoplay. [PASS as rc2]
- R5 (turn time): the stage-D turn-time recipe, rc2 vs rc3: equal within noise (the hook's work per plot is unchanged; the
  log is off). [no slower]

## 6e. rc4: item A5, the works slot (2026-12-02, DECISIONS_R12 23.2)

**Why.** Stage F (BENCH_R12, runs r12_F_new_rc3b / _120 / _diag2): with rc3 the city AI caches a map work as a plot's best
build (Dig Channel in 2 of 5 cities), but no worker builds it in 120 turns. `CvUnitAI::AI_bestCityBuild` sends a worker
to the city plot of highest cached value; a map work on an improved plot carries its gain (12-45), every unimproved plot
its full value (214-1,010).

**What (all in `CvUnitAI.cpp`, item A5 of `apply_patches15earthai.py`, 16 anchored edits, +207 / -2 lines; no header,
no save format, no XML tag, no Python API).**
- `AI_bestCityBuild`, before the ordinary two-pass ranking, only when `pUnit` is set (the two worker-AI callers
  `AI_improveCity` and `AI_nextCityToImprove` pass `this`; the interface's recommendation circles, `CvGameInterface.cpp`
  565 / 575, pass NULL and are unchanged): among the city's plots whose cached best build is a map work (`hzIsMapWork`,
  value > 0, working city = the city, `AI_plotValid`, not `pIgnorePlot`, the loop's safe-automation test, unit
  `canBuild`) take the highest value, IF
  - (a) `hzCityWorkHeld`: no group other than the unit's own has `MISSIONAI_BUILD` on ANY plot of the city whose cached best
    build is a map work (`AI_plotTargetMissionAIs(plot, MISSIONAI_BUILD, getGroup())`, the cached 0-range count);
  - (c) not `isVisibleEnemyUnit`, `generatePath(plot, 0, true)` (the ordinary loop's own test);
  - (b) `hzCityHasOtherWorker`: the city has another worker of the unit's DOMAIN outside the unit's group -> the slot
    answers at once; otherwise the ordinary ranking runs and the slot answers only if it found nothing.
  `CvCity::getNumWorkers()` = `m_workers.size()` = every unit with a worker component (land workers AND work boats)
  whose group's last mission-AI plot (or, with no mission plot, its position) lies in the city's work area
  (`CvSelectionGroupAI::AI_setMissionAI` 1028-1087 attaches / detaches); it includes the asking unit itself when it is
  attached there, and the boats. So (b) does not use the count: it walks `getWorkers()` and counts units of the same
  domain outside the asking group.
- **Deviation (small, for "one work per city, one group on it"):** while (a) is held, the ordinary loop of
  `AI_bestCityBuild` skips map-work plots of that city (else the ordinary path could still start a second work on an
  unimproved plot, where a map work is ranked on full footing since A4, or stack helpers on the held work). Ordinary
  builds are never skipped. Same in the sea routine.
- **Decision 18.6 - a stale cached work CAN survive the switch to autoplay**, so the guard is added: the best-build cache
  is rebuilt only when marked stale (`AI_markBestBuildValuesStale`: a building, the culture level, a civic, a technology,
  an improvement change beside the city - CvCity.cpp 5217 / 10627, CvPlayer.cpp 14622, CvTeam.cpp 5252, CvPlot.cpp
  8401); `CvGame::setAIAutoPlay` -> `setHumanDisabled` -> `updateHuman` marks nothing. A channel the player switched on and
  the city cached stays the plot's best build into autoplay until the next stale mark. With `isHumanPlayer(true) &&
  !isHuman()` the slot is off AND the ordinary ranking skips map-work best builds (rc3's ordinary path could in principle
  pick such a stale work; never seen in R4).
- **Sea workers (check 2): the same problem, fixed the same way.** Work boats never call `AI_bestCityBuild`:
  `AI_workerSeaMove` -> `AI_improveLocalPlot(2, NULL, true)` (A2) ranks every plot within 2 by its working city's cached
  value x 1000 / (1 + path turns). All five plot-type / channel builds carry a placeholder improvement
  (`Horizons_KA_CIV4BuildInfos.xml`), so the routine's "unimproved, or the build has an improvement" filter passes a
  polder on an improved water plot, which is reclaimable (`hzCanReshape` has no improvement test) and is then ranked by
  its gain against the full values of the unimproved water plots around - the land problem in a 5 x 5 window. The sea
  call (`bHzWorkingCity`) gets the same slot over its window (a per plot's working city, b with DOMAIN_SEA workers, c
  with the routine's own path flags); land calls of the routine (which match only city plots and so never act) unchanged.
- **Log:** `HZ_MAPWORK_AI_LOG` > 0 -> one line in `Logs\HzMapWorkAI.log` per unit the slot SENDS, written after the build
  mission was pushed (`AI_improveCity` both push sites, `AI_nextCityToImprove` - which asks several cities and keeps the
  slot flag of the chosen one -, the sea routine):
  `turn T player P city NAME plot (X,Y) BUILD_TYPE SLOT unit ID`.

**Check (1): does the worker keep the 1,200-time mission? Yes - no change needed.** An AI group with a mission queue is
not `readyToMove` (CvSelectionGroup.cpp 4341), so `AI_update` / `AI_workerMove` do not run; `CvSelectionGroup::doTurn`
(288-294) forces a re-plan only when the activity is not ACTIVITY_MISSION or the group cannot defend and there is danger
within 2 plots; `continueMission` runs `groupBuild` every turn (2206) and drops the mission only if the build fails
(`canBuild` false, A3's safe-automation refusal, the channel cap reached meanwhile). `groupBuild` does NOT compare with the
city's best build (the old test is commented out, 3925-3937). After a danger re-plan the slot picks the work again: the
unit's own group is excluded from (a), and while a unit stands on the plot building it the cache is forced to that build -
`BuildsAnyImprovement` (CvCityAI.cpp 7771-7777) returns true for `getImprovement() != NO_IMPROVEMENT || hzIsMapWork()`, so
it covers map works with and without a placeholder. Progress stays on the plot anyway. Exceptions (not changed): a worker
WALKING to the plot is not on it, so a stale mark in between may flip the cache - it still builds the work it was sent
for, but (a) may then not see that plot as a map-work plot and admit a second work in the city (rare).

**Known limits.** (b) means a city whose only worker is the asking unit builds a work only when the ordinary ranking has
nothing - with C2C's large radii and unimproved plots that is late; works come from cities with 2+ attached workers.
A city whose remaining best builds are only map works on improved plots gets no workers needed from them (A1) and
`ShouldImproveCity` is false, so its own workers first try other cities that need workers (`AI_nextCityToImprove`) and reach
the slot at `AI_workerMove` 2321; idle workers outside any city's area never come for a map work. No per-city rate limit:
a new work can be sent as soon as the last one is done, if A4 chose another (R3 watches this).

**rebuilt15-rc4** = rc3 + A5 (`R12E\dll\rebuilt15-rc4\`). Proof: fresh copy of `T14\Sources` + `apply_patches15perf.py`
+ `apply_patches15earth.py` + `apply_patches15earthai.py` (A1-A5) = `T15\Sources`, 857 files, 0 differing (38 files
changed against rebuilt14, +2,337 / -40). Build record in section 6.

**Tests for the bench (rc4; decision 23.3, cheapest first):**
- F1 (log): `HZ_MAPWORK_AI_LOG` 1, r12_F_new_rc3b's recipe, 60 turns: `SLOT` lines exist; every SLOT line's plot has an
  earlier `CHOSEN` line of the same build; per city, no second SLOT line while the first work is unfinished (no
  `mapWorkCompleted` for it yet) unless the first worker died or the plot changed. [SLOT lines, one at a time]
- F2 = R2 (new map, 60 and 120 turns): `mapWorkCompleted` by AI players, each on a plot with a CHOSEN line (and in most cases
  a SLOT line); one work per city at a time; nothing changed twice, no canal, no hill levelled, no last water taken.
- F3 = R3: improved worked plots per city not below rc2's by more than a tenth; at most ~1 work per city per 20 turns.
- F4 = R4 (9c, 3 runs): nothing on the player's land under autoplay; also with a save where the player has Dig Channel
  switched ON and a channel cached before autoplay starts (the stale case above). [nothing]
- F5 = R5: turn time rc3 vs rc4 within noise (the slot scans the city's plots once per worker decision; a path search only
  when a map work is cached and free).
- F6: saves both ways (rc4 save in rebuilt15 and back): no format change, so [loads].
- F7: Stage D's automation test: the player's automated workers do nothing with the switches off; with Dig Channel on and
  two automated workers in a city with a positive-value channel, one worker builds it (SLOT line, `mapWorkCompleted` with the
  player's id), the other keeps improving.
- F8 (sea, optional): an AI or automated city with fewer land than water plots, two work boats and the polder tech: a
  polder gets a SLOT line and is completed.

## 6f. rc5: item A6, no map work or canal outside the hook and the slot (2026-12-02, DECISIONS_R12 24.1)

**Why.** Stage G2 (BENCH_R12): in the 120-turn new-map run player 1 built two Ship Canals (BUILD_HZ_SHIP_CANAL, time
3,000) on its own land outside any city's work area, with no CHOSEN and no SLOT line. Source: `AI_irrigateTerritory`
takes, for owned plots no city works, the LONGEST build whose improvement carries irrigation, from round 10's static list
`hzBuildsWithImprovement(true)`; all six KA canal improvements have `bCarriesIrrigation 1` (and `bCanMoveSeaUnits 1`).
A1's canal rule covered only the city AI and `AI_fortTerritory`. The same hole is in the installed `rebuilt15`.

**KA's improvements (installed `Horizons_KA_CIV4ImprovementInfos.xml`, 12 entries; `zDepend_` only adds yields to the
live WN Polder, an ordinary improvement).** The six canal tiles (Barge / Ship, plain / NS / EW) carry irrigation and
`bCanMoveSeaUnits`, and the barge tiles upgrade to ship tiles by `ImprovementUpgrade` (a plot's own upgrade, no worker
choice). The six placeholders (Channel / Reservoir / Empolder / Land Fill / Cut and Fill Works, Desert Greening) carry
nothing a generic routine looks for: no irrigation, culture, bonus trade, ActsAsCity, military structure or defence; Reservoir
Works only `bRequiresRiverSide` (a legality rule). Core and other Horizons builds that are map works (`hzIsMapWork`:
planting, terraforming, the coral / reef lighthouses and beacons, P2K's space terraforms, KS's thaw / lichen / vale
works) all have improvements whose only property of that kind is `bOutsideBorders`; none carries irrigation, culture or
bonus trade (no `bIsUniversalTradeBonusProvider` among them). So leaving map works out of the generic lists changes
nothing for them in practice: it makes the rule hold by construction.

**What (item A6 of `apply_patches15earthai.py`, 8 edits; `CvUnitAI.cpp` +34 / -1, `CvWorkerService.cpp` +4).** Two
helpers in the anonymous namespace of the round-10 lists: `hzIsCanalBuild` (the build's improvement has
`isCanMoveSeaUnits`) and `hzAIBuildBarred` (= `hzIsMapWork() || hzIsCanalBuild`). No header, save, XML or Python change.

**Every worker-AI routine that takes a build (land `AI_workerMove`, sea `AI_workerSeaMove`, `AI_networkAutomated`,
`AI_cityAutomated`; every `pushMission(MISSION_BUILD` in the DLL is in `CvUnitAI.cpp` or `CvWorkerService.cpp`; no Python
pushes one):**

| routine | could pick a map work / canal? |
|---|---|
| `hzBuildsWithImprovement` (static lists aeAll / aeIrrigation, CvUnitAI.cpp ~1395) | the lists feed `AI_irrigateTerritory` (aeIrrigation, also its additive-wells test) and `AI_improveBonus` (aeAll, land workers AND work boats 6897-6907). **yes -> filtered at the source: map works and canals are not in either list** |
| `AI_irrigateTerritory` | **yes (the G2 fault) -> filtered** through the list |
| `AI_improveBonus` (land and sea) | in principle (aeAll; needs bonus trade, or culture outside a city radius, which no map work / canal improvement has) **-> filtered** through the list |
| `AI_betterPlotBuild` (called by `AI_improveCity`, `AI_nextCityToImprove`, `AI_improveBonus`, `AI_improvePlot`) | swaps a feature-removing build for the FASTEST feature remover of any kind (no improvement test): a canal that removes a feature could be taken if it were the fastest. **yes -> canals skipped** (map works since A1; a map work given in is returned unchanged, A1) |
| `CvWorkerService::ImproveBonus` (land, `AI_workerMove` 2357 / 2414, `AI_networkAutomated`) | only improvements that provide the plot's bonus (`getProvidedByImprovementTypes`); none of the map-work or canal improvements does. **no, but filtered for safety** |
| `AI_fortTerritory` | **no caller** anywhere in the DLL (declared, defined, never called); A1's canal rule confirmed; **map works and canals now skipped too** |
| `AI_findBestFort` / `AI_StrategicForts` | **no caller** (the only call of `AI_StrategicForts`, at the top of `AI_fortTerritory`, is commented out); military structures only; **skipped anyway** |
| `AI_improvePlot` | no own choice: called only with `pBestBonusPlot / eBestBonusBuild`, which `AI_workerMove` never sets (always NULL) |
| `AI_bestCityBuild` (`AI_improveCity`, `AI_nextCityToImprove`, `AI_cityAutomated`) and `AI_improveLocalPlot` (land and sea) | no own choice: they take the city's CACHED best build, which is the valuation hook's (map works: A1 / A4 with A5's rules; canals: never, A1). One exception: a canal becomes a plot's cached build through the FORCED path (`BuildsAnyImprovement`: a unit already building it there, e.g. the player's own order). **-> those rankings skip a cached canal** (worker AI only; the interface's circles unchanged) |
| routes: `AI_connectPlot`, `AI_routeTerritory`, `AI_routeCity`, `AI_connectBonus`, `AI_connectCity` | **no**: `MISSION_ROUTE_TO` builds only builds with a route (`CvSelectionGroup::getBestBuildRoute`); no map-work or canal build has one |
| `AI_heritage`, `AI_construct`, `AI_upgradeWorker`, `AI_hurry`, `AI_outcomeMission`, `AI_nextCityToImproveAirlift`, `AI_load` | **no**: no build missions |
| improvement upgrades (barge -> ship canal, `ImprovementUpgrade`) | **no worker choice**: an existing canal tile upgrades by itself |

**Human seat (decision 18.6, check by reading).** `CvUnit::canBuild` (CvUnit.cpp 11146-11161) applies the player's and the
city's automation switches only when the GROUP is automated (`getGroup()->isAutomated()`). Under AI autoplay the
player's units are AI-controlled but not automated, so the switches do NOT hold there; that is how `AI_irrigateTerritory`
could have dug a canal on the player's land under autoplay. After A6 the only routes left to a map work or a canal are
the valuation hook (returns at once for a human seat under autoplay, rc2) and the works slot / cached rankings (off for a
map work under autoplay, A5; a cached canal skipped, A6). So the guard is in the AI routines themselves; `canBuild` is
not changed (a guard there would also cancel a build the player ordered by hand before switching autoplay on).

**rebuilt15-rc5** = rc4 + A6 (`R12E\dll\rebuilt15-rc5\`). Proof: fresh copy of `T14\Sources` + the three scripts (A1-A6) =
`T15\Sources`, 857 files, 0 differing (39 files changed against rebuilt14, +2,375 / -41). Build record in section 6.

**Tests for the bench (rc5; decision 24.2):**
- C1 (F2 again, 120 turns, NEW small C2C_Sol map, every seat AI, every technology, 4 extra workers, log on - r12_G2's
  recipe): **no canal by any AI** (no plot gets a canal improvement: the ICH lines), the Dig Channel still gets CHOSEN /
  SLOT / built (at least the G2 one or an equivalent), nothing changed twice, no hill levelled. [no canal; channel built]
- C2 (9c, one run): the player's land under autoplay - no plot-type / terrain / river change, no canal. [nothing]
- Cheap extra if time allows: `AI_irrigateTerritory` still irrigates - count of non-canal irrigation improvements (wells,
  etc.) placed outside city areas over the C1 run is not zero where rc4's run had some (the filter removed only canals).

## 6c. The AI research choice after P9 (still 28 % of the AI-civ phase)

What it still does per completed technology (CvPlayerAI.cpp `AI_bestTech` 3964 -> `AI_techValue` for every technology
within path length 3): `AI_techBuildingValue` (now only the tech's own buildings, P9), `AI_techUnitValue` (5850: a walk
over all 2,456 units per technology), and the resource terms through `AI_bonusVal` -> `AI_baseBonusVal`, whose values
were ALL emptied by the new technology (CvTeam.cpp 5292). In run C the phase split was `AI_baseBonusVal` 13.6 % self of
the AI-civ phase, `AI_techBuildingValue` 6.1 % (before P9), `AI_techValue` 12.3 % inclusive. Exact cuts that remain:
1. `AI_baseBonusVal` per-resource lists (units / buildings that read the resource) - the largest piece (~half of the
   choice); ~120 lines plus an audit of its 230-line building part; exact if every skipped row adds 0 (to be proved row by
   row); risk medium. Not built (sized in 2.P9 notes).
2. `AI_techUnitValue` per-technology unit lists (units whose PrereqAndTech / PrereqAndTechs name the tech, plus the
   upgrade / obsolete tests the loop makes) - ~40 lines, exact if the loop's non-matching branch adds nothing (to be
   checked as P9 was); expected ~5 % of the AI-civ phase. Not built.
Neither is in rebuilt15; both are candidates for rebuilt16 with the Stage C digests as their test.

## 7. UNVERIFIED / open

- Everything in section 2 is code reading plus `--check` on the tree; the build record says what compiled.
- Nothing of rc1 has run in the game yet: the map works (E4 / E5 / E6), the AI hook (A1) and the event are code + compile
  only; probes P1-P4 / P6 (decision 12) confirmed the engine behaviour they build on (values), not the new code.
- Exe drawing of dug rivers, reclaimed land and lakes at run time (the picture session).
- The cost of `hzRefreshCanalValues(2)` on the Giant map (path searches per changed plot).
- P0's gain (expected: most of the predators' 4.3 s) and P9's: measure on perf2.
