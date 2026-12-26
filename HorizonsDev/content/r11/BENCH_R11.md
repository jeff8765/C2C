# Round 11 "Grandeur" - bench report (bench owner `r11-bench`)

Written as I go (a stop leaves a true record). Brief: `content\r11\BENCH_BRIEF_R11.md`. Test list with commands:
`bench\GRANDEUR_TESTS.md`. Tools: `bench\r11tools` (`go.ps1 <key>`, `waitrun.py <run>`, `memwatch11.py`), scenarios
`bench\scenarios\grandeur_*.py`. Times are local clock times of this PC (2026-11-28 unless said).

## Phase A

### State before the first run (2026-11-28)
- no Civ4BeyondSword.exe; `bench.py status`: state clean (last run r11frontier), no control file; `dllswap status`:
  in use rebuilt14; C: 236 GB free; no `tools\test_stage_manifest.json` (no stage on).
- The player's save of SAVE_FRONTIER.md: `Saves\single\auto\AutoSave_August 7, BC-8592.CivBeyondSwordSave`,
  2,653,245 bytes, sha1 301A042B48D1 (matches) - only ever COPIED (go.ps1 `Fresh` checks the sha1 of each copy).

### A1 - test list: `bench\GRANDEUR_TESTS.md` (every brief item -> go.ps1 key, scenario, what it asserts, length)

