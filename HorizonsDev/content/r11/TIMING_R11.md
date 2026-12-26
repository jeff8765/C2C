# Round 11 "Grandeur" - turn time WITH and WITHOUT round 11 on a quiet PC (timing engineer `r11-timing`, 2026-11-29)

Written as I go (a restart picks up from here). Plan: phase A1 (round 11 installed) -> phase B (round 11 REALLY removed,
INSTALL_R11.md "Removal of round 11" D1-D4) -> phase A2 (installed again, Step 3 recipe, ladder v2). In every phase the
same three scenarios, same order, same launcher options, game window behind (bgguard), NORMAL priority (memwatch11 with
`--boost 0`), CPU load sampled every ~10 s: P (the player's save copy, 12 turns, twice), G (new C2C_Sol Giant game,
Snail, the player's options, 40 turns), L (Industrial-start Standard game of B5, 30 turns). Times are local.

## State at start (2026-11-29 09:37)
- `Get-Process Civ4BeyondSword`: none.
- `python engine\dllswap.py status`: **in use: rebuilt14** (10407936 bytes, sha1 dcd90ab698c5).
- `python tools\test_stage.py status`: **no test install in place**.
- `python bench\bench.py status`: state {'dirty': False, 'last': 'r11i_play'} running [] control file False.
- `python tools\integrate.py check --deep`: **exit 0**, "files: 6383 {'same': 6383}", "round 11: final/ carries 58
  batches ...; installed 58 ...; round-10 state archive: 23 files", "generation installed: r11; final/ carries: r11",
  tech unit "installed: 944 core technologies + 518".
- `python tools\language_ladder.py --check`: state: v2.
- HorizonsDev attributes: Hidden, Directory. C: 224 GB free. 16 logical processors (one fully busy core = 6.25 % of total).
- CPU load (Get-Counter, 3 s sample): **total 15.5 %**; top: wmiprvse 4.2 % (the counter query itself), besclient
  3.3 %, svchost 2.2 %, System 1.8 %, the rest < 1 %. The PC is quiet.

## Method and tools (new files, nothing existing changed)
- `bench\scenarios\timing_r11.py` - neutral scenario for all three scenarios in all phases (no round-11 code, no
  per-turn work): logs the state at the start and at the end (players alive, cities, units, buildings = sum of
  CyCity.getNumBuildings, population, per-PC-player rows); `scn_keepauto=1` keeps player 0 on AI autoplay (save);
  `scn_hold=60 scn_play=1` (G) holds the new game still 60 s ("R11MEM settled" for memwatch11), then puts player 0 on
  AI autoplay; ends after `scn_turns` turns. Turn wall times = the hook's own `T <turn> <s>` lines in bench.log.
- `bench\r11tools\go_timing.ps1 <run> <kind>` - go.ps1's recipe (no game running check, Fresh save-copy check,
  memwatch11 `--boost 0`, bgguard) + `loadwatch11.ps1` beside every run.
- `bench\r11tools\loadwatch11.ps1` - every ~10 s: total CPU, the bench game's own CPU (both in % of the whole PC) and
  the top other processes -> `runs\load_<run>.txt`.
- `bench\r11tools\timing_stats.py <run>` - per run: turn times (first turn after start / load separately), mean,
  median, min, max, total, memory peak, INIT / start, load of other programs in the timed window, CLEAN verdict
  (not clean = other programs above 25 % of total CPU for >= 3 consecutive samples, i.e. a sustained 30 s stretch).

## Phase A1 - round 11 installed (as at the start)

### The recalculated save (run `r11t_recalc`, 09:41-09:46, the ONE foreground session of this work)
- `go_timing.ps1 -Run r11t_recalc -Kind RECALC` = B6R's recipe on the INSTALLED game (1600x900, ctl:front=1 after
  "SCENARIO loaded", no bgguard): a Fresh copy of the player's save (sha1 301A042B48D1 checked) loaded; picture
  `bench\out\r11t_recalc\shots\recalc_popup.png` = "Should the modifiers be recalculated?" (the stage-made
  b6_recalculated would ask too: the asset checksum changed with ladder v2 / decisions 31-32 - CvInitCore::checkVersions).
