# Round 6 "Atlas" - in-game functional tests

Round one ran on 2026-11-13 on the TEST STAGE: runs r6a, r6a2, r6b, r6c, r6save .. r6save_e. Round two runs on the
REAL install, after the content revision. The scripts follow the staged / installed XML; they do not invent content.

## Round two (after the content revision, on the real install)

### Results so far (2026-11-13 evening)

| run | what | result |
|---|---|---|
| r6a3 | everything, Sol Duel, 125 turns | 492 OK / 39 FAIL, cut at turn 99 by a 15-minute stall (`CvApp::OnDeactivate`). 34 FAILs were scenario artifacts (T6 stripped the T4 story wonders; no land for era 9/10 test civilizations; Shangri-La on a coastal test plot; wrong city for the Solar Gravitational Lens; extra free specialists = great people / era changes) - all fixed in atlas_check.py |
| r6a3b | the same, fixed scenario | **564 OK / 14 FAIL**, 1804 s, no stall. All 14 = one pattern: 6 AO reports on space-city wonders + all 8 AX letters never fired |
| r6a3d | T8 only, diagnostic (`scn_t8hand=1`) | the cause: on turn 0 player 0 LOST all six test cities in space to a new player ("Basil", 6 cities). Player 0 is AI-autoplayed in the bench, and `CvPlayerAI::AI_doSplit` split the lone space cities (each on its own area, negative city value) off as a colony - so the buildings were gone and nothing could fire (also not by hand). **Scenario artifact.** Fix: setup switches on `GAMEOPTION_NO_VASSAL_STATES` (`canSplitEmpire()` false) |
| r6a3e | T8 only, 110 turns, with the fix | **87 OK / 0 FAIL**: all 15 AO reports fired exactly on their slots (turn % 30 = 0, 2 ... 28), all 8 AX letters at exactly departure + 12 x (rank + 1) (turns 12 ... 96), in order |
| r6pic_nw4 | pictures of the 46 wonders | 92 real frames, `out\r6pic_nw4\shots` + contact sheets in `out\r6pic_nw4\sheets`; see SHOTS.md |

Side note for the design (not round-6 content): in a real game an AI civilization whose space colonies sit alone on
their own areas may split them off as a colony the same way (`AI_doSplit`); a human player is not affected.

Correction: `deskstate.py` printed "lock locked" for every active session until 2026-11-13 18:50 (wrong field); the
lock lines printed before then in these runs mean nothing.

Free specialists (T4) are now tracked per type and turn: a FAIL only when a story's grant did not arrive on its turn
(or the next); rises without a story that turn (great people joining, buildings changing with the era) are notes.

What changed in the content, and what the scripts now do about it:

| change | test |
|---|---|
| wonders: `iAppearance -1`, wider terrains | T2: no duplicates (run B found MAELSTROM x17 from `CvGame::normalizeAddExtras`) |
| HzAtlas v3: the quota counts successful placements | T2: Earth == quota, or FAIL naming the unplaced wonders that still have candidate plots |
| Sol map revision 3: Earth wonders placed after the climate fix | T2 (TESTPLAN 1b): every water wonder on a listed terrain of its row's zone (polar / tropical); `HzAtlas._defer` 0 and `_errors` empty after generation; Maelstrom / Twelve Apostles over several seeds |
| stories = CITY triggers on the wonder's own Wonder of Nature building, `iWeight -1`, paced `hzAtlasStoryTurn` | T4 new path (chosen automatically when a story has `bPickCity` + `BuildingsRequired`):<br>- one test civilization per needed era with every tech up to it; its capital gets the wonders in its radius plus the buildings;<br>- the engine's own pass must fire each story within `scn_t4turns` (13) turns, ON its pacer slot (`HzAtlas._stories()`);<br>- a civilization that owns the wonder plots without the buildings must get nothing, and so must one with the techs only;<br>- the free specialists from the chosen events must add up |
| AO reports / AX letters paced (`-1`) | T8 observer: the building is given, the engine's pass is watched for `scn_t8turns` (110) turns:<br>- AO: fired, on its slot (turn % 30);<br>- AX: each letter at or after departure + 12 x (rank + 1), in rank order |
| worldships without bFood | T8: the production per turn with a ship at the head equals the production with a building at the head; food is not used |
| great specialists instead of great-person units | T4: free specialists from the chosen events; T8: Solar Gravitational Lens / Project Daedalus give 2 free great specialists when built |

