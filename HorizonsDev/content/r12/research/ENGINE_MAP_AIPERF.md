# ENGINE MAP - turn time and AI gaps (round 12 "Worldwright", research agent `r12-aiperf`, 2026-12-01)

Read-only research for the section "Paying back" of `content\ROUND12_GUIDE.md`. Written section by section as I
went. Source = `HZ\engine\c2c\Sources` (the working tree of the installed `rebuilt14`; every line quoted below was
read there). Helpers and their outputs: `HZ\content\r12\research\_work_aiperf\` (`encl.py` enclosing function of a
line, `loops.py` -> `loops.txt` every loop over all info types in the simulation sources, `census.py` ->
`census.txt` info counts and event-trigger shapes, `census_bld.py` -> `census_bld.txt` building graph and tag use).
Nothing was built, run in the game or changed outside that folder.

## 0. Facts first - three corrections to the brief

1. **The food overflow is FIXED already.** `CvCity::getFoodConsumedByPopulation` (CvCity.cpp 6016-6022) computes
   the product in 64 bits and clamps at MAX_INT, comment "Horizons round 8 (2026-11)"; the patch is
   `engine\apply_patches7.py` item F1 (in every engine since `rebuilt7`). The README's "Known engine limit, NOT
   fixed" paragraph (`HZ\README.md` 428-433) is stale - only the README needs a line, not the next build.
2. **"35 player cities" is the whole game, not the player.** The timing runs' own state lines
   (`bench\out\r11t_a2_p1\bench.log`, "R11T PLAYER start"): the player has **16 cities**, 51 units, 1,317
   buildings, 136 of 1,462 technologies; the 14 AI civilizations have **1 city each (Dido 3)**, 8-40 units each;
   the NPCs hold most units: Green Man beasts 401, predators 547, prey 489, insectoid barbarians 6, Neanderthals 36,
   barbarians 86 (1,930 units in all). Per-city work is therefore 35 cities, per-unit work is ~1,600 NPC units.
3. **The measured +1 s was taken with the PLAYER'S OWN 16 CITIES RUN BY THE AI.** TIMING_R11 runs P with
   `scn_keepauto=1` ("AUTOPLAY set for player 0" in the log). Under autoplay `m_bHuman` is false
(`CvPlayer::updateHuman`, CvPlayer.cpp 3270-3273: `!m_bDisableHuman && ...`), so the player's cities choose their own
   production (`CvCity::doProduction`, CvCity.cpp 16335: `if (!isHuman() || isProductionAutomated())`), promote,
   upgrade and value buildings like an AI. In the real game a human player's 16 cities skip AI production choice
   unless their production is automated. So part of the "+1 s from round 11" may be a bench artifact; the part the
   player really pays is the AI civilizations' (19 cities) and the NPCs'. No profile of the turn-1500 save exists
   (all profiles are turn 905-909 of the same game, when it had 3 player cities): **the first step of any
   rebuilt15 work is one sampled profile of the P scenario, once with autoplay and once without** (recipe in 1.6).

Also: the older profile `savetools\turnprof\profile_p49_r11.txt` is ~50 % `python24.dll` under
`CvDllPythonEvents::reportBeginPlayerTurn`. That is the bench hook's own busy-wait (`spinat` / `spinsec`,
`Assets\Python\Contrib\HorizonsBench.py` 965-975, "keep the main thread busy ... a profiler started on the SPIN line
then samples exactly what follows"), not game work. Read that profile as ~3.5 s of real samples. Its call tree
also shows `doDelayedDeath -> setTurnActive` and `isPromotionValid -> GetValue -> AI_...Move` chains: stale stack
frames (already noted in memory for the turn-906 profile); only the `CvGame::updateTimers -> ... ->
doDelayedDeath` branch is real.

## 1. PART 1 - Why more content costs turn time

### 1.1 Size of the info tables now (census of the live XML, `_work_aiperf\census.txt`)

| info | count | | info | count |
|---|---|---|---|---|
| buildings | 7,829 | | promotions | 1,376 |
| units | 2,456 | | promotion lines | 361 |
| technologies | 1,462 | | event triggers / events | 1,041 / 2,368 |
| bonuses | 997 | | spawn infos | 307 |
| civics | 366 | | builds / improvements | 378 / 340 |

(Distinct Types in `Assets\XML` + `Assets\Modules`; the engine's own counts in the timing log are 1,462 techs,
7,760 buildings, 2,415 units - a few dozen Types are dead or merged.) Building graph (`census_bld.txt`): 2,296
buildings are named in another building's PrereqInCityBuildings / PrereqOrBuildings (= `EnablesOtherBuildings`,
CvBuildingInfo.cpp 1451-1488), 646 of them in pack files; 247 buildings carry a ConstructCondition; 3,250 carry
PropertyManipulators; 337 carry PrereqAmountBuildings.

### 1.2 The loops whose cost grows with the number of types (inventory)

`loops.txt` lists 387 loops over whole info tables in 210 functions of the simulation sources. Most run at load,
on an event (a tech, a building, a civic change) or in a screen. The ones on the PER-TURN path, by how often they
run:

**A. Per AI city, per production choice - the building valuation (quadratic in content).**
- `CvCity::doProduction` (CvCity.cpp 16332-16343, 16374-16384) calls `CvCityAI::AI_chooseProduction` when the
  queue is empty, when the city builds a process (wealth / research - EVERY turn for such a city), or when
  `AI_isChooseProductionDirty()` and the current item is not a unit. `AI_chooseProduction` calls
  `AI_chooseBuilding` from up to 67 sites (CvCityAI.cpp, count of the call), each call ->
  `AI_bestBuildingsThreshold` (4004-4024): a loop over ALL 7,829 buildings (`isBuildingMaxedOut` + the cached
  `canConstruct`), then `AI_scoreBuildingsFromListThreshold` (4045-) over the possible ones.
- **The hot inner loop:** for every possible building that `EnablesOtherBuildings()`, lines 4148-4189 loop over
  ALL 7,829 buildings again: for each one the city lacks, `BoolExpr::evaluateChange` of its ConstructCondition (if
  any, 247 buildings) is evaluated FIRST, then `isPrereqInCityBuilding` / `isPrereqOrBuilding` (linear vector
  scans, CvBuildingInfo.cpp 659-662, 4289-4292). Nothing of this is cached: it is recomputed in every
  `AI_chooseBuilding` call, i.e. many times per production choice. Cost per call ~ (possible enablers) x 7,829 +
  (possible enablers) x 247 BoolExpr evaluations; it grows with the number of buildings AND with the number of
  enablers - round 11's chains (572 buildings, many of them steps of PrereqInCity chains) grow both.
- The same pattern in the valuation cache fill `CvCityAI::CalculateAllBuildingValues` "PreLoop" (12329-12378):
  per enabling constructible building, a loop over all 7,829 with prereq scans and `evaluateChange`, plus
  `canConstructInternal` for every hit. This runs once per city per turn per focus-flag set (the cache
  `cachedBuildingValues` is flushed in `CvCity::doTurn`, CvCity.cpp 1277, and in `setHasBuilding` when an enabler
  is added, 14274-14278). `AI_buildingValueThresholdOriginalUncached` / `CalculateAllBuildingValues` themselves
  contain further per-building loops over bonuses, units (three) and civics (CvCityAI.cpp 4870, 5187, 5353, 5559,
  5926, 5971; 12508, 12831, 12999, 13216, 13539, 13582).
- How often: in the real game for the 19 AI cities (and any human city with automated production); in the
  TIMING_R11 P runs for 35 cities (player under autoplay).
- Cache: the values are cached per city per turn; the enabler scan is not cached at all.

**B. Per player, per queried resource, per turn - resource valuation.**
- `CvPlayerAI::AI_doTurnPre` (CvPlayerAI.cpp 461) calls `AI_updateBonusValue()` (25165-25173) for EVERY player,
  humans and NPCs included (it runs before the `isHumanPlayer()` return at 465): all 997 cached values set to -1.
- The next query of a resource recomputes `AI_baseBonusVal` (8918-~9380): a loop over ALL 2,456 units (era gate,
  `canTrain`, `allUpgradesAvailable` of capital / coastal city, `findPathLength`) and ALL 7,829 buildings
  (`isObsoleteBuilding`, era gate, `findPathLength`, the player's `canConstruct`, bonus / yield / commerce maps),
  then builds (9362). Queried by worker plot valuation, city building values (bonus a building gives), trade
  valuation (`AI_bonusTrade` 9552-9570 has its own unit + building loops), civic values.
- Cost per recompute ~10,300 iterations, mostly cheap rejections; per player per turn x (resources queried that
  turn). `findPathLength` is cached per player and emptied each turn in `CvPlayer::doResearch` (CvPlayer.cpp
  15663-15667); `canConstruct` (player) is cached and emptied per turn (`doUpdateCacheOnTurn`, 24008).

**C. Per city, per turn - flat scans over all buildings (linear, small each).**
- `CvCity::recalculatePopulationgrowthratepercentage` (CvCity.cpp 20132-20146): all 7,829 x `isActiveBuilding`,
  from `CvCity::doTurn` (1318). (Its player twin `CvPlayer::recalculatePopulationgrowthratepercentage`, CvPlayer.cpp
  26701-26721, called in `CvPlayer::doTurn` 3778, is a different sum - the buildings' GLOBAL growth rates - and walks
  all 7,829 once per player, the cities only for the few buildings that have a global value.)
- `CvCity::doPromotion` (20158-20187): all 7,829 x `isActiveBuilding`.
- `CvCity::doAutobuild` (1478-1518): all 7,829 x `isAutoBuild`, `canConstruct` (uncached parameter set) for
  missing autobuilds.
- `CvCity::doTurn` 1462-1466: all 997 bonuses x `hasVicinityBonus` / `hasRawVicinityBonus` (cached by our round-1
  patch, `cacheAllRawVicinityBonuses`), `doVicinityBonus` (21071-21113): 997 bonuses, an all-building loop only on a
  change.
- `isActiveBuilding` (14242-14246) tests `isDisabledBuilding` FIRST - a linear scan of the city's disabled list
  (21147-21151) - and only then the `m_bHasBuildings` array. For a building the city does not have (7,700 of
  7,829) the cheap test would answer at once.
- Cost: ~5 x 7,829 x 35 cities = ~1.4 M iterations per turn - estimated 10-30 ms. Small, but free to remove.

**D. Per player, per research choice - technology valuation.**
- `CvPlayerAI::AI_bestTech` (CvPlayerAI.cpp 3964-, loop 4055) values every technology within the path length (3
  for the AI, 6359) with `AI_techValue`, which calls `AI_techBuildingValue` (loop over all buildings, 5483) and
  `AI_techUnitValue` (all units, 5866) per technology. Cache `m_cachedTechValues` cleared per turn (382-386). Runs
  only when an AI finishes a technology (`AI_chooseResearch`, 475-479) or gets a free one - at Snail speed rare per
  player. `CvTeamAI::AI_techTrade` / `AI_getTechMonopolyValue` (CvTeamAI.cpp 1480-1489, 4545-4692) add unit +
  building loops per traded technology in `AI_doDiplo`. Suspected small at turn 1500.

**E. Per unit, per turn - promotions and upgrades.**
- `CvUnit::doTurn` -> `testPromotionReady` (CvUnit.cpp 1791, 18413-18430): when experience suffices,
  `canAcquirePromotionAny` (19763-19788) walks all 1,376 promotions until one is acquirable. A veteran that has
  nothing left to take pays the full walk every turn.
- `CvPlayerAI::AI_doTurnUnitsPost` (CvPlayerAI.cpp 598-860): every promotion-ready unit -> `CvUnitAI::AI_promote`
  (CvUnitAI.cpp 840-880): all 1,376 promotions x `canPromote` + `AI_promotionValue`; a unit for which no promotion
  has value stays "ready" and pays again next turn. NPC players run pass 3 (`AI_upgrade` for every ready unit,
  724-725, 845) - the upgrade chain only, small.
- Seen in the turn-1500-era profile p49: `isPromotionValid` 2.2 %, `canAcquirePromotion` 0.9 %,
  `AI_promotionValue` 0.9 % inclusive (of ~3.5 s real samples, one NPC phase).

**F. Per player, per turn - event triggers (grows with every round's events).**
- `CvPlayer::doEvents` (CvPlayer.cpp 22614-22710), every non-NPC player every turn: all 1,041 triggers x
  `getEventTriggerWeight` -> `isEventTriggerPossible` (23030-23167, cheap: technology / fired / civic tests first).
  A trigger of weight -1 that passes is `trigger()`ed EVERY turn -> `initTriggeredData` (20911-21360): picks the
  city (`pickTriggerCity`), the plots (21082-21093: a plot-picking trigger WITHOUT bPickCity scans all 40,000 plots
  - 0.72 ms per call on 21,600 plots, memory atlas-bench-findings), the unit, the other player... and only THEN
  asks the trigger's `PythonCanDo` (21337-21343). Census: 439 triggers have weight -1 (419 of them the pack's);
  303 of those have a PythonCanDo (the pack's story pacers answer "not this turn" 47 turns of 48); 10 pack -1
  triggers pick a plot without bPickCity (the round-5 world-race "..._DONE" triggers, gated on their quest event).
- So every round's paced stories add a per-turn cost per player: the pick + one Python call, for every story whose
  technology window is open. Weighted triggers (iWeight > 0) pay `initTriggeredData` only on turns with an event
  roll (`EVENT_PROBABILITY_ROLL_SIDES` vs the era's EventChancePerTurn).

**G. Map- and unit-scaled per-turn work (not content, but where the old profiles put the time).**
- `CvGame::doTurn` (CvGame.cpp 5706-5893): `m_PropertySolver.doTurn()` per map (5734), `doSpawns` per NPC player
  (5760-5766), and every turn "TBVIS": `clearVisibilityCounts` on all plots + `GC.getMap().updateSight(true,
  false)` (5780-5785, comment "a stickytape - can't find where it's skewing visibility counts").
- `CvPlayerAI::AI_doEnemyUnitData` (CvPlayerAI.cpp 25185-25317), every player incl. NPCs, every turn: all 40,000
  plots x visible units, then three loops over all units types (2,456). ~21 players x 40,000 plots.
- `CvSelectionGroup::doDelayedDeath` every frame for every group (1.3).
- `CvUnitAI::AI_safety` per animal in danger (1.3).

### 1.3 Ranking for the player's game (35 cities, 15 civ players, ~1,600 NPC units) - SUSPECTED, not measured

Without a profile of the turn-1500 save every number below is an estimate from the code and the old profiles.

| rank | item | grows with | suspected share of a 9 s P turn | basis |
|---|---|---|---|---|
| 1 | A. enabler scans in AI building choice (`AI_scoreBuildingsFromListThreshold` 4148-4189, `CalculateAllBuildingValues` 12342-12376) | buildings x enablers (quadratic) | 0.3-1.5 s with autoplay, ~half without | the only per-turn loop that is quadratic in buildings and uncached; fits "+1 s in P, ~0 in G / L" (P has the most possible buildings per city); NOT in any old profile because those had 3 AI-run cities |
| 2 | property solver per plot (G) | map plots x 4 properties | 0.5-0.7 s | p49: `callInstantiateGlobalManipulators` 7.5 % + `gatherAndSolve` 3.1 % of 455 samples; memory npc-march-rebuilt11 "0.5 s" |
| 3 | `doDelayedDeath` per frame (G) | groups x frames | 0.2-0.6 s | turn-906: 2.2-2.3 % of a 26 s window under `updateTimers` (the larger root entries are stale frames) |
| 4 | `AI_safety` path searches (G) | animals in danger x reachable plots | 0.3-0.5 s | turn-906 3.7 %, run6 5.2 %, p49 4.4 % inclusive |
| 5 | B. `AI_baseBonusVal` recomputed per turn | (units + buildings) x resources queried x players | 0.1-0.5 s | p49 0.22 % self, turn906 0.17 %, run6 0.26 % self in 1-city AI eras; grows with content linearly |
| 6 | `doSpawns` / `enumSpawnPlots` (G) | spawn infos x plots | 0.2-0.3 s | turn-906 2.4 %, p49 4.0 % incl. (0.28 s) |
| 7 | E. promotion walks of NPC veterans | promotions x ready units | 0.1-0.3 s | p49 `isPromotionValid` 2.2 % incl. |
| 8 | F. event triggers (-1 picks + Python) | paced triggers x players | 0.05-0.2 s | 303 Python pacers; cost per call ~ tens of microseconds + picking |
| 9 | C. flat per-city scans | buildings x cities | 0.01-0.03 s | arithmetic |
| 10 | D. tech valuation | techs x (buildings + units) per choice | rare | at Snail |

Why content costs time, in one sentence: the per-turn AI walks ALL info tables to find the few rows that apply
(7,829 buildings for ~100-300 constructible ones, 2,456 units, 1,376 promotions, 1,041 triggers), and two of
those walks are nested (A, B), so every round that adds rows pays per city / per player / per resource, whether
or not anyone can build them yet.

### 1.4 How to measure each one cheaply in the game later

Two instruments exist already:
- **The sampler** `bench\sampler.ps1` (~15 ms spacing, stacks rebuilt from the PDB). Good for anything above ~2 %
  of a window. Stale frames inflate inclusive times of functions that sit high on the stack - read SELF times
  and the `CvGame::updateTimers` / `CvGame::doTurn` / `CvPlayer::doTurn` branches.
- **The engine's own PROFILE macros.** Every function above already carries `PROFILE_FUNC()` /
  `PROFILE("...")` (e.g. `"CvCityAI::AI_bestBuildingThreshold.EnablesOthers"` 4150, `"CvPlayerAI::AI_baseBonusVal::
  recalculate"` 8925, `"CvCity::doTurn()"` 1265). The build configuration `Profile` of `fbuild.bff` (157-164:
  `/DFP_PROFILE_ENABLE /DUSE_INTERNAL_PROFILER`) turns them into exact call counts and times
  (`IFPBeginSample` ..., CvGameCoreDLL.cpp 111-553, enabled by `GC.isDLLProfilerEnabled()`). UNVERIFIED: where the
  internal profiler writes its table and how the exe's profiler switch is set (the code dumps on
  `stopProfilingDLL`, CvGameCoreDLL.cpp 585-606) - a 35-minute side build, worth it once.