- ONE guarded click (`click11.py lclick 0.8624 0.3359`): "OK lclick client (1378,301) of 1600x900 ... inputs 2; cursor
  put back"; then recalc_go.txt. `after_click.png`: popup gone, research +692 -> **+721**, gold +151 -> **+176** (as B6).
- Saved to a NEW name: `bench\r11saves\t_recalculated.CivBeyondSwordSave` (2,682,240 bytes, sha1 490D35D24C3E...).
  The save carries the installed game's asset checksum, so it does not ask on the installed game.
- "foreground: already back with class Chrome_WidgetWin_1"; saves checked 334 files, 0 new (the 2 changed / 10 missing
  engine autosaves restored as in every run), no "!!! PLAYER SAVE" line; the player's autosave still sha1 301A042B48D1.

### Runs of phase A1 (`phase_timing.ps1 -Phase a1 -Save recal`; P = copy of t_recalculated, sha1 checked per run)
Full per-run blocks: `python bench\r11tools\timing_stats.py <run>`; table `bench\r11tools\runs\timing_runs.tsv`.
- **r11t_a1_p1** (09:46-09:50): 12 turns 1500 -> 1512; first turn after the load T 1500 = 8.7 s (left out); the other
  11: **mean 8.51 s, median 8.93 s**, min 5.91, max 11.03, total 93.6 s. INIT 64 s, save load 2 s; peak virtual
  3,188 MB, peak working set 1,594 MB. Load: whole PC 22.1 %, OTHER programs mean 15.0 % / max 21.2 %, never above
  25 % -> **CLEAN**; the game used ~1 core (102 %). State: 35 cities / 1,939 units / 3,086 buildings -> 35 / 1,930 /
  3,133. PythonErr 0 bytes; 0 HOOKERROR; saves 0 new, no "!!! PLAYER SAVE".
- **r11t_a1_p2** (09:50-09:54): T 1500 = 8.3 s (left out); the other 11: **mean 8.64 s, median 9.21 s**, min 5.95,
  max 11.14, total 95.0 s. Same end state as p1 (35 / 1,930 / 3,133 - the same game). Peak virtual 3,180 MB, working
  set 1,589 MB. Others mean 16.6 %, max 27.6 % (one sample) -> **CLEAN**.
- **r11t_a1_g** (09:54-10:00): INIT 73 s, INIT -> START NEW 68 s; memory at "settled" virtual **2,945 MB** (largest
  free 1,080 MB), peak virtual 3,031 MB, peak working set 1,382 MB. T 0 = 8.1 s (left out; the 60 s hold is NOT in it);
  the other 39 turns: mean 2.54 s, median 2.38 s, min 1.45, max 6.15, total 99.1 s. End (turn 40): 20 players, 14
  cities, 396 units, 107 buildings, pop 14. Load: other programs mean 31.6 %, max 62.5 %, 3 consecutive samples above
  25 % (Office Click-to-Run updating, BackgroundDownload, svchost, explorer 20 % at 09:59) -> **NOT CLEAN - repeated
  as r11t_a1_g2**.
- **r11t_a1_l** (10:00-10:04): INIT 69 s, INIT -> START NEW 47 s; T 740 = 8.5 s (left out); the other 29: **mean
  3.56 s, median 3.57 s**, min 2.05, max 4.46, total 103.2 s. End (turn 770): 14 players, 21 cities, 337 units, 904
  buildings, pop 93. Peak virtual 2,957 MB, working set 1,361 MB. Others mean 16.0 %, max 18.4 % -> **CLEAN**. The
  Industrial start's autosave was moved out by bench.py to `bench\run_saves\r11t_a1_l` ("1 new" = that file; no
  "!!! PLAYER SAVE").
