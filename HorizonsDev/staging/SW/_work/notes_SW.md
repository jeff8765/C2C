# Batch SW - notes of the Python author (`r16-py`), 2026-12-07

Status: WRITTEN AND TESTED under python24 (91 checks, 0 failed). Nothing installed, the game not started.
REVIEWED 2026-12-08 by `r16-rev-py`: eight fixes (automation switch, Keystone adoption, NO_EVENTS Keystone, strict rival caps, no ring walk when full, cap / destiny only while the round runs, scan chunk); 111 checks, 0 failed - `_work\review_SW.md`.
AFTER THE BENCH 2026-12-08 (`r16-py`, decision 22, FIXLIST X5-X8): 119 checks, 0 failed; SU's test 83, 0 failed
(X9 opened SU: its output is again SU's own `out_py24.txt`).
- X5: `FEATURES_PER_TURN` 16. Seeding 104 berths now takes 7 turns, the 213 looks of 1 -> 5 take 14, the veil 7.
  The test fixture `standard()` lifts the budget while it seeds; S1, L1-L3, RV18 use 16.
- X6: rival news and KEYSTONE_OTHER take `getCivilizationShortDescription(0)` (CvPythonPlayerLoader.cpp 48, CyPlayer.h
  69) with a singular verb; an unmet holder has its own whole sentence (`TXT_KEY_HZ_SW_KEYSTONE_UNKNOWN`). SU's tab
  line "held by %s1" fixed the same way (X9); `owners()` keeps the adjective for the tab's rows (names, not sentences).
- X7: `_checkStage` returns at once while `sd` is 0; the world step of the turn that ends the seeding raises the stage
  on the final count. A field laid meanwhile keeps the engine's FILMS_NEW (`_layField` sets no look at stage 0;
  FIELD_LOOK[0] is None) until the stage comes. `st` is never lowered and lives in the record, so an older save's
  stage stays. `_grantOld` and the no-events grant never looked at the stage.
- X8: the line twice in the bench frames (`bench\out\w6h\shots\k5b_z045.png`) is SF's story text
  TXT_KEY_EVENT_TRIGGER_HZ_SW_KEYSTONE_1, which the module never writes. The engine writes a trigger's text at EVERY
  `applyEvent` (CvPlayer.cpp 21927 `setTriggerFired(.., bAnnounce = true)`; the announce at 21012-21088 is outside
  the already-fired test at 20978), and a weight -1 trigger is re-triggered by `doEvents` (22827-22831) each turn
  until a popup is answered, because it is marked fired only in applyEvent; two queued popups answered = two lines
  (two rewards too, UNVERIFIED). Engine behaviour for every weight -1 story, not fixable in SW. Real and fixed: the
  holder ALSO had the module's own line (KEYSTONE_OWN) besides the story - removed; `_keystone` runs only from the
  pulse, i.e. only in a game with events, where the story always fires.

## Read
AGENT_RULES_R16, DECISIONS_R16 (0-10), PY_BRIEF_R16, PYTHON_SPEC_R16 (all), CONTENT_PLAN_R16 (all), plan tables,
HzVoyages.py (whole), HzWorldwright.py (unitBuildImprovement, _solConfig, _cond/_mult, _solConvert), HzWorldwrightData
STAGES / SOL, HzHistory registry (2423-2466), HzCrescendo swarmEpilogue / destinyReportTeam, HzCrescendoData
EXTRA_DESTINIES, r15 LV staging (gen_lv.py, blocks_LV.md, py_check harness), ENGINE_SWARM E7-E11, memory notes named
by the brief.

## Files (all under `content\r16\staging\SW\`)
- `Python\Contrib\HzSunward.py` (2267 lines), `Python\Contrib\HzSunwardData.py` (163 lines, every constant with one
  comment line, names as in `constants_r16.tsv`)
- `Modules\Horizons\Horizons_SW_CIV4EventTriggerInfos.xml`, `Horizons_SW_CIV4EventInfos.xml` (the pulse)
- `XML\GameText\Modules\Horizons\Horizons_SW_CIV4GameText.xml` (18 keys: the module's messages + the pulse's two)
- `_work\gen_sw.py` (writes the three XML files; `--check` exits 1 on drift or a text key the module names but the
  file lacks), `_work\blocks_SW.md` (the two fenced blocks, exact text; removal)
- `_work\py_check\run_py24.ps1` (copied from r15 LV), `_work\py_check\test_sw.py`, `_work\py_check\out_py24.txt`

