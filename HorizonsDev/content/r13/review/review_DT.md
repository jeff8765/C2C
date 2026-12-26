# Review DT: the round 13 run-time code (r13-rev, 2026-12-05)

This review was read only. Nothing in DT, DM or the map script was changed. The only files written are this one,
`py24_dt_dm.py` and `py24_dt_dm.txt`, all in this folder.

**Files read**
- `staging\DT\Python\Contrib\HzDeepTime.py` (2,211 lines), `HzDeepTimeData.py`
- `staging\DM\Python\Contrib\HzDeepTimeRules.py`
- `staging\DT\Python\wrappers_DT.py`, `patch_init_DT.md`, `patch_history_DT.md`
- `tools\apply_core_patch_dt.py` (structure only)
- `mapfix\v4\C2C_Sol.py`, compared with v3, and `v4\CHANGES.md`
- DT XML: the terrain, the markers and the triggers
- `staging\DT\_work\test_dt.py`: what it does not cover

**Judged against:** DECISIONS_R13 (1-28), INTERFACE_DT_DM, BENCH_R13, and the engine source
`HorizonsStore\engine\c2cbuild15\Sources`.

**Line numbers:** "HzDeepTime" lines are lines of `HzDeepTime.py`. "Rules" lines are lines of `HzDeepTimeRules.py`.
Engine lines are given as file:line.

**Verdict:** two findings must be fixed before install (M1, M2). Both are small. M1 is the bigger risk: a new Ice Age
game whose map is regenerated at turn 0 gets a dead Act I. Six findings should be fixed (S1-S6); S1 and S2 are the
cheapest and matter most. The rest are notes. The decision-21 guarantees hold as decision 21 words them (section 3,
point 1). Note N1 is a gap between that wording and its title, which the lead should settle.

## 1. Must fix before install

### M1. Regenerating the map in game leaves Act I dead and turns the new shelf into Plains

**Where:**
- HzDeepTime 2177-2198: there is no `MapRegen` handler.
- HzDeepTime 767-791: `_activate` reads the map script's strings once, at GameStart.
- HzDeepTime 682-714: `_netShelf`.

**Engine:**
- `CvGame::canRegenerateMap` (CvGame.cpp:699) is true at turn 0 in single player.
- `regenerateMap` (CvGame.cpp:704) reports `MapRegen`, not GameStart.
- BugData does not reset its tables on `MapRegen`. Neither BUG nor any Contrib module except AutoSave listens to it.

**Scenario:**
1. The player starts an Ice Age game (Ice Age is the default option). GameStart runs; DT activates, reads map 1's
   ~3,000 `HzDT1:` strings into `base`, clears them, and stores map 1's header.
2. The player dislikes the start and presses Esc > Regenerate Map. Map 2 gets its own strings and header.
3. DT never reads map 2: the record still has `v=1` and map 1's baselines, and `_first` stays True.

**Effects:**
- `_context` lays map 1's Holocene values over map 2.
- Every T1 to T5 item is compared with map 1's T0. Almost all of them go to `fx` as "foreign", so map 2's ice never
  thaws and its shelf never drowns.
- At the first reload, `_netShelf` finds map 2's Shelf Plain without a stored key, so every dry shelf plot of map 2
  becomes PLAINS.
- Map 2's strings stay in every save.

The bench walked around exactly this in C1. It ran `regenerateMap` and then "deleting DT's record so DT activates
afresh" (BENCH_R13, the Holocene variant). No test covers it.

**Smallest fix (HzDeepTime):**
- Register `("MapRegen", onMapRegen)` in `HzDeepTime.__init__`.
- `onMapRegen`: `SdToolKit.sdSetGlobal(D.RECORD_MOD, D.RECORD_KEY, {})`, then `resetCaches()`, `_newGame = True`,
  and `_activate(rec, True)` on the fresh dict.
- Add a test: activate, regenerate with different strings, and check that `base` equals map 2's strings.

### M2. `_evacuate` can kill or capture other units, and silently deletes the units it cannot place

**Where:**
- HzDeepTime 1463-1522.
- The held path in HzDeepTime 1397-1399, used for the cut drownings and the emergences on a pulse's last turn.
- HzDeepTime 1358-1359: sea ice (an impassable feature) in the main path, on any pulse turn.

**Engine facts:**
- `CyUnit.setXY` runs `CvUnit::setXY` (CvUnit.cpp:15233). A unit that can fight and lands on a plot with enemy units
  that cannot defend captures or kills them (`unitX->kill(true, eMyPlayer, true)`, about +125 lines into the
  function). A combat unit placed beside an enemy combat unit just shares the plot with it: two hostile stacks on
  one plot.
- `_evacuate` checks only domain, foreign city and `isImpassable`. It does not check enemy units, map category,
  closed borders, or air / immobile domains.
- A unit with no place within 6 rings is only counted (`_skip("unit without a place")`). The plot still changes.
- In the held path, `setPlotType(.., False, True)` runs `CvPlot::erase(s_iHzKeepUnits == 0)` (CvPlot.cpp:583,
  called from setPlotType at 7431). With the counter at 0 that is `erase(true)`, which kills every unit still on the
  plot, without a message.
- The main (reshape) path is safe: `hzMoveUnitsOff` uses `jumpToNearestValidPlot`, which searches the whole map.

**Scenarios:**
1. **Capture.** A barbarian warrior stands on a cut shelf plot that drowns on T3's last turn. The nearest land plot
   holds the player's worker. The barbarian is "evacuated" onto it and the worker is captured.
2. **Unit lost.** A settler or Great Person stands on the last plots of a bridge that drown together in
   `_applyHeld`, in sorted order. Each step it hops to the next bridge plot. Once it is more than 6 rings from any
   land, `erase(true)` deletes it.