Cheapest per item (a counter patch = a static counter + `timeGetTime()` / QueryPerformanceCounter around the call,
dumped once per game turn into `C2C.log` through `logging::logMsg`, ~15 lines per item, a measuring build only):

| item | counter / timer | sampler signature |
|---|---|---|
| A | calls of `AI_chooseBuilding`; inner-loop iterations and `evaluateChange` calls in 4165-4189 and 12357-12376; time in `AI_chooseProduction` per turn | self time of `BoolExprHas::evaluateChange`, `CvBuildingInfo::isPrereqInCityBuilding`, `CvCityAI::AI_scoreBuildingsFromListThreshold` |
| B | recomputes of `AI_baseBonusVal` per player per turn (the `PROFILE("...recalculate")` block), time | self time of `AI_baseBonusVal`, `findPathLength` |
| C | none needed (arithmetic) | `recalculatePopulationgrowthratepercentage`, `doPromotion`, `doAutobuild` self |
| D | `AI_bestTech` calls x time | `AI_techBuildingValue`, `AI_techUnitValue` |
| E | units entering `canAcquirePromotionAny` with full walk; `AI_promote` calls without result | `canAcquirePromotion`, `isPromotionValid`, `AI_promotionValue` |
| F | per player: -1 triggers that reach `initTriggeredData`, Python calls, map scans | `initTriggeredData`, `CvPlot::canTrigger`, python24 under `Cy::call` |
| solver | contexts created per phase, contexts whose target list is only the source | `PropertyPropagatorContext` ctor, `std::map<CvGameObject...>::operator[]`, CvMalloc |
| delayed death | calls per frame, groups with a delayed-death unit (expected ~0) | `CvSelectionGroup::units_safe`, `doDelayedDeath` under `updateTimers` |
| AI_safety | `generatePath` calls per `AI_safety` | `AI_safetyEval` -> `generatePath` |
| spawns | `enumSpawnPlots` calls x plots visited | `enumSpawnPlots`, `isMapCategory` |