## Engine facts used (engine source c2cbuild18, read only; Python of the live mod)
- `CyCity.changeHasBuilding(i, bool)`: CvPythonCityLoader.cpp 340. `setNumRealBuilding` is NOT bound in that file
  (0 hits) -> every marker goes through changeHasBuilding.
- `CyPlot.setFeatureType(iFeature, iVariety)`: CvPythonPlotLoader.cpp 108.
- `CyTeam.getLeaderID` 59, `isHasMet` 134, `getBuildingCount` 151: CyTeamInterface.cpp.
- `CyMessageControl.sendModNetMessage(5 ints)`: CyMessageControlInterface.cpp 18; handler args
  `(ID, iData2..iData5)`: CvEventManager.py 486-487.
- `unitBuilt (CyCity, CyUnit)`: CvEventManager.py 1968-1969; `unitBuildImprovement (pUnit, iBuild, bFinished)`:
  2121-2123.
- Trigger PythonCanDo called with the triggered data: CvPlayer.cpp 21519-21521. A trigger is marked fired only when it
  fires (21876); a non-recurring trigger is refused only if fired (23250); OrPreReqs technologies are tested in C++
  before Python (23261).
- Event PythonCallback args `(eEvent, pTriggeredData)`: CvPlayer.cpp 22222-22224 -> `giveMassCallback` reads
  `argsList[1].ePlayer`.
