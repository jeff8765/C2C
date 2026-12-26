# Round 13 "Deep Time" - bench record (bench owner `r13-bench`, from 2026-12-05)

Written as I go. Every run has a "RUN <name> STARTED" line before it and a "RESTORED" line after it (checked: no game
process, `dllswap.py status` rebuilt15b, `test_stage.py status` no test install, `bench.py status` not dirty,
`integrate.py check` exit 0).

## Tools (new, all in `content\r13\bench\`; nothing existing changed)
- `go13.ps1 -Run <name> -Kind STAGE|NEW|RELOAD|RIVALS` - go12.ps1's recipe for round 13: refuses when a game runs; a
  FRESH copy of `research\save_copy_r13\newest` (sha1 A86DADA15BA7...) per save run, sha1 checked; memwatch11
  `--boost 0`, bgguard (game window kept behind), loadwatch11 beside every run.
- `scenarios\r13_A2_stage.py` (A2: Q1 + Q5 + Q9 + Q2 + Q3 on the save copy), `scenarios\r13_A3_order.py` (A3: Q6),
  `scenarios\r13_A1_rivals.py` (A1).

## State at start (2026-12-05 ~09:40)
- No `Civ4BeyondSword.exe`. `dllswap.py status`: rebuilt15b (sha1 6e189f3f0a7f). `test_stage.py status`: no test
  install. `bench.py status`: not dirty (last r12_H2_venus_b), control file False. `integrate.py check` exit 0. C: 185 GB
  free. HorizonsDev Hidden. Save copy: 164 x 164 Giant C2C_Sol, turn 1887 (SAVE_FRONTIER_R13).


## Stage A2 - Q1 + Q5 + Q9, Q2, Q3 on the save copy

- RUN r13_A2a STARTED 09:35:04 (kind STAGE: save copy, every seat AI autoplay; stage at load turn +2 in BeginGameTurn, 6 turns after; scenario r13_A2_stage.py)
- RESTORED 09:40 (r13_A2a): no game process, rebuilt15b, no test install, bench state not dirty, `integrate.py check`
  exit 0; "saves checked: 341 files, 0 new, 2 changed, 10 missing" (the engine's own autosaves, all restored by
  bench.py), no "PLAYER SAVE" line; PythonErr 0 bytes, no HOOKERROR / FAIL. `Xml_MissingTypes.log` has 3 lines
  "UNIT_WARRIOR not found" = my scenario's `getInfoTypeForString` probe (C2C has no warrior; the file name in the line
  is just the last XML file loaded) - harmless.

### r13_A2a results (save copy turn 1887, 164 x 164, stage in BeginGameTurn of turn 1889; lines "R13A2" in `bench\out\r13_A2a\bench.log`)

| part | what | result |
|---|---|---|
| Q1a | 300 `setTerrainType(t, True, True)` land->land, the 300 most polar non-ice Earth land plots (rows 31.5-44.5 from the centre): PERMAFROST>ICE 205, TUNDRA>PERMAFROST 78, other>TAIGA 17; feature lifted before and put back if `canHaveFeature` | **31.0 s = 103 ms per plot** (max 170 ms) - 40 x round 12's 2.5 ms (P2). Features back 26, dropped 2; improvements dropped 0; units on the plots 37 before / 37 after (none touched) |
| Q1b | outside-in `reshape(PLOT_OCEAN, -1)` of flat Earth land with a salt cardinal neighbour (pool 204 plots within 3 cardinal steps of salt water; no city / river / resource); only 97 done (pool exhausted, 9 set aside as area cuts) | 0 units: 80 plots 27.8 s, **347 ms mean, 2.22 s max**; 5 units: 15 plots 242 ms mean (75 units, **0 lost**); 20 units: 2 plots 228 ms mean (40 units, **0 lost**). Farthest unit move 2 plots. Units are NOT the cost (the unit classes were cheaper than the empty plots). New terrains COAST 34, COAST_POLAR 17, COAST_TROPICAL 45, OCEAN 1 (row climate as the paper says). Refused 0 |
| Q9 | 3 cut plots from the set-aside list ((62,71), (104,74), (76,110), all grassland), 7 units moved off first by `CyUnit.setXY(..., False, True, False)` to a neighbour (0.7 ms; all arrived), then `setPlotType(OCEAN, False, True)` + N/W river edges cleared (548 ms for 3) | **units lost 0 of 7** after the recalculation |
| Q5 | ONE `CyMap.recalculateAreas()` (E2 in rebuilt15b) | **2.50 s** on 164 x 164 (r12 P4: 3.59 s on rebuilt14, busier PC). **Maintenance x100: cached before 24,444 = fresh before = cached after = fresh after (+0.00 %), every player identical** (E2's repair holds; r12 P4 had +0.6 % without E2) |
| Q9 areas | engine count vs an independent flood fill (land 8-neighbour; water 8- or 4-neighbour) | before the stage 24 = 24. After the 97 local drownings: engine 24 (land 4), flood fill 23 - **one stale area after local reshapes** (most likely a drowned one-plot island whose empty area stays until a recalculation; UNVERIFIED which). After the recalculation: engine **22 (land 3) = flood fill with CARDINAL water (22)**, the 8-neighbour water count is 20 - the engine's water areas are cardinal, land areas 8-neighbour (fits the paper). The 3 cut plots did not split land (each had one land-neighbour area before and after): `wouldRecalculateAreas` flagged them because they JOIN water areas (a strait), not because they cut a land bridge |
| Q9 next stage | after the recalculation: `reshape(-1,-1)` on the 3 cut plots 3 x True, 18.5 ms; `wouldRecalculateAreas(OCEAN)` on one land neighbour each: 1 / 0 / 0, no error | sane; the follow-up drownings beside the cuts were NOT done (the neighbours held the moved units) - repeated in r13_A2b |
| turn after | autoplay turns: before the stage 9.6 / 6.6 s; stage turn 10.3 s (stage time not included); after 7.5 / 8.9 / 9.2 / 9.8 / 11.1 s | **the AI played 6 turns after the stage without error** (PythonErr empty, no FAIL); no clear turn-time change (PC noise 6.6-11 s) |
| **stage total** | terrain 31.0 s + drownings 31.9 s + cuts / recalculation 3.1 s | **67.3 s in one BeginGameTurn** - the recipe's "~0.8 s + ~4.4 s" estimate is off by 13 x; see A2b for where it goes |
| Q2 | Houston (52,78) and Minneapolis (64,76) (player 0, land-locked): one neighbour plot made water by `setPlotType(OCEAN, True, True)` (172-187 ms each, a 1-plot salt COAST_TROPICAL); then `reshape(-1,-1)` on a land plot beside Houston only | Houston: cached coastal buildings 1 -> 1 (stale) -> **10 after reshape(-1,-1)** (True, **0.18 ms**, plot snapshot identical); Minneapolis (control) stays 1. Next turn after the cities' doTurn: Houston **10** (= what the refresh gave: right at once), Minneapolis 11. `canConstruct(..., bIgnoreCost True)` over-counts (16 / 17) as r12 found. **PASS** |
| Q3 transport | UNIT_GALLEY made on (65,37) with 2 Clubmen loaded by `setTransportUnit(ship, True)`, then `ship.setXY(68,37, False, True, False)` | 1.8 ms; ship and **both cargo units at (68,37), still cargo of the ship - PASS** |
| Q3 stack | an AI group of 7 land units (player 2, head Obsidian Swordsman) at (103,101): `head.setXY(103,102, True, True, False)` | **only the head moved (1 of 7); all 7 kept the same group id** - `bGroup True` means "stay in the group", not "move the group": the group is left spread over two plots. No error, the AI played on. **Rule for DT: move every unit of a stack itself (bGroup False each, or bGroup True for every member to keep the group)** |


- RUN r13_A2b STARTED 09:42:15 (kind STAGE, fresh save copy; scenario r13_A2b_split.py: where the stage time goes, Q9 next stage, stack move)
- STOPPED 09:52 (r13_A2b): the scenario did not load (SyntaxError: my header comment held a carriage return from a Bash here-document backslash, the known trap), so player 0 was not kept on autoplay and the game waited at the human turn; driver stopped, `bench.py finish`: no game process, not dirty, 0 new saves. Header fixed (lone CR check added to my routine).
- RUN r13_A2c STARTED 09:52:39 (= r13_A2b with the fixed scenario file; checks before: rebuilt15b, no test install, integrate exit 0)
- RESTORED 09:57 (r13_A2c): no game process, rebuilt15b, no test install, bench state not dirty, `integrate.py check`
  exit 0, 0 new saves, no "PLAYER SAVE" line; PythonErr 0 bytes, no HOOKERROR / FAIL.

### r13_A2c results - where the stage time goes (stage in BeginGameTurn of turn 1889; "R13A2 B" lines)

| probe | n | result |
|---|---|---|
| B1 `setTerrainType` land->land, **bGfx False** (polar PERMAFROST/TUNDRA->ICE and temperate GRASSLAND/PLAINS->TAIGA, with / without a city within 3) | 140 | **0.02-0.05 ms** per plot |
| B1 the same with **bGfx True** | 140 | **112-117 ms** per plot, wherever the plot is (polar or beside a city): the exe's `RebuildPlot` is 99.9 % of a terrain change |
| B2 `setFeatureType(-1)` and back (terrain untouched; city within 4 or not) | 60 | 0.8-1.5 ms each way |
| B3 drowning `reshape(OCEAN, -1)` | 30 | 330-420 ms mean, median 265-272 ms, max 2.65 s |
| B3 drowning `setPlotType(OCEAN, True, False)` (no graphics) | 30 | 190-350 ms mean, median 128-198 ms, max 1.17 s |
| B3 drowning `setPlotType(OCEAN, True, True)` | 30 | 314-318 ms mean, median 254-273 ms, max 0.52 s |
| B4 Q9 again: cut (70,41), 3 units moved TWO plots away by setXY, `setPlotType(OCEAN, False, True)`, ONE recalculateAreas | 1 | recalculation **3.03 s**; units lost **0 of 3**; engine areas 23 (land 3) = flood fill 23 / 23 (a stale empty land area from the drownings vanished, as in A2a). **Next stage after the recalculation**: `wouldRecalculateAreas` 0 / 1 / 0 on the three free land neighbours; the two "0" plots drowned by `reshape` (585 ms, 277 ms), water, area count unchanged 23 -> 23 (local), flood fill still 23 - **sane** |
| B5 stack: the same 7-unit AI group, EVERY member `setXY(..., True, True, False)` | 1 | 3.6 ms; **7 of 7 arrived, one group id, group size 7** - the way to move a stack from Python |

**Reading.** (1) A terrain change is free in the DLL; its whole cost is the redraw (~115 ms per plot on this PC). (2) A
drowning costs ~0.2-0.35 s per plot even WITHOUT graphics, and `setPlotType(OCEAN, False, True)` in A2a cost ~180 ms
per plot with neither the area decision nor the neighbour re-terrain - so the cost sits in what `setPlotType` always
does (erase, neighbour yields / plot groups, `updatePotentialCityWork`, sight, land counts) - NOT in the unit moves,
NOT in reshape's refresh (`reshape(-1,-1)` = 0.18 ms in A2a), NOT in the area decision. Which call: UNVERIFIED (a
sampler profile would name it; offered below). (3) So the stage budget is about 0.12 s per terrain plot drawn live +
0.3 s per drowned plot + 2.5-3 s per recalculation: decision 9's spread over SPAN turns matters (e.g. 300 terrain + 100
drownings over 12 turns = ~5.5 s per turn; over 40 turns = ~1.7 s per turn). A terrain pass with bGfx False costs
nothing but leaves the old picture until something redraws the plot (how long: UNVERIFIED - a picture question for
Stage B or later).

## Stage A3 - Q6 (GameStart vs doPreTurn0; plot script data from map generation)

Source first (c2cbuild15 + live Python): `CvGame::doPreTurn0` (CvGame.cpp 587-611) is called from
`CvGame::onFinalInitialized(bNewGame=true)` (546), and that is called from PYTHON: `CvEventManager.gameStart`
(CvEventManager.py 626, `GAME.onFinalInitialized(bNewGame)`), which `CvEventManager.onGameStart` calls as its first
line (629-630). BUG's `_handleDefaultEvent` (BugEventManager.py 299-305) calls the GameStart handlers in list order;
`addEventHandler` APPENDS (207). So every handler a pack module adds runs after the core handler, i.e. after
doPreTurn0 - the run below checks the list and the autosave doPreTurn0 writes (603-606).
No test-stage path can carry a map script yet (`test_stage.py` has no map-script unit), so instead of a COPY of the map
script on a stage I wrap the loaded map script module's `afterGeneration` IN MEMORY (no file anywhere is changed) and
run the real generation sequence again with `CyGame.regenerateMap()` (CvGame.cpp 715-753: erasePlots,
generateRandomMap + addGameElements = the map script incl. afterGeneration, setInitialItems, doPreTurn0). Plot script
data: only `CvPlot::setScriptData` / init / uninit / read / write touch it (CvPlot.cpp 138, 205, 12840-12843, 13385, 13903).

- RUN r13_A3a STARTED 09:58:06 (kind NEW: new small C2C_Sol game, every seat AI; scenario r13_A3_order.py mode new; saves to content\r13\bench\saves\A3_markers / A3_nomarkers)
- RESTORED 10:02 (r13_A3a): no game process, rebuilt15b, no test install, not dirty, integrate exit 0, 0 new saves (the two A3 saves are in content\r13\bench\saves), PythonErr 0 bytes, no HOOKERROR / FAIL.
- RUN r13_A3b STARTED 10:02:53 (kind RELOAD: a fresh copy of A3_markers loaded, every seat AI; mode reload)
- RESTORED 10:06 (r13_A3b): no game process, rebuilt15b, no test install, not dirty, integrate exit 0, 0 new saves,
  PythonErr 0 bytes.

### A3 results (runs r13_A3a new small C2C_Sol 112 x 112, r13_A3b its save reloaded; "R13A3" lines)

