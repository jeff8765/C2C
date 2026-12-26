# Round 10 "Strata" - engine map, part AI: who decides what gets built and worked

Author: research agent `r10-eng-ai`, 2026-11-16. Read only; nothing built, nothing run.
Source read: `HZ\engine\c2c\Sources` (v44.BETA.8419 + rounds 1-8 patches, as on disk today), `HZ\engine\apply_perf_patches3.py`,
`apply_perf_patches4.py`, `HZ\catalog\perf_notes.md`, the modmod's two documents and its Python / XML diffs, and (read only)
`<mod>\Assets\Python\CvGameUtils.py`, `<mod>\Assets\XML\GameInfo\CIV4PlayerOptionInfos.xml`, the census
`R10\research\improvements_live_2026-11-16.txt`.

Line numbers below are those of the files on disk on 2026-11-16 (`Sources\<file>:<line>`). "UNVERIFIED" marks anything I did
not read in the source. No timing in this paper is measured; all cost statements are counts of calls read from the code.

Names of new engine API used in the proposals (`getLayer...`, `isSecondaryLayer`, `getFamily`, `getLandUseMarks` ...) are
PLACEHOLDERS: the core map (`ENGINE_MAP_CORE.md`) owns the state and its names. What this paper fixes is what the AI needs
from that state.

---------------------------------------------------------------------------------------------------------------------------

## Summary (one screen)

1. **One best build per city plot** (`CvCityAI::m_aeBestBuild[NUM_CITY_PLOTS]`, `m_aiBestBuildValue[]`) drives nearly all land
   worker work inside city radii. It is filled by `CvCityAI::AI_findBestImprovementForPlot` (`CvCityAI.cpp:10111`), which
   values every candidate improvement as if it REPLACED the plot's whole improvement: new yields = nature + candidate
   (`:10214-10219`). That one function is where "complementary over primary, judged by added yield" is won or lost.
   Recommendation: keep one best build per plot; primary and complementary candidates compete in the same loop by the value
   they ADD (section B.0).
2. Outside city radii the worker AI only improves unimproved bonus plots (`CvWorkerService::ImproveBonus`), irrigates
   (`AI_irrigateTerritory`) and builds routes. Sea workers only improve bonus plots (`AI_improveBonus`); their "local plot"
   routine is dead code today (`AI_improveLocalPlot` uses `getPlotCity()`, so it never finds a plot - B.1.4). As a result AI
   workboats never build Sea Mills / Tidal Harnesses on non-bonus water today, layered or not.
3. "Leave old improvements" is `PLAYEROPTION_SAFE_AUTOMATION` (`CIV4PlayerOptionInfos.xml:77-80`, default off). It is tested
   in six places, all as "plot has no improvement (or city ruins)". The rule must become "the build replaces nothing" (B.4).
4. Several AI functions compute "yields after the build" inline as nature + candidate improvement (`CvCityAI.cpp:7348, 7438,
   7557`, `CvPlot::getYieldWithBuild` `CvPlot.cpp:11928`). With layers each of them would DROP the primary from the forecast.
   One layer-aware helper must replace all of them (B.5).
5. Speed: the legality test (`CvPlot::canBuild`, `CvPlot.cpp:3231`) is the hot leaf; the layer tests can be O(1) with
   precomputed per-improvement family ids and land-use bit masks (C.3). The real time risk is not the test but MORE WORK
   FOUND: every plot that becomes "improvable again" adds path searches for 100+ automated workers (C.2, risk 1). There is a
   result-identical saving available to pay for it (hoisting `getBestRoute` out of the candidate loop, C.4).
6. Pillage: `CvUnit::pillage` asks Python `doPillageGold` (`CvUnit.cpp:8840`), and that script reads
   `GC.getImprovementInfo(CyPlot.getImprovementType())` (`CvGameUtils.py:173`). On a plot with only a complementary
   improvement that is `getImprovementInfo(-1)`: a Python error on every such pillage unless ported (the modmod changed the
   line to `getPillageImprovementType()`). B.7.
7. Option OFF must be bit-identical to `rebuilt7g` (`verify_dll.py` digests). Option ON changes behaviour by design.
   A baseline problem: pre-`rebuilt8` saves will not load (guide 2.9), so the bench's worker scenario on the player's save
   cannot run on `rebuilt8` at all (F, question Q7).

---------------------------------------------------------------------------------------------------------------------------

## A. How it works today

### A.1 The city's best build per plot (the cache)

| what | where |
|---|---|
| cache arrays, one entry per city plot | `CvCityAI::m_aeBestBuild[]`, `m_aiBestBuildValue[]` (read by `AI_getBestBuild` `CvCityAI.cpp:7901`, `AI_getBestBuildValue` `:7180`) |
| stale flag | `m_bestBuildValuesStale` (`CvCityAI.h:265`), set by `AI_markBestBuildValuesStale` (`CvCityAI.cpp:7935`) |
| refresh | `AI_updateBestBuild` (`CvCityAI.cpp:7940-7977`): returns at once unless stale (`:7943`); for plot 1..getNumCityPlots()-1 owned by us and worked by this city (`:7963`) calls `AI_findBestImprovementForPlot` (`:7972`) and stores newBuild / newValue (`:7974-7975`) |
| refresh callers | `AI_init` (`CvCityAI.cpp:103`), `AI_doTurn` (`:247`, every turn, after `AI_stealPlots`), `CvCity::setCultureLevel` path (`CvCity.cpp:10652`), advanced start (`CvPlayerAI.cpp:24268`) |
| who marks stale | `CvPlot::setImprovementType` for every city whose radius holds the plot (`CvPlot.cpp:7432-7447`), building change (`CvCity.cpp:5206`), culture level (`CvCity.cpp:10586`), civic change (`CvPlayer.cpp:14555`), tech (`CvTeam.cpp:5250`). In a growing empire practically every city is stale every turn. |
| plots per city | `getNumCityPlots()` = 21 (`NUM_CITY_PLOTS_2`) unless larger-cities option / radius override (`CvCity.cpp:19539-19544`); arrays are sized 37 (`CvDefines.h:111`) |

`AI_findBestImprovementForPlot(pPlot, plotInfo, ratios)` (`CvCityAI.cpp:10111-10237`):

- current yields = `pPlot->getYield()` (`:10123-10127`, the stored plot yield including routes, extra yields, buildings).
- bonus state from `pPlot->getVisibleBonusState` (`:10138`). NOTE (pre-existing, read in `CvPlot.cpp:11820-11851`): that
  function uses `GC.getGame().getActiveTeam()`, i.e. the HUMAN's revealed view, not the city owner's; an AI city plot not
  revealed to the human counts as "no bonus". It also only looks at the revealed PRIMARY improvement (`:11843-11845`).
- `currentPlotValue` = `CvValueService::CalculateCityPlotValue(ratios, yields, hasBonus, bonusIsImproved)` if the plot has an
  improvement, else 0 (`:10147`). `CalculateCityPlotValue` (`CvValueService.cpp`, read) = linear weights
  (`OutputRatios::CalculateOutputValue`, `OutputRatios.cpp:65-67`) x5 if the bonus is connected, /5 if a bonus is present
  but not connected.
