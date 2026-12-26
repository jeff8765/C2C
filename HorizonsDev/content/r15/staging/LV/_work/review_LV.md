# Batch LV - review (r15-rev-py, 2026-12-06)

Reviewer of `HzVoyages.py`, `HzVoyagesData.py`, the pulse trigger and `blocks_LV.md`, by `REVIEW_BRIEF_R15.md`
"Python batches". `SRC` = `C:\Users\jeffr\HorizonsStore\engine\c2cbuild16\Sources`. Game not started, no install /
assemble / engine tool run. Files written: `HzVoyages.py` (fixes below), `_work\py_check\test_lv.py` (one fake method),
`_work\py_check\test_lv_review.py` + `out_review_py24.txt` (new), this paper, one line in `INTERFACE_CHANGES_R15.md`.

## Before -> after

| | before | after |
|---|---|---|
| author's tests (python24) | 84 checks, 0 failed | 84 checks, 0 failed |
| reviewer's tests (`test_lv_review.py`, python24) | - | 24 checks, 0 failed |
| `gen_lv.py --check` | 12 ships; would change nothing; text keys 19 | unchanged (generated files not touched) |
| story rules vs LS / LP trigger XML (`PythonCanDo hzVoyagesStory`) | 23 = 23, none missing, none extra | same |

## Faults found and fixed (all in `HzVoyages.py`; every public name and the `ledger()` rows unchanged)

1. **An AI could take a star whose ship a human is BUILDING.** `CyGame.isUnitMaxedOut` counts ships made
   (`CvGame::isUnitMaxedOut`, CvGame.cpp 4981-4992), not ships in production; the human's order would then become
   untrainable. Now a candidate is skipped while any human team has it in a queue (`CyTeam.getUnitMaking`,
   CyTeamInterface.cpp 39 -> CvTeam.cpp 2370). Test R24.
2. **A reused slot whose new civilization never pulses** (no Generation Ships - the usual case for a Revolution civ) kept
   the dead civilization's part in `"p"`: its ships never became orphans or progressed, the new civilization's TEAM
   got Word of Landfall from them, `_teamShips` counted them against its cap, and the tab called them "own". The
   orphan step (once per turn) now retires such a part to `"gone"` (`_retire`, shared with `_part`). Test R4.