3. **Ship capture.** A polar sea-ice item moves a barbarian galley onto the player's work boat.
4. **Space.** On Sol, space is flat land (map script v4 line 703). A land unit near the disc rim can be placed on a
   space plot it may not enter.

**Smallest fix (HzDeepTime 1503-1509):**
- Replace the hand checks with the core's own test, `u.canEnterPlot(q, False, False, True)`, as
  `doVolcanoPlot` does. It is exported (CvPythonUnitLoader.cpp:19) and covers domain, enemy units, borders, map
  category and impassable plots. Keep the foreign-city check.
- When any non-animal, non-cargo unit finds no plot, `_evacuate` returns False. Then `_apply` holds the plot
  (`_hold` + `hold[i]`, return 0) instead of changing it. It rejoins at the next pulse.
- Add a test: an enemy unit at the nearest plot, and a unit 7 rings from any land, both in the held path.

## 2. Should fix

### S1. The engine's own coast / sea / ocean re-terrain makes DT mark its own plots "foreign"

**Where:**
- HzDeepTime 1245-1255: `_check` compares the exact terrain.
- HzDeepTime 717-731: `_willChange` makes the same comparison.

**Engine:**
- `CyPlot.reshape` runs `hzReshape` (CvPlot.cpp:1710), which calls `setPlotType(new, true, true)`.
- That re-terrains every water neighbour by the engine's distance rule (CvPlot.cpp, 31-77 lines after the start of
  setPlotType).
- It then continues one plot further in the same direction: `correctWaterTerrains`, CvPlot.cpp:3021, with
  `bContinue` defaulting to false on the recursive call (CvPlot.h:267).
- The engine's rule is not the rules' rule. The rules use ring 1 = coast and ring 2 = sea only around dry land
  (Rules 752-782); otherwise they keep the baseline.

**Scenario:**
1. A shelf plot drowns (phase 4).
2. The engine re-terrains a neighbour from COAST to SEA, and the plot two steps out from SEA to OCEAN.
3. Later in the same walk, those plots' own phase-5 "coast" items find the live terrain differs from what DT
   expected in state A, and mark them `fx`.
4. From then on DT never touches them again, including later sea-ice melt or freeze.

**Evidence:** this is very likely most of the 404 `fx` plots in C3 and the "12 changed by others" left off target.
It also explains the two water mismatches (section 4).

**Smallest fix:**
- In `_check` (and `_willChange`), when the live and expected plot types are both WATER and both terrains are in
  the salt-water families, do not call it foreign. Play the item to its target.
- In `_applyHeld` 1542-1552, also correct the second ring (`_neighbours` of the neighbours), not only the first.

### S2. After a reload the walk list can shift, and DT acts on other people's changes

**Where:**
- HzDeepTime 1115-1120 and 1170-1209: `_walkList` is rebuilt every session from `_diff(A, B)`, but `P["pos"]` is an
  index saved in the record.
- HzDeepTime 495-522: `_grid` takes the LIVE map as the baseline for every plot not in `base`.

**What drifts:**
- Any terrain or feature change on such a plot changes the rules' context at the next load. Examples: workers
  chopping or planting forest, round-12 Earthworks (GREEN_THE_DESERT, LAND_FILL, EMPOLDER), core volcanoes.
- After a load mid-pulse the list can then gain or lose items before `pos`. One item is skipped (it is never played
  and later counts as foreign). Another is walked twice (live = B, not A, so it goes to `fx`).
- A game played straight through and the same game with a save and load in the middle then differ (point (f)).

**Second effect:**
- In one session, a player's Earthworks greening (desert to scrub) on a plot DT never touched is "foreign" and is
  left alone.
- After a reload, scrub is the new baseline. The next dry margin can play scrub to desert, undoing the player's
  work. The interface's rule (INTERFACE_DT_DM line 66: "skip what someone else changed") is kept or broken
  depending on whether the player reloaded.

**Smallest fix:**
- At `_startPulse`, store the walk as plot indexes with their from-values: `P["walk"] = [(i, ptA, terA, featA), ...]`.
  This is ints only, at most ~2k entries per pulse, and is dropped at the pulse end.
- `_pulseStep` walks that list, looking each item up in the session's diff by plot index.
- `_check` compares against the stored from-value instead of `_expect` from a drifted context.

### S3. A player's feature is removed when DT changes the plot's feature

**Where:** HzDeepTime 1352-1357, in `_apply` (same plot type).

**What happens:**
- `changesFeat` compares the rules' A and B features. If it is true and the live feature is anything other than B's,
  the live feature is removed. `_check` never looks at the feature.

**Scenario:**
- The player plants a forest (or Earthworks places a feature) on a plot whose Act II margin changes the terrain and
  drops the feature (A's feature is -1 and so is B's, but the terrain changes, so it is not "foreign").
- Or a "veg" item gives the plot jungle: the player's forest is deleted and jungle placed.
- Worked land holds only for plots with an improvement (HzDeepTime 1258). A forest has no improvement.

**Smallest fix:** remove the live feature only when it equals the expected from-feature (`fromV[2]`). Otherwise
leave the feature and, if it is not valid on the new terrain, let `_keepValidFeature` decide.

### S4. One failing item stalls a state for the rest of the game

**Where:** HzDeepTime 1191-1209 and 2110-2122.

**What happens:**
- The whole pulse step sits in one try block. An exception in `_apply` for one item leaves `P["pos"]` unchanged:
  it is written only after the loop.
- Plots already changed this turn are re-walked next turn and go to `fx`.
- If the exception recurs, the pulse never advances. Only the first failure is logged (`_log` writes each place
  once per game session).

**Smallest fix:**
- Put a try around each `_apply`: on an exception, `_log("pulse item")`, `_skip("error")` and `k += 1`.
- Write `P["pos"] = k + 1` inside the loop after each item, so a failure never rewinds the walk. Avoid
  try/except/finally in one statement: Python 2.4 does not allow it.

