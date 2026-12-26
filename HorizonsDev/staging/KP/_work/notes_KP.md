# Batch KP - notes (round 12 "Worldwright", Act I: `HzWorldwright.py`)

Author `r12-kp`, 2026-12-01. Nothing under `Assets` was changed; the game was not started; no message was sent.
`T14` = `C:\Users\jeffr\HorizonsStore\engine\c2cbuild14\Sources` (the source of the installed rebuilt14, read only);
`E15` = `HZ\content\r12\engine\apply_patches15earth.py` (rebuilt15's earth items, not yet in any build).

## 1. Files

| file | what |
|---|---|
| `Python\Contrib\HzWorldwright.py` | the module (pack file), Python 2.4 / 3 |
| `Python\Contrib\HzWorldwrightData.py` | GENERATED tables: 11 works, 17 markers, 40 feeds, 3 bodies, 9 stages + KS's globals, 30 KE stories, 60 round-11 story events |
| `XML\GameText\Modules\Horizons\Horizons_KP_CIV4GameText.xml` | GENERATED: the 9 stage messages (`TXT_KEY_HZ_KP_STAGE_M1` ... `V3`) |
| `Python\wrappers_KP.py` | payload for `CvRandomEventInterface.py`: `hzWorldwrightStoryTurn` (fence `# horizons-worldwright`) |
| `Python\patch_init_KP.md` | payload for `Config\init.xml`: `<events module="HzWorldwright"/>` |
| `_work\gen_kp.py` | THE generator (`--check`): reads the plan and KA's / KB's / KS's / KE's tables, checks Types and text keys |
| `_work\test_worldwright.py` | offline test, fake engine; `out_py3.txt`, `out_py24.txt` (68 / 68 PASS in both) |
| `_work\py24_compile.py` | compiles the 5 Python files in python24.dll (`py24_compile.txt`: 0 of 5 fail) |
| `_work\run_py24.ps1` | copy of BA's runner of python24.dll |
| `_work\worldwright_probe.py` | bench scenario for `r12-bench` (INSTALL_KP.md 6) |
| `_work\INSTALL_KP.md` | what the tools agent wires |

## 2. Engine facts this rests on (read in the source)

### 2.1 Which event fires when a build completes
- `CvUnit::build` (T14 CvUnit.cpp 11180-11256) posts `CvEventReporter::unitBuildImprovement(this, eBuild, bFinished)`
  after EVERY build step of every unit (11253), finished or not. `CvDllPythonEvents::reportUnitBuildImprovement`
  (CvDllPythonEvents.cpp 725-734) posts it to Python unconditionally (`postEvent` 84 ff. has no filter). In Python
  CvEventManager's map has it commented out (CvEventManager.py 97); BUG's `addEventHandler` adds the event
  (BugEventManager.py 195-207) and `_handleDefaultEvent` dispatches it (299-305). Args: `(pUnit, iBuild, bFinished)`.
- `improvementBuilt` fires only from `CvPlot::changeImprovementInLayer` when an improvement is set (CvPlot.cpp 7684):
  never for the channel / reservoir / polder / land fill / cut and fill builds (E15 E4 / E5 suppress the placeholder).
- rebuilt15: E5 digs the edge inside `changeBuildProgress` (E15 908-916) and E4 applies a finished plot-type change
  right before the event (`CvPlot::hzApplyPendingReshape`, E15 647-651). So Python sees the NEW plot - and for a
  reservoir / polder / land fill a unit that `hzMoveUnitsOff` has already moved OFF the plot (E1).
- **Second pass (review_KP K1, DECISIONS_R12 18.7):** rebuilt15 rc1 posts `mapWorkCompleted` [iBuild, iPlayer, iX,
  iY] once per finished channel / plot-type build, after the map changed and right before `unitBuildImprovement`
  (ENGINE_BUILD_R15 4). KP counts the work from it (the exact plot) and ignores the `unitBuildImprovement` that follows;
  once the event has been seen in a session, a finished map-work build WITHOUT it is not counted (the map did not
  change). Fallback on an engine that never posts it: the unit's plot, and for flood / reclaim (unit moved off, E1) the
  plot seen in progress within 2 plots, else the one new plot next to the unit ("inferred", logged). The request for
  `CyMap.getLastReshapePlot()` is withdrawn. Tests A8 / A8b (event), A6 / A7 / A7b (fallback).

### 2.2 Other facts
- `CyPlot.getWorkingCity` returns None without a city (CyPlot.cpp 617-621): the engine's own radius, so a radius
  change moves a work's city at the next recount.
- `CvPlot::isRiverNetwork` (CvPlot.cpp 5560-5578): a team with river trade uses rivers in UNOWNED land too - the
  repair regroups every river plot, not only owned ones.
- `CvPlayer::setAutomatedCanBuild` (CvPlayer.cpp 26711): a per-build array; a new build reads as `true`
  (`WRAPPER_READ_CLASS_ARRAY_ALLOW_MISSING` 18703, init 1317-1325) - so the new works are ON for automation until KP
  switches them off.
- Non-quest events expire 2 turns after they happened (`CvPlayer::checkExpireEvent`, 22875-22893);
  `CyPlayer.getEventOccured` returns None for an expired one (20794-20806) - enough for the pacer's 2-turn look back.
- `CvEventTriggerInfo` has `getEvent(i)` but no count binding (CyInfoInterface4.cpp 40-56): the round-11 story events
  are read from the live XML by gen_kp.py instead (60 triggers, 60 events).
- No Python binding exists for `CvImprovementInfo` fresh-water / river-side validity and `CyCity.getNumCityPlots`;
  `GC.getNUM_CITY_PLOTS()` + `CyCity.getCityIndexPlot(i)` + `getWorkingCity` give a city's work radius.

## 3. What the module does (details beyond the header of HzWorldwright.py)

**Hooks:** BUG events only (no CvEventManager edit): BeginGameTurn (periodic recount, canal audit, Sol; recount when
dirty), BeginPlayerTurn of a HUMAN seat (recount when dirty: the player's markers follow a work within the same game turn;
AI works are counted at the next game turn - at most two recounts per game turn, review note 5), mapWorkCompleted, BeginActivePlayerTurn (the first look after a
load: repair, automation default), unitBuildImprovement / improvementBuilt (works), city events and buildingBuilt
(dirty), projectBuilt / buildingBuilt of a Sol trigger (look at the stages), OnLoad / GameStart (session reset).

**Counters:** one record `("Horizons", "worldwright")["w"]` = `{CH|RS|RC|LV|CN: [key x 1000 + builder]}`; key = plot x 4 +
side for channels, else the plot. About 10 bytes a work. Recount = per work 3-7 calls (still there? which city?), per
built feed building one count per player, 17 markers x every city `hasBuilding`. A work belongs to the city whose
radius holds it, else to the builder's nearest city (then the plot owner's). Empire counter = the sum over the
player's present cities + empire-only feeds (the Legacy Canals). Canal tiles: the record is checked against
`CyPlayer.getImprovementCount` each recount; a mismatch starts a map audit once per session (6,000 plots per turn).