- UNVERIFIED in the game: that a FeatureChange build fires `unitBuildImprovement` with bFinished True once per
  finished build (round 12's Earthworks rely on the same event; not re-checked in the DLL here).

## Departures from the specification (each also in the code's comments)
1. Markers by `changeHasBuilding` (spec says setNumRealBuilding, which is not bound).
2. Bearing: the spec formula truncates negative angles (r16-look's line in INTERFACE_CHANGES); implemented as
   integer octants with the floor mapping, no `math` module. Test B1/B2.
3. Pulse trigger `bRecurring 0` (spec: "recurring"): the proven round-15 route; a never-fired trigger stays possible
   (CvPlayer.cpp 23250).
4. Stage markers are CUMULATIVE (STAGE_1..st all held), so a non-recurring stage story never misses its gate.
5. NEW wrapper `hzSunwardGiveMass` (PythonCallback for the "mass for one field" choice) - line in
   INTERFACE_CHANGES_R16.md for r16-story.
6. Dormant map (no Sun / fewer than MIN_PLACES places): a major team owning the Coordinator gets the Keystone, so
   the Dyson victory stays winnable there (limit 2.3). MY ADDITION - coordinator to decide. Test F3b.
7. The Sun = the LARGEST 8-connected group of Sun plots (spec: the plots connected to the first found); a stray Sun
   plot early in plot order would otherwise hijack the search. Test F2.
8. Epilogue hook keeps round 8's own function also as `HzCrescendo._hzSunwardOrig` (in memory): after a Python
   reload the bound function's globals are gone or are the new copy's (found by test K7 - a dropped module's dict is
   cleared to None in 2.4). Round 15's pattern had the file's own name to fall back on; here the attribute itself is
   replaced.
9. The Keystone's holder destroyed: `key` back to -1 and the rule names the leader again (spec silent). Test K11.
10. Quarries are entered from Mercury Disassembly on in any record state (before the Sun is found).
11. Extra record keys: rec `qp` (quarry plots of the scan), `sd` (seeding done); part `sm` (stage markers seated),
    `fd` (feed marker), `ks` (Keystone turn). Round 15 entries get `sw` and `sc` (spec 161-162).
12. AIs get beam markers (fixed dial 5/3/0/0), no feed marker and no mass (they buy fields with gold).
13. Messages need a GameText file of their own (generated, 18 keys); the tab registers only if `HzSunwardScreen`
    imports (batch SU), code 4, name "HzSwarmTab".
15. Decision 11.2 done: story rule keys `stage_1`..`stage_5` (current stage == k) for the five stage triggers;
    line in INTERFACE_CHANGES_R16.md for SF.
14. Spec line numbers that differ: EXTRA_DESTINIES is at HzCrescendoData.py 23-25; the voyages block in
    CvRandomEventInterface.py at 7384-7419.

## For the coordinator to decide
- Departure 6 (the dormant-map Keystone rule).
- Departure 5 (the giveMass wrapper - r16-story must use it, or drop the choice's gift).
- Departure 3 (bRecurring 0) - recommended as written.

## What only the game can prove
FeatureChange build -> event with bFinished; the 16-writes-a-turn looks actually redraw (feature paging); the
markers' yields/commerce show in the capital (stale building-commerce cache, firmament findings); the trigger cost
per turn (STATS -> `report()`); the AI rivals' gold spend feels right; the Epilogue wait in a real Crescendo game;
round 12 picks up the mirror rows within its 10-turn refresh.

## Tests (`_work\py_check\test_sw.py`, python24.dll 2.4.1 embedded, strict fake engine with counted calls)
Spec 13 / brief list -> checks:
- finding the Sun, no Sun, fewer than 8 places: F1 F1b F2 (x2) F3 F3b F4
- rule 11 (one choke point, city plot, neighbours, wrap): S1 R1 R2 R3
- seeding, berth message: S1 S2
- bearings / varieties: B1 B2
- the field event and its cost: E1-E6
- stages never go back, thresholds at 104 / 72 places, city on a berth: G1 G2 G3
- ledger audit (lost feature, stray feature, quarries): A1 A2 A3
- look queue 16 a turn (X5), reload half-way, veil darkening: L1 L2 L3
- no stage while seeding, reload during seeding, an older save's stage kept, old Coordinator during seeding: X7a-X7e
- Keystone lines once (K1, K1b), short description (K1c, AI3), texts and code (W6)
- mass, quarry ages, feedstock gate at all nine speeds: M1-M7
- dial eighths, marker swap of differing bits only, capital moves, periodic check: D1-D6
- dial clicks, network message: N1 N2
- laser sails (round 15), never an arrival in the past, the 40 percent limit, round 15 absent: SA1 SA2 SA1b SA3
- mirrors (round 12) put in three times, cap never lowered, absent: MI1 MI2 MI3
- Keystone rule, never an AI, old Coordinator, Epilogue hook present / absent / twice / after a reload, destinies,
  destroyed holder: K1-K11
- rivals: lag, period, gold, own plot first, messages, caps 15/45, never the Keystone (K3), disabled, no tech: AI1-AI5
- a destroyed owner, a reused slot: DO1 DO2
- record plain data, damaged record rebuilt, no record yet: REC1-REC4
- story rules (incl. decision 11.2 stage keys, ST1b), Book facts, BUG class and reload, tab with/without SU, giveMass: ST1-ST5
- tab API, forecast: API1 API2; turn cost, STATS, report: COST1-COST3 (steady turn of 8 players, 80 fields: 169 engine
  calls)
- removal via the real block text, reinstall, no SdToolKit, broken args: W1-W5
- a Type missing -> dormant; every text key in the GameText: T1 T2

Last output (`out_py24.txt`):
```
interpreter: Python 2.4.1
RESULT: 91 checks, 0 failed
```
The module's stderr in that run holds only the failures the tests provoke on purpose (fake getTeam failure, damaged
record, unknown story trigger, removed module, no SdToolKit, broken argument, missing Type).

## API for the tab (read only; HzSunward.py section 13, 1985-)
- `summary(iViewer=-1)` -> dict or None: `state` ("scanning" / "dormant" / "active"), `stage` 0-5, `stageName`, `stT`
  (turn of each stage, index 1-5, -1 = not yet), `n` (places), `fields`, `open` (open berths), `thresholds` [5],
  `key` (Keystone player, -1 none), `centre` [x, y], `forecast`, `seeded`.
- `forecast()` -> (next stage, turns) or None.
- `chart()` -> (sun, places): sun = [(dx, dy)], places = [(dx, dy, kind, owner)], kind "field" / "berth" / "blocked";
  offsets from the centre. ([], []) when not active.
- `owners(iViewer=-1)` -> [{owner, fields, permille, points, rel ("own"/"team"/"met"/"unknown"/"nobody"), adj}],
  most fields first.
- `playerInfo(iPlayer)` -> dict or None: mass, cap, cost, income, quarries [by stage 1-3], affordable, dial [4
  eighths], fields, points, shares [4], markers [R, I, M], sails, off, chg, tk, ff, keystone (bool).
- `stageName(iStage)`, `thresholds(nPlaces)`, `stageFor(nFields, nPlaces)`, `massCost(iPct)`, `massCap(iPct)`,
  `quarryStage(iAge, iPct)`, `beamShares(P, dial)`.
- The one writing call for the tab: `requestDial(iPlayer, iUse, iStep)` (iUse 0 research, 1 industry, 2 sails,
  3 mirrors; iStep +1 / -1); it sends a mod net message (id `SW_NET_ID` 4216) in a network game, else applies at once.
- `swarmFacts(iPlayer)` is the Book source; `report()` the bench lines.
- Tab hookup: `HzHistory.registerTab(4, "HzSwarmTab", "Swarm", HzSunwardScreen.draw, HzSunwardScreen.handle)`;
  SU supplies `draw(scr)` and `handle(scr, name) -> bool`.