### A2 - scenarios and offline proofs
- Scenarios (Python 2.4): `grandeur_lib.py` (round 9's library, R11 prefixes), `grandeur_mem.py` (A3/B1 memory),
  `grandeur_data.py` (B1 load + B2: dump, categories, column sweep for upgrade hiding / merge edges / ruling 29 b /
  buildings / projects, UM free promotions, 30 traditions, JB chains), `grandeur_lg.py` (B3: G1-G9c, modes newgame /
  reload / save / savereload, observes LG by wrapping pulse / storyTurn / canAsk and recording CyInterface.addMessage),
  `grandeur_stories.py` (B4: pacer, texts, every story fired), `grandeur_ai.py` (B5: research, things made, four
  ladders, G10), `grandeur_save.py` (B1 save + B7), `grandeur_pictures.py` (B6). Lists: `make_r11_lists.py` ->
  `r11_lists.tsv` (1,532 rows from staging). Offline: `r11tools\techgraph_r11.py`, `compare_r11.py`, `logs_r11.py`.
- **Python 2.4 compile in the game's python24.dll: 9 of 9 files OK** (`r11tools\runs\py24_r11.txt`).
- **Offline proof of the tree the stage will give** (`techgraph_r11.py offline`: core backup + weave core patch + TX
  module): 1,462 technologies (1,342 enabled, 120 disabled), last column 181 (Kardashev Ascension); all 518 plan rows
  at their plan column and era (202 of round 11); **every one of the 1,342 enabled technologies is reachable** from the
  136 the player's team has; every prerequisite enabled and in an earlier column; nothing of round 11 at column 24
  or earlier: `RESULT: 0 FAILED`. (The game installed today: 1,260 techs, 1,140 enabled, last column 164, all
  reachable - from the dry run's dump.)
- **Dry runs on the game WITHOUT the stage** (round-11 Types missing, so their FAIL lines are expected; what is proved
  is that every code path and engine call runs): `r11dry_data` (dump 19,430 rows in 0.6 s; the column sweep grants all
  1,140 techs in 4.0 s; UM / TRAD / JB report the missing Types; 0 exceptions), `r11dry_ai` (10 turns; one exception
  on a missing Type in the end report - fixed), `r11dry_save` (the save copy loads in 4 s, 3 turns at 8-12 s, saved to
  a new name in 0.8 s, 2,662,501 bytes; the language ladder as the game holds it = v1: Native 6/6 ... Xenosemiotic
  70/80), `r11dry_pic` (16 of 16 real pictures: tree at 7 scroll positions + both ends of the 3 longest arrows, the
  whole tree swept in 80 steps over 59,656 px without an exception, civics screen in both displays, Foreign Advisor).
  Note: `r11dry_pic` ran WITHOUT `ctl:front` and still got real frames at 1024x768 - the bench's game window was drawn
  (it takes the foreground when it opens, as every bench run's window does).
- Not provable offline: grandeur_lg.py and grandeur_stories.py need HzGrandeur and the round-11 triggers (stage);
  their first stage runs (B3N 6 min, B4 6 min) come first in phase B and are short.

### End of phase A (2026-11-28 20:10)
- State: no game process; bench state clean (last run r11base_data), no control file; dllswap in use rebuilt14; no
  test stage (no manifest); HorizonsDev hidden; the player's autosave sha1 301A042B48D1 unchanged. Nothing was written
  under `<mod>\Assets` in phase A.
- Base for phase B: `bench\out\r11base_data` (the column sweep of every unit and building on today's game; 2,235 units,
  none hidden in its birth column; 24 units that have NO upgrade today get a round-11 unit as their only upgrade target
  through a merge entry - they will disappear from the build list once that target is trainable, by design of the unit
  reviews; the stage run lists them with their windows).
- Observed during the runs: `bench.py status` reported input 4 s before and a browser window in the foreground at
  20:09; every bench run opens the game window, and `r11dry_pic` got real frames without `ctl:front`, i.e. the game
  window was in front during that run. Phase B's ~20 runs (and B6's deliberate foreground session) will do the same.

### A3 - baseline of the game as installed today (rounds 1-10, language ladder v1, rebuilt14, no stage)
Method: `bench\r11tools\go.ps1 A3S1|A3S2|A3N1|A3N2` = `bench.py run` with `scenarios\grandeur_mem.py` (the game is held
still 60 s after it has started / loaded - no turn played: autorun=0 / ctl:autoplay=0 - then "R11MEM settled"), and
`r11tools\memwatch11.py` beside it (the bench's OWN game only; every 2 s working set, private bytes, VIRTUAL size =
reserved + committed below 4 GB by a VirtualQueryEx walk, largest free block; wall time of each bench.log marker;
the game set to AboveNormal priority as round 7's boost.ps1, because art agents load the CPU). Files:
`bench\r11tools\runs\mem_<run>.txt` (SUMMARY lines at the end), `bench\out\<run>`.

| run | what | launch -> main menu (INIT) | game start / save load | virtual at "settled" | peak virtual | largest free (min) | working set |
|---|---|---|---|---|---|---|---|
| r11a3_save1 | save copy, BUT the throw-away game before the load was a GIANT new game (no WorldSize given: the player's ini) | 123 s | load 6 s (LOADFILE -> START LOAD) | 3,004 MB | 3,015 MB | 1,033 MB | 1,364 MB |
| r11a3_save2 | save copy, throw-away game Duel (the method from now on) | 112 s | load 6 s | **2,986 MB** | 3,002 MB | **1,015 MB** (at load), 1,049 settled | 1,363 MB |
| r11a3_giant1 | new game C2C_Sol Giant (164 x 164), Snail, Very Low sea, the player's option string, fixed bench seeds | 112 s | 72 s (INIT -> START NEW, map script included) | **2,872 MB** | 2,874 MB | 1,160 MB | 1,214 MB |
| r11a3_giant2 | the same again | 87 s | 74 s | **2,884 MB** | 2,886 MB | 1,144 MB | 1,216 MB |

- The bench's own save copy (turn 1500, 35 cities, 1,939 units) sits ~110 MB above a fresh Giant game. Two runs each
  agree within 12-18 MB. Polling is every 2 s, so the load times are +- 2 s. Launch -> main menu (87-123 s) includes
  Steam's hand-over and is CPU-load dependent (art agents rendering); the load itself is 6 s.
- B1's stop rule (within 250 MB of the limit): the 4 GB address space is 4,096 MB, so a virtual size above about
  **3,846 MB** (or a largest free block below about 250 MB) with round 11 is the release blocker. Today's margin:
  ~1,100 MB virtual / ~1,000 MB largest free block.
- Every run: "settings restored; saves checked: 334 files, 0 new, 2 changed, 10 missing" - the engine deletes the ten
  engine autosaves of `single\auto` and rewrites `AutoSave_Initial_*` / `WBQuickSave` at a game start; bench.py puts
  them back from its copy (`restored ...` lines). Checked after the first run: the player's
  `AutoSave_August 7, BC-8592` still has sha1 301A042B48D1, size and time unchanged.

## Phase B (word 2026-11-29; coordinator's rulings: every run behind the player's windows, B6 one session at the end, one guarded click for the recalculation question, ruling 29 b closed)

### Guard for every run except B6
`bench\r11tools\bgguard.py` (started by go.ps1's Watch for every run whose name is not r11b6*): remembers the foreground
window, puts every visible window of the bench's OWN game at the bottom of the z-order with SWP_NOACTIVATE (never
minimised) when it appears and whenever the game takes the foreground again (every second), and gives the foreground
back (front.give_back: one-pixel nudge + SetForegroundWindow). Logs class names only: `r11tools\runs\bg_<run>.txt`.

### B0 - preconditions, staging steps, the test stage (2026-11-29)
- P1 no game; bench state clean; C: 220 GB free. P2 `hz_r11 status`: plan state final, 202 technologies, the 58 staged
  folders in registry order. P3 tech unit installed (generation r8, 944 + 316); round-11 preflight ok (518 new, core
  1,106,602 -> 1,135,164 bytes). P4 archive = game, 0 differences. P5 `integrate.py check --deep` exit 0, files 4,687
  all same. P6 no stage manifest.
- S1 `art\build_art.py promote --check`: 1,511 requested, 0 not painted; promote: **1,511 copied**, then --check
  "1,511 already in art/prod, 0 to copy, 0 not painted yet".
- S2 ladder v2 pack: state v1 -> "applied (v2): 9 edits"; gen_ti / gen_vb: only Horizons_TI_CIV4CivicInfos.xml (3 lines)
  and Horizons_VB_CIV4CivicInfos.xml (4 lines) changed; verify_ti 222 errors / selftest 1 not caught and verify_vb 106 /
  1 FAIL - the SAME counts before and after (as the plan says). `language_ladder.py --check`: the core file is v1.
- S3 wonder_rebalance "0 values written" (199 of 200 under the roots), capstone_plan "0 values written" (15 of 15).
- S4 re-homes: SAFE-EARLIER 14, SAFE-LATER 17, SAFE-SAME 2; accepted 33, refused none; check: 0 refused, 0 RISKY.
- S5 weave: violations 0; emit exit 0, 13 WARNING lines (FLAVOR_MILITARY), 0 rejected rows, files byte-identical to
  the last run; verify "55 checks, 0 FAILED".
- Section 1: fingerprint before (7,280 files, `tools\fp_before_teststage_r11.json`); `test_stage.py install <58>` exit 0:
  tech unit SWAPPED, preflight 518 new; font unit 14 resource cells (-68..-55, painted glyphs) + 18 corporation cells
  (8712-8729, painted stars); **"test install: 1697 files (1511 pictures: 1511 painted, 0 stand-ins)"**; LG patches on
  CvRandomEventInterface / CvForeignAdvisor / CvCivicsScreen / HzTapestry; "installed: 944 core technologies + 518".
  (Plan said 1,698 files with 1 stand-in; with the art fix pass the stand-in is gone: 1,697, **0 stand-in pictures**.)
  STAGE ON since 2026-11-29 (local) - removal is B8.

### B1 - loads clean, memory (stage on)
| run | what | INIT | start / load | virtual at "settled" | peak | largest free (min) | vs A3 |
|---|---|---|---|---|---|---|---|
| r11b1_giant1 | new C2C_Sol Giant game, Snail, the player's options (same seeds as A3) | 97 s | 89 s to the start (A3: 72-74) | **2,920 MB** | 2,921 | **1,112 MB** | +36..48 MB virtual, -32..48 MB free block |
| r11b1_save2 | copy of the player's save (Duel throw-away first) | 102 s | load 9 s (A3: 6) | **3,042 MB** | 3,043 | **967 MB** (load), 986 settled | +56 MB virtual, -48 MB free block |
- **Memory rule: PASS - margin about 800 MB** below the stop line (3,846 MB virtual) and the largest free block stays at
  967-1,112 MB (stop line ~250 MB). The game holds 1,462 techs, 7,760 buildings (+572), 2,415 units (+180), 366 civics
  (+65).
- Logs (`logs_r11.py <run> <A3 run>`): PythonErr.log empty; Xml_MissingTypes.log not written at these starts (stale
  file of the phase-A dry runs); xml.log 3,430 lines, 0 fail / error lines; resmgr.log: no line that the baseline does
  not have, none naming a Horizons or round-11 file. No dialog box. RESULT CLEAN (both).
- Guard proof (`r11tools\runs\bg_r11b1_*.txt`): foreground class Chrome_WidgetWin_1 before, during and after both runs;
  the game's loading box (#32770) and main window (GFC_StdWindowClass) were put at the bottom when they appeared; the
  game took the foreground 0 times.
- **The save copy (`r11b1_play`, then `r11b1_reload`): PASS.** Loaded (turn 1500, 35 cities, 1,939 units, the game
  holding 7,760 buildings / 1,462 techs), 10 turns ended under AI autoplay (turn 1500 -> 1510), PythonErr empty, saved to
  a NEW name in 4.5 s (`scratchpad\r11bench\saves\b1_after10.CivBeyondSwordSave`, 2,719,290 bytes); that file loads
  (turn 1510, 9 s) and plays 2 more turns, PythonErr empty; HzGrandeur has no record yet (correct: the player stands at
  column 24 and LG is gated on column 25). **Played WITHOUT the recalculation** (the question is a click - done in B6).
  Turn wall times 25-101 s (dry run without the stage at ~20:00: 8-12 s) - NOT a measurement: the PC's total CPU load
  was 72-80 % from other programs before the game even started (`Get-Counter` 20:39 and 20:45; a game launcher and its
  overlay renderer at the top), and the game was kept behind other windows. B7 times turns back to back.
- The language ladder as the stage's game holds it (LANG): v1 numbers plus round 11's new rungs (Standard Tongue
  28/29 at column 69, Auxiliary Language 38/38 at 94, Machine-Aided Translation 50/50 at 116 ...); the old rungs keep v1
  (Codified 30/30) because the stage does not carry ladder v2 (decision: install step L3). Note: with v1 old rungs,
  Language Academies (26/28, column 70) sits BELOW the new Standard Tongue (28/29, column 69) and World Language
  (37/37, column 103) below Auxiliary Language (38/38, column 94) - the ladder only climbs once L3 (v2) is applied.
- FRONT (columns 25-30): no round-11 technology there - the first round-11 technologies are at column 33 (Camel
  Saddles, Goldsmithing, Fish Salting) and 34; the scenario now reads up to column 41 (B7).

### B2 - data probes (runs r11b2_data, r11b2_trad; offline compare_r11 / sweepcmp_r11 / never_r11)
- **TYPES PASS**: all 1,469 listed round-11 Types exist in the game (techs 202, buildings 572, units 180 + 154 unit merge
  entries, promotions 58, promotion lines 7, civics 65, categories 3, projects 26, corporations 9, resources 14,
  improvements 9 + 26 merges, builds 9, triggers 62, events 63, concept pages 10).
- **compare_r11 (K1-K5): RESULT 0 FAILED** - every name a text; units' tech / AND techs / obsolete tech / upgrades / free
  promotions and WN builds = staging; every merge entry's upgrades and builds in the merged unit; buildings' tech /
  obsolete / World Wonder flag / FreePromoTypes = staging; civics' category and tech, projects', promotions',
  corporations' and resources' techs = staging; the tech tree: **1,462 techs = the weave output (column, row, era,
  disabled, OR / AND prerequisites), 1,342 enabled, all reachable from the save's 136, last column 181.**
- **OPT PASS**: CIVICOPTION_HZ_FAMILY / CITIES / DOCTRINE displayed "Family" / "Urbanism" / "Doctrine", 11 civics each,
  every living player (NPC included) on KIN_BAND / ORGANIC_GROWTH / CUSTOMARY_WAR, 21 categories, no empty slot.
- **Upgrade hiding PASS**: column sweep (181 columns, coastal powered test city, every unit of the game = 2,415): no
  round-11 unit and no unit at all is hidden by its upgrades in the column it becomes trainable; shortest windows 8
  columns (Condottieri, Velites, Petardiers, Urinatores, Swarm Builders ...). `sweepcmp_r11.py` against today's game
  (`out\r11base_data`): **0 new problems** - no earlier unit became hidden-at-birth or never-visible with the stage.
  UEDGE: the 18 earlier-pack merge sources (+ 97 core) are never hidden in their birth column; 24 units (core and
  earlier pack) whose ONLY upgrade is now a round-11 unit are listed in the run (e.g. UNIT_UAV -> Combat Drone,
  UNIT_SENTINEL -> Planetary Constabulary) - they leave the build list once that unit is trainable, by the unit
  reviews' design.
- "Never visible" in the test city (expected, all explained by gates the bare test city lacks - `runs\never_b2.txt`):
  24 round-11 units (6 palace guards need CIVIC_MONARCHY + Palace, 9 JC executives need their corporation, 2 raiders
  need a civic, the rest are space / Titan / Lunar units) and 108 round-11 Earth buildings (26 capstones need
  PrereqAmountBuildings, 25 river, 14 terrain, 18 corporation HQ / population specials, 11 WM buildings need their
  raw vicinity resource, religion, coast, ...). Not a fault; the AI game (B5) shows which are built.
- **Ruling 29 b (closed by the coordinator)**: on the round-11 grid the Crowdfunding Platform (Direct Merchandising,
  column 130, obsolete column 149) is constructible in columns 130-148 in a city without Blockchain Financial Services
  (visible from column 126); refused in a city that has Blockchain - the same as on today's grid (115 / 111).
- **ALLJ PASS**: all 26 projects visible in some column. **JB PASS**: Gregorian Calendar / Siku Quanshu / Seabed 2030
  cannot be started before anyone made Julian Calendar / Yongle Encyclopedia / Bathymetric Chart, and can after.
- **TRAD PASS (r11b2_trad)**: 30 of 30 capstones give their tradition through the engine's own path for a unit trained
  in the city (CvCity::addProductionExperience -> assignPromotionsFromBuildingChecked, CvCity.cpp 3278 / 23239).
  (First run 0 / 30 was a test fault: it pre-filtered units with CyUnit.isPromotionValid, which the free path does not
  use; the tradition promotions have TechPrereq TECH_DUMMY.)
- **UM: FAULT (minor, content - for a decision)**: 74 round-11 units with FreePromotions created, 68 hold all; 6 air
  units LACK some: Stratospheric Balloon (SENTRY, SENTRY2), High-Altitude Pseudo-Satellite and Scramjet Recon Drone
  (SENTRY 1-3), and UM's Lafayette Escadrille, Flying Tigers, No. 303 Squadron (INTERCEPTION1). Control: core
  UNIT_RECON_PLANE / SR71 / DRONE lose their free SENTRY promotions in the same way (engine behaviour for these
  promotion lines on aircraft), so the units work, but their pedia promises promotions they never get.
  INTERCEPTION1 is given free by no core unit. Fix needs a choice (drop the six promotion lines from the generators,
  or give other promotions) - not changed.

### B3 - the Python batch LG (HzGrandeur)
New Sol Duel game, every seat AI (`r11b3_lg`, second run after two test fixes) and its reload (`r11b3_reload`):
**17 OK / 0 FAIL, then 3 OK / 0 FAIL; PythonErr.log empty.**
- G1 `selfCheck()` = [], tables 69 capstones / 60 stories / 14 prospect resources.
- G2 turns 1-4 (no column-25 technology): the pulse was never called (0 calls), no "HzGrandeur:" line.
- G3 TECH_TRADE (column 25) at turn 5: the pulse runs; the prospectors looked at 14 resources; on this NEW Duel map the
  engine had placed 12 of 14 - Tamarind and Carnauba had no copy, and because no seat is human the record says
  ask 2 ("a game without a human seat") and Carnauba was placed once (turn 13, an "area" copy). (First run's expectation
  "none missing on a new map" was a test fault for a small map.)
- G4 Kiln capstone put into player 0's capital: the next turn an Age of 4 turns (Normal speed: length 4 / 3 -> the
  minimum 4), golden-age turns 4, agesReport shows the turn; message "The Age of the Kiln has begun in Rome. A golden
  age of 4 turns begins."
- G5 Guild capstone during the golden age: lengthened, 2 -> 5 turns (= remaining 2 - 1 + 4); "Our golden age is
  lengthened by 4 turns."
- G6 three capstones in one turn: three Ages on turns 13, 14, 15 (one per turn).
- G8 two AIs (one met by team 0, one placed 28 plots away and never met), each given a capstone (and TECH_TRADE - the
  pulse is gated per team on a column-25 technology; first run forgot that, test fault): both got one Age (golden age
  0 -> 3); player 0 was told once of the met civilization's Age ("The Age of the Kiln has begun in Scandinavia.", no
  arrow) and never of the unmet one.
- POPUP: no LG event (pulse / surveyors) on record for any player = no popup. COST: the pulse for all players together
  5.6 ms per turn on average, 19.9 ms at most (Duel, 17 turns).
- G7: saved at turn 22 (890,750 bytes), reloaded: the record held player 0's 5 proclaimed capstones with their turns;
  three turns later no Age repeated and the record unchanged.

### B4 - the 60 stories (`r11b4_story`): PASS, 66 OK / 0 FAIL, PythonErr empty
- S1 the pacer `hzGrandeurStoryTurn` over turns 1-96 (5,760 calls): True exactly on each story's slot ((8 x rank + 2)
  % 48), never otherwise; six stories in each of the ten eras, no two of one era on one slot; game turn put back.
- S2 all 60: one event each as in the XML, popup / news / choice texts resolve, the event picture is a file on disk,
  iWeight -1, bPickCity, PythonCanDo hzGrandeurStoryTurn, the one choice costs nothing.
- S3 all 60 fired by the engine's own code (CyPlayer.trigger) for player 0 at their technology column (techs granted
  column by column; the city given the coast plot five stories ask for): one turn OFF the slot nothing fired, ON the
  slot each fired and its effect was found once as the XML states (gold within its range, happy turns, happiness,
  health, free specialists); no ObsoleteTech known before the story's own column; HzGrandeur._errors empty.