**Markers:** cumulative (CH6 implies CH3 - KB's count rule); none in NPC cities; KB's 17 Types.

**Repair:** at the first turn hook after a load, once per game; "rep" recorded first; new game = -1; waits without the
rebuilt15 calls.

**Automation:** all 11 builds of the table (8 works + the 3 Sol hand builds) OFF for every human seat (incl. under
autoplay), once per player and build ("p:BUILD" in the record).

**Sol:** KS's rules (section 5 of the header). Body plots by a chunked scan stored in the save (Giant: 6 turns at
5,000 plots); N counted on the stage's first acting turn after the scan.

**Pacer:** slot 8 x rank + 3 (mod 48); one KE story per player per turn; none when a round-11 story event happened for
the player in the last 2 turns.

## 4. Cost (offline test: 200 x 200 = 40,000 plots, 35 cities of 6 players + 2 NPC, Giant Sol bodies 97 / 89 / 69)

Engine calls counted per call in the fake (round 8 measured 1-2.5 microseconds per call in the game):

| what | engine calls | when |
|---|---|---|
| an ordinary game turn (BeginGameTurn + every BeginPlayerTurn) | **0** | every turn while no work happened, no city changed, not a recount turn, Sol off or resting |
| a build step / a finished ordinary build | 0 / 0 | every unit build step |
| a recount, 210 works, 12 feeds built, 17 markers x 35 cities | **2,576-2,724** (~3-7 ms) | every 10 turns and after a work / city / feed event |
| Sol, a turn while stages act | mean **1,082**, max 5,021 (~1-3 ms, max ~5-13 ms) | while stages change plots |
| Sol, all bodies finished | 0 (a recheck turn every 50: ~4,900 incl. the recount) | rest of the game |
| Sol, one-time body scan | ~10,000 per turn for 8 turns (Giant: 6) | once per game |
| the repair | ~4 per land plot (+ engine work) - fake 0.7 s Python 3 / 1.1 s python24 for 38,000 land plots | once per game |