| question | result |
|---|---|
| order of the Python GameStart event vs `doPreTurn0` | GameStart handlers in call order (read in the game): `BugEventManager.onGameStart` (= the inherited `CvEventManager.onGameStart`, which calls `gameStart` -> `GAME.onFinalInitialized(True)` -> `doPreTurn0`) FIRST, then 20+ BUG / pack handlers, among them `HzHistory.onGameStart`, `HzWorldwright.onGameStart`, `HorizonsBench.onGameStart` (positions 20-22). **So every pack GameStart handler runs AFTER doPreTurn0** (plot groups, irrigation, area AI strategies already done): a Python pass in GameStart must repair what its setters leave itself (the E8 calls / `reshape(-1,-1)`), as the paper feared. The `AutoSave_Initial` age read in Python was not usable (-45 s at GameStart: the game's Python clock and the file times disagree) - the order rests on the handler list + source |
| plot script data written DURING map generation | the loaded map script module `C2C_Sol` (found in `sys.modules` beside `Fantasy_Realm`, `Mirror`) had its `afterGeneration` wrapped in memory; `CyGame.regenerateMap()` (canRegenerateMap True at GameStart) ran the whole generation again in **77 s** (small map) and the wrapper wrote `HzDT1:<index>` on **1,976** Earth land plots. Read after regenerate (= after setInitialItems + doPreTurn0): **1,976 / 1,976 exact**; 30 updates later (turn 1): 1,976 exact |
| after save + reload | saved in 0.33 s (946,672 bytes); a fresh copy loaded in r13_A3b: **1,976 / 1,976 exact - PASS** |
| cost in the save | 1,976 markers of 9-13 characters: 946,672 bytes with them, 936,994 after `setScriptData("")` on every plot = **+9.7 KB (~4.9 bytes per marker character + string header)**; clearing works and is saved |
| caveat | this is the regenerate path, not the first generation of a game: the same DLL sequence (erasePlots, generateRandomMap, addGameElements, setInitialItems, doPreTurn0) but entered from Python, and with the exe's own new-game steps not repeated. No DLL code besides `setScriptData` / init / uninit / save / load touches the string (CvPlot.cpp, listed above), so the first generation should behave the same - the DM map script on a stage will show it directly |

## Stage A1 - rivals (RIVALS_ONE_CITY.md names two tests: A on the save, B in a new game; A1 is folded into them)

- RUN r13_A1a STARTED 10:06:27 (test A: kind STAGE, fresh save copy, every seat AI autoplay, 5 turns; BBAI city / player / unit logging at level 2 through an IN-MEMORY wrap of CvAppInterface.getOptionINT + GC.refreshOptionsBUG() - no option file written; scenario r13_A1_testA.py)
- RESTORED 10:11 (r13_A1a): no game process, rebuilt15b, no test install, not dirty, integrate exit 0, 0 new saves, PythonErr 0 bytes; BBAI.log 2.19 MB kept in bench\out\r13_A1a\logs.
- RUN r13_A1b STARTED 10:11:07 (test B baseline = A1: kind RIVALS, NEW C2C_Sol Giant, Snail, autorun=1 (every seat AI), GameOptions = the player's 20 options (ini string checked against the XML order: the 19 the ini already had + LEADER_COMPLEX_TRAITS), QuickHandicap HANDICAP_CHIEFTAIN (the game handicap of the player's game), seeds fixed by the bench; 18 civs (missing ones added by addPlayer at GameStart), record every 50 turns, ~40 minutes; scenario r13_A1_rivals.py)

### A1a results - RIVALS test A (save copy turns 1887-1892, all 18 major AIs; BBAI.log level 2, 45,325 lines; summary `bench\runs\testA_summary.txt` by `bench\bbai_testA.py`)

- **"settler needed": 0 lines for every AI** in 5 turns. Production choices logged at all are few (Snail: builds last
  many turns): tenders "no hunters at all" (Maya, Inca, Japan, Zulu x2, Tibet, Mongolia), "no workers" (Celts, Siam),
  "least represented (barbarian units)" (one Siamese city); otherwise buildings pushed / continued (Mask Carver,
  Beadworker, Sage ...). So in this window **no AI city reached the settler block**; which earlier branch wins is the
  hunter / worker / building branches seen here.
- **City sites** (`AI_updateCitySites`, run only when something asks for them - `calculateCitySites` is lazy,
  CvPlayerAI.cpp 25014-25030): computed for Maya, Inca, Japan, France, Celts, Zulu, Ottomans, Siam, Carthage, Mongolia
  = **4 sites each, best value 25,422-90,800** (land is there); **Tibet: 0 sites** (no land); and NEVER asked for in 5
  turns by Netherlands, Jivaro, Egypt, Nubia, Hungary, Gran Colombia (nothing in their turn looked for a city site).
- **Financial trouble: only Hungary** ("Financial trouble!" / "Is in financial difficulties: yes" every turn); all
  others "no". So money is not the general cause.