- if any unit on the plot is building an improvement, that build is forced and returns (`:10150-10161`).
- candidate loop over ALL improvement infos, descending index (`:10172`): skip military structures (`:10178`); skip if no
  build of the improvement has its tech (`CvPlot::canBuildImprovement`, `CvPlot.cpp:2858`); take the fastest legal build
  (`CvWorkerService::GetFastestBuildForImprovementType`, `CvWorkerService.cpp:169-194`, which calls
  `CvPlayer::canBuild` per build and also accepts the improvement already on the plot, `:181`); "leave forests" and health /
  feature-happiness reasons can veto feature-removing builds (`:10188-10212`).
- candidate yields: `newYields = calculateNatureYield(y, team, bIgnoreFeature) + calculateImprovementYieldChange(candidate,
  y, owner, false, /*bBestRoute*/true)` (`:10214-10219`). **This is "replace everything": the primary is not kept, there is no
  notion of a second improvement.**
- value = max(0, `CalculateCityPlotValue(newYields, hasBonus, candidate connects bonus)` - currentPlotValue) (`:10222`); ties
  go to the later-evaluated = LOWER index improvement (`>=`, `:10224`).
- if the winner is the improvement already on the plot, no build (`:10232-10236`). Together with `:181` this is the
  stabiliser that stops a plot being rebuilt with a marginally different improvement.

### A.2 Workers: from the cache to a build

`CvUnitAI::AI_workerMove` (`CvUnitAI.cpp:2066-2400`), in order (the first that pushes a mission wins):

1. danger, escorts, `AI_construct` / `AI_heritage` / upgrade / hurry / outcome missions (`:2070-2172`).
2. connect the bonus under the unit (`:2176-2188`, primary improvement only).
3. `CvWorkerService::ImproveBonus(this, 2)` (`:2195`): bonus plots within 2 turns.
4. city work: `CvWorkerService::ShouldImproveCity(pCity)` - true if some plot of the city has NO improvement and a positive
   best build (`CvWorkerService.cpp:13-34`) - then `AI_improveCity` (`:2234`); or the city's workers-needed count (`:2239`).
5. `AI_improveLocalPlot(2, pCity)` (`:2246`) - dead today, see A.4.
6. `CvWorkerService::ImproveBonus(this)` (`:2252`), then `AI_nextCityToImprove` / `AI_improveCity` (`:2257-2287`).
   (`pBestBonusPlot` at `:2190-2192` is never assigned: `:2262` and `:2273` are dead.)
7. routes: `AI_routeTerritory(true)` (`:2291`), `AI_connectBonus(false)` (`:2296`), `AI_routeCity()` (`:2301`).
8. `AI_improveLocalPlot(3, NULL)` (`:2307`, dead), `AI_irrigateTerritory()` (`:2312`), `AI_routeTerritory()` (`:2317`).
9. airlift, boats, disband, retreat, skip (`:2322-2399`).

`AI_improveCity(pCity)` (`CvUnitAI.cpp:20619-20695`) -> `AI_bestCityBuild` (`:1374-1487`): two passes over the city plots;
a plot qualifies if worked by that city, domain-valid (`AI_plotValid`, `:25178`), not ignored, and - with safe automation -
unimproved or ruins (`:1392-1393`). Pass 0 takes the highest cached value whose build `canBuild` (unit) allows
(`:1395-1411`), then ONE path search to it (`:1446-1471`); if that fails, pass 1 path-searches every candidate whose value
beats the running best (`:1412-1442`). Value / (1 + path turns). Then `AI_betterPlotBuild` may swap in a route or a
feature clear first (`:21854-21995`) and the build mission is pushed (`:20676-20691`).

`AI_nextCityToImprove(pCity)` (`:20818-20897`): for EVERY other city with workers needed > had (`:20832-20840`) it calls
`AI_bestCityBuild` (each with its own path searches) and then one more `generatePath` (`:20862`). With 161 cities this is
the widest loop of the worker AI.

Workers needed per city: `CvCityAI::AI_updateWorkersNeededHere` (`CvCityAI.cpp:11219-11377`) counts worked plots with NO
improvement and a best build (`:11240-11256`), improved-unworked plots, and the best "plot with its best build" via
`getYieldWithBuild` (`:11303`). Improved plots never count as needing work.

### A.3 Bonus plots, irrigation, forts

- `CvWorkerService::ImproveBonus` (`CvWorkerService.cpp:36-137`): reachable plots within N turns; skips any plot with an
  improvement (`:62`), foreign plots (`:64`), and any plot a city WORKS (`:66`); for an unimproved bonus picks the provider
  (`CvBonusInfo::getProvidedByImprovementTypes`) with the best defence value (`:77-96`); one `generatePath` per qualifying
  plot (`:103`). `gameOptionSafeAutomation` is computed (`:44`) but unused (the `:62` skip makes it moot).
- `CvUnitAI::AI_improveBonus` (`CvUnitAI.cpp:21174-21571`): used ONLY by sea workers (callers `:6735, 6740, 6745`). Whole
  map loop; per bonus plot, ALL builds (`:21300-21325`) filtered to bonus providers (or culture improvements outside city
  radius); replaces an existing improvement only inside a city radius when the old one is a fort or a provider
  (`:21263-21289`), safe automation forbids that (`:21286-21289`); counter-value of the existing improvement from the
  cached `CvPlot::getImprovementCurrentValue` (`:21428-21436`, cache set in `CvPlot::setImprovementCurrentValue`
  `CvPlot.cpp:7226-7272`, primary only).
- `AI_irrigateTerritory` (`CvUnitAI.cpp:20941-21035`): whole map; owned plots NOT worked by a city (`:20958`); plot must be
  unimproved, or (no safe automation or ruins) and its improvement not carrying irrigation (`:20962-20963`); loops ALL build
  infos for an irrigation-carrying one (`:20973-20989`); `generatePath` per qualifying plot (`:21007`).
- `AI_fortTerritory` (`:21038`) and `AI_StrategicForts` (`:26394`) have NO caller (grep over Sources: only their
  definitions and a commented call at `:21042`). The city best build skips military structures (`CvCityAI.cpp:10178`). So
  no AI routine builds watchtowers today; forts appear only as bonus providers (`ImproveBonus`, `AI_improveBonus`).

### A.4 Sea workers and the dead local-plot routine

`AI_workerSeaMove` (`CvUnitAI.cpp:6718-6782`): `AI_improveBonus(20)`, `(10)`, `()`, then `AI_improveLocalPlot(2, NULL)`.

