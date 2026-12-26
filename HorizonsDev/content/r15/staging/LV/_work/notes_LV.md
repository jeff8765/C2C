# Batch LV - notes (round 15 "The Long Voyages": HzVoyages.py, the ledger)

Author `r15-py`, 2026-12-06. `SRC` = `C:\Users\jeffr\HorizonsStore\engine\c2cbuild16\Sources` (rebuilt16, read only).
Nothing outside `R15\staging\LV` was written except one line in `R15\INTERFACE_CHANGES_R15.md`. The game was not
started; no install / assemble / engine tool was run.

## 1. Files

| file | what |
|---|---|
| `Python\Contrib\HzVoyages.py` | the module: ledger, pulse, seeding, stages / markers / bursts / feast, keep step, orphans, rivals' launches, Landfall rule, 23 story rules, Book facts, read-only API, BUG class |
| `Python\Contrib\HzVoyagesData.py` | every constant (one comment line each; the bench edits them here) + the 12 ships, GENERATED block |
| `Modules\Horizons\Horizons_LV_CIV4EventTriggerInfos.xml` | `EVENTTRIGGER_HZ_LV_PULSE` (iWeight -1, OrPreReqs `TECH_HZ_GENERATION_SHIPS`, `PythonCanDo hzVoyagesPulse`) |
| `Modules\Horizons\Horizons_LV_CIV4EventInfos.xml` | `EVENT_HZ_LV_PULSE_1` (inert, as LG's) |
| `XML\GameText\Modules\Horizons\Horizons_LV_CIV4GameText.xml` | 19 keys: stage names, own / world news per stage, burst, catch-up, "an unknown power", trigger texts |
| `_work\gen_lv.py` | the generator (`--check` writes nothing). Reads `plan\ships_r15.tsv` + the LIVE AX / DV unit XML, stops on any mismatch |
| `_work\blocks_LV.md` | the exact text of the two fenced blocks (`CvRandomEventInterface.py`, `init.xml`) for the tools agent |
| `_work\py_check\test_lv.py`, `run_py24.ps1`, `out_py24.txt` | the tests under the game's python24.dll (section 6) |

Run order: `python _work\gen_lv.py` -> tests (section 6).

## 2. Engine facts used (each read in SRC this session)

| call / fact | where |
|---|---|
| pulse route: `doTurn` -> `doEvents` (3847); `doEvents` 22798, returns under GAMEOPTION_NO_EVENTS (22801), weight -1 -> `trigger` (22828-22830); `PythonCanDo` called with the triggered data (21519-21521); tech gate `isEventTriggerPossible` 23214 (OrTechs 23255) before Python; a non-recurring trigger is impossible only once FIRED (23250) - ours never fires | CvPlayer.cpp |
| `CyPlayer`: initUnit 30, isHuman 37, isHumanDisabled 38, isNPC 39, getCivilizationAdjective 51, getUnitProductionNeeded 87, getCurrentResearch 112, getGold 143 (int64), changeGold 145 (int64, CyPlayer.cpp 646), getCapitalCity 341 (None without a capital, CyPlayer.cpp 1573-1577), isMinorCiv 354, isAlive 356, getCivilizationType 363, getTeam 371, getBuildingCount 410, cities 438 | CvPythonPlayerLoader.cpp |
| `getBuildingCount` is a stored per-player count (CvPlayer.cpp 13965); `hasBuilding` loops every city (4836-4839) - so the hall test uses the count | CvPlayer.cpp |
| `initUnit(unit, x, y, NO_UNITAI, DIRECTION_SOUTH)`: 5 arguments, birthmark from the synchronised random (CyPlayer.cpp 116-135); `CvPlayer::initUnit` always returns the unit, NO_UNITAI = the unit's default AI (2958-2970); `CvUnit::init` increments the world count (CvUnit.cpp 397); `CvGame::isUnitMaxedOut` (CvGame.cpp 4981-4992) | as named |
| `CyCity`: isDisorder 79, growthThreshold 94, getID 102, getX / getY 103-104, getPopulation 113, changePopulation 115, changeHappinessTimer 166, getFood 170, setFood 171, isOccupation 199, getOwner 218, changeCulture 299, getName 305, changeHasBuilding 340, hasBuilding 341, getBuildingOriginalTime 389 | CvPythonCityLoader.cpp |
| `changeCulture(p, n, bPlots)` -> `CvCity::changeCulture(p, n, bPlots, true)` (CyCity.cpp 1282-1285) = the Depart outcome's own call (CvOutcome.cpp 1116-1118) | as named |
| `changeHasBuilding(b, True)` stores the game YEAR as the original time (CvCity.cpp 14295-14302); `setHasBuilding` 14305-: no location, map-category or technology test; `getBuildingOriginalTime` = MIN_INT when the city lacks it (CyCity.cpp 1391-1394, CvCity.cpp 24359-24371) | CvCity.cpp |
| `CyTeam`: getResearchCost 48, isHuman 53, isHasMet 134, getBuildingCount 151, getResearchProgress 156, changeResearchProgress 158, isHasTech 163; `changeResearchProgress` adds in int (CvTeam.cpp 4773-4776) and completes the tech with overflow (4736-4766) -> the payment is capped at 10^9 and at 2,000,000,000 - progress | CyTeamInterface.cpp, CvTeam.cpp |
| `CyGame`: getGameTurn 77, getTurnYear 79, getGameSpeedType 166, isUnitMaxedOut 181, addReplayMessage 259 | CyGameInterface.cpp |
| `GC`: getNumCivilizationInfos 75, getCivilizationInfo 76, getNumUnitInfos / getUnitInfo 84-85, getGameSpeedInfo 110, getNumBuildingInfos / getBuildingInfo 112-113, getMAX_PC_PLAYERS 169, getNumTechInfos / getTechInfo 245-246, getInfoTypeForString 295 (only for COLOR_HIGHLIGHT_TEXT; every Type through own name tables), getNumEventTriggerInfos / getEventTriggerInfo 304-305; `CvCivilizationInfo.getAdjective()` takes no argument (CyInfoInterface2.cpp 27) | CvPythonGlobalContextLoader.cpp |
| `CyUnit.kill(bDelay, ePlayer)` (CvPythonUnitLoader.cpp 12); the Depart mission kills with `kill(true)` (CvUnit.cpp 10524-10527) | as named |
| Depart's culture: `<Adapt><ID>ADAPT_DEFAULT</ID><Constant>C</Constant>` = C x speed% x world% x handicap% (IntExpr.cpp 60-98, CvGameObject.cpp 1626-1630); ADAPT_DEFAULT = iSpeedPercent at all nine speeds (CIV4GameSpeedInfo.xml); no world / handicap info names ADAPT_DEFAULT (core and Modules grepped) -> default 100 (IDValueMap.h 278) -> culture = C x speed / 100 | as named |
| `CyInterface().addMessage` 12 arguments, `CyTranslator().getText(key, tuple)`: the calls of HzGrandeur, proven in the game (round 11) | HzGrandeur.py 333, 342 |

## 3. Departures from the specification

1. **Hall test by `getBuildingCount`** (stored count) instead of `hasBuilding` (loops all cities). Same answer.
2. **Launch turn from the build year also in an active ledger**, bounded by turn - 1 (the spec: plainly turn - 1). Same
   result in the normal case; correct for halls built while round 15 was removed.
3. **`"o"` holds the turn the owner was found gone** (truthy as before) - The Orphan Ship needs "destroyed while under
   way". Further record keys: part `"tm"` (team), `"due"` (research owed, per mille), record `"gone"` (see 4).
4. **Slot reuse**: the old part moves to `"gone"` and its ships fly on as orphans (world news), instead of vanishing.
5. **Pulse trigger**: `<OrPreReqs>` + `bRecurring 0` (LG's proven form: a trigger that never fires stays possible).
6. **First Light** ("past 90 percent and the message has crossed the rest"): read physically - the message sent at 90
   percent of the way crosses 90 percent of the distance: `L + ceil(0.9 T) + ceil(0.9 D)`, always before the word of
   landfall. One constant (`APPROACH_PERMILLE`).
7. **The Last Ship** counts the twelve stars in the ledger (DEPARTED), not `getUnitCreatedCount` (built).
8. **Rivals**: also the Depart's own refusals (city in disorder / occupation); minor civilizations never launch; the
   ship is killed with delay `(True, -1)` as the Depart mission does (spec: `False`).
9. **Catch-up**: the owner gets ONE summary message; others get no message, only a replay line per ship (a running
   game's first pulse would otherwise send world lines for every old ship).
10. **The tab registration** is LO's: `HzVoyages.__init__` calls `HzVoyagesScreen.register(eventManager)` if LO's
    module exists (line in `INTERFACE_CHANGES_R15.md`). The Book facts are registered here.
11. **A GameText file** (19 keys) - not in the brief's list; the messages need it.

## 4. API for the tab (batch LO) - read only, never writes the record or the game

| function | returns |
|---|---|
| `HzVoyages.ledger(iViewer)` | `[dict]` sorted by launch: `key star kind ly ly100 years owner team rel adj L T D arrive news[4] stage next progress ai seed orphan`; `rel` = own / team / met / unknown (adj = "an unknown power" text when unknown); `stage` = highest stage whose news is home now; `next` = turn of the next news or None; `progress` = per mille of the way. `ledger(-1)` = all, unfiltered |
| `HzVoyages.ships()` | the 12 ships of this game (key, star, kind, ly, ly100, years, cit, red, markers, hall, unit, tech) |
| `HzVoyages.stageName(n)`, `turnYearText(turn)` | the stage's name (1-4); "AD 2410" |
| `HzVoyages.newsTurn(e, n)`, `arrivalTurn(e)`, `progressPermille(e, turn)`, `knownStage(e, turn)`, `stageOffsets()`, `speedPercent()` | the arithmetic |
| `HzVoyages.voyagesFacts(iPlayer)` | the Book clauses (registered already) |
| `HzVoyages.STATS`, `report()` | the bench's counters |
| hook for LO | `HzVoyagesScreen.register(eventManager)`: LO calls `HzHistory.registerTab(3, ...)` and, without `registerTab`, binds Alt Ctrl V itself |

Not provided (LO's own table): the stars' sky directions for the chart (not verified here; rule 7: fetch them).

## 5. What only the game can prove (bench)

Plan J 1-6 stand. In particular: the pickled record across save / load; a Departure Hall in an AI's EARTH city (map
categories CISLUNAR + SOLAR_SYSTEM; `setHasBuilding` has no test, its turn behaviour is unproven); whether rivals ever
qualify (city size, gold at columns 178-185); `initUnit` of a ship in an Earth city and its delayed kill on an AI's
turn start; turn cost with twelve ships (fake count: 218 engine calls for a whole 8-player turn, test L4); the Landfall
hook after a Python reload in the real BUG; the message texts on screen.

## 6. Tests (python24.dll, `_work\py_check\test_lv.py`) - 84 checks, 0 failed

A turn arithmetic (all 12 ships x 9 speeds vs `ships_r15.tsv`: 270 numbers; stage gaps; live Depart numbers) - B
seeding from the build year (shared years, unknown time, active ledger, cost) - C stages: catch-up of three stages in
one pulse (one marker, one message, summed bursts, feast), stage 4 news with world lines only to civilizations that met
the owner, a running ship's four news turns exact - D keep step after a capital move, a lost marker given back, a wrong
stage's removed, no capital - E rivals: lag, cadence, every Depart effect, gold, human untouched, gap and cap, city and
gold limits, human-seat teams never, the reserve rule (exact edges 4 free / 3 free) and a 300-turn race of 7 AIs (8
launches, 4 stars left, margin never below 0) - F Landfall hook twice, old team, new team, damaged record, `_RULES`
missing, no "landfall", HzCrescendo absent, a module reload - G three damaged records set aside and re-seeded - H
destroyed owner (orphan, world news only, no marker, runs to stage 4), slot reuse - I burst waits without research, paid
x 1.5 with the Receiver, the two caps - J 23 story rules on their exact turns - K ledger API, Book facts, BUG class -
L failure inside the pulse logged once, broken arguments, every text key present, cost - W removal (wrappers from
`blocks_LV.md` answer False, record kept, round 8's rule back), reinstall catch-up, story wrapper, no SdToolKit.

Last output (`out_py24.txt`, 2026-12-06): `interpreter: Python 2.4.1` / `RESULT: 84 checks, 0 failed`. `gen_lv.py --check`: `12 ships; would change nothing; text keys 19, missing none`.

## 7. Review (r15-rev-py, 2026-12-06)

Nine fixes in `HzVoyages.py` and 24 more checks (`_work\py_check\test_lv_review.py`, 24 / 0 failed; the author's 84
still pass): see `_work\review_LV.md` (faults, cost, bench list, the one open question).

## Decision 20 - the rivals' constants (r14-tools, 2026-12-06)

`HzVoyagesData.py`: **AI_POP_MARGIN 25 -> 3, AI_GOLD_PERCENT 100 -> 10** (`DECISIONS_R15.md` 20, from the bench's U6
census in `BENCH_R15.md`); AI_LAG 15, AI_GAP 12, AI_MAX_PER_TEAM 4, AI_RESERVE 1, AI_PERIOD 4 unchanged. A rival now
launches when its largest city has the ship's citizens + 3 and its treasury a tenth of the ship's production cost
(Lalande 21185 at Normal: 2,400 gold in the test world, where it was 24,000). Not generated: `gen_lv.py` writes only
the ships block. `test_lv.py` follows: E3 (price 2,400), E7 / E8 (city 12 too small, 13 enough; gold 2,399 / 2,400);
copies of both files before the change: `content\r15\tools\_stageb\d20\`. python24: test_lv 84 / 0 failed,
test_lv_review 24 / 0, LO test_lo 76 / 0, test_lo_review 24 / 0. Python 3.11 compiles the modules, but the harnesses
and the modules are Python 2.4 code (`dict.keys().sort()`), so no Python 3 run of the checks exists
(`tools\_stageb\d20\py3_shim.py` shows where it stops).

## Patch 15.1 (decision 24 F6, 2026-12-06, r15-tab)

- Fault (picture V16): a rival's departure news went to EVERY living player and named the civilization, also to
  players who had not met it.
- Fix in `Python\Contrib\HzVoyages.py` (sha1 b9b32d93 -> 3d904e12): `_launch` sends the DV departure line only to
  `_newsRecipients(iPlayer, team)`. Those are living players other than the launcher whose team IS the launcher's team
  or has met it (`CyTeam.isHasMet`, CyTeamInterface.cpp 134); a negative team gets nobody. `_worldNews` keeps its own
  identical rule.
- Tests (`test_lv.py`): 84 -> 87 checks, 0 failed (review suite 24 / 0). E2 now expects only player 0 (met) and not
  2 (never met). New checks: F6a (met, team mate, unmet, dead, a team met elsewhere), F6b (a negative team), F6c (a real
  AI launch unheard by the human who has not met it, heard by the team mate).