### S5. `_evacuate` misses impassable land and air units

**Where:** HzDeepTime 1482.

**What happens:**
- `bSea = domain == 0` sends DOMAIN_AIR and DOMAIN_IMMOBILE units to "land".
- An air unit based on a non-city land plot, such as a C2C airbase or fort, is put on bare land.

**Fix:** covered by M2's `canEnterPlot`. If it refuses every plot, hold the plot.

### S6. The overlay posts "Forecast overlay on." every turn while it is on

**Where:** HzDeepTime 2128-2129 and 1768-1771.

**What happens:** `onBeginActivePlayerTurn` calls `overlay(True)`, which recomputes it (fine) and messages the
player again (noise).

**Fix:** add a `bQuiet` argument for the redraw.

## 3. Notes

1. **Decision 21: wording against title.**
   - The code honours the three guarantees as decision 21 words them. Capitals are judged against the high sea.
     No city can be founded on shelf. The doorstep is tested when its turn comes, for any owner, in the held path
     too. Razed doorsteps rejoin. City plots are never touched.
   - But "no city is ever cut off by the sea" is stronger than ring 1. A non-capital city founded on a small
     Holocene island that is joined to the mainland by shelf ends on a 9-plot island after the thaw.
   - Whether that is acceptable is the lead's or the player's call. Either tell the player exactly this, or add a
     rule: do not play a `cut` item (key >= 1000) whose drowning would leave a city's land area below a floor.
2. **Story pacer** (HzDeepTime 1909-1911).
   - `CvPlayer::doEvents` (CvPlayer.cpp:22798) calls `initTriggeredData` for EVERY eligible trigger before rolling
     the weights, and PythonCanDo runs there after the city pick (CvPlayer.cpp:21519).
   - So the lowest-index DT story that is eligible claims `_storyMemo` on every lane turn, even when it then loses
     the roll. The stories of a lane are offered strictly in XML order, one at a time. A low-weight story at the
     front blocks the ones behind it.
   - The overall rate is unchanged. If that order is not wanted: give the lane turn to `eligible[(iTurn // 8) % n]`.
3. **Polar rows are never restored.**
   - The map script sets `CLIMATE_ZONE_POLAR` on the glacial rows (v4 line 1390). DT never sets them back.
     INTERFACE line 50 says the run time "may".
   - Only the engine's choice of water terrain for a new water plot reads the zone (CvPlot.cpp:7526). Low impact,
     but after the thaw those rows stay polar for the engine.
   - Fix: restore the rows of `polarRows(ctx, 1000)` minus `polarRows(ctx, cold)` at each pulse end.
4. **First-turn cost per game session is unmeasured.**
   - After every load, the first pulse, forecast or overlay builds the context: `_grid` (whole map, ~6 calls per
     plot) + `_featOk` (features x terrains) + `R.prepare` + two `R.world` + `R.diff`.
   - `_firstLook` also walks the whole map in `_netShelf` at every load.
   - Quiet turns are cheap (section 5). The bench should read DT's own "rules prepared in" line on the 164 x 164 save
     and a Giant map, and time one load mid-pulse.
5. **Rules version mismatch** (Rules 1071).
   - An Ice Age game whose header no longer unpacks (DM bumped VERSION) silently re-measures the lines, phases and
     pluvial lakes from the baseline every session (HzDeepTime 561-567).
   - Identical only if the algorithm is unchanged; otherwise pluvial plots go foreign. No line is logged.
   - Fix: `_note("rules header version differs - re-measured")`.
   - The header's `oceanMin` is written but never read back. Harmless: the world size cannot change.
6. **Record size in the save is unmeasured.**
   - The record holds `base` (up to ~3.5k tuples of 7 ints), `known`, `fx`, `hold` and the running pulse's
     `defer` / `extra`. All are bounded by the Earth plots, and nothing grows without bound.
   - BugData pickles it at every save. Ask the bench for the save-size delta at the end of T5.
   - Nothing writes to `CyGame.setScriptData` directly; only BugData does, as for every pack module.
7. **Hot seat.** The question can reach two humans before either answers. The first answer wins and the second is
   ignored without a message (`answer` 1816). Tell the second player.
8. **Non-Sol maps.**
   - `earthZone` (Rules 193) makes every Earth-terrain plot "Earth", so Act II margins act on the whole map with the
     equator at the middle row. That is right for latitude maps.
   - It means nothing on wrap-Y or toroidal maps. Consider `_mapAllowed` False for act 2 when `isWrapY()`.
   - `_clearRiverEdges` (HzDeepTime 1455) ignores the X wrap for the west neighbour. Sol does not wrap; the engine
     path does handle the wrap.
9. **The Earth zone is recomputed from live terrain each session** (HzDeepTime 560). A plot that becomes an Earth
   terrain by any other means joins the climate at the next load. Today no Earthworks stage turns a space terrain
   into one; keep it that way.
10. **Small items.**
    - `_activate`'s `bNew` is unused (HzDeepTime 767).
    - `reshape refused` still counts as applied and charges a drowning (HzDeepTime 1404-1406, 1368-1369).
      In practice it is unreachable after the `wouldRecalculateAreas` test.
    - The worked-Shelf-Plain path (1333-1338) redraws terrain but charges `COST_FEATURE`.
    - `_states` / `_diffs` are never pruned within a session: a few MB over a long Act II.
11. **Map script.**
    - Holocene matches v3 except for the option (the CHANGES proofs).
    - The write and change loops of `iceAgePass` (v4 1363-1388) sit outside its try. Python setter exceptions are
      unlikely, but one would leave a half-made glacial map with every string written. Low risk because it runs
      last in `afterGeneration`.