`AI_improveLocalPlot` (`:20697-20815`) takes `pCity = pLoopPlot->getPlotCity()` (`:20715`). `getPlotCity` returns the city
STANDING on the plot (`CvPlot.cpp:7590-7593`; only `CvCity.cpp:273` sets it, for the city's own tile), so `iIndex` is
always `CITY_HOME_PLOT` (0, `CvDefines.h:112`) and `iIndex != CITY_HOME_PLOT` (`:20723`) rejects it. The routine never
pushes a mission, for land or sea workers. The modmod reports fixing this for sea workers ("Sea-worker local build
selection uses the city working the plot", README, Implementation doc line 211).

Consequence today: water plots get best builds in the city cache (the refresh does not filter by domain), land workers
skip them (`AI_plotValid`), sea workers never read them. Non-bonus water improvements (Sea Mill, Tidal Harness) are never
built by AI or automated workboats.

### A.5 Automation flavours and the options that restrain them

| | where |
|---|---|
| `AUTOMATE_BUILD` -> `AI_workerMove` / `AI_workerSeaMove` | `CvUnitAI.cpp:245-258` |
| `AUTOMATE_NETWORK` -> `AI_networkAutomated`: connect bonus / city, `ImproveBonus(2)` unless `MODDEROPTION_INFRASTRUCTURE_IGNORES_IMPROVEMENTS`, routes | `CvUnitAI.cpp:259-263, 10983-11013` |
| `AUTOMATE_CITY` -> `AI_cityAutomated` -> `AI_improveCity` for the working / nearest city | `CvUnitAI.cpp:264-268, 11016-11041` |
| `AUTOMATE_PILLAGE` -> `AI_AutomatedpillageMove` (uses `AI_pillageValue`, `:26670`) | `CvUnitAI.cpp:342-346` |
| validity of the automation per unit AI | `CvUnit.cpp:6394-6413` |
| per-build "automated workers may build" lists, player and city | `CvUnit::canBuild` `CvUnit.cpp:11148-11157` (`CvPlayer::isAutomatedCanBuild` `CvPlayer.cpp:26577`, `CvCity::isAutomatedCanBuild` `CvCity.cpp:21964`). Pre-existing quirk: the city list is read from the UNIT's current plot (`plot()->getWorkingCity()`, `:11154`), not the target plot. |
| `PLAYEROPTION_SAFE_AUTOMATION` = "Workers leave old improvements" (`CIV4PlayerOptionInfos.xml:77-80`, default 0) | tested at `CvUnitAI.cpp:1393` (`AI_bestCityBuild`), `:20713` (`AI_improveLocalPlot`), `:20963` (`AI_irrigateTerritory`), `:21286` (`AI_improveBonus`), `CvCityAI.cpp:7200` (`AI_totalBestBuildValue`, airlift target), `CvSelectionGroup.cpp:3881-3896` (`groupBuild`, at execution: an AI-controlled group does not build over an existing non-ruins improvement unless it gives the plot's bonus, and only when the new improvement has a pillage link), `CvWorkerService.cpp:44` (unused) |
| `PLAYEROPTION_LEAVE_FORESTS` | `CvCityAI.cpp:10164, 10197`; `CvUnitAI.cpp:20946, 20995-21000` (irrigate), `:21059` (dead forts), `:21188, 21308` (sea bonus); `CvWorkerService.cpp:43` (unused) |

### A.6 Improvement upgrades and the AI's choice among alternatives

- `CvPlot::doTurn` upgrades only the primary, only if worked or the improvement upgrades by fortified units
  (`CvPlot.cpp:644-656`).
- `CvPlot::doImprovementUpgrade(eType)` (`CvPlot.cpp:863-990`): one progress counter and one hash per plot
  (`m_iImprovementUpgradeHash`, `:929-933`); main upgrade plus alternatives (`:876-902`; NOTE the loops read
  `getImprovementType()` (`:888, 890, 969, 971`) instead of `eType` - identical today, wrong for any other layer); human gets
  `upgradePlotPopup(getImprovementType(), x, y)` (`:941`, `CvPlayer.cpp:30470`); AI compares
  `CvCityAI::AI_getImprovementValue` of current vs each candidate (`:943-987`).
- `CvCityAI::AI_getImprovementValue` (`CvCityAI.cpp:7778-7898`, comment "Only used for improvement upgrading", callers only
  `CvPlot.cpp:957, 962, 976` and debug text `CvGameTextMgr.cpp:8270-8283`): improvement valued alone; bonus rule at
  `:7799-7809` ("candidate connects the bonus -> x50; current primary connects it and candidate does not -> 0"); military
  value; final-upgrade yield blend; happiness, health, free specialists, leader weights.
- `canHaveImprovement(..., bUpgradeCheck)` refuses an upgrade that would lose bonus access, judged on the primary
  (`CvPlot.cpp:2913-2920`).

### A.7 Routes as far as they read improvements

- `AI_routeTerritory(bImprovementOnly)` (`CvUnitAI.cpp:22108-22181`): whole map, owned plots, `CvPlayer::getBestRoute`
  per plot (`:22131`), with `bImprovementOnly` only plots whose PRIMARY has a route yield bonus for that route
  (`:22139-22155`); one path search per qualifying plot (`:22159`). Profiled in round 3 (perf_notes: 85 % of worker time
  before the Python prefilter).
- `CvPlayer::getBestRoute` / `getBestRouteInternal` / `calculatePlotRouteYieldDifference` (`CvPlayer.cpp:7771-7889`): the
  yield difference uses the primary's `getRouteYieldChanges` only (`:7798-7823`).
- `AI_betterPlotBuild` (`CvUnitAI.cpp:21854-21995`) weighs route builds by the BUILD's improvement route yields (`:21946-21954`).
- `AI_connectBonus` / `AI_workerMove :2176-2188` / `AI_improveBonus :21498`: "is the bonus provided" read from the primary.
- `CvPlot::getYieldWithBuild` route branch (`CvPlot.cpp:11975-11990`): primary only.

### A.8 How the city values a tile for its citizens

- Citizen choice: `AI_addBestCitizen` (`CvCityAI.cpp:8767-8862`) -> `AI_plotValue` (`:9904-9986`) -> `AI_yieldValue`
  (`:9219`, LRU cache keyed on the yield triple, layer-neutral) over `pPlot->getYield()`. Also `AI_assignWorkingPlots`
  (`:348`), `AI_juggleCitizens` (`:8978`), `AI_removeWorstCitizen` (`:8866`).
- `AI_plotValue` adds two primary-only look-aheads: the final-upgrade yield blend (`:9928-9952`) and +35 per discoverable
  bonus / +200 minus upgrade time left (`:9963-9984`).
- Tile counts that steer growth, emphasis and worker demand, all with an inline "yields after the targeted build" =
  nature + the build's improvement alone: `AI_getGoodTileCount` (`:7293-7376`, inline at `:7348`),
  `AI_countWorkedPoorTiles` (`:7378-7466`, `:7438`), `AI_getYieldMultipliers` (`:7502-7751`, `:7557`); and via
  `getYieldWithBuild`: `AI_getPlotMagicValue` (`:10552-10617`, `:10563`), `AI_updateWorkersNeededHere` (`:11303`).
- Plot yield storage: `CvPlot::updateYield` (`CvPlot.cpp:7979-8015`) recomputes `calculateYield`, pushes the delta into the
  working city (`changePlotYield`, `:8002`) and sets the city's assign-work dirty flag on any change (`:8011`).
  `calculateImprovementYieldChange` (`:8068-8142`) clamps each improvement at minus the nature yield (`:8139-8141`);
  with `bBestRoute` it calls `CvPlayer::getBestRoute(plot)` (`:8096-8103`), which may call `CvPlayer::canBuild` for the
  route build (`CvPlayer.cpp:7762`).

---------------------------------------------------------------------------------------------------------------------------

## B. What must change

### B.0 The design choice forced by the cache: one best build per plot

`m_aeBestBuild` holds ONE build per city plot, and every consumer reads it as such (`AI_bestCityBuild`, `ShouldImproveCity`,
`AI_improveLocalPlot`, workers-needed, the screens in D). Two options:

- (a) **One best build per plot; primary and complementary candidates compete by the value they ADD.** After the winner is
  built, `setImprovementType` (or its layer twin) marks the city stale (`CvPlot.cpp:7432-7447`) and the next refresh (next
  turn at the latest, `CvCityAI.cpp:247`) offers the next layer. A tile gets its layers one per refresh.
- (b) Two arrays (best primary + best complementary). Doubles targets per plot, needs a second worker-target rule
  (`AI_plotTargetMissionAIs` counts groups per plot, not per build), changes every consumer.

**Recommendation: (a).** It keeps the data model, the consumers and the worker-per-plot rule; the cost is that a plot
reaches its full stack over a few turns, which is invisible against build times of 5 to 50 turns. The modmod evidently did
the same ("Existing recommendation rules still decide whether to highlight it", Implementation doc lines 86-89; its
binary is not readable - UNVERIFIED).

### B.1 Build a legal complementary without replacing the primary, judged by added yield

**B.1.1 `CvCityAI::AI_findBestImprovementForPlot` (`CvCityAI.cpp:10111-10237`) - the core change.**

```
// once per plot, before the candidate loop
Layers L = pPlot->layers();                       // primary + up to 2 complementary (core API)
bool bAnyImp = L.count() > 0;                     // was: currentImprovement != NO_IMPROVEMENT  (:10147)
int yLayer[3][NUM_YIELD_TYPES];                   // calculateImprovementYieldChange(layer, y, owner, false, true)
int ySum[NUM_YIELD_TYPES] = sum of yLayer;        // computed ONCE per plot (3 layers x 3 yields)
currentPlotValue = bAnyImp ? CalculateCityPlotValue(ratios, yields, hasBonus, bonusConnectedByAnyLayer) : 0;

for each improvement I, same descending order, same filters (:10172-10212)
    eBuild = fastest legal build (canBuild now carries place / family / land-use tests, C.3)
    R = I.isSecondaryLayer() ? L.sameFamilyComplementary(I)   // upgrade-in-place of a complementary
                             : L.primary();                   // a primary replaces the primary
    for y: newYields[y] = nature(y, bIgnoreFeature) + Y(I, y) + ySum[y] - Y(R, y)
    bConnects = hasBonus && (I.isImprovementBonusTrade(b) || some layer other than R connects b)
    plotValue = max(0, CalculateCityPlotValue(ratios, newYields, hasBonus, bConnects) - currentPlotValue)
    same ">=" rule as :10224
after the loop: if L.contains(newImprovement) -> no build                 // the :10232 stabiliser, over all layers
```

- `GetFastestBuildForImprovementType(..., includeCurrentImprovement)` (`CvWorkerService.cpp:181`) must treat an improvement
  present in ANY layer as "current" (so the stabiliser keeps working for complementary ones).
- With the option OFF, `L` holds only the primary, `ySum - Y(R) = 0`, `bConnects = I connects`, `bAnyImp` = old test:
  the arithmetic is the same as today. Keep the call arguments identical (`false, true`) so the per-improvement clamp
  (`CvPlot.cpp:8139-8141`) gives the same numbers.
- The subtraction must use exactly the same function the core uses to add layer yields into `m_aiYield`; otherwise the
  forecast and the real tile drift. Ask the core map to expose one helper (e.g. `CvPlot::calculateLayerYields(...)`) and
  use it here, in B.5 and in the tooltip (D).
- The bonus flag of the CURRENT value should also be "connected by any layer" (today `bonusIsImproved` from
  `getVisibleBonusState`, primary only and from the human's view - see Q6).

**B.1.2 `AI_bestCityBuild` (`CvUnitAI.cpp:1374-1487`)**: no change for legality (it calls `canBuild` at `:1401`); only the
safe-automation filter moves (B.4).

**B.1.3 `CvWorkerService::ShouldImproveCity` (`CvWorkerService.cpp:13-34`)**: today "a worked plot with NO improvement and a
best build". Change `:22` to `getImprovementType() == NO_IMPROVEMENT || pPlot->isBuildAdditive(eBuild)` (move the build
read before the test). Without this, cities whose plots are all improved never trigger the early `AI_improveCity`
(`CvUnitAI.cpp:2234`) and complementary work is only found through the workers-needed path.

**B.1.4 `AI_improveLocalPlot` (`CvUnitAI.cpp:20697-20815`)**: the bug (`:20715` `getPlotCity`) must be fixed at least for sea
workers, or the AI never builds a water complementary (Sea Mill over Fishing Boats, offshore wind, floating solar, reef
beacons) on a non-bonus plot. Fix = `pCity = pLoopPlot->getWorkingCity()` plus owner check. Recommend fixing it ONLY for
the sea call (`:6750`) via a parameter, because for land workers it would add up to 25 + 49 candidate plots, each with
its own `generatePath` (`:20727`), per worker per turn (C.2, Q5).

**B.1.5 Workers needed (`CvCityAI::AI_updateWorkersNeededHere`, `CvCityAI.cpp:11219-11377`)**: count a worked plot whose best
build is additive like an unimproved worked plot (`:11240-11256`). Without it AI civs do not train workers for layer
work and human automation sends fewer workers to such cities (`AI_nextCityToImprove` only visits cities with
needed > had, `CvUnitAI.cpp:20832-20840`).

**B.1.6 Water and bonus-only paths**: `CvWorkerService::ImproveBonus` skips improved plots (`:62`); if Stage 2 makes a bonus
provider complementary (e.g. Archaeological Site / Fossil Dig Site over a primary, as in the modmod), allow "improved
plot + additive provider build" there. `AI_improveBonus` (sea, `:21263-21289`) likewise.

### B.2 Replace a primary by a better primary and keep counting the complementary ones

Covered by B.1.1 (`R = primary`, the kept complementary yields stay in `ySum`). Two more places:

- If the new primary's build removes the plot's feature, a kept complementary that depends on the feature would be lost.
  The AI must not plan that silently. Recommend a CORE legality rule (Q4): a build is illegal if it would remove a feature
  that a kept layer requires (`isRequiresFeature`, or valid only through `getFeatureMakesValid`). Then the AI needs nothing.
- `AI_betterPlotBuild` (`CvUnitAI.cpp:21854`): its `bClearFeature` swap (`:21880-21888`) can put a pure feature-removing
  build in front of a complementary build. Apply the same core rule to the swapped build (it goes through `canBuild`,
  `:21927`, so the core rule covers it).

### B.3 Refusals

- Legality lives in `CvPlot::canBuild` (`CvPlot.cpp:3231-3456`), reached by every AI path through `CvPlayer::canBuild`
  (`CvPlayer.cpp:7630`) and `CvUnit::canBuild` (`CvUnit.cpp:11141`). Put the place, family and land-use tests there (C.3),
  next to the existing "same improvement" test (`:3331-3337`, which must cover all layers). Then: Farm on a solar tile ->
  illegal for every AI path; Vertical Farm replacing a Farm under a wind turbine -> legal (the turbine carries no mark).
- The test is against the KEPT layers: for a primary candidate the complementary ones; for a complementary candidate the
  primary and the other complementary unless it is the same family (being replaced).
- Should the AI ever REMOVE a complementary to make a better primary legal (pull the solar park to plant a farm)?
  **Recommend NO for `rebuilt8`.** Reasons: (1) there is no removal build today to reuse, it would need a new action and AI
  value for it; (2) food weights move every turn (`AI_getYieldMultipliers`), so "solar vs farm" would flip back and
  forth - oscillation that costs worker turns; (3) the user's rule reads as a land-use choice, not a cycle. The human can
  still decide it by hand. Revisit only with a hysteresis (gain above, say, 50 % and a minimum) if game tests show tiles
  stuck in a bad choice.

### B.4 "Leave old improvements" (`PLAYEROPTION_SAFE_AUTOMATION`)

New rule: **a build is safe if it replaces nothing.** Define in the core (O(1)):

```
bool CvPlot::isBuildAdditive(BuildTypes eBuild) const
    I = build's improvement
    return I != NO_IMPROVEMENT && option on && I.isSecondaryLayer()
        && no complementary of I's family on the plot     // building over a same-family member REPLACES it
        && complementary count < MAX_COMPLEMENTARY_IMPROVEMENTS
        && build does not remove a feature that a kept layer needs (Q4)
```

Then each safe-automation site becomes "plot unimproved OR ruins OR the build is additive":

| site | change |
|---|---|
| `AI_bestCityBuild` `CvUnitAI.cpp:1392-1393` | move the safe test after the build is read (`:1399`): `if (bSafe && !(unimproved or ruins) && !isBuildAdditive(eBuild)) continue;` |
| `AI_improveLocalPlot` `:20712-20713` | same, after `bestBuildForCurrentCity` (`:20720`) |
| `AI_irrigateTerritory` `:20962-20963` | allow a plot with a primary when the chosen irrigation build is additive (a complementary well beside a farm / mine) |
| `AI_improveBonus` `:21286-21289` | allow when `eBestTempBuild` is additive |
| `AI_totalBestBuildValue` `CvCityAI.cpp:7196-7204` | count plots whose best build is additive |
| `CvSelectionGroup::groupBuild` `CvSelectionGroup.cpp:3881-3896` | skip the refusal when `isBuildAdditive(eBuild)` |

Same-family "upgrade by building" (Windmill -> Wind Turbine by hand) counts as replacing: forbidden under the option,
like replacing any old improvement today (recommendation; Q3). Natural upgrades over time are not builds and are unaffected.

### B.5 Citizen assignment and the caches see summed yields

- `getYield()` is the core's job (sum all layers into `m_aiYield`); everything reading it (`AI_plotValue`, `AI_yieldValue`,
  `AI_potentialPlot`, `AI_countGoodTiles`, `AI_getPlotMagicValue` else-branch, `AI_updateWorkersNeededHere :11264`,
  emphasis `CvCityAI.cpp:8306-8327`) then sees the sum with no AI change.
- `updateYield` already sets assign-work dirty on any change (`CvPlot.cpp:8007-8012`). The complementary setter must run
  the same tail as `setImprovementType` (`CvPlot.cpp:7429-7483`): `updateYield`, best-build stale for every city in range
  (`:7432-7447`), feature happiness / improvement health, free-specialist dirty (`:7473-7481`),
  `setImprovementCurrentValue`. Ask the core map to route both setters through one post-change function.
- Replace the inline "yields after build" forecasts with ONE layer-aware helper, e.g.
  `CvPlot::getYieldsAfterBuild(eBuild, ePlayer, bWithUpgrade, int* aiOut)` = nature (feature removed if the build removes
  it) + kept layers + the build's improvement (upgraded if asked):
  `AI_getGoodTileCount :7346-7349`, `AI_countWorkedPoorTiles :7436-7439`, `AI_getYieldMultipliers :7555-7558`,
  `CvPlot::getYieldWithBuild :11928-11994` (used by `AI_getPlotMagicValue :10563`, `AI_updateWorkersNeededHere :11303`).
  With the option off it must return today's numbers (same calls, same arguments).
- `AI_plotValue` (`CvCityAI.cpp:9904-9986`): run the final-upgrade blend (`:9928-9952`) over every layer that upgrades
  (sum of deltas), and the discover / +200 terms (`:9963-9984`) per layer. `AI_getPlotMagicValue :10570-10587` likewise.
  Cost note in C.2 item 6.
- `getYield` and `plotInfo::yields` are `short` (`PlotInfo.h:21-22`): sums of three improvements stay far below 32,767.

### B.6 Non-yield improvements stay sane

- Watchtowers / radar towers: `bMilitaryStructure` (census lines 647-674) -> skipped by the city best build
  (`CvCityAI.cpp:10178`), and the only routines that would build them (`AI_fortTerritory`, `AI_StrategicForts`) have no
  caller. Making them complementary changes nothing for the AI (it does not build them now either). Recommend no new AI
  watchtower logic in `rebuilt8` (Q8).
- Forts stay primary (guide 4). `ImproveBonus` (fort as bonus provider outside city work) unchanged.
- Groundwater Well (`bCarriesIrrigation`, no yields, census 557-563): inside a city radius its value is 0 (irrigation
  spread is not valued: `AI_checkIrrigationSpread` call commented out, `CvCityAI.cpp:10167`), so the best build never picks
  it - unchanged. Outside work radius `AI_irrigateTerritory` builds it; with B.4 it may add it beside a primary.
- `AI_getImprovementValue` (`CvCityAI.cpp:7778-7898`, upgrades): make the bonus rule (`:7799-7809`) layer-aware: x50 only if
  no kept layer already connects the bonus; "return 0" only if this layer was the only connector. Military, happiness,
  health, specialist terms are per improvement and stay. `doImprovementUpgrade` must use `eType` instead of
  `getImprovementType()` at `CvPlot.cpp:888, 890, 969, 971` once it runs for complementary layers.
- `CvPlot::setImprovementCurrentValue` / `getImprovementCurrentValue` (`CvPlot.cpp:7226-7277`, counter-value in
  `AI_improveBonus :21428`): primary only; acceptable (sea bonus path only), or sum the layers.

### B.7 Pillage choice by AI units

- Pillage removes one layer at a time, newest complementary first (guide 2.7). `AI_pillageValue`
  (`CvUnitAI.cpp:25012-25079`) values the revealed PRIMARY (`:25057-25077`). Change to:
  value = value of the next target layer (core API, revealed to our team: `getRevealedPillageTarget(eTeam)`): its yields
  (`:25061-25066`), its pillage gold (`:25067`), the bonus term (`:25069-25076`) only if no other revealed layer connects
  the bonus; plus a share of the layers that remain behind it (recommend + one third of their summed value, tunable), so
  a stacked plot with a valuable primary is not under-rated because a cheap complementary sits on top.
- Callers that need nothing more: `AI_pillage` (`:18671`), `AI_pillageRange` (`:18821, 18916`), `AI_pillageAroundCity`
  (`:17536`), `AI_AutomatedPillage` (`:26670`), `:19175, 23697, 23704, 25975`. They all gate on
  `CvSelectionGroup::canPillage` -> `CvUnit::canPillage` (`CvUnit.cpp:8742-8790`), which today requires a primary or a
  route (`:8770-8776`): the core must extend it to complementary layers, or plots with only a complementary are never
  pillaged.
- **Python port required** (not optional): `CvUnit::pillage` calls `doPillageGold` (`CvUnit.cpp:8840`); our
  `CvGameUtils.py:173` reads `GC.getImprovementInfo(CyPlot.getImprovementType())`. On a plot with only a complementary that
  is index -1 -> Python error. The modmod's diff changes exactly this line to `CyPlot.getPillageImprovementType()`
  (`modmod_diffs\Assets__Python__CvGameUtils.py.modmod.diff`): port it with the DLL getter. The pillage messages in
  `CvUnit::pillage` (`:8861, 8877, 8884, 8896, 8917, 8941`) also name `getImprovementType()`: core.
- Other primary-only readers on the AI side, lower priority: `AI_InfiltratorMove :10759`, `AI_RbombardPlot :25954`,
  `AI_nukeValue :25118`, `AI_nukeRange :24056`, espionage destroy-improvement value `CvPlayerAI.cpp:15927`.

---------------------------------------------------------------------------------------------------------------------------

## C. Speed

### C.1 Ground rules carried over from rounds 3 and 4

- `CvPlot::canBuildFromPython` short-circuit (`CvPlot.cpp:3151-3189`, patch 3) answers -1 without Python for every build that
  is not `BUILD_BONUS_*` or on a plot with a bonus / water. It is tied to `CvGameUtils.canBuild` (`CvGameUtils.py:30-50`,
  read today: unchanged). The modmod's Python changes do not touch `canBuild` (its CvGameUtils diff is the pillage line
  only). Rule for round 10: **no new Python callback in the build-legality path, and no change to `CvGameUtils.canBuild`.**
- "Reducing the NUMBER of path searches is never result-neutral" (perf_notes, round 4 note). Increasing it is not either.
  With the option OFF the count and order of `generatePath` calls in every worker routine must stay as in `rebuilt7g`.

### C.2 Loops that multiply, and what layers add

| # | loop | today's shape | added by layers |
|---|---|---|---|
| 1 | `CvCityAI::AI_updateBestBuild` -> `AI_findBestImprovementForPlot` (`CvCityAI.cpp:7958-7976, 10172-10231`) | stale cities (~all, every turn) x plots (21) x improvement infos (all, ~320 + new) x [`canBuildImprovement` (builds of the improvement) + `GetFastestBuild...` (builds x `CvPlayer::canBuild` -> `CvPlot::canBuild`)] + per legal candidate 3 x `calculateImprovementYieldChange(..., bBestRoute)` -> `getBestRoute` -> possibly `canBuild(route)` | per plot ONCE: up to 3 layers x 3 yields; per candidate: O(1) tests in `canBuild` and 3 adds. The candidate set grows only by the new complementary Types (content growth, same as any round adding improvements); improved plots were already evaluated every refresh |
| 2 | `AI_bestCityBuild` (`CvUnitAI.cpp:1386-1473`), via `AI_improveCity` (up to 3 calls in `AI_workerMove`) and `AI_nextCityToImprove` (EVERY city needing workers, `:20828-20880`) | per call: 2 passes x 21 plots, `canBuild` per value-beating plot, 1 path search (pass 0) or one per value-beating plot (pass 1), plus 1 path in `AI_nextCityToImprove` per city | no extra per-call cost; but every plot that gets a positive best build AGAIN (improved plot + free complementary place) makes cities "need workers" and makes these calls find work -> more path searches and more missions. **This is the main time risk** |
| 3 | `AI_improveLocalPlot` (`:20710-20760`) | dead today: costs only the rect scan | if fixed for land workers: up to 25 + 49 plots x (`canBuild` + `generatePath`) per worker per turn. Recommend sea-only (B.1.4) |
| 4 | `AI_irrigateTerritory` (`:20954-21023`) | whole map (21,600) -> owned unworked plots x ALL build infos (`:20973`) `canBuild` + path per qualifying plot | B.4 makes plots with a primary eligible -> more x all-builds loops. Offset: precompute the irrigation-carrying build list once (C.4) |
| 5 | `AI_improveBonus` (sea, `:21202-21517`) | whole map x bonus plots x ALL builds (`:21300`) | small; same precompute possible |
| 6 | citizen assignment `AI_plotValue` (`CvCityAI.cpp:9904`) per candidate plot per `AI_addBestCitizen` | primary final-upgrade blend: 2 x 3 `calculateImprovementYieldChange` (no route search: `bBestRoute` false) | x (1 + upgrading complementary layers). Citizen assignment was 21 % of the turn before round 1 (perf_notes). Option: cache per plot "summed final-upgrade delta", invalidated by the layer setter and tech change |
| 7 | `AI_routeTerritory` (`CvUnitAI.cpp:22120-22170`) | whole map x owned plots: `getBestRoute`, primary route-yield check, path per qualifying plot | route-yield check over up to 3 layers (9 reads); more qualifying plots only if new complementary Types carry route yields (decide in Stage 2; recommend none) |
| 8 | `CvPlayer::calculatePlotRouteYieldDifference` (`CvPlayer.cpp:7798-7823`) | primary | up to 3 layers |
| 9 | `CvPlot::canBuild` (`CvPlot.cpp:3231`) - the leaf under all of the above | | must stay O(1) per call (C.3) |

### C.3 O(1) legality

Precompute in `CvImprovementInfo` (post-load: `CvImprovementInfo::doPostLoadCaching`, `CvImprovementInfo.cpp:1160-1169`,
already the place where `m_improvementBuildTypes` is filled; the family needs a pass over all infos, so a global
post-load step after all `doPostLoadCaching` calls - core decides where):

- `bool isSecondaryLayer()` - XML `bSecondaryLayer` AND the game option (read the option once per game into a global flag;
  do not call `isOption` in the hot path).
- `short getFamily()` - union of upgrade (`getImprovementUpgrade`), pillage (`getImprovementPillage`) and alternative
  upgrade links (`getAlternativeImprovementUpgradeType`), computed once (union-find over ~320 infos).
- `uint32 getLandUseMarks()`, `uint32 getRefusedMarks()` - bit masks from the two new tags (4 marks in version 0; a 32-bit
  mask leaves room).

Test in `CvPlot::canBuild`, after `canHaveImprovement` (`:3311`) and before the `bTestVisible` block (`:3339`):

```
I = info of eImprovement; kept = layers of the plot minus the one I would replace (primary, or same-family complementary)
if any layer == eImprovement: return false                      // extends :3331-3337
if I.isSecondaryLayer() && no same-family member && compCount == MAX: return false
keptMarks = OR of kept[i].getLandUseMarks(); keptRef = OR of kept[i].getRefusedMarks()   // <= 3 reads
if ((I.getRefusedMarks() & keptMarks) | (I.getLandUseMarks() & keptRef)) return false
```

At most three info reads and four AND/OR per call; no loop over improvements or builds. Whether the place / mark tests run
under `bTestVisible` is a screens choice (D.2). The neighbour scans that read `getImprovementType()` of OTHER plots
(`getUniqueRange` `:3318-3329`, river-side `canHaveImprovement :3053`) are rare improvements; let them check all layers.

Also keep: `isBonusPlacingBuild` pattern (`CvPlot.cpp:3151-3166`, a static per-build flag vector) is the house pattern for
any further per-build precomputation.

### C.4 Result-identical savings to pay for the layers (all verifiable with `verify_dll.py`, option OFF)

1. **Hoist the best route out of the candidate loop.** In `AI_findBestImprovementForPlot` every candidate makes three
   `calculateImprovementYieldChange(..., bBestRoute=true)` calls (`:10218`); each asks `CvPlayer::getBestRoute(plot)`
   (`CvPlot.cpp:8100`), whose answer does not depend on the candidate (`CvPlayer.cpp:7771-7794`; gold does not change in
   the loop). Compute it once per plot and pass the route explicitly (new overload). Saves (3 x legal candidates - 1)
   `getBestRoute` calls per plot. Caveat: when the plot already has the best route, `isRouteValid` skips `canBuild`
   (`CvPlayer.cpp:7762`), so in a fully roaded empire the saving is smaller. UNMEASURED.
2. Precomputed build lists for `AI_irrigateTerritory` (irrigation-carrying builds) and `AI_improveBonus` (builds with an
   improvement) instead of looping all build infos; keep ascending order and the same tie rule.
3. Per-plot layer yields computed once (B.1.1) instead of per candidate.

### C.5 What must NOT change (silent result changes)

- Option OFF: all of section B must reduce to today's arithmetic and today's call sequence (same `generatePath` count and
  order, same RNG draws, same descending improvement loop and `>=` tie rule at `CvCityAI.cpp:10224`). Acceptance:
  `verify_dll.py rebuilt8` with the option OFF must pass in full against `rebuilt7g` (it compares city / player digests and
  60 + 50 fixed-seed turns; perf_notes "How equivalence was checked").
- Do not "fix" pre-existing quirks inside the layer patch (the active-team bonus view, the unit-plot city automation list,
  dead `pBestBonusPlot`, dead land `AI_improveLocalPlot`): each fix changes results and must be its own labelled patch
  with its own measurement (Q5, Q6).
- No new `isOption` / `getInfoTypeForString` / Python calls in `canBuild` or in the candidate loop.

---------------------------------------------------------------------------------------------------------------------------

## D. The human side (hand-over to the screens batch `GU`)

### D.1 Where the build buttons come from

`Assets\Python\Screens\CvMainInterface.py:2158-2160` asks `CyInterface.canHandleAction(iType, False)` and
`CyUnit.isActionRecommended(iType)` per action:

- `CvGame::canHandleAction` (`CvGameInterface.cpp:1307`) -> `CvSelectionGroup::canStartMission(MISSION_BUILD, eBuild, ...)`
  (`CvSelectionGroup.cpp:636`, build case `:1000-1007`) -> `CvUnit::canBuild(pPlot, eBuild, bTestVisible &&
  !MODDEROPTION_HIDE_UNAVAILBLE_BUILDS)` (`CvUnit.cpp:11141-11171`) -> `CvPlayer::canBuild` (`CvPlayer.cpp:7630-7715`) ->
  `CvPlot::canBuild` (`CvPlot.cpp:3231-3456`) -> `canHaveImprovement` (`:2874-3066`).
- A complementary build therefore appears as an ordinary build button; no new action type is needed.

### D.2 Visible-but-refused builds

`canBuild` skips the culture-border tests when `bTestVisible` (`CvPlot.cpp:3339`), which is what makes a button show greyed
with a reason in the tooltip. Recommend the same for the layer tests: run place / family / land-use tests only when
`!bTestVisible`, so the player SEES "Solar Park" greyed on a farm tile and the tooltip says why (D.3). The AI always calls
with `bTestVisible = false` (`GetFastestBuild...` `CvWorkerService.cpp:181`; `CvUnit::canBuild` default), so AI legality is
unaffected by this choice.

### D.3 DLL functions that feed buttons, highlights and tooltips (all need layer awareness)

| function | what to change |
|---|---|
| `CvDLLWidgetData::parseActionHelp`, build branch (`CvDLLWidgetData.cpp:2682-3180`) | yield delta subtracts the PRIMARY (`:2710-2715`): subtract only the replaced layer (none for an additive build); "will destroy X" (`:2952-2959`): name the replaced layer, or say which improvements are KEPT; in the `!bValid` block (`:2771+`) add the refusal reason ("Solar Park cannot share a tile with Farm (cropland)"), the full-places reason and the family reason; bonus line (`:3121-3135`) should not claim "provides bonus" when another layer already does |
| `CvUnit::isActionRecommended`, build branch (`CvUnit.cpp:4979-5063`) | recommends only when the plot has NO improvement (`:4992`); add: or the build is additive (then the same "city wants it / provides bonus / irrigates / gives yields" tests) |
| `CvGame::updateColoredPlots` worker recommendations (`CvGameInterface.cpp:557-584`) | uses `AI_bestCityBuild`; inherits B.4 automatically |
| `CvGame::updateColoredPlots` city plot status circles (`CvGameInterface.cpp:189-405`) | an improved plot whose best build is an additive complementary is drawn "fully improved" today (`:249-293`: improvement-type best builds are not counted on improved plots). Add that case to `bCanBeImproved` |
| debug red circles (`CvGameInterface.cpp:66-83`) | "best build differs from the improvement" should compare with all layers |
| `CvGameTextMgr::setPlotHelp` (`CvGameTextMgr.cpp:7778`; debug best build `:8293-8297`; commented recommended-build block `:9372-9400`) | hover lists all layers (core / screens); debug line fine |
| upgrade-choice popup `CvPlayer::upgradePlotPopup(eImprovement, x, y)` (`CvPlayer.cpp:30470`, called `CvPlot.cpp:941`) | needs the layer, for alternative upgrades of complementary improvements |
| pillage action help (UNVERIFIED location; not read) | name the layer the pillage will remove |

### D.4 Python API wanted (screens and our scenario tools)

Read, as far as I could find: `CyCity` exposes only `AI_countBestBuilds` (`CvPythonCityLoader.cpp:247`); `CyPlot` exposes
`canBuild` (`CvPythonPlotLoader.cpp:31`) and `getImprovementType` (`:104`); `CyUnit.isActionRecommended`
(`CvPythonUnitLoader.cpp:15`). For the tests in E add: `CyCity.AI_getBestBuild(iPlotIndex)`,
`CyCity.AI_getBestBuildValue(iPlotIndex)`, `CyCity.AI_getWorkersNeeded()` (UNVERIFIED whether some exist under another
name), plus the core's layer getters on `CyPlot` (`getComplementaryImprovement(i)`, `getPillageImprovementType()`,
`isBuildAdditive(eBuild)`).