Fake times (ms) are inflated by the call counter in the fake; the call counts are the number to read.

## 5. Deviations (and my choices where the papers were open)

1. **Story slot**: residue **3** mod 8 (rounds 7 / 11 / 8 own 0 / 2 / 4) plus the sharing rule "not when a round-11 story
   happened for the player in the last 2 turns" - the brief asked to share round 11's pacing so the two rounds do not
   double the rate. Round 11's pacer is stateless and does not see KE; KE yields to it. Effect: at most one round-11 or
   KE story per player per 8 turns, KE taking round 11's empty slots (rarely a round-11 story 7 turns after a KE one).
2. **Sol message** at the stage's FIRST CHANGED PLOT, not at activation (KS MESSAGE: "optional, KP decides"): never a
   "thaw on Mars" message on a map without Mars, nor before the body scan; to human seats only.
3. **Sol cost rules** (KP's, stored so a reload is alike): chunked body scan stored in the save instead of a per-session
   map pass (KS BODY_PLOTS); a stage without ground rests until its predecessor changes a plot, a finished build or a
   city change on a body wakes it, or a turn divisible by 50; housekeeping (KS HOUSEKEEP "each turn") runs on the turns
   the body is read - a hand Terraform build wakes the body, so the feature goes the next turn (test C20). A WorldBuilder
   edit is seen at the next recheck at the latest. The state lives in KP's one record ("Horizons", "worldwright")["sol"], not under KS's
   suggested keys "KS_TERRAFORM" / "KS_TERRAFORM_N" (one value per module, the pack's rule).
4. **N** (KS N_COUNT "on the turn the stage first becomes active") is counted on its first acting turn after the scan
   (at most 6 Snail turns later on Giant).
5. **SKIP_IMPROVEMENT**: TerrainMakesValid or HillsMakesValid only; fresh-water / river-side validity has no Python
   getter -> such a plot keeps its terrain (safe side). Feature-made validity is not used (the switch removes the
   feature).
6. **Capture**: works inside the captured city's radius go to the new owner; works outside every radius stay with the
   builder's nearest city. Empire counters follow present cities (a lost city takes its works along).
7. **Automation default** also for the 3 Sol hand builds (my reading of "the new works").
8. KB's feeds column: a feed listed only in empire rows (the Legacy Canals) counts for the empire only - identical to
   plan/feeds.tsv (gen_kp.py compares: "the same").
9. No replay message for the Sol stages (only the interface message).

## 6. What other batches must keep / provide

- **KA**: `works_for_KP.tsv` read as is (columns build, carrier_tag, plot_type, terrain, marker_counter,
  placeholder_improvement); a new build needs a row there. All 8 builds present in KA's staged XML.
- **KB**: the 17 `BUILDING_HZ_MARK_*` with iCost -1 (granted / withdrawn by `changeHasBuilding`; KP corrects a marker
  carried into a captured city, so `bNeverCapture` is not required).
- **KS**: `process_for_KP.tsv` is parsed (kind / body / stage / key / value); TRIGGER cells must stay "project|WW|stage
  <Type> built|active" joined by AND / OR; accelerator labels "WW built" / "any building" / "project built" /
  "tech known". `TECH_HZ_SUPER_GREENHOUSE_GASES` is the one Type gen_kp.py finds only in the plan (KT's staging).
- **KE**: 30 rows of `stories_KE.tsv` = the 30 staged triggers with `PythonCanDo hzWorldwrightStoryTurn` (checked).
- **r12-eng**: the `mapWorkCompleted` event as ENGINE_BUILD_R15 4 describes it (in rc1); decision 18.6
  (`isHumanPlayer(true)` in the earthai hook) is the engineer's.
- **JK**: `HzHistory.note(iPlayer, buildType, x, y)` is called for every finished work (guarded import).

## 7. UNVERIFIED (what only the game can show - `worldwright_probe.py`)

- That BUG dispatches `unitBuildImprovement` in the game exactly as read (probe S1-S5 call the handler directly; probe
  R does a real build).
- That the rebuilt15 calls behave as E15 describes (`reshape` moves the units, `digRiverChannel` refreshes) - probe S1-S6.
- The real cost of the repair on the Giant map (probe S0c logs it) and of the Sol turn (probe SOL, 20+ turns).
- `CyTeam.changeProjectCount` raising `CyGame.getProjectCreatedCount` (used by the probe only; it logs the count).
- Under AI autoplay, whether the AI keeps the probe's MISSION_BUILD orders (probe R says so if not).

## 8. Second pass (2026-12-01, after `content
12
eview
eview_KP.md` and DECISIONS_R12 18)

- **K1 (FIX) done**: works from `mapWorkCompleted` (2.1); `_findReshaped` stays only as the fallback of an engine
  without the event; `getLastReshapePlot` removed from the module and the papers.
- **18.4 done**: Lunar stage 3 never switches a Rille or Mare plot, anywhere. KS's table edited (authorised): L3
  FROM_TERRAINS without the two terrains, row SKIP_RILLE_MARE rewritten, a `change` row V3_2026-12-01_KP at the top
  (backup of the table before the edit: session scratchpad). The module also skips the kept terrains when L3 carries
  the flag; the old "last plot of a city radius" code (`_radiusTerrains`) is gone (review note 7 moot). Test C8 checks
  it: L3 now changes 58 plots of the test Moon (84 before).
- **18.5**: STORY_SHIFT 3 + the sharing rule stay.
- **Data regenerated** from KA / KB / KS / KE as they are now: gen_kp.py exit 0 (11 works, 17 markers, 40 feeds, 3
  bodies, 9 stages, 24 accelerators incl. M1 +25 Darkening the Polar Caps, budget 40 / 15, cap 250, keep 3000).
- **NOTEs applied**: 4 (session logs capped at LOG_MAX 500, test E3; notes logged once no longer carry coordinates, so
  `_errors` stays bounded); 5 (BeginPlayerTurn recounts only for a human seat - an AI's works are counted at the next
  BeginGameTurn; test A19c). **Left**: 1-3 and 8 (confirmations, nothing to change); 6 (the repair's real cost - only
  the bench can price `updatePlotGroup`; probe S0c times it; if above ~20 s the engineer should offer one "rebuild all
  plot groups" call); 7 (moot after 18.4). D2 is the engineer's (decision 18.6).
- Tests: 72 / 72 under Python 3.11.7 and python24.dll; py24_compile 0 of 5 fail. The probe posts `mapWorkCompleted` for
  its Python-made works (the engine does not for `reshape` / `digRiverChannel` called from Python) and checks that the
  real build R is counted "event".

## 9. Third pass (2026-12-01, DECISIONS_R12 21)

- **Canal looks.** `HzWorldwrightData.CANALS` = (base, base_NS, base_EW) for the Barge and the Ship canal, by the suffix
  convention (KA's `works_for_KP.tsv` does not list the variants yet; gen_kp.py checks them against the convention as
  soon as it does). The variants count as canal tiles of their base (counters, audit, `getImprovementCount`). Rule as
  decided: N and S canal-or-water and neither E nor W -> `_NS`; the mirror -> `_EW`; else the cross; a Ship tile only
  among Ship Types. Triggers: `improvementBuilt` of a canal (built, upgraded, WorldBuilder), `improvementBuilt` of
  another improvement on a recorded canal plot (replaced), `improvementDestroyed` of a canal (removed, pillaged), a
  finished flood / reclaim (its water changed - my addition, the same rule), the canal audit, and once per session
  every recorded canal (an event lost before a save). The plot and its four neighbours are QUEUED and settled at the
  next safe point - the end of the causing build (`unitBuildImprovement`), the next player's turn start or the game
  turn's start - because the engine fires those events from inside `CvPlot::changeImprovementInLayer`
  (CvPlot.cpp 8393-8398, c2cbuild15) and a swap is itself such a change. An empty queue is one test: nothing per turn.
- **The swap**: `CyPlot.changeImprovementInLayer(0, e)` (CyPlot.cpp 508-521, the round-10 binding) changes the primary
  only; `setImprovementType` is NOT used because it applies rule G1 (`removeConflictingComplementaries`, CvPlot.cpp
  8150-8153) - a watchtower stays (test F5). The change restarts the upgrade timer (`startLayerUpgradeTimer` sets the
  progress to 0, CvPlot.cpp 8572-8580); there is no Python getter for the progress, so KP reads
  `getUpgradeTimeLeft(old, NO_PLAYER)` (6696-6717) before and gives `upgrade time - turns left` back with
  `changeImprovementUpgradeProgress` (x 100 inside, CyPlot.cpp 269-272): kept to the whole turn (at most < 1 turn lost).
  The swap's own events are ignored (`_swapping`): no new work, no History entry, no marker change, no loop (F8-F10).
- **Feature varieties**: every stage feature is placed with `setFeatureType(iFeature, plot index mod 3)`;
  **Changed 2026-12-24:** the plain look comes from `LOOK_TILE` (an uneven mixture, no rows), and a cover with a road gets the variety that carries it (Venus; since 2026-12-25 Mars and the Moon too; `_plainLook`, `_coverLook`, checks C6b and G0-G16, 110 in all);
  `CvPlot::setFeatureType` clamps the variety to the art define's count (CvPlot.cpp 7787-7798), so it is safe before
  the three varieties exist. `models_KS.md` names no other call. Housekeeping removes features with variety 0 (none).
- **Tests**: F1 straight run from the sea, F2 run with a junction, F3 bend, F4 a tile pillaged mid-run, F5 progress (7
  of 10 turns) and a watchtower kept, F6 Barge -> Ship upgrades inside a run, F7 a Ship tile added at a Barge end, F8-F10
  no new work / no counter change / no loop, F11 a polder beside a canal, F12 the settle-once after a load; C6b every
  stage feature has variety = index mod 3 (99 plots, varieties 0-2). 85 / 85 under Python 3.11.7 and python24.dll;
  py24_compile 0 of 5. Cost: a canal event 6 engine calls, settling five plots about 30-40 (the 1,077 measured includes
  the human seat's recount the new tile triggers anyway).
- Probe: S6b checks a lone tile stays the cross and that the variants are in the game.
- **r12-ka's second pass (two facts, both handled):** (1) canal tiles are counted per PLOT, whatever the look - the record
  key is the plot, so a variant's improvementBuilt (from a swap, or from `setImprovementType` on an engine without the
  layer call) is never a new tile (test F13); (2) a Barge / Ship Canal cut again on a tile that shows a variant: the
  engine places the base Type, KP records no second tile and writes no History entry (only a NEW tile - the plot whose
  improvementBuilt came right before the build's unitBuildImprovement - is written), and the look rule swaps it back at
  the end of that build (F14; F15: a new tile built by a unit is written once). KA's table now lists the four variants;
  gen_kp.py confirms they match the convention. 88 / 88 under both Pythons; py24_compile 0 of 5.
