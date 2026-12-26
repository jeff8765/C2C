# Round 12 "Worldwright" - bench probes and turn profile (bench owner `r12-bench`, 2026-12-01)

Written as I go. A stop leaves a true record: every run has a "RUN <name> STARTED" line before it and a "RESTORED" line
after it (the installed state checked: no game process, `dllswap.py status` rebuilt14, `test_stage.py status` no test
install, `bench.py status` not dirty).

## Tools (new, all in `content\r12\bench\`; nothing existing changed)
- `go12.ps1 -Run <name> -Kind A|B|PROBE` - round 11's go_timing recipe: refuses when a game runs; a FRESH copy of
  `saves\src_newest.CivBeyondSwordSave` (copy of `research\save_copy\newest`, sha1 B61B5AA74BC5..., turn 1487) per run,
  sha1 checked; memwatch11 `--boost 0`, bgguard, loadwatch11 beside every run; driver output to
  `bench\r11tools\runs\<run>.out` (copied to `content\r12\bench\runs\`).
- `scenarios\r12_profile.py` - neutral timing scenario (timing_r11 + "spins": the main thread is held 2 s at the start of
  a chosen player's turn after a `R12SPIN` line, so that the sampler starts exactly at that phase).
- `sampler_r12.ps1` - `bench\sampler.ps1` + start / stop on bench.log lines (polled every 50 / 100 ms), absolute sample
  counts, a "watched functions" block; symbols from `engine\dll\rebuilt14\CvGameCoreDLL.pdb`.
- `py24_r12.py` - Python 2.4 syntax check of the scenarios in the game's python24.dll.

## State at start (2026-12-01 17:30)
- `Get-Process Civ4BeyondSword`: none. `dllswap.py status`: in use rebuilt14 (sha1 dcd90ab698c5). `test_stage.py
  status`: no test install. `bench.py status`: not dirty, last r11t_a2_l, control file False. C: 211 GB free.
  HorizonsDev Hidden.

## 1. Turn profile

- RUN r12_tA STARTED 17:39:20 (kind A: autoplay, 14 turns, profiles of player 0's autoplay phase at +12 and of the AI civs at +13)
- RESTORED 17:47 (r12_tA): no game process, rebuilt14, no test install, bench state not dirty, no watcher left; "saves
  checked: 338 files, 0 new, 2 changed, 15 missing" (the engine's own autosaves, all restored by bench.py), no "!!! PLAYER
  SAVE" line; PythonErr 0 bytes, 0 HOOKERROR.

### (a) r12_tA - player 0 on AI autoplay (TIMING_R11's P recipe), copy of the newest save, turns 1487-1501
- Load: INIT 82 s, save load 6 s; peak virtual 3,179 MB. State at load: 24 players alive, 35 cities, 1,907 units
  (animals 406 / 558 / 482 in players 40 / 41 / 42, Neanderthals 36, barbarians 66 + 4); the player 16 cities, 53 units
  (12 automated), no automated production.
- **PC load: NOT CLEAN by TIMING_R11's rule** - other programs 36 % of the whole PC on average (max 66 %): two `gap.exe`
  processes (GAP 4.15.1 computer algebra, running since 2026-11-29 16:52, ~1 core each = 12 %), svchost, wmiprvse, Chrome.
  The game had its own core (93 % of one core). So turn times below are comparable with each other in this session, NOT
  with TIMING_R11 (8.5-9.7 s there on a quiet PC at turn 1500).
- Hook T lines, 13 turns after the first: mean 13.0 s, median 11.2 s (7.7-21.6). Turns 1499 / 1500 carry the profiler
  spins and are left out below.
- **Phase split** (`content\r12\bench\phases_r12.py`, turns 1488-1498 = 11 turns; phase = from this player's turn start
  to the next player's; doTurn = CvPlayer::doTurn alone):

| phase | mean s | median | min | max | doTurn |
|---|---|---|---|---|---|
| human player 0 (AI autoplay of the 16 cities + units) | 0.58 | 0.56 | 0.38 | 0.90 | 0.21 |
| AI civilizations 1-39 (19 cities) | 3.21 | 3.12 | 2.24 | 4.24 | 1.16 |
| beasts 40 | 0.24 | 0.18 | 0.15 | 0.63 | - |
| **predators 41 (558 units)** | **4.63** | 2.62 | 0.56 | **14.53** | - |
| prey 42 | 0.81 | 0.77 | 0.51 | 1.34 | - |
| other NPC 43-48 | 0.15 | 0.05 | 0.03 | 0.91 | - |
| Neanderthals 49 | 0.64 | 0.64 | 0.53 | 0.72 | - |
| barbarians 50 + new turn (CvGame::doTurn) | 2.33 | 2.29 | 1.79 | 3.99 | - |
| sum (= T lines 12.60) | 12.58 | | | | |

- Profile of player 0's autoplay phase (turn 1499, one window 2.4 s, 155 samples, `runs\prof_r12_tA_p0auto.txt`): mostly
  idle / Python; `CvCityAI::AI_chooseProduction` 11.6 % inclusive (~0.28 s), `CalculateAllBuildingValues` 1.3 %.
- Profile of the AI-civ phase (turn 1500, one window 5.9 s, 387 samples, `runs\prof_r12_tA_aiciv.txt`): 45 % under
  `CvPlayer::doResearch -> CvTeam::setResearchProgress -> CvPlayer::doMultipleResearch` (a technology completed: next-tech
  choice `AI_bestTech` / `AI_techValue` / `AI_techBuildingValue` and `AI_bonusVal`); **self time `CvPlayerAI::AI_baseBonusVal`
  20.4 %**, `CvCity::getNumBonuses` 4.4 %, `AI_civicValue` 2.8 %, `AI_buildingValueThresholdOriginalUncached` 2.6 %;
  `CalculateAllBuildingValues` 0.3 %; AI_chooseProduction not seen. One turn only - see run B for five turns per phase.
  (The sampler sees ~65 samples per second; `doDelayedDeath` / `CvMalloc` "inclusive" values of 25-67 % here are STALE
  stack frames, as the earlier profiles warned: read self times and the call tree.)

- RUN r12_tB STARTED 17:49:52 (kind B: no autoplay, endturn / turncomplete / autoresearch 2 / autoproduction, 18 turns; profiles at +11..+15: human turn start, AI civs, predators, barbarians + new turn)
- r12_tB STALLED in turn 1489 (the second turn after the load): "ENDTURN: End Turn pressed in turn 1489 (state
  END_TURN_GO)", then "forcing the end of turn 1489" (CONTROL_FORCEENDTURN) - nothing happened for 7 minutes. Cause, from
  the game's own `PythonDbg.log` (copied to `bench\out\r12_tB\logs`): its last lines are `DiplomacyUtil -
  AI_DIPLOCOMMENT_OFFER_DEAL [-1] from 15 to 0` / "Matthias Corvinus offers trade to jeffr: <trade 0 [Obsidian] for 15
  [Feathers]>" - **an AI's trade offer opened the diplomacy screen for the human seat**, which the endturn route cannot
  answer (this is very likely also the "unknown popup" of turn 907 / 917 in the memory notes). Under AI autoplay the seat
  counts as AI and no screen opens, so run A did not stall. Driver and go12 killed at 18:00, `bench.py finish`: "settings
  restored; saves checked: 338 files, 0 new, 2 changed, 15 missing", state not dirty.
- RESTORED 18:01 (r12_tB): no game process, rebuilt14, no test install, bench state not dirty; the samplers ended with
  the game (start line never seen), loadwatch ended 20 s later.
- (b) "without autoplay" is therefore NOT measured as a whole turn. What run A already answers: **under autoplay the AI
  running the player's 16 cities and 53 units costs 0.58 s of a 12.6 s turn (4.6 %; its doTurn 0.21 s)** - the player's
  own cities are NOT where the turn goes. Harness fix (not made: it would need a way to close or refuse the diplomacy
  screen from Python; `CyDiplomacy` is the exe's, not in the DLL source) - a later bench task if wanted.

- RUN r12_tC STARTED 18:00:07 (kind C: autoplay as A, 18 turns; five profile windows per phase at +11..+15: player 0, AI civs, predators, barbarians + new turn)
- RESTORED 18:09 (r12_tC): no game process, rebuilt14, no test install, bench state not dirty; "saves checked: 338
  files, 0 new, 2 changed, 15 missing" (engine autosaves, restored), no "!!! PLAYER SAVE"; PythonErr 0 bytes, 0 HOOKERROR.

### (c) r12_tC - the profile (player 0 on AI autoplay as in A; turns 1487-1505; PC even busier: others 52 %, NOT CLEAN)
Method: `sampler_r12.ps1`, four samplers in one run, each with FIVE windows (turns 1498-1502), each window from the end
of a 1 s spin at the phase's start to the next phase's first log line; symbols from `engine\dll\rebuilt14\
CvGameCoreDLL.pdb`; ~65 samples per second. Files `content\r12\bench\runs\prof_r12_tC_{p0,aiciv,pred,newturn}.txt`
(module split, self top 90, inclusive top 130 with counts, "watched functions", call tree >= 0.7 %).
Phase means of the 13 unspun turns (1488-1497, 1503-1505): player 0 0.61 s, AI civs 3.71, beasts 0.28, **predators
6.70** (0.70-20.75), prey 0.98, other NPC 0.18, Neanderthals 0.80, barbarians + new turn 2.69; sum 15.95 s (T lines 17.2).

| window set | samples | seconds |
|---|---|---|
| player 0 (autoplay) phase | 770 | 11.2 |
| AI civs 1-39 | 1,648 | 24.7 |
| predators 41 | 2,586 | 38.1 |
| barbarians 50 + new turn | 1,087 | 16.1 |

Top 25 by INCLUSIVE samples per window set (percent of that set; entries marked * are stale-frame artefacts the
sampler's stack rebuild produces - `doDelayedDeath` / `filter_iterator` / `CvMalloc` / `adjacent_iterator` /
`isPromotionValid` / `FVariableSystem::GetValue` as roots: read the call tree):
- **p0**: 68.6 setTurnActive; 63.0 adjacent_iterator*; 60.1 CvPlayer::doTurn; 50.8 CvPlot::adjacent*; 47.7 postEvent; 46.5
  reportBeginPlayerTurn (Python events); 34.5 NewPathCostFunc; 32.3 CvGame::update; 31.8 python24; 23.1 CvGame::doTurn;
  20.6 ntdll; 14.4 CvMalloc*; 12.7 CvCity::calculateCultureDistance; 11.7 any_of x2; 11.7 cardinalDirectionAdjacent; 11.6
  yDistance; 11.6 plotDistance; 11.4 city_plot_iterator; 11.4 CvCity::isValidTerrainForBuildings; 10.9
  CvCityAI::AI_chooseProduction; 9.1 generatePath; 8.4 rect_iterator; 8.4 CvGame::updateMoves; 7.5 finalizeTenderContracts.
- **aiciv**: 67.0 doDelayedDeath*; 60.6 / 59.7 filter_iterator*; 44.8 setTurnActive; 40.3 CvPlayer::doTurn; 28.5
  setResearchProgress; 28.5 doResearch; **28.3 doMultipleResearch** (a tech completed -> AI_chooseResearch); 19.4 CvMalloc*;
  16.0 AI_bonusVal; **15.7 AI_baseBonusVal** (self 13.6); 12.3 AI_techValue; 11.3 std::list*; 10.1 ntdll; 9.6
  AI_buildingValueThresholdOriginalUncached; 9.4 adjacent_iterator*; 9.3 CvGame::update; 8.4 exe; 7.6 getLatitudeMinutes;
  7.6 getLatitude; 6.2 AI_bestTech; 6.1 allocator*; 6.1 AI_TechValueCached; 6.1 AI_techBuildingValue; 5.9 isPromotionValid*.
- **pred**: 92.1 AI_animalMove; **90.5 AI_safety**; 89.1 AI_safetyEval; 89.0 CvUnit::generatePath; 88.9
  CvSelectionGroup::generatePath; 87.7 CvPathGenerator::generatePath; 67.1 NewPathHeuristicFunc; **64.2
  CvPlayer::getBestRouteInternal** (self 53.9); 64.1 CvPlayer::getBestRoute; 27.2 GetValue*; 26.9 isPromotionValid*; 9.6
  CvPlayer::isRouteValid; 9.4 NewPathCostFunc; 3.7 getUnit; 3.6 plotDirection; 3.5 CvPlayer::getUnit; 3.1 idinfo_iterator;
  3.0 doDelayedDeath; 3.0 units(); 2.7 / 2.7 filter_iterator*; 2.2 setTurnActive; 2.2 plotCheck; 2.1 getHeadTeam; 2.1
  priority_queue.
- **newturn**: 33.7 CvGame::update; 32.4 CvGame::doTurn; **20.9 CvPropertySolver::instantiateManipulators** (20.5
  callInstantiateGlobalManipulators, 20.2 instantiatePropagator, 17.8 PropertyPropagatorContext ctor); 18.4 generatePath;
  **16.7 CvGame::doSpawns** (14.5 enumSpawnPlots); 16.3 enumerateReachablePlotsInternal; 16.1 ntdll; 15.1 AI_update; 15.0
  doUnitAIMove; **14.0 AI_safety**; 13.9 / 13.9 generatePath; 13.8 AI_safetyEval; 13.1 NewPathCostFunc; 12.9
  AI_cityDefenseMove; 11.1 CvMalloc*; 10.2 CvReachablePlotSet::Populate; 10.0 gatherAndSolve; 10.0 CvPropertySolver::doTurn;
  9.9 getTargetObjects; 8.4 isHasPathToAreaPlayerCity.

**The asked functions, as seconds per turn** (inclusive share of each window set x that phase's mean in run C; the
unprofiled phases beasts / prey / NPC / Neanderthals, 2.24 s together, not counted):

| function | p0 | aiciv | pred | newturn | s per turn | of the 15.95 s turn |
|---|---|---|---|---|---|---|
| **AI_safety (animal / barbarian path searches)** | - | 1.9 % | **90.5 %** | 14.0 % | **6.5** | **41 %** |
| - of it **CvPlayer::getBestRoute(Internal)** under NewPathHeuristicFunc | - | - | 64.2 % | <0.5 % | **4.3** | **27 %** |
| AI research choice (doMultipleResearch subtree) | 6.6 % | 28.3 % | - | - | 1.1 | 6.8 % |
| CvPropertySolver (instantiateManipulators 20.9 + solver doTurn 10.0, disjoint in the tree) | - | - | - | 30.9 % | 0.83 | 5.2 % |
| AI_baseBonusVal (mostly inside the research choice) | 5.7 % | 15.7 % | - | 1.0 % | 0.64 | 4.0 % |
| CvGame::doSpawns (enumSpawnPlots 14.5 %) | - | - | - | 16.7 % | 0.45 | 2.8 % |
| doDelayedDeath under updateTimers (real chain; root entries stale) | ~1.6 % | 3.9 % | ~3.0 % | 2.5 % | ~0.4 | ~2.5 % |
| calculateIsStranded | - | <0.5 % | <0.5 % | 8.3 % | 0.22 | 1.4 % |
| **CvCityAI::AI_chooseProduction** | 10.9 % | 3.2 % | - | - | **0.18** | **1.2 %** |
| - CalculateAllBuildingValues (12342-12376 enabler loop inside) | 2.9 % | 0.7 % | - | - | 0.04 | 0.3 % |
| - AI_scoreBuildingsFromListThreshold (4148-4189 enabler loop inside) | 0.8 % | 0.4 % | - | - | 0.02 | 0.1 % |
| AI_outcomeMission | 0.7 % | 0.1 % | - | 1.0 % | 0.04 | 0.2 % |

**Finding 1 (new, the biggest item): the animals' path heuristic recomputes the "best route" on every A* node.**
`NewPathHeuristicFunc` (CvGameCoreUtils.cpp 2425-2460) calls `GET_PLAYER(pGroup->getHeadOwner()).getBestRoute()` for every
land group node; `CvPlayer::getBestRoute` (CvPlayer.cpp 7773-7796) caches the answer in `m_eBestRoute`, but uses
`NO_ROUTE` both as "not computed yet" and as "no route possible" (7778): for a player who can build no route - the animal
players - the cache never holds, and every call runs `getBestRouteInternal` (7836 ff.), a loop over ALL build infos with
`isRouteValid`. Cache resets: `reset` 1003, `doTurn` 3736, `processNewRoutes` 29048. (Code read; "animals have no
route" is my inference, consistent with 54 % SELF time in getBestRouteInternal inside the predators' heuristic.)
Fix sketch: a separate "computed this turn" flag (or a second sentinel) set with `m_eBestRoute`, cleared at the same three
places - ~6 lines, EXACT (same answer). Expected: most of the predators' 4.3 s and parts of beasts / prey / Neanderthals.
This is not in ENGINE_MAP_AIPERF's list; it outranks every item there on this save.

**Finding 2: AIPERF item 1 (enabler scans) is small on this save** - AI_chooseProduction is 0.18 s per turn (1.2 %), the
two enabler loops together ~0.06 s. Item A's suspected 0.3-1.5 s is not there (P save: the AI civs have 1 city each and
the player's 16 cities choose production rarely). It stays EXACT and cheap, but it will not take back round 11's second.

**Finding 3:** the AI civs' biggest piece is the research choice after a completed technology (28 % of their phase,
~1.1 s per turn): `doMultipleResearch -> AI_chooseResearch -> AI_bestTech / AI_techValue / AI_techBuildingValue`, with
`AI_baseBonusVal` 13.6 % SELF in the phase (AIPERF Fix 3 - resource values living several turns - targets exactly this).
**Finding 4:** CvPropertySolver 0.83 s, doSpawns 0.45 s, doDelayedDeath ~0.4 s, calculateIsStranded 0.22 s (1.4 % of the
turn - below decision 8's 2 % bar for rebuilt12's stranded memory), AI_outcomeMission 0.04 s.
**Answer to (b):** the AI running the player's 16 cities and units is 0.6 s per turn (player 0 phase, 4 % of the turn;
its AI_chooseProduction 0.07 s). The turn is the animals (predators alone 42 %), then the AI civs (23 %), the new turn
(17 %).
Caveats: one save, 5 profile windows per phase, a loaded PC (turns 30-100 % slower than TIMING_R11's quiet PC; shares
should hold better than absolute seconds); predators' phase varies 0.7-20.8 s by turn.

- PROFILE_DONE.flag written (see the time stamp of the file).

## 2. Map probes (Python only, installed engine rebuilt14, no test stage; scenario content\r12\bench\scenarios\r12_map_probes.py)

Note: the engine compile may run beside these runs (flag written 18:10) - the probe timings (setPlotType, recalculateAreas) are upper bounds.

- RUN r12_m1 STARTED 18:12:09 (edit run: P1 P2 P3, save to content\r12\bench\saves\m1_edited, then P6, P4, P3b; never saved after the save)
- RESTORED 18:16 (r12_m1): no game process, rebuilt14, no test install, bench state not dirty; "saves checked: 338
  files, 0 new"; PythonErr 0 bytes, 0 HOOKERROR. Edited save `content\r12\bench\saves\m1_edited.CivBeyondSwordSave`
  (2,632,253 bytes, sha1 DA9B07B3E549...; saved in 1.59 s, BEFORE P6 / P4 / P3b), sites `saves\sites_m1.txt`.
  Full log lines: `bench\out\r12_m1\bench.log`, lines "R12M". Map 164 x 164, ocean min area 26, the player owns 248 plots.

### P1 river edges (Los Angeles (53,85), the player's city; run r12_m1)
- Site search (corners within 2 of each of the player's cities that is not on a river): only a JUNCTION site was found
  (no dead-end river corner without water near any such city), so "extend" and "reversed" were NOT run. The isolated edge
  went on the city plot's own east edge (no other dry city had a free one).
- **junction**: corner (54,83), the existing edge ('v',53,82) flows N into it; new edge = east edge of (53,83), flow S
  (into the same corner). `setWOfRiver` 0.1 ms; read back flag 1, dir S. (53,83) riv 10 -> 11 (now river SIDE; it was
  a river plot by the corner before). Unexplained: (52,82), two plots away, yields 2/2/3 -> 2/1/2 (no river field changed
  there; UNVERIFIED cause - look again in a picture session).
- **isolated** (city plot's east edge, flow S): 2.3 ms; (53,85) = the CITY plot riv 00 -> 11, fresh water 0 -> 1,
  commerce +1; (54,85) riv 00 -> 11, fresh water 0 -> 1, commerce +1. Edge read back 1 / S.
- City after both: plot river 1, fresh water 1; **health good 40 -> 40 (unchanged: the fresh-water health is NOT
  refreshed, EARTH A.2 item 3 confirmed)**; bRiver buildings constructible cached / live (live = canConstruct with
  bIgnoreCost, which bypasses the cache, CvCity.cpp 2524): 3/3 -> 7/10, bFreshWater 0/0 -> 2/2. The cache moved too
  (river edges call updatePlotGroupBonus, which flushes the city's cache when a bonus link changes - CvCity.cpp 13276);
  the 7 vs 10 gap is either staleness or the bIgnoreCost difference - the reload run settles it.
- Farm irrigation: the only farm near (52,85) had 9 food before, after, and after the `changeIrrigationCount(+1/-1)`
  refresh - already irrigated, so this probe says nothing about irrigation chains (NOT TESTED in effect).
- Verdict P1: **PASS** for flags, directions, river / river-side / fresh water, yields, city plot eligibility (all live at
  once); stale: city health. Not tested: extend / reversed (no site), irrigation chain.

### P2 polder (35,75) beside Chicago (36,76) - Chicago's ONLY water neighbour
- Before: COAST_TROPICAL, water area 16388 (3,912 tiles), land area 16389 (4,583); a work boat created on (35,74).
- `setPlotType(PLOT_LAND, True, True)` **2.6 ms** -> GRASSLAND, area 16389; `setTerrainType(MARSH, True, True)` **2.5 ms**
  -> MARSH (yields 1/1/0).
- Areas updated LOCALLY: water 3,912 -> 3,911, land 4,583 -> 4,584, land plots 22,962 -> 22,963, 24 areas before and
  after, capital area id unchanged (no full recalculation). The neighbour (34,74) re-terrained SEA_TROPICAL ->
  COAST_TROPICAL (as EARTH B.1 says).
- **Boat on the adjacent plot: alive at (35,74), unaffected - PASS.**
- **Chicago stops being coastal at once** (isCoastal(1/10/26) 1/1/1 -> 0/0/0); coastal buildings constructible cached 8 ->
  8 but live 12 -> **2**: the can-construct cache is STALE (EARTH A.2 item 4 confirmed; flushed in the city's next doTurn).
- Verdict P2: **PASS** (local area update, fast, nothing killed, coast flag live; stale build-list cache as predicted).

### P3 reservoir (46,70) beside Detroit (46,69) (land-locked city; plot flat PLAINS, river side, empty, owned)
- `setPlotType(PLOT_OCEAN, True, True)` **44 ms** -> **COAST_TROPICAL (salt), fresh water 0**, a new 1-tile water area
  32792, isLake 1; areas 24 -> 25. Then `setTerrainType(TERRAIN_LAKE_SHORE (id 35), True, True)` **8.6 ms** -> LAKE_SHORE,
  fresh water 1, yields 3/0/1.
- Neighbours: (45,69) and (45,70) fresh water 0 -> 1 (the lake waters them). River edges: the plot's own east edge (-S)
  is erased with it, so **(47,70) loses its river (riv 11 -> 00, commerce -1)**; edges owned by the other neighbours
  ((46,69) city plot, (46,71)) keep their flags, both stay river plots.
- **Detroit: isCoastal(1) 0 -> 1, isCoastal(10) / (26) stay 0; coastal buildings live 2 -> 12 (cache stale at 2)** - a
  one-tile lake opens 10 coastal buildings here; health good 36 -> 35 (UNVERIFIED which term).
- Verdict P3: **PASS** with the expected engine quirk: `setPlotType` makes SALT coast, `TERRAIN_LAKE_SHORE` must be set
  after it (EARTH E3); the reservoir cuts the river edge the plot owned (design: refuse when it strands a neighbour's
  river - decision 8).

### P6 canal (after the save; never saved)
- **Two adjacent forts across an isthmus: PASS.** IMPROVEMENT_FORT (id 71, bActsAsCity 1) set on A (49,82) (was a FARM)
  and B (49,83) (hills, was a HUNTING_CAMP), both coastal and owned by the player; water at A = a ONE-tile lake (area
  16401), water at B = the sea (area 16388). A work boat created at (50,81) in the lake; `canEnterPlot` A 1, B 1, target
  1. `pushMission(MISSION_MOVE_TO, (49,84))`: the boat moved lake -> A -> B -> (49,84) in the sea, one plot per push (the
  work boat has 1 move; moves restored with `setMoves(0)` between pushes): "alive at (49,82)", "(49,83)", "(49,84)". The
  path finder routed through both forts at once (MOVE_TO accepted the whole path).
- **One fort NOT touching water: refused - PASS.** A (34,79) coastal fort, B (35,79) inland fort: the boat entered A;
  `canEnterPlot(B)` 0; MOVE_TO B -> the boat stayed on A with its moves unspent.

### P4 full area recalculation (after the save; never saved)
- `CyMap().recalculateAreas()` on the 164 x 164 map: **3.59 s** (frozen game; the engine compile may have run beside it -
  an upper bound; EARTH's estimate was 2-6 s). Area count 25 -> 25, but EVERY area id changed (capital area 16389 ->
  32773).
- Maintenance x100, sum over all 35 cities: cached before 41,200 = fresh before 41,200 (dirtied by population +1 / -1 in
  one city per player, CvCity::setPopulation, CvCity.cpp 7002); **cached after 41,200 (the cities' maintenance is not
  even marked dirty by the recalculation)**; fresh after **41,433 (+0.6 %)**: the player (player 0) unchanged at 32,782, the
  AI players +2..+6 % each (e.g. player 17 2,138 -> 2,200, player 8 693 -> 721) = the home-area loss (CvArea::isHomeArea is
  not exposed to Python; maintenance is the visible effect). **The loss is real but small in this game; the player's own
  maintenance is unaffected here** (UNVERIFIED why - likely civics without home / other area modifiers).
- Verdict P4: **PASS (measured)** - cost ~3.6 s, home-area loss confirmed (E2's repair is justified, small effect).

### P3b land terrain under a boat (EARTHAI B2 P3; after P4, never saved)
- Work boat created on the coast plot (39,87) (area 32772, the sea); `setTerrainType(TERRAIN_GRASSLAND, True, True)` from
  Python: **returned after 0.725 s, no crash; the plot became land (area 32773, the main land area); the boat was DELETED
  silently** (`getUnit(id)` -> None; the player's units 57 -> 56). = the erase path of EARTH B.1 / EARTHAI 2.4 (units
  killed, not moved). From a turn hook it does not crash (no build on the stack, as EARTHAI expected); inside a build it
  remains the use-after-free of EARTHAI 2.4 (not tested, needs rebuilt15).
- Surprise: 0.725 s here against 5 ms for the P2 polder - UNVERIFIED whether the unit kill or something else (a full
  area recalculation was not logged here; the ring test of the plot was 2 = local) costs it.

- Game end: "R12M DONE", bench "DONE after 190 s", PythonErr 0 bytes.

- RUN r12_m2 STARTED 18:17:32 (reload run: a copy of m1_edited loaded, the P1-P3 read-backs compared with the edit run; no save)
- RESTORED 18:21 (r12_m2): no game process, rebuilt14, no test install, bench state not dirty; "saves checked: 338 files,
  0 new"; PythonErr 0 bytes, 0 HOOKERROR.

### Save and reload (run r12_m2: a copy of m1_edited loaded, read-backs compared with what r12_m1 recorded right after its edits)
- **P1 / P2 / P3 persist: PASS.** Every recorded field of the 38 plots (plot type, terrain, river / river side, both
  edge flags with directions, fresh water, yields, improvement, lake, coast, owner, units) is identical after the reload;
  the only differences are area TILE COUNTS that the later probes of the same run changed (P2 took a water tile after P1's
  record, P3 a land tile after P2's) - consistent, not a reload effect. Area count 25, the P2 boat alive at (35,74).
- Edge flags read back: junction ('v',53,83) 1 / S, isolated ('v',53,85) 1 / S. The P3 plot: LAKE_SHORE, fresh 1, isLake 1.
- **Los Angeles' health stays 40 after the reload** - the fresh-water health is saved stale and NOT recomputed on load (it
  needs `recalculateModifiers` or the city's `changeFreshWater`; EARTH A.2 item 3: the dig must refresh it itself).
- The can-construct cache is empty after a load, so "cached" is now the TRUE answer: Chicago coastal 2 (the edit run's
  cached 8 was stale, live 2 right), Detroit coastal 7 (cached 2 was stale; my "live" 12 used bIgnoreCost and counts 5
  buildings that fail a cost-type test), Los Angeles bRiver 7 (= the edit run's cached 7: the river edits DID flush that
  cache through the plot-group bonus update; the polder and the reservoir did NOT). Corrected numbers: **a 1-tile lake
  makes 5 more coastal buildings constructible in Detroit (2 -> 7); the dug river edge 4 more river buildings in Los
  Angeles (3 -> 7)**.

- RUN r12_m3 STARTED 18:21:39 (mode rivers2: P1 extend / reversed anywhere in the player's territory + an irrigation-chain test; fresh copy of the newest save, no save)
- RESTORED 18:24 (r12_m3): no game process, rebuilt14, no test install, bench state not dirty; "saves checked: 338 files,
  0 new"; PythonErr 0 bytes, 0 HOOKERROR.

### P1b extend and reversed (run r12_m3, corners anywhere in the player's 248 plots; near Chicago)
- **extend**: dead-end corner (36,79) = the SOURCE of the edge ('h',35,79), which flows W away from it; new edge = east
  edge of (35,79) (a plot with a WOODEN_PALISADE), flow S INTO the source corner (the river now starts one edge further
  up). Read back 1 / S; the corner has 2 edges. Effects at once: (36,79) riv 00 -> 11, fresh 1, commerce +1; (36,78) riv
  00 -> 10 (it touches the corner where the old and the new edge MEET - a diagonal crossing), fresh 1, commerce +2;
  (36,80), already a river plot, **food 4 -> 6** (UNVERIFIED which term - its improvement was not logged; it touches the
  new edge's other end corner).
- **reversed**: dead-end corner (36,81) = the source of ('h',36,81) (flows E away); new edge = east edge of (35,81), flow
  N, i.e. ALSO away from (36,81): two edges flowing out of one corner (a "two sources" conflict). Accepted silently; read
  back 1 / N; (35,80) riv 00 -> 10, fresh 1, commerce +1; (35,81) riv 00 -> 11, commerce +1. No game rule reads the flow
  (EARTH A.1) - consistent; how the exe DRAWS the conflict is for the picture session.
- Verdict P1b: **PASS** (both accepted, read back, effects live). Pictures of extend / junction / isolated / reversed are
  owed by the picture session (the edits are in `saves\m1_edited` for junction / isolated; extend / reversed are not saved).
- P1c (irrigation chain) found no site in this run (too strict: no fresh water within 2); relaxed for the next run.

- RUN r12_m4 STARTED 18:25:23 (mode rivers2 again with the relaxed irrigation-chain site search; fresh copy, no save)
- RESTORED 18:28 (r12_m4): no game process, rebuilt14, no test install, bench state not dirty, 0 new saves. P1b repeated identically (same sites, same diffs); P1c again no site in the player's land (its farmland is watered everywhere).
- RUN r12_m5 STARTED 18:28:43 (rivers2, irrigation-chain site searched in ANY civilization's land; fresh copy, no save)
- RESTORED 18:32 (r12_m5): no game process, rebuilt14, no test install, bench state not dirty, 0 new saves, PythonErr 0.
  P1c ran in player 13's land (edge ('v',76,51), farms placed on (77,52) and (77,53)) but was MIS-DESIGNED: **a plot that
  only touches the END corner of a single edge does not become a river plot** ((77,52) stayed riv 00, fresh 0 - the
  diagonal crossing needs two edges meeting at the corner, CvPlot::updateRiverCrossing; same in r12_m1: only the two edge
  plots changed), and team 13 has irrigation count 0 (no farm chains at all). Fixed: F1 = a plot OF the edge, F2 = its
  outer neighbour, only teams with irrigation.
- RUN r12_m6 STARTED 18:32:15 (rivers2 with the corrected irrigation-chain test; fresh copy, no save)
- RESTORED 18:35 (r12_m6): clean as above. P1c: no site with no irrigation carrier beside F1 / F2 in any irrigating team's land; next run removes the carriers around the site first.
- RUN r12_m7 STARTED 18:35:50 (rivers2, irrigation chain with carriers around the site removed; fresh copy, no save)
- RESTORED 18:38 (r12_m7): no game process, rebuilt14, no test install, bench state not dirty, 0 new saves, PythonErr 0,
  no watcher left, HorizonsDev Hidden. P1c: still no site (an edge with dry corners whose plot F1 and outer neighbour F2
  are flat, free, unwatered and owned by a team with `getIrrigationCount() > 0`). **Irrigation chain: NOT TESTED** - the
  player's land is watered nearly everywhere (rivers x4.5 since 2026-11-18), and I did not log which teams can irrigate at
  all. Code fact for the engineer: the river setters never call `updateIrrigated` (EARTH A.2 item 1); a single edge makes
  only its TWO plots river plots (corner plots need two edges meeting - r12_m5), so a dug edge waters exactly two plots
  plus whatever touches a corner where it joins another edge. Cheapest later test: on a new small map, a farm row beside a
  dug edge (EARTHAI P1's map) instead of the player's save.

## Summary of the probes

| probe | verdict | key numbers / surprise |
|---|---|---|
| P1 junction / isolated (r12_m1) + extend / reversed (r12_m3, r12_m4) | PASS | setter 0.1-2.3 ms; flags, directions, river side, fresh water, yields, city-plot river eligibility live; the city's fresh-water HEALTH stale (also after reload); river-building cache flushed by the river setter itself (3 -> 7 river buildings); a reversed flow is accepted silently; only the edge's two plots become river plots unless the edge meets another |
| P1 save / reload (r12_m2) | PASS | every field identical after reload; the stale health stays stale in the save |
| P1 irrigation chain | NOT TESTED | no dry site in irrigating teams' land |
| P2 polder (r12_m1, m2) | PASS | 2.6 + 2.5 ms, local area update (tile counts +-1, no id change), neighbour sea -> coast, adjacent boat unaffected, Chicago loses its coast at once, build cache stale (8 vs true 2) until the city's turn; persists after reload |
| P3 reservoir (r12_m1, m2) | PASS (quirk) | 44 + 8.6 ms; setPlotType makes SALT coast, LAKE_SHORE must follow (then fresh 1, 1-tile lake, isLake 1); 2 neighbours gain fresh water; the river edge the plot owned is lost (neighbour (47,70) off the river); Detroit isCoastal(1) only, coastal buildings 2 -> 7 (true count after reload), cache stale |
| P3b land terrain under a boat (r12_m1) | PASS (no crash) | the boat is DELETED silently, 0.725 s (vs 5 ms for P2; cause UNVERIFIED) |
| P4 recalculateAreas (r12_m1) | measured | 3.59 s on 164 x 164; every area id changes; maintenance cache not even dirtied; fresh maintenance +0.6 % (AIs +2..6 %, the player 0 %) = home-area loss |
| P6 canal: two coastal forts (r12_m1) | PASS | a work boat went lake -> fort -> fort -> sea by MOVE_TO |
| P6 one fort inland (r12_m1) | PASS (refused) | canEnterPlot 0, MOVE_TO does nothing |

## Harness notes (new, for the next bench work)
- `go12.ps1` kinds A / C (autoplay) work on the newest save; kind B (endturn / turncomplete) STALLS when an AI offers a
  trade (diplomacy screen for the human seat) - see 1 (b).
- `sampler_r12.ps1` with `-Windows N -BeginRegex` + the scenario's spins gives clean per-phase profiles summed over
  several turns (no spin time in the windows; ~65 samples per second).
- Map edits from `onStart` on a loaded save are safe for: river setters, setPlotType / setTerrainType on empty plots,
  setImprovementType, initUnit, recalculateAreas, a terrain flip under a unit (unit deleted). `CyUnit` has no `isNone` and
  its methods do not test for NULL - use `CyPlayer.getUnit(id) is None`; `CyMap.getArea(id)` of a deleted area wraps NULL -
  read areas through plots. `bCarriesIrrigation` / `isIrrigated` are not exposed to Python.
- The PC carried other load all evening (two `gap.exe` computer-algebra processes ~1 core each since 2026-11-29, plus the
  engine compile after 18:10): no timing of this paper is comparable with TIMING_R11's quiet-PC numbers; shares are.

## Files
`content\r12\bench\`: `go12.ps1`, `sampler_r12.ps1`, `phases_r12.py`, `py24_r12.py`, `scenarios\r12_profile.py`,
`scenarios\r12_map_probes.py`, `runs\prof_r12_tA_*.txt`, `runs\prof_r12_tC_*.txt` (the profiles), `runs\*.out`, `saves\
m1_edited.CivBeyondSwordSave` (P1 junction + isolated, P2, P3 applied; for the picture session), `saves\sites_m1.txt`,
`saves\src_newest.CivBeyondSwordSave` (copy of the newest save) and `run_*` copies. Bench outputs `bench\out\r12_tA`,
`r12_tB`, `r12_tC`, `r12_m1` .. `r12_m7`; watcher logs `bench\r11tools\runs\{mem,bg,load}_r12_*.txt`.

## 3. Stage tests without pictures (coordinator's task of 2026-12-01 evening; decision 12)
Engine build linking in c2cbuild15 beside these runs: no timing comparisons except those named.

### Act III - History (batch JK)
- Before: no game, rebuilt14, no test install, bench clean, C: 208 GB free, `integrate.py check` exit 0. Fingerprint
  `content\r12\bench\fp\fp_before_jk.json` (--art): 8,977 files.
- `python tools\test_stage.py install JK`: **exit 0**, exactly the expected lines (log `runs\stage_install_jk.log`):
  HzHistory.py / HzHistoryData.py / HzHistoryText.py copied; core patch `apply_core_patch_jk.py: apply`:
  `CvMainInterface.py: patched (backup ... created)`, `init.xml: patched (backup ... created)`; "test install: 5 files ...;
  2 mod files changed (copies kept)". `status`: batches JK, complete, 5 files present, both files "as installed".
- Probe: `content\r12\bench\scenarios\r12_jk_wrap.py` = the staged `history_probe.py` unchanged (execfile) + P0 (the BUG
  shortcut table at load) + P8 (the main-interface button record `HzHistory._btn`); scn_shots 0.
- RUN r12_jk1 STARTED 18:43:49 (JK stage on; copy of the newest save; values only)
- RESTORED 18:47 (r12_jk1, JK stage still ON for the next run): no game process, bench state not dirty, "saves checked:
  338 files, 0 new"; PythonErr 0 bytes; 0 HOOKERROR; peak virtual 3,061 MB (largest free block >= 967 MB).
- **r12_jk1 results (copy of the newest save, turn 1487, 1024x768): RESULT PASS.**
  - P0 / P2 hot key: **the BUG shortcut "Alt Ctrl H" is registered by init.xml at load** (handler `onHotKey`, "by init.xml:
    True"). The key itself was NOT pressed: Civ4 reads the keyboard of the focused window, and the bench window stays
    behind the player's windows - the probe called the registered handler exactly as `BugEventManager.onShortcutHandler`
    does. A real key press is owed by the picture session (or the player).
  - P8 main-interface button: `HzHistoryBtn` record {x 210, y 22, dx 24, at 162} - created by the CvMainInterface block
    and placed by `mainButton` (at = x - 2 dx: no debug / parallel-map button). Widget query only, no picture.
  - P2 first opening (build + draw) **130 ms**; P3 read times: replay 24 ms (301 of 1,184 messages are type 0/1),
    buildings 54 (notable 37, ordinary 11, owned scan 5 ms over 263 owned types), write 33, ledger 11, total 127 ms; a
    raw replay re-read 3.4 microseconds per message. Binding `getEventOccuredTurn`: absent (rebuilt14, as expected).
  - P4 second opening from the cache **0 ms**; rebuild after the cache is dropped 38 ms.
  - P5 pages: Prologue 3 ms (529 characters), I. Prehistoric 5 ms (1,498), II. Ancient 7 ms (2,475); Ledger 11 ms, 155
    rows; a 50 KB page 5 ms. Registered under screen id 120: True; hideScreen -> not active, onClose arrived (page widgets
    dropped); reopened by the hot-key function in 3 ms; closed again.
  - P6 record table `HzHistory` 26 bytes pickled (the record starts at the install); game script data 3,875 bytes.
    Timed saves (written into the run folder, then moved to `content\r12\bench\saves\probe_a_without / probe_b_with3000`):
    without 1,154 ms / 2,631,721 bytes; with 3,000 synthetic entries 1,062 ms / 2,662,814 bytes (+31 KB, time within
    noise: -92 ms on a busy processor) - **the record costs no measurable save time**.
  - P7 HzHistory errors: none; the book as text `bench\out\r12_jk1\history_book.txt` (6,114 bytes: "A HISTORY OF AMERICA",
    prologue + two chapters).
- RUN r12_jk2 STARTED 18:47:25 (JK stage on; a NEW Duel game, turn 0: empty book)
- RESTORED 18:50 (r12_jk2): no game process, bench state not dirty, "saves checked: 338 files, 0 new", PythonErr 0 bytes.
- **r12_jk2 results (a NEW Duel game, C2C_Sol 88 x 88, turn 0, Rome): RESULT PASS - the empty book does not raise.**
  Shortcut registered by init.xml; button record {at 210} (no debug button); first opening 81 ms (ledger 39, write 28);
  cache 0 ms, rebuild 14 ms; Prologue "The history of the people of Rome begins now. Nothing has been recorded yet.",
  chapter "I. The Prehistoric Era ... Nothing has been recorded yet."; Ledger 155 rows (summary lines "69 capstones, none
  built yet" ... "6 pack civic categories, 6 in use", "(Show what lies ahead: 149 more rows)"); 50 KB page 14 ms; close /
  onClose / reopen as in jk1; saves 241 / 248 ms (777 KB, +30 KB with 3,000 entries); errors none.
- `python tools\test_stage.py remove` (18:51): **exit 0**, the expected lines - `apply_core_patch_jk.py: revert`,
  "CvMainInterface.py: JK blocks removed / backup identical to the reverted file: removed", the same for init.xml, both
  "byte-identical to before the test install", "test install removed: 3 files, 0 empty art folders, 2 changed mod files
  checked" (R12_TOOLS.md says "5 files": the other two are the `.pre-horizons.bak` backups, removed by the revert - not a
  fault). `status`: no test install. Fingerprint after (`fp\fp_after_jk.json`): **"added 0, removed 0, changed 0,
  unchanged 8977"**. `integrate.py check`: exit 0.
- **Verdict Act III stage: PASS** (install, both probes, removal byte for byte - the first time on the real game).
  Owed to the picture session: the real Alt+Ctrl+H key press, the button and every page at 1366 / 1600 / 1920.

### Act II - Skylines (batch VK)
- Fingerprint before (`fp\fp_before_vk.json`, --art): 8,977 files (= after JK).
- `python tools\test_stage.py install VK` (18:52): **exit 0**, exactly the expected lines (log `runs\stage_install_vk.log`):
  three `skyline:` lines (Pantheon LSYSTEM_3x3 fScale 4.0 / 1.00, Stelae of Aksum 2x2 4.0 / 1.20, Step Pyramid 4x4 4.0 /
  0.70), "Horizons_CIV4ArtDefines_Building.xml swapped for the art build's --skyline=VK bytes (sha256 3b4d6ae7892c ->
  e58c8167b839)", "6 art files copied", "test install: 6 files". `status`: VK complete, art define "as installed, 3 wonder
  models".
- Probe: `content\r12\bench\scenarios\r12_vk_wrap.py` = the staged `skyline_probe.py` unchanged (execfile) with
  `shot()` replaced by a log line and `pictures()` replaced by camera visits (default and close zoom, 4 s each) and a
  city-screen open / close per city - no picture, no Civilopedia; `check()` defined (the hook has none).
- RUN r12_vk1 STARTED 18:51:47 (VK stage on; new Duel game, scn_mode=new scn_layout=a)
- RESTORED 18:55 (r12_vk1, VK stage still ON): no game process, bench state not dirty, "saves checked: 338 files, 0 new".
- **r12_vk1 (new Duel game C2C_Sol 88 x 88, layout a): PASS as values.** The three wonders loaded with their art defines
  (Step Pyramid index 6442 `ART_DEF_BUILDING_HZ_STEP_PYRAMID`, Stelae of Aksum 6771, Pantheon 6460). Flat city Rome
  (43,36) GRASSLAND pop 8 granted Step Pyramid + Stelae of Aksum + Great Pyramid (stock 4x4); hill city Ostia (39,40)
  HILL DUNES pop 8 granted Pantheon + Stonehenge. Camera at both cities at default and close zoom (4 s each) and both city
  screens opened / closed: **no crash, no dialog**; "SKY CHECK OK: no call failed". PythonErr 0 bytes. **No XML error**;
  `xml.log` byte-identical to the JK run's (no new line); `resmgr.log` names 7 failed textures, all core ones also failing
  without the stage (Eurasian_Jav_Thrower, bag, Wheat_farm_base, plantation2a, shrine_Water) - **none of the hz_wm models
  or textures**. Memory (memwatch11): peak virtual 2,774 MB, largest free block >= 1,239 MB (the JK new game: 2,709 MB /
  1,318 MB - same map, a different scenario; +65 MB is within what the extra wonders and city art explain; UNVERIFIED as
  a model-only cost). Whether the models DRAW is for the picture session.
- RUN r12_vk2 STARTED 18:55:20 (VK stage on; new Duel game, scn_layout=b: every model on the other ground)
- RESTORED 18:58 (r12_vk2, VK stage still ON): no game process, bench state not dirty, 0 new saves.
- **r12_vk2 (same map, layout b): PASS as values** - flat Rome: Pantheon + Stonehenge; hill Ostia: Step Pyramid + Stelae of
  Aksum + Great Pyramid; camera and city screens without crash; CHECK OK; PythonErr 0; `xml.log` identical; `resmgr.log`
  names no hz_wm file; peak virtual 2,783 MB, largest free >= 1,255 MB. So every model has been placed on flat AND hill
  ground once (as values).
- RUN r12_vk3 STARTED 18:58:44 (VK stage on; copy of the newest save, scn_mode=save)
- RESTORED 19:01 (r12_vk3, VK stage still ON): no game process, bench state not dirty, 0 new saves, PythonErr 0.
- **r12_vk3 (copy of the newest save, turn 1487): "save: 0 city(ies) of the human player 0 and 0 of other players own one
  of the three"** - no city in the player's game owns the Step Pyramid, the Stelae of Aksum or the Pantheon yet. Then a
  **FAULT in the staged probe**: `skyline_probe.py` line 241 (saveMode, the grant path) calls `cap.isNone()` - CyCity has
  no `isNone` -> AttributeError, nothing granted, no camera visit (the run ended cleanly otherwise). Not changed in
  staging (r12-model-probe's file); patched in memory by my wrapper (`if cap is not None:`) for the next run.
- RUN r12_vk4 STARTED 19:01:47 (VK stage on; copy of the newest save, scn_mode=save, the grant path patched in memory)
- RESTORED 19:05 (r12_vk4): no game process, bench state not dirty, 0 new saves, PythonErr 0.
- **r12_vk4 (save mode again, grant path patched): PASS as values.** No city owns one of the three; the probe GRANTED the
  Step Pyramid to the capital **Washington D.C. (40,80), flat PLAINS, pop 13** (the copy is never saved); camera visits
  and the city screen without crash; CHECK OK; `resmgr.log` names no hz_wm file; peak virtual 3,061 MB, largest free
  block >= 967 MB during play (= the unstaged save runs: 3,047-3,061 MB). **For the picture session: none of the
  player's cities owns a VK wonder at turn 1487** - the models must be granted there (capital Washington D.C. (40,80) flat;
  Detroit (46,69) is a HILL city of the player's, seen in r12_m1).
- `python tools\test_stage.py remove` (19:06): **exit 0** - "skyline: ... Horizons_CIV4ArtDefines_Building.xml VERIFIED
  byte-identical to before the test install (sha256 3b4d6ae7892c)", "test install removed: 6 files, 3 empty art folders"
  (= R12_TOOLS.md). `status`: no test install; the hz_wm folders are gone. Fingerprint after (`fp\fp_after_vk.json`):
  **"added 0, removed 0, changed 0, unchanged 8977"** against before-VK AND against before-JK. `integrate.py check` exit 0;
  `dllswap.py status` rebuilt14.
- **Verdict Act II stage: PASS** (install, three runs, removal byte for byte - the first time on the real game). One
  fault in the staged probe (CyCity.isNone in the save mode's grant path, line 241) - for r12-model-probe to fix.

### State at the end of this task (19:06)
No game process, rebuilt14, no test install, bench state not dirty, no watcher, fingerprint = before the task (8,977
files, 0 / 0 / 0), `integrate.py check` exit 0. New: `scenarios\r12_jk_wrap.py`, `scenarios\r12_vk_wrap.py`, kind NEW in
`go12.ps1`, `fp\*.json`, `runs\stage_*.log`, `saves\probe_a_without / probe_b_with3000` (copies of the player's game).

## 4. Shot list for the ONE picture session (prepared; nothing run)
Preconditions: the player has agreed; display awake, session unlocked; `test_stage.py install VK JK` (one stage, both
batches) BEFORE the session (background); every run with `ctl:wake=1 ctl:front=1` and a `frontwhen` line written AFTER
the scenario's heavy work (round 11's lesson); bgguard NOT started for these runs; the window is brought in front only
from that line to the run's end, then the foreground is given back. Launch + INIT (~95 s) happen behind, so the six runs
cost about 17 minutes of foreground in about 35 minutes of wall time. After the last run: `test_stage.py remove`,
fingerprint 0 / 0 / 0, `integrate.py check`. Every picture is LOOKED at (Read tool) and described in this paper.

| # | run (resolution) | game | what is pictured | ~foreground |
|---|---|---|---|---|
| S1 | `r12p_earth` 1600x900 | copy of `saves\m1_edited` (P1 junction + isolated at Los Angeles, polder at Chicago, reservoir at Detroit, all saved) | (a) Los Angeles (53,85) isolated edge on the city plot, default + close; (b) the junction (53,83) close; (c) LIVE REDRAW: picture of (35,79)-(35,81) near Chicago, then set the extend edge ('v',35,79) S and the reversed edge ('v',35,81) N from the scenario, picture again without reload (extend + reversed + live redraw in one); (d) the polder (35,75) beside Chicago, default + close (marsh, the new coast line, neighbour sea -> coast colour); (e) the reservoir (46,70) beside Detroit, default + close (lake shore, the river ending in it); then the VK models in the player's own cities: grant Step Pyramid + Stelae of Aksum to Washington D.C. (40,80, flat) and the Pantheon to Detroit (46,69, hill); each at default / close / far + city screen | 5 min, ~20 pictures |
| S2 | `r12p_sky_a` 1600x900 | new Duel map, `skyline_probe.py` scn_mode=new scn_layout=a (as staged, pictures on) | flat Rome: Step Pyramid + Stelae + Great Pyramid (stock 4x4 for scale); hill Ostia: Pantheon + Stonehenge; default / close / far, both city screens, the three Civilopedia pages | 3 min |
| S3 | `r12p_sky_b` 1600x900 | same map, scn_layout=b | the same models on the other ground | 2.5 min (no Pedia) |
| S4 | `r12p_hist_1366` 1366x768 | copy of the newest save, `history_probe.py` scn_shots=1 | Prologue, chapters I-II, Ledger top, the 50 KB page; the main-interface History button (hover tooltip) | 2 min |
| S5 | `r12p_hist_1600` 1600x900 | same | the same pages + the REAL key press: once the window is in front, Alt+Ctrl+H sent by SendInput to the bench's own window (allowed input: the bench's game window only) - screen opens; again - it closes; ESC | 2.5 min |
| S6 | `r12p_hist_1920` 1920x1080 | same | the same pages | 2 min |

Checks by eye per notes_JK.md section 6 items 1-9 (title, tabs at 1366, chapter list, painting 3:2, fonts, prev / next,
Ledger columns, ESC / Exit, button place) and per model: footprint inside the lot, scale against the Great Pyramid /
Stonehenge, no floating on hills, no z-fighting with the city ground, texture present. Known risk: a wrong NIF kills the
exe (round 10's KFM rule) - if S2 dies, that is the finding; S1's river / map pictures come first so they are not lost.

## 5. PICTURE SESSION (the player's approval, coordinator's message of 2026-12-01 evening)
Rules kept: the game window in front only from the scenario's "SCENARIO onStart done" line to the run's end (bench.py
`ctl:front=1 ctl:frontwhen=...`, display woken by `ctl:wake=1`), foreground given back by bench.py; no bgguard in these
runs; input only into the bench's own window through `content\r12\bench\input12.py` (guards: game window = foreground,
point over the game process; cursor put back); no whole-screen capture (the harness grabs the game window only). Session
unlocked (deskstate). Tools: `go12.ps1 -Kind PIC`, scenarios `r12_vk_pic.py`, `r12_earth_pic.py`, `r12_jk_pic.py`.

### Stage VK for the pictures
- Fingerprint before `fp\fp_before_pic_vk.json` (8,977 files). `test_stage.py install VK`: exit 0, "swapped ... (sha256
  3b4d6ae7892c -> e58c8167b839)", "6 art files copied", "test install: 6 files".
- RUN r12_pic_sky_a STARTED 19:10:46 (PICTURES, foreground; new Duel map, layout a, 1600x900)
- r12_pic_sky_a and _a2 did NOT start (19:10 / 19:21): a launcher fault of mine (a CR character in go12.ps1's new PIC line - the Bash tool's backslash trap); no game was launched, bench state clean, stray memwatch processes stopped. Fixed.
- RUN r12_pic_sky_a3 STARTED 19:21:06 (PICTURES, foreground; new Duel map, layout a, 1600x900)
- r12_pic_sky_a3 did not start either (the same CR, still in the file; now rewritten: 0 CR bytes). No game launched.
- RUN r12_pic_sky_a4 STARTED 19:21:55 (PICTURES, foreground; new Duel map, layout a, 1600x900)
- RESTORED 19:27 (r12_pic_sky_a4): no game process, bench state not dirty, 0 new saves, foreground given back. 17 of 17 pictures OK.
- RUN r12_pic_sky_b STARTED 19:28:02 (PICTURES; layout b; units removed from the city plots; rotations at zoom 0.12)
- RESTORED 19:33 (r12_pic_sky_b): clean, 17 of 17 pictures OK.
- RUN r12_pic_sky_save STARTED 19:34:11 (PICTURES; copy of the newest save; Step Pyramid + Stelae granted to Washington D.C., Pantheon to Detroit; units on those plots removed in the copy)
- RESTORED 19:40 (r12_pic_sky_save): clean, 18 of 18 pictures OK.
- RUN r12_pic_sky_solo STARTED 19:41:21 (PICTURES; new map; the Step Pyramid ALONE in the flat city, Step Pyramid + Stelae in the hill city)
- RESTORED 19:47 (r12_pic_sky_solo): clean, 17 of 17 pictures OK. Stage VK removed (19:49): exit 0, "skyline: ...
  VERIFIED byte-identical (sha256 3b4d6ae7892c)", "test install removed: 6 files, 3 empty art folders"; fingerprint
  `fp\fp_after_pic_vk.json` vs before: **added 0, removed 0, changed 0, unchanged 8977**; `integrate.py check` exit 0.

### Skylines - what the pictures show (runs r12_pic_sky_a4, _b, _save, _solo; 69 pictures, all "OK pw2 1600x900")
Contact sheets: `bench\out\r12_pic_sky_*\sheet_*_0N.png`; crops `bench\out\r12_pic_sky_b\crop_turns.png`,
`r12_pic_sky_save\crop_turns.png`, `r12_pic_sky_solo\crop.png` (close / turn 90 / 180 / 270 of each city). Camera turns
work (`CyCamera.SetBaseTurn` 90 / 180 / 270, read back 90 / 180 / -90, put back to 0).
- **Step Pyramid of Djoser (4x4, fScale 4.0): DRAWN - PASS on flat, NEEDS WORK on a hill.** Alone in a city
  (`r12_pic_sky_solo`): a six-step pyramid inside its white enclosure wall, clearly Djoser's complex, the largest thing in
  the city (the enclosure about 5-6 houses wide - right against the houses; the stock Great Pyramid in `_b` is of the
  same order). Flat Rome (`flat_close`, `flat_turn90/180`): sits on the ground; the city's own wheat-field decorations
  grow through the enclosure (cosmetic clutter, the lot does not clear them). Hill Ostia (`hill_close`, `hill_turn90/180/
  270`): the enclosure stands as a flat platform with a tall dark skirt on the downhill sides - **it reads as a raised
  slab/box on the slope** (the model's base is flat and deep). Fix candidates for the model maker: a shallower base or a
  smaller footprint on hills; or accept.
  **Lot competition: a pop-8 city drew only ONE of two 4x4 wonders.** Layout a (flat: Step Pyramid + Great Pyramid) and
  b (hill: the same) each show one pyramid only - in `_b` the gold-capped stock Great Pyramid, in `_a4` (a unit hid
  most of it) a stepped one. In the player's capital Washington D.C. (pop 13, many wonders, `save_capital_*`) the granted
  Step Pyramid is **not drawn at all** (the Stelae are). So in the player's real cities the 4x4 Djoser will often lose its
  lot - decision 5's "visibility priority only if the crowded-city test shows a need": **the test shows the need for the
  4x4 models.**
- **Stelae of Aksum (2x2, fScale 4.0 / 1.20): DRAWN - PASS.** Grey granite stelae, one tall and shorter ones, with a
  fallen stele lying as a grey wedge beside them (`r12_pic_sky_b\crop_turns.png`, `_solo` hill); about as tall as the
  Great Pyramid, standing on the ground on flat and hill, also drawn in Washington D.C. among its many buildings
  (`save_capital_turn90/180`: the tall grey column). Facing consistent from all four sides.
- **Pantheon (3x3, fScale 4.0 / 1.00): DRAWN - PASS.** Dome with oculus and the columned portico, about three houses
  wide, larger than Stonehenge beside it (`r12_pic_sky_a4\hill_close`); flat Rome (`_b flat_close`, the dome among the
  wheat) and hill Ostia both grounded; in the player's Detroit (pop 1, hill city, `save_hillcity_close`) at the edge of
  the town on the slope, grounded, no slab. Facing: the portico turns with the city layout, nothing odd.
- City screen pictures show the governor's City Management panel over the city view (C2C / governor behaviour, not
  the models); Civilopedia pages of the three: picture, text, cost all present (`pedia_djoser / aksum / pantheon`).
- No crash, no XML error, `resmgr.log` names no hz_wm file in any run.

### Earth pictures (no stage; installed game)
- RUN r12_pic_earth STARTED 19:51:19 (PICTURES; fresh copy of the newest save; every edit live with a picture before / right after; then saved to saves\pic_earth.CivBeyondSwordSave)
- RESTORED 19:58 (r12_pic_earth): clean, 21 of 21 pictures OK, 0 new player saves; edited game saved to saves\pic_earth.CivBeyondSwordSave.
- RUN r12_pic_earth_reload STARTED 19:59:42 (PICTURES; a copy of pic_earth loaded; the same places)
- RESTORED 20:05 (r12_pic_earth_reload): clean, 13 of 13 pictures OK, 0 new player saves.

### Earth - what the pictures show (runs r12_pic_earth (live), r12_pic_earth_reload; 34 pictures)
Before / after crops: `bench\out\r12_pic_earth\pairs_rivers.png`, `pairs_rivers2.png`, `pairs_works.png`; reload
pictures `bench\out\r12_pic_earth_reload\shots\*_reload.png`. (`interface("hideall")` does not hide units and city
bars in this build - units stand in some frames.)
- **Live redraw: PASS for all four river kinds** - the river mesh appears in the frame taken 3 s after the Python call,
  no reload needed:
  - isolated (the east edge of Los Angeles' plot): a new river stretch beside the city, drawn as one continuous channel
    down to the coast, no gap (`river_isolated_before / _after`).
  - junction ((53,83), a third edge into a corner of an existing river): a tributary branching off the existing river,
    joined, no gap (`river_junction_*`).
  - extend (upstream at the source corner (36,79)): the frayed "source" ends of the old river disappear and the river
    continues as one channel to the north - the join is clean (`river_extend_*`).
  - reversed (a second edge flowing OUT of a source corner): drawn like the extend case, continuous; the flow conflict
    is not visible (the exe draws no flow direction we could see at this zoom) (`river_reversed_*`).
  - After the reload every river looks as it did live (`*_reload`): no gap, no missing mouth, nothing changed by the load.
- **Polder: PASS** - the coast plot turns into land with a beach rim and the marsh texture at once; the coastline is
  redrawn smoothly around it, the neighbour water lighter (new shallow coast) (`polder_before / _after`, `_reload` the same).
- **Reservoir: PASS with a remark** - the plot becomes light-blue shallow water (lake shore colour), the river ending
  in it (the old river line beside it runs into the new water); trees on the neighbour plots untouched. Remark: a boat
  model appears on the new lake beside Detroit in the live and the reload picture, although no unit was on the plot -
  very likely the city's coastal decoration (Detroit became "coastal" by the lake, the city art then adds a boat);
  UNVERIFIED (`reservoir_after`, `reservoir_reload`).
- **Canal: values PASS, picture weak** - the log shows the boat on fort B (49,83) after two MOVE_TO pushes; in
  `canal_reload` fort B (a castle model on the coast) has a ship hull drawn at its foot, fort A below it, the sea above.
  The live close frame (`canal_ship_on_fort`) came out as a much closer view (the camera followed the moving unit) and
  shows little. Good enough to say "a ship stands in the fort"; a better frame needs a fixed camera after the move.

### History pictures (stage JK)
- Fingerprint before fp\fp_before_pic_jk.json = after VK removal (0/0/0). test_stage.py install JK: exit 0, the expected lines.
- RUN r12_pic_hist_1366 STARTED 20:06:59 (PICTURES; copy of the newest save; 1366x768; scn_shots=1; input12 for the real key press and the hover)
- RESTORED 20:12 (r12_pic_hist_1366): clean, 10 of 10 pictures OK; input12: 2 key presses + 1 hover sent into the foreground game window, cursor put back.
- RUN r12_pic_hist_1600 STARTED 20:13:31 (PICTURES; 1600x900; the screen closed by the scenario before the hover)
- RESTORED 20:18 (r12_pic_hist_1600): clean, 10 of 10 pictures OK.
- RUN r12_pic_hist_1920 STARTED 20:18:51 (PICTURES; 1920x1080)
- RESTORED 20:24 (r12_pic_hist_1920): clean, 10 of 10 pictures OK. Stage JK removed (20:25): exit 0, "JK blocks removed"
  x2, both files "byte-identical to before the test install", "test install removed: 3 files". Fingerprint
  `fp\fp_after_pic_jk.json`: **added 0, removed 0, changed 0, unchanged 8977** against before-JK-pictures AND against
  the state before this whole evening's stage work (`fp_before_jk.json`). `integrate.py check` exit 0.

### History - what the pictures show (runs r12_pic_hist_1366 / _1600 / _1920, 30 pictures; sheets
`bench\out\r12_pic_hist_*\sheet_*`, `r12_pic_hist_1366\ledger_pair.png`, `r12_pic_hist_1600\hover_crop.png`)
- **Book, first page (Prologue): PASS** at all three widths - title "A History of America" centred, tabs Book / Ledger /
  Exit at the top right without overlap even at 1366, chapter list on the left readable, the selected entry highlighted,
  "next chapter >>" at the bottom (`hist_*_page00`).
- **Chapter with a painting: PASS with one fault** - the painting keeps 3:2 (300 x 200 at 1366, 360 x 240 at 1600, ~360
  x 240 at 1920), "The age in numbers" wraps beside it, the body below is readable, a scroll bar appears for the long
  chapter II at 1600, prev / next links at the bottom (`hist_*_page01/02`). **FAULT (cosmetic, all widths): the caption
  under the painting is one line too short** - its second line ("Washington D.C., 23014 BC" / "D.C., January 13, 8975
  BC") is cut in half, with a tiny scroll arrow beside it. Fix in HzHistory: a caption box two lines high (or a shorter
  caption).
- **Ledger, both toggle states: PASS** (`hist_*_ledger_begun / _ledger_ahead`, side by side `ledger_pair.png`): begun view
  = one summary line per section plus the begun rows (Spirit of the Tablet 15558 BC, Cradle of Humankind built in
  Washington D.C. 37212 BC, the six pack civic categories), "[Show what lies ahead]"; ahead view = every row ("the Loom:
  The Textile Institute - not built" ...), "[Show only what has begun]", a scroll bar; columns Part / Name / Standing /
  When wide enough at 1366; section names only on the first row of a section.
- 50 KB page: drawn (`hist_*_long50k`).
- **Real Alt+Ctrl+H key press: OPENS the screen - PASS** (all three runs: the key sent by SendInput into the foreground
  game window, screen closed before, open after: "after the real Alt+Ctrl+H press (screen was closed): screen open True",
  picture `hist_*_key_open`). **FAULT: a second Alt+Ctrl+H while the screen is open does NOT close it** (three of three
  runs: "after the second Alt+Ctrl+H press: screen open True"; notes_JK item 7 expects open AND close). Probably the open
  screen takes the keyboard and BUG's shortcut handler never sees the key; the screen's own `handleInput` would have to
  close on Alt+Ctrl+H (ESC / Exit were not pressed in this session).
- **Main-interface button: PRESENT** - a parchment icon, the sixth button of the top-left row right of the others, at
  1366 / 1600 / 1920 (`hist_*_button_hover`, `hover_crop.png`); record x 210, at 162, y 22. **Hover text NOT captured**:
  the cursor was held 6 s on (174,34) of the client area (input12: "OK hover ... cursor put back"), but no tooltip is in
  the frame - either SetCursorPos without a real mouse movement does not fire the game's hover, or the point missed the
  button by a few pixels; owed to a human look (needs nothing more than a mouse over the button).

### Session summary
9 picture runs (4 Skylines, 2 Earth, 3 History; three earlier launches of the first one failed in my launcher before
any game started), 133 pictures, every one
answered "OK pw2" (no white / black frame). The game was in front only from each scenario's start to its end; the
foreground was given back after every run (bench.py), cursor put back after the hover; no click anywhere.
**End state (20:26):** no game process, rebuilt14, no test install, bench state not dirty, no watcher left, fingerprint
0 / 0 / 0 against the state before the stage work, `integrate.py check` exit 0, HorizonsDev Hidden, 0 new files in the
player's Saves (every run).

## 6. Act III re-test and install (coordinator's task after decision 20)

### Re-test of the History screen (r12-history's third pass, notes_JK.md section 10)
- Before: no game, rebuilt14, no test install, bench clean; governor markers CvEventManager.py 8 / CvMainInterface.py 16
  / CityGovernor.py 5 lines, `governor\check_bindings.py` "0 missing"; fingerprint `fp\fp_before_jk3.json` = the state
  after the picture session (0 / 0 / 0).
- `test_stage.py install JK`: exit 0; now **7 files**: the three HzHistory*.py, `Modules\Horizons\
  Horizons_JK_CIV4ArtDefines_Interface.xml` (the define INTERFACE_HZ_HISTORY_BUTTON) and `Art\Interface\Buttons\
  Horizons\hz_history_button.dds` - **a STAND-IN picture** ("1 pictures: 0 painted, 1 stand-ins copied from existing
  pictures": the painted book icon exists only as `art\out\r12_jk\*.png`, not promoted into art\prod), plus the two
  .pre-horizons.bak backups; both mod files patched.
- Tools: `input12.py` now also `R12IN GLIDE x y hold` (the pointer glides in 16 small relative SendInput moves into the
  point) and `R12IN KEY ESC`; scenario `scenarios\r12_jk3_pic.py`.
- RUN r12_pic_hist3 STARTED 20:36:33 (PICTURES, foreground; copy of the newest save; 1600x900)
- RESTORED 20:41 (r12_pic_hist3, JK stage still ON): no game process, bench state not dirty, 0 new saves, PythonErr 0.
- **r12_pic_hist3 results (1600x900, copy of the newest save): RESULT FAIL (one item).**
  - **Caption: PASS** - two full lines under the painting ("The Colossus of Djehutihotep, in Washington D.C.," /
    "23014 BC"), the body below it (`bench\out\r12_pic_hist3\caption_crop.png`, `shots\hist3_1600_page01_caption.png`).
  - **Icon: the STAND-IN** (the stage copied an existing picture for `hz_history_button.dds`): an open book with a quill,
    sixth button of the top-left row; the define resolves (`INTERFACE_HZ_HISTORY_BUTTON` -> Art/Interface/Buttons/
    Horizons/hz_history_button.dds). The painted icon is not in art\prod yet.
  - **K1 a real Alt+Ctrl+H opens: PASS. K3 a real Esc closes: PASS.**
  - **K2 a second real Alt+Ctrl+H while open: FAIL - the screen stays open** (and a third press also leaves it open);
    `HzHistory._errors` none, PythonErr empty.
  - **Hover: NOT SEEN again** - the pointer glided in 16 small SendInput moves and ended within 2 px of the button
    centre (176,36) (input12: "glide ended at screen (338,137) for target (336,138)"), held 7 s; no tooltip in the frame
    taken 3.5 s after (`hover_crop.png`).
- Diagnosis run next: every input event that reaches the History screen's and the main interface's `handleInput`,
  logged (in-memory wrappers, `scenarios\r12_jk3_diag.py`).
- RUN r12_pic_hist3d STARTED 20:41:57 (PICTURES + input log; same steps)
- RESTORED 20:47 (r12_pic_hist3d): no game process, bench state not dirty, 0 new saves, PythonErr 0 bytes.
- **Diagnosis (r12_pic_hist3d, `bench\out\r12_pic_hist3d\bench.log` lines "HIST3IN"): the same result (K1 PASS, K2 FAIL,
  Esc PASS, no hover), and the exact input events:**
  - While the History screen is OPEN, a real key press reaches `HistoryScreen.handleInput` as **notify code 6** (not 16 /
    17), `getData()` = the key (KB_H = 20, Alt = 56, Ctrl = 45, Esc = 1), **`getID()` 1 on key down and 0 on key up**,
    and the modifiers in **`isAltKeyDown()` / `isCtrlKeyDown()`** (1 / 1 on the H of Alt+Ctrl+H); `getFlags()` 0 and
    `InputData.instance.getModifierKeys()` [True, True, False] on the downs. After the code-6 up of each key a code 17
    (key up) with the same data follows, modifiers 0.
    Second Alt+Ctrl+H: `code 6, Data 56, ID 1, alt 1` / `code 6, Data 45, ID 1, alt 1 ctrl 1` / **`code 6, Data 20,
    ID 1, alt 1 ctrl 1`** / `code 6, Data 20, ID 0` / `code 17, Data 20` / ... - the screen's handler waits for code 16
    with KB_H, which never comes while it is open: **fix for r12-history: close on notify code 6, getData() == KB_H,
    getID() == 1, isAltKeyDown() and isCtrlKeyDown()** (the opening press's own echo arrives as code 16 events with no
    modifiers right after the screen opens and must stay ignored, as now).
  - Esc: `code 6, Data 1, ID 1` / `code 6, Data 1, ID 0` to the screen, then code 17 Data 1 to the main interface -
    the screen closes (works).
  - Hover: the main interface's `handleInput` received NO event for `HzHistoryBtn` (no code 4 "mouse enter"), although
    the pointer glided to (176,36) (the button spans x 162-186, y 22-46 at that moment). So the tooltip block never ran.
    UNVERIFIED whether the exe gives a WIDGET_GENERAL image button a mouse-enter at all here, or whether the
    SendInput movement does not count as hover for it; the neighbouring BUG buttons were not hovered for comparison.
- Stage JK removed (20:48): exit 0, "JK blocks removed" x2, both files "byte-identical to before the test install",
  "test install removed: 5 files" (+ the two backups by the revert); fingerprint `fp\fp_after_jk3.json` vs before:
  **added 0, removed 0, changed 0, unchanged 8977**; `integrate.py check` exit 0; governor markers unchanged
  (CvEventManager.py 8, CvMainInterface.py 16, CityGovernor.py 5), `check_bindings.py` "0 missing"; rebuilt14.

### Verdict and STOP
Step 1 did NOT pass (the second Alt+Ctrl+H does not close; the hover text was never seen). As ordered, **the real
install of Act III was NOT started**: the game is in the restored state (round 11 installed, no stage, rebuilt14,
fingerprint = before). The install record `content\r12\INSTALL_R12.md` says so. What would unblock it: r12-history's
fix of the close key (the facts above), then one more short re-test (r12_jk3_pic.py, ~4 min). Open for a human: the
hover text (one mouse movement over the button).

### Re-test 2 (r12-history's fourth pass, notes_JK.md section 11)
- Before: no game, rebuilt14, no stage, bench clean; fingerprint `fp\fp_before_jk4.json` = after re-test 1 (0 / 0 / 0).
- `test_stage.py install JK`: exit 0, 7 files, **"1 pictures: 1 painted"** (the book icon from art\prod), both mod files
  patched.
- Scenario `scenarios\r12_jk4_pic.py`: six real Alt+Ctrl+H in a row (open / close x3), then open + real Esc, then the
  button's click function + Esc; pictures of the button and of the open screen.
- RUN r12_pic_hist4 STARTED 20:54:14 (PICTURES; copy of the newest save; 1600x900)
- RESTORED 20:59 (r12_pic_hist4): clean, 2 of 2 pictures OK, 0 new saves, PythonErr 0 bytes.
- **Re-test 2 results: RESULT PASS.** Six real Alt+Ctrl+H in a row: open / close / open / close / open / close, each
  state checked (all OK); press 7 opens, a real Esc closes; the button's click function opens, Esc closes;
  `HzHistory._errors` none. **The painted book icon** (open book, red ribbon, quill, on the round HUD button) shows as the
  sixth button of the top-left row (`bench\out\r12_pic_hist4\button_crop.png`).
- Stage removed (21:00): exit 0, both files byte-identical, "test install removed: 5 files"; fingerprint
  `fp\fp_after_jk4.json` vs before: added 0, removed 0, changed 0, unchanged 8977; `integrate.py check` exit 0.

### INCIDENT (21:02, mine, repaired at once)
To read its usage I ran `python tools\assemble.py --help` piped into `Select-Object -First 15`. assemble.py has no help
option: it STARTED an assembly with its default acts (I, II, III) and was cut off by the closed pipe after ~15 lines
(it printed "=== round 12: acts I,II,III - staged and wanted ...", the legacy anchors, the Sol page, and the first
line of the round-7 re-homes). Checked at once: no assemble process left; `final\` untouched (6,400 files, dated
2026-11-29); nothing under `Assets` changed (the game was not touched). What it DID change: round 7's
`rehome_apply.py apply` rewrote `staging\TX\Modules\Horizons\zDepend_Horizons_TX_CIV4BuildingInfos.xml` (21:02:57) and
the run stopped before round 8's re-home step put its mark back: line 303 lost "TECH_HZ_GENE_BANKS<!-- hz-rehome r8: was
TECH_HZ_CONSERVATION_BIOLOGY -->" (the only difference to `final\`'s and the game's copy, sha1 EB6354CC4EBB); and
`tools\rehome_model.cache.json` (a cache, rewritten by every assembly). Repair: the staged TX file copied back from
`final\Assets\...` (= the installed file, byte-identical, sha1 EB6354CC4EBB); the cut-off version kept as
`content\r12\bench\runs\TX_after_accident_*.xml`. No other file outside the r12 batches changed after 21:01 (find
-newermt). A real A1 would have re-run both re-home steps anyway. Lesson: never call a tool with an unknown option to
read its usage - read its docstring.

### The REAL install of Act III (coordinator's word 2026-12-01 evening; INSTALL_PLAN_R12.md section 2)
- P1 no game, no test install. P2 `integrate.py check`: exit 0, "files: 6383 {'same': 6383}", generation r11, round 11
  58 batches installed. P3 `hz_r12.py`: "JK  act III python  staged  staged True  pack files: HzHistory.py,
  HzHistoryData.py, HzHistoryText.py". Governor markers CvEventManager.py 8 / CvMainInterface.py 16 / CityGovernor.py 5.
- F1 `python tools\fingerprint.py take tools\fingerprint_before_install_r12.json --art` -> 8,977 files (= the state
  after re-test 2, 0 / 0 / 0).
- K1 `xcopy /E /I /Q final backups\final_r11_2106` -> 6,400 files.
- A1 ``python tools\assemble.py --no-pack-models --dll rebuilt14 --r12-acts=III`` (21:18-21:35, log
  ``content\r12\bench\runs\a1_act3.log`` / readable ``a1_act3.txt``): exit 0, "assembly complete". Right lines as the plan
  says: "=== round 12: acts III - staged and wanted: JK"; gather "round 12: acts III; gathered JK; not wanted (acts): KA
  KB KT KS KE KP KX VK VL" (the define and the three HzHistory*.py gathered, the blocks into final/patches/JK); validate_r12
  "ERRORS: 0 WARNINGS: 0"; no "WITH FAILURES"; the pack wrote ``final\Assets\art\Interface\Buttons\Horizons\
  hz_history_button.dds`` (16,512 bytes = the plan's number).
- C1 ``python tools\integrate.py check --dll rebuilt14``: exit 0, but **"files: 6388 {'same': 6382, 'new': 5, 'CHANGE': 1}"**
  - the 5 new are the plan's (3 HzHistory*.py, the define, the .dds; "JK (apply_core_patch_jk.py check): ok" with its 5
  "pending" insertions; "round 12 Act III: final/ carries JK; installed -"), **the CHANGE is NOT in the plan**:
  "will replace: XML\GameText\Modules\Horizons\Horizons_QG_CIV4GameText.xml". The assembly's "round 4 guide pages" step
  (tools\gen_qg.py) regenerated round 4's guide page; the only difference to the installed file is one technology name
  in the Curiosities page: "[LINK=TECH_HZ_AUTOMATA]Hz Automata[\LINK]" -> "...]Automata[\LINK]" (the installed name of
  the technology is "Automata", TXT_KEY_TECH_HZ_AUTOMATA in Horizons_RR_CIV4GameText.xml; the installed page carries a
  fallback name from an older generation). A harmless correction - but not Act III and not predicted.
- **STOPPED there, as ordered (nothing not as written).** I1 was NOT run; nothing was installed. The Act III assembly is
  kept as ``backups\final_r12_act3_2135`` (6,407 files) for a look; ``final\`` was put back from K1
  (``robocopy backups\final_r11_2106 final /MIR``, 6,400 files); ``integrate.py check``: exit 0, "files: 6383 {'same':
  6383}", generation r11; fingerprint of the game vs F1: **added 0, removed 0, changed 0, unchanged 8977** (the game was
  never touched). F1's ``tools\fingerprint_before_install_r12.json`` stays (it IS the current game; the plan takes it once).
  The staged QG page stays regenerated (``staging\QG\...\Horizons_QG_CIV4GameText.xml``, 20,990 bytes - assemble's normal
  output).
