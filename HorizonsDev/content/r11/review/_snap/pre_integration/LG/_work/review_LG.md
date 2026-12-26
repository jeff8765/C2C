# Review of batch LG (round 11 "Grandeur": HzGrandeur.py, wrappers, patches, generator)

Reviewer `r11-rev-lg`, 2026-11-28. Read: every line of `Python/Contrib/HzGrandeur.py`, `_work/gen_lg.py`,
`Python/wrappers_LG.py`, `patch_screens_LG.md`, `patch_hztapestry_LG.md`, both XML files, the generated data (spot
check), the installed `HzCrescendo.py` (pulse, pacer), `HzTapestry.py` (Prospectors, pacer, civic tables),
`HzFirmament.py` (survey, `_cityPlots`), `SdToolKit.py`, `BugData.py`, and in `engine/c2c/Sources`: `CvPlayer.cpp`
`doTurn` 3661-3872, `changeGoldenAgeTurns` 9495-9558, `setTurnActive` 12259-12277, `initTriggeredData` 20911-21416,
`applyEvent` 21722-21760, `doEvents` 22614-22710, `trigger` 22847-22867, `isEventTriggerPossible` 23030-23167,
`getEventTriggerWeight` 23169-23201; `CvGame.cpp initEvents` 9558-9568; `CvDLLPython.cpp` 51-97 (int -> enum
converters); `CyPlayer.cpp` 148-160, 1395-1405, 1537-1541; `CyCity.cpp` 1512; `CyMap.cpp` 264-271; `CyGame.cpp` 1019;
`CvPlayer.h` 153-154; round 10's `content/r10/engine/apply_patches8core1.py` 1043-1204 (layer bindings).
Line numbers "pre" refer to `_work/pre_review/HzGrandeur.py.pre-review` (the author's file), "now" to the staged file.

## Verdict on the engine questions of the brief

* **Is the pulse called once per player per turn?** Yes, for every ALIVE player with id < MAX_PC_PLAYERS (NPC = id >=
  MAX_PC_PLAYERS, `CvPlayer::isNPC` 3284): `setTurnActive(true, bDoTurn)` -> `doTurn()` only when
  `getElapsedGameTurns() > 0` (12271) -> `if (!isNPC()) doEvents()` (3844) -> for every trigger
  `getEventTriggerWeight` -> `isEventTriggerPossible` (event active, not fired, one of the OrPreReqs techs known by the
  player's TEAM) -> weight -1 -> `trigger()` -> `initTriggeredData(e, true)` -> `PythonCanDo` (21337-21343; False ->
  the data is deleted, nothing leaks). Minor civilizations are not NPCs and are pulsed. PHASE: inside `CvPlayer::doTurn`,
  AFTER the cities' turn and AFTER the golden-age decrement (3823-3831), before the units move; for the human at the
  START of his turn (sequential game: player 0's doTurn runs first in a game turn), so the human's pulse does the
  turn's prospecting step and the question pops at the start of his turn. Extra calls (debug `initTriggeredData`,
  `CyPlayer.trigger`) are absorbed by the per-player memo. An Age set there gets its full n turns
  (`bWasGoldenAgeLastTurn` 3666 is read at the top of doTurn).
* **Game options of the player's game** (`research/SAVE_FRONTIER.md`, 20 options ON): `GAMEOPTION_NO_EVENTS` is NOT
  on. It is the one option that would switch the whole module off (doEvents 22617, and `initEvents` 9563 marks every
  trigger inactive): no Ages, no prospectors, no question, no round-11 story. No other option touches the path.
  `EXP_LARGER_CITIES` (on) only narrows the guarantee's work radius to ring 1 (round 9's `_cityPlots`).
* **The cut-off gate**: the pulse and the question carry the ten live column-25 technologies as OrPreReqs; the player
  stands at column 24, so NOTHING of LG runs in the player's game until his team (or an AI team) knows one of them.
