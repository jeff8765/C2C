# Round 11 "Grandeur" - the real install (install engineer `r11-install`, 2026-11-29)

Written as I go; every line below is a command that was run and what it printed. Times are local.

## State at the start
- No Civ4BeyondSword process; `bench.py status`: idle (dirty False, running []); `dllswap.py status`: in use rebuilt14;
  HorizonsDev attributes Hidden, Directory; C: 230 GB free; no `tools\test_stage_manifest.json`.

## Step 1 - the two fixes

### 1a. Decision 31 - air units' free promotions (PASS)
Generators changed (each has a `.bak_r11d` copy beside it); outputs diffed against a snapshot taken before:
- `staging\RQ\_work\gen_rq.py`, UNIT_HZ_STRATOSPHERIC_BALLOON: the edit `('setx', 'FreePromotions', ...SENTRY, SENTRY2...)`
  became `('drop', 'FreePromotions')` (the clone UNIT_RECON_PLANE's list is removed too); its Help "that only scouts
  (Sentry I and II) and never fights" -> "that only scouts and never fights". Output diff: the FreePromotions block
  (10 lines) gone in Horizons_RQ_CIV4UnitInfos.xml, one Help line in Horizons_RQ_CIV4GameText.xml. Nothing else.
- `staging\UR\_work\gen_ur.py`: HAPS gets `drop(u, 'FreePromotions')` (it inherited SENTRY 1-3 from its clone
  UNIT_DRONE); Scramjet Recon Drone: `put(u, 'FreePromotions', free_promos(SENTRY, SENTRY2, SENTRY3))` replaced by
  `drop(u, 'FreePromotions')`, its XML comment no longer says "the Sentry line". Output diff: two 14-line
  FreePromotions blocks + the comment in Horizons_UR_CIV4UnitInfos.xml; the UR text file unchanged (it never named
  Sentry). `notes_UR.md` got an "Install 2026-11-29" line.
- `staging\UM\_work\gen_um.py`: LAFAYETTE_ESCADRILLE / FLYING_TIGERS / NO_303_SQUADRON `promo='PROMOTION_INTERCEPTION1'`
  -> `promo=None, icept=10`; `build()` adds `icept` to the clone's own `<iInterceptionProbability>` (the tag core
  fighters use, e.g. UNIT_EARLY_FIGHTER 35, UNIT_P51_MUSTANG 40) when promo is None; `help_text()` for them: "Its pilots
  intercept better: interception chance N, ten points above the M of the fighter it is built on." Output diff:
  interception 35->45 / 40->50 / 40->50, three FreePromotions blocks gone, three Help lines; art_UM.tsv unchanged.
  `verify_um.py` (copy `.bak_r11d`) accepts promo None only with no added promotion, interception = clone + 10 and a
  Help that states it.