- **Decision needed:** accept the QG correction as part of the Act III install (then: K1, A1, C1 expects 'new': 5,
  'CHANGE': 1 = QG, I1 ... - about 25 minutes), or keep the old page (then gen_qg's output must be pinned / the old file
  restored into staging before A1).

## 7. Act II wave 1 - 18 models (VK 10 + VL 8), PICTURES (coordinator's queue after Act III; Act III waits for the QG decision)
- VL is covered by the tools: `hz_r12.py` "VL act II models planned staged True"; `skyline_unit.py plan VK VL` lists all
  18 (art define 3b4d6ae7892c -> 6d01c6da26c1).
- Before: no game, rebuilt14, no stage, bench clean, session unlocked; fingerprint `fp\fp_before_vkvl.json` = F1 (0/0/0).
- `test_stage.py install VK VL`: exit 0, 18 "skyline: BUILDING_HZ_..." lines, "swapped for the art build's --skyline=VK,VL
  bytes (sha256 3b4d6ae7892c -> 6d01c6da26c1)", "36 art files copied", "test install: 36 files".
- Scenario `scenarios\r12_sky18_pic.py`: new map, 4 groups (g1 Step Pyramid / Pantheon / Stelae / Colossus / Nabta; g2
  Garden of Thutmose / Newgrange / Valley of the Temples / Tower of Jericho / Tower of the Winds; g3 Catalhoyuk / Great
  Ball Court / Dolni Vestonice / Tower of Hercules / Pillars of Ashoka; g4 Pyramids of Meroe / Lalibela / Tower of London),
  each in a flat and a hill city of population 10 (8 cities, no coast); camera turns 0/90/180/270 at close (0.10) and
  default (0.28) zoom; then the save mode (nothing granted).