A turn-time A/B for the build itself: TIMING_R11's own recipe (`bench\r11tools\phase_timing.ps1`, scenario
`timing_r11.py`, P twice, G, L) on the old and the new engine back to back, plus the same P with
`scn_keepauto=0` and the hook's `turncomplete` route (memory turn-profile-new-game) to time the turn as the player
has it.

### 1.5 The five best content-scaling candidates - fix sketches

**Fix 1 (A) - "dependents" lists instead of scanning all buildings for enablers.** At load
(`CvBuildingInfo::doPostLoadCaching`, CvBuildingInfo.cpp 1547-1579, where `calculateEnablesOtherBuildings`
already runs), store for every building X the sorted list of buildings Y with `Y.isPrereqInCityBuilding(X) ||
Y.isPrereqOrBuilding(X) || (Y.getConstructCondition() && Y.getConstructCondition()->getInvolvesGOM({GOM_BUILDING
X} + {GOM_BONUS b : b in X.getFreeBonuses()}))` - the same query set `calculateEnablesUnits` already builds
(1490-1505). Replace the 0..NumBuildingInfos loops at CvCityAI.cpp 4165 and 12357 by a walk over X's list; the
loop bodies stay as they are. **Exact parity:** `evaluateChange` can only answer BECOMES_TRUE through a
`BoolExprHas` leaf that matches an override (BoolExpr.cpp 446-462); `getInvolvesGOM` is true for every expression
that contains such a leaf (464-475, And / Or / Not / If / IntegrateOr delegate; `BoolExprComp` returns false and
its `evaluateChange` never answers BECOMES_TRUE, 1043-1053) - so every Y skipped could never have been selected,
the list holds the same Y in the same ascending order, the sums are the same. Memory: ~9,000 shorts (2,296 enablers
x 3.8 dependents, `census_bld.txt`) + the conditioned ones. **~45 C++ lines** (vector member + getter in
CvBuildingInfo.h/.cpp, builder in doPostLoadCaching, two loop heads). **Risk: low** (data-only cache, no save
change). Test: `verify_dll.py`-style digest (can-construct and chosen production of every city over a few turns of
the P save) must be IDENTICAL; timing A/B.