## 4. The five plots "re-terrained by something outside DT" (BENCH_R13, C3 end-of-thaw comparison)

### The three land plots: the core volcano events, not DT

- `EVENTTRIGGER_VOLCANO_ERUPTION_EXTINCT` takes ROCKY / BADLAND / JAGGED plots (`CIV4EventTriggerInfos.xml`
  15234ff). It has `PythonCallback doVolcanoNewEruption`, which calls `doVolcanoPlot`. That function turns a hills
  or peak plot into `PLOT_LAND` + `TERRAIN_ROCKY` (CvRandomEventInterface.py ~6215-6218). So:
  - (74,109) and (96,109): JAGGED to ROCKY.
  - The Holocene run's (106,74): BARREN to ROCKY. Its plot needs `EVENTTRIGGER_VOLCANO_ERUPTION_NEW`'s own plot
    rule; I did not trace that one.
- `EVENTTRIGGER_VOLCANO_GOES_EXTINCT` runs `doVolcanoExtinction`, which calls `setPlotType(PLOT_HILLS)` +
  `TERRAIN_ROCKY` (~6300-6301). So:
  - "One of them now hills": eruption, then later extinction.
  - (64,105): ROCKY hills where the target is flat.
- Both events fire on unowned plots. Both use the setters directly, so DT learns of them only when such a plot's
  turn comes (`_check` marks it foreign). That is correct behaviour.
- To confirm, read in the end save:
  - FEATURE_VOLCANO_ACTIVE / DORMANT on (74,109), (96,109) and (106,74);
  - the "volcano" messages in the bench log.
- **Ruled out:**
  - Engine global warming: `GLOBAL_WARMING_PROB` 0 (GlobalDefines.xml:793), so `CvGame::doGlobalWarming` (6439)
    changes nothing.
  - The core Python global warming: guarded by DT and needs pollution buildings.
  - Earthworks: no ROCKY stage.
  - `BUILD_TERRAFORM_ROCKY`: needs TECH_WEATHER_CONTROL.

### The two water plots: the engine's distance rule inside DT's own drownings

- (106,65) is SEA where the target is OCEAN. (71,37) is SEA_POLAR where the target is OCEAN_POLAR.
- These come from `hzReshape` calling `setPlotType(.., true, true)`. The engine re-terrains the water around a
  drowned plot, and one plot further out (`correctWaterTerrains`), by the engine's distance rule: distance 2 =
  SEA, with the climate of the terrain or row (S1).
- DT corrects only ring 1, and only in `_applyHeld`. The map script's Holocene water does not always follow the
  engine's rule, so a plot two steps from a drowning keeps the engine's SEA.
- It is not the kept-shelf step: `_keepShelf` gives COAST baselines, and `_applyHeld` writes the rules' target.
- To confirm: both plots should be within 2 plots of a drowned shelf plot, and `getDistanceToLandOrCoast(3)` == 2
  at the end.
- The S1 fix (salt-water families are not foreign, plus a second-ring correction) removes them.

## 5. Checked and found sound

**Cost on quiet turns** (26 cities, 164 x 164)
- `onBeginGameTurn` reads the record and walks the queue (a few entries). Nothing else.
- `canAsk` (a weight -1 trigger, every player, every turn), `warmingCanDo` and `storyCanDo` are dict reads.
- `onTechAcquired` uses the cached columns.
- No whole-map or all-cities walk happens on a quiet turn. The exception is the overlay while it is on: a cached
  diff plus ~10 calls per item.
- `_markersAll` runs only at a state begin, a pulse end and a load.

**Decision 23 budget**
- Spent <= bank <= `TURN_BUDGET`, and progress is guaranteed (14 > `COST_DROWN`).
- Area cuts wait for the last turn. This is test-checked and bench-measured.

**Python 2.4**
- All four files compile in the game's own python24.dll (`py24_dt_dm.txt`, my run, 4 of 4 OK). The author's run
  covers the wrappers and the History patch.
- No conditional expressions, `with`, `any` or `all`. Every division is `//`.
- ASCII only (0 non-ASCII bytes in DT, Data and Rules).
- `sorted`, `list.sort(key=)` and `set` exist in 2.4. `_hash` overflows to long, and indexing with a long is valid.
- The nested `try/try/finally` in v4 1117-1123 is legal 2.4.

**Exceptions**
- Every hook, the wrapper (`wrappers_DT.py`), the registered History tab and the facts catch their own errors and
  log the first one with a traceback to PythonErr.log.
- Nothing can abort another module's handler in the BUG chain.

**Determinism**
- No `random`, no clock in decisions.
- Iterations that feed plot changes are sorted (`held.sort`, `_rejoin` keys, `_keepShelf` / `_netShelf` index
  order, Rules `keys.sort()`).
- The fish placement uses `_hash`.
- The one exception is S2's drift across a reload.

**Question and answer**
- Event popups are saved in single player (CvPlayer::write "numPopups", it reads `getDisplayedButtonPopups`).
- The trigger is marked fired only when answered (`applyEvent` calls `setTriggerFired`, CvPlayer.cpp ~21927).
- So a save during the popup either shows it again or asks again. An unanswered game plays Living (`_answer`).
- Under Still, Act II is dropped from the queue.
- The core global warming is off while unanswered, under Living and under Gentle, and is the core's again under
  Still or if the module fails (decision 28).