- RUN r12_pic_sky18_new STARTED 21:43:01 (PICTURES, foreground; new Duel map; 8 cities x 8 pictures)
- RESTORED 21:52 (r12_pic_sky18_new, VK VL stage still ON): clean, 64 of 64 pictures OK, 0 new saves, PythonErr 0 bytes, resmgr.log names no hz_wm file.
- RUN r12_pic_sky18_save STARTED 21:54:34 (PICTURES; copy of the newest save; nothing granted)
- RESTORED 22:01 (r12_pic_sky18_save): clean, 32 of 32 pictures OK, 0 new saves, PythonErr 0. Nothing granted; the
  units standing on the four pictured city plots were removed in the copy (never saved) so that they do not hide the
  models. Stage VK VL removed (22:02): exit 0, "skyline: ... VERIFIED byte-identical (sha256 3b4d6ae7892c)", "test install
  removed: 36 files, 18 empty art folders"; fingerprint `fp\fp_after_vkvl.json` vs before: **added 0, removed 0, changed
  0, unchanged 8977**; `integrate.py check` exit 0 ("files: 6383 {'same': 6383}"); rebuilt14.

### What the pictures show (96 pictures; sheets `bench\out\r12_pic_sky18_new\city_g1..g4.png` (4 turns x flat / hill at
close zoom), zoom crops `z_g1_flat.png`, `z_g1_hill.png`, `z_g2.png`, `z_g3.png`, `z_g4.png`;
`bench\out\r12_pic_sky18_save\city_save.png`, `z_save.png`)
- **The player's game (turn 1487, nothing granted):** 4 of the player's cities own one of the 18 - Washington D.C. (40,80)
  Colossus of Djehutihotep + Catalhoyuk; New York (44,83) Botanical Garden of Thutmose; Boston (44,79) Dolni Vestonice;
  Chicago (36,76) Nabta Playa. No other civilization owns one. On loading, the player sees: the Colossus in the middle of
  Washington, Catalhoyuk at its edge, the Garden in New York; Boston's kilns and Chicago's Nabta stones are hard or
  impossible to make out (below).
