# Round 17 "Mosaic" - bench record (bench owner `r17-bench`, from 2026-12-19 ~22:30)

Written as I go. Every run has a "RUN <name> STARTED" line before it and a "RESTORED" line after the block (checked: no
game process, `bench.py finish` / status not dirty, `test_stage.py status` nothing installed, `integrate.py check --dll
rebuilt21` exit 0, `dllswap.py status` rebuilt21, the player's ini `autosaveinterval = 4`). Tools and scenarios of this
round: `R17\bench\` (scripts), `R17\bench\scenarios\`, `R17\bench\ref\`, run outputs `R17\bench\runs\`, game logs per run
in `HZ\bench\out\<run>\`.

## Before T1 (2026-12-19 ~22:30)

- No `Civ4BeyondSword.exe` running; `bench.py status` not dirty (last run `h21off_2932`); `test_stage.py status` no test
  install; `dllswap.py status` rebuilt21 (sha1 78540b57f794); `integrate.py check --dll rebuilt21` exit 0; player's ini
  `autosaveinterval = 4`, `maxautosaves = 5`; C: 28 GB free (stop line 12 GB).
- Live fingerprint `fp17_live.py before_T1_bench` = `fp_before_r17.json`: 0 changed / 0 added / 0 removed of 10,433, 0 .pyc.
- The player's newest save is still `Saves\single\jeffr October 19, BC-2932.CivBeyondSwordSave` (2026-12-14 14:33,
  3,690,974 bytes, turn 2046). COPIED to `R17\bench\save_copy\newest.CivBeyondSwordSave`, sha1
  32316A11462A9CDA91399799E81679570010D41F = the original. Saves folder: 353 files.

## T1 - load proof (+ T2 census in the same new game)

- Tools: `R17\bench\go17.ps1` (go14 with round-17 paths; bench.py runs from the Steam junction path because it finds the
  exe from its own path), scenario `R17\bench\scenarios\r17_T12.py` (new small C2C_Sol game, every seat AI; logs, counts,
  the 326 as the engine holds them, Mosaic pages + hints, spot checks, space rule), reference `R17\bench\ref\r17_buildings.tsv`
  from `HZ\staging\<B>` by `R17\bench\t2_ref_r17.py` (326 = 230 ORD + 33 NW + 63 WW; 96 movie defines; 263 plan rows met,
  every PrereqTech on its batch's plan row; 18 space items). Scenarios pass the game's own Python 2.4 compile (`runs\py24.txt`).
- Stale `Xml_MissingTypes.log` (2026-12-08, 2 lines BUILDING_HZ_SWARM_* from DT spawn infos; kept as
  `runs\Xml_MissingTypes_stale_before_T1.log`) deleted from the Logs folder. CPU before: ~19 % total.
- RUN r17_T1a STARTED 22:25:10 (no stage = the live game; NEW small game; baseline of load time and counts)
- **r17_T1a (DONE, no stage):** watcher start -> INIT (XML + Python to the main menu) **60 s**, INIT -> new small game 22 s,
  peak virtual 2,764 MB. `Xml_MissingTypes.log` not written; PythonErr.log 0 lines. Engine: 8,449 buildings (2,981
  BUILDING_HZ_), 1,605 technologies, 2,418 units, 356 concepts; round-17 types present 0 of 326 (as expected). Saves: the
  bench restored the 10 rotated autosaves + AutoSave_Initial; 353 files after.
- STAGE IN 22:27: `test_stage.py install --r17-unit` exit 0: 459 files (422 painted pictures, 0 stand-ins;
  96 splash defines), 0 mod files changed (`runs\stage_install_1.txt`).
- RUN r17_T1b STARTED 22:27:31 (stage on, the same scenario, back to back after T1a; `ctl:dump` = help text of every _HZ_ item)
- r17_T1b DONE 22:30 (results below). The scenario got three fixes (space cities need their colony base, PrereqInCityBuildings; Mosaic links are read as the game's `<link=` form; `getBaseYieldRateModifier` takes two arguments). RUN r17_T1c STARTED 22:30:41 (stage on, same scenario fixed; second load-time sample)
- r17_T1c DONE 22:32.

### T1 results (runs r17_T1a no stage / r17_T1b + r17_T1c stage on; `t1_logs_r17.py`)

- **The stage loads clean.** No error box; `Xml_MissingTypes.log` NOT written (no file at the start or the end of both
  stage runs); PythonErr.log 0 bytes; `resmgr.log` 0 bytes; `xml.log` 0 error / fail / missing / not-found / warning
  lines (4,133 lines against 4,010 without the stage; the 123 new lines include the round-17 module, art-define and
  text files read). No HOOKERROR / Traceback.
- **Load time:** XML + Python to the main menu **62 / 64 s with the stage against 60 s without** (+2-4 s, one back-to-back
  set, others ~11-27 % of the PC); INIT -> new small game 24 / 24 s against 22 s; **peak virtual 2,761 / 2,764 MB against
  2,764 MB** (no measurable change).
- **Mosaic pages:** 18 `CONCEPT_HZ_MOSAIC_*` pages in the engine (374 concepts against 356), each page's text and name
  resolve (no raw TXT_KEY). The engine hands the page text to Python with its link markup already rendered, so the links
  were checked offline: the FG text holds **600 [LINK=] targets (326 buildings, 263 technologies, 11 concepts), every one
  a Type of the game + stage, none a disabled technology**. Hints: the 12 `TXT_KEY_HZ_MOSAIC_HINT_*` texts resolve
  (the hint list itself has no Python getter). Picture of a page / a loading-screen hint: OWED (no foreground session).
- **T1 PASS.**

### T2 results (census by Python in r17_T1b / r17_T1c, same new game; `bench\out\r17_T1c\bld_dump.tsv`, `spot.tsv`, `space.tsv`)

- **Counts: 8,775 buildings with the stage = 8,449 + 326**; BUILDING_HZ_ 3,307 (2,981 + 326); technologies 1,605 and
  units 2,418 unchanged.
- **326 / 326 resolvable by Type; for every one the engine's PrereqTech = the staged XML = its batch's plan row**
  (`thin_techs_r17.tsv`; 263 / 263 rows met, offline), ObsoleteTech as written (51 carry one), max global / player
  instances as written (63 WW, 33 NW), the button file exists under `Assets` (326 / 326), no raw TXT_KEY and no ':' in a
  name. **96 / 96 wonder movie defines (63 WW + 33 NW) resolve through the engine to a file** (`Art/Movies/Horizons/hz_*.dds`).
- **Help text (`ctl:dump`): 326 / 326 round-17 buildings dumped, 0 errors, no raw TXT_KEY / empty text** ->
  `R17\bench\help_dump_r17.tsv` (kept for the catalogue).
- **Ten items, effects as written** (city A of player 0 gets the building by `changeHasBuilding`; every number of A and of
  a second city B before / after; XML side `runs\t2_spotxml.txt`):

  | item (batch, kind) | engine, city A | XML | result |
  |---|---|---|---|
  | Royal Counting Table (FQ NW) | gold +6, gold modifier 27 -> 47 %, maintenance 1.11 -> 0.90 | gold 6, +20 % gold, -25 % maintenance (additive with the city's own) | as written |
  | Osireion (FH WW) | gold +3, culture +5, health +2, happy +2, GP +2, Priest slot 1 | 3 / 0 / 5, health 2, happy 2, GP 2 Prophet, Priest 1 | as written |
  | Gortyn Code (FL WW) | 2 / 2 / 4 commerce, happy +1, GP +2 | 2 / 2 / 4, happy 1, GP 2 | as written |
  | Magistracy of Health (FM NW) | research +2, health +4 (3 local + 1 global), happy +1, GP +6, Doctor slots 2; **city B health +1** | research 2, health 3, GlobalHealth 1, happy 1, GP 6, Doctor 2 | as written (the one empire-wide line arrives in B) |
  | War School (FR NW) | research +12, culture +2, free XP +3, GP +6 | 0 / 12 / 2, Experience 3, GP 6 (+25 % Great General rate: no Python getter) | as written |
  | **Tyre Works (FI) without Rubber** | production +3 flat, production modifier 89 -> 99 % (+10), gold +1 | yield 0 / 3, YieldModifiers +10, gold 1 | as written |
  | **Tyre Works with Rubber** (`changeFreeBonus`) | production modifier 99 -> 109 % (+10 more); built with Rubber: production 1 -> 5 | Rubber BonusYieldModifier +10 | as written (better, not a gate) |
  | Einstein Tower (FT WW) | research +15, culture +8, research modifier +10, GP +3, Scientist slots 2 | 0 / 15 / 8, +10 % research, GP 3, Scientist 2 | as written |
  | Gaming Control Board (FU NW) | gold +12, espionage +4, gold modifier +10, Investigator slot 1 | 12 / 0 / 0 / 4, +10 % gold, Investigator 1 | as written |
  | Human Brain Project (FO WW) | research +26, research modifier +10, health +2, GP +4, Scientist 2 + Doctor 1 | 0 / 26, +10 %, health 2, GP 4, Scientist 2, Doctor 1 | as written |
  | **Gossip Circle (FP, obsolete)** | culture +1; after TECH_CITY_PLANNING is granted: inactive (its culture 1 -> 0), canConstruct 0 | culture 1, ObsoleteTech City Planning -> Ancient Customs | as written |
  | **Lunar Air Commission (FS NW, space)** | in a Lunar city: 30 / 40 / 20 commerce, happy +2; canConstruct Earth city **0**, Lunar city with its Lunar base **1** | 30 / 40 / 20, happy 2, Lunar only, needs the Lunar base | as written |

  Not measured by Python: property sources (crime, education, disease, tourism, pollution - applied by the turn's
  property solver), UnitCombatProdModifier, Great General rate. Nothing else of the city changed in B (no stray
  empire-wide effect) except the Magistracy's written +1 health.
- **Space rule (player 0 given every technology; one Earth city + one city on Lunar regolith, Martian plains, Venus
  lowlands, cislunar space, inner solar system; the Lunar / Martian / Venus cities given their colony base, which the 10
  ground items require):** Earth city 217 Earth items + **0 space**; Lunar **0 Earth** + 3; Martian **0 Earth** + 5; Venus
  **0 Earth** + 2; Cislunar 8; Solar System 8 = **all 18 space items buildable in their own category and nowhere else**.
  Without the colony base the 10 ground items are not buildable (0) - as written (PrereqInCityBuildings).
- **T2 PASS** (5 + 4 scenario checks, the 1 FAIL in r17_T1c = the in-game link count, replaced by the offline link check above).

## T3 - the player's save copy with round 17

- Method: `go17.ps1 -Kind SAVE` = a FRESH copy of `save_copy\newest` per run (sha1 checked), every seat on AI autoplay
  (player 0 re-set at its turn start), scenario `scenarios\r17_T3.py` (on `r12_profile.py`: state at load / after the
  recalculation / at the end -> `state_*.tsv`; census of what is buildable at once; the capital's choice through the
  city-AI log). **The recalculation question is answered through `CyGame.recalculateModifiers()`** (= the popup's Yes,
  rebuilt14+) - stage runs call it, no-stage runs do not.
- RUN r17_T3c STARTED 22:33:30 (stage on, recalc, state + census + capital AI log, 3 turns)
- r17_T3c DONE 22:35 (results below; the capital's choice in its first turn was not value-logged: the log was switched on after the queue was emptied). Scenario fix: log on BEFORE emptying, and a second emptied + logged turn. RUN r17_T3c2 STARTED 22:36:34 (stage on, recalc, census + capital AI log over two turns, 3 turns)
- r17_T3c2 DONE 22:38. Timing block (12 turns each, ABBA = stage / no stage / no stage / stage, scenario r17_T3.py with state at load only, stage runs recalc): RUN r17_T3s1 STARTED 22:39:58 (stage on; CPU before 14 12 12 %)

### T3 results, part 1 - load, nothing lost, what opens at once (runs r17_T3c / r17_T3c2, stage on; `runs\t3_census_r17_T3c2.txt`)

- **Load with the stage: no error**, no HOOKERROR / Traceback, PythonErr.log 0 bytes, `Xml_MissingTypes.log` not written,
  xml.log 0 error lines. Save loaded in ~20 s after the request. resmgr.log 46 lines, all CORE textures of the save's
  map (shrine_Water_GLOSS, Laborer_A, RRT_Env_map_128 ...), none of round 17.
- **Recalculation** (`recalculateModifiers()`): 5.8 / 6.0 s; the state after it = the state at the load, line for line:
  player 0 = 42 cities, 5,094 buildings (every city's list identical), 249 technologies, gold 480,318, the civics,
  **current research Mail (progress 0), research queue 1 entry (Mail) - intact**; 13 technologies researchable now.
  After 3 turns (2046 -> 2049): Mail 5,703 beakers, queue intact, 42 cities, 5,154 buildings; both census runs ended
  identical. (The no-stage state at the load is compared in part 2.)
- **What opens at once in the player's game (turn 2046; player 0 knows 249 technologies, Ancient / Classical frontier):**
  every one of the 42 cities can build **70-87 round-17 items right now (median 74)** - 3,169 (city, item) pairs, **91
  distinct items** (FP 40, FQ 22, FH 22, FL 7). Per city about 45-60 ordinary buildings, the 6 National Wonders and 20-23
  World Wonders. Hammers of everything buildable: **~145,000-155,000 per city** (getBuildingProductionNeeded; the 23 World
  Wonders are 104,112 of the capital's 150,948, the 45 ordinary buildings 38,256, the 6 NW 8,580). The capital (pop 27,
  437 production / turn): 74 items, median 1,080 hammers (2.5 turns) each, all of them together 345 turns of its
  production; a mid city (pop 12-19, 85-250 production) 600-1,700 turns; the four pop-1 cities 6,000-9,700 turns.
- **World Wonders open to the player now: 24 of 63** (all whose technology is known): FP Kebara Cave, Sweet Track (4
  cities: needs its site), Grotte des Pigeons, Border Cave, Spiennes Flint Mines, Howiesons Poort, Kathu Pan, Pinnacle
  Point (16 cities), Lepenski Vir, Shillourokambos; FQ Heit el-Ghurab, Hal Saflieni Hypogeum, White Temple of Uruk, Karum of
  Kanesh, Great Orme Mines; FH Osireion, Great Temple of the Aten, Treasury of Atreus, Brihadaranyaka Upanishad, Royal
  Archives of Ebla, Jawa Dam; FL Hadrian's Villa, Gortyn Code, Pnyx. **National Wonders open: 6 of 33** (Assembly of
  Chiefs, Hostage Exchange, Beast Masters' Lodge, Artisans' Village, Royal Hawk House, Royal Counting Table). Built
  anywhere at the load: 0 (no round-17 item exists in the save).
- **The capital's AI choice** (queue emptied, city-AI log on, two turns, both runs identical): first a city-defence unit
  (Cretan Archers), then **Pnyx (FL WW) and Lepenski Vir (FP WW)** together with Hippocratic Oath (core) and Gold Refinery
  of Sardis (pack); next turn a unit again. The capital's per-building VALUES are NOT in the log: Washington chose
  through a path that wrote no "base value" line (0 value lines for it in 2 logged turns; the 9 AI cities that did log
  are Prehistoric-era cities, production-focus calls, where FP Weapon Store, Stone Roasting Pit, Fodder Store, Axe Makers'
  Bench, Spear Maker rank 1-5 and 12 FP items score 0 - `runs\t3_values_r17_T3c2.txt`). **The "ten highest / lowest in
  the capital" list is therefore NOT MEASURED**; there is no Python getter for a building value (round 14 T12), and the
  capital's real picks above are the measurable answer: the AI takes round-17 World Wonders at once.
- r17_T3s1 DONE 22:43. STAGE OUT 22:43 (`test_stage.py remove` -> `runs\stage_remove_1.txt`; status: no test install; live fingerprint = before T1). RUN r17_T3n1 STARTED 22:43:57 (no stage; CPU before 14 15 14 %)
- r17_T3n1 DONE 22:47. RUN r17_T3n2 STARTED 22:47:46 (no stage; CPU before 13 18 10 %)
- r17_T3n2 DONE. STAGE IN again 22:51 (`install --r17-unit` exit 0, 459 files, `runs\stage_install_2.txt`). RUN r17_T3s2 STARTED 22:51:37 (stage on, recalc; CPU before 14 12 15 %)

### T3 results, part 2 - turn time, memory, 12 turns (runs r17_T3s1 stage / r17_T3n1 / r17_T3n2 no stage / r17_T3s2 stage, back to back 22:39-22:55, ABBA; `R17\bench\t3_time_r17.py` -> `runs\t3_time.txt`)

- **Nothing lost against the game without the stage:** `state_load` of the no-stage run = the stage run's `state_load`
  and `state_recalc` line for line, except the order queues of Chicago and St. Louis, whose stored building INDEX is
  +326 with the stage (6888 -> 7214, 8221 -> 8547: the same queued building, shifted by the 326 new infos loaded before
  it) and the R17 count line. Research Mail with queue 1, 42 cities, 5,094 buildings, gold, civics: identical.
- **Reproducible:** S1 = S2 and N1 = N2 at the end, line for line (each side plays the same game twice). The stage game
  and the no-stage game part ways (different AI choices once 326 more buildings are on offer, and the stage runs were
  recalculated): after 12 turns the stage game has Mail at 7,324 beakers against 5,712, 5,158 buildings against 5,155,
  and **10 round-17 buildings standing in AI cities; none yet in the player's 42 cities** (the capital had Pnyx and
  Lepenski Vir queued, not finished in 12 turns).
- **Turn time (seconds per turn, 12 turns each, every phase from the hook's "P n begin" lines, first turn after the load
  left out; PC others 15-16 % in all four):**

  | run | stage | whole autoplay turn | WAIT = all but player 0's own phase | AI civs | animals | barbarians + new turn | own phase (autoplay artefact) | peak virtual / working set MB |
  |---|---|---|---|---|---|---|---|---|
  | r17_T3s1 | yes | 9.47 | 3.67 | 2.00 | 0.88 | 0.69 | 5.80 | 3,338 / 1,728 |
  | r17_T3n1 | no | 9.46 | 3.98 | 2.10 | 1.07 | 0.70 | 5.48 | 3,317 / 1,730 |
  | r17_T3n2 | no | 9.40 | 4.01 | 2.08 | 1.10 | 0.71 | 5.39 | 3,324 / 1,713 |
  | r17_T3s2 | yes | 9.69 | 3.71 | 2.01 | 0.89 | 0.70 | 5.98 | 3,370 / 1,725 |

  **What it shows:** the part of the wait the player feels (AI civilizations, animals, barbarians, new-turn phase) is
  NOT slower with round 17: 3.69 s against 4.00 s (-0.3 s), AI civilizations 2.00 against 2.09 s, barbarians + new turn
  equal. **What it does not show:** a saving - the -0.3 s is mostly the animals' phase (0.88 against 1.08 s), i.e. the
  two games differ in what the animals meet, not a cost of the content; per turn the two sides cross (e.g. turn 2053
  3.95 against 4.90, turn 2047 4.18 against 4.02). Player 0's own phase is +0.45 s (5.89 against 5.44) - under autoplay
  that phase holds the AI's build choice for the 42 American cities (now with ~74 more candidates each) and the
  contract broker, work a human seat does not do (memory note turn-growth-survey); a player who lets the governor choose
  production in all cities would pay a part of it. Whole autoplay turn +0.15 s (+1.6 %). **Reading for the player:
  no measurable turn-time cost at turn 2046 (within +-0.3 s), at most about +0.5 s if the AI chooses their production.**
  Memory: peak virtual 3,338 / 3,370 MB against 3,317 / 3,324 MB (about +35 MB); working set equal; far below the
  3,846 MB line.
- **T3 PASS** (load clean, nothing lost, research and queue intact; numbers above). Open: the capital's ten highest /
  lowest AI values NOT MEASURED (part 1).


- **T1-T3 RESTORED (23:39):** (my last tool call at 22:55 hung for ~43 min with the stage still on and no game
  running; the coordinator stopped it.) `bench.py finish` exit 0 (not dirty, last r17_T3s2, no game); STAGE OUT
  (`test_stage.py remove` exit 0, 459 files, `runs\stage_remove_2.txt`); `test_stage.py status` = no test install;
  fingerprint `fp17_live.py after_T3` = `fp_before_r17`: 0 changed / 0 added / 0 removed of 10,433, 0 .pyc;
  `integrate.py check --dll rebuilt21` exit 0 (`runs\check_after_T3.txt`); `dllswap.py status` rebuilt21 (78540b57f794);
  the player's ini `autosaveinterval = 4`, `autorun = 0`, `loggingenabled = 0`; Saves folder 353 files (= before T1); C: 25.7 GB free.
  Kept for T4-T6: `R17\bench\` (go17.ps1, scenarios, ref, scripts), the save copy.

## T4 - early-game pacing and AI uptake (coordinator's second message, 2026-12-19 ~23:50)

- Before: no game process; stage off (`test_stage.py status` no test install); CPU ~16 %.
- Method: `go17.ps1 -Kind SOAK` = a NEW Giant C2C_Sol game at **Snail (the player's speed and map size)**, the player's
  other ini settings, fixed bench seeds (maprandseed 20261111 / syncrandseed 424242, identical in both runs), every seat
  AI; scenario `scenarios\r17_T45.py`: every civilization set to **HANDICAP_MONARCH** at turn 0 (`setHandicap`),
  scans every 10 turns (technologies, cities, population, units, round-17 built / buildable per civilization ->
  `stats.tsv`, `built.tsv`, `could.tsv`), the run ends after 1,750 s of turns. First WITHOUT the stage, then WITH it
  to the same last turn.
- RUN r17_T4a STARTED 23:42:09 (no stage)
- r17_T4a FAILED at its start: `CyPlayer` has no `isBarbarian` (scenario error, every scan empty); game stopped by `bench.py finish` (saves restored, 353 files, ini restored). Fixed (`isNPC` alone; MAX_PC_PLAYERS holds no barbarian). RUN r17_T4b STARTED 23:45:18 (no stage)
- r17_T4b (no stage) ended 00:16:05, bench.py exit 0: turn 0 -> 734 in 1,792 s of turns, scans every 10 turns, no HOOKERROR. Note: `setHandicap` set every civilization to Monarch (player-side percents), but the GAME handicap stayed HANDICAP_NOBLE (`CvGame::averageHandicaps` counts only human players; under autoplay none -> STANDARD_HANDICAP), so the AI-side bonuses are Noble's - the same in both runs, so the comparison holds.
- Stage installed (`test_stage.py install --r17-unit`, 459 files, exit 0; runs\stage_install_3.txt). RUN r17_T4c STARTED 00:20:15 (WITH stage, same seeds, ends at turn 734 or 2,100 s)
- r17_T4c (WITH stage) ended 00:50:15, bench.py exit 0: turn 0 -> 734 (the same last turn) in 1,792 s, no HOOKERROR;
  326 round-17 types in the engine. Analysis `t45_r17.py pace r17_T4b r17_T4c` -> runs\t4_pace.txt, `uptake r17_T4c`
  -> runs\t4_uptake.txt.

### T4 results (Giant C2C_Sol, Snail, 14 civilizations, all at Monarch player handicap, turns 0-734)

How far 734 Snail turns get: still the **Prehistoric era** (49-58 technologies per civilization) and **every civilization
still has ONE city** in both runs (nobody founded a second city in 734 turns - the same with and without the stage, so not
caused by round 17). FQ (Ancient) and FH (Classical) technologies were never reached, so T4 says nothing about their uptake;
T3 (save, turn 2046) and T5 cover them.

Pacing, same turn, no stage / stage (three leading civilizations by score in the run without the stage):

| turn | Celt techs | Gran Colombia techs | Polynesia techs | all 14: techs | cities | population | units | score |
|---|---|---|---|---|---|---|---|---|
| 180 | 14/12 | 14/11 | 14/11 | 190/165 | 14/14 | 14/14 | 45/41 | 101/98 |
| 270 | 18/16 | 18/17 | 19/16 | 264/229 | 14/14 | 14/14 | 95/49 | 120/128 |
| 360 | 25/24 | 22/25 | 25/25 | 336/339 | 14/14 | 15/15 | 99/52 | 152/163 |
| 450 | 31/34 | 26/35 | 31/35 | 407/477 | 14/14 | 21/24 | 80/64 | 195/238 |
| 630 | 47/49 | 41/48 | 47/49 | 589/683 | 14/14 | 31/44 | 144/123 | 290/378 |
| 734 | 56/58 | 49/56 | 55/57 | 697/808 | 14/14 | 39/53 | 212/319 | 355/451 |

**The pacing answer: an AI at Monarch that builds the new Prehistoric items is AHEAD of the same AI without them at the same
turn** - at turn 734 ahead in technologies (all 14 civilizations ahead, +2 to +17 each, +16 % in total: 808 vs 697),
LEVEL in cities (1 each in both), ahead in population (10 ahead, 3 level, 1 behind; 53 vs 39 in total, +36 %); units differ
both ways (319 vs 212 in total). Before the items stand (turns ~100-300) the stage run is BEHIND (-13 % technologies at
turns 180-270, hammers going into the first round-17 builds); it crosses over at about turn 360 and the lead then grows.
Caveat: one seed pair; the two games diverge from turn 1 (different building list = different random draws), so the size
per civilization is partly chance, but the direction is the same for all 14.
The early game is therefore somewhat FASTER with the stage, not slower (more technologies, more population at the same turn).

Turn time (whole turns, autoplay): 1,734 s (no stage) vs 1,677 s (stage) for 734 turns; last 100 turns 3.76 vs 3.33 s a turn
- no cost. Memory: peak virtual 3,200 / 3,200 MB; INIT -> START NEW 45 / 49 s.

Uptake (r17_T4c): 25 round-17 items ever became buildable, all **FP** (17 ordinary + 8 world wonders); 19 were built
(13 ordinary, 6 WW), 158 (civilization, building) pairs at turn 734, 10-13 items per civilization.
- Built by all 14: Axe-Maker's Bench, Barkcloth Beater, Bone Point Carver, Communal Hearth, Hammerstone Quarry (first, turn
  190), Hunting Blind, Runners' Camp, Shaft Scraper's Bench, Slotted Point Maker, Windbreak. Gossip Circle and Spear Maker by 5,
  Peacemaking Circle by 2.
- World wonders built (one each): Spiennes Flint Mines (t240), Howiesons Poort (t390), Border Cave (t400), Kebara Cave (t610),
  Sweet Track (t670), Grotte des Pigeons (t710).
- **Buildable but never built**: Herb Lore Hut (buildable for all 14 from turn 80 - 650 turns never chosen; its whole effect
  is +1 of one property a turn, obsolete with City Planning); Stone Roasting Pit, Swidden Field, Tent Maker (buildable only
  from turn 720-730, too late to judge); WW Kathu Pan (from t590) and Lepenski Vir (from t670). Gossip Circle (same +1
  property kind) waited from turn 40 to 550 before anyone built it; Kebara Cave (WW, +3 property) from 40 to 610.
- FP national wonders (Assembly of Chiefs, Beast Master's Lodge, Hostage Exchange) never became buildable in 734 turns.
- Space rule: 0 round-17 buildings outside their map category (all cities Earth).
- Errors: PythonErr.log 0 bytes in both runs, xml.log 0 errors, no Xml_MissingTypes.log, no hook error.

## T5 - later eras (late-start soak)

- Method: `go17.ps1 -Kind SAVE` (fresh copy of the turn-2046 save copy, stage ON), scenario `r17_T45.py` with `scn_recalc=1` (the stage shifts building indices), `scn_grant=all` (every civilization gets every enabled technology at the start, so every batch FP..FS is reachable), `scn_noanarchy=1` (anarchy cleared every turn - round 14's soak lost ~26 turns to the grant's civic switches), `scn_def=2` (two best city defenders per city - round 14's cities otherwise pushed defenders turn after turn), scans every 5 turns, ends after 1,750 s of turns.
- RUN r17_T5a STARTED 00:51:36 (stage on; C: 25 GB free)
- r17_T5a ended 01:24:23, bench.py exit 0: turn 2046 -> 2227 (181 turns, 1,792 s of turns, mean 9.7 s a turn, max 16.5 s);
  `t45_r17.py uptake r17_T5a` -> runs\t5_uptake.txt.

### T5 results

- Start: save load 2 s + 2 s; recalculation 5.1 s; grant of every enabled technology to the 17 civilizations: 23,516 grants
  in 96.8 s; 186 city defenders given (2 per city, 93 cities). Anarchy cleared at the start for 16 civilizations, then for 5 at
  turn 2047 and 1 at 2055 (26 clearings in all, none after that) - the run did not lose turns to anarchy.
- **No space city exists in the save** (all 93 civilization cities stand on Earth terrains, line CITY TERRAINS), so the 18
  Lunar / Martian / Venusian / orbital items could not be placed and stayed unbuildable - the space rule was proven in T2
  (PASS, 18/18 only in their own category); here **0 round-17 buildings stood outside their map category**.
- Buildable: 4,067 (civilization, building) pairs; every batch FH..FU had items open. FP ordinary items 0 open (all obsolete
  with the granted technologies, as designed), FQ ordinary 3 of 14 (the rest obsolete), FS ordinary 15 of 27 (the other 12
  space-only), FS NW 4 of 9, FS WW 1 of 2 (space-only rest).
- **Built in 181 turns: 33 distinct items, 108 (civilization, building) pairs.** By batch (items built / pairs): FL 5/30,
  FM 10/39, FR 3/17, FI 7/14, FO 5/5, FH 1/1, FQ 1/1 (Karum of Kanesh, WW), FT 1/1, FU 0, FS 0, FP 0.
  Most taken: Andron (FL, 15 of 17 civilizations), Millwright's Workshop (FR, 10), Mill Race (FL, 8), Plate Armourer's
  Workshop (FM, 8), Horse Mill and Muster Field (FM, 7), Bottega (FR, 6), Polearm Smithy (FM, 6), Fullonica (FL, 5).
- **Never chosen though open the whole run:** every one of the 33 national wonders (0 built, 28 open); 61 of 63 world
  wonders (only Karum of Kanesh and Faneuil Hall built; 62 open); every FU item (21 ordinary + 5 NW + 4 WW, all open); every
  FS item (20 open); FT 19 of 20 ordinary; FO 12 of 17; FH 7 of 8 open ordinary. The AIs favour the cheap production / military
  workshops (mills, smithies, armourers, stud) and the cheap civic houses of FL/FM; the expensive late science / services
  items and the wonders are not taken within 181 Snail turns. This is slow uptake, not a fault (no error, every item open
  where it should be); 181 Snail turns are only ~60 Normal turns.
- Side effects of the grant (not round 17): gold of all players 0.45 M -> 52 M, population 605 -> 2,206 in civilization
  cities, units 880 -> 1,369 (with the 186 given).
- Memory: peak virtual **3,539 MB**, smallest largest-free block 503 MB (T3 on the same save, stage on, 12 turns: 3,370 MB)
  - the grant's growth (population x3.6) explains most of it; no crash, no out-of-memory.
- Errors: PythonErr.log 0 bytes, xml.log 0 errors, no hook error, no Xml_MissingTypes.log.

## T6 - remove proof in the live game

- Stage removed 01:25:20 (`test_stage.py remove` exit 0, 459 files; runs\stage_remove_3.txt); status: no test install in place; fingerprint after_stage_remove_3 = before: 0 changed / 0 added / 0 removed of 10,433, 0 .pyc.
- RUN r17_T6 STARTED 01:25:20 (no stage: fresh copy of the turn-2046 save copy, 3 turns, `r17_T45.py` scan)
- r17_T6 ended 01:27:09, bench.py exit 0: the save copy (turn 2046) loads WITHOUT the stage (START LOAD 102 cities,
  2,356 units, buildings=8449 = no round-17 type in the engine) and plays 3 turns (7.0-7.9 s); PythonErr.log 0 bytes; no hook
  error. **T6 PASS.**

## VERDICT: INSTALL

Reasons:
- Clean in every run (T1-T6, 9 game runs): no Python error, no XML error, no missing type, no hook error; 326/326 items
  resolve (tech, button, movie, help text); the 10 checked items do what their XML says; space rule PASS (T2, and 0 misplaced
  buildings in T4/T5).
- The player's save (turn 2046) loads with the stage and without it; nothing lost (research, queues, buildings; two queue
  entries only renumbered). Recalculation 5-6 s, once.
- Cost: load to the main menu +2-4 s; memory about +35 MB at turn 2046; turn time not measurably slower.
- Pacing: Monarch AIs that build the new Prehistoric items are AHEAD at the same turn (+16 % technologies, +36 % population
  at Snail turn 734; level in cities), after being ~13 % behind in technologies while the first items were being built - the
  early game gets somewhat faster, not slower. Worth telling the player: the AIs will be a little stronger early.
- Uptake: AIs build the cheap FP / FL / FM / FR / FI workshops widely (FP 13 items by all civilizations; Andron in 15 of
  17); they take national wonders and the late FT / FU / FS items slowly or not at all within ~180 Snail turns. Not a
  fault; noted for a later round.

Notes, not blocking (for a later round, nothing to fix before install):
1. Herb Lore Hut (FP) was open for all 14 AIs from turn 80 and never built in 650 turns; Gossip Circle and Kebara Cave waited
   500+ turns - single-property (+1 / +3 a turn) items carry too little AI value.
2. 0 of 33 national wonders built in T4/T5 although 28 were open in T5.
3. OWED: pictures of a Mosaic page / a hint (no foreground session in this round); the capital's highest / lowest AI values
   (T3) NOT MEASURED - no Python getter.

**The two numbers for the player:**
- **Turn-time cost at turn 2046: none measurable** (the wait for the AIs 3.69 s with against 4.00 s without, within +-0.3 s;
  at most about +0.5 s a turn if the governor / AI chooses production in all 42 of their cities).
- **New buildings open at once in their game: about 74 in each city (70-87), 91 different items in all** (FP 40, FQ 22,
  FH 22, FL 7), among them 24 world wonders and 6 national wonders.

- **T4-T6 RESTORED (01:28):** no game running; `bench.py finish` (not dirty, last r17_T6, running [],
  foreign []); stage OUT (`test_stage.py status` no test install); fingerprint after_T6 = fp_before_r17: 0 changed / 0
  added / 0 removed of 10,433, 0 .pyc; `integrate.py check --dll rebuilt21` exit 0 (runs\check_after_T6.txt);
  `dllswap.py status` rebuilt21 (78540b57f794); the player's ini `autosaveinterval = 4`, `autorun = 0`,
  `loggingenabled = 0`; Saves folder 353 files (= before T1); C: 25 GB free.

## L - live load proof (round 17 INSTALLED by the coordinator 01:50, INSTALL_R17.md section 8; no test stage)

- Before: no game process; `test_stage.py status` no test install; no stale Xml_MissingTypes.log in My Games\Logs.
- RUN r17_L1 STARTED 01:41:08 (live game, NEW small C2C_Sol, scenario r17_T12.py = the T1/T2 census, building dump with button and movie files, spot and space tests)
- r17_L1 ended (bench.py exit 0). Live game, no stage: main menu in **56 s** (watcher start -> INIT), new small C2C_Sol game
  20 s later; peak virtual 2,764 MB. **Buildings 8,775** (BUILDING_HZ_ 3,307), round-17 present **326 / 326**, techs 1,605,
  units 2,418, concepts 374. Building dump: **326 / 326 button files exist, 96 / 96 movie defines resolve through the engine
  to an existing file** (`Art/Movies/Horizons/hz_*.dds`); the `ART_DEF_MOVIE_HZ_*` defines are in the shared
  `Assets\Modules\Horizons\Horizons_CIV4ArtDefines_Movie.xml` (no ZZTEST file anywhere under Assets) - the one thing the
  stage could not prove: PROVEN. Three by Type: BUILDING_HZ_PNYX "Pnyx" index 6485, button
  `Art/Interface/Buttons/Horizons/hz_pnyx.dds` (exists), movie `Art/Movies/Horizons/hz_pnyx.dds` (exists);
  BUILDING_HZ_HAMMERSTONE_QUARRY "Hammerstone Quarry" 6569, `.../hz_hammerstone_quarry.dds` (exists);
  BUILDING_HZ_TYRE_WORKS "Tyre Works" 6458, `.../hz_tyre_works.dds` (exists). Mosaic hints 12 resolve; 18 Mosaic pages
  resolve (the in-game link count 0 is the known engine rendering, see T1 - offline check stands); Gossip Circle obsolete at
  City Planning PASS; space rule PASS (6 test cities). Logs: **no Xml_MissingTypes.log, xml.log 0 errors, PythonErr.log 0
  bytes, resmgr.log 0 error / missing lines**. **L1 PASS.**
- RUN r17_L2 STARTED 01:44:07 (fresh copy of the save copy, recalculation, 3 turns, state + census)
- r17_L2 ended (bench.py exit 0). Live game: main menu 58 s; save load 2 s; **buildings=8775**, 326 round-17 types; player 0
  at load: research **TECH_MAIL** (queue 1: Mail), 249 techs, 42 cities, 5,094 buildings, gold 480,318; the capital's queue
  (1:3002) intact. Recalculation (`recalculateModifiers()`, the popup's click) **5.6 s**; state after = state at load
  (68 / 68 lines equal) and **= T3s1's state with the stage (68 / 68 equal)**. Capital Washington D.C.: **74 round-17
  buildings buildable** (150,948 hammers); all 42 cities 70-87 (as T3); world wonders open 24. Three turns 2046-2048
  (7.9 / 7.5 / 7.9 s); end: Mail in progress (5,703), capital queue kept 1:3002 and the AI added Pnyx (6485) among others.
  Logs: PythonErr.log 0 bytes, xml.log 0 errors, no Xml_MissingTypes.log, no hook error; peak virtual 3,308 MB.
  **L2 PASS.**
- **L RESTORED (01:48):** no game running; `bench.py finish` (not dirty, last r17_L2, running [], foreign []);
  fingerprint `fp17_live.py after_L` against fp_before_r17: **4 changed, 458 added, 0 removed** (of 10,433 / 10,891) as
  INSTALL_R17 section 8, and `after_L` = `after_r17` exactly (10,891 / 10,891, 0 / 0 / 0; `bench\fp_cmp_r17.py`);
  0 .pyc under Assets\Python; `integrate.py check --dll rebuilt21` exit 0 (runs\check_after_L.txt); `dllswap.py status`
  rebuilt21 (78540b57f794); player's ini `autosaveinterval = 4`, `autorun = 0`, `loggingenabled = 0`; Saves 353
  files; C: 25 GB free. No test stage was used.