Speed caution for the screens batch: the modmod hooks `MultipleImprovements.updateHelpState(self)` into
`CvMainInterface.updateScreen`, which runs every 250 ms (`modmod_diffs\...CvMainInterface.py.modmod.diff`, hunk at line
1204). Anything ported there must be cheap.

---------------------------------------------------------------------------------------------------------------------------

## E. Test plan (for later game runs; others run them)

Instrumentation first (DLL log lines or Python event handlers, so counts come from the game, not from pictures):
- `improvementBuilt` / `improvementDestroyed` already reach Python (`CvPlot.cpp:7463-7471`); the layer setter must fire them
  too, with the layer. Log per event: turn, plot, owner, build, layer, layers before -> after.
- Per turn per player: tiles with primary only / primary + 1 / primary + 2 / complementary only; best builds by kind
  (primary replacement / additive / upgrade-by-build); worker missions pushed per routine; `generatePath` calls (the bench
  hook already counts paths for `ctl:unitfp`, perf_notes round 3 - UNVERIFIED that it counts calls).

| test | set-up | pass if |
|---|---|---|
| E1 additive build, AI (B1) | prepared map: 1 AI civ, 8 cities, every worked land tile with Farm or Mine, techs for windmill / wind turbine / solar ladder; autoplay 20 turns | complementary count rises; ZERO events "primary removed or replaced while the completed build was complementary"; best-build value of an additive build = V(after) - V(before) within rounding (log both) |
| E2 additive build, automated human workers, safe automation ON (B4) | same map, human civ, all workers on `AUTOMATE_BUILD`, option "Workers leave old improvements" on | zero primaries replaced, zero same-family replacements by build; complementaries added > 0 |
| E3 same, safe automation OFF | | complementaries added; each primary replacement has positive added value in the log |
| E4 refusal (B3) | farms + mines + one desert band; solar tech | no solar on any farm / pasture / woodland tile at any time; no Farm built on a solar tile; a Vertical Farm replacing a Farm under a turbine keeps the turbine |
| E5 primary replacement keeps layers (B2) | Mine + Wind Turbine tiles; enable a better primary | after replacement the turbine is still there and the tile's summed yield equals nature + new primary + turbine |
| E6 citizens and caches (B5) | city with two otherwise equal unworked tiles; add a complementary to one by WorldBuilder / script | next assignment works the layered tile; `getYield` = nature + sum of layers; the plot's best build changes the same turn (stale marking) |
| E7 non-yield (B6) | wells outside work radius next to primaries; bonus plots outside radius; watchtowers | wells added beside primaries (option ON) without replacing them; forts on bonus plots as before; watchtower counts unchanged vs option OFF |
| E8 pillage (B7) | enemy stack on `AUTOMATE_PILLAGE` and AI attackers vs layered tiles | each pillage removes the newest complementary first; plots with only a complementary are pillaged; `PythonErr.log` has no `doPillageGold` error |
| E9 sea (B1.4) | coastal cities with Fishing Boats, Modern Workboats | Sea Mill / tidal / beacon added over Fishing Boats on non-bonus water by AI and automated workboats |
| E10 oscillation | E1 map, 60 turns | no plot whose layer set changes more than twice; no build started and abandoned on the same plot more than twice |
| E11 option-OFF parity | `verify_dll.py rebuilt8` with the option OFF | ALL CHECKS PASSED (identical digests to `rebuilt7g`) |
| E12 speed | a NEW late-era game (see Q7) with 100+ automated workers and 150+ cities; mirrored series `rebuilt7g`, `rebuilt8` OFF, `rebuilt8` ON, ON, OFF, `rebuilt7g`, quiet PC | `rebuilt8` OFF = `rebuilt7g` within noise; `rebuilt8` ON not slower in the "block after the empire's turn processing" (perf_notes metric); profile shares of `AI_updateBestBuild`, `CvPlot::canBuild`, `generatePath` reported |