- **r11t_a1_g2** (10:04-10:09, the repeat of the not-clean G): INIT 69 s, INIT -> START NEW 55 s; "settled" virtual
  **2,945 MB** (largest free 1,081 MB), peak virtual 3,031 MB, peak working set 1,379 MB (the "smallest largest-free
  20 MB" in its SUMMARY is the sample taken while the process was exiting - virtual 321 MB - not a game state). T 0 =
  7.3 s; the other 39: **mean 2.01 s, median 1.92 s**, min 1.18, max 3.20, total 78.4 s. End state identical to g
  (14 cities, 396 units, 107 buildings, pop 14). Others mean 18.7 %, max 31.8 % (one sample) -> **CLEAN**. The clean
  run is 21 % faster than the not-clean one (2.54 s): the size of the load effect on these short turns.
- Phase A1 ended 10:09. Summary (clean runs): P 8.51 / 8.64 s, G 2.01 s, L 3.56 s (means of the turns after the first).

## Phase B - the REAL removal of round 11 (2026-11-29 10:10-10:20; first proof of the removal on the real game)
No Civ4BeyondSword process before each step; bench state clean; no test install.
- Fingerprint of the installed state: `python tools\fingerprint.py take tools\fp_installed_r11_timing.json --art` ->
  "8976 files fingerprinted" (= F2 of the install).
- **D1** `python tools\integrate.py remove RW RP ... LG KZ` (all 58, the exact command; output 243 lines in
  `scratchpad\d1_remove.log`): **exit 0, no "!!!" line**. "tech unit: taking the core patch off (before the round-11
  files go and round 8's unit comes back)"; 9 re-home lines "N re-homed lines put back to their old technology" (BQ 1,
  CI 1, CN 2, CU 1, HC 1, HR 1, MB 2, QC 1, TR 1); "removed 1511 pictures and models that only the removed batches
  used"; "round-10 state: files of the round-10 game put back (...backups\r10_state)" with 23 lines - "back as round 10
  had it": TI, TY concepts, VB, guide texts AG BK KY QG TY XX; "already as round 10 had it": BQ CI CN CU HC HR MB QC TR,
  the two art-define files, HzTapestry.py, both fonts; "tech unit: the archived round-8 unit comes back
  (...tools\tech_units\r8)", preflight ok (316 new technologies), **"tech unit swapped: r8 (316 technologies), core
  tech file sha 9c28ee51c2d6"**; **"removed 183 files of batches RW ... KZ, 887 art-define entries, 15.."**; the NOTE on
  saves. = every "right:" item.
- **D2** `python tools\language_ladder.py` -> **"v1 applied: 10 numbers changed, 183 civics in the file"** (Codified
  34/35 -> 30/30, World Language 44/44 -> 37/37, Universal Translator 61/61 -> 50/50, Telepathic 70/70 -> 60/60,
  Xenosemiotic 82/90 -> 70/80). `--check`: every rung "v1", "v1 applied already: nothing to do".
- **D3** `$env:HZ_FINAL_ROOT='backups\final_r10_0312'; python tools\integrate.py check --deep; Remove-Item
  Env:HZ_FINAL_ROOT` -> **exit 0, "files: 4687 {'same': 4687}"**, "generation installed: r8; final/ carries: r8",
  round 10 installed 8.
- **D4** `fingerprint.py take tools\fp_after_remove_r11.json --art` -> "7280 files fingerprinted"; `fingerprint.py diff
  tools\fingerprint_before_install_r11.json tools\fp_after_remove_r11.json` -> **"added 0, removed 0, changed 0,
  unchanged 7274, touched (same bytes, other time) 6"** (time-only: HzAtlas.py, CvRandomEventInterface.py,
  CvCivicsScreen.py, CvForeignAdvisor.py, CIV4CivicInfos.xml, CIV4TechInfos.xml).
- **Removal of round 11 on the real game: PASS, no deviation.** D5 / D6 not run (staging unchanged, as briefed).