### Tool fault found and fixed (21:25)
The first `r11b3_sy` driver died 12 s after its launch with a JSONDecodeError reading `bench\state.json`: my watchers
(memwatch11, bgguard) called `bench.running()`, which WRITES state.json when it claims the game pid, racing with
bench.py's own read. `bench.py finish` ran at once ("saves checked: 344 files, 0 new, 0 changed, 0 missing", no game
had appeared, settings restored). Fix: `r11tools\ownpid.py` (read-only lookup by the same rule, retrying a half-written
file) used by both watchers; bench.py itself unchanged. Earlier runs were not affected (their outputs complete).

B3 on copies of the player's save (Giant, Snail, turn 1500, column 24; player 0 on AI autoplay; no recalculation):
- **G9 / G9b, choice yes (`r11b3_sy`, test switch setTestMode(True, 0)): PASS** (the one FAIL line of the run is a test
  fault, corrected for the next runs: it counted the bGlobal event on record at the END, but the engine keeps it on
  record only in turns 1514-1516). Gate TECH_HZ_LIME_MORTAR (column 25) given at load. Turn 1501 first look: "14 of 14
  new map resources looked at have no copy on the map"; reading turns 1502-1513 (12 turns, then done); **the question
  came ONCE, turn 1514** (event on record for all players from then, as bGlobal), "answered yes by player 0 (turn
  1514)"; nothing placed before the answer; **from turn 1515 exactly one deposit per game turn**: 1515 Bitumen at (50,
  75) as player 0's GUARANTEE copy (Bitumen's reveal tech is the gate tech), then one "area" copy each of Cedar,
  Cardamom, Shea, Alfalfa, Cowrie, Herring, Tamarind, Lignum Vitae, Trepang, Eider (turns 1516-1525). Every deposit
  checked on the map in its turn: the resource stands, no city, no improvement (primary or complementary), no other
  copy of it touching - **0 problems**. Wanted counts rolled once (e.g. Cedar 23, Cardamom 13, Bitumen 4 + 1
  guarantee). Saved at turn 1524 to a new name (2,727,838 bytes); PythonErr empty.