- Lots: with at most 5 per city of population 10 every model got a lot in the flat cities; in the hill city of group 4
  Lalibela was not seen in any of the four views (see below).

| model | verdict | what the pictures show |
|---|---|---|
| Step Pyramid (3x3 redo) | **PASS** | six clean steps, a low wall fragment, no enclosure; flat and hill (on the hill city it stood on the lower edge, no slab) |
| Pantheon | **PASS** | as before, flat and hill |
| Stelae of Aksum | **PASS** | tall stela on a small grey plinth with the fallen stele; also on the hill |
| Colossus of Djehutihotep | **PASS** | white seated colossus on its sledge with the hauling teams as small dark figures; in the centre of the player's Washington D.C. |
| Nabta Playa | **needs work** | a ring of low standing stones - recognisable on bare ground (new map); in the player's Chicago (desert with dense agave / cactus vegetation) it cannot be seen at all: too low |
| Tower of Jericho | **PASS** | round stone tower with its door, both grounds |
| Newgrange | **needs work** | a green grass mound only: the white quartz front was not visible in any of the 8 views (turned away or not drawn); reads as a plain green blob |
| Valley of the Temples | **PASS** | Doric temple (Concordia), clear from all sides |
| Tower of the Winds | **PASS** | octagonal grey tower with stepped base and porch; the tallest of its group - acceptable |
| Botanical Garden of Thutmose | **needs work (minor)** | a low tan building with a pool and two palms; recognisable as "a building with a pool", the garden itself hardly shows; same in New York |
| Catalhoyuk | **PASS (minor skirt)** | the mud-brick cube cluster with roof hatches, clear; on the hill a dark base shows on the downhill side (small) |
| Kilns of Dolni Vestonice | **needs work** | tiny; in the new map and in Boston it reads as a small hut / pot, not as kilns |
| Great Ball Court | **PASS** | two long parallel walls with sloped faces |
| Tower of Hercules | **PASS** | square stepped lighthouse tower |
| Pyramids of Meroe | **PASS** | a cluster of steep red-brown pyramids |
| Pillars of Ashoka | **needs work** | the columns are very thin: visible only at close zoom as dark posts, lost at default zoom |
| Lalibela | **needs work** | flat: the red cross-shaped church in its rock-cut trench - fine (the "ground sheet" reads as the trench); hill city: not seen in any of the 4 views (no lot, or hidden) - to be checked |
| Tower of London | **PASS** | the White Tower with its four turrets, white, clear on both grounds |