### Runs of phase B (round 11 removed; `phase_timing.ps1 -Phase b -Save orig`, 10:12-10:29; P = Fresh copies of the
player's original save, sha1 301A042B48D1 checked, made with these assets - no recalculation question)
- **r11t_b_p1**: T 1500 = 7.6 s (left out); the other 11: **mean 7.87 s, median 7.55 s**, min 5.19, max 10.64, total
  86.6 s. INIT 60 s, load 4 s; peak virtual 3,126 MB, working set 1,525 MB. End 35 cities / 1,917 units / 3,129
  buildings / pop 136. Others mean 14.9 %, max 18.4 % -> **CLEAN**.
- **r11t_b_p2**: T 1500 = 7.9 s; the other 11: **mean 7.59 s, median 7.46 s**, min 5.52, max 9.98, total 83.5 s.
  Peak virtual 3,105 MB, working set 1,520 MB (its "last sample" line in the SUMMARY is the exiting process). Same end
  state as b_p1. Others mean 15.3 %, max 17.1 % -> **CLEAN**.
- **r11t_b_g**: INIT 60 s, INIT -> START NEW 53 s; "settled" virtual **2,890 MB** (largest free 1,144 MB), peak
  virtual 2,978 MB, working set 1,347 MB. T 0 = 6.4 s; the other 39: **mean 1.97 s, median 1.82 s**, min 1.22, max
  3.54, total 76.7 s. End: 14 cities, 419 units, 116 buildings, pop 14. Others mean 13.4 %, max 16.9 % -> **CLEAN**.
- **r11t_b_l**: INIT 62 s, INIT -> START NEW 43 s; T 740 = 8.4 s; the other 29: **mean 3.44 s, median 3.57 s**, min
  2.00, max 5.03, total 99.6 s. End (turn 770): 23 cities, 377 units, 982 buildings, pop 103. Peak virtual 2,930 MB,
  working set 1,342 MB. Others mean 14.7 %, max 25.1 % (one sample) -> **CLEAN**. Autosave moved out to
  `bench\run_saves\r11t_b_l`; no "!!! PLAYER SAVE".
- Every run: PythonErr 0 bytes, 0 HOOKERROR / FATAL, "DONE timing_r11".

## Phase A2 - round 11 installed again (2026-11-29 10:30-10:40)
INSTALL_PLAN_R11 section 3 from C1 on. F1 / K1 / A1 NOT re-run on purpose: final\ was never touched (it still carries
r11 - C1 below), `tools\fingerprint_before_install_r11.json` is the right key (D4 just proved the game equals it), and
re-assembling would only rebuild the same final\ in ~40 min. No Civ4 process before each step.
- **C1** `python tools\integrate.py check --dll rebuilt14` -> exit 0, **"files: 6383 {'same': 4663, 'CHANGE': 24,
  'new': 1696}"**, 24 "will replace" (BQ CI CN CU HC HR MB QC TR, TI VB, TX, TY, the two art-define files, HzTapestry.py,
  guide texts AG BK KY QG TY XX, both fonts; no FutureBuildings file), "round 11: final/ carries 58 batches ...;
  installed 0 (-)", "technology plan: final; archived round-8 unit ...: ok; fingerprint of the round-10 game ...:
  present", "generation installed: r8; final/ carries: r11", LG wrappers (8 functions) + 2 + 2 insertions "pending".
  = the install's C1, line for line.
- **I1** `python tools\integrate.py install --dll rebuilt14` -> exit 0 (89 lines, as the install; log
  `scratchpad\i1_reinstall.log`): "tech unit: the installed core patch is not what final/ gives - taking it off before
  the files change"; **"round-10 state: 23 files of the round-10 game archived ..."**; **"installed 1720 files (2 mod
  files replaced with backup, 22 pack files refreshed)"**; CvRandomEventInterface / CvForeignAdvisor / CvCivicsScreen
  "patched (existing backup kept)", HzTapestry.py "patched (pack file, no backup)"; "core tech file patched (1135164
  bytes, sha256 6c693afdeff9 ...)"; "verified: all 6383 files of final/Assets are installed byte for byte ...";
  "verified: tech unit whole - installed: 944 core technologies + 518 ...". No warning.