**Fix 2 (A) - cache the enabler bonus per city per turn.** Even with Fix 1, `AI_scoreBuildingsFromListThreshold`
recomputes the "enables" sum (CvCityAI.cpp 4148-4189) for every enabling building in every `AI_chooseBuilding`
call of the same turn. Keep a per-city map building -> enabler sum, filled on first use and dropped where
`AI_FlushBuildingValueCache` drops the value cache (CvCity.cpp 1277, 14276). The sum depends on `iFocusFlags`
(it calls `AI_buildingValueThreshold(Y, iFocusFlags, 0, false, true)`), so the key is (building, flags).
Exact parity as long as nothing between two calls of the same turn changes the city without flushing - the same
assumption the existing value cache makes. **~30 lines, risk low-medium** (a stale-cache bug would only shift AI
choices). Do Fix 1 first and measure; Fix 2 only if `AI_chooseProduction` is still large.

**Fix 3 (B) - resource values live several turns.** `AI_updateBonusValue()` in `AI_doTurnPre` (CvPlayerAI.cpp
461) empties all 997 values every turn for every player. Instead: empty them (a) when the player gains a
technology, a city, or a building that provides / needs resources (the places that already call the one-bonus
`AI_updateBonusValue(eBonus)`), and (b) a rolling slice: resource i is refreshed on turns where (turn + i) % 4 == 0,
so no value is older than 4 turns; NPC players (whose values feed nothing but trade and spawn-irrelevant code)
refresh every 8 turns. "Spirit" parity: the inputs (era, techs, cities, buildings, `canConstruct`) change on events
that still reset the value; between events the value drifts only through commerce / city-count terms. **~25 lines,
risk low** (AI decisions shift by a few points of value at most; behaviour does not change in kind). Measure: the
`PROFILE("CvPlayerAI::AI_baseBonusVal::recalculate")` count per turn before / after.

**Fix 4 (C + E, mechanical) - cheap tests first.** (a) `CvCity::isActiveBuilding`: `return hasBuilding(eIndex) &&
!isDisabledBuilding(eIndex);` - same result, the array lookup first (1 line). (b) `recalculatePopulationgrowth
ratepercentage` and `doPromotion` iterate the city's ledger (`m_buildingLedger`, a std::map ordered by
BuildingTypes, CvCity.cpp 24228-24261) instead of 0..7,829 - same buildings in the same ascending order, so even
the float sum of logs is bit-identical (~10 lines). (c) the player twin (CvPlayer.cpp 26701-26721): a precomputed
list of the buildings with a global growth rate instead of the 7,829 walk (~8 lines, exact - same buildings, the
loop runs from the top index down, keep that order). (d) `CvUnit::testPromotionReady` (18413-18430): remember
per unit "full walk found nothing at experience E / turn T" and skip the walk while experience, level and the
owner's tech count are unchanged (~20 lines, spirit parity: a promotion that becomes valid through another change -
a new building in the city, a civic - is seen up to the next experience gain; mark UNVERIFIED which inputs
`canAcquirePromotion` reads). **Total ~35 lines, risk low (a, b exact; d spirit).**

**Fix 5 (F) - paced triggers ask Python before picking.** `initTriggeredData` (CvPlayer.cpp 20911-21360) runs
the whole pick before `PythonCanDo`. The pack's pacers (`HzTapestry.storyTurn`, `HzCrescendo.storyTurn`,
`HzGrandeur.storyTurn`, HzGrandeur.py 437-458) only read the game turn and the trigger type. Engine change: if a
trigger has weight -1 AND a PythonCanDo AND a new optional XML flag `bPythonCanDoFirst` (default false = core
behaviour unchanged), call PythonCanDo once with a bare EventTriggeredData (trigger, player, turn) before any
picking; if it answers False, return NULL. The pack sets the flag on its paced stories (one XML line each, a batch
the content side owns). Exact for the pack's pacers (they ignore the picked city / plot); core triggers untouched.
**~25 C++ lines + one tag read; risk low-medium** (the pacer is then called twice on the turn it says yes - it is
stateless; check each pacer in the Python before setting the flag). Gain: small per turn (F is rank 8) but it
stops the cost from growing with every future story round.

Sizes together: Fixes 1, 3, 4(a-c) ~80 lines, all low risk; Fix 2 and Fix 5 optional.

### 1.6 Recipe for the one profile that should come first

`ab.py <name> <copy of the turn-1500 save> ctl:endturn=1 ctl:turncomplete=1 ctl:turndelay=2 ctl:autoresearch=2
ctl:autoproduction=1 ctl:gaps=1 ctl:spinat=<player> ctl:spinturn=<turn> ctl:spinsec=8 turns=6`, sampler started on
the `SPIN` line for 20-30 s (memory npc-march-rebuilt11 / turn-profile-new-game); once spinning at player 1 (an AI
civ: production choice), once at player 41 (predators: unit AI), once at the human's turn start. Then the same
with `scn_keepauto=1` via `timing_r11.py` to see what autoplay adds. UNVERIFIED: whether turn 1500+ of that save
stalls like turn 907 did (the "unknown popup"); TIMING_R11 ran 12 turns on it without a stall under autoplay.

### 1.7 The older open items - fix sketches