**PASS (12):** Step Pyramid, Pantheon, Stelae of Aksum, Colossus of Djehutihotep, Tower of Jericho, Valley of the
Temples, Tower of the Winds, Catalhoyuk, Great Ball Court, Tower of Hercules, Pyramids of Meroe, Tower of London.
**Needs work (6):** Nabta Playa (too low), Newgrange (white front not seen), Botanical Garden of Thutmose (garden not
legible), Kilns of Dolni Vestonice (too small / unclear), Pillars of Ashoka (too thin), Lalibela (missing in the hill city).
No crash, no XML error, resmgr names no hz_wm file. Act II is NOT installed (as ordered).

## 8. Act III install, attempt 3 (coordinator: the QG guide correction ACCEPTED as the sixth file; wait for other assemblies / proofs)
- 22:06 waiting: r12-tools' tools\r12proof\prove_act1.py (sandbox act1c) and its integrate.py check --deep --dll rebuilt15-proof are running.
- 22:07 no assembly / proof running any more (checked twice). Preconditions: no game, rebuilt14, no stage, `integrate.py
  check` exit 0 "files: 6383 {'same': 6383}", generation r11; governor markers 8 / 16 / 5. Fingerprint
  `fp\fp_before_install3.json` = F1 (`tools\fingerprint_before_install_r12.json`, kept from attempt 2: the game has not
  changed since - 0 / 0 / 0).
