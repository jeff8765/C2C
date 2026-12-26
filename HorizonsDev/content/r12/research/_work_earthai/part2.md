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
- **(b) never loops**: a static potential Phi - an XML int on the build (`iAIMapWorkRank` of its target) or a rank on
  `TerrainInfo` / `FeatureInfo` - and the AI takes a terrain / feature work only if Phi(target) > Phi(source). Any AI
  sequence then strictly raises Phi and cannot cycle; the live cycles (Grass <-> Plains, Plains <-> Rocky,
  Grass -> Lush -> Plains -> Grass, 1.1) become one-way. Value alone cannot guarantee this: the city's food / production
  weights (`OutputRatios` from the city's current base yields, `CvCityAI.cpp:7957`) change from turn to turn,
  so "grass is better" and "plains is better" can both come true at different turns. Channels, polders and reservoirs are
  one-way by design: no AI-usable undo build (a human-only "fill" build gets rank -1 = never for the AI).
- **(c) never wrecks its own land** (vetoes): no city plot (already: a placeholder fails `canHaveImprovement` on a city
  plot, `CvPlot.cpp:2971`); no plot whose bonus is invalid on the target terrain (`canHaveBonus` against
  the new terrain) or would be erased; no natural-wonder plot (`_PLATY_` feature, round 6) or landmark; no plot whose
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
| the 11 live Earth terraforms + 4 plantings | target terrain / feature yields; improvement kept | Phi rank (cycles exist today) | bonus / natural wonder / invalid improvement | inside the hook; Phi = ~20 XML numbers |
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