Measurements (review B, coordinator):
- T10 / save probe: event-lottery denominator, great people in space, scan cost of the story triggers;
- r6_measure.py: shared by atlas_check.py and atlas_save_probe.py.

Hook: `HorizonsBench.py` has a scenario callback `onPlayerBegin(iPlayer, iTurn)`, called at the start of a player's turn
processing, before its events. The save probe uses it to keep player 0 on AI autoplay; otherwise player 0 is human
again in its own turn and its events become unanswered popups (found in run D, 2026-11-13).

Round-two runs, in this order (PowerShell, `$B` = the bench folder as below). Before them: `python
bench\scenarios\make_r6_lists.py` on the installed pack.

    # step 0 - the game's own help dump for the catalogue + the story order + smoke test of the real install
    #   (keep help_dump.round*.tsv; the round-5 dump was copied to help_dump.round5.tsv on 2026-11-13)
    python bench.py run dump6 turns=2 timeout=900 autorun=1 quickstart=1 WorldSize=WORLDSIZE_DUEL "ctl:dump=$B\..\catalog\help_dump.tsv" "ctl:scenario=$B\scenarios\stories_rank.py"
    #   -> catalog\help_dump.tsv (kinds building unit project bonus leader civ feature), catalog\story_order.tsv,
    #      lines "R6 OK/FAIL SMOKE ..." in out\dump6\bench.log; then check logs\PythonErr.log (empty) and xml.log

    # A3 - everything on Sol Duel; 125 turns for the 8 letters after the departure (about 8-12 minutes)
    python bench.py run r6a3 turns=125 timeout=3000 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$B\scenarios\atlas_check.py" "ctl:scn_r6_lists=$B\scenarios\r6_lists.tsv" "ctl:dump=$B\out\r6a3\dump.tsv"
    # S1-S5 - placement on five Sol maps (T1, T2 only); then the same on Huge if wanted
    foreach ($s in 1,2,3,4,5) { python bench.py run r6s$s turns=2 timeout=900 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL maprandseed=$s "ctl:maprandseed=$s" "ctl:scenario=$B\scenarios\atlas_check.py" "ctl:scn_r6_lists=$B\scenarios\r6_lists.tsv" "ctl:scn_tests=T1,T2" }
    # B2 - Continents Standard (quota 20); then DUEL (8) and TINY (12)
    python bench.py run r6b2 turns=2 timeout=900 quickstart=1 Map=C2C_Continents WorldSize=WORLDSIZE_STANDARD "ctl:scenario=$B\scenarios\atlas_check.py" "ctl:scn_r6_lists=$B\scenarios\r6_lists.tsv" "ctl:scn_tests=T1,T2"
    python bench.py run r6b2d turns=2 timeout=900 quickstart=1 Map=C2C_Continents WorldSize=WORLDSIZE_DUEL "ctl:scenario=$B\scenarios\atlas_check.py" "ctl:scn_r6_lists=$B\scenarios\r6_lists.tsv" "ctl:scn_tests=T1,T2"
    python bench.py run r6b2t turns=2 timeout=900 quickstart=1 Map=C2C_Continents WorldSize=WORLDSIZE_TINY "ctl:scenario=$B\scenarios\atlas_check.py" "ctl:scn_r6_lists=$B\scenarios\r6_lists.tsv" "ctl:scn_tests=T1,T2"
    # C2 - peoples: as run C below, name r6c2
    # D2 - the save copy (a FRESH copy of the save before each pass), ab.py as run D below, with "maxwait=1500":
    #   D2a leave:        "ctl:scn_surveychoice=2"   (the AI must take "Leave the maps"; nothing placed)
    #   D2b commission:   "ctl:scn_surveychoice=0"   (first possible choice: the standard survey, as in run D)
    #   D2c reserves:     "ctl:scn_surveychoice=3" "ctl:scn_surveydirect=1"   (AY's third choice, fired BY HAND at load
    #                     as in TESTPLAN 3d: time of the trigger call, HzAtlas.lastStats {reserves, improvements, woods,
    #                     putbacks = 0}, every plot compared with the snapshot - only wonder plots may change, no unit plot)
    #   each reports: lottery W, story scan cost, both survey worlds, the wonder plots' former improvement / feature /
    #   route, removed improvement types, problems (improvement left, road lost, resource / city plot), the time of
    #   the help text and of the placement, HzAtlas counters, and the six outbound wonders' needs per city
    #   (tech known, cities per map category, cities with the colony core, buildable with tech + core granted)
    #   D2t1, D2t2 timing: "ctl:scn_lean=1", twice back to back (nothing but the turn: compare "P 0 end" with the
    #   round-5 baseline 2.4-3.2 s)