- **Cost of the map reading on the Giant map** (player 0's pulse, which does the prospecting step): reading turns
  8.9-48.6 ms (first reading turn 48.6, then 11-25), placing turns 2-5 ms, mean 11.3 ms over 23 turns - **under the
  review's 50 ms target**.
- **G9b reload (`r11b3_sr`, the yes-save loaded at turn 1524): PASS, 3 OK.** Record intact (ask 1, wanted counts the
  same); no deposit in the reload turn; no second question / answer; the map is read again silently (turns 1524-1537),
  then deposits resume one per turn from turn 1538 (Eider, Sisal, Carnauba, Monazite, then "more" copies of Cedar).
- **G9c choice no (`r11b3_sn`, setTestMode(True, 2)): PASS, 4 OK.** The question came once (turn 1514, after the same
  reading), the AI could only take choice 2: "answered no", record ask 0; no deposit in the 6 turns after (the record
  is settled done / gall 1 at once, so the prospectors never place anything again); round 7's prospector set (31
  resources) holds none of WM's 14 (LG's HzTapestry patch works).
- **G9a under AI autoplay, no test switch (`r11b3_sa`, review item B5): PASS, 4 OK.** 20 turns past the gate: the
  reading ran (turns 1502-1514), but no question, no answer on record (ask absent), no deposit, no "a game without a
  human seat" line - the human seat on autoplay still counts as human (review finding 1 fixed).
  Reading cost here: first reading turn 62.0 ms (one turn above the 50 ms target), then 6-19 ms, mean 11.9 ms.