- K1 `xcopy /E /I /Q final backups\final_r11_2208`.
- A1 ``python tools\assemble.py --no-pack-models --dll rebuilt14 --r12-acts=III`` (22:10-22:27, ``runs\a1_act3b.log`` /
  ``a1_act3b.txt``): exit 0, the plan's lines ("round 12: acts III; gathered JK", validate_r12 ERRORS 0, the .dds), and
  "round 12: Act I not gathered - 3 re-homed lines (hz-rehome r12) taken back to their old technology in final/" (the
  re-home lines r12-tools wrote into staging meanwhile, taken out of final by gather - correct). Only the History button
  among round-12 pictures in final\.
- C1 ``python tools\integrate.py check --dll rebuilt14``: exit 0, **"files: 6388 {'same': 6381, 'new': 5, 'CHANGE': 2}"** -
  the accepted QG page AND a second, unpredicted one: "will replace: XML\GameText\Modules\Horizons\Horizons_KZ_CIV4GameText.xml"
  (round 11's guide pages, regenerated by the assembly's "round 11 guide pages" step, tools\gen_kz.py). Its only
  difference to the installed file is in the Polder line: installed "[LINK=IMPROVEMENT_HZ_POLDER]Polder[\LINK]
  (improvement, [LINK=TECH_HZ_COASTAL_ENGINEERING]Coastal Engineering[\LINK])", new "... (improvement,
  TECH_HZ_DIKES_AND_SLUICES)" - **a raw key of an Act I technology that does not exist without Act I**. Cause: gen_kz
  reads the STAGED Polder (staging\WN\Modules\Horizons\Horizons_WN_CIV4ImprovementInfos.xml line 192 and BuildInfos line
  63 now carry "<PrereqTech>TECH_HZ_DIKES_AND_SLUICES</PrereqTech><!-- hz-rehome r12: was TECH_HZ_COASTAL_ENGINEERING -->",
  written by r12-tools' Act I re-home), while gather takes the re-home back in final\ - the guide page is not taken back.
  Installing it would put a broken text into the player's Pedia guide.
- **STOPPED before I1 (an unpredicted change - and a wrong one).** Nothing installed. The attempt's final\ kept as
  ``backups\final_r12_act3_2230``; final\ restored from K1 (``robocopy backups\final_r11_2208 final /MIR``); ``integrate.py
  check`` exit 0, 6383 same, generation r11; the game vs F1: **added 0, removed 0, changed 0, unchanged 8977**.
- **For the tools side (not mine to change):** with Act I not assembled, the guide pages (gen_kz, and any generator that
  reads technologies from staging) must see the un-re-homed technology - e.g. gen_kz run after a take-back, or the
  round-12 re-home applied only inside an Act I assembly. Then Act III can go in with C1 = 'new': 5, 'CHANGE': 1 (QG).