- Other texts: no staged XML text of round 11 still says "Sentry I" / "Interception I" for an aircraft (grep; the
  one left, RZ's expedition party, is a land unit that keeps its promotions).
- Proof: verify_rq ERRORS 0 WARNINGS 2 (same 2 as before), verify_ur 0 / 0 (after `role_scan_ur.py`: 51 edges, 0
  faults, role_scan_ur.txt unchanged), verify_um 0 errors 1 warning (same as before);
  `validate_r11.py`: UM ERRORS 0 WARNINGS 0, UR ERRORS 0 WARNINGS 6 (WN build names, as before), RQ ERRORS 0 WARNINGS 1.

### 1b. Decision 32 (b) - Foreign Advisor step (PASS)
- `staging\LG\Python\patch_screens_LG.md` (copy `.bak_r11d`): `(xRes - 46) // (iCivicOptions + 5)` ->
  `(xRes - 46) // (iCivicOptions + 6)`; the block's comment and the section text say why.
- Geometry read from the installed `Assets\Python\Screens\Advisors\CvForeignAdvisor.py` drawInfo (lines 881-1055) and
  `HzTapestry.civicColumns`: with N = 21 categories the header centres are Govt at 3dx+32, category k at 3dx+32+k*dx
  (k = 0..20), "Favorite Civics" at 25dx+32 (aColTuple [dx*2]); the row panel is w = 26dx+32 wide. Measured on the
  bench pictures (Govt centre at screen x 262 / 223 / 196 = 3dx+32 + 14): content origin = screen x 14; the clip /
  scroll-bar edge is about screen x xRes-15, so the visible width is V = xRes - 29. Title width measured: 134 px at
  1920 (font 3b), 124 at 1600 (2b), 107 at 1366 (1b).
- Arithmetic (step dx; row = 26dx+32; title right edge = 25dx+32+T/2; V = xRes-29):
  | width | today (+5) | row / title right / V | with +6 | row / title right / V |
  |---|---|---|---|---|
  | 1920 | 72 | 1904 / 1899 / 1891 -> OVERFLOW (as seen) | 69 | 1826 / 1824 / 1891 -> fits, 65 px spare |
  | 1600 | 59 | 1566 / 1569 / 1571 -> fits by 2 px | 57 | 1514 / 1519 / 1571 -> fits, 52 px spare |
  | 1366 | 50 | 1332 / 1336 / 1337 -> fits by 1 px | 48 | 1280 / 1286 / 1337 -> fits, 51 px spare |
  Icons (iSize1 = min(iSize0-8, dx-8)) stay 56 / 48 / 40 at all three widths. The only cost: columns 2-3 px narrower
  (gap between the ~38 px abbreviations at 1366: 10 px instead of 12). Not worse at 1366 or 1600; +6 kept. (1024 also
  goes from overflow 1011 > 995 to 986 <= 995.)
- LG's offline test `_work\py_check\test_lg.py` (copy `.bak_r11d`): check C1 used the wrong panel model (xRes - 14, no
  title), under which 72 px "fitted" at 1920; now the measured model (V = xRes - 29, title half 67 / 62 / 54). Under it
  the old formula FAILS at 1920 (1904 > 1891) and the new one passes. 18 categories at 1366 narrow to 55 for 56 (no
  game has 18) - reported in the C1 line, not a fail.
- Proofs: `prepare_compile.py` + `compile_lg.py` in the game's python24.dll (32-bit PowerShell, `run_py24.ps1`):
  "RESULT: 7 files compiled, 0 failed" (patched_CvForeignAdvisor.py line 923 holds `+ 6`); test_lg.py in python24:
  "RESULT: 128 checks, 0 failed" (C1: 1920 69/56, 1600 57/48, 1366 48/40), Python 3 the same; `proof_patch_lg.py`
  "RESULT: 23 checks, 0 failed"; `validate_r11.py staging\LG` ERRORS 0 WARNINGS 0.

### 1c. Re-validation (PASS)
- `content\r11\tools_wip\selftest_r11.py`: "cases: 58 as expected, 0 not" (1,106 s).
- `content\r11\review\run_all_r11.py --start UM UR RQ LG` (run 20261129-030449): gen rc 0 for all four; names 0 / 0 / 0
  and LG 1 (its 13 accepted text-fragment matches, decision 28); validate ERRORS 0 in all four; verify 0; UR role 0.

## Step 2 - preconditions P and staging steps S (again, after the fixes)
- P1 PASS: no Civ4BeyondSword process; `bench.py status` state dirty False, running []; C: 230 GB free.
- P2 PASS: `hz_r11.py status` "58 active batches, 0 dropped", "plan state: final (202 placed, 0 draft-only ...)",
  "staged folders:" = the 58 codes in registry order.
- P3 PASS: `core_units.py check --r11` "tech unit: installed (generation: r8)", round-11 preflight ok (518 new
  technologies, core 1106602 -> 1135164 bytes, every prerequisite resolves, revert = original bytes); fonts patched.
- P4 PASS: `archive_r8_unit_r11.py --check` "... 0 differences".
- P5 PASS: `integrate.py check --deep` exit 0, "files: 4687 {'same': 4687}", "generation installed: r8; final/
  carries: r8". (No round-11 line is printed while final/ carries r8 - as in the bench's B0.)
- P6 PASS: no `tools\test_stage_manifest.json`.
- S1 PASS: `art\build_art.py promote --check` "1511 requested pictures; 1511 already in art/prod, 0 to copy, 0 not
  painted yet" - promote not run (nothing to copy; pictures frozen).