---------------------------------------------------------------------------------------------------------------------------

## F. Risks (ranked) and open questions

### Risks

1. **More work found -> more path searches.** Every improved plot with a free complementary place becomes a work target
   again; with 100+ automated workers and `AI_nextCityToImprove` visiting every city that needs workers, path searches and
   missions rise. Could break the "not slower than `rebuilt7g`" rule even with perfect O(1) legality. Mitigation: C.4
   savings, sea-only local-plot fix, measure E12; if needed, bound `AI_nextCityToImprove` the way patch 4 bounded
   `AI_returnToBorders` (needs the player's consent: behaviour change).
2. **Forecasts that drop the primary.** Any of the inline "nature + candidate" sites left unpatched (`CvCityAI.cpp:7348,
   7438, 7557`, `getYieldWithBuild`) makes cities misjudge growth and worker demand once layers exist. One helper, used
   everywhere (B.5).
3. **Python error on pillage** of complementary-only plots (`CvGameUtils.py:173`) until the getter and the port land
   together (B.7).
4. **No baseline for the speed rule**: old saves will not load in `rebuilt8` (guide 2.9) - the round-3 worker scenario runs
   on the player's save (perf_notes). Q7.
5. **Oscillation** between primaries as layers change the food / production balance. The `:10232` stabiliser must cover all
   layers; no AI removal of complementaries (B.3).
6. **Feature removal by a complementary build** silently invalidating the primary (or the other way round) unless the core
   rule Q4 exists.
7. **Pre-existing AI view of bonuses uses the human's revealed state** (`getVisibleBonusState`, `CvPlot.cpp:11826-11849`):
   with layers the same function must answer "connected by any layer" for drawing; the AI should not share it. Q6.
8. **Safe-automation semantics misunderstood** by the player (they may expect "never touch tiles that have something").
   Text in the option's help (screens / text batch).

### Open questions for the coordinator (with my recommendation)

- **Q1 Best-build data model.** One per plot, primary and complementary competing by added value (B.0 (a)).
  Recommend: yes.
- **Q2 May the AI remove a complementary to make a better primary legal?** Recommend: no in `rebuilt8` (B.3).
- **Q3 "Leave old improvements" and same-family builds.** Recommend: additive builds allowed; building over a same-family
  member (upgrade by build) counts as replacing -> not allowed under the option.
- **Q4 Feature removal by builds on layered tiles.** Recommend a core legality rule: a build that would remove a feature a
  kept layer requires is illegal. (Core map to confirm feasibility.)
- **Q5 Fix the dead `AI_improveLocalPlot`.** Recommend: fix for sea workers only (needed for every water complementary);
  leave land as is (cost, C.2 #3). It is a behaviour change: separate labelled patch, measured.
- **Q6 AI bonus view.** Recommend: the AI uses an owner-perspective "bonus connected by any layer" instead of
  `getVisibleBonusState` - as a SEPARATE labelled patch (it changes AI results even with the option off, so it cannot be
  part of the option-OFF parity build; build it after E11 passes, or drop it).
- **Q7 Speed baseline.** Recommend: build a reusable late-era test game (fixed seed, AI autoplay to the Modern era on
  `rebuilt7g`, then save) - but that save will not load in `rebuilt8` either. Unless the core keeps a loader for old saves
  (option OFF), the only fair comparison is a fixed-seed NEW game run from turn 0 on both DLLs for N turns with
  automated workers handed to the human. Core map / coordinator to decide; this decides whether "not slower" can be shown.
- **Q8 AI-built watchtowers as complementary.** Recommend: not in `rebuilt8` (AI builds none today; balance work).
- **Q9 Workers-needed count.** Recommend: worked plots with an additive best build count like unimproved worked plots
  (B.1.5).
- **Q10 Speed offsets (C.4).** Recommend: apply 1-3, they are result-identical; prove with E11.