**(a) `doDelayedDeath` every frame.** `CvGame::updateTimers` (CvGame.cpp 7191-7202) -> `CvPlayer::updateTimers`
(CvPlayer.cpp 4454-4464) -> for every group `CvSelectionGroup::updateTimers` (CvSelectionGroup.cpp 368-422), which
ends with `doDelayedDeath()` (432-456): `isBusy()` (2725-2728, walks the units for `isCombat`), then
`units_safe()` - a COPY of the group's unit list - filtered by `canDelete` (`!isTempUnit && isDelayedDeath`,
425-428). With ~1,900 groups that is ~1,900 small vector allocations per frame for nothing: a unit is in delayed
death for one frame after it dies. Fix: before the copy, `if (getNumUnits() > 0 && !algo::any_of(units(),
bind(canDelete, bst::ref(GET_PLAYER(getOwner())), _1))) return false;` - the remaining code (copy, delete, kill the
empty group) runs only when there is something to delete; an empty group still reaches `kill()`. **Exact parity,
~6 lines, risk very low.** Measure: sampler, self time of `units_safe` / `CvMalloc` under `updateTimers`
(turn-906: 2.2-2.3 % of a 26 s window). A further step - a per-player count of delayed-death units so
`updateTimers` skips the call entirely - is not needed.

**(b) Spawn plot enumeration.** `CvGame::doSpawns` (CvGame.cpp 6079-6280) runs per NPC player per turn; for each
of its spawn infos that passes the tech / date gate, `enumSpawnPlots` (5904-6065) walks all 40,000 plots
(`plotCount(PUF_isOtherPlayer)`, ownership, `isMapCategory`, hills / flat, latitude, longitude, fresh water, then
the bonus / terrain / feature lists, then the spawn condition). Fix: once per `doSpawns` call, one pass over the
plots that files every plot index under its terrain type, its feature type, its bonus and "peak"; a spawn info
with terrain / feature / bonus lists then gathers the indices of its lists' buckets (+ the peak bucket when
`getPeaks()`), sorts them ascending, and runs the unchanged per-plot tests on those only. Spawn infos without lists
keep the full walk. The sorted candidate order equals the plot-index order of the full walk, so `validPlots`, the
shuffle and every random number are IDENTICAL. **Exact parity, ~60 lines, risk low-medium** (every test of the
original must stay, incl. the peak branch 6022-6047). Measure: `enumSpawnPlots` self time (turn-906 2.4 %, p49 3.3 %
incl. = ~0.28 s); also count plots tested per turn.

**(c) The property solver's manipulator instantiation.** Per map per turn `CvPropertySolver::doTurn`
(CvPropertySolver.cpp 447-458) -> `gatherActiveManipulators` (312-319) -> for every game object (every plot of
the 200 x 200 map, every city, unit, player ...) the global manipulators of the property infos (290-297) plus its
own (buildings, promotions ...). `CIV4PropertyInfos.xml` gives each of crime, water pollution, air pollution and
disease three propagators: city -> plots near (distance 1), **plot -> city on the same plot (no Active
condition: every plot, every turn)**, plot -> plots near (Active only on owned plots), e.g. crime lines 26-54. So
~160,000 PLOT->CITY contexts per turn, of which only the ~35 city plots have a target. Each context
(`PropertyPropagatorContext` ctor 102-112) allocates its target vector and amount vector, is copied into
`m_aPropagatorContexts` (two more allocations; the vector also re-grows by copying), and in predict / correct
calls `addChange(source, prop, 0)` (129-159, the loops start at index 0), which inserts the plot into the
`std::map` of changes (162-165) and then into the predicted-values map with a copy of its properties (172-188).
Spread / Diffuse / Gather all start their real work at index 1 (CvPropertyPropagator.cpp 245-285, 342-388,
456-...): a context whose target list holds only its source changes nothing.
Fix: gather the targets into a reused scratch vector first; only if it holds more than the source, build the
context from it (swap, no copy) and push it; `m_aPropagatorContexts.reserve(<last turn's count>)`. **Exact parity**
(an object queried by `getPredictValue` in a correct pass is always a target or the source of a KEPT context,
which created its map entry in its own predict pass; the dropped contexts only added zeros), **~30 lines, risk
low.** Expected: most of the ~0.5 s `instantiateManipulators` + a good part of the 0.22 s `gatherAndSolve` (p49).
Measure: contexts kept / dropped per turn; sampler self time of `PropertyPropagatorContext` ctor, `CvMalloc`,
`std::map<CvGameObject const*,CvProperties>::operator[]`.

**(d) `AI_safety` path searches.** `CvUnitAI::AI_safety` (CvUnitAI.cpp 15945-15993) builds a reachable-plot set
(range `AI_searchRange`) and for EVERY reachable plot calls `AI_safetyEval` (15859-15942), whose first real step
is a full `generatePath` to that plot (15866) - before anything that could rule the plot out. Fix: compute the
path-independent part first (defenders on the plot x 100, the border bonus, `defenseModifier`, the terrain-damage
factor), bound the value with the smallest possible path term (`iPathTurns` >= 1 for any other plot; + the
largest random 49) and skip `generatePath` when the bound cannot beat `iBestValue`; walk the reachable plots in
ascending `stepDistance()` (CvReachablePlotSet.h 16, 44) so good near plots are found first. **Spirit parity**
(the chosen plot is the same whenever the random draws are the same, but skipped plots draw no random number, so
later draws shift), **~30 lines, risk low.** Expected: most of the 0.3-0.5 s (`AI_safetyEval -> generatePath` is
nearly all of `AI_safety` in turn-906 / run6 / p49). Measure: `generatePath` calls per `AI_safety` call.

**(e) The stranded check (`rebuilt12`).** Built, staged (`engine\dll\rebuilt12`), not installed: measured on the
Neanderthal phase 1.23 -> 1.06 s and nothing measurable overall (memory npc-march-rebuilt11). The working tree does
NOT carry it (no "Horizons stranded memory" marker in `CvSelectionGroup.cpp`; `apply_patches12stranded.py` patches
`isStranded`, 2-99 of the script). In the turn-1500 game Neanderthals have 36 units, so its gain there is smaller
still. Recommendation: leave it out of `rebuilt15` unless the P profile shows `calculateIsStranded` above ~2 %;
it is 1 script away if it does (~60 lines, spirit parity, risk = a group learns up to 5 turns late it is stranded).

**(f) A cheap exact one found on the way - `AI_outcomeMission` floods the area before it knows it has a
mission.** `CvUnitAI::AI_outcomeMission` (CvUnitAI.cpp 14578-) collects the unit's action outcomes (14592-14612)
and THEN builds `CvReachablePlotSet plotSet(getGroup(), MOVE_NO_ENEMY_TERRITORY, MAX_INT)` (14614) - a whole-area
flood (populated in the constructor, CvReachablePlotSet.cpp 92-110; cachable by default, CvReachablePlotSet.h 54,
so it is shared only with other searches of the same group and flags) - even when the list is empty. It is called
for every AI worker that reaches line 2163 of `AI_workerMove` and every subdued animal (6339); of 2,456 unit types
only UNIT_FREED_SLAVE among the workers has an action (`census_actions.txt`). Fix: `if (aMissions.empty()) return
false;` before the plot set. **Exact parity, 3 lines.** Gain UNVERIFIED (depends on how many AI worker groups reach
that point per turn and whether another routine already cached the same set).