Note on player 0 in a loaded save: the hook's autoplay is reset when player 0's own turn starts, so player 0 is
HUMAN again when its events fire. They become popups that nobody answers, and nothing is recorded. The save probe sets
autoplay again in `onPlayerBegin` (start of player 0's turn processing, before its events), so that the AI answers;
the lean timing runs do not, as in round 5.

The round-one text below still describes each test.

| file | what |
|---|---|
| `bench\scenarios\make_r6_lists.py` | reads `staging\<B>\Modules\Horizons\*.xml` for AN AS AB AV AW AY AP AQ AA AO AX (a batch that is not there is skipped and named) and writes `bench\scenarios\r6_lists.tsv`. Re-run it whenever the staging changes. |
| `bench\scenarios\atlas_check.py` | the functional test: T1-T9 (below). Output lines start with `R6`: `R6 OK <test> ...`, `R6 FAIL <test> ...`, `R6 <test> ...` (information); an exception shows as `HOOKERROR` + traceback and `R6 FAIL <test> exception`. Last lines: `R6 per test (ok/all) ...` and `R6 SUMMARY ok=N fail=M`, then the run ends itself. |
| `bench\scenarios\atlas_save_probe.py` | round 6 in a COPY of the player's big save: lines `R6S ...`, then `R6S DONE` |
| `bench\py24_compile.py` | Python 2.4 syntax check of the in-game scripts (both pass, 2026-11-13) |
| `bench\api_names.py` | every `.method(` a scenario calls must exist in the DLL's Python API (both pass; `canDoNewVolcano` is a Python function) |

`R6 FAIL` = the content does not do what the guide / design says (or the test is wrong - read the line). `R6` lines
without OK / FAIL are facts for a human or for the author (what the AI chose, where wonders landed, counts).

## Before the runs

    cd "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
    python art3d\pack_models.py
    python art3d\pack_models.py --check
    python tools\test_stage.py install AN AS AB AV AW AY AP AQ AA AO AX
    python bench\scenarios\make_r6_lists.py

(Since 2026-11-13 `test_stage.py` copies AY's HzAtlas.py and applies / reverts every core patch itself, both AY's and
AP / AQ's - see `tools\R6_TOOLS.md`. Do not run `apply_core_patch_ay.py` by hand.)

The list maker runs AFTER the install. For every wonder it reads the INSTALLED art-define files (core + modules; it
falls back to the staged ones) and records:
- the art define and the model file it points at;
- whether that is a NEW model (`Art/Terrain/Horizons/...`) or an existing game model;
- the model's state on disk: `ok` = a Gamebryo header, `BADHEADER`, `missing`, or `not-in-mod` (a base-game or packed
  model, not checkable).

A `BADHEADER` model must not go into a run: a truncated .nif kills the game silently.

- After the tests: `python tools\test_stage.py remove`. It reverts the patches and checks every touched Python file
  byte for byte against its saved copy.
- Every `bench.py run` below: if it is interrupted, run `python bench\bench.py finish` at once and check
  `python bench\bench.py status` shows `'dirty': False`. At the end: `python bench\bench.py steamstop`.

## The runs (from `HorizonsDev\bench`)

PowerShell, exactly as written (the folder variable keeps the lines readable; the commands quote it):

    $B = "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\bench"
    cd $B

**Run A - everything but T7, on a Sol map** (T2 for Sol, space cities for AS / AW / AO / AX; about 4-6 minutes):

    python bench.py run r6a turns=25 timeout=1500 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$B\scenarios\atlas_check.py" "ctl:scn_r6_lists=$B\scenarios\r6_lists.tsv" "ctl:dump=$B\out\r6a\dump.tsv"

**Run B - placement on an ordinary map** (T1, T2 only; Standard size, quota 20; about 2 minutes):

    python bench.py run r6b turns=3 timeout=900 quickstart=1 Map=C2C_Continents WorldSize=WORLDSIZE_STANDARD "ctl:scenario=$B\scenarios\atlas_check.py" "ctl:scn_r6_lists=$B\scenarios\r6_lists.tsv" "ctl:scn_tests=T1,T2"

  (another map for a second sample: add `maprandseed=12345`)

**Run C - peoples (T7)**: 16 civilizations and 17 leaders join a Small map and play 3 turns (about 3-4 minutes):

    python bench.py run r6c turns=8 timeout=1200 quickstart=1 Map=C2C_Continents WorldSize=WORLDSIZE_SMALL "ctl:scenario=$B\scenarios\atlas_check.py" "ctl:scn_r6_lists=$B\scenarios\r6_lists.tsv" "ctl:scn_tests=T1,T7" "ctl:scn_t7turns=3"

**Run D - the player's game (copy)**: never the original save. The copy of turn 3309 that round 5 used is
`C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\b95cb07a-c83f-4529-b2ed-4fb2531f791d\scratchpad\saves\r5save_t3309.CivBeyondSwordSave`;
copy it again into the running session's scratchpad (`$SAVE` below) and pass that copy:

    python ab.py r6save "$SAVE" "ctl:scenario=$B\scenarios\atlas_save_probe.py" "ctl:scn_r6_lists=$B\scenarios\r6_lists.tsv" "stop=^R6S DONE"

Results: `bench\out\<run>\bench.log` (`findstr /B "R6" bench.log` lists only the test lines).

## What each test proves and how

- **T1 load**: every Type of the lists resolves (`getInfoTypeForString`). Display names of features, buildings,
  units, civilizations and leaders are not raw `TXT_KEY_`. Features outside the 46 fixed names are FAILs, fixed ones
  not yet staged are noted. Counts are reported against the design (28 / 18 features, 46 + 7 landmarks, 28 / 18
  stories, 10 eras x 3 spirits, 16 civilizations / 17 leaders, 6 AO wonders, 6 worldships).
- **T2 placement** (the map as generated, before anything is changed):
  - at most one copy of each new wonder;
  - no new wonder within 2 plots of any `_PLATY_` feature;
  - Earth wonders <= the quota of the world size (Duel 8, Tiny 12, Small 16, Standard 20, Large 24, else 28). Fewer
    than the quota: the missing ones with their candidate plot count;
  - on C2C_Sol, each of the 18 space wonders not placed is a FAIL, with the plot count of its terrain;
  - elsewhere, no space wonder;
  - where every old wonder landed.
- **T3 features**: on one plot two plots from the test capital, for each feature:
  - every listed terrain accepts it (`canHaveFeature`), and an unlisted terrain refuses it;
  - the yield change equals the feature's yields. This is measured as a difference, so techs and civics do not
    distort it;
  - the plot is workable (`canWork`) and not impassable;
  - `bCountsAsPeak` wonders: yield 0/0/0, impassable and unworkable before Mountaineering; after all techs, the
    yields are tested again.

  Model-load proof (needs the negative-control result of 2026-11-13: the engine loads feature models even in a locked
  session and names every file it cannot load in `resmgr.log`; a truncated .nif crashes the game silently):
  - every wonder goes on its own free plot and STAYS there, at least 4 plots from any city;
  - before each placement, and before each by-hand test, a line `R6 T3 placing <NAME> ...` is written and flushed,
    with the art define, the model file, NEW or existing model, and its state on disk. If the game dies, the last
    such line names the wonder;
  - the map is revealed and the camera visits every wonder, queued at 0.5 s each;
  - then `resmgr.log` and `PythonErr.log` of the running game (`My Games\Beyond the Sword\Logs`) are scanned for
    any line naming `Art/Terrain/Horizons`, `hz_nw_` or `Horizons`. Each such line is an `R6 FAIL T3 models: ...`;
    with none: `R6 OK T3 models: N placed (M NEW models), 0 named load failures`;
  - T6 (which strips the new wonders from the map) waits in the queue until this scan is done.

  Then every "Wonder of Nature" building:
  - it is buildable (`canConstruct(i, True, False, False)`) in the city with the wonder in its radius, and not in the
    second city without it;
  - space ones: a city is founded on the body (`findPlots` on the body's terrain + colony core building) and the
    wonder goes on a neighbouring plot;
  - landmark-line buildings: tested with one old and one new wonder.
- **T4 stories**: for each AV / AW trigger:
  - it is plot-picking (`bOwnPlot`, `iNumPlotsRequired`, no `bPickCity`) and names exactly one feature;
  - the wonder is put on a plot of player 0. First a new civilization with the trigger's techs but no such plot must
    get NOTHING. Then player 0 fires it (`CyPlayer.trigger`, else `initTriggeredData`, as curiosities_check);
  - reported: the chosen event, gold, the wonder plot's yield before / after, the nearest city's changes. The wonder
    must still be on its plot afterwards.
- **T5 spirits**: static checks per era trigger:
  - exactly one gateway (`OrPreReqs`);
  - three spirits;
  - `ObsoleteTechs` = the next gateway;
  - each spirit's `ObsoleteTech` = the gateway two eras later (none for the last two eras).

  Then, turn by turn:
  - a new civilization receives one gateway per turn, and the engine's own per-turn pass (`iWeight -1`) must leave
    exactly one of that era's spirits in its capital;
  - two eras after a spirit's era, whether that spirit is still active is reported;
  - skip test: another new civilization gets two consecutive gateways in the same turn, so only the later era may
    fire;
  - player 0, holding every tech but the capstone, must end up with only the last era's spirit.
- **T6 survey** (`HzAtlas`, using its own test switch `setTestMode(bActiveAsHuman, iForceChoice)`):
  - all new wonders are stripped from the map. `canDoSurvey` must then be True for the active player in test mode;
  - "Leave the maps": choice 1 is forced impossible (`setTestMode(True, 2)`), the trigger is fired for player 0, and
    it must take `EVENT_HZ_GREAT_SURVEY_2` and place nothing;
  - "Commission": `setTestMode(True, 0)`, fired again, it must take `_1`. Then the wonders must be on the map: no
    duplicates, spacing kept, nothing on improved / resource / route / city plots, Earth wonders within the quota;
  - the help line (`getSurveyHelp`) on the stripped map must be real text;
  - every living civilization must hold `EVENT_HZ_GREAT_SURVEY_1` (`bGlobal`);
  - afterwards `canDoSurvey` must be False, and a second `placeMissing()` must add nothing;
  - the volcano guard must also cover an OLD wonder;
  - `placeMissing()` directly on a re-stripped map, with the same checks;
  - the volcano guard: `canDoNewVolcano` must be False on a wonder plot, `isNaturalWonderPlot` True;
  - test mode is switched off again at the end.

  If `staging\AY\TESTPLAN.md` appears, the run's T6 line says so; compare it with this list.
- **T7 peoples** (run C):
  - the civilization texts and every city name resolve; at least 30 city names;
  - each leader is listed by its civilization;
  - each civilization / leader pair is added with `CyGame.addPlayer(slot, leader, civ, False)` + `setAlive` + a
    city, as Revolution does. Its names (leader, civ description / short / adjective, first city) must not be raw
    keys;
  - after `scn_t7turns` turns each must be alive with a city.
- **T8 outbound**:
  - AO wonders are buildable in a city of their map category and not in a city of the other one;
  - each AO report fires nothing before its required building exists, then fires once it does;
  - AX:
    - the yard's population gate, read from its `ConstructCondition` (population > 120, so 120 is refused and 121
      accepted);
    - every worldship trainable only with the yard;
    - the Depart cases of the author's table `staging\AX\py_check\table.txt` (written as `D` rows by the list
      maker):
      - refused outside a city;
      - refused at the table's minimum population - 1;
      - at the minimum it is possible, and afterwards:
        - the unit is consumed;
        - the population drops by exactly the table's citizens;
        - `BUILDING_HZ_DEPARTURE_<STAR>` is in the city;
    - world limit: `isUnitMaxedOut` and no second copy trainable;
    - the AX letters, like the AO reports.