**Mid-game activation (the player's save)**
- Only states up to the lead column are marked past, silently, and the current phase's dials become the offset
  (decision 20).
- The question is asked `ASK_AFTER` turns after `t0`. Worked land holds in Act II.
- Tests B and F cover this; I re-read the code paths (HzDeepTime 807-832, 1258).

**Markers**
- They are `bNeverCapture` + `iCost -1`. `cityAcquired` re-marks the new city.
- `CvUnit::isAnimal` is owner-based (CvUnit.cpp:12225), so the player's subdued animals are never killed by
  `_evacuate`.

**Locks and engine paths**
- The natural-wonder lock (`PLATY_`) covers the Atlas wonders (`FEATURE_PLATY_HZ_NW_*`, HzAtlas.py:30).
- The reshape path refuses city plots and never loses units: `hzMoveUnitsOff` uses `jumpToNearestValidPlot`.
- The held path's `wouldRecalculateAreas` is not called between a bRecalculate-False change and the rebuild.

**Install pieces**
- Shelf terrain: `bFound` 0, yields 1/0/1, no improvement valid on it (decisions 21 and 27).
- The wrappers' safe defaults: no story, no question, and the core global warming True.
- The History patch is fenced, and its anchors are each checked unique by the tool.
- `sort(key=)` in the patch is valid in 2.4.

## 6. What `test_dt.py` does not cover (worth adding with the fixes)

- `MapRegen` after activation (M1).
- Units in the held path: an enemy at the nearest plot; no land within 6 rings; air units (M2, S5).
- The engine's water re-terrain around a drowning. The stub does not model it, which is why the test map ends with
  no foreign water while the game had 404 `fx` plots (S1).
- A reload mid-pulse after a feature or terrain change on an untouched plot: the walk position and the "foreign"
  rule (S2).
- A player-planted forest under a margin change (S3).
- An exception inside one pulse item (S4).
- Two human seats answering the question.
- A wrap-Y map.
- Timing of the first turn after a load on a full-size map (N4).

## 7. Second look (2026-12-05, after the owner's review fixes and decision 30)

This was read only. I compared `HzDeepTime.py` (2,884 lines) with `_work\bak_pre_review\HzDeepTime.py`, and read
`notes_DT.md` from line 245 on, decision 30, and the map script with `v4\CHANGES.md` (note 11 and the warm-ring
rule). All four files compile in python24.dll (`py24_dt_dm_2.txt`). I did not re-run `test_dt.py`. Line numbers are
from the new `HzDeepTime.py`.

### 7.1 Closed for the scenarios of sections 1-3

**M1, regenerated map: closed.**
- `onMapRegen` (2844) puts an empty record in place, resets the caches and the overlay, and activates DT on the new
  map. Activation reads map 2's strings and freezes map 2 as the baseline.
- The engine reports `MapRegen` after `setInitialItems`, so the start normaliser's Shelf Plain is caught by
  `_netShelf` before the freeze.

**M2 and S5, unit evacuation: closed for all four scenarios.**
- Every place is planned before any unit moves (1758-1802).
- `canEnterPlot` covers domain, borders, map category and impassable plots, which closes the space scenario.
- `_hostileOn` looks at every unit of a team at war, visible or not, which closes the capture, stacking and ship
  scenarios.
- Air units go only to their owner's city; immobile units have no place.
- A unit with no place now holds the plot instead of being deleted. New issue: section 7.3, N-A.

**S1, engine water re-terrain: closed.**
- `_sameAs` (922) does not count salt water against expected water as foreign.
- `_fixWaters` (1889) corrects two rings around every plot-type change at the pulse end. The engine's
  re-terrain reaches exactly two rings (CvPlot.h:267).

**S2, walk drift after a reload: closed.**
- The frozen baseline `rec["bl"]` (520-641) means `_grid` never reads the live map, so the walk and the targets can
  no longer drift after a reload.
- The walk is also stored with its from-values (1292-1308), and `_check` uses them through `_fromOf`.
- The Earth zone now comes from the frozen grid, which closes note 9 as well.

**S3, a player's feature: closed** (1615-1648).
- A feature is DT's to change only when it is the one DT expected.
- DT never places a feature over an existing one.
- The "someone else's" status survives an overtake and the next state.

**S4, one failing item: closed** (1455-1462, 1866-1872). The position is written before each item, each item runs
under its own try, and the held path does the same. One caveat with change 7: section 7.3, N-B.

**S6, overlay message every turn: closed** (2351, 2779).

**Note 3, polar rows: closed.** `_polarRows` (1956) restores the rows at each pulse end. The 66.5-degree bound is
right: `abs(2y-cy2)*900 >= 665*R2`.

**Note 5, header version: closed.** A mismatched header is now logged with `_note` (700-701).

**Note 7, hot seat: closed.** The second answer gets its own message (2438-2449).

**Note 8, non-Sol maps: closed.**
- `_mapAllowed` is False for Act II on a wrap-Y map.
- `_clearRiverEdges` wraps X and Y.
- DM sets `coldOK` 0 on a wrap-Y map.

**Note 10, small items: closed.**
- `_activate` has no `bNew` argument.
- A refused reshape is a skip, not an applied change.
- A Shelf Plain item costs at least `COST_TERRAIN`.
- The session caches are pruned.

**Note 11, map script: closed.**
- `iceAgePass` is all or nothing, with `iceAgeUndo`; the fault test covers 9 failure points.
- The warm-ring capital rule (`C2C_Sol.py` 1217-1230) can never empty the candidate list: its last step takes the
  plots with the most warm land. The Holocene path is gated on `g_dtShelf` and unchanged.

### 7.2 Note 2 is closed, but the fix brings a new problem

**SHOULD FIX: the story lane goes quiet as stories fire.**

**Where:** `storyCanDo` (2532-2564) picks `elig[(turn // 8) % n]` from the stories `_storyOk` accepts.

**What is wrong:**
- `_storyOk` knows only DT's own conditions.
- Every FD / YA story is non-recurring (no `bRecurring`; checked in both trigger files).
- An "after" story stays eligible for the rest of the game, even after it has fired. The engine never asks a fired
  trigger again (`isTriggerFired`), so a lane turn that lands on a fired story fires nothing.
- As the game goes on, the share of lane turns that can fire falls to unfired / eligible. Example: 3 unfired
  stories among 30 eligible means 9 of 10 lane turns are empty.
- Under the old memo, a fired trigger was never asked, so it never took the lane.
- The test (two stories alternating) cannot show this.

**Smallest fix:** filter the eligible list with `GC.getPlayer(iPlayer).isTriggerFired(k)`, which is exported
(CvPythonPlayerLoader.cpp:458). A story whose XML conditions fail (`iMinPopulation`) still wastes its turn, but
that loss is bounded.

### 7.3 New findings

**N-A. SHOULD FIX: one unit can keep a land bridge forever.** This answers point (4).

*The exploit:*
- `_placeFor` searches only 6 rings, and `canEnterPlot` refuses foreign land without open borders.
- A player's (or an AI's) scout on the plot whose drowning severs a bridge between two rivals' territories has no
  place. That plot is always held-path: `wouldRecalculateAreas` sends it to the held path.