3. **Removed and installed again** (spec 7 "never slower than the old rule for a team that already had The Fleet Is
   Away"): a team that reached The Fleet Is Away while round 15 was absent was not in `"old"`. New record key `"seen"`
   (last pulse turn); a jump of more than one turn adds every team owning the Fleet to `"old"` (`_gap`). Test R11.
4. **Bursts lost on an engine failure**: `_stages` summed the research owed in a local and wrote it after the loop, so
   one failing call (marker, feast) lost every earlier ship's burst although their stage was marked handled. Owed
   research now goes into the record per ship and each ship's effects fail on their own; `_pay` zeroes `"due"` only
   after the payment went in. Tests R17, R18.
5. **A rival launch failing half-way** left the star taken for the world with no ledger entry and an idle ship unit
   behind. Once the unit is counted, the entry and the kill now always happen; the effects are one guarded block.
   Test R19.
6. **Revived owner** (destroyed, back in its slot as the same civilization): its orphaned ships froze. They now go on as
   world news. Test R20.
7. **Book source twice after a Python reload**: `HzHistory.registerFacts` refuses only the same object
   (HzHistory.py 2367-2369); the class now drops an older copy's `voyagesFacts` first. Test R12. HzHistory absent is no
   longer logged as an error (R13).
8. Small: `_worldNews` never calls `isHasMet(-1)` (R21); `_setMarker` removes a second copy of the stage's marker at
   once, not only on the next keep turn (R14); `_rivals` tolerates a part without `"tech"` (R1).
9. Cost: the 40-slot loops of the rivals' step (`_teamHasHumanSeat`, `humanNeed`) ran for every AI on its launch turn;
   the human teams are now found once per game turn (`_humanTeams`), their halls still counted on every call.

## Checked and found sound (no change)

- Engine calls: every `Cy*` method the module calls exists in SRC with that argument count (loaders listed in
  notes 2; re-read: `getCivilizationAdjective(int)` CyPlayer.cpp 229, `getCapitalCity` NULL -> None CyPlayer.cpp
  1573-1577, `changeGold(int64)` 646, `changeResearchProgress` guards NO_TECH CyTeam.cpp 663, `addReplayMessage`
  CyGame.cpp 1025, `CvCivilizationInfo.getAdjective()` CyInfoInterface2.cpp 27). Ints for enum parameters are what
  live Python already passes (`GAME.isUnitMaxedOut(int, ...)` in CvMainInterface.py 4049; `addMessage(..., 0, ...)`
  in HzCrescendo.py 506).
- Turn order: C2C runs `CvPlayer::doTurn` at the START of a player's turn (CvPlayer.cpp 12336-12341, "Koshling - Moved
  AI turn processing to the START"), so "launch turn = this turn - 1" for a hall seen in an active ledger is right.
- `kill(True, -1)`: with `ePlayer` NO_PLAYER no `unitKilled` event and no "general killed" broadcast for a
  max-1-instance unit (CvUnit.cpp 1563-1582); the delayed unit is removed by `doTurnUnits` right after `doTurn`
  (CvPlayer.cpp 12341, sweep at 4145). The world count is "created ever", so the star stays taken.
- Rivals vs human Depart (`Horizons_AX/DV_CIV4UnitInfos.xml` outcome Python, line by line): citizens, food box halved
  after the change, hall if absent, feast max(20 x speed / 100, 2), culture constant x speed / 100, the same news key
  and arguments to every other living player, the ship consumed. Extra: gold (decision 4.5). Not copied, by decision:
  the Worldship Yard and 100 citizens left (rivals: + 25). Nothing is written to a human's city or unit (the launch
  city is from the AI's own `cities()`).
- Gate: every ship technology's unit needs the Worldship Yard, whose PrereqTech is TECH_HZ_GENERATION_SHIPS
  (Horizons_AX_CIV4BuildingInfos.xml 14), so the trigger's single OrPreReq misses no human hall; the AI's rule runs only
  in a pulse, i.e. also after Generation Ships. Markers, halls and the Yard are bNeverCapture.
- Landfall hook: removable (dictionary only), round 8's own function always found, rule = old rule for `"old"` teams,
  any error -> old rule (F1-F10, R11).
- Spec 2-8 and decision 4: implemented; the author's departures (notes 3) are sound.

## Cost (fake engine, every engine call counted; 40 player slots as `MAX_PC_PLAYERS` in CvDefines.h 65)

18 civilizations (1 human, 17 AIs), every AI with every ship technology, gold and citizens:
all twelve ships in ledgers: worst turn 621 calls, mean 610 (R22); 4 stars free and the reserve blocking every AI
(the heaviest rivals' path): worst 1,127, mean 965 (R23). At 1-2 microseconds per Boost call that is about 1-2 ms a
turn, inside the 20 ms budget; no further cache is needed. The biggest remaining items: 12 stored hall counts per
player per turn until all twelve stars are known (216 calls with 18 players), and the once-a-turn slot loops.

## Open - the coordinator decides

- **Reserve rule with two human teams** (R9): implemented literally (DECISIONS 4.1: no AI launch if A human team could
  then no longer reach four = the MAX of the teams' needs). With two humans needing 4 each and 5 stars free the AI
  still takes one; a SUM rule would keep 8. Hot-seat / multiplayer only.

## Bench list (only the game can prove)

1. Save / load: a late save, TECH_HZ_GENERATION_SHIPS and an Alpha Centauri hall in the human capital (WorldBuilder);
   end turn; Python console `import HzVoyages; HzVoyages.report()`; save, reload, `report()` again - same entries;
   PythonErr.log has no `HzVoyages` line.
2. Rival launch: WorldBuilder an AI with TECH_HZ_EMBRYO_COLONIZATION, a city of 40+ citizens, gold above the seedship's
   production cost; autoplay 20 turns; `HzVoyages.launchLog` names it; that city lost 10 citizens and holds the
   Lalande hall; the AI has NO seedship unit after its turn (unit list); the human got the DV departure news; no
   "killed" message.
3. The hall in that AI's Earth city: 10 more turns and one recalculation - the city keeps it, no assert, no crash.
4. A human building a seedship (order in a queue) while an AI meets every rival test: the AI does not launch that star.
5. Hook in the real BUG: console `import HzCrescendo; HzCrescendo._RULES["landfall"].__module__` -> 'HzVoyages' after a
   load and after a Python reload (touch a .py file); the History screen's Book shows each voyage clause once.
6. Ultrafast, a hall of Alpha Centauri: on the news turns the own message (star, light years), the marker in the
   capital, the feast, the research message; move the Palace - within 4 turns one copy of the marker, in the new
   capital.
7. Turn cost: 50 turns of a late game with all twelve ships in ledgers; `HzVoyages.STATS` pulse total / 50 and worst
   call; with `sampler_r12` the turn outside the wrappers did not grow.
8. Remove round 15, play 3 turns with a team reaching The Fleet Is Away, install again: PythonErr.log / stdout shows
   "turns X-Y without a pulse - team N keeps round 8's Landfall timer".
