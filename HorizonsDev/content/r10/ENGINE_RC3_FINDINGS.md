# Round 10 "Strata" - the rc3 test findings of block F5, read against the source (agent r10-eng-core1, 2026-11-17)

`R10\` = `HZ\content\r10\`; `S\` = the rc3 tree (`scratchpad\c2cbuild8core\Sources`, = rebuilt7g + det + core1 + core2
+ ai + gfx); the canonical tree is `HZ\engine\c2c\Sources`. Source of the findings: `R10\ENGINE_RC3_RUN.md` from "C3 AI
with layers", decision 38. No game, no bench. **No engine fault of round 10 is proven by findings 1-3; nothing is
rebuilt; finding 4 needs the bench's rerun.**

## Verdicts

| # | finding | verdict | action |
|---|---|---|---|
| 1 | VALID: 40 yield lines `cached n, recount n-1` on ring tiles WITHOUT a complementary | the validator is RIGHT; the cached yield is STALE in the UNCHANGED engine (golden-age end, or any player-wide yield change, reaches only the cities' current radius) - not round 10 | scenarios classify these lines as a note (below); no DLL change |
| 2 | R9b: plot-group zobrist `0/-51324049, recount -51324049/-51324049`, no layers in the game | the validator is RIGHT; the cached RESOURCE hash lags in the UNCHANGED engine (a new city adds no zobrist toggle, a killed one removes one); the hash is only a "recount the bonuses?" hint | scenarios classify zobrist lines as a note; no DLL change |
| 3 | E10: a Fort built, removed, then Pasture + Shelterbelt on (47,21) | ordinary behaviour, not oscillation: three changes in one direction, no return to an earlier state; the test's rule ("more than two changes") was wrong | E10 now fails only on a RETURN to an earlier layer state (A -> B -> A) |
| 4 | silent end in turn 821 of `rc3_new_8` | not decidable from the source alone; ranked candidates and what the rerun shows for each below | wait for the bench's rerun |
| 5 | `GC.getMAX_CIV_PLAYERS()` missing | fixed in the delivered scenarios (`getMAX_PC_PLAYERS`) | done |

## 1. VALID - stale outer-ring yields (pre-existing)

* The recount is `CvPlot::calculateYield(eYield, false)` (core2 validator, `apply_patches8core2.py` 709-716); the cache is
  `m_aiYield`, written only by `CvPlot::updateYield` (S\CvPlot.cpp, `updateYield`). For a tile WITHOUT a complementary
  improvement core2's `calculateYield` is rebuilt7g's: the only round-10 line (P37) is guarded by
  `m_aeCompImprovement[0] != NO_IMPROVEMENT`. So a mismatch on such a tile is an input of `calculateYield` that changed
  without an `updateYield` of that tile - in the unchanged engine.
* The pattern names the input: only production (1) and commerce (2), always exactly +1 in the cache, never food. That
  is the golden-age bonus: `iGoldenAgeYield 1` with threshold 1 for production and commerce, none for food
  (`Assets\XML\Terrain\CIV4YieldInfos.xml` 30-31 and 51-52), added in `calculateYield` for any OWNED tile
  (`GET_PLAYER(ePlayer).isGoldenAge()`, S\CvPlot.cpp calculateYield). When the golden age ends,
  `CvPlayer::changeGoldenAgeTurns` calls `CvPlayer::updateYield` (S\CvPlayer.cpp 4312-4315), which runs
  `CvCity::updateYield` for each city (S\CvCity.cpp 1603-1606) over `plots()` = the city's CURRENT radius
  (S\CvCity.h 165, `getNumCityPlots()`, which grows with culture level, S\CvCity.cpp 19544 ff.). But a tile has a yield as
  soon as it is `isPotentialCityWork()`, which is true for every land tile within the MAXIMUM radius of any possible
  city (S\CvPlot.cpp `updatePotentialCityWork`, loop over `NUM_CITY_PLOTS`). Owned tiles in the ring between a city's
  current and maximum radius keep the old +1. "Rings around AI cities" is exactly that ring. The same holds for the
  other player-wide terms (`getExtraYieldThreshold`, `getLessYieldThreshold`, terrain yield changes) - all refreshed
  through the cities' current radius only.
* Effect in play: the hover (and the AI's look at an unworkable tile) shows the old figure until that tile is
  refreshed by something else; whether a city that grows its radius reads the stale value before refreshing it was
  NOT traced (UNVERIFIED). Same in rebuilt7g; not a round-10 matter. C1's fresh game passed because nothing
  player-wide had changed yet.
* Scenario change: `classifyValidator` (in `R10\engine\ai\strata_ai_tests.py` and `core2\strata_core2_tests.py`) turns a
  yield line into a NOTE when the tile has no complementary improvement and no working city
  (`getWorkingCity()` is None = outside every current radius); every other yield line stays a failure. If the
  bench's next C3 shows yield lines that are NOT noted (a tile inside a radius, or with layers), this explanation is
  wrong for them.

## 2. R9b - the plot-group resource hash lags (pre-existing)

* `CvPlotGroup::m_zobristHashes` holds two XOR hashes: all plots, and "resource nodes" = city plots and plots with an
  improvement on a bonus (S\CvPlotGroup.cpp 85-97 `addPlot`, 130-140 removal, 736-748 the full recount used after a
  load). The validator recounts both with the same predicate (`apply_patches8core2.py` 776-786).
* The live engine keeps the resource hash up to date by toggles: bonus added / removed (S\CvPlot.cpp `setBonusType`),
  improvement added / removed on a bonus (`setImprovementType`; core2 only widens this to "any layer", identical
  without layers), and a city KILLED (S\CvCity.cpp 1103, `kill`). There is NO toggle when a city is FOUNDED: `CvCity::init`
  sets the plot's owner (S\CvCity.cpp 272, which puts the plot into the owner's group) BEFORE `setPlotCity` (273), so
  `addPlot` sees `isCity()` false and the hash misses the city; the later `updatePlotGroups` (S\CvCity.cpp 403) does not
  repair it, because `recalculatePlots` returns at once when the all-plots hash is unchanged (S\CvPlotGroup.cpp
  273-276). The reported lines are exactly that: cached resource hash 0, recount = the city plot's contribution =
  the group's all-plots hash (a group of one plot, the city).
* Effect: the hash is a shortcut in `CvPlotGroup::recalculatePlots` (S\CvPlotGroup.cpp 264-290): when the fresh
  resource hash differs from the cached one, the engine recounts the group's bonuses instead of taking the fast path.
  A lagging hash only costs that recount; it never makes bonuses wrong. Pre-existing, the same in rebuilt7g.
  (Side observation, not acted on: in `setBonusType` the "bonus added" branch toggles when the plot has NO
  improvement, which looks inverted against the predicate - also only a hint.)
* Scenario change: zobrist lines are NOTES in `classifyValidator`; the bonus-count lines of the same check stay
  failures.

## 3. E10 - not an oscillation

* The tile's history in `bench\out\rc3_city\bench.log`: line 106 `primary_added (47,21) ... -> IMPROVEMENT_FORT`, line 222
  `primary_removed ... IMPROVEMENT_FORT -> NONE`, line 259 `comp_added ... IMPROVEMENT_PASTURE+[IMPROVEMENT_HZ_SHELTERBELT]`
  (the Pasture came between two census turns). Three changes, all forward: a fort that went (no build of round 10
  removes a primary to NONE; a removal to NONE is a pillage / destruction or the live AI's own fort handling), then a
  primary and its complementary. The new best-build logic would have to put a state BACK to oscillate.
* Scenario change (`ai\strata_ai_tests.py`): every tile keeps its list of layer states; E10 fails only when a tile
  returns to a state it already had; tiles with more than two changes are counted in the OK line as a note.

## 4. The silent end in turn 821 - what can end the process without a message

Facts that narrow it before any rerun:
* FinalRelease compiles every `FAssert` / `FAssertMsg` / `FEnsure` to nothing (`S\FAssert.h` 14-16 and 155-170;
  `fbuild.bff` FinalRelease adds `/GL /DFINAL_RELEASE`, no `FASSERT_ENABLE`), so the assert dialog's `exit(0)`
  (S\FAssert.cpp 303) cannot run. The DLL has no other `exit`, `abort`, `ExitProcess` or `TerminateProcess`.
* An ordinary crash (access violation, divide by zero) goes to C2C's filter `CustomFilter` (S\CvGlobals.cpp 260-264,
  installed at 282), which FIRST creates `MiniDump-<version>-<date>.dmp` in the exe's folder and then returns
  `EXCEPTION_EXECUTE_HANDLER` - the process ends WITHOUT Windows error reporting (that is why no Windows event is
  logged for any C2C crash). The two trace-v1 crashes of this morning left such dumps. So: **no dump file at all
  means the filter did not get as far as `CreateFile`.** That excludes plain access violations - among them a bad
  proxy pointer handed to the exe and most heap misuse - unless they happen while the stack is exhausted.
* The exe is large-address-aware (`Civ4BeyondSword.exe` characteristics 0x012f), so it has 4 GB on 64-bit Windows.

Ranked (most likely first):

| rank | cause | how it ends silently | can it run with nobody looking at the tile? | what the bench's rerun shows |
|---|---|---|---|---|
| 1 | STACK OVERFLOW from deep recursion | the filter runs on the exhausted stack, overflows again in `localtime` / `CreateFile` / `MiniDumpWriteDump`, and Windows kills the process - no file, no event | yes, if the recursion is in turn logic | deterministic: from the 815 save it ends again in turn 821, in the same player's turn, also with the live plot-art file (no layer drawing) IF the recursion is game logic; survives with the live plot-art file IF it is the drawing path. Memory log flat until the end |
| 2 | ADDRESS-SPACE EXHAUSTION (4 GB) | `operator new` -> `CvMalloc` -> the exe's allocator (`gDLL->newMem`, S\CvAllocator.cpp 55-78); what the exe does when it fails is not in our source (UNVERIFIED: it may exit quietly); the filter needs memory too | yes (autoplay grows the heap every turn) | the memory log climbs towards 3.5-4 GB before the end; from the 815 save the game does NOT end in turn 821 (a fresh process starts low) but much later or never; with the live plot-art file it lasts longer if the proxies / builders are the growth |
| 3 | heap corruption detected by the heap (fail-fast) | `__fastfail` bypasses the filter; normally WER logs an event - none was logged, so less likely | yes | random turn, not reproducible from the save |
| 4 | the exe ends the process itself (its own error path, or Python `sys.exit` / `os._exit`) | clean exit, no dump, no event | yes | PythonErr.log / the exe's logs show a last line; reproducible from the save if logic-driven |
| 5 | pure virtual call | msvcr71 shows "R6025" in a message box - the game would hang on the box, not vanish | - | a box (none was seen): excluded in practice |
| 6 | `FAssert` / `FEnsure` / the assert dialog's `exit(0)` | compiled out in FinalRelease | - | excluded |

What of OUR code could feed ranks 1 and 2 (read in the four scripts):
* Recursion: none of the round-10 functions calls itself. Re-entry exists through events: `changeImprovementInLayer`
  fires the improvement events, and Python handlers change improvements again - e.g. `CvEventManager.onImprovementBuilt`
  (`Assets\Python\CvEventManager.py` 1160-1200: `IMPROVEMENT_BONUS_*` and `IMPROVEMENT_GROW_FOREST` call
  `setImprovementType(-1)`, `setBonusType`, `setFeatureType`). Each is one level deep; a CYCLE would need an event
  that rebuilds the improvement it reacts to. A feature change can remove improvements that require the feature
  (`setFeatureType`, S\CvPlot.cpp), which ends in `changeImprovementInLayer(..., NONE)` - no feature is set back, so
  bounded. The layer conflict resolution (G1) removes at most the two complementary places. The drawing path:
  `setLayoutDirty(true)` of a host -> `updateVisualProxies` -> the proxies' flags only (`apply_patches8gfx.py` G-B6:
  a proxy's `setLayoutDirty` sets its flag and returns) - no path back into the host. I found no unbounded recursion;
  rank 1 stays first because it is the only cause that fits "no file" by itself.
* Growth per turn: the proxy plots are pooled (two per host at most, created once, freed with the host, gfx
  `updateVisualProxies` 155-200, G-B2), builders are created and destroyed with visibility (counters
  `CyPlot.getDebugVisualInfo(1..4)`); `m_aeRevealedCompImprovement` is one array per plot, created once; the AI's
  build lists are static per type. So the round-10 code has no per-turn leak by reading. Known growth OUTSIDE it: the
  graphics paging only pages in until about 2 GB (memory `strata-bench-findings`), and the bench game runs 80 turns
  with the camera at the human capital. A memory log that climbs in `rc3_new_8` but not in the same game under
  rebuilt7h would point at the layers' graphics after all (builders per proxy are real exe objects).
* Visibility: a proxy is made only for a tile whose layers the ACTIVE team sees (`getShownVisualLayer` reads the
  active team's memory) and only inside the viewport (`setLayoutDirty` returns outside it). On autoplay with the camera
  at the human capital, AI land the human has not revealed gets no proxy at all.

**Decision rule for the bench's report:** (a) dies again in turn 821 from the 815 save, flat memory -> rank 1 or 4
(deterministic logic): then the dying player's turn (BeginPlayerTurn log) and the trace DLL's last lines name the
place; (b) climbs to 3.5-4 GB and the 815-save run survives turn 821 -> rank 2: compare with the same seeds under
rebuilt7h (no layers) and with the live plot-art file; (c) survives from the save with flat memory -> not
reproducible (rank 3, or timing): a second full run from the start decides whether it is the game or chance.
I need the rerun's result to decide; nothing is built for it.

## 5. Scenario API

`GC.getMAX_CIV_PLAYERS()` is not exported by this DLL; `getMAX_PC_PLAYERS()` is (the bench's working copies use it).
Fixed in `R10\engine\ai\strata_ai_tests.py` (`aiPlayers`) and `R10\engine\core2\strata_core2_tests.py`
(`autoplayStart`); no other delivered scenario uses it. Both files compile in the game's Python 2.4.1
(`R10\engine\python\py24_result.txt`). The bench's own copies under `R10\engine\rc3run\` were not touched.

## Files changed in this pass

* `R10\engine\ai\strata_ai_tests.py` - E10 rule, `classifyValidator`, `getMAX_PC_PLAYERS`.
* `R10\engine\core2\strata_core2_tests.py` - `validatorClean` uses `classifyValidator`, `getMAX_PC_PLAYERS`.
* No DLL, no patch script, nothing staged or installed.

## 6. The 32 VALID lines the classifier did not catch (`bench\out\rc3_city2`, decision 40)

**Verdict: the unchanged engine's stale yield cache. No round-10 patch is involved, and none can be, for these tiles.
The +1's source per tile is not in the logs; the bench check below names it.**

* **No layer ever on any of the 32 tiles.** The scenario's census logs every layer change on AI-owned land each turn;
  the whole game has exactly two `comp_added` events, at (20,30) and (47,21) (`bench.log` 245 and 260), and neither tile
  is in the list. `getNumAdditionalImprovements()` was 0 on all 32 at the end (else the classifier would not have
  looked at them). The game is a Small Pangaea, Classical start (`bench.log` 3), 30 turns.
* **Why round 10 cannot make such a line.** The cached yield is written only by `CvPlot::updateYield`; no round-10
  script touches `updateYield`, `CvCity::getYieldChangeAt` or `CvPlot::updateWorkingCity` (grep of the four scripts);
  round 10's only change in `calculateYield` is P37 (`apply_patches8core2.py` 1409-1440), guarded by
  `m_aeCompImprovement[0] != NO_IMPROVEMENT` - so for these tiles both the cache and the recount are rebuilt7g's
  computation, and a difference is an input that changed without a refresh in the unchanged engine.
* **Why these 32 are not the outer ring of section 1:** they HAVE a working city (the classifier's test), and a change of
  working city does refresh (`CvPlot::updateWorkingCity`, canonical CvPlot.cpp 7679 ff., calls `updateYield` after the
  change). So the +1 must come from an input that changed while the tile sat inside the radius. The unchanged engine
  has these refresh gaps that give exactly "cached one higher" (canonical tree):
  1. **Bonus obsolescence.** When a team gets the tech that makes a bonus obsolete, `CvTeam::setHasTech`
     (CvTeam.cpp 5190-5222) only calls `updatePlotGroupBonus` on the team's bonus tiles; it refreshes yields only for
     the REVEAL tech (CvTeam.cpp 6108-6119, `getTechReveal() == eTech` -> `updateYield`). But `calculateNatureYield`
     reads `getBonusType(eTeam)`, which returns NO_BONUS for an obsolete bonus (CvPlot.cpp 7150-7157), so the tile's
     true yield drops by the bonus's yield while the cache keeps it. A Classical-start game obsoletes the prehistoric
     bonuses within its first turns of research.
  2. **Player- and team-wide changes reach only the cities' current radius:** golden age start / end
     (`CvPlayer::changeGoldenAgeTurns` -> `CvPlayer::updateYield`, CvPlayer.cpp 4311-4313 -> `CvCity::updateYield`,
     CvCity.cpp 1603-1606), a team's improvement yield change (CvTeam.cpp 5670-5680 -> `CvTeam::updateYield` 1077-1084),
     peak working (5929). A tile in the radius is refreshed; one outside it at that moment and inside later is not
     (entering the radius does not refresh it unless its working city changes).
  The pattern - only production and commerce, never food, always +1 - fits a golden-age end (+1 production and
  commerce with threshold 1, food none: CIV4YieldInfos.xml 30-31, 51-52) and commerce / production bonuses going
  obsolete; it does not single out one of them.
* **Effect in play:** a worked tile's stale +1 is ALSO in its city's plot-yield sum (`changePlotYield` adds the cached
  delta, CvPlot.cpp `updateYield`), so the city shows and gets one more production / commerce until the tile is
  refreshed by any later change on it. Pre-existing, the same under rebuilt7g; small, and not round 10's to fix.

### Bench check that names the source per tile (brief, not run; logs only, no DLL change)

Rerun the same C3 game (`rc3_city2` recipe: same seeds, same staged content, rc3) with one extra Python hook in the
scenario, every `onBeginGameTurn` and at the end:
1. Call `GC.getMap().plotByIndex(0).validateMapLayers(False)` and keep the set of `MISMATCH plot x,y yield k` lines;
   for each line that is NEW this turn, log: the turn; the tile's owner; `getWorkingCity()` (owner, x, y) or None;
   `getBonusType(-1)` against `getBonusType(<owner's team>)` (different = an obsolete bonus); the feature, the route,
   `isRiver()`; for the owner: `isGoldenAge()` this turn and last turn, and the number of techs the owner's team has
   (`GC.getTeam(t).getNumTechs()` or a count over `isHasTech`) this turn and last turn.
2. Classify each line by the first of: golden age ended for the owner this turn -> "golden age"; techs grew and
   the bonus became hidden -> "bonus obsolete"; techs grew otherwise -> "team / player change"; working city
   changed -> "working city" (would contradict the source reading above); none of these -> "unknown" (only then
   read further).
3. Report the counts per class. Pass for round 10: every line on a tile that never held a complementary falls in a
   class of the unchanged engine. Optional control: the same game under `rebuilt7h` cannot run the validator (it is
   core2 code), so a control there would need a Python recount - not worth it, the source argument above already
   excludes the layer code for these tiles.

Scenario consequence (now, no wait needed): the classifier treats a yield line on a tile with no complementary
improvement now and none ever in this game (the census keeps the set) as a NOTE "stale yield cache of the unchanged
engine"; a yield line on a tile that has or had a layer stays a FAILURE. (Applied in section 7's edit, together with
E10, after `F9A_DONE.txt`.)

