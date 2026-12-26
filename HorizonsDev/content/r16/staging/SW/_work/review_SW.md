# Batch SW - review by `r16-rev-py` (2026-12-07/08)

Read as a stranger: `HzSunward.py` (2,269 lines), `HzSunwardData.py`, the pulse XML, `blocks_SW.md`, `notes_SW.md`,
`test_sw.py`; the engine source of rebuilt18 (`C:\Users\jeffr\HorizonsStore\engine\c2cbuild18\Sources`, SRC below);
the live `SdToolKit.py`, `HzVoyages.py`, `HzWorldwright.py` / `Data`, `HzCrescendo.py`, `BugEventManager.py`.
Test line BEFORE the review: `RESULT: 91 checks, 0 failed` (python24, `_work\py_check\out_before_review.txt`).

## 1. Engine facts checked (each call the module makes against SRC)

| claim | verdict | where |
|---|---|---|
| `CyPlayer.getCapitalCity()` / `getCity(id)` give None for no city (the module's `is None` tests are right) | TRUE | CyPlayer.cpp 1449-1453, 1573-1577 (`city ? new CyCity(city) : NULL`, manage_new_object) |
| `CyCity.changeHasBuilding(i, b)` = `CvCity::changeHasBuilding` -> `setHasBuilding` -> `processBuilding` (no validity test) | TRUE | CyCity.cpp 507-510; CvCity.cpp 14295-14335 |
| `setHasBuilding` flushes the canTrain cache of that city | TRUE | CvCity.cpp 14323-14326 (`invalidateCachedCanTrainForUnit(NO_UNIT)` -> dirty, 2459-2468) |
| the feed marker's FreeBuilding reaches every city of the owner, also added / removed later | TRUE | CvCity.cpp 5162-5168 -> CvPlayer::processBuilding 7490-7493 -> changeFreeBuildingCount 13650-13676 -> CvCity::setFreeBuilding 14781-14810 (-> changeHasBuilding) |
| a unit queued while the gate closes is dropped before production | TRUE | CvCity::doTurn 1335 `doCheckProduction` before `doProduction`; 16359-16366 `canContinueProduction` -> `canTrain(unit, true)` (3204-3205) |
| `unitBuildImprovement` comes after the FeatureChange is placed and after the delayed kill, unit still on its plot | TRUE | CvUnit::build 11209 (changeBuildProgress -> CvPlot.cpp 12150-12152 setFeatureType), 11244-11250 kill(true), 11259 event; CvUnit::killUnconditional returns before setXY when bDelay (~1594-1598) |
| `setFeatureType` never removes an improvement unless the new feature is NO_FEATURE (veil on a Sun Scoop plot keeps the Scoop) | TRUE | CvPlot::setFeatureType, the block "Remove improvement that requires old feature" acts only when the new feature is NO_FEATURE |
| founding a city on a berth (or a quarry) clears it (test G3's assumption) | TRUE | CvCity::init 325-329 (iPopDestroys 0 or 1; MF gives berth and cuts `iPopDestroys 0`) |
| triggers do not run at all under GAMEOPTION_NO_EVENTS | TRUE | CvPlayer::doEvents 22801-22804; called only for non-NPC players, CvPlayer.cpp 3845-3848 |
| `sdGetGlobal` returns the stored object itself (so `id(rec)` caches are stable and `_store` costs a dict write, no pickling) | TRUE | SdToolKit.py 72-82 (BugData table in memory; pickled at save time only) |
| BUG catches a handler's exception (a turn cannot stop on ours) | TRUE | BugEventManager.py 299-305 |
| bindings the module calls (`isWrapX`, `plotByIndex`, `getFeatureVariety`, `setFeatureType(int,int)`, `isHumanDisabled`, `isNPC`, `isMinorCiv`, `addReplayMessage`, `isOption`, `setAutomatedCanBuild`, `cities`, `getBuildingCount`) | all bound | CyMapInterface.cpp, CvPythonPlotLoader.cpp 51-111, CvPythonPlayerLoader.cpp 37-442, CyGameInterface.cpp |

## 2. FIXLIST R1 - the mass gate: ANSWERED, it holds

Yes. A building given by Python with `changeHasBuilding` satisfies the Cohort's `PrereqAndBuildings` in every path:
the feed marker in the capital (`changeHasBuilding`) runs `processBuilding`, whose `FreeBuilding` adds
`BUILDING_HZ_SW_FEEDSTOCK` to every city of the owner through `setFreeBuilding` -> `changeHasBuilding` (chain in
table 1). `CvCity::isPlotTrainable` tests `isActiveBuilding` = `hasBuilding && !isDisabledBuilding`
(CvCity.cpp 1977-1989, 14283-14287) - no distinction between built and given. Human and AI use the same `canTrain`;
the per-city canTrain cache is marked dirty by every `setHasBuilding` (14323-14326), so neither the city screen nor the
AI reads a stale answer; the can-construct cache of `c2c-megacity-engine-facts.md` is for BUILDINGS, not units.
Limits: (a) with `bTestVisible` the building test is skipped (1966), so the Cohort SHOWS in the build list without
the gate (greyed) - good for a player who must learn the system; (b) Earth cities never get FEEDSTOCK
(`isValidBuildingLocation` in setFreeBuilding, FEEDSTOCK lacks MAPCATEGORY_EARTH) - irrelevant, the Cohort needs a
docking bay; (c) two Cohorts finished by ONE city in one production loop overdraw once (popOrder does not re-test) -
the "overdraw of one" the author accepted.

## 3. FIXLIST R2 - automation: ANSWERED; closed for automated workers, OPEN under AI autoplay

- AI players: NEVER. Both builds are map works (`hzIsMapWork`: FeatureChange set, CvInfos.h 3846). The AI's improvement
  loop skips map works (CvCityAI.cpp 10396); the map-work planner values a FeatureChange by `hzPhiFeature` and returns
  0 when the target is not better than the feature now (10901-10904): CUT_A / FILMS_NEW (no yields) vs none / BERTH
  (no yields) = 0. And an AI never holds the feed marker, so it never trains a Cohort.
- A HUMAN seat's planner: the map-work planner skips them (only `hzIsNewMapWork` builds, 10964), BUT the ordinary
  improvement loop skips only NEW map works for humans (10396), so the placeholder improvements
  (`IMPROVEMENT_HZ_SW_QUARRY_SITE` on Mercury / asteroid surface, `..._FIELD_SITE` on a berth) are scored there like
  any improvement on an owned plot of a city: value = nature yields - 0 on an unimproved plot, kept on ties
  (`plotValue >= newValue`, 10475-10480; our improvements come first, the loop runs from the highest index down). So
  an automated Rigger / Assembly Swarm / Prospector of the player CAN open quarries (1,000 gold each) on plots the
  player did not choose, also beside a city - a rule-11 breach. UNVERIFIED in the game whether another improvement
  always wins there; the path exists.
- FIX (round 12's answer, HzWorldwright.py section 4): once per human seat and build, both builds are switched OFF for
  automated groups (`CyPlayer.setAutomatedCanBuild(i, False)`; read by `CvUnit::canBuild` for automated groups only,
  CvUnit.cpp 11153-11163), recorded first in the record (`aut`, "player:civ:BUILD") so a later choice of the player in
  the automation settings is never touched again. New step `_stepAuto` (first step of a human's pulse; the pulse runs
  from Mercury Disassembly on = the quarry build's own technology).
- OPEN: a human seat under AI AUTOPLAY is not an automated group, so the flag does not bind; the ordinary loop still
  scores the placeholders for it (isHumanPlayer(true), decision 18.6). Python cannot close this. Options for the
  coordinator: accept (autoplay is the player's own choice), or the XML reviewer gives the two placeholders a large
  negative yield (they are never placed, CvPlot.cpp 12080) so they score 0 - then they can still win only where no
  improvement scores above 0. Bench: autoplay 20 turns of a seat with the technology, count quarries.

## 4. The four promises

| promise | verdict | proof |
|---|---|---|
| a turn never stops on our exception | HOLDS | every entry point (pulse, storyCanDo, giveMassCallback, the six BUG handlers, the Epilogue wrapper, setDial, the tab API) catches its own; BUG also catches handler errors (BugEventManager.py 299-305); new check RV17 makes eleven engine calls fail one after the other through pulse, story, build event and unit built: nothing escapes, the record stays valid |
| a save is never harmed | HOLDS after fix K (below) | the record is plain ints / lists / dicts / str (REC1); `sdGetGlobal` hands out the stored object, BugData pickles it at save time only; round 15's entries get two extra int keys its `_validEntry` ignores (HzVoyages.py 386-394); the automation switches are saved by Type (`WRAPPER_*_CLASS_ARRAY ... REMAPPED_CLASS_TYPE_BUILDS`, CvPlayer.cpp 18758 / 20155) so removal cannot misalign them. FOUND: a rebuilt record (damage) or a part that did not name the Keystone STRIPPED an earned Keystone at the next periodic check or capital move - fixed |
| a city's nine plots are never touched | HOLDS | exactly one map write in the file (`_setLook` -> `p.setFeatureType`, grep of every `.set*` / `.change*` call: the others are marker buildings, the AIs' gold and the automation switch); `_free` tests the plot and its eight neighbours wrap-aware; new check RV10 attacks it - five cities on the ring beside the Sun, berths and fields plus one beside five quarries, every place laid, 70 turns to stage 5 with veils and deep quarries: 300+ writes, none on a forbidden plot. The engine's OWN builds are the player's choice (or, closed now, automation: R2) |
| the per-turn cost is what the plan promises | HOLDS in engine calls; times only on the bench | steady turn, 8 players, 80 fields: 174 engine calls (COST1); audit turn 448, a 40-change look turn 1,332 (RV18); `unitBuildImprovement` for any other build: 0 calls (E1); `buildingBuilt` for any building but the Coordinator: 0 calls (RV11). The one heavy part is the Sun search: 2 x `SCAN_PER_TURN` = 12,000 engine calls a turn for 7 turns once per game - the spec guessed 10 ms; at 1-2 us a boost call that is 12-25 ms, at or above decision 2.6's 20 ms. Bench measures `STATS["world"]` on those turns; `SCAN_PER_TURN` 3,000 halves it (14 turns). Load-time cost (not per turn): `_resolve` reads every Type name of seven info tables once per load |

## 5. What I changed (all in `staging\SW`; each change carries a "review r16-rev-py" comment)

| # | finding | change | checks |
|---|---|---|---|
| A | FIXLIST R2: automated work units of a human seat could open quarries / lay fields the player did not choose (section 3) | new step `_stepAuto`: both builds OFF for automated groups, once per seat + civilization + build, recorded first in rec `aut` | RV1-RV4 |
| K | an earned Keystone was removed by `_seat` when the part did not name it (record rebuilt after damage, WorldBuilder, slot quirks): `_wanted` lacks it -> the check removes it everywhere; a capital move cleared it in the old city and did not set it in the new | `_seat` ADOPTS a Keystone the player already holds (`ks`) before checking or moving; it never creates one | RV8, RV9 |
| N | GAMEOPTION_NO_EVENTS: no trigger runs (CvPlayer.cpp 22801), so no Keystone could ever be earned and round 16 would make the Dyson victory UNWINNABLE (round 8's road alone never needed a pulse: the Coordinator's prerequisites in P2K_CIV4BuildingInfos.xml are tech, population and buildings) | the dormant-map rule extended: in a game without events a team that owns the Coordinator gets the Keystone in the city that holds it - new BUG handler `buildingBuilt` (one integer compare for every other building) and a check after each load; one message to the human (new text `TXT_KEY_HZ_SW_KEYSTONE_ALONE`, also sent now on a map without a Sun, where the grant was silent) | RV11-RV16 |
| R | rivals ended one field ABOVE their caps (test before the purchase: 16 of 104 = 15.4 %, all AIs 47 = 45.2 %), DECISIONS 9.6 says "at most" | caps tested after the purchase: 15 / 46 of 104 | AI4 (tightened), RV5 |
| W | with every place taken, every AI walked the 104 ring plots every turn (~210 engine calls each) | `_rival` returns when no berth is open | RV6 |
| C | round 12's cap was raised to 400 at EVERY start, in every game (even with no Sun, before any technology): round 12's own M1 rows reach 300 % (HzWorldwrightData.py 113), so round 12 alone ran faster with round 16 installed | the cap only while round 16 RUNS (active record, Sun found) - decision 9.7's words; restored (only what we raised) when another game is loaded | MI0, MI1, MI4 |
| D | the destiny report showed First Field + Keystone stations in every game, also where they can never be reached (no Sun, before activation) | the three stations only while round 16 runs; round 8's station back otherwise | MI0, MI4, K8 |
| S | `_scan` appended plots while reading: an engine failure half-way left them in the record and the re-read chunk appended them again (the Sun is deduplicated later, the quarry plots were not) | chunk collected locally, added only when read whole | RV7 |

Also: `gen_sw.py` gained the one text key (19 keys, `--check` exit 0); the test file's fakes gained `isOption`,
`GameOptionTypes`, `setAutomatedCanBuild`; ST3 expects six handlers. Mutation check: the seven discriminating new or
tightened checks (MI0 MI4 AI4 RV5 RV7 RV8 RV9) FAIL against a copy with the old behaviour put back (scratch run,
7 failed) and pass against the module.

Test line AFTER the review: `RESULT: 111 checks, 0 failed` (91 author checks, 1 tightened, 20 new: MI0, MI4, RV1-RV18).

## 6. Read and found sound (no change)

- `bearing` (integer octants, the INTERFACE_CHANGES fix), `_finishScan` (largest 8-connected group, rounded centre,
  ring by terrain at distance 1-2), `stageFor` / `thresholds`, `_looks` (bounded: two passes, budget, cursor reset on a
  stage change; a refused write ends the pass, no endless loop), `_quarryLooks`, `_audit`, `_recount` (berths under a
  new city vanish: CvCity::init 325-329, iPopDestroys 0), `beamShares` (D1 all 255 x 165 dials), marker bit swaps.
- `_sails`: arrival stays at least next turn (`L + T > turn + 1` before each cut), at most 40 % of the flight, only
  the player's own ships of the same civilization; round 15 keeps no cache (it reads `L`, `T` each turn,
  HzVoyages.py 276-285, 745-766).
- Epilogue hook: never twice, never our own copy as "the original", survives a reload (K5-K7); answers round 8's
  verdict on any error.
- Mass gate overdraw: bounded to one Cohort per city per production loop (section 2 c).
- Python 2.4: the whole file compiles and runs in python24.dll (the harness loads it).

## 7. Open - for the bench (also added to FIXLIST "For the bench")

1. Time per part (`report()` -> STATS): the 7 scan turns (decision 2.6: 20 ms), a veil turn (40 writes), an audit
   turn, a steady turn with all players past Swarm Orchestration.
2. R2 under AI AUTOPLAY of the player's seat (not closable from Python): 20 autoplay turns with Mercury Disassembly
   and a Rigger near Mercury - count quarries opened and gold spent. Also once: the automation flags of both builds read
   0 for the human seat after the first pulse (`CyPlayer.isAutomatedCanBuild`).
3. The feed gate in the real city screen: the Cohort appears / greys at once when the marker comes / goes (the canTrain
   cache is dirtied by source; the UI list refresh is not proven).
4. NO_EVENTS game: build the Coordinator (WorldBuilder) -> Keystone + message -> victory.
5. Multiplayer is NOT safe as written: the look cursor and the once-per-session audit live in memory per machine, so
   a machine that loaded mid-pass writes different plots in a turn (out of sync). The player plays single-player
   (ENGINE_SWARM 264); not fixed.

## 8. For the coordinator to decide

1. **Accept fix N** (NO_EVENTS keeps the Dyson victory by the Coordinator alone, like decision 13.1 for a map without
   a Sun) - recommended; the alternative is a guide line "Sunward needs random events" and a victory that cannot be won.
2. **Autoplay and the placeholders** (R2 rest): accept, or ask the XML reviewer to give both placeholder improvements
   a strongly negative yield (never placed, CvPlot.cpp 12080) so the planner scores them 0. Recommended: accept now,
   decide after bench item 2.
3. **Texts under NO_EVENTS**: in such a game "Open a Mass Quarry" still costs 1,000 gold for nothing and the Cohort
   stays greyed forever; the XML reviewer could add "(needs random events)" to the build's and the Cohort's help.
4. **Fix C narrows decision 9.7** to "while round 16 runs in this game" (an active record with the Sun found). If the
   coordinator meant "while round 16 is installed", revert hunk C (one `if _runs():`).