- **Carthage's Tribe (96,37)** is listed every turn as "Tribe (UNITAI_SETTLE): 1", Carthage has 4 sites (best ~25,000),
  yet NO "requesting defensive escort" / "inhibited from founding" line appears - it idles without any logged reason
  (the settle AI's log lines are not reached; UNVERIFIED which branch of `AI_settleMove` returns early).
- Expansion that does happen: Celts finished a Settler in Keleia (turn ~1890) which moved (88,56) -> (88,58); Siam
  queues a Tribe in its capital.
- Verdict for the rivals paper: cause (i) confirmed (no "settler needed" anywhere; production goes to hunters /
  workers / buildings first); not money (one AI of 18); sites exist except for Tibet. Carthage's idle Tribe needs a
  unit-level look (a longer run with `Autolog__LogLevelUnitBBAI` 3 or a `SendLog("SettlerAI")` reader) - not done.
- STOPPED 10:15 (r13_A1b) after 10 turns, by me: `CyGame.addPlayer` refused plain ints (Boost signature wants PlayerTypes / LeaderHeadTypes / CivilizationTypes) so only the Giant default of 14 civs played, and the GAME handicap was HANDICAP_NOBLE (with autorun=1 there is no human, `CvGame::averageHandicaps` CvGame.cpp 10245-10263 falls back to STANDARD_HANDICAP) - not the player's Chieftain game handicap that RIVALS section 0.3 names. Driver stopped, `bench.py finish`: no game process, not dirty, 0 new saves. Re-run as r13_A1c with typed addPlayer arguments and `CyPlayer.setHandicap(CHIEFTAIN, True)` on player 0 (logged whether the game handicap follows).
- RUN r13_A1c STARTED 10:16:21 (as r13_A1b, but autorun=0: player 0 is the HUMAN seat with QuickHandicap HANDICAP_CHIEFTAIN, put on AI autoplay at GameStart and at each of its turn starts (in-memory BeginPlayerTurn handler), ctl:revpopup=0; addPlayer with typed arguments)
- STOPPED 10:22 (r13_A1c) at turn 0, by me: addPlayer still refused (the Boost signature has a 5th argument `bool bSetAlive`, CyGame.h 270); the autorun=0 seat WAS human ("(human)" in the player list) but its handicap read HANDICAP_NOBLE, so QuickHandicap is not what the [GAME] start uses. Driver stopped, `bench.py finish`: no game process, not dirty. Re-run as r13_A1d: addPlayer(..., True); `ctl:scn_handicap=HANDICAP_CHIEFTAIN` = `CyPlayer(0).setHandicap(CHIEFTAIN, True)` on the human seat, which re-averages the GAME handicap over humans (CvPlayer.cpp 27683-27698, CvGame.cpp 10245-10263).
- RUN r13_A1d STARTED 10:22:54 (autorun=0 human seat on autoplay, scn_handicap HANDICAP_CHIEFTAIN, scn_civs 18, 40 min, record every 50 turns)
- STOPPED 10:27 (r13_A1d) at turn 3, by me: 18 civs and GAME handicap HANDICAP_CHIEFTAIN WORKED (human seat Chieftain, every AI Noble), but two added civs started off Earth (Netherlands (144,9) found value 1,466, France (155,100) 1,285 - other bodies of the Sol map). Driver stopped, `bench.py finish`: no game process, not dirty. Re-run as r13_A1e with added starts limited to the Earth disk.
- RUN r13_A1e STARTED 10:27:24 (as r13_A1d; added starts on the Earth disk only)
- GAME ENDED BY ITSELF 10:48:40 (r13_A1e) at the start of turn 305, after ~21 min of play (1,322 s after launch): the
  last lines are an NPC turn (players 40-50 done), BBAI "Unit 57357 at (74,103) picks target city at (75,102)"
  (Scandinavia's capital), then nothing. No minidump (newest in the BtS folder is 2026-11-05), no Application event,
  PythonErr.log empty, memwatch: virtual 3,076 MB, largest free block 954 MB at the last sample (+1,272 s) - not out of
  address space. So: a silent exit of the engine `rebuilt15b` in a new Giant Sol game at turn ~305 (cause UNVERIFIED;
  fixed seeds, so a re-run would likely meet it again - not re-run). The scenario's END line never came.
- RESTORED 10:58 (r13_A1e): no game process, dllswap `in use: rebuilt15b`, test_stage "no test install in place",
  `integrate.py check` exit 0, bench not dirty, saves 341 / 0 new (the standing "2 changed, 10 missing" of every run),
  PythonErr.log empty.

### A1 results - rivals baseline (r13_A1e: NEW Giant 164x164 C2C_Sol, Snail, the player's 20 options, 18 civs, game handicap Chieftain, turns 0-304)

Setup as the player's game: the human seat (Rome, Chieftain) on AI autoplay, every AI Noble, GAME handicap
HANDICAP_CHIEFTAIN (logged). Giant gives 14 civs; Maya, Inca, Netherlands, France were added with
`CyGame.addPlayer(PlayerTypes, LeaderHeadTypes, CivilizationTypes, True)` on Earth-disk land at least 8 plots from every
start (found values 9,420 / 7,989 / 883 / 880 - the last two are squeezed into poor land) with the same start kit
(Band + Stone Thrower) as the others. Measured with `bench\scenarios\r13_A1_rivals.py`; raw lines "R13A1B rec" in
`HZ\bench\out\r13_A1e\bench.log`.

| turn | cities per AI | pop per AI | settler-kind units built (all AIs) | alive | Tribalism | techs min / median / max | mean turn (s) |
|---|---|---|---|---|---|---|---|
| 50 | 1 (all 18) | 1 (all) | 0 | 0 | none | 2 / 3 / 4 | 3.37 (t1-50) |
| 100 | 1 | 1 | 0 | 0 | none | 5 / 6 / 8 | 4.20 |
| 150 | 1 | 1 | 0 | 0 | none | 8 / 10 / 12 | 3.36 |
| 200 | 1 | 1 | 0 | 0 | none | 11 / 12 / 14 | 3.64 |
| 250 | 1 | 1 | 0 | 0 | none | 13 / 14 / 17 | 3.55 |
| 300 | 1 | 1 | 0 | 0 | none | 14 / 17 / 21 | 3.09 (t251-304) |

What the capitals build at T300: Chaser x11, Folklore (E) - Stone x2, Storyteller, Scout, Stone Tool Maker,
Knowledge Inheritance, Wanderer, Stone Thrower (Gran Colombia built Stone Throwers from T100 to T300 without a
change). Earlier samples: Wanderer, Alpha Male, Storage Pit, gatherers. (Turn times from the bench "T" lines; the
scenario's own wall-clock numbers are useless - `time.time()` in the game reads in 128 s steps, the D3D single-precision
FPU - do not use them.)

Reading: in 300 Snail turns (a fifth of the way to the player's turn 1,887) NO AI grew past population 1, none
researched Tribalism, none built a single settler-kind unit; the one-city picture of the player's save starts at the
beginning and is not a late-game collapse. With test A (no "settler needed" line in 5 turns of the save, production to
hunters / workers / buildings first) this baseline is what remedies 1 + 2 of RIVALS_ONE_CITY must beat. Not covered:
the 40 minutes (the game ended itself at 21 min, turn 305); a second seed; the human seat played by the AI is not
the player's own play.

## Stage B - the shelf terrain (hand-made stage: DT's three terrain files only)

Precondition: INTERFACE_DT_DM.md DT-1 says STEP 1 is staged; `tools\R13_TOOLS.md` has NO "## Ready for the test stage"
(checked 11:00) - so, as the brief allows, a HAND-MADE stage of just the three files of the DT-1 table, copied
by me (no test_stage.py), removed after the runs:
- STAGE ON 11:00: `Assets\Modules\Horizons\Horizons_DT_CIV4TerrainInfos.xml`, `Horizons_DT_CIV4ArtDefines_Terrain.xml`,
  `Assets\XML\GameText\Modules\Horizons\Horizons_DT_CIV4GameText.xml` (none existed before; byte copies of `staging\DT\...`).
- Note: the staged TerrainInfos says `<bFound>0</bFound>` (its comment: DECISIONS_R13 21), INTERFACE DT-1 still says "bFound".
  Foreground pictures: DECISIONS_R13 records no player agreement -> background pictures only.
- RUN r13_B1 STARTED 11:00:29 (NEW small C2C_Sol, autorun=1, scenario `bench\scenarios\r13_B_shelf.py` mode new)
- RESTORED-CHECK 11:04 (r13_B1): no game process, bench not dirty (stage kept ON for r13_B2).
- RUN r13_B2 STARTED 11:04:50 (RELOAD of a fresh copy of `bench\saves\B_shelf.CivBeyondSwordSave`, mode reload)
- r13_B1 result (NEW small 112x112 C2C_Sol, turn 0; log `HZ\bench\out\r13_B1\bench.log`, lines "R13B"):
  - **Loads**: `TERRAIN_HZ_SHELF` = id 102, "Shelf Plain", yields 2/1/0, land, found 0, movement 1. xml.log has no
    line about it; PythonErr.log empty. `Xml_MissingTypes.log` holds only the stale 09:56 line of my A2 probe.
  - **Hover / help text** (`CyGameTextMgr.getTerrainHelp`, the text the hover and the pedia use): "Shelf Plain |
    +2 food, +1 production | Movement Cost: 1 | Cannot build cities here"; pedia adds "This is a Earth Plot." The real
    mouse-over of a plot is NOT seen (needs a foreground session) - OWED.
  - **DT-1 probe as written**, around the coast plot (63,40) next to player 0's start (61,43): A (land retiled) 23 plots,
    2.0 s (~88 ms each, the redraw); B (coast raised by `reshape(PLOT_LAND, shelf)`) 25 plots, 12.3 s (~494 ms each,
    like the A2 drownings); area count 13 before and after (no split; `wouldRecalculateAreas` kept every B local).
    Retiled from TAIGA, SALT_FLATS, GRASSLAND, DUNES, LUSH, PLAINS, MUDDY, COAST. Seam plots set at distance 4:
    5 PLAINS, 5 TUNDRA. The 48 shelf plots touch COAST 43, GRASSLAND 12, PLAINS 12, TUNDRA 12, SALT_FLATS 3 - every
    seam the brief names exists on the map.
  - **Worker**: `canBuild` for player 0 at turn 0 = NONE on the shelf AND on 40 grassland controls (no techs yet), so
    that test says nothing. `canHaveImprovement(potential)` on the 48 shelf plots: FARM 14, SEED_CAMP 14,
    COTTAGE / HAMLET / VILLAGE / TOWN / SUBURBS 14, WORKSHOP 14, VERTICAL_FARM 15, WATERMILL 11, HYDRO_DAM 11
    (14 plots have fresh water, 11 are river side). This matches DT-1 ("only through fresh water / river side").
    The rest come from what retiling KEPT on A plots: hills (MINE 4, QUARRY 3, CORE_MINE 7 ...) and bonuses
    (PASTURE, WINERY, PLANTATION ... 1-2 each). DT's own placer must decide whether shelf plots keep hills / bonuses.
    Features: none can stand on shelf. Routes not tested.
  - **Pictures**: background only (no player agreement in DECISIONS_R13): `shots\shelf_regional.BAD.png`,
    `shelf_close.BAD.png` = uniform white (window behind, as expected). **Seams and colour against grassland /
    plains / coast / tundra: OWED** (a foreground picture session, or the player's eyes: load
    `HZ\bench\saves\B_shelf.CivBeyondSwordSave` WITH the three files staged and look at (63,40); loading it without
    them is not tested).
- r13_B2 (RELOAD of a copy of that save, stage still on): 48 of 48 shelf plots read back as TERRAIN_HZ_SHELF, same
  yields. Save / reload keeps it.
- STAGE OFF 11:12: the three copies removed (the two module files byte-equal to staging; the GameText copy by its
  sha1 24f10e0c023f taken at copy time - DT edited `staging\DT\...\Horizons_DT_CIV4GameText.xml` at 11:06 during the
  run, so B1 / B2 ran with the 11:00 text). No `_DT_` file left in Assets.
- RESTORED 11:12 (r13_B1, r13_B2): no game process, dllswap `in use: rebuilt15b`, test_stage "no test install in
  place", `integrate.py check` exit 0, bench not dirty, saves 341 / 0 new, PythonErr.log empty, 183 GB free.
- **Verdict (partial)**: KEEP the terrain as far as the engine is concerned: it loads, helps, saves, reshapes, and
  takes the improvements DT-1 promises. The look is still open: no visual verdict on the textures until the OWED
  picture.

## Stage C (coordinator's go 11:0x; DECISIONS 17-24 read)

- 11:13 DT is being changed for decision 23 (`HzDeepTime.py` written 11:11, `notes_DT.md` 11:13): as told, C1's MAP part
  first on the DT snapshot of 11:13; DT staged again for C2 onwards.
- STAGE ON 11:13: `python tools\test_stage.py install DT DM` = 10 files, 3 core files patched,
  PrivateMaps\C2C_Sol.py v3 -> v4 (kept copy). HzDeepTime.py live sha1 d2bc85015ea0.
- Holocene variant: the engine sets custom map options only from its setup screen (no ini key, `CvInitCore::setCustomMapOption`
  is not exposed to Python), so "World age = Holocene" is tested by wrapping the script's `iceAgeWanted()` in memory and
  running `CyGame.regenerateMap()`, then deleting DT's record so DT activates afresh (scenario
  `bench\scenarios\r13_C1_world.py` mode holo). The 4 civilizations beyond Giant's 14 are placed by the map script's
  own `findStartingPlot` (decision 21 rules), not by mine.
- RUN r13_C1a STARTED 11:13:43 (RIVALS: Giant C2C_Sol, Snail, player's options, 18 civs, Chieftain; mode ice, 3 turns, save)
- r13_C1a ended 11:18 by itself (DONE); RUN r13_C1b STARTED 11:18:25 (RELOAD of a copy of `bench\saves\C1_ice.CivBeyondSwordSave`, mode reload)
- r13_C1b ended 11:21 (DONE); RUN r13_C1c STARTED 11:21:19 (RIVALS as C1a, mode holo, 10 turns)
- RESTORED-CHECK (r13_C1a, b, c): each ended by itself (DONE), no game process after, bench not dirty, PythonErr.log 0 bytes.
- STAGE re-made 11:33: `test_stage.py remove` (3 core files byte-identical, integrate exit 0), `install DT DM` = now
  14 files. The two DT Python files have the SAME sha1 as at 11:13 (d2bc85015ea0 / 9ee5fd292c82) and
  `HzDeepTimeData.py` already holds decision 23 (`TURN_BUDGET = 1400`, `SPAN` = minimum): C1a-c ran on the
  decision-23 module after all.

### C1 results so far (r13_C1a ice, r13_C1b reload, r13_C1c holo; logs `HZ\bench\out\r13_C1*\bench.log`, lines "R13C1")

Map: the game's WORLDSIZE_GIANT on C2C_Sol is **164 x 164** (as the player's save), not the 200 x 200 the DM proofs
call Giant - so the SUMMARY numbers are for a larger grid and only roughly comparable.

| Earth zone (`HzDeepTimeRules.earthZone`) | in game, Ice Age T0 | DM SUMMARY Giant (200 x 200, 8 seeds) |
|---|---|---|
| land (Holocene -> T0) | 3,956 -> 4,275 (+319) | 2,929-2,933 -> 3,266-3,411 (+334..+479) |
| ICE % of land | 17.2 % (736) | 17.9-38.7 % |
| cold % (ice + permafrost 276 + tundra 158 + jagged 13) | 27.7 % | 28.0-55.1 % |
| dry shelf (Holocene water now land) / of it Shelf Plain | 336 / 166 | 356-501 / 238-312 |
| pluvial lake plots | 17 | 11-24 |
| new sea ice (whole map) | 1,165 | 883-1,308 |
| plots changed = strings (`g_dtSummary`) | 2,962 = 2,962 stored by DT | 2,989-3,520 |

- Logs: PythonErr.log 0 bytes in all three runs; xml.log no error line; `Xml_MissingTypes.log` only the stale 09:56
  line. PythonDbg: "HzDeepTime: Ice Age map: 2962 stored plots", "activated at turn 0: ice 1, lead column 0, epoch
  T0" (both at GameStart, before the first turn), "the climate question was answered Living (turn 2)".
- **Q6 / record**: at the bench hook's GameStart: record v=1 ice=1 base=2962 ep=T0, header gone from plot 0, 0
  HzDT1 strings left. Same at turn 3, and after save + reload (r13_C1b): v=1 ice=1 base=2962, 0 strings, census
  identical.
- **Capitals** (18 civs: Giant's 14 placed by the engine through the script, Maya / Inca / Netherlands / France by
  the script's own `findStartingPlot` at GameStart; `g_dtStartFallbacks` 0): every START plot on grassland /
  plains / muddy / barren, none on shelf / ice / permafrost, at most 2 shelf neighbours, found value 13-41 (the
  added four 502-651: their values were refreshed by `AI_updateFoundValues`), Holocene land in rings 1-2: 15-24 of
  24. Founded capitals at turn 3: 16 on the start plot; **Kongo moved one plot to (92,102)** (3 shelf neighbours,
  11/24 Holocene land in rings 1-2 - still within the old rule, but the AI's first move can undo part of
  decision 21 point 1); Polynesia moved to (56,77) (2 shelf neighbours, 15/24). (The "found value 0 <-- BAD" flags
  of the turn-3 lines are my check's fault: a plot with a city has found value 0.)
- **Memory**: peak virtual 2,948 MB (+224 s, turn 3) against round 12's 2,944 MB; largest free block >= 1,062 MB.
  Turn 0 17.0 s (the game start), turns 1-2 2.9 s.
- **Holocene** (r13_C1c, `iceAgeWanted` wrapped + `regenerateMap`, 259 s at Giant): 0 strings, no header, no
  record until DT re-activated at turn 0 with ice=0, dry shelf 0, pluvial 0, sea ice 0, ICE 6.9 % - but **HZ_SHELF
  5** on the regenerated map and the plot-type / terrain digest **CHANGED** between the regenerate and turn 10.
  Re-run with a plot list (r13_C1d) below.
- RUN r13_C1d STARTED 11:31:59 (holo again, with the shelf plot list and the changed-plot list at turns 1 and 10)
- r13_C1d (holo again, 233 s regenerate): the 5 HZ_SHELF plots are (107,54) hills, (66,63), (113,68), (95,73) flat,
  (85,105) hills - inland land plots, NOT a glacial pass (no strings, no header, `g_dtShelf` emptied). Suspect: my
  test method - `regenerateMap` erases plots but the script may not re-set every land terrain, so a plot of the FIRST
  (Ice Age) map keeps its terrain (checked in r13_C23 at load: see below). Between the regenerate and turn 10 exactly ONE
  plot changed: (106,74) BARREN -> ROCKY, unowned, no improvement - not DT (record ice=0, no state, no pulse); the turn-1
  list was empty. DT on Holocene: activated at turn 0 with ice 0, lead 0 -> 1, nothing queued, no message.
- RUN r13_C23 STARTED (C2 + C3 driven on a copy of `bench\saves\C1_ice.CivBeyondSwordSave`, turn 3; scenario
  `bench\scenarios\r13_C23_drive.py`)
- **FOUND: the engine itself puts Shelf Plain next to capitals.** On the Ice Age map (C23 at load) the 5 plots of the
  Holocene regenerate were grassland / coast / peak, never shelf - so not my method. The source:
  `CvGame::normalizeRemoveBadTerrain` (CvGame.cpp 1622-1677) replaces every land plot in a start plot's city radius whose
  terrain gives food + production < 2 with a terrain chosen by walking ALL terrain infos in index order: it keeps the
  last one that is not water, food > 0, food + production > 1 (and valid for the plot's feature / bonus), and stops
  early only with chance 1/3 per candidate. `TERRAIN_HZ_SHELF` (2 / 1, land, index 102 = the last) qualifies, so it is
  picked often - on a Holocene map as well as on an Ice Age map, beside capitals. Those plots have no baseline in DT's
  record. Consequences: a Holocene game with DT installed keeps inland "Shelf Plain" (no city can be founded there,
  decision 21 point 2) for good; on an Ice Age map they are part of the 166 and become PLAINS when Act I ends. Fix
  options for DM / DT (coordinator's call): the map script defines `normalizeRemoveBadTerrain` (the same loop without
  the shelf), or DT at GameStart turns every Shelf Plain without a stored baseline into what the loop would else have
  picked (e.g. PLAINS). Not fixable in the terrain XML without changing its yields.
- C2a (at load, turn 3): Shelf Plain (109,61): `canFound` False for the human P0 and the AI P1, found value 0 for both,
  a Tribe of P0 and one of P1 on it: `CyUnit.canFound` False. **Guarantee 2 holds.**
- r13_C23 ended 12:23 by itself (DONE, turn 509); RUN r13_C23b STARTED 12:23:39 (RELOAD of a copy of `bench\saves\C23_end.CivBeyondSwordSave`, mode compare: the baseline comparison that failed in C23 on a print bug of mine)
- r13_C23b ended (DONE). RUN r13_C23c STARTED 12:26:20 (same save, compare against the rules' target of the dials the map holds - T5 has green 1, so the Holocene baseline is not its target)

### C2 + C3 results (r13_C23: the C1 Ice Age save, Giant 164 x 164, Snail, 18 civs; turns 3-509; log `HZ\bench\out\r13_C23\bench.log`, lines "R13C")

Driving: **key-column technologies**, not a forcing hook - when the previous state's pulse was over, every technology
of column 6 / 9 / 12 / 15 / 18 was given to player 0's team with `CyTeam.setHasTech` (DT raised its lead column from
techAcquired and forecast as in play). Player 0 (the human seat) on AI autoplay throughout. PythonErr.log 0 bytes, no
HOOKERROR from DT (only my own compare print, fixed in C23b / c), memory peak 3,100 MB virtual (turn ~480;
largest free block >= 938 MB). A second engine build (`c2cbuild16`) ran on the PC during this run: timings are
noisy upwards.

**C2 (decision 21 in the game)**
- (a) see above: Shelf Plain refused for founding by the human and the AI (canFound False, found value 0).
- (b) test city "Ostia" of P0 founded by `initCity` at (109,67) with 3 Shelf Plain neighbours (108,66-68); one land
  unit (only one shelf plot 2-3 away was free) at (107,68) and a work boat at (107,65). Through the whole thaw
  (335 plot-type changes to water, 17 to land) **the city's eight neighbours stayed land**; at the end of Act I its
  three shelf neighbours are **PLAINS**. Drownings next to ANY city (all owners, checked every turn against the
  cities of that turn): **0**. The land unit is NOT a test of the drowning path: P0's autoplay moved it into the
  city by turn 115, and it was gone by turn 278 (between two checks, on turns without a drowning near it - cause
  not seen; disbanded or killed). The work boat lived (moved to (108,64)). The held-drowning unit path stays
  covered by A2 (0 of 115 units lost).
- Messages to P0 (`HzDeepTime.msgLog`): forecasts at the grant turn, "<state> has begun" 24 turns later (Snail:
  FORECAST 8 scaled, capped 24). T1 / T3 forecasts: "The sea will take 0 plots within reach of your cities, with 0
  of your improvements and 0 of your routes. The shore next to a city is kept: the eight plots around every city
  never drown."; T4: "will take **1** plots within reach of your cities" (the count works; "1 plots" wants a
  singular form); T2 / T5 forecasts have no sea sentence (no drowning). No "The sea has taken N plots of your land"
  message came: P0 lost no OWNED shelf (`lost` counts owned plots only).
- (c) "end of Act I: 13 dry Shelf Plains get a Plains baseline, 10 sea plots beside them a coast baseline"
  (PythonDbg, turn 459); the follow-up pulse ran to turn 499; then **Shelf Plain on the map: 0**; areas 35;
  10 AI turns after it without an error (turn 509).

**C3 (the whole thaw)** - per state: forecast at the grant, begin 24 turns later, pulse by cost (TURN_BUDGET 14
units, credit = cost / SPAN capped at the budget; Snail SPAN 36-40):

| state | begins | plot changes (DT) | pulse turns | applied / skipped / held | held turn: `_applyHeld` (DT's own "areas rebuilt") | areas | maintenance sum before / after rebuild |
|---|---|---|---|---|---|---|---|
| T1 | 27 | 1,386 | 28-120 (93) | 1,336 / 28 / 20 | 9.04 s (3.62 s) | 32 -> 49 | 526 / 526 |
| T2 | 144 | 558 | 145-184 (40) | 550 / 8 / 0 | - | 49 | 521 / 521 |
| T3 | 208 | 1,733 | 209-309 (101) | 1,657 / 63 / 13 | 5.06 s (2.56 s) | 56 -> 44 | 627 / 627 |
| T4 | 333 | 1,201 | 334-395 (62) | 823 / 348 / 30 | 9.88 s (2.77 s) | 44 -> 35 | 996 / 996 |
| T5 | 419 | 302 | 420-459 (40), kept-shelf pulse 460-499 | 312 / 15 / 0 | - | 35 | 1,272 / 1,272 and 1,457 / 1,457 |

Seconds per turn (bench "T" lines; a pulse step runs at the start of turn t, inside line T t-1):

| | ordinary pulse turns (mean / median / max) | held (last) turn | quiet turns between |
|---|---|---|---|
| T1 | 4.66 / 4.56 / 6.59 | 12.69 | 2.40 (turns 6-27), 3.37 (122-144) |
| T2 | 4.75 / 4.68 / 5.69 | 3.51 | 3.38 (186-208) |
| T3 | 4.60 / 4.48 / 6.10 | 8.45 | 3.29 (311-333) |
| T4 | 5.62 / 5.44 / 7.34 | 14.28 | 3.74 (397-419) |
| T5 | 5.27 / 5.27 / 6.74 | 5.67, 5.82 | 5.35 (501-510) |

Reading: a pulse turn costs about +1.2 to +1.9 s over the quiet turns around it (decision 23's 14 units ~ 1.6 s holds);
the held turn of T1 / T3 / T4 costs +5 to +10 s once per state - the wrapper's `_applyHeld` time (5-10 s) is the held
drownings + ONE `recalculateAreas` + the coast terrains + refreshes; DT's own "areas rebuilt" line measures only the
part after the drownings (2.6-3.6 s). Maintenance identical around every rebuild (E2). Whole Act I at Snail with
every column given at once: turns 27-499 = 472 turns of thaw, of which 336 pulse turns.

**C3 end-of-thaw comparison** (r13_C23c, reload of the end save, turn 509; DT's view: the live map against the rules'
target of the dials the map holds, (0, 0, 1, 0, 0) = T5): of 3,114 stored plots **3,096 at the target**, 1 held, 12
changed by others (fx; DT's fx list holds 404 plots), **5 other**: (74,109) and (96,109) JAGGED -> ROCKY (one of
them now hills), (64,105) ROCKY hills where the target is flat, (106,65) SEA / target OCEAN, (71,37) SEA_POLAR /
target OCEAN_POLAR. The two water ones look like coast-family terrains of DT's own area-rebuild step or the kept-shelf
coast baseline; the three land ones are terrain changes not registered in fx (the Holocene run also saw one
unexplained BARREN -> ROCKY on an unowned plot in 10 turns, so something outside DT re-terrains plots - UNVERIFIED
what). Against the raw Holocene baseline (C23b): 2,954 equal, 49 now PLAINS (kept shelf), 98 differ - those are the
T5 "green 1" target (desert / barren -> scrub, salt flats -> lake shore), not faults.

- STAGE OFF 12:29: `test_stage.py remove` = 14 files, 3 core files byte-identical, map script back to
  mapfix/v3 (`integrate.py check`: "map script: same (live: mapfix/v3; final/: mapfix/v3)").
- RESTORED 12:29 (r13_C1a-d, r13_C23, b, c): no game process, dllswap `rebuilt15b`, test_stage "no test install
  in place", `integrate.py check` exit 0, bench not dirty, saves 341 / 0 new in every run, PythonErr.log 0 bytes in
  every run, 183 GB free.
- Not done in C1: pictures (the background way gave white frames in B1; no foreground agreement) - the terrain's
  look, ice margin, sea ice, rivers across ice, the hover: **OWED**. C2 "units moved, not lost" through a held
  drowning: not shown in this game (the autoplay moved the unit away); A2 covers it.
- Next: A5 (the turn-305 re-run) when the coordinator says go, then C4-C7.

## A5 - the silent end of r13_A1e at turn 305, re-run (coordinator 2026-12-05)

- RUN r13_A5a STARTED 12:30:59: r13_A1e's command unchanged (no stage, fixed seeds, Giant Snail 18 civs Chieftain), plus
  in the scenario (`r13_A1_rivals.py`, additions only): a save every 25 turns into `HZ\bench\saves\A5\A5_T<turn>`, a
  DEATH / BIRTH line when a player stops / starts being alive, `ctl:scn_until=400`, `ctl:scn_minutes=120`.
- r13_A5a ran 12:22-13:02 and ended by itself at **turn 400** (scenario END, DONE): **no silent end at turn 305 or
  later**. The game is the SAME game as r13_A1e: the bench's per-turn state line (players, cities, units, population,
  gold, score) is identical on all 305 turns both runs played (turns 0-304), the 50-turn census identical at T300.
  No DEATH / BIRTH line in 400 turns (no player, human seat or civilization, was eliminated or born). Memory peak
  3,067 MB virtual, largest free block >= 938 MB; PythonErr.log 0 bytes. 17 saves (every 25 turns, 28 MB) in
  `HZ\bench\saves\A5\`.
- Reading: A1e's end was NOT a deterministic fault of that game (the identical state played on past it). What remains:
  a non-deterministic engine fault (memory-address dependent, see the address-order note: identical state lines do not
  prove identical memory) or the process being ended from outside (`bench.py finish` / `r11tools\waitrun.py` kill only
  the bench's own game; I ran no finish at 10:48 and no other run of mine was active; a second agent's tool is not
  excluded - UNVERIFIED). A1e left no dump, no Windows event, no Python error. Not reproducible as asked; nothing to
  replay. If it matters for the player's new game, the next long runs (C4) will show whether it recurs.
- RESTORED 13:03 (r13_A5a): no game process, rebuilt15b, no stage, bench not dirty, saves 341 / 0 new.

## Stage R - the rivals patch rebuilt16-rc1 (ENGINE_BUILD_R16.md read)

- 13:05 `content\r13\engine\dll\rebuilt16-rc1` copied to `HZ\engine\dll\rebuilt16-rc1\` (DLL sha1 f77dcc507c44, PDB
  8df187df2d4b; the folder dllswap reads variants from). `verify_dll.py rebuilt16-rc1 <newest copy> steps=iface`: PASS
  (1302 = 1302 exports), "DLL in use again: rebuilt15b". The save / det steps of verify_dll are not run: rc1 changes AI
  choices on purpose, so digests must differ.
- Scenario `bench\scenarios\r13_R_rivals.py`: BBAI city 2 / player 2 / unit 3 in memory (as test A), census per
  50 turns, every cityBuilt / settler-kind unitBuilt.
- RUN r13_R1a STARTED 13:04:12 (rebuilt15b, fresh copy of newest, 150 turns, every seat on autoplay)
- STOPPED 13:09 (r13_R1a) at turn ~1899, by me: my census called CyUnit.getGameTurnCreated (not exposed) and failed at Carthage's Tribe. Driver stopped, bench.py finish: no game process, not dirty. Fixed (no unit age); re-run as r13_R1b.
- RUN r13_R1b STARTED 13:09:59 (rebuilt15b, as R1a)
- RUN r13_R1b (rebuilt15b) ended 13:47 after 150 turns (1887 -> 2037), DONE. Census per 50 turns (cities):
  Maya, Inca, Netherlands, Japan, Jivaro, Zululand, Ottomans, Nubia, Hungary, Gran Colombia, Tibet, Mongolia 1/1/1/1
  (no settler kind trained); Egypt 2/2/2/2; France 2/3/3/4 (new cities T1934, T2016; 3 trained); Celtia 4/5/5/6 (T1925,
  T2017); Siam 4/5/5/5 (T1917, T1980); Carthage 3/4/4/4: its Tribe (unit 98310) waited at (96,37) "requesting defensive
  escort, current group strength (0)" (324 such lines in all) and then went with strength 4 and founded Thapsus at
  (101,38) at T1932 (45 turns after the load). AI majors: 6 new cities in 150 turns, 13 settler choices in BBAI.
  No "Horizons r16" line (correct for 15b). ContractBroker: Dido Assessed 395, satisfied 49. Seconds per turn mean 13.44,
  median 10.73, max 52.45. PythonErr 0 bytes.
- RESTORED 13:49 (r13_R1b): no game, not dirty, rebuilt15b, no stage, integrate check exit 0, saves 341 / 0 new.
- 13:48 engine switched to rebuilt16-rc1 for r13_R1c (`dllswap.py use rebuilt16-rc1`). RUN r13_R1c STARTED 13:48:18 (rc1, as R1b)
  (dllswap printed "rebuilt16-rc1 does not know AUTOMATE_PERFORM": a NAME list in `engine\dllswap.py` 83-88 (only rebuilt15* names are waived); the rc1 DLL holds the string AUTOMATE_PERFORM like 15b - a false warning for the tools owner, nothing deleted.)
- RUN r13_R1c (rebuilt16-rc1) ended 14:15 after 150 turns, DONE; engine put back at once (`dllswap.py use rebuilt15b`:
  "in use now: rebuilt15b ... 6e189f3f0a7f"). Cities per census T1887 / 1937 / 1987 / 2037 (15b's T2037 in brackets):
  Maya 1/1/1/1 (1), Inca 1/3/3/2 (1), Netherlands 1/1/1/1 (1), Japan 1/2/3/4 (1), France 2/3/3/4 (4), Jivaro 1/2/3/3 (1),
  Celtia 4/5/6/8 (6), Zululand 1/3/4/5 (1), Ottomans 1/1/2/2 (1), Siam 4/4/4/4 (5), Egypt 2/3/4/6 (2), Nubia 1/2/2/2 (1),
  Hungary 1/2/3/4 (1), Gran Colombia 1/1/2/4 (1), Carthage 3/4/5/5 (4), Tibet 1/1/-/- (1), Mongolia 1/1/1/1 (1).
  **AI majors: 24 new cities in 150 turns (15b: 6)**; 14 of 17 AIs grew (15b: 4). Settler kinds trained 39 (15b: 9 incl.
  the human seat's 4).
- Carthage's Tribe (98310): T1887 R2 "waited 280 turns (limit 60), unescorted, group strength 0 of 4, target -1,-1" + R3
  "requests an escort of AI type UNITAI_CITY_DEFENSE ... needs more than 4", the SAME turn "escorted, group strength 4 of
  4, target 101,38"; founded Thapsus (101,38) at **T1904** (15b: T1932); a 5th city T1985.
- r16 lines: R1 50 (25 of them "found no settler-kind unit to train"), "reason: Horizons r16 early settler" 25, R2 97
  (94 = one Maya settler, 253958, "unescorted ... target -1,-1" every turn from T~1950: no reachable site - it waits
  and does not walk), R3 395, "requesting defensive escort" 643. First r16 line at T1887 (the load turn).
  **Lines naming seat 0 (R2 / R3 "of player 0", R1 in seat 0's turn): 0.** ContractBroker Dido Assessed 302, satisfied 94.
- Losses: Tibet ELIMINATED at T1972 - Lhasa conquered by the human seat (America, on AI autoplay: "Player 0 (American
  Nation) acquires city Lhasa bConq 1"; under 15b America took no city). Inca's capital Qosqo left Inca at about T2008
  after barbarian attacks (last Inca line for it T2007, an NPC Barbarian Axeman died at (102,100) T2008); the exact
  capture line is not in the logs - UNVERIFIED whether R3 took a defender from it.
- Seconds per turn mean 9.74, median 9.70, max 13.72 (15b run: 13.44 / 10.73 / 52.45 - the same save, so rc1 is NOT
  slower). Memory peak 3,228 MB virtual, largest free block >= 796 MB. PythonErr 0 bytes.
- RESTORED 14:17 (r13_R1c): no game, not dirty, rebuilt15b, no stage, integrate check exit 0, saves 341 / 0 new.
- 14:17 rebuilt16-rc1 in for r13_R1d. RUN r13_R1d STARTED 14:17:01: rc1, fresh copy, 10 turns, the human seat NOT on autoplay (ctl:endturn=1 ends its turns), scn_mode=alone
- STOPPED 14:24 (r13_R1d): the human turn 1887 never ended under ctl:endturn=1 alone ("SLEEP 1 groups of the human player (turn 1887)" for 5 min, END_TURN_GO; the known stall, memory note turn-profile: needs turncomplete + autoproduction + autoresearch=2). Driver stopped, bench.py finish: no game, not dirty. rc1 stays in for the re-run r13_R1e with that recipe.
- RUN r13_R1e STARTED 14:24:59: rc1, as R1d plus ctl:turncomplete=1 ctl:turndelay=2 ctl:autoresearch=2 ctl:autoproduction=1
- STOPPED 14:37 (r13_R1e): turns 1887-1888 played, then turn 1889 held 5 min ("still waiting in turn 1889: END_TURN_GO"); PythonDbg.log ends "DiplomacyUtil - mapped AI_DIPLOCOMMENT_OFFER_DEAL to DealOffered" = an AI trade offer's diplomacy screen (r12 bench finding). Driver stopped, finish: no game. Scenario mode alone now replaces CvDiplomacyInterface.beginDiplomacy IN MEMORY: logs "DIPLO" and closes the screen unanswered. Re-run r13_R1f (rc1 still in).
- RUN r13_R1f STARTED 14:37:03
- STOPPED 14:45 (r13_R1f): the same hold in turn 1889, NO DIPLO line - the PythonDbg.log line I read for R1e was DiplomacyUtil's start-up mapping table, not an offer (my mistake). Driver stopped, finish: no game. Next r13_R1g: the scenario saves the game once when a human turn is older than 150 s (popups readable offline) and ends the run.
- RUN r13_R1g STARTED 14:45:12 (rc1)
- r13_R1g ended 14:52 by itself: "R13R STALL turn 1889: human turn 150 s old, active player 0, turn active 1, end-turn
  state END_TURN_GO, focused True", saved `HZ\bench\saves\R1g_stall.CivBeyondSwordSave`. Offline
  (`content\r13\bench\popcount_r13.py` = r8tools\savepopups.py on c2csave.raw_body, the packed format): player 0 holds
  **1 popup: EVENT EVENTTRIGGER_GREAT_STORY (turn 1889)** - a random event waiting for the human's click holds the turn.
  Not an rc1 matter. Next: the same with random events off IN MEMORY for this run (ctl:scn_noevents=1 ->
  CyGame.setOption(GAMEOPTION_NO_EVENTS); CvPlayer::doEvents returns at once, CvPlayer.cpp 22614-22619).
- RUN r13_R1h STARTED 14:54:27 (rc1 still in)
- r13_R1h ended 15:02 by itself, the SAME hold: "STALL turn 1889 ... 200 s", GAMEOPTION_NO_EVENTS was on ("NOEVENTS option
  now 1") and still player 0 holds 1 popup, EVENT EVENTTRIGGER_GREAT_STORY (turn 1889). The popup has the focus
  (`isFocused` True), and CONTROL_FORCEENDTURN is refused while the interface is focused or a popup waits
  (CvGameInterface.cpp 1516-1525); an event popup is answered only by a click (CvDLLButtonPopup::launchEventPopup
  2332ff, no Python call applies an event). Clicks need a foreground session the decisions do not grant -> **the
  10-turn "human seat left alone" test is BLOCKED at turn 1889 of this save** (it would hold on rebuilt15b too).
- What the four alone runs (R1e-R1h, rc1, seat 0 human, not on autoplay) did play: turns 1887 and 1888 whole and the
  AIs of 1889: 9 r16 lines each, **0 naming seat 0** (R2 / R3 "of player 0": 0; R1 in seat 0's turn: 0). NOTE: on this
  save seat 0 has 26 cities, so the gate's `getNumCities() < 4` alone keeps it out - the save cannot test the
  `isHumanPlayer(true)` part; R2 (a new game, the human seat with 1 city) does. Also R1c (150 turns with seat 0 on
  autoplay = `isHumanDisabled`): 0 seat-0 lines.
- RESTORED 15:04 (R1d-R1h): no game, not dirty, rebuilt15b back, no stage, integrate check exit 0.
- 15:05 R2: rebuilt16-rc1 in. RUN r13_R2a STARTED 15:05:13: NEW small C2C_Sol (go13 NEW), every seat AI, 60 turns, scn_mode=quick (census T0/30/60, CANTRAIN = first turn a major can train a settler kind)
- r13_R2a (rc1) ended 15:10 after 60 turns, DONE; rebuilt15b put back at once. Small C2C_Sol 112x112, Normal
  speed, 6 majors (no human seat: autorun), each founded its capital T0-T1, 1 city each at T30 / T60; **no major could
  train a settler kind in 60 turns (no CANTRAIN line) and there is NO "Horizons r16" line** in BBAI.log (nor any
  settler choice). PythonErr 0 bytes, no HOOKERROR. Seconds per turn mean 1.19, median 1.15, max 2.85.
- RUN r13_R2b STARTED 15:10:32: the same under rebuilt15b (engine in use: rebuilt15b)
- r13_R2b (rebuilt15b) ended 15:15, DONE: the SAME game - the per-turn state line identical on 60 of 60 turns, census
  identical, no CANTRAIN, BBAI no r16 line (15b has none). Seconds per turn mean 1.19 / median 1.16 / max 2.89 (rc1:
  1.19 / 1.15 / 2.85; sums 71.2 s vs 71.7 s) - **no turn-time cost**. R2 verdict: no error, no r16 line while no AI
  can train a settler kind, turn time equal. (No human seat in an autorun game: the human part of the gate is shown
  by R1c / R1e-h only through the city count - see above.)
- RESTORED 15:16 (R2): no game, not dirty, rebuilt15b.
- 15:15 R3: rc1 in. RUN r13_R3a STARTED 15:15:58: RELOAD of a fresh copy of newest, ctl:savetest (1 save written in the load event = the run's end), scenario r13_R3_quit
- r13_R3a ended 15:18: "START LOAD turn=1887 ... players=24 cities=59", "SAVETEST 1: 0.80 s, 3129815 bytes", DONE; rebuilt15b back. The save written in the load event under rc1 (`HZ\bench\saves\R3\R3a_rc1.CivBeyondSwordSave`): **player 0 holds 0 popups - no MODIFIER_RECALCULATION question** when rc1 loads the player's (15b-made) save. (Method: CRESCENDO_TESTS.md - a save written at load holds the question as a popup when it is asked.)
- RUN r13_R3b STARTED 15:18:59: rebuilt15b loads a copy of R3a_rc1 (made under rc1), savetest
- r13_R3b ended 15:22: rebuilt15b loaded the rc1-made save ("START LOAD turn=1887 ... players=24 cities=59 units=2142",
  the same as every load of newest), "SAVETEST 1: 0.77 s, 3129826 bytes", DONE; its load-event save holds **0 popups -
  no recalculation question** either way. R3: PASS (rc1 loads a 15b save, 15b loads an rc1 save, no question).
- RESTORED 15:23 (Stage R): no game, bench not dirty, `dllswap status` "in use: rebuilt15b (6e189f3f0a7f)", no test
  stage, integrate check exit 0, saves 341 / 0 new (the "2 changed, 10 missing" is the watcher's standing baseline,
  the same in every run today), PythonErr 0 bytes.

### Stage R verdict
- **rc1 makes the AIs expand**: same save, 150 turns: 24 new AI cities (15b: 6), 14 of 17 AIs grew (15b: 4);
  Carthage's stuck Tribe leaves at once (founded T1904; 15b T1932, after Dido happened to get units); turn time not
  worse (mean 9.74 s vs 13.44 s; new game 1.19 vs 1.19); no error; saves cross-load without the question.
- **Safe to install as rebuilt16: YES, with these notes for r13-eng / the coordinator**:
  1. The human part of the gate (`isHumanPlayer(true)`) was NOT exercised by a seat with < 4 cities: the player's save
     has 26 (city count keeps it out), the new game had no human seat, and the 10-turn "left alone" run is blocked by
     a core event popup (EVENTTRIGGER_GREAT_STORY, turn 1889) only a click answers. Seat-0 r16 lines: 0 everywhere.
  2. R2 log spam: one Maya settler (253958) waits unescorted with "target -1,-1" and logs R2 every turn (94 lines);
     it neither walks nor settles (no reachable site) - harmless, but a settler kept for ever.
  3. Inca lost its capital Qosqo to barbarians at about T2008 under rc1 (not under 15b); whether an R3 escort took a
     defender away is UNVERIFIED. Tibet's elimination (T1972) was the human seat's own autoplay conquest.
  4. R1 logs "found no settler-kind unit to train" 25 times (the gate does not test canTrain first) - harmless.

## Stage C, part 2 (C0, C2+, C3+, C4-C7; coordinator's go after Stage R; brief "additions for C4-C7" and DECISIONS 25-31 read)

- 15:25 waiting headings present: notes_DT.md "Review fixes and decision 30" (245) and "Second look fixes" (317);
  mapfix\v4\CHANGES.md "Warm-ring capital rule". Fingerprint before: `tools\fingerprint.py take
  content\r13\bench\runs\fp_before_C4.json --art` (9,245 files).
- STAGE ON 15:25: `python tools\test_stage.py install DT DM FD YA DX` = "test install: 123 files (99 pictures: 99
  painted, 0 stand-ins ...; 22 buildings, 20 splashes)", 3 core files patched (init.xml, HzHistory.py,
  CvRandomEventInterface.py), PrivateMaps\C2C_Sol.py v3 -> v4 (live sha1 fef746fb37a0 = mapfix\v4). HzDeepTime.py
  staged sha1 a47cc4818f4a (written 14:00).
- C0 scenario `bench\scenarios\r13_C0_world.py` = C1's plus: non-cold land in rings 1-2 per start / capital (the map
  script's definition: not water / peak / ice / permafrost / tundra / jagged / Shelf Plain / dry shelf), Shelf Plain
  without a water neighbour in rings 1-2, Shelf Plain on hill / peak / with bonus, sea level; scn_regen=1 = Regenerate
  Map at turn 0, then the column-6 technologies until T1's pulse is over. Seeds via the ini keys maprandseed /
  syncrandseed (7001, 7002, 7003; C1 used the bench default 20261111). Sea level from the player's ini (VERY_LOW).
- RUN r13_C0w1 STARTED 15:25:54 (seed 7001, 3 turns, save C0_w1)
- r13_C0w1 (seed 7001) ended 15:28, DONE: only **17** majors (14 of Giant + 3 added: my add list's Maya / Inca / Zulu
  were in the game already) - my fault; the add list now has 5 more (Japan, Egypt, Celts, India, Sumeria), w1 re-run as
  r13_C0w1b (same seed = same map). Its numbers are kept below as world 1's (the map does not depend on the added civs).
- RUN chain STARTED 15:29: r13_C0w1b (seed 7001), r13_C0w2 (seed 7002), r13_C0w3 (seed 7003, Regenerate + T1).
- C0 results (r13_C0w1b 15:29-15:33, r13_C0w2 -15:36, r13_C0w3 -15:50; all DONE, no HOOKERROR, PythonErr 0 bytes,
  sea level SEALEVEL_VERY_LOW, Chieftain, 18 majors (14 + 4 by the map script's findStartingPlot, fallbacks 0)):

  | world (seed) | Earth land (Holocene) | ICE % of land | cold % (ice+perma+tundra+jagged) | Shelf Plain | dry shelf | sea ice | start plots non-cold worst / median | capitals T3 worst | lone Shelf Plain | shelf on hill / peak / bonus |
  |---|---|---|---|---|---|---|---|---|---|---|
  | 1 (7001) | 4,265 (3,958) | 20.8 | 33.6 | 179 | 325 | 1,192 | 21 / 24 | 13 (17 capitals) | 0 | 0 / 0 / 0 |
  | 2 (7002) | 4,317 (3,964) | 26.0 | 35.0 | 199 | 364 | 952 | 13 / 24 | 13 (18) | 0 | 0 / 0 / 0 |
  | 3 (7003) first map | 4,441 (3,964) | 28.1 | 40.2 | 260 | 490 | 1,048 | - | - | - | - |
  | 3 after Regenerate | 4,273 (3,963) | **42.2** | **52.7** | 211 | 319 | 584 | 13 / 24 | - | 0 | 0 / 0 / 0 |

  **Ice: 20.8 / 26.0 / 28.1 / 42.2 % of Earth land on four maps** - both earlier numbers are "true": the real maps
  spread from the real map's 23 % to the offline maps' 43 %; the median of these four is 27 %. Cold land 33.6-52.7 %.
  No start plot below 12 non-cold plots (worst 13, 0 fallbacks); no Shelf Plain without a water neighbour beside any
  start / capital; no Shelf Plain on hill, peak or with a bonus (decision 25).
- World 3 (Regenerate path, review M1): `CyGame.regenerateMap()` at turn 0 took **233 s**; PythonDbg.log: "Ice Age map:
  3620 stored plots / activated at turn 0" (first map), then "Ice Age map: 3104 stored plots / activated at turn 0" and
  "**map regenerated: the record of the old map was dropped, DT activated on the new one**"; the record's base 3620 ->
  3104, HzDT1 strings 0. Column 6 granted at turn 1: "forecast T1: begins at turn 25", "state T1 begins at turn 25
  (dials (700, 750, 0, 0, 0), 1281 plot changes)"; the pulse ran turns 26-114 (89 turns; the last turn did 12 held
  plots) - **the thaw runs on the regenerated map**. After T1: ice 34.1 %, Shelf Plain 176, sea ice 438.
- At turn 114 two capitals have fewer than 12 non-cold plots: India (115,98) 10/24 and Netherlands (111,76) 11/24 -
  both AIs founded 2 plots from their start plots (start (113,100) 24/24, (111,74) 21/24), so the start rule held; the
  rule does not follow a capital the AI walks away with. Observation, not a fault of the rule.
- Saves: `HZ\bench\saves\C0_w2.CivBeyondSwordSave` (turn 3), `C0_w3.CivBeyondSwordSave` (turn 114, after T1).
  `C0_w1.CivBeyondSwordSave` is r13_C0w1's (17 majors, turn 3): r13_C0w1b logged "SAVED" to the same name but the file
  kept its 15:28:36 time and size - **CyGame.saveGame did not overwrite an existing file** (UNVERIFIED why; the map is the
  same seed, so world 1's save is still the map). Memory peak 2,981 / 2,996 / 3,105 MB virtual.
- RESTORED 15:51 (C0): no game, not dirty, rebuilt15b; the stage stays ON for C2+.
- RUN r13_C2p STARTED 15:51:12: RELOAD of a copy of C0_w2 (turn 3), scenario r13_C2p_road.py (island city, M2 units, drive T1-T5, mid save in T2's pulse, end snapshot + save)
- STOPPED 15:56 (r13_C2p) at turn ~55 by me: (1) "ISLANDS (final land area < 40 at T5, live land area > 40, foundable plot): 0"
  - world 2 has NO small Holocene island joined by shelf (very low sea); (2) my M2 setup failed: no player has
  CIVILIZATION_BARBARIAN (fixed: GC.getBARBARIAN_PLAYER()). Driver stopped, finish: no game. As the brief allows, the
  island is MADE: DT activated at GameStart, so not with reshape before activation but in DT's record (scenario
  makeIsland: a 3 x 3 block of dry stored shelf plots 3+ plots from Holocene land loses its stored water baseline ->
  the rules read it as land that stays; its Shelf Plain -> PLAINS as decision 27's net would; DT caches reset).
- RUN r13_C2p2 STARTED 15:56:24 (as r13_C2p, ctl:scn_makeisland=1)
- STOPPED 16:00 (r13_C2p2) at turn ~44 by me: "ISLAND none could be made (no 3 x 3 dry shelf block 3 plots from Holocene land)" - the shelf of world 2 is narrow (the spit unit's farthest dry shelf plot is 2 plots from final land). Now: 3 x 3 with clearance 2, else 3 x 3 / 1, else ONE plot with clearance 1. Finish: no game. RUN r13_C2p3 STARTED 16:00:36
- r13_C2p3 (16:00-16:28, DONE, no HOOKERROR, PythonErr 0 bytes, memory peak 3,064 MB, largest free block >= 954 MB):
  - The map has NO natural case for decision 30: "ISLANDS ... 0"; even a made one cannot be: the widest dry shelf
    on world 2 is 2 plots from final land, and a city within 2 plots of final land reaches it through its own
    doorstep (decision 21). What was made: ONE plot (62,113) (no Holocene land within 1) lost its stored baseline
    in DT's record; a city of P0 founded there. DT's reading was right: **no road held** (rec road 0 all game), no
    "A land road to ..." message (the 3 forecasts carry the new sentence "... and no city loses its land road to the
    mainland"); at the end of Act I "8 dry shelf plots get a Plains baseline (doorstep 8)" and the city stands on a
    land area of **3,981 plots**. **The road / causeway itself (held plots, the message once) is NOT shown in the
    game: no map of these settings has the case** - it needs a sea level / map where the shelf is 3+ plots wide
    around a small island (decision 30's own test case `makeIslands` in test_dt.py).
  - The thaw T1-T5 driven by column grants (as C3): T1 begins 27 (1,204 changes), T2 131 (579), T3 195 (1,581),
    T4 315 (1,299), T5 409 (431); T5 complete at turn 489. **Shelf Plain left 0, keptLeft 0** ("end of Act I: 0 shelf
    plots kept without a reason"), 346 plots drowned, 11 risen, **0 drownings next to a city**; held pulses: T1 23
    plots / areas rebuilt 2.04 s, T3 15 / 1.94 s, T4 29 / 1.87 s. 486 turns: mean 3.21 s, median 3.20, max 8.73.
  - Units: 67 _evacuate calls; the units on those plots were 8 NPC animals (P41 x2, P42 x6), all removed as decision
    10 / 31 say; no player unit stood on a held-path plot. Hostile pairs on one plot at the end: 9, all animal seats
    with each other (P40 / P41 / P42) - none involving a player or the barbarians.
  - **M2 test units were lost before their plots drowned** (placed at turn 3; the drownings come at the end of T1's
    89-turn pulse): ordinary play took them. Re-done as r13_M2 (units placed just before DT plays their plots).
  - C3+ record size (cPickle protocol 2 / 0): T0 177,840 / 209,295 bytes; mid-thaw (T2 pulse, walk 579) 206,949 /
    252,893 (+29 KB); after T5 184,648 / 218,315 (+6.8 KB, base 3,089, fx 25). Mid save `bench\saves\C2p_mid` (turn
    146, T2 pos 298/574), end save `C2p_end` (turn 489), end map `C2p_end_map.txt` (digest 1329678852).
- RUN r13_C3p STARTED 16:29:31: RELOAD of a copy of C2p_mid (turn 146, T2 mid-pulse), scn_mode=resume, drive to T5 as C2p3 -> end map against C2p3's
- r13_C3p (16:30-16:51, DONE, no HOOKERROR, PythonErr 0, peak 3,078 MB): a fresh copy of `C2p_mid` (turn 146, T2 pulse
  at 298/574) loaded and driven to T5 like C2p3. **C3+ first turn after a load mid-pulse (Giant Ice Age game): 4.12 s
  against 2.88 s for the same turn without the load (+1.2 s); "rules prepared in 0.05 s"** (the pulse's stored walk is
  used, S2); the turns after: 3.55 / 3.05 s against 3.14 / 3.22. 343 turns: mean 3.51 s.
  **C3+ save-load parity (S2):** the end maps (T5 complete at turn 489 in both) differ on 15 of 26,895 plots:
  - 2 plots at (69,89) / (69,90) are land in C2p3 and sea in C3p (and 4 sea plots beside them coast vs ocean
    terrain): C2p3's end of Act I gave "8 dry shelf plots a Plains baseline (doorstep 8)", C3p's "6 (doorstep 6)" -
    a city's doorstep (decision 21) that exists only in C2p3: the games diverge after the load as every two
    sessions do (21 cities at the end against 23; c2c-address-order-parity), and DT follows its own rules in each;
  - 9 plots flat vs hills / other land terrain (not water): ordinary play (Earthworks), not DT.
  So no DT-only difference was found; an exact replay is not possible with AI play (the two-fixed-games rule).
  T3 / T4 held 15 / 30 plots (C2p3: 15 / 29).
- RUN r13_C7a STARTED 16:53:09: inventory (types / keys / FD wonders / guide pages) + an FD story through DT's hook, on a copy of C0_w3 (Ice Age, turn 114)
- r13_C7a (DONE, "no story"): TYPES 193 of 193 exist, TEXT KEYS 323 of 323 resolve (all FD / YA / DX); three of my
  probes raised (CvEventTriggerInfo has no getEventArt, CyCity no getNumRealBuilding, getText wants str) - my
  scenario, fixed; DT's hook picked no FD story on 5 lane turns: P0 (AI for 114 turns) had had the T0 / T1 ones.
  The 54 EventArt files the trigger XML names exist under Assets (staged). RUN r13_C7b STARTED: same + column 9
  granted (T2's stories open).
- r13_C7b (DONE): **FD wonders in the Ice Age game (turn 114): 18 of 18 cities hold the Ice Age marker; Ohalo II
  buildable in 18 of 18 cities, Chauvet Cave in 1 of 1 with the tech** (the rest: tech not reached; Cantrer Gwaelod
  0 of 18 with the tech - another prereq, not checked). FD story: P0 had already had 7 of the 8 T0 / T1 stories (AI);
  with column 9 granted T2 began and on the lane turn 141 **DT's hook (storyCanDo) picked
  EVENTTRIGGER_HZ_FD_T2_FLOWER_OF_THE_COLD for P0**; my `pl.trigger()` left no popup in the save (an active player's
  popup is not in the save) - redone with initTriggeredData. Concept probe raised (getCivilopedia gives the TEXT).
- r13_C7c **GAME EXITED (crash) 1.7 s after the pedia jump to CONCEPT_HZ_DEEPTIME_ICE_AGE** (PythonDbg: "Pedia Jump ...
  Selected concept type CONCEPT_HZ_DEEPTIME_ICE_AGE ... Drawing Item list", then nothing; PythonErr 0 bytes; no
  dump). Not yet known whether the page or the pedia in a background autoplay game crashes: r13_C7d opens a core page
  (CONCEPT_NATURAL_WONDERS) the same way. Finish: saves 341/0 new, settings restored.
  **FINDING (DX): both guide pages are titled "Deep Time" in the game** - the texts "Deep Time: the Ice Age and the
  thaw" / "Deep Time: the long seasons" are cut at the colon (Civ4 reads ':' as the plural-form separator in a
  Description); the pedia list shows two items with the same name. Use a dash instead.
  Page texts: 6,139 / 6,836 characters in the game, no raw TXT_KEY.
- r13_C7d: the core page CONCEPT_NATURAL_WONDERS opened the same way: **the same crash** (GAME EXITED 141 s, after P16 of turn 115) - the pedia jump in a background AUTOPLAY game crashes the exe, not DT's page. r13_C7e: P0 human, autoplay off, then the three pages (core + two DT).
- r13_C7e (DONE): with P0 human and autoplay off, **the core page and BOTH DT guide pages open from the pedia** (CIVILOPEDIA_PAGE_CONCEPT_NEW 188 / 189; PythonDbg 'Selected concept type ...' for each, PythonErr 0 bytes, game closed normally); page texts have no raw TXT_KEY. Bench rule learned: never open the pedia while autoplay runs (C7c / C7d crashed). What the pages LOOK like: pictures OWED. RUN r13_C7f STARTED 17:20: the FD story through initTriggeredData.
- r13_C7f: DT's hook picked FLOWER_OF_THE_COLD again at turn 141, but **the engine refused it: initTriggeredData returned None** - the trigger needs iMinPopulation 2 and P0's one city had 1. NOTE for DT: storyCanDo's pacer picks among stories without the engine's own conditions (iMinPopulation 2-8 on 46 of 54 FD / YA triggers), so a lane turn can go to a story the engine then refuses and nothing fires that turn (review 7.2's kind of loss); small Ice Age empires (1-pop cities) lose most lane turns. r13_C7g: same with P0's capital raised to 3 pop for the test.
- r13_C7g: my scenario raised (CyCity.isNone) - but it showed the pacer's lost lanes: on lane turns 141 / 149 / 157 /
  165 the hook picked FLOWER_OF_THE_COLD, FLOWER, RYE_IN_THE_COLD, FLOWER for P0 and nothing fired.
- r13_C7h (DONE): **FD story popup fires through DT's hook**: turn 141 the hook picked
  EVENTTRIGGER_HZ_FD_T2_FLOWER_OF_THE_COLD; with P0's capital at 3 pop (test setup) initTriggeredData gave triggered
  data (city (55,68)); 3 s later the interface is focused (the popup waits) and the data is pending. Its picture
  name: the trigger XML's `Art/Event_Images/Horizons/hz_fd_flower_of_the_cold.dds` (exists; CvEventTriggerInfo has no
  Python getter, so the loaded value cannot be read) - what the popup shows is a picture (OWED).
- RUN r13_C7i STARTED 17:34: the save copy (STAGE): inventory + FD wonders (expect none) + a YA story (Living answered, column 33 granted)
- r13_C7i (DONE, the save copy, turn 1887): TYPES 193 / 193, KEYS 323 / 323 again; **FD wonders NOT buildable: 59
  cities, 0 with the Ice Age marker, 0 can construct any of the 10** (the techs are known to 26-59 of them). **YA story
  popup fires through DT's hook**: Living answered, column 33 granted; on lane turn 1893 the hook picked
  EVENTTRIGGER_HZ_YA_L2_REPELLER_OF_THE_AMORITES for P0, initTriggeredData gave data (city (35,88)), 3 s later the
  popup waits (interface focused, data pending). Turns 5.0-5.9 s. Saves C7_fd_story3 / C7_ya_story in bench\saves.
- r13_C5a (17:38-18:05, DONE, the save copy turn 1887, stage DT DM FD YA DX, every seat AI, PythonErr 0, peak 3,276 MB
  virtual, smallest largest-free block 748 MB):
  - Loads; DT activates at 1887 "ice 0, lead column 32, epoch L2, past L1,L2,W_THERA"; **turns 1887-1888: 0 plots
    changed** (nothing at activation). **The question: canAsk True once (turn 1889, ASK_AFTER 2), one answer call
    (EVENT_HZ_DT_LIVING, chosen by P0's autoplay AI)**, message "The world's climate in this game: Living."
  - Turn 1890: ONE column-33 tech (TECH_HZ_FISH_SALTING) -> "Forecast: The Bronze Age Crisis will begin in 24 turns."
    -> **L3 began 1914** (123 changes, 3 per turn), short state, its return ~L3 at 1986. The AI reached column 38 BY
    ITSELF (lead 36 at ~1928, 38 at ~1976): **L4 "The Roman Optimum" forecast 1976, began 2000** (402 changes; the ~L3
    return was "overtaken after 42 of 123 items"); my column-38 grant came after (2040).
  - **478 plots changed in 167 turns: 0 improved plots, 0 city plots, 0 city neighbours turned water** (all were
    terrain steps: grassland -> plains -> scrub and back; no plot type change).
  - Seconds per turn: first turn after load 8.19 s, first 10 turns mean 6.33, all 167 turns 6.84, the 10 turns after
    L4 7.23 (the no-stage baseline is run after C7's stage removal).
  - Forecast texts of Act II carry no plot count; the Ice Age forecasts (C2p3) say "The sea will take 1 plot ..." -
    the singular form is in.
  - Mid save `bench\saves\C5_mid` (turn 1932, L3 pulse 63/123).
- RUN r13_C3s STARTED 18:03: RELOAD a copy of C5_mid (the player's game mid-L3-pulse), 3 turns: first-turn time + 'rules prepared'
- r13_C3s (DONE, PythonErr 0): a fresh copy of `C5_mid` (the player's game, turn 1932, L3 pulse 63/123) loaded.
  **C3+ first turn after a load mid-pulse on the player's save: 8.58 s against 7.28 s for the same turn without the
  load (+1.3 s); "rules prepared in 0.25 s".** The next turns 5.3-6.6 s (uninterrupted 6.6-8.0). The pulse goes on
  from its stored walk: the plots changed after the load are the same plots, in the same order, as in C5a (5 steps
  compared, 15 plots, none repeated, none skipped); 0 bad plots; the question did not come again (ans 0 kept).
- RUN r13_C5s STARTED 18:08: the save copy answered STILL at load, the same grants (33 at +3, 38 at +33), 60 turns, every plot change counted
- r13_C5s (DONE, PythonErr 0): the save copy, **answered Still at load** ("The world's climate in this game: Still.",
  record ans 2); column 33 granted 1890, column 38 granted 1920: **0 plots changed in 47 turns, no forecast, no state
  begun (ep L2 to the end), the question never asked** (canAsk never True).
- RUN r13_C4a STARTED 18:15: A5's command unchanged (Giant Snail 18 civs Chieftain, the player's options) with the stage ON (Ice Age default map), scn_until=300, a save every 50 turns into bench\saves\C4, the census + NPC units per 50 turns
- r13_C4a (18:12-18:36, DONE by itself at turn 300 = scn_until; PythonErr 0; peak 3,101 MB, free block >= 922 MB): A5's
  command with the stage on - **the Ice Age world** (DT "Ice Age map: 3161 stored plots", the question answered Living
  turn 2 by autoplay). The AI reached column 6 itself: **T1 forecast and begun at turn 177** (1,503 changes; "21 held
  plots, areas rebuilt 1.89 s"; "3 water plots put back to the rules' terrain"). So: glacial turns 0-176, thaw after.
  Per 50 turns, glacial (C4a) against Holocene (A5a, same command without the stage; maps differ):

  | turn | civs C4 / A5 | cities | pop | techs min/med/max C4 | A5 | NPC units C4 / A5 | s per turn C4 / A5 |
  |---|---|---|---|---|---|---|---|
  | 50 | 18 / 18 | 18 / 18 | 18 / 18 | 3/4/5 | 2/3/4 | 407 / 401 | 1.60 / 2.18 |
  | 100 | 17 / 18 | 17 / 18 | 17 / 18 | 7/7/9 | 5/6/8 | 645 / 698 | 1.92 / 2.43 |
  | 150 | 17 / 18 | 17 / 18 | 17 / 18 | 10/12/14 | 8/10/12 | 782 / 840 | 1.93 / 3.17 |
  | 200 | 17 / 18 | 17 / 18 | 17 / 18 | 13/14/17 | 11/12/14 | 873 / 964 | 2.65 / 3.13 |
  | 250 | 17 / 18 | 17 / 18 | 17 / 18 | 15/17/20 | 13/14/17 | 1,007 / 1,018 | 3.35 / 5.65 |
  | 300 | 17 / 18 | 17 / 18 | 17 / 18 | 17/20/24 | 14/17/21 | 1,087 / 1,042 | 3.00 / 7.21 |

  (NPC units in C4 counted directly per NPC seat; in A5 as all units minus the civs' units - the two counts agree at
  C4's T300.) **One civ died: DEATH turn 59, Netherlands** - an ADDED civ (my scenario's freePlot start at (122,98),
  found value 750; it had 0 units at T50 and its 1-pop city was gone at turn 58); A5 had no death in 400 turns. Not
  DT's capital rule (that rule covers the map script's starts, which all lived). Cities stay at 1 per civ in BOTH
  games (Snail, Chieftain - the baseline's own pattern). The run did not end by itself before its limit; no silent end.
  The glacial game is not slower: its turns were faster than the Holocene baseline at every mark. Saves every 50
  turns in `bench\saves\C4\` (named A5_T<turn> by the scenario).
- RUN r13_M2a STARTED 18:34: review M2 / decision 31 in the game, copy of C0_w3: column 9 -> T2; test units placed just before DT plays their plots
- r13_M2a STOPPED by me at turn ~179: T2 ('The Cold Returns', 660 changes) has no pair of neighbouring land plots that drown (the sea falls in T2). Driver stopped, finish: no game, saves 341 / 0 new. RUN r13_M2b: the same, column 12 granted when T2 is over, the test on T3's pulse.
- r13_M2b (DONE, PythonErr 0): T3 "Dawn of the Holocene" (1,696 changes) from turn 204; turn 314 (pos 1600) a P0
  gatherer on (107,118) and a barbarian clubman on (108,117) - two neighbouring plots DT drowns at items 1613 / 1612 -
  and a barbarian stack of 3 on (107,117). Next turn: the gatherer LOST, the barbarian MOVED 1 onto its stack's plot,
  2 of the 3 stack units LOST, one MOVED 1 to (106,117); a P0 unit on a cut-list plot (73,62) MOVED 1 (74,61). These
  main-path drownings go through the engine's reshape (hzMoveUnitsOff = jumpToNearestValidPlot, delayed kill when no
  plot), not DT's _evacuate (its 9 calls had no units on them); **the run could not tell a capture / combat from a
  removal** - r13_M2c repeats it with unitKilled / unitLost / combatResult events and a check at P0's turn start.
  No hostile pair with a player or the barbarians on one plot was ever seen (the per-turn whole-map scan).
- r13_M2c (DONE, PythonErr 0; same game, same picks, now with unitKilled / unitLost / combatResult events): **ordinary
  play took every test unit BEFORE DT reached their plots** (the plots were still land at P0's turn start 315-317 and
  drowned only between 317 and 318): turn 315 a barbarian stack clubman attacked and killed the P0 gatherer (it had
  walked to (106,117) under autoplay), and a wolverine (P40, an animal) killed all four barbarians on turns 315-316.
  So the in-turn timing cannot isolate decision 31 with live units - r13_M2d does it directly in one Python call.
- r13_M2d (DONE, PythonErr 0; copy of C0_w3, turn 114; all in one Python call at load, no turn in between):
  - **DT's own ladder (_evacuate + setPlotType, the held path):** P0 gatherer on (77,33) and a barbarian on the
    neighbouring (78,33), a barbarian stack of 3 beside: both plots drowned; **the gatherer went to (80,37), the
    barbarian to (81,37) - 4 plots each, different plots, nobody captured, no hostile pair on one plot**; the stack
    (its plot dry) untouched. OK against decision 31 / review M2.
  - **The engine's path (CyPlot.reshape = what DT's pulse uses for every plot that needs no area rebuild):** a P0
    gatherer on (72,33) beside a barbarian stack: reshape True, **the gatherer jumped to (55,66) - 33 plots away,
    beside P0's only city (55,68)** - while legal land was 4 plots away (DT's ladder found it next door). B's reshape
    was refused (it would then need an area rebuild; DT holds such plots for the pulse end) and its barbarian stayed.
  - **Spit:** (100,47) made a one-plot island (3 land neighbours drowned first), a P0 clubman on it, reshape True:
    **the clubman went to (56,68) - 44 plots away, again beside P0's city.** No capture, no hostile share (the only
    pairs on the map were the animal seats' own, P40-P42, there before the test).
  - So decision 31's ladder (nearest legal plot first, then the owner's city; a far move told to the owner) holds on
    DT's held path only; **on the main path the engine's jumpToNearestValidPlot sends a player's unit to its own city
    area** (33-44 plots here) and DT tells nobody (_tellMoved is called only from _evacuate). For DT's engineer:
    run units through _evacuate before reshape on the main path too, or accept and document it. Decision 31's last
    step (a player's unit with no legal plot and no city) was NOT seen in any run (its PythonDbg line never came;
    every test unit had a legal plot).
- STAGE OFF 19:17 (C7): test_stage.py remove = '123 files removed, 3 changed mod files byte-identical to before the test install'; status 'no test install in place'. RUN r13_C5b: the save copy WITHOUT the stage, 10 turns (the baseline for C5's timing).
- r13_C5b (DONE, no stage, PythonErr 0): the save copy, 10 turns: DT module absent, 0 plots changed. **Timing, the
  player's save: first turn after load 7.56 s without DT against 8.19 s (Living) / 7.94 s (Still) with DT; first 10
  turns 5.65 s without against 6.33 s (Living, forecast running, no pulse yet) / 5.95 s (Still)** - DT costs about
  0.3-0.7 s per turn here before any pulse (single runs, PC noise ~1 s); during L3's pulse (3 changes a turn) the
  turns were 6.6-8.2 s, after L4 7.2 s.
- C6 (pictures): OWED - no "pictures" decision. Owed: the held-plot overlay colour, the two guide pages as drawn, the
  FD / YA popup pictures, the FD wonders' splashes.
- **C7 RESTORED 19:22:** stage off (above); **fingerprint `fp_after_C7.json` against `fp_before_C4.json`: added 0,
  removed 0, changed 0, unchanged 9,245**; `integrate.py check` exit 0; dllswap `in use: rebuilt15b`; no game
  process; bench not dirty; saves 341 files / 0 new / 2 changed / 10 missing (the standing baseline).
  Saves kept in `HZ\bench\saves`: C0_w1 / C0_w2 / C0_w3 (one per C0 world), C2p_mid, **C2p_end** (the C2+ end save,
  turn 489) + C2p_end_map.txt, C3p_end_map.txt, C5_mid, C7_fd_story3, C7_ya_story, C4\A5_T000-T300 (7).

## Stage R2 - rebuilt16-rc3 (coordinator's go after C7; ENGINE_BUILD_R16.md sections 9-10 and "Review" read: every rc2 must-fix CLOSED in rc3)

- 19:3x `content\r13\engine\dll\rebuilt16-rc3` copied to `HZ\engine\dll\rebuilt16-rc3\` (DLL sha1 dfdc436ff5e3 = paper
  10.5); `verify_dll.py ... steps=iface` PASS (1302 = 1302), "ALL CHECKS PASSED", rebuilt15b back. No test stage.
  Fingerprint before: `runs\fp_before_R2.json` (--art).
- RUN r13_R2Xa STARTED 19:25 (R2a): rc3, fresh copy of newest, 150 turns, every seat on autoplay, as r13_R1c (+ a per-turn QOSQO line: owner, defenders on (103,101))
- r13_R2Xa (rc3, 19:25-19:55, DONE, PythonErr 0, peak 3,324 MB / free block >= 717 MB): census T1887/1937/1987/2037 (new-city
  turns): Inca 1/2/2/2 (1936), Japan 1/2/3/4, France 2/3/3/4, Jivaro 1/2/3/4, Celtia 4/5/5/8, Zululand 1/1/2/3, Ottomans
  1/2/2/3, Siam 4/4/5/6, Egypt 2/3/4/5, Nubia 1/2/2/2, Hungary 1/1/3/3, Gran Colombia 1/1/2/3, Carthage 3/4/4/4 (Thapsus
  T1904); Maya, Netherlands, Tibet, Mongolia 1/1/1/1. **AI majors: 27 new cities in 150 turns (rc1 24, 15b 6)**, 13 of 17
  AIs grew. **No city changed hands, no AI lost a city** (census never falls; no "acquires city" line; 15b R1b: none either;
  rc1 R1c: Tibet's Lhasa to the human seat's autoplay, Qosqo to barbarians ~T2008). **Qosqo stood all 150 turns** (Inca
  never below its count). Seconds per turn mean 11.00 / median 10.52 / max 19.06 (rc1 9.74 / 9.70, 15b 13.44 / 10.73).
  - r16 lines: R1 55, "early settler" 22, R2 7, R3 26, **R4 4** (Yax Mutal for Maya settler 253958, Kyoto, Istanbul, Meroe:
    each ONCE per settler id), "stays: its city is in danger" 1, "no site with a safe way: waits" 3, "no site: retreats"
    0, ContractBroker "not lent" 261 lines = 253 distinct (unit, settler, reason), max 2 per key; "refused unit(s)
    assessed again" 142. **The Maya settler 253958: 2 R2 lines (rc1: 94)** - "waited 61 turns, unescorted ... no site
    with a safe way: waits" (stays in Yax Mutal), R4 then trained it a Stone Axeman; no escort ever joined it (no loan
    line to 253958) and it founded nothing (Maya 1/1/1/1).
  - **Lending (224 loans to a settler):** the floating-defender criterion as written ("the lending city must not ask for
    floating defenders on t+1 / t+2") is met by 96 loans and missed by 128 - but the cities that miss it ask on most
    turns anyway: Qosqo asked on 90 of 152 turns, kwaBulawayo 94 / 152; after their loans 55 / 80 and 46 / 75 (about
    the same rate). And 211 of the 224 loans were of units 1-2 plots OUTSIDE the city (field units), 13 from the city
    plot. **Churn:** the same unit was lent to the same settler again and again (60 pairs, up to 8 times); three
    settlers took 40-45 loans each (Zululand 401449, Inca 409637, 450603) - escorts keep joining and leaving a waiting
    settler. The criterion cannot decide M1 from these logs; r13_R2Xa2 re-runs it with each gated city's garrison
    (own defenders on the city plot) logged every turn.
- r13_R2Xc1 / R2Xc2 (cross-loads): rc3 loaded a fresh copy of newest (START LOAD turn 1887, 59 cities) and wrote
  `bench\saves\R3\R2Xc_rc3` in the load event: 0 popups (no recalculation question); rebuilt15b loaded that rc3 save
  (same START LOAD line) and wrote `R2Xc_15b`: 0 popups. **R2c PASS both ways.**
- RUN r13_R2Xa2 STARTED 20:0x: rc3, R2a again with every gated AI city's garrison (own defenders on the city plot) logged at each turn start
- STOPPED r13_R2Xa2 at turn ~1937 by me: my garrison probe called CyUnit.canDefend (not exposed) and raised every turn (the census / end logic in the same call never ran). Driver stopped, finish: no game, saves 341 / 0 new. Fixed (land unit with combat > 0, not an animal); RUN r13_R2Xa3 STARTED 20:16.
- r13_R2Xa3 (rc3, 20:2x-21:1x, DONE, PythonErr 0, peak 3,322 MB): **the SAME game as R2Xa** - the per-turn state line
  (players, cities, units, population, gold, score) identical on all 150 turns, census and every r16 / broker count
  identical - now with each gated AI city's garrison (own land units with combat > 0 on the city plot) at every turn
  start:
  - **213 loans with the lending city watched on t+1 / t+2: its garrison was never 0 (0 of 213).** No gated AI city
    had 0 defenders at ANY turn start in 150 turns (19-26 cities watched per turn).
  - **Qosqo: garrison 15-18 at T1887-1935, then 7-12 to T2037 (minimum 7); it stood, Inca all along.**
  - So M1 holds in the game; the floating-defender lines of R2Xa are those cities' usual requests (Qosqo asks on 59 %
    of all turns), not an emptied city. Turn time 17.1 s mean here against 11.0 s in R2Xa for the identical game: PC
    load, not the build (timings only valid back to back).
- r13_R2Xb (rc3, NEW small C2C_Sol, every seat AI, 60 turns, DONE, PythonErr 0): **the SAME game as rebuilt15b's r13_R2b
  - the per-turn state line identical on 60 of 60 turns**; 6 majors, 6 cities at T60, no CANTRAIN, 0 "Horizons r16"
  lines. Turns 2.67 s mean against 1.19 s (15b, earlier today): the PC is busier now (the identical R2Xa / R2Xa3 pair
  shows 11.0 against 17.1 s) - not the build. R2b PASS.
- RUN r13_R2Xd STARTED 21:09 (R2d, the human-seat gate): rc3, a copy of A5_T400 (Giant Snail, 18 civs, seat 0 a HUMAN seat with 1 city, prehistoric), seat 0 NOT on autoplay (bench endturn + turncomplete + autoresearch + autoproduction, AI diplomacy screens closed, random events off in memory), 15 turns
- r13_R2Xd (STOPPED by me after 14 turns, T400-414): seat 0 "isHuman 1 isHumanDisabled 0 cities 1 era PREHISTORIC", not on
  autoplay; 0 "Horizons r16" lines in BBAI / ContractBroker - for EVERY seat, so it shows nothing: in A5_T400 no AI can
  train a settler yet. At turn 415 the bench's forced End Turn did not end the human turn (state END_TURN_GO for 4+ min,
  no stall save); driver stopped, finish: no game, saves 341 / 0 new. RUN r13_R2Xd2 STARTED: the same plus, at the load,
  the techs of every settler-kind unit granted to every major and one settler-kind unit put in every major capital
  (seat 0's too), 12 turns.
- STOPPED r13_R2Xd2 at the load by me: the granted techs included the air settler's (Jet Propulsion, Planetary Manufacturing ...) and put every major in the NANOTECH era, outside the gate (era <= 2). finish: no game, saves 341 / 0 new. Fixed (prehistoric techs only); RUN r13_R2Xd3 STARTED 21:21.
- r13_R2Xd3 / R2Xd4 (rc3, prehistoric techs only: Tribalism, every major can train UNIT_TRIBE; a Tribe put in every
  capital, seat 0's too; seat 0 "isHuman 1 ... era 0 PREHISTORIC", not on autoplay): both held at seat 0's turn 402 -
  the stall save R2Xd_stall shows why: player 0 holds ONE popup, EVENT EVENTTRIGGER_BREAKTHROUGH (turn 402), a core
  random event, with NO_EVENTS set in memory at the start. Turns 400-401: **16 "(Horizons r16 R3)" escort requests,
  one per AI seat with a planted Tribe (P1-P17 but P11), 0 for seat 0's Tribe 40964; 0 R1 / R2 / R4 lines for anyone.**
  Finish after each: no game, saves 341 / 0 new. RUN r13_R2Xd5: NO_EVENTS checked and set again every turn.
- r13_R2Xd5 (rc3, DONE, 12 turns T400-412, PythonErr 0): NO_EVENTS set at the load was OFF again at T400's turn start
  (something resets it after onStart; set again each turn it held and no popup came). **R2d: seat 0 (isHuman 1, not on
  autoplay, 1 city, PREHISTORIC, a Tribe in Rome all 12 turns) - 0 "(Horizons r16" lines; the same setup in every AI:
  16 R3 escort requests (P1-P17 but P11) and 6 R4 lines (Uppsalir, Kyoto, Honolulu, Yax Mutal, Amsterdam, Krakow, once
  each).** Not shown: R1 for the human seat - no seat logged R1 in these 12 turns, and Rome built Counting Sticks all
  along (its production choice never came up).
- **R4 item 5 (paper 10.4), R2Xa: met for 2 of 4.** Kyoto's 778271 and Istanbul's 434180 got escorts (6 loans each) and
  founded. Maya 253958 and Nubia 163845 did NOT: no "satisfied", no "not lent" line for them. Each waits in its own city
  plot (78,107) / (121,90). The R4 unit and the other units that answer there log "found work at <that plot> [to join
  -1]" (Stone Axeman 253957 at Yax Mutal; Atlatlists 163840, 172035 and Slingers 57354 / 57355 at Meroe) - a city
  defence job, not the escort. The settler then asks for an escort with group strength 0 every turn (Maya: 112 lines
  to T2037). Maya stays at 1 city all game, Nubia at 2. Same state as under 15b, so not a regression; open for r13-eng.
- **Restored (21:5x):** no game, bench not dirty, saves 341 / 0 new after every run; engine rebuilt15b (sha1
  6e189f3f0a7f); no test install; fingerprint fp_after_R2 against fp_before_R2: 0 added / 0 removed / 0 changed (only
  the DLL's time differs - same size, swapped back); integrate check exit 0; HorizonsDev hidden; C: 171 GB free.
- **VERDICT R2: YES - install rebuilt16-rc3 as rebuilt16.** 27 new AI cities in 150 turns (rc1 24, 15b 6); no city or
  capital lost (Qosqo holds 7-18 defenders and stands); M1 holds (213 watched loans, garrison never 0); R2b identical
  to 15b; cross-loads clean both ways; human seat off for R3 / R4. Open, not blocking: the two in-city settlers of item 5
  above, and the escort churn (the same unit lent to the same settler up to 8 times; three settlers took 40-45 loans).

## Stage C8 - decision 34 re-test (r13-bench, 2026-12-05 22:xx; engine rebuilt15b; fingerprint `runs\fp_before_C8.json`)

- r13_C8d0 (C8d BEFORE the stage, the installed game, a copy of newest): getDescription returns the INSTALLED names cut
  at the ':' - EVENT_HZ_AGE_ANCIENT_1 'Trust the field and the granary' (31 characters, the rest gone); CONCEPT_HZ_DV_VOYAGE
  'Destiny'; CONCEPT_HZ_WORLDWRIGHT_WORLDS 'Worldwright 8 - New worlds'; CONCEPT_HZ_ORBITAL_DISTRICTS 'Orbital 3 -
  Districts'; VOTE_HZ_CHARTER_NAVIGATION 'Charter of Sol, Article 1'. (DT / FD types absent without the stage.)
- r13_C8c0 (no stage, back to back with C8c1): the save copy, mode base, 10 turns: **first 10 turns 11.77 s** (r13_C5b
  at 19:17: 5.65 s - the PC is about twice as busy now; only the back-to-back pair counts).
- STAGE IN: `test_stage.py install DT DM FD YA DX CF` = 123 files + 20 installed files over-installed (CF), 3 mod files
  patched, map script v4. RUN r13_C8c1: the save copy, Living, 10 turns (= r13_C5a's first 10).
- r13_C8c1 (stage, Living, back to back after C8c0, PythonErr 0, 0 plots changed, question answered turn 1889):
  **first 10 turns 13.54 s against 11.77 s without the stage (+1.8 s); turns 2-10 12.82 against 11.42 (+1.4 s)** -
  first turn 19.96 (DT's session start). Still over +0.3 s: C8c2 (DT DM DX only) and a second no-stage run follow.
- **r13_C8d1 (C8d WITH the stage, a copy of newest): no ':' cut anywhere** - the three answers in full ('Living - the
  climate shapes the land through all the ages', 'Gentle - forecasts and stories, but the land stays as it is', 'Still -
  after the thaw the climate does nothing'); all 13 DT markers ('Ice Age world', 'Drowned land', 'Epoch - The Roman
  Optimum', 'Remembered - The Year Without a Summer' ...); FD option 'Read the tracks - who passed, and when.'; guide
  titles 'Deep Time - the Ice Age and the thaw', 'Deep Time - the long seasons'; CF: 'Trust the field and the granary -
  +1 health in every city.', 'Destiny - the Voyage', 'Worldwright 8 - New worlds (Mars, the Moon, Venus)', 'Orbital 3 -
  Districts (People Are the Resource)', 'Charter of Sol, Article 1 - Freedom of Navigation (Open Borders between all
  members)'. **C8d PASS.**
- r13_C8a .. C8a5 (copies of C0_w3, turn 114, ONE Python call at load, P0 human with autoplay off; every drowning
  through `HzDeepTime._apply(rec, P, item, None, bHeld)` - the function the pulse calls - with items built like the
  walk's; `_tellFar()` after, as the pulse does; DT's `_message` counted in memory):
  - **NEAR (main path): the P0 gatherer on (72,33) - the plot where the engine's reshape threw a gatherer 33 plots to
    its city in r13_M2d - went 5 plots to (72,38), open land, NOT its city**; no message (5 is not over 6). Its
    barbarian neighbour's plot needed an area rebuild after (_apply 2 = held for the pulse end): stays.
  - **FAR (main path): two P0 clubmen (two groups: CyUnit has no joinGroup) on (101,83), every other land plot within 6
    held by units of a seat at war with P0: both went 7 plots to (105,76), and P0 was told ONCE PER GROUP (2 messages
    for 2 groups: "The land under your Clubman changed: it was moved to the nearest place it may go.", arrow at
    (105,76)).** Runs C8a-C8a4 showed that in this save NOBODY is at war with P0 (barbarians, animals and AIs - Python
    isAtWar False), so a plot with a barbarian is legal and DT put the group beside it; C8a5 had P0 declare war on P1
    (a test copy) and used P1's units as blockers.
  - **SPIT: a one-plot island (100,47) with a P0 clubman: the main path took it (_apply 1, no area rebuild): the
    clubman went 2 plots to (98,45)** (r13_M2d: 44 plots to its city).
  - Hostile pairs on one plot: none DT made in any run. C8a5 shows one new pair, (55,68) P0 + P49 - P0's own city with
    a P49 (NPC) unit already standing in it, made hostile by my war declaration, not by a move.
  - Not shown: the cumulative count of S-D34-1 (one unit moved twice in a turn, 4 + 4 plots -> told once) - the runs
    moved each unit once. The last ladder step (no legal plot on the whole map -> the owner's city; an NPC unit with
    neither removed) was NOT made: DT searches the whole map, and no test copy can close every plot.
- RUN r13_C8b STARTED: a copy of C0_w1 (Ice Age world 1, turn 3, 1-pop cities), every seat AI, 60 turns, storyCanDo
  wrapped in memory (pacer pick per player and turn) + fired DT stories per turn (isTriggerFired).
- r13_C8b (STOPPED by me at turn 4, 4 min without progress: the load's autoplay setting for P0 ran out - my scenario did
  not re-set it at P0's turn start as r13_C5 does; finish: no game, saves 341 / 0 new). Fixed.
- r13_C8b2 (DONE, PythonErr 0; a copy of C0_w1, Ice Age T0, turns 3-62, 17 majors, every city size 1 on every lane
  turn): **68 lane turns came with a story due (4 per player: turns 5 / 13 / 21 / 29-37), the pacer picked one on all
  68 and the engine fired all 68 as picked; 0 picks lost, 0 stories fired without a pick.** Each player had the four
  T0 stories (Lakes of Willandra, Footprints by Lake Otero, Those Who Waited, Cave above the Far Shore), then nothing
  was left. But all four T0 stories need population 1 only, so this world cannot show the fix (a story the engine
  refuses for population). RUN r13_C8b3: a copy of C0_w3 with column 9 granted (T2, as r13_C7f where
  FLOWER_OF_THE_COLD, population 2, was refused), 60 turns.
- r13_C8b3 (DONE, PythonErr 0; a copy of C0_w3, column 9 granted at turn 114 -> T2; turns 114-174, 18 majors, every
  city size 1): T2's four stories all need population 2+ (the pacer's table: T0 / T1 4 stories each with minimum 1,
  every other state's stories minimum 2+). **90 player lane turns came with a T2 story due (turns 141 / 149 / 157 / 165
  / 173), the pacer picked NONE (every one would be refused for population), 0 fired, 0 picks the engine refused.**
  Before the fix (r13_C7f / C7g) the pacer picked FLOWER_OF_THE_COLD and the engine refused it on every lane.
  **C8b PASS: no lane lost to a refused story; with small cities every story that can fire did (C8b2: 68 of 68).**
- STAGE switched for C8c2: remove (123 files, the 3 changed mod files byte-identical) and `install DT DM DX`
  (17 files, 3 mod files patched). RUN r13_C8c2: the save copy, Living, 10 turns, without FD / YA (no story triggers).
- r13_C8c2 (DT DM DX only, Living, 10 turns, PythonErr 0): first 10 turns 13.51 s (turns 2-10 13.14). Stage removed
  (17 files, 3 mod files checked); r13_C8c3 (no stage, base, 10 turns): **16.13 s** (turns 2-10 15.91).
  **C8c, the four back-to-back runs of the same 10 turns: no stage 11.77 -> full stage 13.54 -> DT DM DX 13.51 -> no
  stage 16.13.** The two no-stage runs differ by 4.4 s, so the PC's load swamps a 0.3 s effect tonight. With and
  without FD / YA are equal (13.54 / 13.51): the 54 story triggers cost nothing this run can see. DT's cost cannot be
  separated from the noise (stage mean 13.5 against no-stage mean 13.95). The first turn after the load is 17-20 s
  with or without the stage.
- **C8 RESTORED 23:3x:** no test install; fingerprint fp_after_C8 against fp_before_C8: added 0 / removed 0 / changed 0
  / unchanged 9,245; integrate check exit 0; engine rebuilt15b (sha1 6e189f3f0a7f); no game; bench not dirty; saves
  341 / 0 new after every run; C: 170 GB free. Pictures still OWED (no "pictures" decision).

## Stage D - smoke on the INSTALLED game (r13-bench, 2026-12-06 01:3x; no test stage, engine rebuilt16)

- Checks first: test_stage "no test install in place"; integrate check exit 0; dllswap "in use: rebuilt16 (sha1
  dfdc436ff5e3)"; no game; bench not dirty; HorizonsDev Hidden. Fingerprint `runs\fp_before_D.json` against
  `tools\fingerprint_after_install_r13.json`: 0 / 0 / 0 (9,366 files).
- **D1 r13_D1 (a copy of newest loaded, DONE): clean.** PythonErr 0 bytes; xml.log 0 error / fail / missing lines;
  Xml_MissingTypes.log NOT written by this load (its file is from 21:52, C8d0 - my own reads of DT types without the
  stage). Names from the installed module, as C8d1: the three answers, 13 DT markers, FD option, both guide titles and
  the five CF names in full, no ':' cut.
- RUN r13_D3 STARTED (a fresh copy of newest, mode living = r13_C5a's first 10 turns).
- **D3 r13_D3 (a fresh copy of newest, every seat AI, 10 turns, DONE, PythonErr 0): the climate question came ONCE
  (turn 1889, player 0) and was answered Living by autoplay (record ans 0); 0 plots changed at activation and in all
  10 turns (ep / ph L2); the column-33 grant at 1890 gave "Forecast: The Bronze Age Crisis will begin in 24 turns.".
  First turn 15.10 s, 10-turn mean 10.42 s (tonight's no-stage runs: 11.77 / 16.13 - in the noise).**
  r13_D3b (a copy of newest loaded, saved in the load event, popcount): **the load DOES ask the recalculation question
  - player 0 holds 1 popup, MODIFIER_RECALCULATION** (the XML changed with the install, as after earlier rounds); under
  autoplay it did not hold D3's turns. The player will see it once on the first load.
- RUN r13_D2 STARTED: RIVALS (Giant C2C_Sol, Snail, the player's options and ini incl. SEALEVEL_VERY_LOW, Chieftain
  human seat on autoplay, 18 civs), scenario r13_D2_world.py (= C0_world + BBAI logging + question / stories), 40
  turns, save bench\saves\D\D2_T40.
- **D2 r13_D2 (DONE, 40 turns, PythonErr 0, peak 3,058 MB):** Ice Age map made ("g_dtSummary (3161, 3161)", record
  base 3161 stored plots; ICE 22.1 % of Earth land, Shelf Plain 137, none on hill / peak / bonus); 18 starts, 0 bad,
  map script fallbacks 0; **question asked ONCE (turn 2, player 0), answered Living**; capitals at T40: 17 of 18 with
  20-24 of 24 non-cold plots in rings 1-2, **lone Shelf Plain beside a capital 0**; the one low figure is Maya - a civ
  MY scenario added at (89,61) (non-cold 14/24) whose AI then founded 2 plots away on taiga (91,60): non-cold 10/24.
  **Stories: all four T0 stories fired for all 18 majors by T40** (Lakes of Willandra, Footprints by Lake Otero, Those
  Who Waited, Cave above the Far Shore); T0 all 40 turns (lead column 3, no T1 forecast). Turns mean 2.39 s, max 8.85.
  "(Horizons r16" lines: 0 for every seat, the human seat included (BBAI logged; in 40 turns no gated case came - only
  the 18 starting settlers founded).
- **D2 reload r13_D2r (a copy of D2_T40, 5 turns, DONE, PythonErr 0): the same state** - START LOAD turn 40, 18 cities,
  401 units (= T39's line); record identical (v=1 ice=1 base=3161 ep / ph T0 ans 0 lead 3), census identical (ICE 945,
  Shelf Plain 137 ...), the four stories still fired for 18, the question NOT asked again; after 5 turns the record
  and census unchanged; turns 2.6-3.8 s.
- **D5 RESTORED 02:0x:** no game; bench not dirty; saves 341 / 0 new after every run; fingerprint fp_after_D against
  tools\fingerprint_after_install_r13.json: **added 0 / removed 0 / changed 0 / unchanged 9,366**; integrate check exit
  0; engine rebuilt16 (dfdc436ff5e3); no test install. Kept: bench\saves\D\D2_T40, bench\saves\R3\D3b_installed.
  **Stage D: CLEAN**, with one note for the player: the first load of their game asks the recalculation question.

## Stage P - pictures (2026-12-06, r13-bench) - NOT STARTED: a foreign game runs

- 08:2x: first check found no Civ4 process; I prepared `bench\go13.ps1 -Kind PIC` (go12's PIC recipe: front / wake,
  no bgguard, `bench\input13.py` = r12's guarded hover / keys with results into `content\r13\bench\runs`), the
  scenario `bench\scenarios\r13_P_A.py` + `r13_P_lib.py` (P2 / P3 / P4 / pedia pages, question popup last; py24 OK).
- 08:27:19: launch of r13_PA REFUSED by go13 (`runs\r13_PA.refused`: "a game is running - nothing started").
  The game is NOT mine: round 14's bench runs `content\r14\bench\go14.ps1 -Run r17_T11s -Kind STAGE` (started
  08:23:14, scenario r14_T11_save.py, timeout 2400 s), and `engine\dllswap.py status` says **in use: rebuilt17
  (sha1 0c6e281e9dce)** - not rebuilt16. A DLL build (`HorizonsStore\engine\c2cbuild18`) runs too. I touched none of
  it: no game started, no file of theirs changed, no save touched. Stage P waits for an idle bench with rebuilt16.

## Stage P - pictures DONE (2026-12-06 09:22-10:38, r13-bench; window opened by the lead at 09:25)

- Before: no Civ4, engine rebuilt16 (dfdc436ff5e3), no test stage, own fingerprint `bench\runs\fp_before_P.json`
  (10,247 files - round 14 is installed). Launcher `go13.ps1 -Kind PIC` (front / wake, input13.py), scenarios
  `r13_P_lib.py`, `r13_P_A.py`, `r13_P_B.py`, `r13_P_C.py`, `r13_P_7.py`, `r13_P_6.py` (py24 OK).
- Runs (bench\out): r13_PA (my scenario raised: CyCity has no isNone), r13_PA2 + r13_PB (copies of D2_T40, P2 / P3 /
  P4 / pedia), r13_PCm / PCe / PCb (copies of C2p_mid / C2p_end / C0_w2, P4 pulse + P5 region Seoul (66,64)), r13_P7
  (a fresh copy of newest: the recalculation question answered Yes by ONE guarded click11 click, the YA popup scrolled
  by one click and answered by one click - all into the bench's own window), r13_P6m / P6m2 (killed: autoplay ran out /
  never began, research popup held the turn; `bench.py finish` each time), r13_P6m3-m5 (initCity tests), r13_P6h2 (high
  sea: no small final island), r13_P6m6 (medium sea: real founding, road held).
- All bench saves written before round 14 (D2_T40, C0_w2, C2p_mid, C2p_end) loaded cleanly on the round-14 game; the
  player's newest copy asked the recalculation question (as in D3b).
- Pictures: `content\r13\pictures\game\` (52 PNG) + `INDEX.md` (caption + what looks wrong per picture).
- P6 facts: in no run did a land road arise by itself; at turn 0 none can (start plots stand on >= 40 final plots).
  A real founding on the 12-plot island (49,53) held 2 shelf plots at once + roadMsg; the message line was not seen on
  screen. initCity founds without the cityBuilt event (no marker, no road) - a bench trap, not a DT bug.
- P8 restore 10:38: no game; engine rebuilt16 (dfdc436ff5e3); no test install; integrate check exit 0; fingerprint
  fp_before_P -> fp_after_P: added 0, removed 0, changed 0 (10,247); every run's save check "341 files, 0 new, 2
  changed, 10 missing" (the bench's own manifest; unchanged since Stage D); the player's saves untouched.