- S2 PASS (already applied in B0): `language_ladder_v2_pack.py check` "state: v2"; staged values = decision 22: Sacred
  22/23, Vernacular 25/26, Standard Tongue 28/29, Language Academies 31/32, Auxiliary 38/38, Multilingualism 47/47,
  Machine-Aided Translation 50/50, Plain Language 53/53, Habitat Creoles 76/80 (read from the staged XML).
  `language_ladder.py --check`: the core file is v1 (Codified 30/30 ... Xenosemiotic 70/80); v2 column = decision 22.
- S3 PASS: wonder_rebalance "apply: 0 values written; 199 of 200"; capstone_plan "apply: 0 values written; 15 of 15".
- S4 PASS: "verdicts: SAFE-EARLIER 14, SAFE-LATER 17, SAFE-SAME 2"; "accepted: 33; refused: none"; check "round 11: 33
  rows, 0 refused".
- S5 PASS: "--- violations: 0 ---"; emit exit 0, 13 WARNING lines, no rejected row, "all four files are byte-identical
  to the last run"; verify "55 checks, 0 FAILED".

## Step 3 - the real install (INSTALL_PLAN_R11 section 3)
- F1 PASS: `fingerprint.py take tools\fingerprint_before_install_r11.json --art` "7280 files fingerprinted" (the
  round-10 game as it was; = the bench's count before / after its stage).
- K1 PASS: `xcopy /E /I /Q final backups\final_r10_0312` "4702 File(s) copied" (final\ had 4,702 files).
- A1 PASS: `python tools\assemble.py --no-pack-models --dll rebuilt14` (no --standins: S1 lists no id), 03:14-~03:55,
  log `scratchpad\a1_assemble.log` (3,192 lines, stderr empty). Ends "assembly complete - next: python
  tools/integrate.py install" (the plan's "END" is this line), no "WITH FAILURES", no Traceback. On the way: "round 8
  weave: not run - round-11 batches are staged ..."; round 11 weave emit / "verify: 55 checks, 0 FAILED"; round 7
  re-homes "121 rows ... 0 refused; 1 of the applied rows are RISKY" (Blockchain, ruling 29 b closed: no change); round
  8 "68 rows ... 0 refused"; round 11 "33 rows ... 0 refused; 0 ... RISKY"; "Horizons_BK_CIV4GameText.xml: guide texts
  rewritten (the same 54 text keys ...)"; "validate round 9: ... (39) ... (not run again)"; "validate round 10: ...
  (30) ..."; round-11 validation "ERRORS: 0  WARNINGS: 140"; "delivered art verified ... 0 problems"; no STANDINS list
  (0 stand-ins); "fonts: 45 resource cells and 47 religion / corporation / property cells"; balance plans on final/
  "apply: 2 values written; 200 of 200" (wonder_rebalance), "0 values written; 15 of 15" (capstone), "0 values
  written; 300 of 306" (replace_apply); art check "art defines 3948 ... problems 0".
- C1 PASS: `integrate.py check --dll rebuilt14` exit 0; "files: 6383 {'same': 4663, 'CHANGE': 24, 'new': 1696}"; the 24
  "will replace" = BQ CI CN CU HC HR MB QC TR, TI VB, TX tech file, TY concepts, Horizons_CIV4ArtDefines_Building /
  _Movie, HzTapestry.py, guide texts AG BK KY QG TY XX, GameFont.tga + GameFont_75.tga (backup first); no
  FutureBuildings file among them; "round 11: final/ carries 58 batches (...); installed 0 (-)"; "technology plan:
  final; archived round-8 unit (tools/tech_units/r8): ok; fingerprint of the round-10 game ...: present"; "generation
  installed: r8; final/ carries: r11"; LG "wrappers (8 functions) pending" + 2 + 2 insertions pending.
- I1 PASS (no Civ4 process checked right before): `integrate.py install --dll rebuilt14` exit 0, log
  `scratchpad\i1_install.log` (89 lines, no warning): "tech unit: the installed core patch is not what final/ gives -
  taking it off before the files change"; "round-10 state: 23 files of the round-10 game archived ... (backups\r10_state)";
  **"installed 1720 files (2 mod files replaced with backup, 22 pack files refreshed)"**; core patch LG:
  CvRandomEventInterface.py / CvForeignAdvisor.py / CvCivicsScreen.py "patched (existing backup kept)", HzTapestry.py
  "patched (pack file, no backup)"; "core tech file patched (1135164 bytes, sha256 6c693afdeff9; backup ... kept)";
  "verified: all 6383 files of final/Assets are installed byte for byte ..."; "verified: tech unit whole - installed: 944
  core technologies + 518 in Horizons_TX_CIV4TechInfos.xml; every prerequisite resolves ...".
- V1 PASS: `integrate.py check --deep --dll rebuilt14` exit 0, "files: 6383 {'same': 6383}", "round 11: final/ carries
  58 batches (...); installed 58 (...)", "generation installed: r11; final/ carries: r11".
- I2 PASS: second install "installed 0 files (0 mod files replaced with backup, 0 pack files refreshed)", both
  "verified" lines, exit 0.
- L3 PASS: `language_ladder.py --v2` "v2 applied: 10 numbers changed, 183 civics in the file" (Codified 30/30 -> 34/35,
  World Language 37/37 -> 44/44, Universal Translator 50/50 -> 61/61, Telepathic 60/60 -> 70/70, Xenosemiotic 70/80 ->
  82/90; culture / espionage unchanged); `--check` "state: v2". (Ladder v2 = S2 (pack civics TI / VB, done before
  assembly, installed by I1) + L3 (core file); there is no separate L1 / L2 in the plan.)
- F2 PASS: `fingerprint.py take tools\fingerprint_after_install_r11.json --art` "8976 files fingerprinted"; diff
  **"added 1696, removed 0, changed 29, unchanged 7250"**, touched 1 ("t" HzAtlas.py, same bytes). The 29 = C1's 24 +
  Assets/XML/Technologies/CIV4TechInfos.xml + Assets/XML/Civilizations/CIV4CivicInfos.xml (L3) +
  CvRandomEventInterface.py, CvForeignAdvisor.py, CvCivicsScreen.py (LG) - exactly the plan's list.
- B1 (plan) PASS: `build_refs_r11.py` wrote tools\hz_refs_r11_installed.json; `build_names_r9.py --out
  content\r11\names_existing_r11.tsv` "24462 rows".
- **What the install wrote:** 1,696 new files + 29 changed files under `<mod>\Assets` (1,720 by the installer + the
  core tech file + 3 LG-patched core Python files + the core civic file by L3; HzTapestry.py is among the 24); 23
  round-10 files archived in `HZ\backups\r10_state`; round-10 final kept in `HZ\backups\final_r10_0312`.

## Removal of round 11 (as proved in the sandbox, plan section 4 - NOT run on the game)
Only with no Civ4 process running, from HZ in PowerShell:

    python tools\integrate.py remove RW RP RH RC RF RM RG RB RU RJ RK RO RD RA RT RE RL RY RN RZ RX RR RV RQ LB LF LQ LE LM LA UB UC UD UE UM UR NA NB PA PB PC PF PG PH IA IB IC ID IE JB JC EA EB EC WM WN LG KZ
        (D1; right: "tech unit: taking the core patch off ...", 9 "... re-homed lines put back", "removed 1511 pictures and
        models ...", "round-10 state: files of the round-10 game put back", "tech unit swapped: r8 (316 technologies),
        core tech file sha 9c28ee51c2d6", "removed 183 files of batches ...", exit 0, no "!!!"; interrupted: run it again)
    python tools\language_ladder.py
        (D2 = removal of ladder v2 in the core file; right: "v1 applied: 10 numbers changed, 183 civics in the file".
        The pack civics TI / VB go back to v1 with D1 - their round-10 files come back from backups\r10_state.)
    $env:HZ_FINAL_ROOT='backups\final_r10_0312'; python tools\integrate.py check --deep ; Remove-Item Env:HZ_FINAL_ROOT
        (D3; exit 0, every file same. Do NOT re-assemble final\ without round 11 before D1.)
    python tools\fingerprint.py take tools\fp_after_remove_r11.json --art
    python tools\fingerprint.py diff tools\fingerprint_before_install_r11.json tools\fp_after_remove_r11.json
        (D4; right: "added 0, removed 0, changed 0"; time-only "t" lines harmless)
    staging back to round 10 only if round 11 is abandoned (D5): python tools\rehome_apply_r11.py revert ;
        python tools\language_ladder_v2_pack.py revert ; then gen_ti.py / gen_vb.py ; assemble with --no-r11
    python tools\build_refs_r11.py ; python tools\build_names_r9.py --out content\r11\names_existing_r11.tsv   (D6)
Saves made with round 11 do not load after its removal. Ladder v2 alone (keeping round 11): `python
tools\language_ladder.py` (core file back to v1) - the pack civics' v2 values stay unless TI / VB are regenerated
after `language_ladder_v2_pack.py revert` and re-installed; UNVERIFIED as a separate step on the game.

## Step 4 - proof in the real game (round 11 installed, no stage; every run behind the player's windows)
Launcher: `bench\r11tools\go_install.ps1 <key>` (NEW file: go.ps1's guard, save-copy check and memwatch11 + bgguard for
every run; keys IFA IDATA IGIANT IPLAY). New scenario `bench\scenarios\install_r11.py` (compiled in python24.dll:
"RESULT: 1 files compiled, 0 failed"). Bench list `bench\scenarios\r11_lists.tsv` regenerated from staging by
`make_r11_lists.py` (copy `.bak_r11d`): the six air units' `fp=` entries are gone; it also carries 22 "BM" rows the
tool emits now (1,554 rows).

### r11i_fa (04:04, new Duel C2C_Sol game, 1920x1080, player 0 human): PASS (one test fault, below)
- LANGV2 PASS: "18 language civics; every gold / research = decision 22": Nonverbal 0/0, Native 6/6 (col 1), Trade
  13/13 (25), Interpreters 19/19 (29), Sacred 22/23 (40), Vernacular 25/26 (54), Standard Tongue 28/29 (69), Language
  Academies 31/32 (70), Codified 34/35 (88), Auxiliary 38/38 (94), World Language 44/44 (103), Multilingualism 47/47
  (109), Machine-Aided Translation 50/50 (116), Plain Language 53/53 (127), Universal Translator 61/61 (148), Telepathic
  70/70 (156), Habitat Creoles 76/80 (170), Xenosemiotic 82/90 (176).
- LANGUP PASS: by technology column every rung is a step up in gold AND research.
- AIRFP PASS: the six air units list no free promotion at all now (none SENTRY / INTERCEPTION), created with initUnit.
- AIRIC PASS: interception chance in the engine's own unit help (TXT_KEY_UNITHELP_INTERCEPT_AIRCRAFT, CvGameTextMgr.cpp
  18144; no Python getter exists for it): Lafayette Escadrille 45 (clone Early Fighter 35), Flying Tigers 50 (P-51 40),
  No. 303 Squadron 50 (P-51 40).
- FA PASS: Foreign Advisor Info tab opened, drawn and closed by script without an exception; the screen reported
  "xRes 1920, iResID 2, iTab 4, civic categories 21" -> LG's step 69. PythonErr.log empty at the end.
- FAFILE: TEST FAULT, not a game fault - my scenario opened the module's `__file__`, which is relative to the mod folder
  ('assets/python\screens\advisors\CvForeignAdvisor.py'), from the game's working folder: IOError. Offline instead: the
  installed `<mod>\Assets\Python\Screens\Advisors\CvForeignAdvisor.py` line 923 holds
  `dx = min(dx, max(24, (xRes - 46) // (iCivicOptions + 6)))` and V1 proved it equals final\ byte for byte. Scenario
  fixed (joins the mod folder) for later runs.
- logs_r11.py r11i_fa: PythonErr 0 lines; Xml_MissingTypes stale (older than audio.log); xml.log 3,427 lines, 0 fail /
  error lines, none naming round 11; resmgr.log 1 line, none naming a Horizons / round-11 file; "RESULT: CLEAN". Main
  menu (INIT) 148 s after the watcher started; virtual 2,736 MB peak (Duel game).

### r11i_data (04:09, new Duel game, grandeur_data parts LOAD,DUMP,OPT,UM,TRAD,JB - no 10-minute SWEEP): PASS
- LOAD: no type missing at load (Xml_MissingTypes older than the run), PythonErr empty at start and end.
- TYPES PASS: "1469 listed round-11 Types ...: 0 missing". OPT PASS (Family / Urbanism / Doctrine, 11 civics each,
  every player on the defaults, 21 categories, no empty slot). TRAD PASS 30 of 30.
- UM PASS: **"68 round-11 units with FreePromotions created: every one holds all of its free promotions []"** - 68, not
  the 74 of the bench: the six air units have no FreePromotions list any more (decision 31), so 74 - 6 = 68 of 68.
- JB: FAIL line = TEST FAULT of my part selection: without SWEEP the test city's player knows none of the three
  projects' technologies, so canCreate is False before AND after (B2 ran it after the sweep's grants and PASSED). JB's
  files are unchanged since B2 (batch JB untouched; installed = staging byte for byte by V1). Not re-proved: UNVERIFIED
  on the installed game, proved on the stage.