- Not run: G12 (an old save with many capstones - the 161-city game save is not in the folder any more / not
  requested); G11 is part of B6's pictures; G10 is in B5.

### B5 - moving games under AI autoplay
- **New game (`r11b5_new`): C2C_Sol Standard, 8 AIs, Prehistoric start, 150 turns: PASS (stability).** No exception
  (PythonErr empty, HzGrandeur._errors empty), no hang, no dialog box; turn time mean 6.5 s, median 5.3 s, max 30.4 s
  (PC under other load). As expected at Normal speed no AI reached column 25 in 150 turns: 0 round-11 technologies,
  nothing round-11 made, Language 0 -> 1 (Native Language) for every AI, the three new ladders stay on their defaults;
  0 story firings (G10 trivially holds). (Release builds have no asserts - FAssert is compiled out; "no assert" =
  no error box.)
- **Late game (`r11b5_late`): C2C_Sol Standard, Industrial-era start (game turn 740), 8 AIs, 60 turns: PASS
  (stability), PythonErr empty, HzGrandeur._errors empty; turn mean 15.3 s.** The era start gives every AI 577
  technologies incl. **82 of round 11**; in 60 turns the AIs researched almost nothing more (one team +1) - their
  empires are 2-4 cities (an advanced start), so research in this game is stagnant (round 8's lesson: research is
  only judged in a moving game); RES therefore says nothing about AI interest in round-11 techs.
  - **LADDER - the AIs DO adopt the new civics** (rung at the start -> highest held; rung = place in the category by
    technology column): Language 0 -> 4..7 (18 rungs), **Family 0 -> 5 for all 8** (11 rungs), **Urbanism 0 -> 3..4**,
    **Doctrine 0 -> 4 for all 8**. (Per AI in `out\r11b5_late\ai_civics.tsv`.)
  - **G10 PASS**: 63 round-11 story firings (the 8 AIs), every one on a slot turn (turn % 48 in 2 10 18 26 34 42),
    never two of one era in one turn for one player.
  - MAKE: round-11 items made: buildings 3 types / 5 copies (Mill Village 2, Hall of Strategists 2, Collegium Schola
    1), units 3 types / 117 (**Opera Company 115**, White Company 1, Musketeers of the Guard 1), projects 0,
    corporations 0. `ai_never.tsv`: 305 items whose technology the AIs had were made by nobody in 60 turns (tiny
    empires, 60 turns). The Opera Company is the round-11 upgrade target of the core Entertainer (UC merge edge), so
    it takes the Entertainer's place in the build list once trainable - whether 115 is more than the AIs train
    Entertainers without round 11 is checked with a 30-turn pair of runs with full tallies (stage / base).