- **T9 help text**: the hook's `ctl:dump` (run A) must contain every new building / unit / civilization / leader,
  with no raw `TXT_KEY_` in the help text of round-6 items.

## Save probe (run D)

Reported at load and after player 0's first turn:
- per civilization, the round-6 events in its log and the round-6 buildings it holds;
- the natural wonders on the map (old / new, duplicates);
- player 0's totals and the change over its turn;
- the expected outcome: one Spirit of the Age event for player 0's current era, plus the Great Survey event.

In a loaded save the hook puts player 0 on AI autoplay, so the AI answers any popup of the human slot. The probe
shows which event fired and the choice taken, not the popup itself.

The Great Survey (staging\AY\TESTPLAN.md, run D):
- an autoplayed player 0 is not human, so the survey could never fire. In `onStart()` the probe therefore sets
  `HzAtlas.setTestMode(True, 0)`: the active player counts as human, and the AI takes choice 1, "Commission".
  `ctl:scn_survey=0` switches this off;
- the report shows both worlds:
  - the map at load: no new wonders, which is what "Leave the maps as they are" keeps;
  - the map after the survey: how many of the 46 landed (Earth against the world size's quota, space), the place,
    terrain and owner of each, whether player 0 has seen it, the count per owner, and every wonder not placed;
- if the event did not fire during player 0's turn, `HzAtlas.placeMissing()` is called directly, so that the
  commissioned world can still be reported; the line says so. This only happens on the save COPY.

## Known limits (read before trusting a FAIL)

- T3 changes one plot near the capital between land and water and through many terrains. A wonder whose flags need
  something that plot lacks fails `canHaveFeature` on that plot only, and the line says which terrain. Examples:
  `bNoCoast`, `bRequiresRiver`, or `bNoRiver` (the plot is chosen without a river).
- A "not buildable without the wonder" FAIL can come from an old natural wonder that the map put inside the second
  city's radius; the line names the city.
- T5's new civilizations use ordinary civilizations from free player slots. A Duel map has plenty of free slots.
- The space parts of T3 / T4 / T8 need C2C_Sol. On other maps they are reported as skipped, not failed.