- `compare_r11.py out\r11i_data`: **"RESULT: 0 FAILED"** (B 572, U 180, UM 154, V 65, X 202 ...; techgraph 1,462 techs =
  the weave output, 1,342 enabled, all reachable from the save's 136, last column 181) - this compares the units' free
  promotions with the regenerated list, i.e. the six air units hold exactly what staging gives them (none).
- logs_r11.py: PythonErr 0, xml.log 0 fail / error lines, resmgr.log 0 lines: "RESULT: CLEAN".

### r11i_giant (04:14, new C2C_Sol Giant game, Snail, the player's options - B1N1's recipe): PASS
- grandeur_mem: "start turn 0 map 164x164 ... techs 1462 buildings 7760 units-types 2415 civics 366"; settled after 60 s.
- Memory: **virtual 2,921 MB at "settled"** (bench with the stage 2,920), peak 2,921, largest free block 1,096 MB
  settled / 1,062 MB smallest - about 925 MB below the ~3,846 MB stop line (not within 250 MB). INIT 180 s, start 193 s.
- logs_r11.py: PythonErr 0, xml.log 0 fail / error, resmgr.log 1 line naming nothing of the pack: "RESULT: CLEAN".

### r11i_play (04:22, a COPY of the player's save, sha1 301A042B48D1... checked by Fresh): PASS
- Loads: turn 1500, 35 cities, 1,939 units, infos building 7,760 / tech 1,462 / unit 2,415 / civic 366; PythonErr empty;
  Xml_MissingTypes not written at this start.
- **5 turns ended under AI autoplay (turn 1500 -> 1505)**, PythonErr empty at the end (no save written - not asked).
  Wall times 41.1 (incl. load) 25.9 50.0 22.6 20.0 24.0 s - NOT a measurement (the PC is loaded by other programs).
- LANG on the save = decision 22 for all 18 rungs (same numbers as r11i_fa; the player holds Native Language).
- FRONT: first round-11 technologies at column 33 (16,830 = the column's other techs), 34, 40, 41 - as in B7.
- Memory: peak virtual **3,043 MB** at the load (bench with the stage 3,042), smallest largest-free block 967 MB.
- logs_r11.py: PythonErr 0, xml.log 0 fail / error, resmgr.log 14 lines naming nothing of the pack: "RESULT: CLEAN".
- Like the bench's own runs, the bench's save check counted "2 changed, 10 missing" BEFORE its restore step: the
  game rotates the player's autosaves in single\auto at a start; bench.py restored every one from its backup
  ("restored single\auto\AutoSave_...", 0 "!!! PLAYER SAVE" lines in all four runs) and the WBQuickSave scratch file is
  the engine's own. Checked afterwards: the autosaves are back, the player's save still has sha1 301A042B48D1...

## Final state (04:31)
- No Civ4BeyondSword process. `bench.py finish`: state dirty False, running [], foreign []. `dllswap.py status`: in use
  rebuilt14. `integrate.py check --deep`: exit 0, "files: 6383 {'same': 6383}", "generation installed: r11", round 11
  installed 58. HorizonsDev: Hidden, Directory.
- **Round 11 "Grandeur" is INSTALLED** with language ladder v2 (decision 22) and the two fixes of decisions 31 / 32 b.

## Open / UNVERIFIED
- JB chains not re-run on the installed game (test fault of my part selection, above); proved on the stage (B2).
- The Foreign Advisor at 1920 was opened and drawn without an exception in a background run, but no picture was taken
  (none owed): whether the "Favorite Civics" title now sits fully inside the panel is proved by arithmetic only (step 1b)
  - smoke-test list.
- The player's save will ask "Should the modifiers be recalculated?" on its first load with round 11 -> Yes (plan S1).
- Turn time with / without round 11 on a quiet PC: still owed (decision 32 d).
- Not run on the game: the removal (section 4) - proved only in the sandbox; ladder v2 removal on its own.