- Every pulse holds the plot again.
- The hold is released only at the next state's begin (`_rejoin`), not when the unit leaves.
- If the plot is still held when T5's pulse ends, change 7 keeps it as Plains for good. One cheap unit then makes
  a permanent land bridge between continents.

*What I would do:*
1. Before holding, widen `_placeFor` to the whole map in growing rings, as the engine's
   `jumpToNearestValidPlot` does. The cost is paid only when 6 rings fail. Any player with a city then always has
   a place (its own city plot), and barbarians have any empty plot.
2. A hold made only for a unit never counts for change 7 (N-B).

**N-B. SHOULD FIX, before the bench's next thaw: change 7 keeps every dry plot, whatever the reason.**

*Where:* `_keepShelf` (2014-2025) keeps every dry stored shelf plot that is not in `fx`.

*Can it keep land that should have drowned, in bulk?*
- Not in normal play. T5 is sea 0, every complete walk drowns the whole shelf (ice-covered shelf included), and an
  overtaken T5 walk is re-diffed from the same map dials.
- It can after a failure. Since S4, a fault that raises for a whole class of items (for example every drowning
  under ice) is logged ONCE and the walk goes on. Every plot of that class stays dry and is kept in bulk as Plains
  for ever, with no further sign.
- The same goes for the unit holds of N-A.
- It also covers a city razed during T5: its doorstep and road are released only at the next state's begin, which
  never comes in Act I.

*Smallest fix:*
- In `_keepShelf`, keep a non-Shelf-terrain stored shelf plot only if it is held now for a decision 21 / 30
  reason: `_besideCity(i)`, a city plot, or in `rec["road"]` after a final `_roadsAll`.
- Give every other dry stored shelf plot a drowning item in the kept pulse.
- `_note` the count of plots "kept without a reason" (it should be 0).

**N-C. NOTE: a road search that runs out is silent.**
- `ROAD_SEARCH_MAX` 6000 stops with only a `_say` line on stdout (2193-2194). The city then gets no road, against
  decision 30's promise.
- Fix: `_note` it and tell the owner (a human seat), or bound the search by distance in place of visits.

**N-D. NOTE: the road search can pay for a full state computation on a founding turn.**
- `_finishPulse` (1936-1942) prunes `_states` to the map and cur dials. The T5 dials that every land-road search
  needs (`_roadCity` on cityBuilt and cityAcquired, 2227-2245) are therefore recomputed, as a full `R.world`, on
  the next founding turn after a prune.
- Fix: keep `_dialsOf(rec, "T5")` in the keep-set while `_roadTime(rec)`.

**N-E. NOTE: a captured city's new human owner is not told about its road.** `roadMsg` is keyed by plot.

### 7.4 Decision 30 against its wording (point 3)

These hold:
- **Founded mid-pulse:** `_roadCity` runs at cityBuilt, and `_heldDry` is tested when each item's turn comes, the
  stored cut and deferred lists included. A road that is already severed is not searched for, which matches the
  wording ("if the city's live land area is larger").
- **Captured or gifted:** cityAcquired runs the same search, keyed by plot, any owner.
- **Razed:** released at the next state's begin (`_roadsAll` rebuilds from living cities, then `_rejoin`).
  The exception is a city razed during T5 (N-B).
- **Crossing another player's land:** holding a plot gives no right of passage, and ownership plays no part in it.
  Correct.
- **A plot a third party changed:** a dry `fx` plot is final land, because DT never touches it. A plot a third party
  turned to water is not, so the road goes round it at the next begin.
- **Under ice:** a road plot is live dry land whatever its terrain. Change 7 keeps it, and the kept pulse plays it to
  Plains.
- **Feature or natural wonder:** the rules lock natural wonders (never shelf, never drowned). A feature on a road
  plot is not touched by holding it.
- **Capital walked off its start plot:** any city plot is searched, so a moved capital is covered.
- **Plots already held counted as land:** this is implemented for city, doorstep and `fx` plots. Other cities' road
  plots are not counted. The old-road-first order limits the effect to a possible second, parallel causeway.

### 7.5 Regressions (point 2)

**Quiet turns:** no change. `onBeginGameTurn`, `canAsk`, `warmingCanDo` and the overlay path are as before.
Road searches run only on cityBuilt, cityAcquired and state begins, during Act I. The frozen baseline is decoded
once per session, which is cheaper than the old whole-map `_grid` read. N-D is the one founding-turn spike.

**Pulse ends:**
- `_fixWaters` looks at about 25 plots per plot-type change of the pulse: about 25 k plot looks at a 1,000-plot
  state.
- Its redraws should be few: drownings (phase 4) come before the walk's coast items (phase 5), so the walk already
  corrects most of the engine's re-terrain. The held turn should still be re-timed by the bench (decision 23:
  +5-10 s before).

