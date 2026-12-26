# Review KP - HzWorldwright.py (mechanics) - r12-rev-m, 2026-12-01

Read: `staging\KP\Python\Contrib\HzWorldwright.py` (all 1,633 lines), `HzWorldwrightData.py`, `wrappers_KP.py`,
`patch_init_KP.md`, `_work\notes_KP.md`, `_work\INSTALL_KP.md`; engine `C:\Users\jeffr\HorizonsStore\engine\c2cbuild15\Sources`
and `content\r12\engine\apply_patches15earth.py` / `...earthai.py` (quoted `earth.py` / `earthai.py`).

Runs (mine, outputs in the session scratchpad, KP's own out files untouched):
- `test_worldwright.py` under Python 3.11: **68 / 68 PASS**; under python24.dll (32-bit runner `run_py24.ps1`): **68 / 68 PASS**.
- `gen_kp.py --check` at 19:56 against the tables as they are NOW (KA `works_for_KP.tsv`, KB `markers_for_KP.tsv`, KS
  `process_for_KP.tsv`, KE stories): exit 0, "unchanged HzWorldwrightData.py / ...GameText.xml" - the data matches all
  three tables (11 works, 17 markers, 40 feeds, 3 bodies, 9 stages, 24 accelerators, budget 40 / 15, cap 250, keep 3000).
  My KA / KS fixes (texts, hot keys) do not touch these tables.

Result: **BLOCKER 0, FIX 1 (not applied - a code change in a hand-written module), NOTE 8, DECIDE 2.**

## FIX

**K1 - Use the engine's `mapWorkCompleted` event instead of inferring the plot.** ENGINE_BUILD_R15 section 4 (rc1) defines
it: earth.py 311-341 (`CvEventReporter::hzMapWork` -> `CvDllPythonEvents::reportHzMapWork`, event "mapWorkCompleted", args
`eBuild, ePlayer, iX, iY`), fired once per finished `iRiverChannel` build (earth.py 994-997, inside `changeBuildProgress`,
after the dig) and per finished `PlotTypeChange` build (`hzApplyReshapeBuild` 602, after the reshape, the units moved), in
both cases BEFORE `unitBuildImprovement(bFinished=True)`. BUG hands the handler one argument, the list `[iBuild, iPlayer,
iX, iY]` (ENGINE_BUILD_R15 4). KP instead infers flood / reclaim plots from a session record of unfinished steps
(`_pending`, `_findReshaped` 428-467, PENDING_RANGE / PENDING_MAX) with an "inferred" fallback that can pick the wrong
plot (after a load mid-build, several fresh plots side by side), and asks the engineer for a new call
`CyMap.getLastReshapePlot()`; INSTALL_KP.md 54 says "REQUEST, not in ENGINE_BUILD_R15" - the paper does name the event.
Decision 16 told KP to use the engine's callback when the paper names one. Recipe (about 30 lines less code):
register `("mapWorkCompleted", onMapWork)` in `HzWorldwright.__init__`; `onMapWork(args)`: `iBuild, iPlayer, x, y =
args[0..3]`; look up `_config()["builds"]`; channel -> `_channelSide(x, y)` (the plot had no river side before, E5
earth.py 790-793, so the one river side now is the dug edge); flood / reclaim -> key `_pidx(x, y)`; level -> as now; builder
= `iPlayer` (the plot's owner after the change = builder or a team mate, ENGINE_BUILD_R15 4); `_history(...)` there. In
`onUnitBuildImprovement` keep only the Sol wake (`_solTouched`) and drop the work branch, `_pending`, `_findReshaped` and
the `getLastReshapePlot` request (INSTALL_KP.md 54, notes 2.1). Tests A-series need the fake to post the new event.
Act I goes in only with rebuilt15 (on rebuilt14 the map works do not exist as works), so no rebuilt14 fallback is
needed.

## DECIDE (coordinator)

**D1 - Story slot: decision 13 accepted `STORY_SHIFT = 6`; KP uses 3** (HzWorldwright.py 97) plus a sharing rule (no KE
story when one of round 11's 60 paced story events happened for the player in the last 2 turns, 1466-1490), so that rounds
11 and 12 together keep round 11's rate (notes_KP 5.1). With 6 and no sharing the two rounds would double the story rate;
with 3 the sharing works because round 11's slot (residue 2) is one turn earlier. Recommendation: accept 3 + sharing
(KP's reasoning holds; the rate is the player's experience); otherwise set 6 and drop `_roundElevenRecent`. The history
reviewer (KE) should see the same note.

**D2 - A human seat under AI autoplay will get irreversible map works from the AI (engine A1, not KP).** `CvCityAI::
hzMapWorkValue` decides with `bAI = !isHuman()` (earthai.py 102) and the improvement loop with `isHuman()` (495). Under
autoplay `isHuman()` is false (`CvPlayer.h` 153-154: `isHumanDisabled`, `isHumanPlayer(bCountDisabled)`), so the player's
cities rate reservoirs / polders / channels like an AI and their AI-driven workers build them; KP's automation default
cannot stop it (`CvUnit::canBuild` CvUnit.cpp 11153-11163 tests `isAutomatedCanBuild` only for AUTOMATED groups). KP itself
treats such a seat as human (`_isHumanSeat` 244-252). Recommendation for `r12-eng` before rc1: use
`GET_PLAYER(getOwner()).isHumanPlayer(true)` in those two places (two words each), so a seat under autoplay keeps the
human rule. Bench / player autoplay runs on the player's save are where it would show.

## NOTE

1. **Exceptions**: every BUG hook body is inside try / except with a once-only log (`_log` 162-176): unitBuildImprovement
   526-543, improvementBuilt 546-561, BeginGameTurn 1539-1558 (four separate guards), BeginPlayerTurn, BeginActivePlayerTurn,
   buildingBuilt, projectBuilt, `__init__` registration; `onCityChanged` sets a flag outside the guard (cannot raise);
   `onLoad` / `onGameStart` only reset module variables. The DLL-facing `storyTurn` returns False on any error; the
   `CvRandomEventInterface` wrapper returns False if the import fails (wrappers_KP.py) - a story never fires unpaced.
2. **Once-only guards** hold: repair "rep" stored before the work (777-778; a new game stores -1, 764-767); automation
   "player:BUILD" stored before the call (829); a stage's message id stored before it is said (1368-1373); stage starts
   stored (1053-1059). A later choice of the player is never overwritten.
3. **No action without a human decision beyond the documented process**: marker grant / withdraw (KB's design), the
   one-time repair (refresh calls only - `updateIrrigated`, `updatePlotGroup`, `updateFreshWaterHealth`; no plot, unit or
   building is changed), the automation default (once per seat and build), the Sol process (KS's table). Under autoplay
   the seat is treated as human for messages and automation (see D2 for the engine side).
4. **Unbounded state**: the save record is bounded (works are dropped when gone, 624-655; "aut" <= seats x 11; Sol body
   lists ~255 ints, "ann" <= 9, "wake" <= 3); `_pending` capped 2000, `_shareMemo` cleared at 200. Session lists
   `workLog`, `markerLog`, `solLog`, `repairLog` (121-124) and `_errors` (101; some notes carry coordinates, 464, 492,
   498) grow for the whole session and are not cleared by `resetCaches` - small in practice (bounded by events), but a cap
   (e.g. keep the last 500) costs one line each. Recommended with K1.
5. **Cost per turn**: an ordinary turn is one flag test (Sol, 1276-1277) plus `_dirty` / turn % 10 (recount). A recount
   costs 3-7 engine calls per recorded work plus 17 markers x every city (`hasBuilding`): 2,576-2,724 calls for 210 works
   / 35 cities in the test. Any finished work sets `_dirty`, so in a game where the AIs dig every turn the recount runs
   every turn and grows with the number of works on the map (thousands of channels late in a Giant game = ~10-30 k
   calls, tens of ms). Acceptable; watch it in the bench's long run.
6. **The repair's real cost is unknown**: `CvPlot::updatePlotGroup()` loops over EVERY alive player (CvPlot.cpp
   10177-10197; C2C has ~40 with the NPC players) for each river plot, each call possibly re-splitting groups. The fake
   cannot price it; probe S0c must time it on the Giant save. If it takes more than ~20 s, ask the engineer for one
   "rebuild all plot groups" call (E8) instead of per-plot calls.
7. **Rille / Mare rule as implemented** (`_radiusTerrains` 1143-1165): a plot counts for a city only when the city WORKS
   it (`getWorkingCity`), so a plot shared by two radii counts for one of them; the other city's "last rille" could be
   switched. Edge case; it inherits KS D1 (unsettled ground) anyway.
8. **Python 2.4**: `py24_compile.txt` 0 of 5 fail; no conditional expressions / `with` / `any()` in the module (my read);
   the `addMessage(..., None, ...)` form has live precedents (HzGrandeur.py, BarbarianCiv.py).