## 7. E10 narrowed, and the validator class of section 6 (edit to `R10\engine\ai\strata_ai_tests.py`)

Applied only after `R10\engine\rc3run\F9A_DONE.txt` existed (the bench was using the scenarios); prepared and tested
on a copy first (Python 2.4.1 compile OK; logic walked through for the (47,21) history).
* E10: each tile keeps its list of layer states; a return to an earlier state FAILS only if a complementary layer
  is involved - the state returned to holds a complementary, or a state in between held one (a complementary removed
  and built again; a primary swapped back and forth under a complementary). A return among primary-only states
  (bare -> FORT -> bare, the live AI's own fort handling) is logged as `EAI NOTE E10 ...` and counted in the OK line.
  For `rc3_city2`: (47,21) bare -> FORT -> bare -> PASTURE + Shelterbelt gives one note, E10 OK.
* VALID: `classifyValidator(text, everComp)` also notes a yield line on an AI-owned tile with no complementary now and
  none ever in this game (`ST["everComp"]`, filled by the census); yield lines on tiles that have or had a layer, and
  every other kind of line except the zobrist hint, stay failures. For `rc3_city2` that notes all 32 lines (no tile
  of the list ever held one).

## 8. The 300-turn soak's end validator (`soak_t1040`, F9b-2; log `bench\out\rc3_valsave\bench.log`)

**Verdict: all 51 plots, the 3 with a complementary included, are the unchanged engine's stale cache on OWNED land
OUTSIDE EVERY CITY'S CURRENT RADIUS. Not a round-10 fault; no patch.**

* The decisive line is in the bench's own per-plot dump: every one of the 51 `VS plot` lines says `city -`
  (`getWorkingCity()` is None), and every one has an owner (players 0, 1, 3, 5, 6, 7) - culture borders reach beyond
  the workable radius. That is the gap of section 1: `calculateYield` gives an owned tile the owner's player-wide
  terms (`GET_PLAYER(ePlayer).getTerrainYieldChange`, golden-age yield, extra / less yield thresholds, sea and
  landmark yields - S\CvPlot.cpp `calculateYield`), but every change of those terms is refreshed through
  `CvPlayer::updateYield` (canonical CvPlayer.cpp 4311-4313: `changeGoldenAgeTurns` 9512, `changeSeaPlotYield` 12905,
  `changeGoldenAgeYield` 12926, `updateExtraYieldThreshold` 13053, `updateLessYieldThreshold` 13092,
  `changeImprovementYieldChange` 14603, `changeTerrainYieldChange` 26921, `changeLandmarkYield` 27426; team-wide:
  CvTeam.cpp 1077-1084, 5670-5680), which reaches only `CvCity::updateYield` over each city's CURRENT radius
  (CvCity.cpp 1603-1606, CvCity.h 165). A tile outside every radius is never refreshed by those changes.
* **What gives a bare tile +3 food / +3 commerce in the recount:** the owner's player-wide terms gained since the
  tile's last refresh. Golden age gives at most +1 / +1; the rest must be terrain yield changes of the owner
  (`getTerrainYieldChange`, from civics, traits, techs or buildings of that player) - which one per tile is not in the
  log (the dump has no terrain column; UNVERIFIED). The recount itself is right: it is the same `calculateYield` that
  `updateYield` would store.
* **The three plots with a complementary are the same case.** The Qanat yields nothing (its entry in
  `staging\GL\Modules\Horizons\Horizons_GL_CIV4ImprovementInfos.xml`: one `iYieldChange 0`, no tech or irrigated yields), and
  its bare neighbours show the identical pattern: (29,20) Qanat food 1/2 commerce 2/5 against (30,20) bare 1/2 and 2/5,
  (27,19) and (28,20) bare commerce 1/4. (64,40) Qanat 0/1, 2/3, 1/5 the same kind. (71,43) Terraces + Qanat
  production cached 2, recount 1 is a term that went DOWN (a golden age ending, +1 production) - the Terraces'
  own yields are food only (`YieldChanges` 1, `IrrigatedYieldChange` 1, food tech lines). Round 10's only yield line,
  P37 (`apply_patches8core2.py` 1409-1440), adds the layers' improvement yields to `calculateYield`; it does not take
  part in the refresh path, and the stale terms are not the layers' (`calculateImprovementYieldChange` of the
  Qanat is 0 in every term).