**Save size, to be measured by the bench:**
- `rec["bl"]` is one string, about 22 k characters on the 124 x 124 case, more on the player's map.
- A running pulse now carries `P["walk"]` and `P["cut"]` as 10-int tuples: about 75 bytes each in protocol 0, so
  about 130 KB at a 1,700-item state. That is in every save for most of Act I.
- `P["wet"]` holds one int per plot-type change.
- BugData uses cPickle, so the time is small; the size is not.
- If it matters: with the frozen baseline the diff is reproducible, so only the from-values need storing, packed into
  a string like `bl`.

### 7.6 Verdict of the second look

- All of M1, M2, S1-S6 and notes 2, 3, 5, 7, 8, 10 and 11 are closed for my scenarios.
- Three new items should be fixed before install, all small:
  - 7.2: filter fired stories out of the story lane.
  - N-A: search the whole map before a unit holds a plot.
  - N-B: change 7 keeps only plots held for a decision 21 / 30 reason, and counts the rest.
- N-C, N-D and N-E are notes. The bench should measure the save size during a pulse and re-time the held turn.

## 8. Decision 34 (2026-12-05, read only: decision 34 a, b, d)

Read:
- the change itself: `staging\DT\Python\Contrib\HzDeepTime.py` against `_work\bak_pre_review\HzDeepTime_r31.py`
  (197 diff lines);
- `_apply`, `_reshapePlot`, `_applyHeld`, `_evacuate`, `_placeFor`, `_ownCityFor` and `_pulseStep` as they are now;
- `storyCanDo`, `_storyReqs` and `_storyReady`;
- `_work\gen_dt.py` `story_reqs` and the `STORY_REQ` it wrote;
- the engine (c2cbuild15): `CvPlot::hzReshape` 1710ff, `hzMoveUnitsOff` 1619ff, `CvUnit::canEnterPlot` 5745ff,
  `CvUnit::setXY`, `CvPlayer::initTriggeredData` 21093ff, `CvPlayer::isEventTriggerPossible` 23225ff,
  `pickTriggerCity` 23155ff, `CvCity::isEventTriggerPossible` 18403ff and `getTriggerValue` 18575ff.

**Verdict: no must-fix open for decision 34.**

### 8.1 (a) Units on every path

- **Every plot-type change now runs DT's ladder first.** DT changes a plot's type in only two places, both in
  `_reshapePlot`, both reached only from `_apply`:
  - `setPlotType` on the held path (1693);
  - `reshape(pt, ter)` on the main path (1698).

  `_apply` has two callers: the main walk (`_pulseStep` 1467) and the held batch (`_applyHeld` 1966, which takes the
  area-cut list and the deferred items). The end of Act I, epochs L1-L8 and every other state change are pulses, so they
  arrive through the same walk.

  The load-time safety net `_netShelf` (836-866), the water fix (`_fixWaters` 2016) and the Plains redraw (1611, 1651)
  change terrain only, never the plot type.

  The refresh after the area rebuild is `reshape(-1, -1)` (1980). There the engine sees no type change; it still runs
  `hzMoveUnitsOff`, but by then no unit is on such a plot in a domain it may not be in. The ladder runs before both
  calls whenever the plot has units (1630-1638), so the engine's jump has nothing left to move.
- **Where the ladder puts a unit is legal.**
  - Step (1) asks the engine's `CvUnit::canEnterPlot`, with `IgnoreLoad` and no attack or declare-war flag. That checks
    the map category, the area and territory (borders without open borders), impassable features or terrain, enemy
    defenders, air bases, and the tile limit (`IgnoreTileLimit` is not passed).
  - `_hostileOn` adds any unit at war, visible or not, and a city of another owner is skipped.
  - Steps (2) and (3) are decision 31's deliberate fall-backs: the own city, then the domain only for a player with
    neither.
  - The destination is chosen once per group and checked for the first unit only. Several groups from one plot may also
    be sent to the same plot. Only the tile-limit game option could be exceeded that way (note D34-3).
- **Cargo and transports.** Cargo is skipped (1790) and moves with its transport. CvUnit::setXY carries the cargo, and
  the bench confirmed it in A2 Q3. A transport removed as an NPC unit takes its cargo with it. That is NPC only, as
  decision 31 says.
- **The acting unit.** The pulse runs in `onBeginGameTurn` (3020-3043), before any player's turn, so no AI unit is
  mid-move or in combat. A human's selected unit is only moved, with `bShow` False.
- **The same pulse can move a unit twice.** `_placeFor` sees the map as it is now; it does not see the rest of the
  pulse. A unit put on a plot that a later item of the same turn drowns, or that the held batch changes at the pulse
  end, is moved again from there. It is never moved back, because the first plot is now of the other domain.
  Consequence: the "over 6 plots" message is measured per move. Two moves of 4 plots each leave a unit 8 plots away
  without a message, and one far move followed by a near one can tell the player twice. See S-D34-1.

### 8.2 (b) The story check against the engine

- **The engine's order** for these triggers (all 54 are `bPickCity` 1, iWeight -1). `CvPlayer::isEventTriggerPossible`
  checks:
  - single player;
  - `isEventActive`;
  - the obsolete techs (23239-23247);
  - fired and not recurring;
  - prerequisite techs, events, civic, treasury, properties, landmass, difficulty (all unused by these 54).

  `initTriggeredData` then runs `pickTriggerCity` (21138-21146), which keeps the cities passing
  `CvCity::isEventTriggerPossible`; for these triggers that is the city's own population against min / max (18496-18512).
  No city means NULL, and PythonCanDo (21519) is never asked. The **player-total** population test (21248-21262) is in
  the `else` branch of `isPickCity`, so it does **not** apply to these triggers.