- B5 pair for the Opera Company question: `r11b5_late30` (stage, 30 turns, full tallies): ALL units trained 23 (5
  types): **Opera Company 16**, Obsidian Swordsman 4, Shepherd 1, Ren. Imperial Guard 1, White Company 1; ALL
  buildings 125 (39 types); Family / Doctrine / Urbanism climbed as in the 60-turn run; G10 18 firings all on slots.
  The base run of the same game without the stage (`r11b5_late30base`) comes after B8.

### B6 - pictures (ONE foreground session, 2026-11-28 23:53 - 2026-11-29 01:27; every run brought the game window in
front only when its scenario had loaded and gave the foreground back afterwards - "foreground: already back with
class Chrome_WidgetWin_1"; the session was unlocked, display woken by the one-pixel nudge)
Runs: `r11b6_screens` (1600x900), `r11b6_s1366` (1366x768), `r11b6_s1920` (1920x1080): 17 of 17 pictures each;
`r11b6_city` / `r11b6_city2` / `r11b6_city3` (1600x900) and `r11b6_citylow` (1024x768): 15 of 16 each (city_tab3 =
tab2, rejected as unchanged); `r11b6_recalc`: 3 of 3. Two runs ended "FRONT FAILED" before any picture
(`r11b6_citylow` first try, `r11b6_city2` first try: the window was busy granting 1,311 techs when the front switch
came - Windows put its "Ghost" window in front, the bench stopped cleanly and gave the foreground back); fixed by
bringing the window in front only after the heavy part ("ctl:frontwhen=PIC WN:").
- **Technology screen at 181 columns: usable, PASS.** Whole tree 82,746 px wide at 1600 (75,921 at 1366, 92,200 at
  1920), scroll sweep in 80 steps and past both ends without an exception at all three widths. Looked at:
  `out\r11b6_screens\shots\tree_col001_first / col025 / col030 / col060 / col100 / col140 / col165 / col181_last` -
  boxes, buttons and arrows draw cleanly, no overlap, nothing off the panel; the last column (Kardashev Ascension,
  181) draws with its arrow from Stellar Engine; the era strip at the bottom shows 12 eras. The three LONGEST arrows:
  Heliophysics -> Star Lifting (61 columns), Camelid Domestication -> Cavalry Tactics (51), Mummification ->
  Archeology (48): `tree_arrow1..3_*` - the long lines run as straight horizontal lines between the box rows, readable
  (at 1600 about 3.5 columns per screen, so a long arrow is followed by scrolling, as before). At 1366x768: 10 rows
  fit, some long tech names are clipped inside their box (live boxes, e.g. "Furniture Makin" - as before round 11).