* **The record**: `SdToolKit.sdGetGlobal` returns the LIVE object of a BugData ChildTable; BugData saves a table only
  when it is marked dirty (`Table.__setitem__`, BugData.py 133-135; `save` 113-119). Every path that changes the record
  ends in `_store` (sdSetGlobal -> dirty) - checked path by path, including the new `ask = 2` path (now stored at once).
  A game loaded without the value (the player's running game): `_records()` -> `{}`, parts are created on first use.
* **The round-7 exclusion patch** (`patch_hztapestry_LG.md`): `_newMapBonuses()` is the only source of round 7's set
  (gate `_missing`, placement `_doProspect`, help, `prospectReport`, round 9's `_roundSevenFirst`). The insertion
  removes exactly the Types of `HzGrandeurData.PROSPECT` (WM's 14) and nothing else; without `HzGrandeurData` the set is
  unchanged. For round 7's OWN resources the set, the gate arithmetic and the placement are therefore exactly what they
  are in the installed game today (round 7's gate is computed over the same pre-round-11 set). Applying it cannot
  change round 7's behaviour for round 7's resources. Anchors unique (proof d), the inserted import is guarded.
* **Python 2.4**: no conditional expression, `with`, `any/all`, `str.format`, `except ... as`, set literal, comprehension
  of dict/set, `functools`, `collections` anywhere in the module, the wrappers or the patches; compiled in the game's
  python24.dll (proof a). No `__file__`. Every bare `except` in the module either logs once (`_log`, with traceback to
  PythonErr.log) or guards a log write itself.
* **Engine calls, by hand** (arguments and returns, beyond the author's name check): `changeGoldenAgeTurns(int)` /
  `getGoldenAgeLength()` / `getGoldenAgeTurns()` (CyPlayer, CvPlayer 9495-9563: from 0 the engine starts the age and
  sends its own messages; no popup); `addReplayMessage(ReplayMessageTypes, PlayerTypes, wstring, int, int,
  ColorTypes)` takes plain ints because `CvDLLPython.cpp` 57/72/77 registers int converters for PlayerTypes /
  ReplayMessageTypes / ColorTypes; `CyInterface.addMessage` (exe) as round 8 uses it; `CyPlot.setBonusType(int)`,
  `canHaveBonus(int, bool)`, `getBonusType(int team)` (CyPlot.cpp 86, 408); `CyMap.getNumBonuses(int)` /
  `getNumBonusesOnLand(int)` take the bonus although the loader's help text says "()"; `CyCity.isWorkingPlot(CyPlot)`
  takes a CyPlot (CyCity.cpp 1512), as the module passes; `CyPlayer.getCapitalCity()` returns None without a capital
  (1537-1541); `getCivilizationShortDescription(int)`; `CyTeam.isHasMet / isHasTech`; `EventTriggeredData.ePlayer /
  eTrigger` (readwrite). `isHumanDisabled` (CyPlayer 153) and `hasAnyImprovement` (round 10 patch, name present in the
  installed CvGameCoreDLL.dll) are the review's two new calls.

## Findings by severity

### Would break the game (crash, corrupt a save): none found

### Would break the module's contract silently

1. **AI autoplay counts as "a game without a human seat"** - pre 862-868 (`_noHumanSeat`) and 766-769 (`_guarantee`),
   both via `isHuman()`, which is False while C2C's autoplay runs the human seat (`setHumanDisabled` ->
   `isHumanPlayer()` without `bCountDisabled`, CvPlayer.h 154 / CvPlayer.cpp 3250-3273). One pulse after the reading
   with autoplay on stored `ask = 2` for good: all 14 resources placed WITHOUT the question (against decision 16), and
   the guarantee loop, finding no human, set `gall = 1`: every human guarantee lost forever. The bench itself drives
   games with autoplay. FIXED: `_isHumanSeat` (now 484) = human or human-disabled, used by `_noHumanSeat` and
   `_guarantee`; the question itself still only goes to a player who plays. Review test R3 (fails 4 of 4 pre-review).
2. **Wrappers swallow every failure without a trace** - `wrappers_LG.py` 7-54 (all seven). A module that fails to
   import left nothing in PythonErr.log (the installed rounds do the same; the brief asks for a trace). FIXED: one log
   line + traceback per wrapper, first failure only (`_hzGrandeurFail`). Test R2.

### Wrong behaviour

3. **The story pacer fails OPEN: a burst of popups** - pre 423-434 (`storyTurn`: True for a trigger not in the table and
   on any error) and wrapper pre 14-19 (True if the module cannot be used). A weight -1 story answered True fires on the
   first turn it can, for every player, together with every other such story of the era window. Today 3 staged stories
   (EB E08 "Names for the Bones", EC E06, EC E09; at the author's run 5) are outside the scheme and would have fired
   unpaced; with an import failure all 55-60 would. FIXED: False in both cases, the trigger's Type logged once ("...
   calls hzGrandeurStoryTurn but is not in HzGrandeurData.STORIES - it never fires"). Never firing is the safe failure
   (coordinator's instruction). Tests R1, R2; the author's S2/S3 updated to the new rule.
4. **The generator silently dropped stories** - `gen_lg.py` pre 499-530: a PROBLEM row was left out and the table was
   still WRITTEN (exit 1); a staged trigger that calls the pacer but has no TSV row was not noticed at all. FIXED:
   `stories()` reports every staged trigger with `PythonCanDo hzGrandeurStoryTurn` that has no row (also for a batch
   without a TSV); `main()` REFUSES to write anything when there is any PROBLEM (exit 2, "REFUSED: n PROBLEM(S) above -
   nothing written", the rows named above). The staged `HzGrandeurData.py` is therefore the author's 55-story table
   until EA/EB/EC are clean; stories not in it never fire. Test R10.
5. **Round 10's complementary improvements ignored** - pre 548 and 648 used `getImprovementType()` only; with
   MAP_MULTIPLE_IMPROVEMENTS (on in the player's game) a plot can hold a complementary improvement and no primary one,
   and the prospectors put deposits there (WM / decision 16: never under an improvement). FIXED: `_improved` (now 495)
   = `CyPlot.hasAnyImprovement()` where the engine has it (looked up once with hasattr; else the old test). Test R4
   (pre-review: 8 of 16 deposits on such plots).
6. **The guarantee lost its ground to the uniform spacing** - pre 663-677: a plot refused by the UNIFORM spacing (own
   range) was removed from the resource's candidates for good; the guarantee (own range NOT applied) reads the same list,
   so after the uniform phase the human's radius could hold no candidate and his guarantee was settled with no copy
   ("no candidate plot anywhere on this map"). FIXED: `scan["pool"]` (uniform draws) separate from `scan["cands"]` (the
   ground); `_plotTest` (now 704) says why a plot fails, only a permanent failure leaves the ground. Test R5.
7. **Another game loaded at a later turn reused the session's map reading** - pre 506 (key = map size + resource list)
   and 1054-1064 (`_askView`): the plots, areas and ground of game 1 drove placement and the question in game 2.
   FIXED: the reading belongs to the record part it was made for (`_scan["owner"] is st`; BugData unpickles a new
   object for every loaded game). Test R8.
8. **A team mate was told "our golden age"** - pre 322-324: every member of the builder's team got "A golden age of N
   turns begins", but only the builder gets it. FIXED: team mates get the proclamation with the arrow. Test R7, the
   author's A1 updated.
9. **"Not now" followed by a reload read the whole map before settling** - pre 934-938. FIXED: the decline is settled
   before the reading (now 994). Test R6.

### Cost

10. `_hasCopyIn` (pre 749-756) read the whole work radius once per resource due; at the "yes" turn of a 160-city human
    who knows many reveal technologies, up to 14 passes over ~3,000 plots x 3 calls. FIXED: one pass per player and
    turn (`_radiusCopies`, now 819). On the fake's ordinary case the two are alike (pre 2,511 / now 3,130 calls, R9); the
    gain is the worst case.
11. NOT changed, for the bench to measure: the worst ordinary turn is a READING turn - 2,000 plots (164 x 164 = 26,896:
    14 turns; a latitude second pass doubles it), about 3 calls per plot plus `canHaveBonus` per resource of the plot's
    terrain: estimated 8,000-16,000 engine calls (10-40 ms at round 8's 1-2.5 us per call; UNVERIFIED). The reading is
    session memory and is REPEATED after every load while any human guarantee is open (`gall` 0) - i.e. most of the
    game: 14 reading turns per session, no deposit in them. The Ages cost 69 stored-count calls per player per turn.

### Style (not changed)

12. Minor civilizations are pulsed and can proclaim an Age (round 8 skips them with `isMinorCiv`). Harmless.
13. The module header still describes the pacer as "exactly as round 8" - true except the failure default (documented).

## What I changed (all `.pre-review` copies in `_work/pre_review/`)

* `Python/Contrib/HzGrandeur.py`: findings 1, 3, 5-10 (header note, `_isHumanSeat`, `_improved`, `_plotTest`, pool /
  ground split, `_radiusCopies`, scan owner, teammate line, decline order, `storyTurn` False + Type note).
* `Python/wrappers_LG.py`: finding 2 and the story default False (still one fenced block; proof d: five insertions).
* `_work/gen_lg.py`: finding 4 (hooked triggers without a row; refuse on any PROBLEM, exit 2).
* `_work/py_check/test_lg.py`: the fake Player gets `isHumanDisabled`; A1, S2, S3 state the new rules.
* `_work/bindings_lg.py`: `isHumanDisabled` (CyPlayer) and `hasAnyImprovement` (checked in round 10's patch script AND
  as a name in the installed DLL - the working tree `engine/c2c/Sources` does not carry round 10's layer bindings).
* NEW `_work/review_tests_lg.py` (R1-R10): runs the author's fake engine; Python 3 and python24.dll; `pre` argument runs
  it against the pre-review module and wrappers.

## Proofs - last lines

| proof | before (author) | after (review) |
|---|---|---|
| a compile in python24.dll | `RESULT: 7 files compiled, 0 failed` | `RESULT: 7 files compiled, 0 failed` |
| b bindings | `RESULT: 86 method names, 3 enum values, 2 struct fields checked; 0 FAIL` | `RESULT: 89 method names, 3 enum values, 2 struct fields checked; 0 FAIL` |
| c offline test py24 / py3 | `RESULT: 128 checks, 0 failed` (both) | `RESULT: 128 checks, 0 failed` (both) |
| c' generator test | `RESULT: 10 checks, 0 failed` | `RESULT: 10 checks, 0 failed` |
| d patch apply / revert | `RESULT: 23 checks, 0 failed` | `RESULT: 23 checks, 0 failed` |
| e validate_r11 | `ERRORS: 0  WARNINGS: 0` | `ERRORS: 0  WARNINGS: 0` |
| gen_lg.py (real staging) | `written: Python\Contrib\HzGrandeurData.py` / `PROBLEMS: 5` | `REFUSED: 3 PROBLEM(S) above - nothing written (would change: Python\Contrib\HzGrandeurData.py) ...` / `PROBLEMS: 3`, exit 2 |
| review tests | - | py24 `RESULT: 20 checks, 0 failed`; py3 `RESULT: 24 checks, 0 failed`; pre-review py3 `RESULT: 21 checks, 15 failed` |

## Design questions for the coordinator (not changed)

* D1. Story pacer failure default: I applied "never firing is safe" (False); rounds 7 and 8 keep True. Their installed
  wrappers have the same open failure for their own stories.
* D2. The 48-turn slot depends on the rank only: rank r of era e and rank r of era e+1 share a slot, and a story's
  window (its tech to the gateway two eras later) overlaps the next era's - two round-11 story popups can come in one
  turn. An era offset (period 96, slot 8r + 2 + 48 x (era % 2)) would separate them; decision 11 is literal.
* D3. Message volume: every Age (69 capstones x every civilization, rounds 7 and 8 included) is announced to every
  player who has met the builder; an old save with many capstones gets one Age per civilization per turn back to back.
* D4. Balance: up to 69 Ages x (golden-age length / 3) per civilization (Snail: 8 turns each).
* D5. The question needs two thirds of WM's resources WITHOUT a copy (over all 14). If the engine's own discovery
  brings 5 of them before the question can come, nothing is ever asked or placed, also for the 9 still missing.
* D6. Re-run `gen_lg.py` once EA / EB / EC are clean (it now refuses while they are not); until then the staged data
  is the author's 55-story table and every story not in it stays silent.

## Only the real game can show (bench; exact observations)

* B1 Load (copy of the player's save, LG installed): PythonErr.log holds NO line starting `HzGrandeur` - in particular no
  `HzGrandeur wrapper hzGrandeur...: HzGrandeur could not be used` (module failed to import) and no `HzGrandeur:
  storyTurn: EVENTTRIGGER_HZ_... calls hzGrandeurStoryTurn but is not in HzGrandeurData.STORIES` (a story that will
  never fire - each such line names one).
* B2 In the bench console: `hasattr(CyMap().plotByIndex(0), "hasAnyImprovement")` is True (the layer path is live).
  Put a complementary improvement (`setAdditionalImprovementType`) on 30 free grass / plains plots before "yes"; after
  100 turns none of them carries a `BONUS_HZ_` resource of WM.
* B3 Gate: before any column-25 technology, 5 turns: no `HzGrandeur:` line at all in PythonDbg.log. Give TECH_TRADE:
  next turn exactly one `HzGrandeur: prospectors: 14 of 14 new map resources looked at have no copy on the map`.
* B4 Reading: 14 turns without a deposit or a question; measure the human's pulse on those turns (target < 50 ms);
  turn 15 (or 29 with a latitude pass): the question popup, once, to player 0 only: text "Surveyors and traders bring
  word of riches...", choice 1 "Send the surveyors out." with the help "<n> kinds of resource will be placed...".
* B5 Autoplay: with `ctl:autoplay` across the end of the reading + 5 turns: `sdGetGlobal("Horizons","grandeur")["pr"]`
  has NO key `ask`, `HzGrandeur.prospectLog` is empty, no `a game without a human seat` line; autoplay off: the question
  comes on the next turn.
* B6 Choice 1: `prospectors: the question was answered yes by player 0 (turn T)` and the message "The surveyors set out:
  <n> kinds ..."; from T+1 exactly one `prospectors: BONUS_HZ_<X> at (x, y), <kind> copy, ...` line per game turn; the
  first kinds are `guarantee` for every WM resource whose reveal technology team 0 knows (radius 1 of a city under
  larger cities, unworked first), then `area`, then `more`. Never on a plot with a resource, a primary or complementary
  improvement, or a city (WorldBuilder check of the logged coordinates).
* B7 Reload in the middle: no second question, no second deposit in the reload turn, 14 silent reading turns, then
  deposits again; `t` (counts) unchanged in the record.
* B8 Choice 2 in another copy: `answered no`, `done 1 / gall 1` stored at once, nothing placed in 50 turns, no reading
  after a reload (no deposit, no reading cost).
* B9 Ages: grant `BUILDING_HZ_CAPSTONE_KILN` to player 0's capital by Python between turns: at the start of the next
  turn the engine's "golden age has begun" line AND "The Age of the Kiln has begun in America. A golden age of 8 turns
  begins." (Snail, no golden-age trait) in the turn log with the capstone's button as icon (check the icon draws),
  `getGoldenAgeTurns()` 8 then, 7 one turn later; PythonDbg: `HzGrandeur: the Age of TXT_KEY_HZ_LG_THREAD_KILN for player
  0 (BUILDING_HZ_CAPSTONE_KILN): 8 turns of golden age (turn T)`; no popup. A second capstone during it: "Our golden age
  is lengthened by 8 turns." and turns = remaining + 8.
* B10 Stories (after the final gen_lg run): round-11 story popups only on turns with turn % 48 in {2, 10, 18, 26, 34,
  42}; never two round-11 stories of the same era on one turn (two of adjacent eras can share one - D2).
* B11 Screens at 1366 / 1440 / 1920 with 21 civic categories (author's G11), and the surveyors' event picture
  `Art/Event_Images/Horizons/hz_lg_surveyors.dds` present (`art_LG.tsv`), else the popup shows no picture.