- **V1** `check --deep --dll rebuilt14` -> exit 0, "files: 6383 {'same': 6383}", round 11 installed 58, "generation
  installed: r11". **I2** second install -> exit 0, **"installed 0 files (0 mod files replaced with backup, 0 pack files
  refreshed)"**, both "verified" lines.
- **L3** `python tools\language_ladder.py --v2` -> **"v2 applied: 10 numbers changed, 183 civics in the file"**;
  `--check` -> **"state: v2 (decision 6.4)"**.
- `python tools\integrate.py check --deep` -> **exit 0**, "files: 6383 {'same': 6383}", **"generation installed: r11"**,
  round 11 **58 batches installed**.
- `fingerprint.py take tools\fp_reinstalled_r11_timing.json --art` -> "8976 files fingerprinted"; `fingerprint.py diff
  tools\fp_installed_r11_timing.json tools\fp_reinstalled_r11_timing.json` -> **"added 0, removed 0, changed 0,
  unchanged 8969, touched (same bytes, other time) 7"** (time-only: HzAtlas.py, HzTapestry.py, the three LG-patched
  core Python files, CIV4CivicInfos.xml, CIV4TechInfos.xml). **The game is byte for byte the round-11 install again.**

### Runs of phase A2 (round 11 installed again; `phase_timing.ps1 -Phase a2 -Save recal`, 10:33-10:52)
t_recalculated loaded without a question (the reinstalled assets are byte-identical, so the save's asset checksum
matches); A2's games are the SAME games as A1's (identical end states), so A1 -> A2 differences are PC drift only.
- **r11t_a2_p1**: T 1500 = 9.5 s; the other 11: **mean 9.29 s, median 9.88 s**, min 6.20, max 11.93, total 102.2 s.
  INIT 78 s, load 2 s; peak virtual 3,187 MB, working set 1,586 MB. End 35 / 1,930 / 3,133 (= A1). Others mean
  15.0 %, max 21.4 % -> **CLEAN**.
- **r11t_a2_p2**: T 1500 = 9.2 s; the other 11: **mean 9.66 s, median 10.27 s**, min 6.45, max 12.97, total 106.2 s.
  Peak virtual 3,196 MB, working set 1,596 MB. Others mean 20.6 % (svchost ~10 %), max 25.4 % (one sample) ->
  **CLEAN**.
- **r11t_a2_g**: INIT 71 s, INIT -> START NEW 57 s; "settled" virtual **2,930 MB** (largest free 1,096 MB), peak
  3,026 MB, working set 1,379 MB. T 0 = 8.3 s; the other 39: **mean 2.10 s, median 1.99 s**, min 1.37, max 3.56,
  total 81.9 s. End = A1's (14 cities, 396 units, 107 buildings). Others mean 20.9 %, max 24.9 % -> **CLEAN**.
- **r11t_a2_l**: INIT 71 s, INIT -> START NEW 51 s; T 740 = 9.1 s; the other 29: **mean 3.73 s, median 3.64 s**, min
  2.26, max 4.91, total 108.2 s. End = A1's (21 cities, 337 units, 904 buildings, pop 93). Peak virtual 2,961 MB.
  Others mean 20.6 %, max 26.4 % (one sample) -> **CLEAN**. Autosave moved out to `bench\run_saves\r11t_a2_l`.
- Every run: PythonErr 0 bytes, 0 HOOKERROR / FATAL, no "!!! PLAYER SAVE".

## Results (means / medians of the turns after the first; every run below CLEAN)