- **DT's `_storyReady`.**
  - `isEventActive`, the obsolete techs and "fired" (`isTriggerFired`) match the engine.
  - Min population matches: DT asks total >= min AND some city >= min. A city >= min implies total >= min, so the
    result is the engine's.
  - Max population: DT also refuses when the TOTAL exceeds max, which the engine does not do for city-picking triggers.
    Today every one of the 54 has max 0, so it never bites. See note D34-1.
  - The population bounds come from the engine's own `getMinPopulation` / `getMaxPopulation`. The obsolete techs come
    from `STORY_REQ`, which matches the XML: all FD stories use `TECH_CLASSICAL_LIFESTYLE`, and the YA ones use the
    era's LIFESTYLE tech.
  - Result: for population and obsolete techs it never refuses a story the engine would fire, and never passes one the
    engine would refuse.
- **The guard behind `STORY_REQ` is half dead.** In `gen_dt.py` line 264 the single-value regex ends in `</` + byte
  0x01 + `>`: the `\1` became a control character, which is the Bash heredoc trap. So the warning "<tag> is a
  requirement the story pacer does not check" never fires for value tags. Only the list-tag warning works.

  I re-scanned the 54 triggers with a correct pattern. Their only value tags besides the checked and free ones are
  `Era` NONE, `bShowPlot` 0 and `iPercentGamesActive` 100, and `isEventActive` covers the last one. So today's
  `STORY_REQ` is right and nothing is missed, but a future requirement tag would pass silently. See S-D34-2.
- **Cache.**
  - `_storyMemo` (player -> (turn, pick)), `_storyTurn` (turn -> lane list), `_reqTable` and `_storyTable` are all
    cleared in `resetCaches`. `onLoad`, `onGameStart` and `onMapRegen` call it (3098-3118). A memo from before a load
    can therefore not answer after it, even at the same turn number.
  - The memo is keyed by player index and turn. A seat changing hands does not matter: the pick does not depend on who
    plays the seat.
  - Obsolete techs and populations are read live on the player's first call of each turn. One pick per player per turn
    is the design.
  - An exception inside the requirement test lets the story through (logged once). The old behaviour on failure was
    the same.

### 8.3 (d) Idle turns

- **What is new on an idle turn.**
  - In `storyCanDo`: the lane test once per turn, then per player one pass over the city sizes plus the requirement
    test of the lane-ok, not-fired stories. Every later call of the turn is one dict lookup, returned before `_stories()`
    and `_viewOf()`.
  - In the pulse: one `getNumUnits()` per plot-type change, and only while a pulse runs.
  - Nothing new runs at `BeginGameTurn` without a pulse.
  - The notes measured 1.5 ms per turn for 648 calls in python24. That is consistent with the code: there is no loop
    over plots or units on an idle turn.
- **Not measurable offline, the larger part.** The engine still calls PythonCanDo through the Python boundary about
  54 x players times per turn: roughly 970 calls in the player's 18-seat game. Before that it runs `pickTriggerCity`
  over every city for each trigger. The bench should time this; the notes already say so. If the bench still sees
  +0.3 s, the cut is an earlier obsolete tech or a narrower population bound in FD / YA's XML, as the notes propose.

### 8.4 Must fix

None.

### 8.5 Should fix

- **S-D34-1. "Moved further than 6 plots" should count from where the unit stood when the turn's pulse began**
  (`_evacuate` 1829-1832).
  - Scenario: a rising sea in one pulse turn drowns a unit's plot and, later in the same walk or in the held batch,
    the plot it was moved to. The unit ends 8 plots away after two moves of 4, and the player is not told.
  - Smallest fix: in `P`, keep a turn-local dict unit (owner, id) -> first origin (x, y) for this pulse turn, cleared
    at the start of `_pulseStep`. Measure the distance of the final place from that origin, and tell once per group
    per turn after the walk and the held batch.
  - Optionally let `_placeFor` skip plots of the remaining walk whose item drowns or raises them. The set can be built
    once per pulse turn from `walk[k:]` and the cut list. This saves the second move, but costs a set build per pulse
    turn.
- **S-D34-2. Repair the dead regex in `gen_dt.py` line 264.** Replace the byte 0x01 with the backreference
  (`</\1>` in a raw string), then re-run `gen_dt.py` and confirm "WARNINGS" lists no requirement tag. Write the line
  with an editor, not through a Bash heredoc.

### 8.6 Notes

- **D34-1.** The max-population test should follow the engine. For a city-picking story, test max per city only (the
  city loop already does); drop the `total > hi` line or apply it only when `pick` is 0. This changes nothing today
  (all max 0).
- **D34-2.** The main-path ladder now also moves units the engine would have left in place: an all-terrain unit on a
  drowning plot, or an immobile unit (sent to its owner's city by step 2). That is harmless and within decision 31.

  If `reshape` refused after the evacuation, the units would have moved for a plot that did not change. That cannot
  happen today: the city case is filtered by `_check`, the area case returns 2 before the ladder, and DT's own items
  keep terrain and domain consistent.
- **D34-3.** The destination is checked with `canEnterPlot` for the first unit of a group, and several groups from one
  plot may share a destination. With C2C's tile-limit option on, a plot could end over its limit. The option is off in
  the player's game, as far as I know; say so in the guide or test each unit.
- **D34-4.** `setXY` pops a goody hut on the destination for a non-NPC unit (CvUnit.cpp `setXY`, `doGoody`). An
  evacuated unit can therefore collect a hut. The engine's own jump does the same. It is noted only so the bench does
  not read it as a bug.
- **D34-5.** The nearest legal plot is measured in plots (Chebyshev rings). A land unit can be put across a narrow
  strait on another landmass when its own land is a ring further away. That is the same as the engine's
  `jumpToNearestValidPlot`, so it is no change.