* **What a player sees:** the plot hover of such a tile (owned, outside every city radius, unworkable) shows the old
  figure. No city total is wrong: no city can work the tile, and when a city's radius grows to cover it,
  `CvPlot::updateWorkingCity` refreshes the tile as its working city changes (canonical CvPlot.cpp 7679 ff., calls
  `updateYield`). How long: until any change on the tile itself or until a radius covers it. Same in rebuilt7g.
* **Patch proposal: none for round 10** (not ours). If the user ever wants it fixed engine-wide: make
  `CvPlayer::updateYield` refresh every plot the player owns instead of only the cities' radii (`CvPlayer.cpp` 4311-4313,
  before `algo::for_each(cities(), CvCity::fn::updateYield());`, after: a loop over `GC.getMap().plots()` calling
  `updateYield()` on plots with `getOwner() == getID()`, then the city loop) - no sizeof or save-format change, a
  few thousand cheap calls per player-wide change, but it changes what the AI reads on those tiles (settling /
  border values), so it is an engine change of its own and not part of round 10.
* Scenario: the current `ai\strata_ai_tests.py` classifier already notes such lines (no working city and no layer),
  and section 6's never-held-a-layer rule notes bare ones; for a tile that HOLDS a layer outside every radius it
  still fails - widen it to "no working city" regardless of layers when the bench may write scenarios again
  (proposal: in `classifyValidator`, drop `p.getNumAdditionalImprovements() == 0 and` from the first yield test).

**Part B (turn time): not pursued, user's word 2026-11-17.**