- **Civics screen**: list display (the player's setting) = all categories in one scroll list, Government first;
  icon display: every row of 21 civics fits inside the panel at 1366, 1600 and 1920 (`civics_type_b`), the new
  categories further down the scroll list. **Foreign Advisor, Info tab: 21 civic columns + "Favorite Civics" fit at
  1366 and 1600 (titles "Fam." "Urb." "Doct."); at 1920x1080 the row overflows by about one column: the title "Favorite
  Civics" is clipped at the right edge and a horizontal scroll bar appears** (`out\r11b6_s1920\shots\
  foreign_advisor_info.png`) - FAULT, minor, LG's screen patch: its step formula leaves 1920 at the unchanged 72 px
  (`(xRes - 46) // (iCivicOptions + 5)` = 72); `+ 6` instead of `+ 5` would give 69 px and fit. Not changed (needs a
  re-stage and a picture re-test).
- **City screen with WM resources** (`r11b6_city3\shots\city_tab1.png` at 1600, `r11b6_citylow\shots\city_tab1.png`
  at 1024x768): the resource list shows all 14 WM resources (Alfalfa, Bitumen, Cardamom, Carnauba Palm, Cedar, Cowrie
  Shells, Eider Ducks, Herring, Lignum Vitae, Monazite Sands, Shea, Sisal, Tamarind, Trepang) each with its own small
  glyph, at both sizes (1024x768 uses the smaller font set - UNVERIFIED which texture the exe picks; the glyphs are
  drawn and distinct). Civilopedia page of Cedar (`pedia_wm_cedar.png`): icon, latitude, improvements, history text.
- **JC**: Peruzzi Company headquarters in the city: the corporation icon (scales) with the headquarters STAR in the
  city screen's top right (`city_tab1.png`); its Civilopedia page (`pedia_jc_peruzzi.png`) with consumed resources,
  effect, history, HQ building and executive unit.
- **WN improvements drawn, no crash** (`r11b6_city3\shots\wn_1_close.png` Summer Pasture - a herders' tent camp;
  `wn_2_close.png` Cattle Ranch - farmstead with barn and a cattle pen; `wn_3_close.png` Tuntian - a palisaded farm
  village): all three models load and draw at close zoom; KFM / NIF fine.
- **Six wonder splashes** (`r11b6_city\shots\splash_*.png`: Pyramids of Meroe, Ananda Temple, Gattamelata, Pueblo
  Bonito, Shuowen Jiezi, Valley of the Temples): picture, name, effects text, cost - all draw. (`r11b6_city2` hit the
  known half-made WonderMovieScreen state after a close call - 4 HOOKERROR lines in the bench's own splash helper, not
  in the game's code; the third run had none.)
- **Build list with round-11 units** (`r11b6_city3\shots\city_build_list.png`): six round-11 units the city can train
  queued: Epigraphic Expedition, Eclipse Expedition, Laser Point-Defence Battery, White Company, Directed-Energy
  Destroyer, Mobile Offshore Base - listed with turns.
- The first city runs (`r11b6_city`, `city2`) had the era popup "You have entered the ... era!" over the map (the
  granted techs; a test artefact - the grant now runs on AI autoplay so the popup is not queued).
- **The recalculation question** (`r11b6_recalc`): picture `recalc_popup.png` = "Should the modifiers be
  recalculated?" (Yes / No; the text mentions Ctrl-Shift-T); **ONE guarded click on Yes** into the bench's own game
  window (`r11tools\click11.py`: foreground = the game window, point over the game process, cursor put back; "OK
  lclick client (1379,302) of 1600x900"). Afterwards (`after_click.png`) the popup is gone and the player's rates
  changed from research +692 / gold +151 to **+721 / +176** per turn (the recalculation applied); the game was saved
  to a NEW name in the bench's folder: `bench\r11saves\b6_recalculated.CivBeyondSwordSave` (2,683,724 bytes).
- Not taken: the tile help text of a WM resource under the pointer (needs mouse-hover over a map tile) - owed by hand.

### B7 - the player's game (on the save copy RECALCULATED in B6, `bench\r11saves\b6_recalculated`)
- `r11b7_stage` (stage on): loads, 10 turns under AI autoplay (1500 -> 1510), PythonErr empty.
- LANG: the stage does not carry ladder v2 - the game shows the v1 numbers for the core rungs plus round 11's new
  rungs (see B1: Native 6/6, Trade 13/13, Interpreters 19/19, Sacred 22/23, Vernacular 24/26, Standard Tongue 28/29,
  Language Academies 26/28, Codified 30/30, Auxiliary 38/38, World Language 37/37, Multilingualism 41/41,
  Machine-Aided Translation 50/50 ...). The player holds Native Language. With v2 (install step L3) the old rungs
  become Codified 34/35, World Language 44/44, Universal Translator 61/61, Telepathic 70/70, Xenosemiotic 82/90.
- FRONT - the first round-11 technologies the player meets, cost for the player's team (Snail, the save's own
  modifiers): column 33 Fish Salting / Goldsmithing / Camel Saddles 16,830 each (= the 6 other techs of column 33:
  16,830); column 34 New Year Festivals / Daughter Colonies / Pastoral Nomadism 17,415 (no other tech in column 34;
  neighbours: column 32 15,660, column 35 24,060); column 40 Star Catalogues 38,760 (= column 40's others), column 41
  Mixed Constitution 40,740 (= column 41's). **Round-11 techs cost exactly what their column's live techs cost.**
  No round-11 technology lies in columns 25-32.
- TURNS with the stage: wall time per turn 10.4-22.2 s, **mean 15.2 s** (10 turns, the game kept behind the player's
  windows; other programs loading the PC).

### B8 - the stage OFF (2026-11-29 01:34): CLEAN
- `test_stage.py remove` exit 0: core tech file reverted (1,106,602 bytes, sha256 009688077074), LG blocks removed from
  CvRandomEventInterface / CvForeignAdvisor / CvCivicsScreen / HzTapestry, "the round-8 module tech file is back
  (VERIFIED byte-identical)", "= the archived round-8 unit ...: VERIFIED", "core tech file: VERIFIED byte-identical
  ... sha256 9c28ee51c2d65b86", both fonts VERIFIED byte-identical, **"test install removed: 1697 files, 0 empty art
  folders, 10 changed mod files checked"**.
- `fingerprint.py diff tools\fp_before_teststage_r11.json tools\fp_after_teststage_r11.json`: **added 0, removed 0,
  changed 0, unchanged 7280**.
- `integrate.py check --deep`: **exit 0**, files 4,687 all same, generation installed r8.
- `dllswap status`: in use rebuilt14. No stage manifest.
- TURNS without the stage, right after B8 (`r11b7_base`, a fresh copy of the player's save - made with the installed
  assets, so no recalculation question): wall time per turn 28.1-88.4 s, mean 60.2 s - FOUR times SLOWER than the
  stage run just before it (15.2 s). **Not a measurement of round 11**: the PC's total CPU load was 73-100 % from other
  programs while it ran (Get-Counter 01:59), and every run here varies 2-6x with that load (B1: 25-101 s with the
  stage, the dry run without it 8-12 s). What the timings DO show: the stage does not make turns of the player's game
  slower than they are without it on this PC today; a clean comparison needs a quiet PC (smoke-test list).

### B5 addendum - the Opera Company pair (after B8)
`r11b5_late30base` (the same Industrial-start game WITHOUT round 11, 30 turns): ALL units trained 42 - **Entertainer
27**, Obsidian Axeman 6, Obsidian Swordsman 4, ...; buildings 143 (34 types). With the stage (`r11b5_late30`): Opera
Company 16, no Entertainer, 23 units; buildings 125. **The Opera Company simply takes the Entertainer's place (its
upgrade target) and is trained LESS often - not an AI fault.** (An Industrial-era start writes one autosave under its
own name into the player's folder: bench.py moved it out to `bench\run_saves\r11b5_late30base`, as known.)

## VERDICT (2026-11-29 02:25)
**Install after one decision** (two minor content faults are open, neither blocks play; nothing crashed, no Python
error in any of 35 runs, memory margin ~800 MB):
- PASS: B1 (loads clean, memory +36..56 MB, save plays / saves / reloads), B2 (all 1,469 Types; compare 0 FAILED;
  tech tree = weave, all 1,342 reachable; no unit hidden at birth, 0 new hiding problems against today's game; 30/30
  traditions; JB chains; categories), B3 (LG G1-G9c all pass on a new game and on the player's save; reading cost
  max 48-62 ms on one turn, mean 11-12 ms), B4 (60/60 stories, 66 OK), B5 (150 + 60 turns stable; AIs climb Family /
  Urbanism / Doctrine / Language; stories on slots), B6 (tech screen at 181 columns usable at 1366-1920, glyphs,
  WN models, splashes, JC, recalculation), B8 (stage off, 0/0/0, check --deep 0).
- OPEN, for the coordinator: (1) **UM / UR air units' free promotions** SENTRY 1-3 (Stratospheric Balloon, HAPS,
  Scramjet Recon Drone) and INTERCEPTION1 (Lafayette Escadrille, Flying Tigers, No. 303 Squadron) are dropped by the
  engine at creation (core recon aircraft lose SENTRY the same way) - drop them from the generators or give other
  promotions; (2) **Foreign Advisor at 1920x1080** overflows by about one column (LG's step formula; `+ 6` instead of
  `+ 5` in patch_screens_LG.md would fit; needs a re-stage and one picture).
- NOT RUN / owed by hand (smoke-test list): turn time with / without round 11 on a QUIET PC (tonight's PC load made the
  pair meaningless); the tile help text of a WM resource under the pointer; the surveyors' question as a human sees it
  (popup text, picture, help "14 kinds ..."); G12 (an old save with many capstones).
