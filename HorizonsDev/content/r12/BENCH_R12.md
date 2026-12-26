# Round 12 "Worldwright" - bench record, stages B to E (bench owner `r12-bench`, from 2026-12-01 22:35)

Brief: `content\r12\BENCH_BRIEF_R12.md`. Probe record of stage A: `BENCH_PROBES_R12.md`. Installs: `INSTALL_R12.md`.
Every run: "RUN <name> STARTED" before, "RESTORED" after. Tools and scenarios: `content\r12\bench\`.

## State at the start of Stage B (22:35)
- **Act III is NOT installed**: attempt 3 stopped at C1 (BENCH_PROBES_R12.md section 8): the assembly regenerates round
  11's guide page from staging, where r12-tools' Act I re-home of the Polder now stands, so the page would name the raw
  key TECH_HZ_DIKES_AND_SLUICES. A tools-side fix is needed (not mine). Checked 22:33: `tools\gen_kz.py` unchanged (07:27),
  the two "hz-rehome r12" lines still in staging\WN. Stage B.1 (pictures on a stage) does not depend on it; B.2 (an
  assembly) will meet the same page and is checked again before it starts.
- No game, rebuilt14, no stage, bench clean, no assembly / proof running; the game = F1 (`fp\fp_before_stageB.json`,
  0 / 0 / 0); session unlocked.

## Stage B - Act II (Skylines)

### B.1 the six rebuilt models + Catalhoyuk's base
- Rebuilt models re-staged by r12-model-* (models_VK.tsv 22:19, models_VL.tsv 22:26; the nifs re-exported at those times).
- `test_stage.py install VK VL`: exit 0, 18 skyline lines, art define 3b4d6ae7892c -> **46293d3da46b** (new bytes: the rebuilt rows), 36 art files.
- RUN r12_B1_new STARTED 22:34:31 (PICTURES; new Duel map; b1 Nabta / Newgrange / Garden / Catalhoyuk, b2 Kilns / Ashoka / Lalibela, flat + hill)
- RESTORED 22:40 (r12_B1_new, stage still ON): clean, 32 of 32 pictures OK, 0 new saves, PythonErr 0, resmgr names no hz_wm file.
- RUN r12_B1_save STARTED 22:42:18 (PICTURES; copy of the newest save; nothing granted)
- RESTORED 22:48 (r12_B1_save): clean, 32 of 32 pictures OK, 0 new saves, PythonErr 0. Nothing granted; the units on
  the four pictured plots removed in the copy (never saved). Stage removed (22:49): exit 0, "VERIFIED byte-identical
  (sha256 3b4d6ae7892c)", "test install removed: 36 files, 18 empty art folders"; fingerprint `fp\fp_after_stageB1.json`
  vs F1: **added 0, removed 0, changed 0, unchanged 8977**; `integrate.py check` exit 0.

**B.1 verdicts** (sheets `bench\out\r12_B1_new\city_b1.png`, `city_b2.png`, crops `z_b1.png`, `z_b2.png`;
`bench\out\r12_B1_save\z_save.png`):

| model | verdict | what the pictures show now |
|---|---|---|
| Nabta Playa | **PASS** | taller pale standing stones in a ring, clearly visible on bare ground, flat and hill. In the player's Chicago still invisible - but there NOTHING of the city shows: the city plot's own desert vegetation (agave, cactus) is drawn over the whole town; a game-side state of that plot, not the model |
| Newgrange | **PASS** | grass-topped drum with the white quartz kerb all round and a ring of standing stones; readable from all four sides. The quartz shows bright white (the self-lit material shows) |
| Botanical Garden of Thutmose | **PASS** | trees, plant rows, a pool and a small pavilion: reads as a garden; also in the player's New York |
| Kilns of Dolni Vestonice | **PASS** | a cluster of clay domes with glowing orange mouths, a bone hut and tents; recognisable at close zoom, also in the player's Boston. The kiln mouths show brighter than the domes (the self-lit material shows) |
| Pillars of Ashoka | **PASS** | two tall pale columns with lion capitals on stepped bases; readable at close and default zoom |
| Catalhoyuk (base changed) | **PASS** | the cube cluster on a pale base; no dark skirt seen - but in this hill city it stood on the flat edge, so the downhill case was not shown again |
| Lalibela | **needs work: HOLD BACK** | flat: fine. Hill: drawn now, but the rock-cut trench is a box whose outer walls stand ABOVE the slope as a red-brown block with sloped sides - the "raised slab" decision 20 forbids |

- Self-lit materials: both show (quartz white, kiln mouths orange, also on the shaded side). Civ4 has no night; fog of
  war darkens only plots the player does not see, and his own cities are always seen, so no "wrong at night / in fog"
  case arises for the player's wonders (not pictured: a foreign city in fog).
- **Act II candidates: 17 PASS** (the 12 of BENCH_PROBES section 7 + Nabta Playa, Newgrange, Botanical Garden of
  Thutmose, Kilns of Dolni Vestonice, Pillars of Ashoka); **held back: Lalibela** (row to `models_VL_held.tsv` at install
  time - not moved yet, because r12-tools' prove_act1.py is reading staging right now).

### B.2 the real install of Act II - BLOCKED (22:50)
- An assembly is the first step of the plan, and (a) r12-tools' `prove_act1.py` (sandbox pa1) and an `integrate.py`
  are running now; (b) the cause of Act III's stop is unchanged: `tools\gen_kz.py` is still the 2026-11-28 file and
  `staging\WN` still carries the two "hz-rehome r12" lines, so any assembly without Act I regenerates round 11's guide
  page with the raw key TECH_HZ_DIKES_AND_SLUICES - an Act II install would stop at C1 exactly like Act III. Waiting for
  the tools-side fix; nothing assembled.

## Stage C - turn time with `rebuilt15-perf2` (no content change)
- `rebuilt15-perf2` made a dllswap variant: `content\r12\engine\dll\rebuilt15-perf2\CvGameCoreDLL.dll` + `.pdb` copied to
  `engine\dll\rebuilt15-perf2\` (sha1 be2df6ba0abd / 363154296ac3 = sha1.txt; dllswap.py lists every folder there).
- Waited for r12-tools' prove_act1.py / integrate.py to end (22:54); no compile (link / FBuild / cl) running.
- Recipe: kind T of go12.ps1 = run A's (player 0 on AI autoplay, copy of the newest save, 12 turns, livelog, gaps) with
  scenario `scenarios\r12_perf_digest.py` (digests of city properties, NPC spawns, animal positions, AI research in the
  first turns; can-construct sets and productions at the end). Order A / B / B / A by `stage_c.ps1`, the DLL back to
  rebuilt14 after each run.
- RUN r12_C_a1 STARTED 23:06:08 (Stage C kind T, 12 turns, DLL: in use: rebuilt14  (10407936 bytes, sha1 dcd90ab698c5))
- RESTORED 23:12:07 (r12_C_a1): DONE after 338 s; DLL back: ; 
- Correction to the RESTORED line of r12_C_a1 above: its empty 'DLL back' was a fault of my driver (go12.ps1 had moved the location to bench\, so the driver's relative dllswap / bench.py calls failed silently). Checked by hand at 23:16: in use rebuilt14 (the run used rebuilt14 throughout: no swap was due), bench state not dirty, 'settings restored; saves checked: 338 files, 0 new'. The driver was stopped before its next run and fixed (absolute paths; it now STOPS when the DLL in use is not the one wanted). r12_C_a1 is valid.
- 23:16 r12-tools' prove_assembly_acts.py is running: the driver waits (up to 15 minutes per run) before each run.
- stage_c STOPPED before r12_C_b1 - compile / assembly / proof still running after 15 minutes
- 23:17-23:55 waited for r12-tools' prove_assembly_acts.py / integrate.py gather / check (the driver stopped once after 15 minutes busy, 23:32, nothing run); free at 23:55 - driver restarted.
- RUN r12_C_b1 STARTED 23:55:19 (Stage C kind T, 12 turns, DLL: in use: rebuilt15-perf2  (10416128 bytes, sha1 be2df6ba0abd))
- RESTORED 23:59:37 (r12_C_b1): DONE after 235 s; DLL back: in use: rebuilt14  (10407936 bytes, sha1 dcd90ab698c5); state {'dirty': False, 'last': 'r12_C_b1'} running [] control file False
- RUN r12_C_a2 STARTED 23:59:59 (Stage C kind T, 12 turns, DLL: in use: rebuilt14  (10407936 bytes, sha1 dcd90ab698c5))
- RESTORED 00:05:01 (r12_C_a2): DONE after 277 s; DLL back: in use: rebuilt14  (10407936 bytes, sha1 dcd90ab698c5); state {'dirty': False, 'last': 'r12_C_a2'} running [] control file False
- RUN r12_C_a3 STARTED 00:05:23 (Stage C kind T, 12 turns, DLL: in use: rebuilt14  (10407936 bytes, sha1 dcd90ab698c5))
- RESTORED 00:10:26 (r12_C_a3): DONE after 280 s; DLL back: in use: rebuilt14  (10407936 bytes, sha1 dcd90ab698c5); state {'dirty': False, 'last': 'r12_C_a3'} running [] control file False
- RUN r12_C_b2 STARTED 00:10:49 (Stage C kind T, 12 turns, DLL: in use: rebuilt15-perf2  (10416128 bytes, sha1 be2df6ba0abd))
- RESTORED 00:14:36 (r12_C_b2): DONE after 205 s; DLL back: in use: rebuilt14  (10407936 bytes, sha1 dcd90ab698c5); state {'dirty': False, 'last': 'r12_C_b2'} running [] control file False
- RUN r12_C_p2 STARTED 00:17:02 (Stage C kind C, 18 turns, DLL: in use: rebuilt15-perf2  (10416128 bytes, sha1 be2df6ba0abd))
- r12_C_p2 (the perf2 profile) aborted at 00:17 before the game started: go12's samplers pointed at rebuilt14's PDB; fixed to the Assets folder (dllswap puts the matching PDB there). bench.py finish: not dirty; DLL back to rebuilt14 (checked).
- RUN r12_C_p3 STARTED 00:17:36 (Stage C kind C, 18 turns, DLL: in use: rebuilt15-perf2  (10416128 bytes, sha1 be2df6ba0abd))
- RESTORED 00:22:40 (r12_C_p3): DONE after 280 s; DLL back: in use: rebuilt14  (10407936 bytes, sha1 dcd90ab698c5); state {'dirty': False, 'last': 'r12_C_p3'} running [] control file False
- RUN r12_C_b3 STARTED 00:24:23 (Stage C kind T, 12 turns, DLL: in use: rebuilt15-perf2  (10416128 bytes, sha1 be2df6ba0abd))
- RESTORED 00:28:27 (r12_C_b3): DONE after 220 s; DLL back: in use: rebuilt14  (10407936 bytes, sha1 dcd90ab698c5); state {'dirty': False, 'last': 'r12_C_b3'} running [] control file False
- RUN r12_C_a4 STARTED 00:28:49 (Stage C kind T, 12 turns, DLL: in use: rebuilt14  (10407936 bytes, sha1 dcd90ab698c5))
- RESTORED 00:33:58 (r12_C_a4): DONE after 286 s; DLL back: in use: rebuilt14  (10407936 bytes, sha1 dcd90ab698c5); state {'dirty': False, 'last': 'r12_C_a4'} running [] control file False

### Stage C results (runs r12_C_a1 a2 a3 a4 = rebuilt14, r12_C_b1 b2 b3 = rebuilt15-perf2, r12_C_p3 = perf2 profile;
copy of the newest save, turn 1487, player 0 on AI autoplay, 12 turns, the first after the load left out)
- Every run: loads, all turns end ("DONE"), PythonErr 0 bytes, 0 HOOKERROR, no dialog box; the asset checksum is the same
  (Checksum.log of r12_C_a1 and r12_C_b1 byte-identical; no recalculation question); peak virtual 3,163-3,197 MB in all
  runs (perf2 3,163-3,171, rebuilt14 3,178-3,197); "saves checked: 338 files, 0 new"; the DLL back to rebuilt14 after
  each run (driver line "dll back: in use: rebuilt14", checked).
- PC load: other programs 41-56 percent of the whole PC in every run (four gap.exe processes, ~4 cores; the game had its
  own core, 100-105 percent of one core), one spike in b3. The order was a1, b1, a2, a3, b2, b3, a4; a3 / b2 ran at the
  same load (41 percent) - the cleanest pair.

**Seconds per turn (hook T lines, mean of 11 turns):**

| run | DLL | mean | median | other programs' load |
|---|---|---|---|---|
| r12_C_a1 | rebuilt14 | 16.18 | 15.22 | 56 % |
| r12_C_b1 | perf2 | **9.10** | 9.00 | 55 % |
| r12_C_a2 | rebuilt14 | 13.35 | 12.23 | 46 % |
| r12_C_a3 | rebuilt14 | 13.25 | 12.03 | 41 % |
| r12_C_b2 | perf2 | **7.95** | 8.21 | 41 % |
| r12_C_b3 | perf2 | 9.33 | 8.62 | 82 % (spike) |
| r12_C_a4 | rebuilt14 | 13.80 | 13.11 | 49 % |

**At equal load (a3 vs b2): 13.25 -> 7.95 s per turn = -40 percent.** Over all runs: rebuilt14 13.25-16.18 s, perf2
7.95-9.33 s. The slowest turns shrink most (rebuilt14 max 21.8-27.3 s, perf2 max 9.5-13.8 s).

**Phase split (seconds per turn; a3 vs b2):** human player 0 0.74 -> 0.60; AI civilizations 3.45 -> 2.91; beasts 0.26
-> 0.20; **predator animals 4.63 -> 1.45**; prey 0.95 -> 0.39; Neanderthals 0.75 -> 0.70; **barbarians + new turn 2.51 ->
1.74**; sum 13.41 -> 8.09. (a1 vs b1: predators 5.79 -> 1.62, new turn 2.97 -> 1.97, AI civs 4.24 -> 3.36.)

**Profile of perf2 (r12_C_p3, five windows per phase, symbols from the perf2 PDB):**
- predators: `CvPlayer::getBestRoute` **0.9 percent** (was 64 percent with getBestRouteInternal in run C) - the route
  lookup is gone from the top; what remains is the path search itself (`AI_safety` 80 percent of a much shorter phase,
  `generatePath` 16 percent self).
- AI civilizations: the research choice after a completed technology (`doMultipleResearch` subtree) **28.4 percent** of
  the phase (28.3 before) - unchanged in share, smaller in seconds because the phase is shorter; `AI_baseBonusVal` 14.5
  percent self (13.6 before); `AI_chooseProduction` 3.1 percent.
- new turn: the property solver 29 percent (`gatherAndSolve`; `instantiateManipulators` 18.8), `doSpawns` 4.8 percent
  (16.7 before), AI_safety 17 percent.

**Exactness (digests of `scenarios\r12_perf_digest.py`; two to four runs per engine; judged as sets):**
- city properties of all 35 cities in the 7 turns after the load: identical in all 7 runs;
- NPC units spawned per NPC player per turn (count and type / place): identical (36 lines);
- animal positions of players 40 / 41 / 42 per turn (P0): identical (21 lines);
- the AI civilizations' current research per turn (P9): identical (7 lines);
- productions of every city at the end: identical (35 lines);
- **can-construct sets at the end: 34 of 35 cities identical; ONE differs, the same way in every run:** the player's
  Chicago (36,76) can construct 127 buildings under rebuilt14 and 128 under perf2 - the extra one is
  **BUILDING_CHILD_LABOR_CREW** (runs r12_C_a4 / r12_C_b3 list both sets). Within each engine the result is stable
  (rebuilt14 x4, perf2 x3), so this is a real difference of the build, not the address-order noise. The digest uses the
  cached `canConstruct` (CvCity::m_bCanConstruct): either perf2 computes it differently (P1 / P5) or one of the two keeps
  a stale entry. For the engineer (r12-eng): ENGINE_BUILD_R15 test 4 "identical" is NOT met for this one building.
  Plots' properties are not exposed to Python in this DLL, so the "1,000 plots" part of test 3 was not possible.
- No other difference in 141 digest lines.

**The number the player will care about: on his save, a turn takes about 13-16 s with rebuilt14 and about 8-9 s with
rebuilt15-perf2 (-40 percent at equal PC load), most of it from the predator animals (4.6 -> 1.5 s).**

**End state after Stage C (00:36):** no game, rebuilt14 in use (sha1 dcd90ab698c5), no stage, bench not dirty, no watcher; fingerprint `fp\fp_after_stageC.json` vs F1: added 0, removed 0, changed 0, unchanged 8976, and Assets\CvGameCoreDLL.dll 'time differs without a hash' (dllswap wrote rebuilt14's bytes back; dllswap's sha1 check says rebuilt14). `engine\dll\rebuilt15-perf2\` stays as a dllswap variant (copied from content\r12\engine\dll). Not done yet: Act III and Act II installs (waiting for the coordinator's word / the tools fix); Stage D.

## Act III real install, attempt 4 (released by the coordinator after the tools fix, R12_TOOLS.md section H)
- Preconditions: no assembly / proof / compile running; no game; rebuilt14; no stage; bench clean; `integrate.py check`
  exit 0 "files: 6383 {'same': 6383}", generation r11; hz_r12: JK / VK / VL staged True; governor markers 8 / 16 / 5.
- F1 = `tools\fingerprint_before_install_r12.json` (kept); my exact pre-install state `fp\fp_before_act3_4.json` (= F1
  except Assets\CvGameCoreDLL.dll: same size, time only - dllswap rewrote rebuilt14's bytes in Stage C).
- K1 `xcopy /E /I /Q final backups\final_r11_0038`.
- A1 `python tools\assemble.py --no-pack-models --dll rebuilt14 --r12-acts=III` (00:39-00:52, `runs\a1_act3c.log` /
  `.txt`): exit 0; "=== round 12: acts III - staged and wanted: JK"; "=== staging snapshot taken"; "assembly complete";
  "=== staging put back to the state before the assembly (end of the assembly): 0 paths (none)" (the new guard).
- C1 `python tools\integrate.py check --dll rebuilt14`: exit 0, **"files: 6388 {'same': 6382, 'new': 5, 'CHANGE': 1}"**,
  "will replace" exactly one line, `XML\GameText\Modules\Horizons\Horizons_QG_CIV4GameText.xml` (accepted), "JK
  (apply_core_patch_jk.py check): ok", "Act III: final/ carries JK; installed -" = INSTALL_PLAN 2a for III.
- I1 `python tools\integrate.py install --dll rebuilt14`: exit 0; "round 12: final/ carries JK (acts III)"; "round-11
  state: 1 files of the round-11 game archived before round 12 replaces them" (QG); "installed 6 files (0 mod files
  replaced with backup, 1 pack files refreshed)"; "core patch JK: CvMainInterface.py: patched (backup ... created)",
  "init.xml: patched (backup ... created)"; the old core patches re-checked (HzTapestry "patched (pack file, no backup)" -
  same bytes, see the fingerprint); "verified: all 6388 files of final/Assets are installed byte for byte"; "verified:
  tech unit whole ...".
- V1 `check --deep --dll rebuilt14`: exit 0, "files: 6388 {'same': 6388}", "Act III: final/ carries JK; installed JK".
- I2 `install --dll rebuilt14`: exit 0, "installed 0 files", every core patch "already applied" incl. CvMainInterface.py
  and init.xml.
- B1 `build_refs_r11.py`, `build_names_r9.py --out content\r11\names_existing_r11.tsv`: run (exit codes above in the log).
- **Fingerprint installed** (`fp\fp_installed_act3_4.json`) vs before: **added 7, removed 0, changed 3, touched 2** -
  added: the 3 HzHistory*.py, `Horizons_JK_CIV4ArtDefines_Interface.xml`, `hz_history_button.dds`, the 2 backups
  `init.xml.pre-horizons.bak` / `CvMainInterface.py.pre-horizons.bak`; changed: `init.xml`, `CvMainInterface.py`, the QG
  guide text; touched (same bytes): HzAtlas.py, HzTapestry.py. = the plan's list, nothing else. Governor markers 8 / 16 /
  5, `check_bindings.py` "0 missing".
- RUN r12_E3_load STARTED 00:58:24 (load proof in the INSTALLED game: copy of the newest save, 1600x900, real keys + the button's click, a save to my folder; pictures)
- RESTORED 01:02 (r12_E3_load): clean, 0 new player saves, PythonErr 0 bytes, xml.log no error line, resmgr nothing on
  hz_history. **Load proof PASS:** the newest save copy loads in the INSTALLED game (no recalculation question, peak
  virtual 3,057 MB); six real Alt+Ctrl+H open / close / open / close / open / close; a real Esc closes; the button's click
  function opens; the define resolves to the painted icon's .dds; **a save to my folder** (`saves\
  act3_installed_save.CivBeyondSwordSave`, 2,631,787 bytes) in 1.26 s; `HzHistory._errors` none; RESULT PASS.
- RUN r12_E3_new STARTED 01:02:21 (a NEW small game in the installed game; real keys)
- RESTORED 01:05 (r12_E3_new): clean; **new small game PASS** (C2C_Sol Duel, turn 0: real Alt+Ctrl+H opens and closes six times, Esc closes, the button opens, RESULT PASS, PythonErr 0, peak virtual 2,734 MB).
- **Removal proof** `python tools\integrate.py remove JK` (01:06): exit 0 - "core patch JK (apply_core_patch_jk.py): revert",
  "CvMainInterface.py: JK blocks removed / backup identical to the reverted file: removed", the same for init.xml,
  "removed Assets\Python\Contrib\HzHistory.py / HzHistoryData.py / HzHistoryText.py", "removed Assets\Modules\Horizons\
  Horizons_JK_CIV4ArtDefines_Interface.xml", "removed 1 pictures ...", "round-11 state: files of the round-11 game put back"
  (QG). Fingerprint vs the pre-install state: **added 0, removed 0, changed 0** (touched: HzAtlas, HzTapestry,
  CvMainInterface.py same bytes; init.xml same size, not hashed - its backup was "identical to the reverted file").
  `integrate.py check` exit 0 ("Act III: final/ carries JK; installed -"). Governor 8 / 16 / 5.
- **Re-install** `python tools\integrate.py install --dll rebuilt14` (01:08): exit 0, "installed 6 files", JK blocks
  patched, both "verified" lines; `check --deep` exit 0 "{'same': 6388}", "installed JK"; fingerprint vs the first
  installed state: **added 0, removed 0, changed 0** (touched only). Governor 8 / 16 / 5, `check_bindings.py` "0 missing".
- **ACT III IS INSTALLED (2026-12-02 01:08), proven by load, new game, removal and re-install.** Owed to a person: the
  hover text of the button ("History (Alt+Ctrl+H)").

## Stage B.2 - Act II real install (17 models; released by the coordinator)
- Lalibela held back: its row moved from `staging\VL\_work\models_VL.tsv` to `staging\VL\_work\models_VL_held.tsv`
  (header + the one row; the table before is kept as `content\r12\bench\runs\models_VL.before_hold.tsv`);
  `skyline_unit.py plan VK VL` now lists 17 rows, art define 3b4d6ae7892c -> da5d749de4e8.
- Pre-install state `fp\fp_before_act2.json` (= Act III installed, 0 / 0 / 0). K1 `xcopy /E /I /Q final backups\final_r12_III_0111` (final with III).
- A1 `python tools\assemble.py --no-pack-models --dll rebuilt14 --r12-acts=II,III` (01:12-01:13, `runs\a1_act2.log` /
  `.txt`): **exit 1 - "FAILED: round 7 re-homes (tools/rehome_apply.py apply) (exit 1) - batch TX"**, before gather.
  The step's own lines: "REFUSED BUILDING_HZ_LEGACY_CONSERVATION -> TECH_HZ_CONSERVATION_BIOLOGY rehome_check.py: FORBIDDEN
  (the mod's Python names it (Contrib/HzHistoryData.py))", "121 rows: ... 1 refused", "restored
  BUILDING_HZ_LEGACY_CONSERVATION: PrereqTech TECH_GENETICS (no longer in the table)".
  **Cause: the Act III install itself.** `Assets\Python\Contrib\HzHistoryData.py` (installed 01:08) names
  "BUILDING_HZ_LEGACY_CONSERVATION" (line 79, a data table of the History screen), and round 7's re-home checker
  (`tools\rehome_check.py`) forbids re-homing any Type that the mod's Python names. At 00:39 (Act III's own assembly) the
  file was not installed yet, so the step passed. Every later assembly with Act III installed - Act II now, Act I in
  Stage E - will fail at this step until the tools side lets the checker ignore the pack's own data tables (or names
  the History data differently). Not mine to change.
- Nothing installed: the assembly stopped before gather; `final\` untouched (`integrate.py check` exit 0, "files: 6388
  {'same': 6388}", "Act III: ... installed JK"); the staging guard put back 3 paths (HL, TX x2); the game vs the
  pre-install state: **added 0, removed 0, changed 0, unchanged 8984**. Lalibela's row stays in `models_VL_held.tsv`
  (as decided). Act II NOT installed - waiting for the tools fix.

## Chicago probe (ENGINE_BUILD_R15.md section 6b; coordinator: after the installs, before Stage D)
- The engineer's probe lines added to `scenarios\r12_perf_digest.py` as `chicagoProbe` (every turn from the first after
  the load, full building list at the end; `CyCity.isNone` replaced by a plot test, it does not exist), switched on by
  `ctl:scn_chicago=1` in go12's kind T. Same recipe as Stage C (12 turns, player 0 on AI autoplay). Note: the game now
  has Act III installed (History screen - no gameplay effect); both DLLs run on this same state.
- RUN r12_CHI_a STARTED 01:17:05 (Stage C kind T, 12 turns, DLL: in use: rebuilt14  (10407936 bytes, sha1 dcd90ab698c5))
- RESTORED 01:22:31 (r12_CHI_a): DONE after 302 s; DLL back: in use: rebuilt14  (10407936 bytes, sha1 dcd90ab698c5); state {'dirty': False, 'last': 'r12_CHI_a'} running [] control file False
- RUN r12_CHI_b STARTED 01:22:56 (Stage C kind T, 12 turns, DLL: in use: rebuilt15-perf2  (10416128 bytes, sha1 be2df6ba0abd))
- RESTORED 01:27:37 (r12_CHI_b): DONE after 256 s; DLL back: in use: rebuilt14  (10407936 bytes, sha1 dcd90ab698c5); state {'dirty': False, 'last': 'r12_CHI_b'} running [] control file False
- RUN r12_CHI_a2 STARTED 01:42:54 (Stage C kind T, 12 turns, DLL: in use: rebuilt14  (10407936 bytes, sha1 dcd90ab698c5))
- RESTORED 01:48:00 (r12_CHI_a2): DONE after 283 s; DLL back: in use: rebuilt14  (10407936 bytes, sha1 dcd90ab698c5); state {'dirty': False, 'last': 'r12_CHI_a2'} running [] control file False
- RUN r12_CHI_b2 STARTED 01:48:24 (Stage C kind T, 12 turns, DLL: in use: rebuilt15-perf2  (10416128 bytes, sha1 be2df6ba0abd))
- RESTORED 01:52:20 (r12_CHI_b2): DONE after 214 s; DLL back: in use: rebuilt14  (10407936 bytes, sha1 dcd90ab698c5); state {'dirty': False, 'last': 'r12_CHI_b2'} running [] control file False
- RUN r12_CHI_a3 STARTED 01:53:24 (Stage C kind T, 12 turns, DLL: in use: rebuilt14  (10407936 bytes, sha1 dcd90ab698c5))
- RESTORED 01:58:12 (r12_CHI_a3): DONE after 265 s; DLL back: in use: rebuilt14  (10407936 bytes, sha1 dcd90ab698c5); state {'dirty': False, 'last': 'r12_CHI_a3'} running [] control file False
- RUN r12_CHI_b3 STARTED 01:58:36 (Stage C kind T, 12 turns, DLL: in use: rebuilt15-perf2  (10416128 bytes, sha1 be2df6ba0abd))
- RESTORED 02:02:26 (r12_CHI_b3): DONE after 208 s; DLL back: in use: rebuilt14  (10407936 bytes, sha1 dcd90ab698c5); state {'dirty': False, 'last': 'r12_CHI_b3'} running [] control file False
- Runs (all via stage_c.ps1, recipe of r12_C, 12 turns, DLL back to rebuilt14 after each, state not dirty):
  r12_CHI_a / a2 / a3 = rebuilt14, r12_CHI_b / b2 / b3 = rebuilt15-perf2 (a2/b2 added the employment lines, a3/b3 the
  order queue). Each engine gave identical CHI lines in all three of its runs; 0 exceptions. Logs:
  `content\r12\bench\runs\r12_CHI_a3.bench.log`, `r12_CHI_b3.bench.log`.

| turn | rebuilt14: city cached/fresh, player cached/fresh | Chicago queue (rebuilt14) | perf2: city cached/fresh, player | Chicago queue (perf2) |
|---|---|---|---|---|
| 1488-1497 | 1/1, 1/1 | Archer only | 1/1, 1/1 | Archer only |
| 1498 | **0/0**, 1/1 | Archer, **Child Labor Crew (2177)**, 6212, 2774 | 1/1, 1/1 | Archer, 6212, 2774 |
| 1499 | **0/0**, 1/1 | same | 1/1, 1/1 | same |

  Equal in both engines on EVERY turn: Communal 1; population 5 (employed 0, angry 0, working 5); bonuses raw meat /
  eggs / kava 1, raw fish / mushrooms / cocoa 0; Childcare Hut has 1 (not obsolete), Day Care / High-Tech 0; inactive
  buildings the same two (Education Intuitive, Stone Huts); production Archer; END building list 95 buildings, identical.

**Reading: (1) the histories differ - in the AI's queue, not in a cache.** On turn 1498 the AI that runs player 0 under
autoplay queued Child Labor Crew in Chicago behind the Archer under rebuilt14, and did not under perf2 (both queued
buildings 6212 and 2774). `CvCity::canConstructInternal` returns false for a building already in the queue when
bContinue is false (`getFirstBuildingOrder(eBuilding) != -1`, CvCity.cpp ~2660 in c2cbuild14); the probe's
"fresh" call (bIgnoreCost) does not skip that test, so cached and fresh both say 0 in rebuilt14 - correctly. The
player level is 1 in both. Cached = fresh at city and player level, every turn, in BOTH DLLs: no stale cache entry
anywhere. The difference is one AI build choice (consistent with P7's intended change of production values;
which perf item tipped it is not measured). Neither answer is wrong. **No rebuild needed for this; test 4 is clean
on the 34 other cities, and Chicago's difference is an AI queue choice, not a construction-rule change.**
- RESTORED 02:03: rebuilt14 in use, no test stage, bench state not dirty, no game running.

## Stage D - Act I on a test stage with rebuilt15-rc2 (coordinator's GO 2026-12-02 ~02:10)
- DLL: `content\r12\engine\dll\rebuilt15-rc2` (the newest; rc1 / perf / perf2 also present).
- Stage command per R12_TOOLS.md section I.3 (JK installed, so not named): `test_stage.py install KA KB KT KS KE KP KX
  VK VL --dll rebuilt15-rc2`. r12-tools' proof jobs had ended (process list empty) before the stage went in.
- Fresh fingerprint of the game with Act III installed: `content\r12\bench\fp\fp_before_stageD.json` (every stage
  removal is compared against it).
- STAGE D INSTALL STARTED 02:36 (switch DEFINES_IN_CORE off)
- Stage installed 02:37: `test_stage.py install KA KB KT KS KE KP KX VK VL --dll rebuilt15-rc2` exit 0 - rc2 in use (sha1
  df91ef0b6f48), 261 files (164 pictures), 6 mod files changed, 17 wonder models (Lalibela held), schema patched,
  defines switch OFF ("nothing to apply"), KP's init.xml / CvRandomEventInterface.py patches, tech unit r12 (540 + 944).
  Log `content\r12\bench\runs\stageD_install.txt`.

### D1 - load (item 1)
- RUN r12_D1_load STARTED 02:37 (PIC, fresh copy of the newest save, rc2 stage)
- RESTORED-equivalent end of r12_D1_load 02:47 (game closed by finish, bench state not dirty; the stage stays in for D).
- **r12_D1_load** (fresh copy of the newest save, rc2 stage, PIC): the recalculation question came first (picture
  `recalc_popup`), answered YES by ONE guarded click (`click11.py lclick 0.8624 0.3359` -> client (1378,301) of 1600 x
  900, cursor put back). After 60 s: **261 of 261 staged Types exist** (KA 68, KB 47, KE 90, KS 24, KT 22, KX 10;
  `stageD_types.tsv`); **22 of 22 new technologies in their planned cells**, none disabled, no cell shared (D1C lines);
  the engine's seven new Python calls present. The recalculated game saved as `content\r12\bench\saves\stageD_recalc
  .CivBeyondSwordSave` (0.9 s, 2.68 MB; the base for the later items). Tech screen pictures at both ends of the five
  ranges (columns 34 / 42 / 52 / 60 / 77 / 86 / 117 / 122 / 159 / 171; `content\r12\bench\shots_D1_load\tree_col*`):
  the new technologies stand in their cells with their buttons (e.g. Earthen Dams col 34, River Regulation col 77).
  Then **10 turns under autoplay** of the player's seat: turns 1487 -> 1497, 0 handler errors. Logs: PythonErr.log 0
  lines, xml.log 0 fail / error lines, resmgr.log 0 Horizons lines -> CLEAN. Memory: peak virtual 3,354 MB, smallest
  free block 681 MB (no-stage autoplay runs of the same save: 3,175-3,194 MB, 827-859 MB).
  My scenario error: `GC.getDefineINT(name, -1)` does not exist from Python (one argument only) - the defines line and
  the repair log were skipped in this run; they are read in D2.

### D2 - the works by real units (item 2)
- RUN r12_D2_works STARTED 02:45 (PIC, copy of stageD_recalc, rc2 stage)
- r12_D2_works (run A, 02:46-02:52) - 5 PASS / 13 FAIL, but MOST FAILS ARE THE SCENARIO'S (scenario kept as
  `runs\r12_D2_works.runA.py`): (a) only the round's technologies were granted to the ancient-era player, while the
  builds' FeatureStructs ask TECH_BRONZE_WORKING (forest / jungle ...), CANAL_SYSTEMS (swamp) or SLASH_AND_BURN: on
  every plot with such a feature 150 units did nothing (CyPlot.canBuild said 1 - the plot-level test does not ask the
  feature technology, the unit-level does); (b) W4 was planned on W3's plot (already land); (c) my lake-cap step
  flooded canal tile C. Engine facts that DID show: the defines are read from the MODULE file with the switch off
  (HZ_CHANNEL_EDGES_PER_CITY 12, HZ_RESERVOIR_MAX_LAKE 3); **9b PASS** (Boston, its only river side W: the plot
  across it refused by canReshape and canBuild); **Empolder by 14 modern work boats PASS** - (34,75) coast ->
  flat marsh, all 14 boats alive on the next water plot (35,75), ONE mapWorkCompleted [271, 0, 34, 75], KP's work
  log "RC ... event"; a Barge Canal on desert (45,82) by 17 workers placed; the watchtower layer kept while the
  canal looks were recomputed. The re-homed Polder is NOT re-homed on a test stage (R12_TOOLS D: assemble applies the
  re-homes at the real install) - checked at Stage E instead. Fixed scenario: every technology up to column 110
  granted, the whole of the player's land searched, sites 2 plots apart, the canal chain's 2nd tile illegal at first.
- RUN r12_D2_works_b STARTED 02:54 (PIC, copy of stageD_recalc, fixed scenario)
- RUN r12_D2_works_c STARTED 03:00 (PIC, copy of stageD_recalc, scn_part=rest: canal chain, cap by define, river diagnosis)
- RUN r12_D2_works_d STARTED 03:06 (PIC, scn_part=rest again: watchtower on B by basic workers, cap by define with the engine's findCity rule, river city)
- RUN r12_D2_works_e STARTED 03:12 (PIC, scn_part=rest, scn_skipcanal=1: the channel cap with each define change in its own queue step)
- RUN r12_D2_works_f STARTED 03:15 (PIC, scn_part=rest: canal chain again with the foreign ship check, cap again)
- Runs b-f (02:54-03:20, each on a fresh copy of `stageD_recalc`, PIC, every work ordered as the player orders it: a
  stack of the carrier unit on the plot, each unit given MISSION_BUILD; a test handler on `mapWorkCompleted`).
  Every technology up to column 110 granted (the builds' feature removals need e.g. Bronze Working). Results
  (logs `content\r12\bench\runs\r12_D2_works_*.bench.log`, pictures `content\r12\bench\shots_D2_works_*`):

| work (real units) | result | evidence |
|---|---|---|
| Dig Channel (6 modern workers, (39,74) near Chicago) | PASS | edge dug, ONE event [267,0,39,74]; river drawn at once without reload (`w1_before/_after`) |
| two more channels in Chicago's radius -> CH3 -> Bahr Yussef | PASS | before: canConstruct 0 and its help text names "3 channel segments in this city's radius"; after the recount: CH3 granted, Bahr Yussef buildable (count 3) |
| channel cap (define) | PASS (run e, f) | Philadelphia's square 6 edges: define 6 -> plot refused; 7 -> 6 workers dig, square 7; next site refused (40 units do nothing) |
| define source | module file works | switch OFF: the DLL reads 12 / 3 from `Horizons_KA_GlobalDefines.xml`; switch ON: see below |
| Flood Reservoir beside Seattle (keeps another river edge; 17 workers) | PASS (9a) | fresh lake (LAKE_SHORE, isLake), ONE event, all 17 workers alive on (48,78); Seattle coastal 0 -> 1, water buildings constructible 2 -> 33 at once; RS1 granted; Marib Dam 0 -> 1 |
| reservoir across Boston's only river side | PASS (9b) | canReshape and canBuild both refuse |
| lake cap 3 | PASS | lake grown to 3 plots by Python; both remaining neighbours refused by canReshape |
| Empolder (12 modern work boats, (36,73)) | PASS | coast -> flat marsh, ONE event, boats alive on the next water plot (35,74) |
| Hydraulic Fill / BUILD_HZ_LAND_FILL (9 boats, (33,76)) | PASS | coast -> plains, ONE event, boats alive at (34,75) (`w4_after`: the boats beside the new land) |
| Cut and Fill (13 workers, hill (47,69) near Detroit) | PASS | hill -> flat, terrain kept, ONE event (`w5_before/_after`: the relief is gone) |
| Green the Desert (19 workers, (50,72) desert + cactus) | PASS | scrub, no event (a terrain work: by design) |
| Barge Canal chain of 4 with a bend (from (45,83) water: A (45,82), B (45,81), C (45,80), D (44,80)) | PASS | B / C illegal before A; each tile by 14 workers; looks: A and B swap to the north-south piece, C (bend) and D (end) keep the cross (`w7_chain_wide`) |
| own ship through the canal | PASS | modern work boat from the sea to D (44,80) by MOVE_TO |
| foreign ship without open borders | PASS (run f) | Maya ship: canEnterPlot A 0 (own ship 1); every other civilization has open borders or is a vassal |
| watchtower layer through a look swap | PASS (placed by the test layer call) | 80 basic workers could NOT build a wooden watchtower on a canal tile (plot canBuild 1); placed by `changeImprovementInLayer`, it stays through B's swap and the pillage of D |
| Ship Canal upgrade of B | PASS | B -> IMPROVEMENT_HZ_SHIP_CANAL_NS (look kept) |
| pillage of D by a rifleman | PASS | D's canal removed; the chain re-evaluated, the tower on B kept |

  Not shown: a city that BECOMES a river city through a channel along it. Of 16 own cities, 3 have no river side
  (New York, Los Angeles, Portland), and the engine's edge rule finds no edge along any of them, even after up to 6
  prepared edges nearby. The same "at once" refresh shows for the reservoir (Seattle coastal at once). Polder re-home:
  not applied on a test stage by design (assemble applies it) -> Stage E.
  Remarks for authors / engineer: (1) a reservoir / small lake draws as a pale, shallow wash over the ground texture,
  as in the round-12 probe picture (exe drawing of LAKE_SHORE); it reads weakly as water from the default camera.
  (2) KP's counters and markers follow only at its recount (the next safe point), not at the moment of the event: right
  after the third channel CH was still 0 and CH3 was absent, until `recount()`. (3) Basic workers cannot put a
  watchtower on a canal tile. (4) Python's `setDefineINT` is applied later, by a game message, not at once - a test note,
  not a fault.
- RUN r12_D1_giant STARTED 03:20 (new C2C_Sol Giant game, Snail, very low sea, held 60 s; bgguard)
- RUN r12_D1_small STARTED 03:25 (new small C2C_Sol game, every seat AI, 60 turns; bgguard)
- **r12_D1_giant** (new C2C_Sol Giant game, Snail, very low sea, the player's options, fixed bench seeds; held 60 s):
  starts (INIT -> START NEW 68 s), map 164 x 164, 1,484 technologies, 7,807 buildings, 2,417 unit types, 366 civics;
  **memory at "settled" 2,948 MB virtual** (round 11's B1: 2,921 MB; +27 MB), largest free block 1,064 MB; logs CLEAN.
- **r12_D1_small** (new small C2C_Sol game, 112 x 112, every seat AI): **60 turns in 93 s** (last turn 1.9 s), 7 cities /
  345 units at the end, PythonErr empty, xml / resmgr clean, peak virtual 2,874 MB. No map work happened (an ancient
  start - the works come at columns 27+; item 4 gives AI civilizations the technologies); river / water / hill census
  unchanged (399 / 1,328 / 231).
- Stage removed 03:31 (exit 0, 260 files, rebuilt14 back): fingerprint vs fp_before_stageD **0 / 0 / 0**. SWITCH TEST: flag file content\r12\engine\DEFINES_IN_CORE created, the same stage installed again 03:30.
- **r12_D_defs_on** (switch ON: `GlobalDefinesAlt.xml: patched ... values from Horizons_KA_GlobalDefines.xml`, 262 files, 7
  mod files changed; a new Duel game): the DLL reads HZ_CHANNEL_EDGES_PER_CITY 12, HZ_RESERVOIR_MAX_LAKE 3; logs CLEAN.
  **Verdict on the defines: BOTH work - the module file alone (switch OFF, the default) already gives the DLL its values
  (D2 runs), and the core fallback gives the same; the switch is not needed.**
- Stage removed 03:35 (exit 0; "the KA defines block removed", GlobalDefinesAlt.xml byte-identical); flag file deleted;
  rebuilt14, no test stage; fingerprint vs fp_before_stageD **0 / 0 / 0**. RESTORED. (Items 3-8 need the stage again.)

### Act II install proofs (INSTALL_R12.md Act II attempt 2)
- RUN r12_E2_load STARTED 03:53 (PIC, fresh copy of the newest save, INSTALLED game, r12_sky18_pic save mode)
- RUN r12_E2_new STARTED 04:00 (new small C2C_Sol game in the INSTALLED game, every seat AI, 10 turns)
- **r12_E2_load** (fresh copy of the newest save, INSTALLED game, PIC): the 4 player's cities owning a model pictured,
  32 pictures, 0 rejected (`content\r12\bench\shots_E2_load`): Washington D.C., New York, Boston, Chicago draw as in the
  accepted Stage B pictures (Boston compared frame by frame: identical); PythonErr 0, xml / resmgr clean; peak virtual
  3,073 MB (Act III's load proof 3,057 MB). **r12_E2_new**: new small game, 10 turns in 24 s, clean, 2,832 MB.
- Remove VK VL -> 0 / 0 / 0 vs pre-install, Act III stays; re-install -> 0 / 0 / 0 vs installed. RESTORED 04:06:
  rebuilt14, no test stage, bench state not dirty.

### Stage D items 1-2 - summary for the coordinator (04:10)
- Item 1 (load): 261 / 261 Types, 22 / 22 technologies in their cells (pictures), the newest save loads (recalculation
  YES by one guarded click) and plays 10 turns, Giant C2C_Sol new game 2,948 MB (round 11 2,921), small new game 60
  turns in 93 s; all logs clean. PASS.
- Item 2 (works by real units): every map work PASS - channel (river drawn at once), CH3 -> Bahr Yussef at exactly
  the threshold (help names the marker before), the channel cap (refused at the cap, allowed below), reservoir 9a / 9b /
  lake cap / RS1 -> Marib Dam / Seattle coastal at once, Empolder and Hydraulic Fill (boats moved, not killed), Cut and
  Fill, Green the Desert, canal chain of 4 with a bend (rule, look swaps, own ship through, foreign ship refused,
  Ship Canal upgrade, pillage, watchtower layer kept). One mapWorkCompleted per map work; none for terrain / canal works.
  Defines: the module file works (switch OFF); the core switch also works. Not shown: a city turning into a river city
  (no own city has an edge along it on this save). Remarks: the shallow lake reads weakly as water; KP's counts and
  markers follow at the recount, not at the event; basic workers cannot put a watchtower on a canal tile; the Polder
  re-home is applied only at the real install (Stage E).
- Engine: no fault found in rc2 for items 1-2. Act II INSTALLED meanwhile (INSTALL_R12.md). Items 3-8 need the stage
  again (not in now).

## Stage D items 3-8 (coordinator's GO 2026-12-02 ~04:15; the game has Acts II + III installed)
- RUN r12_D6_base STARTED 04:13 (item 6 baseline: the installed game, rebuilt14, NO stage - no repair; snapshot of every land plot / city)
- r12_D6_base 04:14 written (22,962 land plots, 35 cities; snapshot runs\D6_base.pre.tsv). Fresh fingerprint fp_before_stageD2.json (= the installed Acts II + III). Stage installed 04:16: test_stage.py install KA KB KT KS KE KP KX --dll rebuilt15-rc2 (log runs\stageD2_install.txt).
- RUN r12_D6_stage STARTED 04:16 (item 6: fresh copy of the same save, stage on, the repair timed, compared with the baseline)
- **r12_D6_stage** (item 6): KP's one-time repair ran when forced at the start (it had not run yet: record "rep" None):
  **0.36 s** for 22,962 land plots (updateIrrigated), 3,441 river plots (updatePlotGroup), 35 cities (fresh-water
  health). Result against the same save WITHOUT the stage (rebuilt14, r12_D6_base) and against the moment before the
  repair: food yields (an irrigated farm's IrrigatedYieldChange), fresh water, capital links of every land plot, and
  health / capital link / bonus count of every city: **0 changes**. The rivers added on 2026-11-18 (turn 6) have had
  1,480 turns of play: nothing in this save is stale any more. A stale state made on purpose follows (r12_D6_stale).
- RUN r12_D3_newmap STARTED 04:19 (PIC, new Duel map, human seat, End Turn route; river city, automation, marker delay)
- r12_D3_newmap: no site (my search too strict). RUN r12_D3_newmap_b STARTED 04:21
- r12_D3_newmap_b: river city PASS (below); the End Turn route then stalled in turn 1 (no research set; and my setCulture(50000) opened the Complex Traits choice popup) - stopped, bench finish, state clean. RUN r12_D3_newmap_c STARTED 04:42
- r12_D3_newmap_c stopped at once (started before the culture line was removed). RUN r12_D3_newmap_d STARTED 04:46
- r12_D3_newmap_d stopped too (my mistake: the fix WAS in; I misread a count). RUN r12_D3_newmap_e STARTED 04:49
- r12_D3_newmap_e: river city PASS again; then turn 1 never ended: a round-11 era story popup (from my grant of every technology up to column 110 to the human seat) - a profile of the stuck game shows the exe drawing (DLL 3.7 %), no loop. Stopped, bench finish, clean. Grant reduced to Bronze Working + Irrigation. RUN r12_D3_newmap_f STARTED 05:06
- r12_D3_newmap_f: turn 1 ended; stalled in turn 2 (research ran out). Stopped, clean. Research path kept; marker delay now with ONE real reservoir (RS1). RUN r12_D3_newmap_g STARTED 05:14
- r12_D3_newmap_g: stalled in turn 2 at the technology splash (window capture runs\D3g_turn2_stuck.png). Stopped, clean. Splashes closed by the scenario, random events off. RUN r12_D3_newmap_h STARTED 05:23
- r12_D3_newmap_h: turns ran (each human turn ended only by the hook's FORCED end - End Turn not accepted in a picture session, 'focused False'); the 6 automated workers never moved (forced end skips the automatic moves) and a KeyError of mine stopped the check at turn 9. Stopped, clean. RUN r12_D3_newmap_i STARTED 05:42 (kind NEWE: no picture session, bgguard)
- **Item 3, human automation (runs r12_D3_newmap_b..i, new Duel map, human seat):** KP's default holds - the human
  seat's automation flags of all 11 new works read 0 after the first look (PASS, runs e-i). With the works off, 6
  automated modern workers did no map work in 8 turns (PASS, run i) - but the workers hardly moved at all, so this is
  weak: on this harness the End Turn button is never accepted in a new game ("focused False"), every human turn ends by
  the hook's FORCED end, which skips the human's automatic moves. Dig Channel switched ON for turns 9-12: no work. The
  "positive value only" half therefore could NOT be shown here (needs a person at the PC or another turn route).
  Stalls met and removed on the way: an era-story popup and the technology splash for the human seat (only a person can
  close them), an empty research queue. Item 2's case passed in 5 runs (b, e, f, g, h): Rome (45,36) without a river
  side, a 1-plot lake by Python at (44,37), REAL units dig the edge from (45,37) along the city - river side 0 -> 1 at
  once, river buildings constructible 0 -> 1 (Irrigation Canals; 1 -> 17 with all technologies), one event (run i
  failed it only because my order ran in the opening turn, before units can act).
- RUN r12_D3_mark STARTED 06:01 (PROBE on a copy of stageD_recalc, human seat, End Turn route; one real reservoir, RS1 delay)
- **r12_D3_mark** (human seat on the save): ONE real reservoir at Seattle (48,79) in the human's turn 1487 (one event); RS1 absent for the rest of turn 1487 (players 1, 2), **present when the human's turn 1488 begins** (KP recounts at the next game turn's start) - **delay exactly one turn: PASS**. (Stopped afterwards in turn 1488 - research ran out; clean.)
- RUN r12_D4_time STARTED 06:11 (item 4 turn time: Stage C recipe = go12 kind T, 12 autoplay turns, fresh copy of the newest save, rc2 + Act I stage)
- **r12_D4_time** (Stage C recipe, rc2 + the Act I stage): **8.37 s per turn** (11 turns; Stage C: perf2 7.95 / 9.33 s,
  rebuilt14 13.25 s) - the phases equal perf2's within the noise; the stage costs nothing measurable. Chicago's
  can-construct digest 128 (= perf2).
- RUN r12_D4_ai STARTED 06:15 (kind AIW: copy of stageD_recalc, every seat on AI autoplay, 60 turns; technologies up to column 110 + the round's to player 0 and the two largest AI civilizations)
- **r12_D4_ai** (60 turns, 13.5 s mean with the grant): technologies to player 0 (16 cities), Carthage (3) and Mongolia
  (1) - the two LARGEST AI civilizations of this save. **0 map-work events in 60 turns**; 9c PASS (no work, no plot
  type / river change on the player's land); no plot changed back; no canal; no hill levelled; story pacer PASS (KE
  stories at turns 1539 and 1547 for the player, never on a round-11 story turn). PythonErr empty. Weak on the "AI digs
  where the potential rises" side (small AIs did nothing) - second run with every AI civilization granted.
  Observation (round 11, not round 12): after my large grant the player got 3-6 round-11 story events on ONE turn every
  8 turns (1490, 1498, ..., 1530) - round 11's pacer lets a whole batch through at once.
- RUN r12_D4_ai_b STARTED 06:32 (every AI civilization granted, 40 turns)
- r12_D4_ai_b stopped at once (kind AIW did not pass the extra keys - fixed). RUN r12_D4_ai_c STARTED 06:35 (every AI civilization granted, 40 turns)
- **r12_D4_ai_c** (40 turns, all 15 AI civilizations granted - each has ONE city on this save): again **0 map-work
  events**, all other checks PASS (9c, nothing changed back, no canal, no hill levelled, pacer: 19 story turns, never
  both). 10.6 s per turn.
- RUN r12_D4_ai_d STARTED 06:48 (NEW small C2C_Sol map, every seat AI, all technologies from turn 0 + 4 extra workers each, 60 turns)
- **r12_D4_ai_d** (NEW small C2C_Sol map, every seat AI, every technology from turn 0, 4 extra modern workers each, 60 turns): **0 map-work events** again. RUN r12_D4_plan STARTED 06:53 (diagnosis: the AI cities' cached best builds after 3 turns with every player granted)
- **r12_D4_plan** (diagnosis; every player granted, 3 autoplay turns, then each city's CACHED best build per plot via
  rc2's TEST calls `CyCity.AI_getBestBuild` / `AI_getBestBuildValue`): 1,295 city plots read; best builds are solar
  panels 186, sea mills 56, farms 51, hydro dams 43 ...; **map works chosen as best build: 0** - while CyPlot.canBuild
  says map works ARE legal on AI land on 45 (channel) / 103 (reservoir) / 39 (empolder) / 39 (land fill) / 28 (cut and
  fill) / 42 + 55 (canals) / 1 (green the desert) plot-build pairs. (On player 0's land under autoplay nothing is
  planned by design, decision 18.6.) **Finding for r12-eng: `CvCityAI::hzConsiderMapWorks` never wins against the
  improvement winner (or never runs) - the AI does not use the works at all.** Safe (nothing wrong happens), but the
  AI half of EARTHAI is inactive.
- RUN r12_D6_stale STARTED 06:59 (item 6: a stale river made by the OLD setter beside a farm chain, then KP's repair)
- r12_D6_stale: no dry farm chain left in the save. RUN r12_D6_stale_b STARTED 07:02 (three farms set by Python on dry land first)
- r12_D6_stale_b: no dry land on the player's territory at all (every plot has fresh water after the 2026-11-18 rivers). RUN r12_D6_stale_c STARTED 07:04 (any civilization's dry land)
- **r12_D6_stale_c** (a farm chain by Python on dry land of kwaBulawayo (113,100)-(115,100), then a river along the
  first farm's south edge with the OLD setter `setNOfRiver`, then KP's repair run again): the farm beside the edge goes
  3 -> 4 food and fresh 0 -> 1 AT ONCE with the old setter; its neighbours (no river side) stay dry; the repair (0.38 s)
  changes nothing further; city health unchanged. **Item 6 verdict: the one-time repair works and costs 0.36-0.38 s on
  the Giant save, once per game; on this save nothing is stale (the 2026-11-18 rivers have had 1,480 turns of play, and
  this engine updates the touched plot itself), so the before / after farm chain and river trade are equal - the repair
  is a harmless safety net here.**
- RUN r12_D5_sol STARTED 07:06 (item 5, PIC, NEW small C2C_Sol game, every stage's projects / wonders given, lichen / heath seeded, 40 turns)
- r12_D5_sol: held at turn 1 by a round-6 natural-wonder discovery popup for the human seat (Sossusvlei). Stopped, clean. RUN r12_D5_sol_b STARTED 07:20 (autorun=1: the seat is AI from the start)
- **r12_D5_sol_b** (NEW small C2C_Sol map 112 x 112: Mars 45, Moon 37, Venus 29 body plots; seat on autorun; every
  stage's projects / wonders given at once, lichen and heath seeded by Python on 12 plots each incl. a city, a resource,
  an improvement, a mare and a rille; 40 turns): stages first acted M1 / L1 / V1 at turn 2, M2 M3 L2 L3 V2 at turn 3, V3
  at turn 4 (the order of the table; the pace on these small bodies: all ground converted within ~10 turns, since all
  needs were met at once); **one message per stage (9 / 9) PASS**; Sol step **mean 59.6 ms, max 128 ms per turn**, 224
  plot changes; the last stages skipped the city, resource, mare and rille plots (PASS); they DID green the two
  improvement plots, and the Martian mine and the lunar arcology stayed (KS's skip rule: an improvement plot is
  skipped only when its improvement would become invalid - so this is right; my check was stricter than the rule);
  improvements 2 -> 2, cities 2 -> 2. Pictures: the run's 50-turn limit ended it during the picture queue (2 taken) ->
  art run below.
- RUN r12_D5_art STARTED 07:25 (PIC, new small C2C_Sol map, autorun; each stage feature laid over its whole body with mixed varieties, then each green terrain; default / close / each variety)
- r12_D5_art: pictures unusable (bodies under the black fog; the seat's city-naming popup in every frame). RUN r12_D5_art_b STARTED 07:34 (map revealed, the seat's settlers removed)
- **r12_D5_art_b** (PIC, new small C2C_Sol map revealed; each stage feature laid by Python over its WHOLE body with the
  three varieties mixed, then each green terrain; 39 pictures, `content\r12\bench\shots_D5_art_b`, sheets
  `runs\D5_art_default_sheet.png`, `D5_art_close_sheet.png`, `D5_art_variety_sheet.png`). Hard judgement:
  - Thaw Fields (Mars): dark brown wet blotches with grey-blue meltwater pools - reads as thaw, but at default zoom the
    one blotch shape repeats as an even LEOPARD-SPOT pattern over the whole body.
  - Lichen Fields (Mars): subtle dark mottling over the red ground - reads as growth, no slab look. Good.
  - Roofed Vales (Moon): flat green RECTANGULAR PANELS scattered at random angles - the clearest SLAB LOOK of the set;
    they read as dropped glass plates more than as roofed valleys.
  - Lunar Heath (Moon): small dark-green clumps, subtle, reads as sparse growth. Good.
  - Cooling Crust (Venus): dark cracked patches with orange glowing cracks - reads well.
  - Carbon Snowfields (Venus): pale grey flat flakes stamped in a near-regular grid - repetitive and flat (slab-like).
  - Temperate Basins (Venus): blue round pools with green rims - reads as lakes forming; repeated circles but fine.
  - Green Mars / Green Moon: one uniform olive carpet, IDENTICAL on both bodies, no variation - reads as "green", but
    monotone over a whole body.
  - Varieties: v0 / v1 / v2 of each feature are hard to tell apart at close zoom (the same decals, other scatter) - the
    three varieties do little against repetition.
  - VENUS: with every Venus plot carrying the feature, large bright-yellow areas show NO decals (all three Venus
    features) - either the features do not draw on one of the three Venus terrains or their decals cover only part of a
    plot; on Mars / Moon the cover is complete. For the art author (KS) to check.
  - Nothing floats or shows as a raised slab above the ground; everything lies flat on the terrain.
- RUN r12_D7_history STARTED 07:42 (item 7, PIC on a copy of stageD_recalc: three real works, the History screen, a KE story popup)
- **r12_D7_history** (PIC, copy of stageD_recalc, three real works first): rc2's bindings present
  (getEventOccuredTurn / isTriggerFired / getBuildingLedger); the player's events read back to turn 104 (33 events, the
  earliest Honeyguide); getBuildingLedger of Washington D.C. 127 rows from 200000 BC; the Book (4 pages, bookText 0.21 s)
  runs from 200000 BC (turn 0) and its chapters name "the annals remember ... episodes" from those events; the Ledger
  (picture `shots_D7_history\history_ledger.png`) shows **"Works of the land - 3 kinds of works of the land, 3 done:
  Dig Channel 1, Empolder 1, Flood Reservoir 1"**; the Book's text: "The realm completed three works of the land: Dig
  Channel, Flood Reservoir and Empolder." **PASS.** The forced KE story (`CyPlayer.trigger`, Dam That Did Not Hold)
  showed no popup within 5 s - a KE story's picture is still unseen (KE stories DO fire for the player: r12_D4_ai,
  turns 1539 / 1547, under autoplay without popups).
- RUN r12_D8_save STARTED 07:47 (item 8: r12_D2_works.py, every kind of map work, then the save stageD_works + plot snapshot)
- **r12_D8_save**: r12_D2_works.py again - **28 PASS / 0 FAIL** (every work as in runs b-f); Dig Channel automation switched ON for the player; counts empire CH 3, CN 3, RC 2, RS 1, LV 1; markers New York CN2, Chicago CH3, Seattle RS1; saved as content\r12\bench\saves\stageD_works.CivBeyondSwordSave (1.4 s, 2.66 MB) with a plot snapshot runs\D8_snap.tsv.
- RUN r12_D8_reload STARTED 07:53 (that save on the stage, compared plot by plot, then 3 turns)
- **r12_D8_reload** (stageD_works on the stage): **every one of 26,896 plots equal to the snapshot before the save**;
  Dig Channel automation still ON (KP's once-per-game default not re-applied: record 'aut' kept), counts empire and the
  three markers as saved, the repair record kept (rep 1487 - no second repair); the game then played into turn 1488
  (it waited there for the human's research choice - autoplay did not hold in this kind); PythonErr empty. PASS.
- Stage removed 08:05 (exit 0, 226 files, rebuilt14 back); fingerprint vs fp_before_stageD2 **0 / 0 / 0**. RESTORED.
- RUN r12_D8_r14 STARTED 08:05 (stageD_works under rebuilt14 WITHOUT Act I - expected to fail cleanly; recorded as it is)
- **r12_D8_r14** (stageD_works under rebuilt14, the installed game WITHOUT Act I): it does NOT fail - the save loads
  (no crash), plays into turn 1488 and shows the recalculation question; PythonErr empty, xml / resmgr clean. The one
  fresh Xml_MissingTypes line ('BUILD_HZ_DIG_CHANNEL' not found) is my probe's own getInfoTypeForString call. The dug
  rivers, lakes and new land are plain map data and stay; KP's records sit unread. RESTORED 08:10: rebuilt14, no
  stage, bench state not dirty, fingerprint vs fp_before_stageD2 0 / 0 / 0.

### Stage D items 3-8 - summary and VERDICT (08:15)
| item | result |
|---|---|
| 3 automation | default OFF for the human seat: PASS; no map work with the works off: PASS (weak - see below); "positive value only" with one switched on: NOT SHOWN (on this harness a human's End Turn is always the forced one, which skips automated moves); autoplay seat 9c: PASS (3 runs, 0 works on the player's land); a human's markers follow by the next turn: PASS (RS1 present at the start of the human's next turn) |
| 2 (missing case) | a city becomes a river city at once by a real channel along it: PASS (5 runs, new map) |
| 4 AI | turn time with the stage 8.37 s (= perf2; rebuilt14 13.25 s); no plot changed back, no canal, no hill levelled, 9c: PASS; **the AI does NO map work at all** (0 in 160 civ-turns on the save and 60 turns on a new map with every technology and extra workers) - the cities' cached best builds never hold a map work although ~350 are legal (r12_D4_plan) |
| 5 new worlds | process: order M1/L1/V1 -> stage 2/3, one message per stage, skip rules, improvements / cities kept, 60 ms per turn: PASS; art: see the hard judgement above (Venus bare areas, Roofed Vales panels, Snowfield stamping, identical green terrains, varieties hardly distinct) |
| 6 repair / pacer | repair 0.36-0.38 s once per game, nothing stale on this save (also not after an old-setter river): PASS (harmless); story pacer: PASS (never a KE and a round-11 story on one turn); a KE story's popup picture: not seen |
| 7 History | bindings, events from turn 104 (Book from turn 0), Ledger "works of the land": PASS |
| 8 save | round trip with every work: 26,896 plots equal, counts / markers / automation flag kept, plays on: PASS; under rebuilt14: loads and plays (no failure) |

**VERDICT: install after fixes:**
1. r12-eng (rc3 or an explicit decision): the city AI never chooses a map work (`CvCityAI::hzConsiderMapWorks`
   never beats the improvement winner, or never runs) - safe for the player, but the AI half of the works is inactive.
   If "AI off" is acceptable for this round, this item becomes "install".
2. r12-ks: the Venus stage features leave large bright areas without decals (check they draw on all three Venus
   terrains); optional polish - Roofed Vales read as flat panels, Carbon Snowfields as a stamped grid, the three
   varieties barely differ, Green Mars = Green Moon.
Everything the player touches works on rc2: the works by real units, the caps, markers, wonders at their
thresholds, the canals, saves, History, the repair, the Sol process, and turn time equal to perf2.

## Stage E - Act I installed with rebuilt15 (records in INSTALL_R12.md)
- RUN r12_E1_load STARTED 09:58 (PIC, fresh copy of the newest save, the INSTALLED game)
- RUN r12_E1_giant STARTED 10:12 (new C2C_Sol Giant game, installed game)
- RUN r12_E1_small STARTED 10:15 (new small C2C_Sol game, every seat AI, 30 turns, installed game)
- Stage E done 10:22 - records in INSTALL_R12.md (Act I attempt 1: INSTALLED). RESTORED state = the installed game: rebuilt15, no test stage, bench not dirty, no game running.

## Stage F - rebuilt15-rc3 and the installed Sol features (bench owner `r12-bench2`, from 2026-12-02 14:03)
- Start state (14:03): no game running; `dllswap.py status` in use rebuilt15 (sha1 df91ef0b6f48); `test_stage.py status` "no
  test install in place"; bench state not dirty (last r12_E1_small). rc3 (`content\r12\engine\dll\rebuilt15-rc3`, sha1
  06eabc32a541 = its sha1.txt) copied to `engine\dll\rebuilt15-rc3\` (DLL + PDB) so that dllswap lists it as a variant.
- Driver `content\r12\bench\stage_f.ps1` (= stage_c.ps1 with base rebuilt15: waits while any Civ4 process exists, max 3 h;
  the DLL back to rebuilt15 and checked after EVERY run). Scenario `scenarios\r12_F_ai.py` = r12_D4_ai.py + the rc3 checks
  (purpose per map work, plots changed twice, last water, works per city per 20 turns, improved worked plots per city, an
  optional save). The log define is switched by `GC.setDefineINT("HZ_MAPWORK_AI_LOG", 1)` inside the run (ctl:scn_mwlog=1)
  - NO installed file is changed for it. PC load at the start: 76 percent (other programs).
- RUN r12_F_new_rc3 STARTED 14:03:49 (kind NEWAI, DLL: in use: rebuilt15-rc3  (10440704 bytes, sha1 06eabc32a541)) (R1-R3: NEW small C2C_Sol map, every seat AI, every technology, 4 extra workers each, 60 turns, log on)
- RESTORED 14:09:20 (r12_F_new_rc3): GAME EXITED after 310 s; DLL back: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48); state {'dirty': False, 'last': 'r12_F_new_rc3'} running [] control file False; ; PythonErr 0 bytes
- r12_F_new_rc3: INVALID as a test - my scenario called CyPlot.isNone (does not exist in this DLL), so every onTurn raised (HOOKERROR) and nothing was checked; stopped by bench.py finish at turn ~32; the DLL back to rebuilt15 (driver, checked), bench not dirty, PythonErr 0 bytes. Its HzMapWorkAI.log (partial, kept as runs\r12_F_new_rc3.partial.HzMapWorkAI.log) already shows the log works from a runtime setDefineINT. Scenario fixed (plot test by getX).
- RUN r12_F_new_rc3b STARTED 14:10:09 (kind NEWAI, DLL: in use: rebuilt15-rc3  (10440704 bytes, sha1 06eabc32a541)) (R1-R3: NEW small C2C_Sol map, every seat AI, every technology, 4 extra workers each, 60 turns, log on)
- RESTORED 14:15:25 (r12_F_new_rc3b): DONE after 292 s; DLL back: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48); state {'dirty': False, 'last': 'r12_F_new_rc3b'} running [] control file False; saves checked: 338 files, 0 new, 2 changed, 15 missing; PythonErr 0 bytes
- **r12_F_new_rc3b** (R1-R3, rc3; NEW small C2C_Sol map, every seat AI incl. the autorun seat 0, every technology, 4 extra
  modern workers each, 60 turns, the log define set at the start - `define HZ_MAPWORK_AI_LOG now 1` read back at +1):
  **R1 the log works: 16,253 lines** (A1 / A4 consider the live plantings too: bamboo 3,528, savanna 3,507, jungle 3,189,
  young forest 2,802; the round's works: channel 964, empolder 766, land fill 710, cut and fill 435, reservoir 316, green
  the desert 36). **CHOSEN: 467 lines = 25 distinct (player, plot, build)**: planting bamboo 23 plots, **Dig Channel 2
  plots** - Rome (59,46) from turn 40 (gain 90, score 45 vs Solar Panels 37) and Mbanza Kongo (46,46) from turn 42 (gain
  24, score 12 vs bamboo 6); no CHOSEN line with score <= 0; the other works are considered but every one has gain 0
  (vetoed / no purpose) - only the channel ever had gain > 0 (244 lines). **But 0 mapWorkCompleted in 60 turns**: the two
  channels stayed the cities' best build for the last ~20 turns, every turn, and no worker finished one (bamboo was
  planted twice). Checks: 9c / nothing changed back or twice (type, terrain, river) / no improvement lost to a map work /
  no canal / no hill levelled / no terrain work lowering the yield: PASS; **FAIL "no feature changed back": 2 plots
  (59,47), (61,47): none -> young forest -> none** (not a CHOSEN build - natural growth then clearing?, compared with rc2
  below). AI cities 5, worked 60, improved worked 33 (55 percent, 6.6 per city); 2.44 s per turn; PythonErr 0.
- RUN r12_F_new_rc2 STARTED 14:16:04 (kind NEWAI, DLL: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48)) (R3 reference: the same recipe on rebuilt15 = rc2)
- RESTORED 14:21:41 (r12_F_new_rc2): DONE after 314 s; DLL back: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48); state {'dirty': False, 'last': 'r12_F_new_rc2'} running [] control file False; saves checked: 338 files, 0 new, 2 changed, 15 missing; PythonErr 0 bytes
- r12_F_new_rc2: INVALID - a probe line I added between runs (CyUnit.getBuildType: not in this DLL's Python API) raised in every onTurn; the copied HzMapWorkAI.log was the stale file of r12_F_new_rc3b (rc2 writes none) and was deleted from runs\; the driver now copies that log only when the run wrote it. DLL back rebuilt15 (checked), PythonErr 0, not dirty. Re-run as r12_F_new_rc2b.
- RUN r12_F_new_rc2b STARTED 14:22:31 (kind NEWAI, DLL: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48)) (R3 reference: the same recipe on rebuilt15 = rc2)
- RESTORED 14:27:42 (r12_F_new_rc2b): DONE after 286 s; DLL back: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48); state {'dirty': False, 'last': 'r12_F_new_rc2b'} running [] control file False; saves checked: 338 files, 0 new, 2 changed, 15 missing; PythonErr 0 bytes
- RUN r12_F_new_rc3_120 STARTED 14:27:47 (kind NEWAI, DLL: in use: rebuilt15-rc3  (10440704 bytes, sha1 06eabc32a541)) (R2: the rc3 recipe for 120 turns - do the CHOSEN works get built?)
- **r12_F_new_rc2b** (R3 reference: the same recipe on rebuilt15 = rc2; the same fixed map / seeds): 0 map works; every check
  as rc3b, **including the same "feature changed back" plots (59,47) / (61,47) none -> young forest -> none** (plus (57,46)
  very tall grass) - so that FAIL is the game's own feature growth and clearing, NOT rc3. **R3: improved worked plots
  33 of 58 (rc2) vs 33 of 60 (rc3), 6.6 per city in both - the ordinary improvements are not drawn away.** 2.36 s per
  turn (rc3 2.44). (One HOOKERROR of my WORKING probe - CyPlot.getBuildProgress is not exposed - fixed before the next run.)
- RESTORED 14:37:47 (r12_F_new_rc3_120): DONE after 575 s; DLL back: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48); state {'dirty': False, 'last': 'r12_F_new_rc3_120'} running [] control file False; saves checked: 338 files, 0 new, 2 changed, 15 missing; PythonErr 0 bytes
- **r12_F_new_rc3_120** (R2, rc3, the same recipe for 120 turns): **still 0 mapWorkCompleted.** The same two Dig Channel
  plots stay CHOSEN (the cities' best build) from turn 40 / 42 to turn 120 (120 CHOSEN lines), plus bamboo on 27 plots;
  **no unit ever had a round-12 work in its mission queue (my WORKING probe: 0 lines in 120 turns)** - the workers never
  start the chosen channel. Every other check as before (the "feature changed back" plots are forest burnt / regrowing
  and the young forest of rc2 too); improved worked plots 41 of 112 at turn 120; 3.37 s per turn; PythonErr 0.
- RUN r12_F_new_rc3_diag STARTED 14:38:29 (kind NEWAI, DLL: in use: rebuilt15-rc3  (10440704 bytes, sha1 06eabc32a541)) (diagnosis: why the chosen channels are never started - best-build ranks and the units able to build them, at turn 50)
- RESTORED 14:43:36 (r12_F_new_rc3_diag): DONE after 283 s; DLL back: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48); state {'dirty': False, 'last': 'r12_F_new_rc3_diag'} running [] control file False; saves checked: 338 files, 0 new, 2 changed, 15 missing; PythonErr 0 bytes
- RUN r12_F_new_rc3_diag2 STARTED 14:44:20 (kind NEWAI, DLL: in use: rebuilt15-rc3  (10440704 bytes, sha1 06eabc32a541)) (diagnosis again, fixed probe)
- RESTORED 14:49:21 (r12_F_new_rc3_diag2): DONE after 277 s; DLL back: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48); state {'dirty': False, 'last': 'r12_F_new_rc3_diag2'} running [] control file False; saves checked: 338 files, 0 new, 2 changed, 15 missing; PythonErr 0 bytes
- RUN r12_F_9c_1 STARTED 14:49:26 (kind AIW, DLL: in use: rebuilt15-rc3  (10440704 bytes, sha1 06eabc32a541)) (R4 9c run 1 of 3: copy of stageE_recalc = the INSTALLED game's recalculated save, player 0 on AI autoplay, every AI civilization + player 0 granted up to column 110, 20 turns, log on)
- r12_F_new_rc3_diag: my probe called CyUnit.canBuild (not exposed) - no DIAG line; re-run as diag2 (unit type's build
  list instead).
- **r12_F_new_rc3_diag2** (rc3, same recipe, 50 turns, then each AI city plot whose CACHED best build is a round-12 work):
  **Mbanza Kongo (46,46): best build Dig Channel, value 12; 31 of the city's 35 plots have a higher best-build value (top
  1010, 1010, 750, 720, 590 ...)**; the owner has 5 worker units (all UNIT_HZ_TUNNEL_BORING_CREW, worker AI, each with a
  build mission elsewhere). `CvUnitAI::AI_bestCityBuild` (c2cbuild15 CvUnitAI.cpp 1416-1530) sends a worker to the plot
  with the HIGHEST best-build value, so a work valued 12-45 waits behind every ordinary improvement of the city; in a
  growing empire there is always such a plot (36-57 percent of worked plots improved at turns 60-120). **Cause of the
  0 works: the worker side, not the city choice** - A4's score (x 0.55 for the channel's 1,200 time, on a gain of
  1-2 food) is two orders of magnitude below the improvement values the workers compare it with.
- RESTORED 14:58:58 (r12_F_9c_1): DONE after 548 s; DLL back: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48); state {'dirty': False, 'last': 'r12_F_9c_1'} running [] control file False; saves checked: 338 files, 0 new, 2 changed, 15 missing; PythonErr 0 bytes
- RUN r12_F_9c_2 STARTED 14:59:04 (kind AIW, DLL: in use: rebuilt15-rc3  (10440704 bytes, sha1 06eabc32a541)) (R4 9c run 2 of 3: copy of stageE_recalc = the INSTALLED game's recalculated save, player 0 on AI autoplay, every AI civilization + player 0 granted up to column 110, 20 turns, log on)
- **r12_F_9c_1** (R4 run 1, rc3, copy of stageE_recalc - no recalculation question -, player 0 on autoplay, 17 AI
  civilizations + player 0 granted to column 110, 20 turns 1487-1507): **9c PASS** (0 events, 0 plot type / river / terrain
  changes on the player's land; **0 log lines for player 0** - the autoplay seat's hook returns before scoring, rc2 rule
  intact); nothing changed back / twice, no feature churn, no improvement lost, no canal, no hill levelled, purpose / pacer
  PASS (10 PASS 0 FAIL). The log: 6,222 lines from 16 AI players, the works considered (reservoir 423, channel 271,
  empolder 199, cut and fill 132, land fill 120) but **every one with gain 0** (vetoed / no purpose on these one-city
  civilizations); 0 CHOSEN. 11.71 s per turn with the large grant. PythonErr 0.
- RESTORED 15:08:36 (r12_F_9c_2): DONE after 548 s; DLL back: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48); state {'dirty': False, 'last': 'r12_F_9c_2'} running [] control file False; saves checked: 338 files, 0 new, 2 changed, 15 missing; PythonErr 0 bytes
- RUN r12_F_9c_3 STARTED 15:08:42 (kind AIW, DLL: in use: rebuilt15-rc3  (10440704 bytes, sha1 06eabc32a541)) (R4 9c run 3 of 3: copy of stageE_recalc = the INSTALLED game's recalculated save, player 0 on AI autoplay, every AI civilization + player 0 granted up to column 110, 20 turns, log on)
- **r12_F_9c_2** (R4 run 2, same recipe): **9c PASS**, 0 log lines for player 0, 10 PASS 0 FAIL, 0 events, 0 CHOSEN; 11.94 s per turn; PythonErr 0.
- RESTORED 15:17:57 (r12_F_9c_3): DONE after 530 s; DLL back: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48); state {'dirty': False, 'last': 'r12_F_9c_3'} running [] control file False; saves checked: 338 files, 0 new, 2 changed, 15 missing; PythonErr 0 bytes
- **r12_F_9c_3** (R4 run 3, same recipe + a save at the end): **9c PASS**, 10 PASS 0 FAIL, 0 events, 0 CHOSEN; 11.51 s per
  turn. The 17 log lines of player 0 are all at turn 1508, AFTER my scenario switched autoplay off for the save (the seat is
  human again): the human path (new works only, by forecast for automated workers) - every one "no" (reservoir gains -148
  .. +24, scores 0-2 against Solar Panels / Hydro Dam 96-214). Saved `saves\F_rc3_made.CivBeyondSwordSave` (turn 1507,
  3,119,699 bytes, 1.1 s) with the plot snapshot `runs\F_rc3_made_snap.tsv` (26,896 plots). PythonErr 0.
- **R4 verdict: 9c PASS in 3 of 3 runs on rc3** (60 autoplay turns on the player's save, every AI granted: nothing dug,
  flooded or reclaimed on the player's land; the autoplay seat's hook does not even score).
- RUN r12_F_T_a1 STARTED 15:18:32 (kind T, DLL: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48)) (R5 turn time A/B/B/A: Stage C recipe, copy of stageE_recalc, player 0 on autoplay, 12 turns)
- RESTORED 15:22:48 (r12_F_T_a1): DONE after 232 s; DLL back: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48); state {'dirty': False, 'last': 'r12_F_T_a1'} running [] control file False; saves checked: 338 files, 0 new, 2 changed, 15 missing; PythonErr 0 bytes
- RUN r12_F_T_b1 STARTED 15:23:08 (kind T, DLL: in use: rebuilt15-rc3  (10440704 bytes, sha1 06eabc32a541)) (R5 turn time A/B/B/A: Stage C recipe, copy of stageE_recalc, player 0 on autoplay, 12 turns)
- RESTORED 15:27:27 (r12_F_T_b1): DONE after 235 s; DLL back: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48); state {'dirty': False, 'last': 'r12_F_T_b1'} running [] control file False; saves checked: 338 files, 0 new, 2 changed, 15 missing; PythonErr 0 bytes
- RUN r12_F_T_b2 STARTED 15:27:47 (kind T, DLL: in use: rebuilt15-rc3  (10440704 bytes, sha1 06eabc32a541)) (R5 turn time A/B/B/A: Stage C recipe, copy of stageE_recalc, player 0 on autoplay, 12 turns)
- RESTORED 15:31:48 (r12_F_T_b2): DONE after 217 s; DLL back: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48); state {'dirty': False, 'last': 'r12_F_T_b2'} running [] control file False; saves checked: 338 files, 0 new, 2 changed, 15 missing; PythonErr 0 bytes
- RUN r12_F_T_a2 STARTED 15:32:05 (kind T, DLL: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48)) (R5 turn time A/B/B/A: Stage C recipe, copy of stageE_recalc, player 0 on autoplay, 12 turns)
- RESTORED 15:36:10 (r12_F_T_a2): DONE after 220 s; DLL back: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48); state {'dirty': False, 'last': 'r12_F_T_a2'} running [] control file False; saves checked: 338 files, 0 new, 2 changed, 15 missing; PythonErr 0 bytes
- RUN r12_F_load_r15 STARTED 15:36:29 (kind PROBE, DLL: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48)) ((e) the save made under rc3 loaded under rebuilt15, every plot compared, 3 turns)
- **R5 turn time, A / B / B / A** (Stage C recipe = go12 kind T, copy of stageE_recalc, player 0 on autoplay, 12 turns, the
  first after the load left out; `r11tools\timing_stats.py`):

| run | DLL | mean | median | other programs' load |
|---|---|---|---|---|
| r12_F_T_a1 | rebuilt15 | 8.37 | 8.00 | 45.9 % |
| r12_F_T_b1 | rc3 | 8.57 | 8.21 | 43.3 % |
| r12_F_T_b2 | rc3 | 7.73 | 7.20 | 37.0 % |
| r12_F_T_a2 | rebuilt15 | 8.30 | 7.71 | 44.7 % |

  **rebuilt15 8.34 s, rc3 8.15 s per turn: equal within the noise (R5 PASS).** All four: PythonErr 0, 0 HOOKERROR, no
  recalculation question on the recalculated save, peak virtual 3,178-3,190 MB; Chicago's probe lines identical (cached =
  fresh). (b2's "smallest free block 20 MB" is one sample at +232 s, the game's exit; 855-859 MB in the others.)
  Loading stageE_recalc (made under rebuilt15) under rc3 in b1 / b2 and the three 9c runs = **the rebuilt15 -> rc3
  direction of (e): loads, plays, no question.**
- RESTORED 15:55:05 (r12_F_load_r15): GAME EXITED after 1096 s; DLL back: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48); state {'dirty': False, 'last': 'r12_F_load_r15'} running [] control file False; ; PythonErr 0 bytes
- **r12_F_load_r15** ((e) rc3 -> rebuilt15, PROBE, scenario r12_D8_reload.py): the save made under rc3 (F_rc3_made, turn 1507) **loads under rebuilt15: all 26,896 plots equal to the snapshot taken right before the save under rc3**; KP's records read back (repair rep 1487 - no second repair; the automation record of the 11 works); no recalculation question; PythonErr 0. It then stood at the human seat's turn 1507 for 17 minutes (the seat had autoplay OFF in that save - my scenario switched it off before saving - and D8's single setAIAutoPlay did not carry the turn on, as in r12_D8_reload); stopped by bench.py finish; DLL back rebuilt15 (checked), not dirty. Turns on that save follow in r12_F_load_r15b (kind AIW: autoplay re-set at each turn start).
- RUN r12_F_load_r15b STARTED 15:55:19 (kind AIW, DLL: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48)) ((e) the rc3 save under rebuilt15, 3 autoplay turns)
- RESTORED 15:58:01 (r12_F_load_r15b): DONE after 139 s; DLL back: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48); state {'dirty': False, 'last': 'r12_F_load_r15b'} running [] control file False; saves checked: 338 files, 0 new, 2 changed, 15 missing; PythonErr 0 bytes
- **r12_F_load_r15b** ((e), kind AIW): the rc3 save under rebuilt15 plays 3 autoplay turns 1507 -> 1510 (8.3-11.0 s), 10 PASS 0 FAIL of my checks, PythonErr 0. **(e) PASS both ways: rebuilt15 -> rc3 (stageE_recalc in 5 rc3 runs) and rc3 -> rebuilt15 (plots identical, KP records kept, plays on); no save-format change.**
- RUN r12_F_pic_sol STARTED 15:58:20 (kind PIC, DLL: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48)) (PICTURES, the INSTALLED game: Sol stage features of the 08:18-08:23 pass on a new small C2C_Sol map; Venus per terrain)
- RESTORED 16:07:12 (r12_F_pic_sol): DONE after 496 s; DLL back: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48); state {'dirty': False, 'last': 'r12_F_pic_sol'} running [] control file False; saves checked: 338 files, 0 new, 2 changed, 15 missing; PythonErr 0 bytes
- RUN r12_F_story STARTED 16:08:49 (kind PIC, DLL: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48)) (PICTURES, the INSTALLED game: a KE story popup at the human turn start of its pacer slot, copy of stageE_recalc)

### Stage F job 2 - the Sol stage features as INSTALLED
- **Which pass is in the game (hash):** all 24 installed `Assets\art\Terrain\Horizons\hz_ft_{mars,moon,venus}\*` files
  (21 nif + 3 dds) are byte-identical (sha1) to `staging\KS\Assets\art\Terrain\Horizons` and to `art3d\out\r12` -
  the export of **2026-12-02 08:18-08:23**. All 24 differ from the 2026-12-01 21:18 pass kept in
  `backups\ks_before_recover_0835\KS` (the pass Stage D pictured at 07:34): every nif changed (in the new pass the
  three varieties of a feature have the same size - same objects, other scatter - as decision 21 asks), the dds same size,
  new bytes. So the game holds the NEWER pass, not seen by Stage D.
- RUN r12_F_pic_sol (above; PIC, NEW small C2C_Sol map, rebuilt15, the installed game; scenario r12_F_pic.py = r12_D5_art
  + a census and Venus per terrain): 54 of 54 pictures OK (`bench\out\r12_F_pic_sol\shots`; sheets
  `content\r12\bench\runs\F_sheet_default.png`, `F_sheet_close.png`, `F_sheet_venus.png`, `F_sheet_variety.png`,
  `F_sheet_variety_venus.png`). Census: Mars 45, Moon 37, Venus 29 flat body plots, **no peaks or hills on any body**
  (so Stage D's bare areas were not skipped peak plots); every body plot got the feature (Python read-back per picture).
  (The "You have been defeated" text in the frames: the seat's settler removed for the pictures - harmless.)
- **Verdicts** (looked at every sheet and two frames at full size):

| feature | verdict | what the installed pass shows |
|---|---|---|
| Thaw Fields (Mars) | fine | dark wet streaks and small dark meltwater pools scattered over the red ground; the even leopard-spot repeat of Stage D is gone at default zoom (irregular streaks now) |
| Lichen Fields (Mars) | fine | dark green / brown mottling over the ground, subtle, no slab look |
| Green Mars | polish | one uniform olive carpet over the whole body (terrain art, not a KS model) - unchanged |
| Roofed Vales (Moon) | fine (polish optional) | now 3D glazed vaulted greenhouse tunnels with green growth inside, standing on the regolith - **no flat panel / slab any more**; scattered at random angles (read as greenhouse modules rather than roofed valleys) |
| Lunar Heath (Moon) | fine | small dark-green clumps, sparse growth |
| Green Moon | polish | the same olive carpet as Green Mars, identical on both bodies |
| Cooling Crust (Venus) | **wrong on one terrain** | dark crust plates with glowing orange cracks - good on Venus Lowlands (brown) and Highlands (grey); **on TERRAIN_VENUS (the bright yellow-green ground) almost nothing shows** although the plots carry the feature |
| Carbon Snowfields (Venus) | **wrong on one terrain** | pale grey irregular snow patches with relief - the stamped grid of Stage D is gone; dense on Lowlands / Highlands, **sparse and partly covered on TERRAIN_VENUS** (the yellow texture's soft fringe draws over the patch edges) |
| Temperate Basins (Venus) | **wrong on one terrain** | blue pools with green rims and green field strips - good on Lowlands / Highlands, **few on TERRAIN_VENUS** |
| varieties v0 / v1 / v2 | fine | same objects, other scatter (as decided); no visible tiling at default zoom |

- **Venus, the Stage D complaint, answered:** the bare bright areas are exactly the plots of **TERRAIN_VENUS** (core plot
  (39,10) bare: yellow-green; Lowlands (38,9): dark brown; Highlands (39,9): grey rock). Every one of those plots holds
  the feature, yet its decals do not show (or show only where they spill over from a neighbour) - the yellow terrain is
  drawn OVER the flat decals (exe drawing, seen in these frames; reason UNVERIFIED - likely the terrain's blend layer /
  height above the decal plane). For the KS art author: lift the Venus decals (or give them a vertical offset like the
  thaw pools / greenhouses, which do show) and re-picture on TERRAIN_VENUS. Mars and Moon: complete cover.
- RESTORED 16:12:25 (r12_F_story): DONE after 184 s; DLL back: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48); state {'dirty': False, 'last': 'r12_F_story'} running [] control file False; saves checked: 338 files, 0 new, 2 changed, 15 missing; PythonErr 0 bytes

### Stage F job 3 - a KE true story with its popup
- Why Stage D's `CyPlayer.trigger` showed nothing (r12_D7_history): EVENTTRIGGER_HZ_KE_E01_DAM_THAT_DID_NOT_HOLD needs
  TECH_IRRIGATION and is OBSOLETE with TECH_MEDIEVAL_LIFESTYLE (D7's save had every technology up to column 110), and its
  PythonCanDo `HzWorldwright.storyTurn` allows it only on game turn mod 48 == its slot (3). Both refuse silently.
- RUN r12_F_story (PIC, copy of stageE_recalc, the INSTALLED game, rebuilt15; scenario `scenarios\r12_F_story.py`): the
  seat on autoplay 1487 -> 1490 (no technology granted, so the story could not fire for the AI-run seat); at the human's
  turn start of 1491 (= slot 3) autoplay off, TECH_IRRIGATION granted (Medieval Lifestyle not known; no round-11 story in
  the last 2 turns; pacer memo empty), `CyPlayer.trigger` called. **The popup shows within 4 s WITH its picture**
  (`bench\out\r12_F_story\shots\ke_popup_4s.png` / `_9s.png`): the event panel on the right, the painted picture of
  a breached rubble dam in a wadi, and the text "In the first half of the third millennium BC, Egyptian builders set a
  wall of rubble faced with stone across Wadi Garawi, near Helwan ..." (Sadd el-Kafara). isTriggerFired stays 0 while the
  choice is open (expected: the event is recorded at the choice). **PASS - a KE story popup with its picture is seen.**
  Remark: the panel's text needs its scroll bar (longer than the box) - as round 11's stories. PythonErr 0.

### Stage F - summary and VERDICT on rebuilt15-rc3 (16:14)
| item | result |
|---|---|
| (a) does the AI choose map works, only where the potential rises | **chooses: YES (new)** - A4's log shows CHOSEN map works (Dig Channel in 2 of 5 cities from turn 40, score > 0, gain 24-90, against Solar Panels 37 / bamboo 6), no CHOSEN line below the 1-food minimum, the other works vetoed (gain 0). **Builds: NO** - 0 mapWorkCompleted in 60 + 120 turns on a new map with every technology and in 60 turns on the save; no worker ever took the work into its mission queue. Cause (r12_F_new_rc3_diag2): `CvUnitAI::AI_bestCityBuild` sends workers to the city plot with the HIGHEST best-build value; the channel's value is 12-45 while 31 of 35 plots of that city carry 214-1,010 - it never comes up. |
| (b) 9c, player's land under autoplay | **PASS 3 / 3** (60 turns, every AI granted; the autoplay seat's hook does not even score) |
| (c) nothing changed back, no canal, no hill levelled, PythonErr | **PASS** in all 9 rc3 runs; the one FAIL "feature changed back" (young forest grown then cleared, forest burnt and regrowing) is identical under rc2 on the same map - the game's own feature cycle, not rc3; no improvement lost to a map work; ordinary improvements not drawn away (33 / 60 vs rc2 33 / 58) |
| (d) turn time A / B / B / A | **rebuilt15 8.34 s, rc3 8.15 s per turn - equal** |
| (e) saves | **PASS both ways** (rebuilt15 save under rc3 in 5 runs; rc3 save under rebuilt15: 26,896 plots identical, KP records kept, plays on) - no save-format change |
| Sol features (installed = the 12-02 08:18-08:23 pass) | Thaw / Lichen / Lunar Heath / Roofed Vales (now 3D greenhouse vaults, no slab) / varieties: fine; Green Mars = Green Moon olive carpet: polish; **the three Venus features: wrong on TERRAIN_VENUS (the bright yellow-green ground draws over their decals)** |
| KE story popup | **PASS** - popup with its picture seen (Sadd el-Kafara), at the human's turn start of the story's pacer slot |

**VERDICT on rc3: "swap in after fixes":** rc3 is SAFE (b, c, d, e all PASS - it could replace rebuilt15 without harm),
but it does not reach its goal R2: the city AI now chooses a work, yet no AI ever builds one, because the worker AI
ranks it behind every ordinary improvement. Fix for r12-eng (rc4): give a chosen map work a value on the scale the
workers compare (e.g. the improvement loop's footing for the worker ranking too, or let `AI_bestCityBuild` consider
the city's best map work once the city has no plot above a threshold / every N turns), then the same R2 recipe
(`stage_f.ps1` NEWAI + `r12_F_ai.py` scn_newgame / scn_mwlog / scn_diag). Swapping rc3 alone changes nothing the
player can see. For r12-ks: lift the three Venus decals above TERRAIN_VENUS and re-picture (`r12_F_pic.py`).
**End state (16:14):** no game running; `dllswap.py status` in use rebuilt15 (sha1 df91ef0b6f48); no test stage; bench not
dirty; `integrate.py check --deep --dll rebuilt15` exit 0, files 6646 {'same': 6646}, Acts I / II / III installed,
generation r12 (`content\r12\bench\runs\F_final_check.txt`). No installed file was changed in Stage F (the log define was
set at run time by setDefineINT). Added: the dllswap variant `engine\dll\rebuilt15-rc3\` (a copy of rc3 + PDB, for the
swaps; harmless while not in use). Saves written only to `content\r12\bench\saves\` (F_rc3_made + the run copies).

## Stage G1 - Venus stage features on TERRAIN_VENUS (bench owner `r12-bench3`, 2026-12-02 from 16:15)
(The first attempt below stopped at test_stage's refusal; the hypotheses in it were partly WRONG - depth write does not
help. Read "Stage G1 continued" for the runs, the cause, the fix and the verdict.)
- Start state (16:15): no game running; `dllswap.py status` in use rebuilt15 (sha1 df91ef0b6f48); `test_stage.py status`
  "no test install in place".
- **STOPPED before any run: a test stage of KS cannot be made on this game.** `python tools\test_stage.py install KS --dll
  rebuilt15` -> exit 1, "REFUSED: 31 files of this test install exist in the game already (a batch that is installed, or a
  test install without its manifest). Nothing was changed." (the 7 KS module / text files and the 24 model files). The
  refusal is by design (`test_stage.py` 591-596: a stage never overwrites an existing game file); R12_TOOLS.md has no way to
  stage an INSTALLED batch's art over itself (only the shared building art define of VK / VL is swapped, `skyline_unit`).
  By the job's rule no file was copied by hand. **No game was started, so: 0 runs, 0 RUN STARTED / RESTORED lines, no
  picture sheets, no verdict per feature per terrain.**
- What was learnt without the game (offline, read only):
  * the three Venus terrains' art defines differ only in texture and LayerOrder (VENUS 36 `venusblend.dds` with Grid
    `grid.dds`; LOWLANDS 37, HIGHLANDS 38, own texture as Grid); all `AlphaShader 0`.
  * the decals of Mars Thaw Fields (which show on every Mars terrain) and of the Venus features use the SAME material:
    'ground' part = alpha property 0x12ED threshold 0, z-buffer flags 13 (test, NO depth write), zfunc 3 (less-equal),
    z 2.5; opaque parts ('solid', 'snow3d') z flags 15 (test + write) - read back from the installed nifs with nifkit.load.
    So the model material is not what differs; the terrain is.
  * Stage F's full frame `bench\out\r12_F_pic_sol\shots\carbon_snowfields_on_venus.png`: on the yellow ground the OPAQUE
    parts show (dark rocks, cut blocks, the snow3d drifts), while the blended no-depth-write decals are missing or cut by
    the yellow texture's fringe. Consistent with: the yellow terrain (or a pass of it) is drawn AFTER the blended decals
    and, as they write no depth, over them. UNVERIFIED (no picture of a test variant).
- Plan for when a stage is possible (cheapest first, one picture round): v0 = decals with depth write + a low alpha test
  (the kit's 'blend_zw', threshold ~16), v1 = the same decals lifted to z 6 without depth write (tells height from draw
  order), v2 = 'cutout' (alpha test 128, depth write); put one variant per variety file so `setFeatureType(f, variety)`
  shows all three in ONE run on TERRAIN_VENUS / LOWLANDS / HIGHLANDS (default and close zoom); Mars / Moon files untouched.
  Needs a tools-side way to swap the installed KS art files for staged ones and put them back byte for byte (like the
  skyline swap), or a KS remove / re-install around the test (`integrate.py remove KS ...` is a real removal - coordinator's
  call).
- End state (16:25): no game running; no test stage; `dllswap.py status` in use rebuilt15 (sha1 df91ef0b6f48);
  `integrate.py check --deep --dll rebuilt15` exit 0, `files: 6646 {'same': 6646}`, Acts I / II / III installed
  (`content\r12\bench\runs\G1_final_check.txt`). No file in Assets, staging, art3d\out or models_KS.md changed.

### Stage G1 continued (coordinator's go-ahead 2026-12-02 ~16:40: the tools change, then the picture rounds)
- Tools: `test_stage.py --over-installed` (R12_TOOLS.md section L), sandbox proof ALL PASS (below). Round 1 test variants staged in staging\KS (v0 = zw, v1 = lift, v2 = cutout), originals kept in `content\r12\bench\g1\ks_venus_before` (sha1 list `g1\sha1_before.txt`).
- RUN r12_G1_pic1 STARTED 16:41:45 (kind PIC, DLL: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48)) (PICTURES, G1 round 1 on the over-installed KS stage: Venus features, v0 zw / v1 lift / v2 cutout, all Venus plots one variety at a time)
- RESTORED 16:52:01 (r12_G1_pic1): DONE after 579 s; DLL back: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48); state {'dirty': False, 'last': 'r12_G1_pic1'} running [] control file False; saves checked: 338 files, 0 new, 2 changed, 15 missing; PythonErr 0 bytes
- RUN r12_G1_pic2 STARTED 16:56:33 (kind PIC, DLL: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48)) (PICTURES, G1 round 2: v0 opaque decals (diagnostic) / v1 alpha-test-only cutout (cutout_nb) / v2 blend lifted 12)
- RESTORED 17:06:23 (r12_G1_pic2): DONE after 551 s; DLL back: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48); state {'dirty': False, 'last': 'r12_G1_pic2'} running [] control file False; saves checked: 338 files, 0 new, 2 changed, 15 missing; PythonErr 0 bytes
- RUN r12_G1_pic3 STARTED 17:07:30 (kind PIC, DLL: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48)) (PICTURES, G1 round 2 files again, the scenario now clears the feature between varieties: v0 opaque / v1 cutout_nb / v2 blend lifted 12)
- RESTORED 17:17:16 (r12_G1_pic3): DONE after 549 s; DLL back: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48); state {'dirty': False, 'last': 'r12_G1_pic3'} running [] control file False; saves checked: 338 files, 0 new, 2 changed, 15 missing; PythonErr 0 bytes
- RUN r12_G1_pic4 STARTED 17:21:37 (kind PIC, DLL: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48)) (PICTURES, G1 FINAL: the fix (cutnb decals) in all three variety files, staged = art3d out r12)
- RESTORED 17:31:24 (r12_G1_pic4): DONE after 550 s; DLL back: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48); state {'dirty': False, 'last': 'r12_G1_pic4'} running [] control file False; saves checked: 338 files, 0 new, 2 changed, 15 missing; PythonErr 0 bytes
- Real use of the stage (each round): `python tools\fingerprint.py take content\r12\bench\g1\fp_before.json --art` (16:40,
  9243 files), then `test_stage.py install KS --dll rebuilt15 --over-installed` -> exit 0, "31 installed files of KS
  will be replaced by the staged bytes (9 of them differ)"; status listed all 31 "swapped (KS)". Between rounds:
  `remove` (exit 0, "31 replaced installed files VERIFIED"), new variants staged, install again.
- Scenario `content\r12\bench\scenarios\r12_G1_pic.py` (new small C2C_Sol map, Venus only: the SAME variety on every
  Venus plot at a time, close shots at the three terrains' core plots (39,10) VENUS / (38,9) LOWLANDS / (39,9)
  HIGHLANDS, a closer one on VENUS, the body centre at default zoom); driver `content\r12\bench\stage_g1.ps1` (=
  stage_f.ps1 without the compile wait). Sheets: `g1\g1sheets.py <run> <tag>` -> `runs\G1_sheet_<tag>_<feature>.png`
  (rows v0 / v1 / v2, columns VENUS / LOWLANDS / HIGHLANDS / closer) and `G1_sheet_<tag>_default.png`.
- **Round 1 (r12_G1_pic1; v0 blend + depth write threshold 24, v1 blend lifted 3.5, v2 cutout 0x12ED):** every row
  identical = ONLY variety 0 was on screen: setFeatureType(f, v) over a plot that already holds f with another variety
  did NOT redraw the model (the scenario now clears the feature and waits 2 s between varieties). Result kept: **blend
  WITH depth write (v0) is hidden on TERRAIN_VENUS exactly like the installed blend** - depth write does not help.
  Sheets G1_sheet_r1_*.
- **Round 2 (r12_G1_pic2; v0 opaque = no alpha property, v1 alpha TEST only (new nifkit kind cutout_nb, flags 0x1200,
  threshold 128), v2 blend lifted 12):** the same variety bug (all rows = v0): **opaque decals show on all three
  terrains** (hard 10-gons - a diagnostic, not a look). Sheets G1_sheet_r2_*.
- **Round 3 (r12_G1_pic3; round 2's files, scenario fixed):** v0 opaque shows everywhere; **v1 cutout_nb shows on all
  three terrains** for all three features (irregular hard outline from the painted alpha, the crust seams glow);
  v2 blend lifted 12 still partly hidden on the yellow ground and floats. Sheets G1_sheet_r3_*.
- **CAUSE (as far as proven):** on TERRAIN_VENUS the exe draws the terrain OVER alpha-BLENDED model parts (tested: blend,
  blend + depth write, blend lifted 12); parts without blending (opaque, alpha-test-only) are not covered. Why this one
  terrain is drawn after the sorted alpha pass (and Mars' terrains are not) is UNVERIFIED - the three Venus art defines
  differ only in texture (VENUS: venusblend.dds, Grid grid.dds) and LayerOrder. Not pictured: 'cutout' 0x12ED (blend bit
  + test 128) and lift 3.5 (round 1's variety bug).
- **FIX:** Venus decals ('ground', Cooling Crust's 'glow') as `cutout_nb` in all three variety files
  (`_r12_ft_common.DECAL_MODE['venus'] = 'cutnb'`), exported to `art3d\out\r12\hz_ft_venus` and staged to
  `staging\KS\Assets\art\Terrain\Horizons\hz_ft_venus` (kit-verified source and copy); old / new sha1 in
  `staging\KS\_work\models_KS.md` (9 nifs changed, hz_ft_venus.dds unchanged). Mars / Moon files untouched (staged =
  out = installed, sha1).
- **Round 4 = FINAL (r12_G1_pic4, the fix in v0 / v1 / v2):** sheets `runs\G1_sheet_final_cooling_crust.png`,
  `_carbon_snowfields.png`, `_temperate_basins.png`, `_default.png`. Verdict per feature per terrain:

| feature | TERRAIN_VENUS | VENUS_LOWLANDS | VENUS_HIGHLANDS | note |
|---|---|---|---|---|
| Cooling Crust | **shows** (was: hidden) | shows | shows | dark crust patches with orange seams, all 3 varieties, default + close zoom |
| Carbon Snowfields | **shows** (was: sparse / cut) | shows | shows | grey snow patches with drifts; the soft fringe is now a hard irregular edge |
| Temperate Basins | **shows** (was: few) | shows | shows | blue pools with green rims, striped crop patches, shrubs |

  Remaining look (polish, not a defect): the patch edges are hard instead of soft on ALL Venus terrains (the price of
  leaving the blended pass); the steam wisps of Cooling Crust are still blended (small, not checked on the yellow ground).
- Restore after round 4: `test_stage.py remove` exit 0 ("31 replaced installed files VERIFIED byte-identical"; the DLL
  and PDB byte-identical). `fingerprint diff fp_before fp_after`: added 0, removed 0, changed 0, **touched 1**
  (hz_ft_venus.dds: same bytes, other time - the re-staged texture had a new time stamp and remove skipped files whose
  bytes were already right). Fixed in test_stage.py (a same-bytes file gets the kept original's time stamp back too);
  that one time stamp was put back by hand from fp_before (os.utime, bytes untouched); `fp_diff2`: **added 0, removed 0,
  changed 0, unchanged 9243 = 0 / 0 / 0**. The sandbox proof re-run after the fix: ALL PASS
  (`tools\r12proof\prove_over_installed.out.txt`).
- **End state (17:36):** no game running; `test_stage.py status` "no test install in place"; `dllswap.py status` in use
  rebuilt15 (sha1 df91ef0b6f48); bench state not dirty (last r12_G1_pic4); `integrate.py check --deep --dll rebuilt15`
  exit 0, `files: 6646 {'same': 6646}`, Acts I / II / III installed (`runs\G1_final_check.txt`). The FIX is staged, NOT
  installed (the game keeps the old Venus models until the small re-install).
- Harness notes: a `tail -f` monitor on runs\stage_g1.txt locks the file on Windows (the driver's Add-Content failed for
  r12_G1_pic1 / pic2 - the paper lines above were written); one `test_stage.py remove | Select-Object -First 1`
  reported exit -1 (the pipe closed early; the remove had finished - its manifest was gone and the next install was
  accepted) - do not truncate the output of remove / install.

## Stage G2 - rebuilt15-rc4 (bench owner `r12-bench3`, 2026-12-02 from 17:50)
- Start state: no game running; no test stage; `dllswap.py status` in use rebuilt15 (sha1 df91ef0b6f48). rc4 (`content\r12\engine\dll\rebuilt15-rc4`, DLL sha1 a88cfc815fd0880e542bcd41fbd02b16e8ff94c9, PDB b84cc073bf49) copied to `engine\dll\rebuilt15-rc4\` (DLL + PDB, hashes checked) - a dllswap variant. Driver `content\r12\bench\stage_f.ps1` (DLL back to rebuilt15 and checked after every run), scenario `r12_F_ai.py`; log analysis `content\r12\bench\g2\g2_slots.py <run>` (CHOSEN / SLOT lines + mapWorkCompleted events).
- RUN r12_G2_new60 STARTED 17:42:28 (kind NEWAI, DLL: in use: rebuilt15-rc4  (10444800 bytes, sha1 a88cfc815fd0)) (F1-F3: NEW small C2C_Sol map, every seat AI, every technology, 4 extra workers each, 60 turns, log on - r12_F_new_rc3b's recipe)
- RESTORED 17:48:40 (r12_G2_new60): DONE after 346 s; DLL back: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48); state {'dirty': False, 'last': 'r12_G2_new60'} running [] control file False; saves checked: 338 files, 0 new, 2 changed, 15 missing; PythonErr 0 bytes
- RUN r12_G2_new120 STARTED 17:49:40 (kind NEWAI, DLL: in use: rebuilt15-rc4  (10444800 bytes, sha1 a88cfc815fd0)) (F1-F3 for 120 turns, the same recipe; scenario r12_G2_ai.py = r12_F_ai.py + per-plot feature-change lines)
- RESTORED 18:01:20 (r12_G2_new120): DONE after 672 s; DLL back: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48); state {'dirty': False, 'last': 'r12_G2_new120'} running [] control file False; saves checked: 338 files, 0 new, 2 changed, 15 missing; PythonErr 0 bytes
- RUN r12_G2_9c_1 STARTED 18:03:29 (kind AIW, DLL: in use: rebuilt15-rc4  (10444800 bytes, sha1 a88cfc815fd0)) (F4 9c run 1 of 3: copy of stageE_recalc, player 0 on AI autoplay, every AI civilization + player 0 granted up to column 110, 20 turns, log on)
- RESTORED 18:14:37 (r12_G2_9c_1): DONE after 642 s; DLL back: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48); state {'dirty': False, 'last': 'r12_G2_9c_1'} running [] control file False; saves checked: 338 files, 0 new, 2 changed, 15 missing; PythonErr 0 bytes
- RUN r12_G2_9c_2 STARTED 18:16:25 (kind AIW, DLL: in use: rebuilt15-rc4  (10444800 bytes, sha1 a88cfc815fd0)) (F4 9c run 2 of 3: copy of stageE_recalc, player 0 on AI autoplay, every AI civilization + player 0 granted up to column 110, 20 turns, log on)
- RESTORED 18:26:40 (r12_G2_9c_2): DONE after 587 s; DLL back: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48); state {'dirty': False, 'last': 'r12_G2_9c_2'} running [] control file False; saves checked: 338 files, 0 new, 2 changed, 15 missing; PythonErr 0 bytes
- RUN r12_G2_9c_3 STARTED 18:26:46 (kind AIW, DLL: in use: rebuilt15-rc4  (10444800 bytes, sha1 a88cfc815fd0)) (F4 9c run 3 of 3, same recipe + a save at the end for F6)
- RESTORED 18:37:59 (r12_G2_9c_3): DONE after 648 s; DLL back: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48); state {'dirty': False, 'last': 'r12_G2_9c_3'} running [] control file False; saves checked: 338 files, 0 new, 2 changed, 15 missing; PythonErr 0 bytes
- RUN r12_G2_T_a1 STARTED 18:38:02 (kind T, DLL: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48)) (F5 turn time A / B / B / A: Stage C recipe, copy of stageE_recalc, player 0 on autoplay, 12 turns)
- RESTORED 18:43:00 (r12_G2_T_a1): DONE after 271 s; DLL back: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48); state {'dirty': False, 'last': 'r12_G2_T_a1'} running [] control file False; saves checked: 338 files, 0 new, 2 changed, 15 missing; PythonErr 0 bytes
- RUN r12_G2_T_b1 STARTED 18:43:05 (kind T, DLL: in use: rebuilt15-rc4  (10444800 bytes, sha1 a88cfc815fd0)) (F5 turn time A / B / B / A: Stage C recipe, copy of stageE_recalc, player 0 on autoplay, 12 turns)
- RESTORED 18:47:58 (r12_G2_T_b1): DONE after 265 s; DLL back: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48); state {'dirty': False, 'last': 'r12_G2_T_b1'} running [] control file False; saves checked: 338 files, 0 new, 2 changed, 15 missing; PythonErr 0 bytes
- RUN r12_G2_T_b2 STARTED 18:48:03 (kind T, DLL: in use: rebuilt15-rc4  (10444800 bytes, sha1 a88cfc815fd0)) (F5 turn time A / B / B / A: Stage C recipe, copy of stageE_recalc, player 0 on autoplay, 12 turns)
- RESTORED 18:52:59 (r12_G2_T_b2): DONE after 268 s; DLL back: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48); state {'dirty': False, 'last': 'r12_G2_T_b2'} running [] control file False; saves checked: 338 files, 0 new, 2 changed, 15 missing; PythonErr 0 bytes
- RUN r12_G2_T_a2 STARTED 18:53:02 (kind T, DLL: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48)) (F5 turn time A / B / B / A: Stage C recipe, copy of stageE_recalc, player 0 on autoplay, 12 turns)
- RESTORED 18:58:10 (r12_G2_T_a2): DONE after 281 s; DLL back: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48); state {'dirty': False, 'last': 'r12_G2_T_a2'} running [] control file False; saves checked: 338 files, 0 new, 2 changed, 15 missing; PythonErr 0 bytes
- RUN r12_G2_load_r15 STARTED 18:58:14 (kind AIW, DLL: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48)) (F6: the save made under rc4 loaded under rebuilt15, every plot compared, 3 autoplay turns)
- RESTORED 19:09:30 (r12_G2_load_r15): GAME EXITED after 654 s; DLL back: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48); state {'dirty': False, 'last': 'r12_G2_load_r15'} running [] control file False; ; PythonErr 0 bytes
- RUN r12_G2_load_r15b STARTED 19:10:05 (kind AIW, DLL: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48)) (F6: the rc4 save under rebuilt15, 3 autoplay turns - autoplay re-set at each turn start)
- RESTORED 19:13:23 (r12_G2_load_r15b): DONE after 172 s; DLL back: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48); state {'dirty': False, 'last': 'r12_G2_load_r15b'} running [] control file False; saves checked: 338 files, 0 new, 2 changed, 15 missing; PythonErr 0 bytes
- RUN r12_G2_auto STARTED 19:13:29 (kind PROBE, DLL: in use: rebuilt15-rc4  (10444800 bytes, sha1 a88cfc815fd0)) (F7 + F4 stale case: copy of stageE_recalc, HUMAN seat, End Turn route; switches off 3 turns, then a channel site by Python + Dig Channel ON, 4 autoplay turns, then 8 human turns with 2 automated workers)
- RESTORED 19:30:44 (r12_G2_auto): GAME EXITED after 1013 s; DLL back: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48); state {'dirty': False, 'last': 'r12_G2_auto'} running [] control file False; ; PythonErr 0 bytes
- RUN r12_G2_auto_new STARTED 19:31:13 (kind NEWE, DLL: in use: rebuilt15-rc4  (10444800 bytes, sha1 a88cfc815fd0)) (F7 + F4 stale case on a NEW Duel map, HUMAN seat, End Turn route (no AI has met the player): river-city trick, farms, 2 automated workers; switches off 3 turns, Dig Channel ON, 4 autoplay turns, 8 human turns)
- RESTORED 19:35:49 (r12_G2_auto_new): GAME EXITED after 254 s; DLL back: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48); state {'dirty': False, 'last': 'r12_G2_auto_new'} running [] control file False; ; PythonErr 0 bytes
- **F1-F3 (r12_G2_new60 / r12_G2_new120; NEW small C2C_Sol map, every seat AI, every technology, 4 extra workers each,
  log on - Stage F's recipe; scenario `r12_G2_ai.py` = r12_F_ai.py + per-plot feature-change (FCH) and canal (ICH)
  lines; analysis `g2\g2_slots.py`):**
  * 60 turns: 15,884 log lines, 20 CHOSEN (player, plot, build), **8 SLOT lines, every one with an earlier CHOSEN line
    of the same build**. **The first round-12 work ever built by an AI: Dig Channel at (46,46), Mbanza Kongo (player 4) -
    CHOSEN, SLOT turn 31 (unit 24586), mapWorkCompleted turn 32**; purpose holds (the farm at (46,46) made fresh; the
    city itself already had fresh water). The other 7 SLOT lines are live plantings (BUILD_PLANT_BAMBOO, also map works
    for A1 / A4). 9 PASS 1 FAIL: the FAIL is "feature changed back" at (59,47) none -> young forest -> none, the game's own
    growth / clearing, identical under rc2 / rc3 in Stage F.
  * 120 turns: 45,830 lines, 26 CHOSEN, **19 SLOT lines (the channel + 18 bamboo plantings in 5 cities), 0 without an
    earlier CHOSEN line; one work per city at a time: 0 violations** (a planting slot counted finished at its feature
    change - all 18 were followed by one); still **1 round-12 work in 120 turns** (the same channel). 8 PASS 2 FAIL:
    "feature changed back" 7 plots (growth / burning / clearing as in Stage F, among them the canal plot below) and
    **"no canal by an AI" FAILED: 2 SHIP CANALS by player 1** (Scandinavia) at (78,40) and (76,42), its own land with no
    working city, built by two UNIT_HZ_TUNNEL_BORING_CREW (BUILD_HZ_SHIP_CANAL, time 3000) turns 112-114 -
    **no CHOSEN and no SLOT line for them: not the slot, not the city AI.** Cause (read in `c2cbuild15\Sources`, rc4 =
    rc2 here): `CvUnitAI::AI_irrigateTerritory` (CvUnitAI.cpp 21279-21390, called from `AI_workerMove` 2474) irrigates
    the owner's plots that no city works with ANY build whose improvement carries irrigation (`hzBuildsWithImprovement(
    true)`, round 10's list) and keeps the LONGEST one (`10000 / (time + 1)`, smallest wins); KA's six canal improvements
    have `bCarriesIrrigation 1` (and `bCanMoveSeaUnits 1`), so the 3,000-time ship canal wins. A1's "the AI never builds
    canals" covered the city AI and `AI_fortTerritory` only. **This hole is in the INSTALLED rebuilt15 too** (Act I's
    canals, unchanged by A4 / A5; Stage F's rc3 120-turn run simply did not hit it). The player's automated workers are
    protected while their canal switches are off (`CvUnit::canBuild` 11153-11162 refuses an automated group a build the
    player switched off; KP's default is off); a seat under AI autoplay is NOT (its units are not "automated") - a canal
    on the player's land under autoplay is possible by this path (UNVERIFIED: not seen in 3 x 20 + Stage F's 3 x 20 turns).
    Fix for r12-eng: skip improvements with `isCanMoveSeaUnits()` in `AI_irrigateTerritory` (or in
    `hzBuildsWithImprovement`; `AI_improveBonus` 21652 uses the same list but needs a bonus trade / culture - check it too).
  * **F3:** improved worked plots of AI cities at turn 60 **36 of 59 (61.0 %, 7.2 per city) vs rc2 33 of 58 (56.9 %)**
    (Stage F r12_F_new_rc2b, same recipe); at turn 120 **43 of 107 (40.2 %) vs rc3 41 of 112 (36.6 %)**: not lower.
    Rate of round-12 works 0.07 (60 turns) / 0.03 (120 turns) per city per 20 turns (limit ~1). PythonErr 0; 2.95 / 3.99
    s per turn.
- **F4 (r12_G2_9c_1..3; copy of stageE_recalc, player 0 on AI autoplay, every AI civilization + player 0 granted to
  column 110, 20 turns, log on):** **9c PASS 3 / 3** (0 events, 0 plot type / river / terrain changes on the player's
  land, no canal), 10 PASS 0 FAIL each, **0 log lines for player 0**, and **0 CHOSEN lines at all** (6,222-6,239 lines:
  every work considered on the save's AI land has gain 0 - vetoed / no purpose, as with rc3). 12.3-14.6 s per turn with
  the grant. **Stale case NOT shown** (see F7: on the save the human-seat run stalled at an AI trade offer before the
  channel site could be cached; on a new map the cache at the site stayed empty).
- **F5 (A / B / B / A, Stage C recipe = kind T, copy of stageE_recalc, 12 autoplay turns, first left out;
  `r11tools\timing_stats.py`):** r12_G2_T_a1 rebuilt15 10.08 (median 9.48), T_b1 rc4 9.92 (9.62), T_b2 rc4 10.16 (10.08),
  T_a2 rebuilt15 10.67 (10.57); other programs' load 48-54 % in all four (NOT CLEAN, but mirrored). **rebuilt15 10.38 s,
  rc4 10.04 s per turn: equal within the noise.** PythonErr 0, HOOKERROR 0 in all four.
- **F6:** rc4 -> rebuilt15: `saves\G2_rc4_made.CivBeyondSwordSave` (r12_G2_9c_3, turn 1507, 3,119,649 bytes, snapshot
  `runs\G2_rc4_made_snap.tsv`) loaded under rebuilt15 (r12_G2_load_r15, r12_D8_reload.py): **26,896 plots, 0 differ**; it
  then stood at the human seat's turn (autoplay off in the save, as Stage F's r12_F_load_r15) and was stopped by
  `bench.py finish`; r12_G2_load_r15b (kind AIW, autoplay re-set each turn): 3 turns 1507 -> 1510, 10 PASS 0 FAIL,
  PythonErr 0. rebuilt15 -> rc4: stageE_recalc (made under rebuilt15) loaded and played under rc4 in 5 runs (9c 1-3,
  T_b1-2). **PASS both ways.**
- **F7 (NOT shown - harness limit, as Stage D):** r12_G2_auto (`scenarios\r12_G2_auto.py`, PROBE + End Turn route, copy
  of stageE_recalc, human seat): every new-work switch OFF at the start (PASS); human turn 1487 ended by End Turn with
  the player's 8 automated workers and the switches off: no map work, no land change; then **turn 1488 stalled on an AI
  trade offer** ("Ramkhamhaeng offers trade to <player>: Obsidian for Feathers" - the diplomacy screen; forced end does
  not help), stopped by `bench.py finish`. r12_G2_auto_new (kind NEWE, NEW Duel map, human seat, ctl:scn_newmap=1:
  Stage D's river-city trick at Rome (45,36), lake (44,37), channel site (45,37), 8 farms, 2 automated modern workers):
  End Turn not accepted ("focused False"), every turn ended by the forced end, the automated workers never moved
  (cache at the site '-'); stopped after turn 1. (My P0 check FAILED there only because KP's once-per-game default had not
  run yet at turn 0 - all flags 1 before its first look, as Stage D's `_firstLook()` showed.) What the code says
  instead: `CvUnit::canBuild` refuses an automated group every build its player switched off, so with KP's defaults
  the player's automation cannot dig, flood, reclaim or build canals; the "one builds it" half needs a person at the PC
  or a turn route that runs the human's automatic moves.
- **F8** (sea slot, polder by a work boat): not run (optional; no AI polder CHOSEN in any G2 run).

### Stage G2 - summary (19:36)
| test | result |
|---|---|
| F1 slot lines | **PASS** - SLOT lines exist (8 / 19), every one after a CHOSEN line of the same build; one work per city at a time (0 violations in 120 turns) |
| F2 AI works | **works: YES, but rare** - the first AI round-12 work ever (Dig Channel, Mbanza Kongo, turn 32, purpose holds); 1 in 120 turns in 5 cities, the rest of the slot use is bamboo planting. Nothing changed twice / back (type, terrain, river), no hill levelled. **FAIL: 2 ship canals by an AI** - not the slot: `AI_irrigateTerritory` (present in the installed rebuilt15 too) |
| F3 ordinary improvements | **PASS** - 61.0 % vs rc2 56.9 % (turn 60), 40.2 % vs rc3 36.6 % (turn 120); 0.03-0.07 works per city per 20 turns |
| F4 9c | **PASS 3 / 3**; on the player's save no AI ever chooses a work (0 CHOSEN); stale case not shown |
| F5 turn time | **equal** (rebuilt15 10.38 s, rc4 10.04 s; PC load ~50 % in all four) |
| F6 saves | **PASS both ways** (26,896 plots equal; plays on) |
| F7 automation | **not shown** (save: AI trade-offer stall; new map: End Turn not accepted) - switches enforced in `CvUnit::canBuild` (code read) |
| F8 sea slot | not run |

**VERDICT on rebuilt15-rc4: "install after fixes: AI_irrigateTerritory must never choose a canal improvement."** rc4 is
safe in everything it changes (9c 3 / 3, no plot changed back or twice, ordinary improvements not drawn away, turn time
and saves equal) and it reaches its goal in principle - for the first time an AI civilization dug a map work, in a
sensible place, through the slot, one at a time. But AI works stay RARE (1 round-12 work in 120 turns on a new map with
every technology; 0 chosen on the player's save, whose AI civilizations are vetoed), so the player will see little
change. The ship canals are not rc4's doing - they come from `AI_irrigateTerritory`, which picks the longest irrigation
carrier and is in the INSTALLED rebuilt15 since Act I - so installing rc4 as it is would not make anything worse; but
the right engine to install is rc4 + that one filter (`rc5`), checked by one 120-turn F2 run (no canal) and one 9c run.
If the coordinator prefers to install rc4 now, the canal fix should follow in the next engine.
- End state (19:36): no game running; no test stage; `dllswap.py status` in use rebuilt15 (sha1 df91ef0b6f48); bench not
  dirty (last r12_G2_auto_new); `integrate.py check --deep --dll rebuilt15` exit 0, `files: 6646 {'same': 6646}`
  (`runs\G2_final_check.txt`). Added: dllswap variant `engine\dll\rebuilt15-rc4\` (DLL a88cfc815fd0 + PDB b84cc073bf49).
  Saves written only to `content\r12\bench\saves\` (G2_rc4_made + the run copies). No installed file changed.

## Stage G3 - Lalibela, pass 2 (bench owner `r12-bench3`, 2026-12-02 from 19:45)
- Model: staging\VL\...\hz_wm_lalibela_churches (nif sha1 4b3dc5769e0a, dds 2b23644f12c4 = r12-lali pass 2). For the stage its row was moved from `models_VL_held.tsv` back to `models_VL.tsv` (both tables before kept in `content\r12\bench\g3\`). Tools: `test_stage.py` / `skyline_unit.py` (.bak_r12g3) - `--over-installed` now also covers an Act II model batch with a held model put back and leaves the 17 installed model entries of the shared art define as they are (R12_TOOLS.md L, addendum); sandbox proof `tools\r12proof\prove_over_installed_vl.py` ALL PASS, the KS proof again ALL PASS. Game fingerprint before: `g3\fp_before.json`. Stage: `test_stage.py install VK VL --over-installed` exit 0 - 34 installed model files swapped (same bytes), Lalibela's 2 files created, the art define 18 models (sha256 540225f99fba; only Lalibela's entry new).
- RUN r12_G3_pic1 STARTED 19:55:41 (kind PIC, DLL: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48)) (PICTURES, Lalibela pass 2 on the VK VL stage: new Duel map, flat / hill / steep (hill with flat neighbours) cities with Lalibela + Meroe + Tower of London, steep1 Lalibela alone; 4 turns x close / default, closer on the hill cities; driver stage_g1.ps1 - the engineer's compile does not hold a picture run)
- RESTORED 20:02:35 (r12_G3_pic1): DONE after 378 s; DLL back: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48); state {'dirty': False, 'last': 'r12_G3_pic1'} running [] control file False; saves checked: 338 files, 0 new, 2 changed, 15 missing; PythonErr 0 bytes
- (A first start of r12_G3_pic1 through `stage_f.ps1` waited at "busy (compile / assembly / proof)" - the engineer's rc5
  compile - and was stopped by me before any game started; the run was made with `stage_g1.ps1`, which does not wait
  for a compile.)
- **r12_G3_pic1** (PIC, new Duel map, `scenarios\r12_G3_pic.py` = r12_sky18_pic.py with four cities, population 10):
  flat Rome (44,35) flat grassland with Lalibela + Pyramids of Meroe + Tower of London; hill Ostia (40,40) hill / rocky
  (2 hill neighbours) with the same three; steep Signia (45,40) a lone hill among flat plots with the same three; steep1
  Circeii (37,30) a lone hill (tundra; its one hill neighbour made flat) with Lalibela ALONE. 44 of 44 pictures OK
  (camera turns 0 / 90 / 180 / 270 at close 0.10 and default 0.28, plus closer 0.06 of the three hill cities),
  PythonErr 0. Sheets `runs\G3_sheet_flat.png`, `_hill.png`, `_steep.png`, `_steep1.png`, `_closer.png`, crops
  `_crops.png`, `_steep_detail.png` (the last is Meroe's pyramid chapel, not Lalibela - kept as a look-alike warning).
- What the pictures show (looked at the sheets and six frames at full size):
  * **flat** (Rome): the red-brown Greek-cross church with its nested-cross roof on a low rock rim, beside the Tower of
    London and Meroe's pyramids; about a third of the Tower's size; the cross reads at close zoom. No skirt, no slab.
  * **hill / steep1** (the steepest case: a lone hill with flat ground all round, Lalibela alone): the v2 fault is GONE -
    no square box, no straight wall, no prow. On the downhill side the outcrop shows as a ROUNDED, irregular red-brown
    rock face with vertical joints and a ledge, about as tall as the church itself; the church sits on top of it. The
    talus boulders come out as scattered broken rocks at the foot on the falling side (Ostia, turn 90) - they read as
    scree, not as stray objects; no floating edge, no gap under the rock seen from any of the four sides.
  * **steep** (Signia, three wonders on a lone grassland hill): Lalibela half hidden by the city plot's wheat; seen from
    the south (turn 0) the same rounded rock face under the church. Nothing wrong.
  * **default zoom**: the model is a small red-brown speck in all four cities (the Tower of London is the only one of
    the three that reads at that zoom); the cross shape and the pit read only at close zoom. In no picture does the
    church read as sunk IN a pit: on flat ground it stands in a low rim, on a hill on a rock drum.
- **VERDICT: PASS** (the reason it was held back - a raised red-brown block on hills - is fixed; no block, slab,
  straight wall or floating edge on any side, the buried rocks show only as scree). Remarks for polish, not blockers:
  (1) on falling ground it reads as a church ON a round rock outcrop rather than IN a pit (the exposed face is about the
  church's height - the modeller's computed 7.3-9.7 units at 26.6 degrees); (2) at default zoom it is a speck, the cross
  shows only at close zoom. **Lalibela's row stays in `staging\VL\_work\models_VL.tsv`** (held file = header only) -
  Stage H installs it. Side effect until then: `integrate.py` counts an Act II batch as installed only when ALL its
  staged models are in the game, so `check` now reports "round 12 Act II: final/ carries VK; installed VK" (VL not
  listed) - expected until Stage H puts Lalibela in; the check itself is clean (exit 0, 6646 same).
- Tools (R12_TOOLS.md section L, addendum): `test_stage.py` (.bak_r12g3): for an Act II model batch named with
  `--over-installed` the per-file record (path in final/, game bytes = final's, a file the batch stages) replaces the
  "batch installed" test (an Act II batch with a held model put back never counts as installed); `skyline_unit.py`
  (.bak_r12g3): `plan(..., over_installed=True)` leaves art-define entries that already carry their installed model as
  they are (only the empty-template entries are switched; the switch-back check covers only those). Without the switch
  both behave exactly as before. Proof `tools\r12proof\prove_over_installed_vl.py` (sandbox of the G1 proof): A no switch
  -> REFUSED ("not the empty template"), unchanged; B exit 0, the art define differs ONLY in Lalibela's entry, its model
  created, status lists 34 swapped files; C remove exit 0, art define VERIFIED, sandbox fingerprint 0 / 0 / 0: ALL PASS;
  the KS proof re-run: ALL PASS.
- Restore: `test_stage.py remove` exit 0 - "Horizons_CIV4ArtDefines_Building.xml VERIFIED byte-identical (sha256
  52c402416cbd)", "34 replaced installed files VERIFIED byte-identical (sha1 + sha256)", 2 files and 1 empty art folder
  removed. Game fingerprint `g3\fp_before.json` vs `g3\fp_after.json` (--art): **added 0, removed 0, changed 0, unchanged
  9243**.
- End state (20:15): no game running; no test stage; `dllswap.py status` in use rebuilt15 (sha1 df91ef0b6f48);
  `integrate.py check --deep --dll rebuilt15` exit 0, `files: 6646 {'same': 6646}` (`runs\G3_final_check.txt`);
  `content\r12\engine\` not touched.

## Stage G4 - rebuilt15-rc5 (bench owner `r12-bench3`, 2026-12-02 from 20:30)
- rc5 (`content\r12\engine\dll\rebuilt15-rc5`, DLL sha1 6e189f3f0a7f057b31167e02575c158d945f4553, PDB c67421a2d1d0) copied to `engine\dll\rebuilt15-rc5\` (hashes checked). Scenario `r12_G2_ai.py` + an end-of-run census of every plot for canal improvements (CENSUS line). Driver `stage_f.ps1` via `g2\g4_chain.ps1`.
- RUN r12_G4_new120 STARTED 20:34:22 (kind NEWAI, DLL: in use: rebuilt15-rc5  (10444800 bytes, sha1 6e189f3f0a7f)) (G4 test 1: G2's 120-turn recipe - NEW small C2C_Sol map, every seat AI, every technology, 4 extra workers each, log on; + a canal census of every plot at the end)
- RESTORED 20:58:52 (r12_G4_new120): DONE after 1350 s; DLL back: in use: rebuilt15-rc5  (10444800 bytes, sha1 6e189f3f0a7f); state {'dirty': False, 'last': 'r12_G4_new120'} running [] control file False; saves checked: 338 files, 0 new, 2 changed, 15 missing; PythonErr 0 bytes
- !!! the DLL is NOT back to rebuilt15 after r12_G4_new120
- RUN r12_G4_9c STARTED 21:05:19 (kind AIW, DLL: in use: rebuilt15-rc5  (10444800 bytes, sha1 6e189f3f0a7f)) (G4 test 2: 9c - copy of stageE_recalc, player 0 on AI autoplay, every AI civilization + player 0 granted up to column 110, 20 turns, log on, canal census at the end)
- r12_G4_9c: NOT RUN - the game process the bench launched at 21:08 showed only a 'Steam Error' window (27 MB, no bench.log in 30 minutes); I stopped the bench run (its python) and ran `bench.py finish` (settings restored, saves checked 0 new / 0 changed); the driver put rebuilt15 back. Re-run as r12_G4_9c_b.
- RUN r12_G4_9c_b STARTED 21:39:22 (kind AIW, DLL: in use: rebuilt15-rc5  (10444800 bytes, sha1 6e189f3f0a7f)) (G4 test 2 again: 9c - copy of stageE_recalc, player 0 on AI autoplay, every AI civilization + player 0 granted up to column 110, 20 turns, log on, canal census at the end)
- RESTORED 22:28:22 (r12_G4_9c_b): DONE after 2786 s; DLL back: in use: rebuilt15  (10440704 bytes, sha1 df91ef0b6f48); state {'dirty': False, 'last': 'r12_G4_9c_b'} running [] control file False; saves checked: 338 files, 0 new, 2 changed, 15 missing; PythonErr 0 bytes
- r12_G4_new120: the driver's "DLL NOT BACK" line above is a timing artefact - the game process was still exiting
  when the driver switched (DLL locked); the next run's driver switched again and `dllswap.py status` read rebuilt15
  after the chain (21:38). The game exits slowly under the PC's load this evening (see below).
- **Test 1 - r12_G4_new120** (G2's recipe on rc5: NEW small C2C_Sol map, every seat AI, every technology, 4 extra
  workers each, log on, 120 turns): **canal census of every plot at the end: 0 canal improvements** (CENSUS PASS),
  "no canal by an AI" PASS (0 changes to a canal tile). Log 45,493 lines, 25 CHOSEN, **19 SLOT lines, every one after a
  CHOSEN line of the same build**, one work per city at a time (0 violations; all 18 planting slots closed by a feature
  change). **A round-12 work is built: Dig Channel at (46,46), Mbanza Kongo (player 4) - CHOSEN, SLOT turn 31, completed
  turn 32, purpose holds** (the same as G2 - the map and the AI's choices are the same, only the canals of player 1 are
  gone: (78,40) / (76,42) kept their land). Nothing changed twice or back (type / terrain / river), no hill levelled,
  terrain works only up, improved worked plots 44 of 107 (41.1 %; G2 40.2 %), 0.03 works per city per 20 turns,
  PythonErr 0 bytes. 10 PASS 1 FAIL: the FAIL is "feature changed back" on 7 plots - the game's own growth / burning /
  clearing, the same plots as G2 and Stage F (rc2 too). Turn time mean 9.06 s (median 5.28) against G2's 3.83 s - NOT
  comparable: other programs used 88 % of the PC in the timed window (G2: 50 %; chrome, OneDrive sync, Zoom), the game
  got 84 % of one core.
- r12_G4_9c: NOT RUN (the launched game showed a "Steam Error" window - see the line above).
- **Test 2 - r12_G4_9c_b** (9c on rc5: copy of stageE_recalc, player 0 on AI autoplay, every AI civilization + player 0
  granted to column 110, 20 turns, log on): **9c PASS** - 0 events, 0 plot type / river / terrain changes on the
  player's land, **0 canal improvements on the map at the end (census)**, **0 log lines for player 0** (0 CHOSEN in 6,222
  lines, as G2), 11 PASS 0 FAIL, PythonErr 0 bytes. 55.98 s per turn - the PC was at 100 % load from other programs
  the whole run (G2's 9c: 12.3-14.6 s); not a measurement of rc5.
- **G4 VERDICT: both tests PASS** -> Stage H (the coordinator's word): engine `rebuilt15b` = rc5. Turn time of rc5 was
  not measured cleanly tonight; the load proof of Stage H notes the installed game's turn time with the PC's load.
- State after G4 (22:30): no game, `dllswap.py status` in use rebuilt15 (df91ef0b6f48), no test stage, bench not dirty;
  dllswap variant `engine\dll\rebuilt15-rc5\` added.

## Stage H - the small re-install (records in content\r12\INSTALL_R12.md "Stage H")
- RUN r12_H1_load STARTED 23:39:28 (PIC via go12.ps1 directly - the drivers would put rebuilt15 back; fresh copy of the newest save, the INSTALLED game with rebuilt15b)
- RESTORED 23:54:22 (r12_H1_load): DONE after 821 s; game closed; bench not dirty; saves checked 0 new; PythonErr 0 bytes; DLL rebuilt15b stays (the installed engine)
- RUN r12_H2_venus STARTED 23:54:22 (PIC via go12.ps1, NEW small C2C_Sol map, the INSTALLED game: the three Venus features on the three Venus terrains, scenario r12_G1_pic.py)
- RESTORED 00:05:11 (r12_H2_venus)
- RUN r12_H3_lalibela STARTED 00:05:11 (PIC via go12.ps1, new Duel map, the INSTALLED game: Lalibela flat / hill / steep, scenario r12_G3_pic.py)
- RESTORED 00:14:26 (r12_H3_lalibela)
- r12_H2_venus: GAME EXITED after 620 s (29 of 49 pictures; the game ended by itself at game turn 36 while Carbon Snowfields variety 2 was on screen; no minidump, peak virtual 2,849 MB, PythonErr 0). Re-run as r12_H2_venus_b.
- RUN r12_H2_venus_b STARTED 00:15:53 (the same)
- RESTORED 00:32:07 (r12_H2_venus_b)
- r12_H2_venus_b: DONE, 49 of 49 pictures, PythonErr 0 (sheet `runs\H_sheet_venus.png`); r12_H3_lalibela: DONE, 44 of 44 (sheet `runs\H_sheet_lalibela.png`). The install record, C1, the load proof and the removal proof: `content\r12\INSTALL_R12.md` "Stage H". End state (00:41): no game, no test stage, rebuilt15b in use (sha1 6e189f3f0a7f), `check --deep --dll rebuilt15b` exit 0 {'same': 6648}, Acts I / II (VK VL) / III installed.