**(g) Not proposed, but seen:** the per-turn "TBVIS" full sight recount (CvGame.cpp 5776-5785, every plot's
visibility counts cleared and every unit's sight re-applied, labelled a "stickytape" for a counting bug) is a
map x units cost on every turn; removing it risks visibility errors - leave it, but count its time in the P profile
(`CvMap::updateSight`, `CvPlot::changeAdjacentSight`).

### 1.8 Will the fixes take back round 11's second?

Honest answer: unknown until the P profile exists. If item A is what made P +1 s (the only quadratic, uncached,
content-driven loop on the per-turn path, and the old profiles could not see it), Fix 1 takes back most of it in
the bench and part of it in the real game; (a) + (c) + (f) are another ~0.5-1 s of map / unit work in any case
(exact, low risk). Together they are likely to take back more than round 11 cost, but that is an estimate, not a
measurement.

Advice for round 12's content (from the same loops): every new building that another building names in
PrereqInCity / PrereqOr becomes an "enabler" and costs in item A until Fix 1 is in; every new paced story trigger
costs a pick + a Python call per player per turn (item F); new spawn infos cost a whole-map walk each per turn while
their technology window is open (spawns). Map works that create improvements / features add nothing to these
loops; new technologies cost mainly in research choice (item D, rare).

## 2. PART 2 - AI gaps of the pack

### 2.1 Outcome missions (Perform, cargo delivery, seed ships / liners, worldship Depart ...)

**Where the AI considers outcome missions at all:** only `CvUnitAI::AI_outcomeMission` (CvUnitAI.cpp 14578-~14710),
called from exactly two places - `AI_workerMove` (2163) and `AI_subduedAnimalMove` (6339). It values the unit's
action outcomes (UnitInfo actions + its unit combats' actions, 14592-14612) in the owner's OWN cities only
(14627-14647; a city on the unit's reachable area), using `CvOutcomeList::AI_getValueInPlot` (CvOutcomeList.cpp
172-214), which does call an outcome's Python `getAIValue` (CvOutcome.cpp 325-329, 1451-1458). Where no own city
exists it tries the current plot. Then it walks there and pushes the mission.

**What the pack's action units are** (`_work_aiperf\census_actions.txt`; 48 pack units of 318 with actions):
35 have DefaultUnitAI UNITAI_MERCHANT (9 troupes MISSION_HZ_PERFORM, 12 freighters / caravans
MISSION_HURRY_PRODUCTION_CARAVAN, 2 liners MISSION_HZ_SETTLE_PASSENGERS, 6 seed ships + 6 worldships
MISSION_HZ_DEPART), 3 UNITAI_SETTLE (colony ark, habitat seedship, swarm seeder: MISSION_PLANET_LAND), 5
UNITAI_PROPERTY_CONTROL (entertainers: MISSION_ENTERTAIN_CITY, bKill 0), 5 UNITAI_SUBDUED_ANIMAL (animal combat).
All the Python outcomes carry a `getAIValue`.

**Why the AI skips them - two gates, both in the engine, neither in our XML:**
1. **It never trains them.** `CvPlayerAI::AI_unitValue` (CvPlayerAI.cpp 10237-) starts with `bValid = false`
   (10264); UNITAI_MERCHANT and UNITAI_ENGINEER fall into a case that only breaks (10717-10729), so the value is 0
   (10733-10736); UNITAI_SETTLE is valid only for `isFound()` units (10304-10311) - outcome settlers are not. No city
   AI path asks for UNITAI_MERCHANT production either. (The core's own space settlers - Cislunar / Lunar / O'Neill /
   Planetary settlers, Hyperships, Worldships 1-4, all MISSION_PLANET_LAND with a Python AI value - share this gate.)
2. **It would not use them if it had them.** `AI_merchantMove` (6179-~6260) tries heritage, construct, discover,
   `AI_caravan` (26470-26523: `MISSION_HURRY` by `canHurry`, not the outcome mission), trade, golden age, join -
   never `AI_outcomeMission`. `AI_propertyControlMove` (10377-) has no outcome step either (no `MISSION_ENTERTAIN`
   anywhere in the AI). `AI_outcomeMission` itself only looks at own cities' plots, so a PLANET_LAND (a non-city plot
   on a body) or a Perform abroad can never be found by it.

**Smallest changes, in rising size:**
- (a) **Use what it owns** (~15 lines, low risk): in `AI_merchantMove` and `AI_propertyControlMove`, if the unit
  has any action outcome, first `if (AI_outcomeMission()) return;`; for a unit with a MISSION_HZ_PERFORM action call
  the round-6 routine `AI_performAutomated()` instead (written by `engine\apply_patches6.py`, in the tree: it reads
  only the group, chooses own and foreign cities by the show's Python `isPossible`, travels, performs, waits in a
  city; its only human-specific step is `setAutomateType(NO_AUTOMATE)` when the group has no troupe, harmless for an
  AI group). Alone this changes almost nothing, because of gate 1 - the AI gets such units only from events / free
  units.
- (b) **Train them** (~80-120 lines, medium risk): `AI_unitValue` gives MERCHANT / PROPERTY_CONTROL units WITH
  actions a value (e.g. the unit's best `AI_getValueInPlot` in the capital needs a CvUnit; a cheaper proxy is the
  outcome's XML yields / commerce scaled by the unit's cost), and `AI_chooseProduction` gets one rule "one such unit
  per N cities when its value beats the best building". Risk: AI production diverted into troupes; needs a bench
  game of 100+ turns to tune.
- (c) **Space settlers** (core + pack, ~200+ lines, high risk): value, production rule, a target search over
  landing plots on the bodies (not cities), the mission, then the existing settler AI for the planet settler. This
  is the real reason AI empires stay tiny on the Sol map (FIRMAMENT_TESTS stage 5: "AI habitats beyond cislunar
  space - the AIs founded none in 100 turns"). Its own round, not a rider.

**Worth it in round 12?** (a) yes as a rider if (b) is done, otherwise no (no effect). (b): low benefit for the
player's running game (the 14 AIs have 1 city and 45-80 technologies; at most the earliest troupes such as the Bone
Flute Band could be in their reach - their technologies not checked), modest in a new game (AI culture / gold flavour). I would NOT do (b) in rebuilt15
unless the coordinator wants the AI to show the pack's units. (c) is the big AI gap of the Sol map; propose it as a
future round with its own probes.

### 2.2 The AI values late pack buildings low - "under its production focus"

**Where a building's AI value is computed:** `CvCityAI::AI_buildingValueThreshold` (4532-) -> the cache filled by
`CalculateAllBuildingValues` (12209-13690, values per focus index, `valuesCache->AccumulateTo(...)`), or the
uncached `AI_buildingValueThresholdOriginalUncached` (4596- "you must also make equivalent changes to
CalculateAllBuildingValues"). The parts: `AI_getBuildingYieldValue` (14893-14971) -> `AI_buildingYieldValue`
(6169-6246), `AI_getBuildingProductionValue` (14973-15006), `AI_getBuildingCommerceValue` (15009-) ->
`getBuildingCommerceValue` (13701-), happiness / health, specialists, free buildings (4110-4116), property sources
(14087-), enabling bonus (4148-4189). The choice: `AI_scoreBuildingsFromListThreshold` ranks by value x (100-125
%) x 100 / (turns + 3) (FIRMAMENT_TESTS cites 4237-4257).

**Tags the pack uses and whether the value sees them** (counts from `census_bld.txt`):
- Per-citizen yields / commerce (YieldPerPopChanges 26 buildings, CommercePerPopChanges 44): SEEN -
  `getBaseYieldRateFromBuilding100` (CvCity.cpp 10843-10855, `getYieldPerPopChange x getPopulation()`) and
  `getBaseCommerceRateFromBuilding100` (12139-12236, 12220).
- TechYieldChanges / TechCommerceChanges (144 / 547): SEEN (10851; 12229-12235).
- Free specialists (203 + 38): SEEN (4769, 5608, 5716-5718; 12178-12192).
- FreeBuilding (359): SEEN, x (cities - count) (4110-4116).
- PopulationGrowthRate (50): SEEN (5784-5795, 13403-13407).
- PropertyManipulators (3,250): SEEN for sources (14087-; `AI_buildingInfluencesProperty` 4026-4043 only for
  constant sources under the property focus).
- PrereqAmountBuildings (337, "N of X in the empire"): NOT valued as a goal - the enabling bonus (4148-4189) counts
  only PrereqInCity / PrereqOr / ConstructCondition, so a building that brings a chain closer to its count gets no
  credit; the chain's head is valued only once it is constructible.
- Population gates (iMinPopulation / iMaxPopulation): no live building uses them (0 in the census).

**What actually buries the round-9 buildings is NOT a missing tag - it is the production "boost".** FIRMAMENT_TESTS
(stage 5, `r9s5_diag`): every habitat asks production focus first; under it a FutureBuildings7 building with +100 %
production (Containerless Melt Foundry) is worth 177,068-502,305 while the best round-9 building is worth
1,745-5,974. The code: `AI_getBuildingProductionValue` (CvCityAI.cpp 14973-15006) takes `directYieldValue` (~8 x the
hammers gained, from `AI_buildingYieldValue`: base rate x modifier / 12, 6243) and, when it exceeds a third of the
city's production, adds `directYieldValue * iBoost / 50` with `iBoost = directYieldValue * 12 - productionRate * 4`
(14994-15004). The comment's examples are a size-1 city (value "almost trebled") and a 10-hammer city ("roughly
doubled"). The boost is QUADRATIC in the gain: for a habitat with ~150 base and ~730 total hammers, +100 % gives
directYieldValue ~ 160 + 150 x 100 / 12 = 1,410, iBoost ~ 1,410 x 12 - 730 x 4 = 13,996, boost ~ 1,410 x 13,996 /
50 = 394,700 - the measured order of magnitude (my arithmetic, base rate assumed). It also overflows int32 when
directYieldValue x iBoost passes 2^31 (directYieldValue ~ 13,400, i.e. a percentage building in a city of a few
thousand hammers - the pack's megacities) and the value turns negative or random.
**Fix:** `iBoost = std::min(iBoost, 100)` (at most "trebled", exactly the comment's intent; the two examples keep
their values) and the product in 64 bits. **~4 lines.** Effect: in small cities nothing changes; in big cities a
production-percentage building is worth ~3x its direct value instead of ~280x, so research / culture / gold /
happiness buildings (the pack's late lines) compete again. **Risk: medium-low** - it changes AI build order in every
big AI city (in kind it is the same AI: it still loves production, just not absurdly). **Worth it: yes**, it is the
measured cause, it is 4 lines, and it also removes an overflow. Test: re-run FIRMAMENT stage 5's diag scenario
(`bench\scenarios\firmament_aidiag.py`, `R9T\aidiag.py`) and compare the round-9 share of pushed buildings (19 %
before) and the top values; plus TIMING-style AI growth checks (cities / population of AIs after 100 turns).
The other half of "AI empires stayed tiny" is 2.1 (c) - no expansion off Earth - not a building value.

### 2.3 AI Speakers stall resolutions (round 8, the Concord)

**The vote-proposal AI:** `CvGame::doVoteSelection` (CvGame.cpp 9463-9551) builds the options with
`addVoteSelection` (9053-) and, for an AI First Speaker, takes `CvTeamAI::AI_chooseElection` (CvTeamAI.cpp
909-957): an option is a candidate only if EVERY member of the Speaker's team returns `PLAYER_VOTE_YES` from
`CvPlayerAI::AI_diploVote(option, source, bPropose = true)` (CvPlayerAI.cpp 7213-7798); among candidates one is taken
at random.

**Why the pack's articles stall** (articles: `Assets\Modules\Horizons\Horizons_DC_CIV4VoteInfo.xml`):
- Navigation = `bOpenBorders`: YES only if the Speaker's team would sign open borders (`AI_openBordersTrade` ==
  NO_DENIAL) with EVERY voting member (7408-7427); the option exists only while some members lack open borders
  (`isValidVoteSelection` 4156-) and all have the trading technology (`CvPlayer::canDoResolution` 24086-24103).
- Transit = `iTradeRoutes 1`: NO when the Speaker has more than 2 x the average number of cities (7308-7319) - the
  Speaker is elected by population, so it is usually the big civ, which never proposes it.
- Common Defence = `bDefensivePact`: YES only with NO_DENIAL defensive-pact trade with every member (7428-7446) and
  `canSignDefensivePact` with all (24104-24114).
- Common Heritage = ForceCivic Commons: NO when the member does not run the Commons and its best civic of that line
  is valued more than 1.2 x the Commons (7273-7306). Civics are per PLAYER, and every member of the Speaker's team
  must say YES (CvTeamAI.cpp 931-942) - in the bench's two-player team one member without the Commons blocks it
  (UNVERIFIED that this is what happened in r8p3_commons; the bench paper notes a team mate setup).
- Customs Union (`bFreeTrade`) and Nuclear-Free (`bNoNukes`) pass - they are what the bench saw (t9-t27).
- **A real bug on top:** the "do not re-propose what already passed" test reads `GC.getGame().getVoteOutcome(
  (VoteTypes)iI)` with `iI` = the OPTION'S POSITION in the list (CvTeamAI.cpp 937), not its vote type
  (`kVoteSelectionData.aVoteOptions[iI].eVote`); the local `eVote` also shadows the outer one (922 / 935). So
  passed articles stay candidates (a generic resolution is offered again after it passed, CvGame.cpp 9171-9182,
  with "(PASSED)" appended) and the Speaker keeps proposing Customs Union / Nuclear-Free again - consistent with
  "Customs Union t9, Nuclear-Free t21, then nothing new for 230 turns". (BtS heritage; UNVERIFIED that the bench's
  later elections were re-votes - the bench logged only passed articles.)

**Fixes:**
- (a) the index bug: `GC.getGame().getVoteOutcome(kVoteSelectionData.aVoteOptions[iI].eVote)` and rename the
  inner variable - **2 lines, risk low** (core UN / AP elections change too, in the intended direction: no more
  re-votes on passed resolutions). Test: the Concord long run (`S\crescendo_p2.py` mode concord, ~20 min per 250
  turns) - count elections per article and new passes.
- (b) a softer proposal rule for "constitutional" articles: when `bPropose` is true, the Speaker team's YES on
  open-borders / defensive-pact articles needs only that it would not DENY because of attitude towards a majority of
  members (instead of all), and Transit's city-count veto is skipped when proposing. Restrict it to vote sources
  with a new VoteSourceInfo flag or to the pack's DIPLOVOTE_HZ_SOL_ASSEMBLY (a check by type name at load). **~30
  lines, risk low-medium** (only the Sol Assembly). Common Heritage stays policy (the AI proposes a forced civic only
  if it likes it) - that is in kind what it should do.

**Worth it in round 12?** (a) yes, tiny. (b) only if the coordinator wants the AI to be able to finish the Concord;
in the player's game the player has the most population and will normally hold the Speaker's seat, so the benefit
there is small; in a game where an AI holds the seat the Concord is blocked for everyone, including the player.

## 3. What I would build (engine `rebuilt15`, in this order)

0. **Measure first** (no code): the P profile of 1.6 with and without player-0 autoplay, three phases (an AI civ,
   the predators, the human's turn start). It decides whether item 1 is as big as suspected. ~1 hour of bench.
1. **Dependents lists for enablers** (Fix 1, 1.5) - CvBuildingInfo.h/.cpp + CvCityAI.cpp 4165 / 12357; ~45 lines;
   risk low; EXACT. Test: digest of every city's can-construct set and chosen production over 5 turns of the P save,
   old vs new, judged as set equality over several runs (memory c2c-address-order-parity: every build has two
   fixed games); TIMING_R11 A/B.
2. **`doDelayedDeath` without the copy** (1.7 a) - CvSelectionGroup.cpp 432-456; ~6 lines; risk very low; EXACT.
   Test: sampler share under `updateTimers`; a unit that dies (combat, upgrade) still vanishes the same frame.
3. **Property solver: no zero-effect contexts** (1.7 c) - CvPropertySolver.cpp 102-112, 233-244, 420-458; ~30 lines;
   risk low; EXACT. Test: per-turn digest of crime / pollution / disease of every city and of 1,000 sampled plots,
   old vs new over 5 turns; sampler share of the solver.
4. **`AI_outcomeMission` early return** (1.7 f) - CvUnitAI.cpp 14612-14614; 3 lines; EXACT. Test: sampler
   (`enumerateReachablePlotsInternal` under `AI_workerMove`).
5. **Cheap-first per-city scans** (Fix 4 a-c) - CvCity.cpp 14242-14246, 20132-20187, CvPlayer.cpp 26701-26721;
   ~20 lines; EXACT (the ledger is ordered by type, so the float sum is bit-identical).
6. **Spawn plot buckets** (1.7 b) - CvGame.cpp 5904-6065, 6079-6126; ~60 lines; risk low-medium; EXACT (sorted
   candidate order). Test: spawned units per NPC player per turn identical over 10 turns of the P save; sampler.
7. **Production boost cap + 64 bits** (2.2) - CvCityAI.cpp 14994-15004; ~4 lines; AI behaviour change (intended).
   Test: FIRMAMENT stage-5 diag re-run (round-9 share of pushed buildings, top values), 100-turn AI growth check.
8. **Election index bug** (2.3 a) - CvTeamAI.cpp 935-937; 2 lines; AI behaviour change (intended). Test: Concord long
   run.
9. **Resource values that live 4 turns** (Fix 3) - CvPlayerAI.cpp 461 + the turn slice; ~25 lines; spirit parity.
   Test: `AI_baseBonusVal::recalculate` count per turn before / after; AI trade and worker behaviour unchanged in kind
   over 30 turns.
10. **`AI_safety` bound before path** (1.7 d) - CvUnitAI.cpp 15859-15993; ~30 lines; spirit parity. Test:
    `generatePath` calls per `AI_safety`; animals' fleeing behaviour (distance to danger) alike over 10 turns.

Optional, after the profile: Fix 2 (enabler sums per turn), Fix 4 d (promotion-walk memo), Fix 5 (`bPythonCanDoFirst`
for paced stories, + an XML batch), 2.3 b (softer Speaker rule), 2.1 a+b (AI troupes), `rebuilt12`'s stranded memory
if `calculateIsStranded` shows above ~2 %. Not in round 12: 2.1 c (AI space settlement).

Total of items 1-10: ~220 C++ lines, of which ~160 are exact-parity performance changes and ~60 change AI
behaviour on purpose. No save-format change in any item (all new state is derived at load or per turn), so the
player's save keeps loading. One build (~35 minutes); a measuring build with counters (1.4) is a second, throw-away
build and is worth doing before item 1 if the profile is unclear.

Also for the README (no build): the "Known engine limit" paragraph on `getFoodConsumedByPopulation` is out of date -
fixed since `rebuilt7` (`apply_patches7.py` F1, CvCity.cpp 6016-6022).

## 4. UNVERIFIED

- Every time share in 1.3 is an estimate: no profile of the turn-1500 save exists; the old profiles (turn 905-909,
  3 player cities) cannot show item A, and their stacks are only 36-49 % rebuilt (turn-906 / run6) with stale frames.
- That item A caused round 11's +1 s, and how much of the +1 s is the player-0 autoplay of the timing bench.
- How often `AI_chooseProduction` runs per AI city per turn in the P save (queue empty, process, dirty flag) and how
  many possible buildings are enablers there.
- Where the internal profiler (`Profile` build configuration) writes its table and how it is switched on in the exe.
- Which inputs `canAcquirePromotion` reads (decides the promotion-walk memo of Fix 4 d).
- The size of the `AI_outcomeMission` flood waste (depends on the reachable-set cache hits per worker update).
- That the pack's story pacers (`HzTapestry.storyTurn`, `HzCrescendo.storyTurn`, `HzGrandeur.storyTurn`) read nothing
  but the turn and the trigger (read for HzGrandeur 437-458 only) - needed before Fix 5.
- Whether the pack freighters' `MISSION_HURRY_PRODUCTION_CARAVAN` units also pass `canHurry` (then `AI_caravan`
  would use them via MISSION_HURRY once owned).
- That the Concord bench's elections after t27 were re-votes of passed articles (2.3), and that a team mate without
  the Commons blocked Common Heritage in r8p3_commons.
- The habitat base production assumed in the 2.2 arithmetic (~150 base / ~730 total); the formula and the
  measured order of magnitude agree, the exact inputs were not read from the save.
- Game-exe behaviour (frame rate during AI turns, i.e. how many `updateTimers` calls a turn makes) - exe behaviour,
  seen only indirectly in the turn-906 sampler window.