| scenario | A1 (round 11) | B (no round 11) | A2 (round 11) | A1 vs B | A2 vs B |
|---|---|---|---|---|---|
| P player's save, run 1 | 8.51 / 8.93 | 7.87 / 7.55 | 9.29 / 9.88 | | |
| P player's save, run 2 | 8.64 / 9.21 | 7.59 / 7.46 | 9.66 / 10.27 | | |
| **P (both runs)** | **8.58** | **7.73** | **9.48** | **+11 %** | **+23 %** |
| G new Giant game, 40 turns | 2.01 / 1.92 (g2; not-clean g 2.54) | 1.97 / 1.82 | 2.10 / 1.99 | +2 % | +7 % |
| L Industrial start, 30 turns | 3.56 / 3.57 | 3.44 / 3.57 | 3.73 / 3.64 | +3 % | +8 % |

First turn after the start / load (left out above): P A1 8.7 / 8.3, B 7.6 / 7.9, A2 9.5 / 9.2 s; G 7.3 (g2) / 6.4 /
8.3 s; L 8.5 / 8.4 / 9.1 s.
Game size at the end (round 11 vs without - different assets give different AI choices, sizes comparable): P 35
cities / 1,930 units / 3,133 buildings vs 35 / 1,917 / 3,129; G 14 / 396 / 107 vs 14 / 419 / 116; L 21 / 337 / 904 vs
23 / 377 / 982 (the game without round 11 is slightly BIGGER in G and L, so its turns are not shorter for lack of work).
Memory and load times (round 11 vs without): P peak virtual 3,180-3,196 vs 3,105-3,126 MB (+55..90 MB); G "settled"
virtual 2,930-2,945 vs 2,890 MB (+40..55 MB), peak 3,026-3,031 vs 2,978 MB; INIT (launch -> main menu) 64-78 vs
60-62 s; G INIT -> start 55-68 vs 53 s; L 47-51 vs 43 s; save load 2-4 s both.
PC drift: A1 -> A2 the SAME games got 4-10 % slower (P +10 %, G +4 %, L +5 %) while other programs' mean load rose
from ~15 % to ~21 % (svchost); B ran between them at ~14-15 %. B lies BELOW both A brackets in all three scenarios.

**Verdict:** round 11 makes the turns of the player's game (turn 1500 save) about **1 s slower, +11 % against the A1
bracket and +23 % against A2 - roughly +15 % (8.6-9.5 s vs 7.7 s per turn)**; sure of the direction (all four
round-11 P runs are slower than both runs without it, and repeats of one game agree within 2-4 %), the size is
+-6 points because of the PC's drift. New early games (G) and the Industrial-start game (L) differ by only 2-8 %, the
size of the drift - no clear effect there. The likely cause for P is the larger info tables the AI walks every turn
(1,462 techs / 7,760 buildings / 2,415 units vs 1,260 / 7,188 / 2,235) - not measured here.
Note: on this quiet PC every turn is 2-7 x shorter than the bench owner's loaded-PC numbers (B7: 15 / 60 s).

## Final state (2026-11-29 10:55)
- No Civ4BeyondSword process; no watcher left (memwatch11 / bgguard / loadwatch11 / keepawake: none).
- `bench.py finish`: state {'dirty': False, 'last': 'r11t_a2_l'} running [] foreign []; control file False.
- `dllswap.py status`: in use rebuilt14. `test_stage.py status`: no test install in place.
- `integrate.py check --deep`: **exit 0**, "files: 6383 {'same': 6383}", "generation installed: r11", round 11
  installed 58. `language_ladder.py --check`: state v2.
- The player's autosave still sha1 301A042B48D1...; HorizonsDev: Hidden, Directory.
- New files: `bench\scenarios\timing_r11.py`, `bench\r11tools\go_timing.ps1`, `phase_timing.ps1`, `loadwatch11.ps1`,
  `timing_stats.py`, `waitfor.py`, `py24_timing.py`; `bench\r11saves\t_recalculated.CivBeyondSwordSave`;
  `tools\fp_installed_r11_timing.json`, `tools\fp_after_remove_r11.json`, `tools\fp_reinstalled_r11_timing.json`.
- Not done: F1 / K1 / A1 of the install were not re-run (final\ unchanged, see phase A2); D5 / D6 not run (as briefed).
