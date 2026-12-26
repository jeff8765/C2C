# Round 10 "Strata" - what changed in the pack's tools (2026-11-16/17, agent r10-tools)

STATUS: DONE 2026-11-17 ~01:00 - tools ready, dry run on copies 27 of 27 PASS; NOTHING installed in the game by this agent (only read-only check runs there).

## 0. Facts read before the first edit
* Baseline (read-only, 2026-11-16 ~23:50): `python tools\integrate.py check --deep` on the real install -> exit 0,
  4,602 of 4,602 same; one stale file `XML\GameText\Modules\Horizons\Horizons_GE_CIV4GameText.xml` = the bench's
  Phase-B test copy of core1's draft (a real install would prune it, copy kept). At that moment Civ4 was running (the
  bench), the live DLL was `rebuilt8-e1` (sha1 00059adf) and `CIV4GameOptionInfos.xml` carried core1's test entry:
  the round-9 game state is therefore taken from `tools\fingerprint_after_install_r9.json`, not from the live files.
* `tools\validate_r9.py` on the eight round-10 batches: 578 ERRORS, 31 WARNINGS - 570 of them the three layer tags,
  the 16 `LANDUSE_*` names and `bForceOverwrite`; the rest in section 2.

## 1. What changed (backups of every edited tool: `tools\integrate.py.bak_r10t`, `test_stage.py.bak_r10t`, `assemble.py.bak_r10t`)

New files: `tools\strata_unit.py` (the engine unit, the plot-art file, the list of core files), `toolspply_core_patch_r10.py`
(core patch, run as `TOOL_PATCHES['GX']`), `toolsalidate_r10.py` + `toolsalidate_r10_layers.py` (section 2),
`tools\proofs_r10\sbx10.py` (a sandbox of the ROUND-9 game), `tools\proofs_r10\prove_install_r10.py` (the proofs).
Not edited: `engine\dllswap.py` (its own code is imported and pointed at the target), `artuild_art.py` (round 10
paints nothing yet - section 9), every staged batch and generator.

* **Batches** (`integrate.BATCHES`): `GX GW GS GL GO GE GU GK` = `R10_BATCHES`; `R9_BATCHES` now ends before `GX`. GX
  first: its schema script and `apply_core_patch_r10.py` run in BATCHES order; GW next to it (GX's Sea Mill edge names
  GW's Offshore Wind Farm). No technologies: the tech unit stays round 8's (`unit_round_for`, test_stage `need_r8`).
* **What ships together** (`R10_NEEDS`, gather refuses otherwise): GX needs GW and GE (the DLL's and the option's
  texts); GW GS GL GO GE GU GK each need GX; round 10 needs all of round 9 in final/. `--no-r10` (or `HZ_NO_R10=1`) on
  assemble / gather leaves round 10 out (a round-9 re-assembly while round 10 is staged). ASSUMED for the text batches:
  GE / GU / GK are taken as soon as they are staged (`staged()` = a Modules or XML folder); GU's core patch is found
  although GU has no Modules folder (`core_scripts` / `patch_scripts`: for round-10 batches a staged text folder is
  enough); a batch staged under `staging\G?` that is not in `R10_BATCHES` stops gather (the plot-art generator reads every
  `staging\G*`).
* **The engine unit** (`strata_unit.py`): the DLL is switched by `engine\dllswap.py`'s own `main()` (imported, its paths
  pointed at the target: the game, or a sandbox - there also its variants folder `<sandbox>\HorizonsDev\engine\dll` and
  its game check, no game reads a copy). The variant is a parameter: `install --dll <name>` / `HZ_R10_DLL`, default
  `rebuilt8` (the final build); only names starting `rebuilt8` are accepted. A variant that is only in
  `content10\engine\dll\<name>` is copied into `engine\dll\<name>` first (DLL + PDB, hashed). What was in use is written
  down once in `backups10_engine.json` (`before`, its sha1, `dll`); the removal of the last round-10 batch and
  `uninstall` switch back to `before` and delete the record. `integrate.py engine [status | use <name>]` refuses a
  non-rebuilt8 DLL while round 10 is installed. Install refuses when a rebuilt8 DLL is already in use without a record
  (a bench test switch: put rebuilt7g back first).
* **Core files** (`strata_unit.CORE_FILES`): schema (GX's staged script), `CIV4GameOptionInfos.xml` +
  `CIV4PlotLSystem.xml` + the Assets Python lines (`apply_core_patch_r10.py`), the three core text files (GU's staged
  script). Each: original kept as `.pre-horizons.bak` (uninstall restores it), apply only once (idempotent), revert
  byte for byte, refuses while the game runs.
  - option: GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS appended as the LAST entry, fenced by `horizons-strata` comments;
    check counts the 95 entries before it (the DLL's enum index 95) and refuses the option outside the fence (core1's
    test copy).
  - plot-art file: GENERATED at gather by `content10\engine\gfx\make_layer_lsystem.py --live=<original> --out=final\strata\...`
    against the ORIGINAL live file of the game being assembled for (`HZ_MOD_ROOT` or the game; when the live file is a
    generated one, its `.pre-horizons.bak`), with `final\strata\strata.json` (source sha256, result sha256, generator and
    Python-patch hashes, the models it names). apply installs it only onto exactly that original; revert puts the kept
    original back. Every pack model it names must be in final/ (gather) or in the game / stage (test_stage).
  - Python: `content10\engine\python\strata_py_patch.py` with the same `--root` (11 lines in 3 files). HzAtlas.py is
    AY's PACK file: gather writes final's copy with the line already edited (as BA did with HzTapestry.py), so the install
    copies it and the script finds it applied; the round-9 bytes go to the archive below.
* **Install order** (`integrate.py install --dll <name>`): every check first (core-patch checks incl. the plot-art
  source hash, round 9 installed, final/ holds every staged round-10 batch, the variant exists) -> the round-9 files it
  replaces archived (`backups9_state`, keyed on `fingerprint_after_install_r9.json`; the rule of r8_state) -> the
  record, the DLL -> the files -> MLF, map, the core patches in BATCHES order (... BA, GX schema, r10 core, GU texts) ->
  verify (every file byte for byte, plus `r10_problems`: the DLL in use = the record and a rebuilt8 variant, every
  round-10 core patch reports applied). A round-10 DLL without round-10 content plays as rebuilt7g (decision 11 Q7):
  every stop leaves a game that loads.
* **remove**: refuses any round-9 / -8 / -7 batch while a round-10 batch is installed; refuses part of round 10's
  content (`R10_CORE` = GX GW GS GL GO GE go together, with GU and GK); GU or GK alone may go. Order: core patches
  reverted, files out, then (when no round-10 batch is left - the command decides, also for an interrupted removal run
  again) the round-9 files back from the archive, then the DLL back; a last check that nothing of round 10 is left in
  the core files and no engine record (`r10_problems_after_removal`, exit 1 otherwise). `SAVE_NOTE_R10`.
* **check**: a round-10 block (final/ / installed / archive / engine in use and record / what install would switch to /
  final\strata) and `!!!` lines (exit 1) only for a round-10 install the tools made (the record exists); round-10 files
  in the game without a record are reported as a test copy, not counted (so a bench test does not break `check`).
* **test_stage.py**: a stage with any round-10 batch needs `--dll <rebuilt8 variant>` and round 9 in the game, holds
  every staged round-10 batch (the plot-art file is generated from all of them), generates the plot-art file into
  `tools	est_stage_manifest.files\strata` and points `apply_core_patch_r10.py` at it (`HZ_STRATA_DIR`), watches the core
  files, their backups, the DLL and the PDB (copied before, compared and put back by remove), switches the DLL first
  (after the manifest) and back first in remove.
* **assemble.py**: round 10 validated together by `validate_r10.py`; `--no-r10`; `--dll <name>` reaches the install plan.

## 2. The validator: `tools\validate_r10.py` (validate_r9 is TAUGHT round 10, not rewritten)

`python tools\validate_r10.py staging\GX staging\GW staging\GS staging\GL staging\GO staging\GE staging\GU staging\GK`
(assemble passes every staged round-10 batch). Two parts, one last line `ERRORS: n  WARNINGS: m`:
* **Part A** = `tools\validate_r9.py` (with everything rounds 7-9 taught `hz_validate.py`), imported read-only and run in
  the same process, judged against `hz_refs_r9_installed.json` (rebuilt 15:03 after the round-9 install, so the base is
  rounds 1-9), with four round-10 rules: R10-T1 the layer tag paths, `bForceOverwrite` on improvements and builds
  (loader, `CvXMLLoadUtilitySet.cpp` 1583-1584), `IrrigatedYieldChange` (`CvImprovementInfo.cpp` 699) and
  `bNoFreshWater` (715) - the last two used once live, the base rule wants two; R10-T2 the 16 `LANDUSE_*` names are the
  DLL's own; R10-F1 no "unknown kind" warning for files under `_work`; R10-F2 the DLL's texts of GE are referenced by the
  DLL. `validate_r9.py` itself is unchanged (it still reports the tags when run alone).
* **Part B** = `tools\validate_r10_layers.py`, the layer validator of r10-wr-xs moved from
  `content\r10\stage4\r10-wr-xs\validate_r10.py` (kept there as it was; only its two path lines and usage lines differ):
  C1 edge targets complementary, C2 same-home pairs against plan section 2, C3 the 16 marks, C4 features a new build
  removes, well-formedness, names, text keys.

Result on the eight staged batches (2026-11-17 00:3x): `validate_r9.py` alone 578 ERRORS / 31 WARNINGS ->
**`validate_r10.py`: part A 2 ERRORS / 0 WARNINGS, part B 0 / 7; total ERRORS 2, WARNINGS 7**. The two errors are
real (patch note for r10-wr-lwo's generator): **"Apiary" is already the English name of `BUILDING_APIARY`, "Artificial
Reef" of `BUILDING_ARTIFICIAL_REEF`** (hz_validate's unique-name rule). The 7 warnings are r10-wr-xs's C2 pairs
(well + pivot, mast + inn, carbon capture + survey, inn + the four lookouts).

Fixture proof (`scratchpad\r10tools\vfix\GL` = staging\GL with `<bSecondaryLayers>` and `LANDUSE_SOLARR`): part A
catches both (tag path ERROR, unknown identifier ERROR), part B C3 ERROR - the teaching does not blind it.

## 3. Findings while proving (patch notes; nothing of the batches was edited)
* **The plot-art file names two models no batch delivers** (the first clone assembly STOPPED at gather, by the new
  model check): `content\r10\engine\gfx\layer_models.tsv` rows 36-37 give ARCHEOLOGICAL_SITE and FOSSIL_DIG_SITE
  r10-art-e's E1 / E2 models (`Art/Terrain/Horizons/hz_impr_archaeological_site/...nif`, `..._fossil_dig_site/...nif`),
  which exist only in `art3d\out\r10\`. Both are LIVE Types with no content batch of their own: **batch GX's generator
  (r10-wr-xs) should stage them** the way `gen_gs.py stage_models()` stages the solar models (NIF + DDS into
  `staging\GX\Assets\art\Terrain\Horizons\<name>\`), or the two rows come out of `layer_models.tsv` until then. The clone
  emulated the first (copies of the two NIFs + DDS) for the dry run.
* **Round 9's own validation can no longer pass once round 9 is installed**: `validate_r9.py` judges against
  `hz_refs_r9_installed.json`, rebuilt after the round-9 install, so every round-9 Type / text / name "already exists"
  (2,096 errors in the clone); `selftest_r9.py` likewise: 109 of 111, the two failures (GOOD BG, F6 BA as staged) are
  "Type already exists". Not caused by round 10 (no validator file was edited). assemble.py now skips the round-9
  validation when round 10 is staged AND every staged round-9 file is byte-identical to the installed one (it was
  validated at its own install); a changed round-9 file is validated as before.
* Two real round-10 errors (section 2): "Apiary", "Artificial Reef" = names of live buildings. Until GL / GW rename them
  (or the coordinator accepts them), `assemble.py` must run with `--keep-going` for round 10.
* `engine\dllswap.py` `KNOWS_AUTOMATE_PERFORM` (line 83) does not list the rebuilt8 variants rc1 / rc2 / rebuilt8: each
  switch prints a harmless WARNING (rebuilt8 is built on rebuilt7g and knows AUTOMATE_PERFORM). Add `'rebuilt8'`,
  `'rebuilt8-rc1'`, `'rebuilt8-rc2'` there (the bench edits that line; not done by me).
* `rebuilt8-rc2` has no DLL yet (`content\r10\engine\dll\rebuilt8-rc2\` holds only the recipe); the dry run used rc1.

## 4. The dry run ON COPIES (2026-11-17 00:00-00:42; nothing of the game written, no game started)

* Sandbox of the ROUND-9 game: `python tools\proofs_r10\sbx10.py make <scratch>\sbx_a` = `proofs_r7\sbx.py make` + every
  round-10 core file, the DLL / PDB and dllswap's backups; then every file checked against
  `fingerprint_after_install_r9.json` (case-insensitive: the game writes `Art`, sbx `art`) and the bench's test changes
  undone: core1's option entry taken out, the test file `Horizons_GE_CIV4GameText.xml` deleted, the DLL / PDB =
  `engine\dll\rebuilt7g`'s -> "the round-9 state", 4,865 game files + the sandbox's variants home
  `HorizonsDev\engine\dll\rebuilt7g`. A pristine copy was kept for resets and the test stage.
* Clone: `python tools\proofs_r7\devclone.py <scratch>\clone` + `engine\c2c\Sources` (validate_r8's loader rule) +
  `art3d\out\hz_r8_wa_*` (re-skin manifests); in the clone's mod copy the bench's test option entry and test text file
  were put back to the round-9 state. In the clone ONLY: the two dig-site models staged into `staging\GX\Assets\art` (the
  patch note of section 3).
* Assembly in the clone: `HZ_MOD_ROOT=<sbx_a> HZ_DLLSWAP=<HZ>\engine\dllswap.py python tools\assemble.py --keep-going
  --no-weave --no-pack-models --dll rebuilt8-rc1` (`proofs_r10\logs_dryrun\assemble_clone.log`): one failed step, the
  round-10 validation (the two names of section 2); round-9 validation skipped (39 staged files = installed); gather:
  41 round-10 delivered art files (none with a round-9 path), the 3D kit 0 problems, final's HzAtlas.py edited (1
  line), **plot-art file generated from the original (sha256 e18e3b563e17): 1,072,434 bytes, 45 Types drawn, 0
  skipped, 53 models named, 23 pack models - all in final/**; art check 0 problems; install plan **4,673 files: 4,601
  same, 71 new, 1 replaced (HzAtlas.py)**; core-patch checks GX / r10 / GU ok (all pending).
* The proofs: `python tools\proofs_r10\prove_install_r10.py <clone>\HorizonsDev <work> A D B U G T --sandbox <sbx_a>
  --pristine <sbx_pristine> --dll rebuilt8-rc1` with `HZ_DLLSWAP=<HZ>\engine\dllswap.py` - **27 of 27 PASS**
  (`proofs_r10\RESULTS_dryrun.md`, logs `proofs_r10\logs_dryrun\`; group B again after the check change:
  `RESULTS_dryrun_B_rerun.md`, 5 of 5):

| proof | result |
|---|---|
| S0 | sandbox = round-9 state, 4,865 of 4,865 |
| A1 install round 10 (`--dll rebuilt8-rc1`) | exit 0; 72 files; 1 round-9 file archived first (HzAtlas.py); DLL now rebuilt8-rc1 (copied into the variants home from content\r10\engine\dll first) |
| A2 check --deep | exit 0; 4,673 of 4,673 same; round 10 installed 8; engine in use rebuilt8-rc1 = the record (before: rebuilt7g) |
| A2b the core files | schema 2 blocks; option once, LAST, index 95; plot-art file = the generated one; GU 3 text blocks; Python 11 lines |
| A2c Python 2.4.1 | the game's python24.dll (staging\QP\py_check\run_py24.ps1 + proofs_r10\py24_installed.py) compiles the installed CvGameUtils.py, CvRandomEventInterface.py, HzAtlas.py, HzTapestry.py, HzFirmament.py: all OK |
| A3 install again | 0 files; the nine core files byte-identical |
| A4 against round 9 | added 82 (71 + backups, archive, record), removed 0, changed 11: DLL, PDB, HzAtlas.py, CvGameUtils.py, CvRandomEventInterface.py, CIV4PlotLSystem.xml, CIV4GameOptionInfos.xml, the three GameText files, the schema (`proofs_r10\A4_changed_against_r9.txt`) |
| A5 remove round 10 | **= round-9 state, 4,865 of 4,865**; archive back; DLL rebuilt7g; record gone; save note |
| D1 / D1b / D1c / D2 | `remove BR`, `remove GL` alone, `engine use rebuilt7g` - each REFUSED; nothing changed |
| D3 / D4 | `remove GK` alone: only GK's 3 files go; then the rest = round-9 state |
| B1 | install killed right after the DLL switch -> check exit 1 ("installed only in part ... install again, or remove") -> `remove` = round-9 state, DLL back |
| B2 | install killed after 10 files -> install again completes and verifies |
| B3 / B4 | removal killed after 3 files / just before the DLL goes back -> remove again = round-9 state |
| U1 | uninstall: every original back, no pack file / backup / archive / record left, DLL = rebuilt7g |
| G1 / G2 | `install --dll rebuilt7g` refused (nothing changed); gather with GX but without GW refused |
| T1-T3 | test stage `install GX GW GS GL GO GE GU GK --dll rebuilt8-rc1` on a fresh sandbox: 79 files, core files as in A2b, DLL rc1; status; integrate install refused meanwhile; `remove` = round-9 state, **fingerprint.py diff (--art): added 0, removed 0, changed 0, unchanged 4,865** (no "?" line: the DLL and PDB get their old time stamps back), DLL rebuilt7g |
| T4 / T5 | stage killed after 10 files / right after the DLL switch -> `remove` = round-9 state |

* Round 9 unchanged: `python tools\integrate.py check --deep` on the REAL install with the edited tools (read-only,
  00:0x): **exit 0, 4,602 of 4,602 same** (the one stale file is the bench's test text file; the new round-10 block says
  "round-10 files in the game without a record: a test copy" and counts nothing).

## 5. The test stage for the bench (proved on a sandbox with exactly these commands, T1-T5)

Preconditions: game CLOSED, `bench.py status` idle, round 9 installed and round 10 NOT installed, the DLL in use
`rebuilt7g` (or any non-rebuilt8 variant: the stage puts back whatever was in use), and NONE of the hand-made test
copies of ENGINE_RC1.md phases B / C in the game - `python tools\integrate.py check` must show "stale files ... 0" and no
"round-10 files are in the game ... a test copy" note; `Horizons_GE_CIV4GameText.xml` in the game's text folder, core1's
option entry, core1's schema copy, a copied plot-art file or `strata_py_patch.py apply` make the stage REFUSE (nothing
changed). From `<mod>\HorizonsDev`, `<V>` = the DLL variant (`rebuilt8-rc2` once built, today only `rebuilt8-rc1` has a
DLL; from `engine\dll\<V>` or `content\r10\engine\dll\<V>`, copied into `engine\dll` by the tool):

    python tools\fingerprint.py take tools\fp_before_teststage_r10.json --art
    python tools\test_stage.py install GX GW GS GL GO GE GU GK --dll <V>
    python tools\test_stage.py status
        ... the game tests (new games: the option is ON by default) ...
    python tools\test_stage.py remove
    python tools\fingerprint.py take tools\fp_after_teststage_r10.json --art
    python tools\fingerprint.py diff tools\fp_before_teststage_r10.json tools\fp_after_teststage_r10.json
        -> must end "added 0, removed 0, changed 0" ("t" lines - same bytes, other time - are harmless)

**Interruption:** the manifest (`tools\test_stage_manifest.json`) is written before the first change, so a stop at any
point - also right after the DLL switch - is cleaned by ONE command: `python tools\test_stage.py remove` (proved: T4,
T5). It switches the DLL back first, reverts the core patches, puts every watched file (Assets\Python, the core files
of `strata_unit.CORE_FILES`, their backups, DLL and PDB) back from the copies taken at install, deletes what the stage
created, and verifies. A stage holds every staged round-10 batch (the plot-art file is generated from all of them; the
stage refuses a subset). Stage only one batch set at a time; `integrate.py install` refuses while a stage is in place.

## 6. The real install (on the coordinator's word; NOT run)

    python tools\fingerprint.py take tools\fingerprint_before_install_r10.json --art
    xcopy /E /I /Q final backups\final_r9_<hhmm>          (keep the installed round-9 final - assemble deletes final\)
    python tools\assemble.py --no-weave --no-pack-models --dll rebuilt8 [--keep-going while section 2's two names stand]
    python tools\integrate.py check --dll rebuilt8        -> 71 new, 1 replaced (HzAtlas.py), core patches GX / r10 / GU ok
    python tools\integrate.py install --dll rebuilt8
    python tools\integrate.py check --deep                -> exit 0; "round 10: ... installed 8"; engine in use rebuilt8
    python tools\fingerprint.py take tools\fingerprint_after_install_r10.json --art
    python tools\fingerprint.py diff tools\fingerprint_before_install_r10.json tools\fingerprint_after_install_r10.json
        -> added = final's new files + the .pre-horizons.bak of the 7 core files; changed 11 (as A4, the DLL by size/time)
    python tools\build_refs_r9.py                         (the validators' base follows the installed game)

`rebuilt8` = the final DLL; until it exists name the tested variant (`--dll rebuilt8-rc2`). **Removal of round 10** (=
the round-9 state byte for byte, proved A5 / D4 / B1-B4): `python tools\integrate.py remove GX GW GS GL GO GE GU GK` -
then re-assemble without round 10 or install the kept final: `HZ_FINAL_ROOT=backups\final_r9_<hhmm>` for check / install.

## 7. Checklist for the install
1. No Civilization IV process; `bench.py status` idle; no `tools\test_stage_manifest.json`; the DLL in use is NOT a
   rebuilt8 variant without a record (install refuses: `python engine\dllswap.py use rebuilt7g` first); no hand-made
   round-10 test copy in the game (check: 0 stale, no "test copy" note); C: well above 5 GB free.
2. The final DLL exists: `engine\dll\rebuilt8\` or `content\r10\engine\dll\rebuilt8\` (DLL + PDB), its game tests passed.
3. `python tools\validate_r10.py staging\GX ... staging\GK` ERRORS 0 (or the two names accepted by the coordinator);
   the dig-site models staged (section 3) - gather refuses otherwise; GE / GU / GK final.
4. Assembly exit 0 (or only the accepted validation step failed); `final\strata\strata.json` source hash = the live
   plot-art file's original (`e18e3b563e17...`); install plan 71 new / 1 replaced / 0 pruned.
5. After the install: check --deep exit 0, `backups\r9_state\state.json` lists HzAtlas.py, `backups\r10_engine.json`
   says before rebuilt7g; fingerprint diff as in section 6.
6. Saves made with round 10: not loadable after a removal (untested). New games: the option is ON.

## 8. What is still missing
* The final DLL `rebuilt8` (and rc2's DLL): the flow is proved with rc1; nothing in the tools depends on the name except
  "starts with rebuilt8".
* Texts: GE, GU, GK were staged and are taken as they are (r10-wr-text still working: GK's TEXT_AUDIT); when they
  change, re-assemble. GK's pages are generated from the other batches by `staging\GK\_work\gen_gk.py`, which assemble
  does NOT run (ASSUMED: the writer runs it after the last batch change).
* Models: r10-art-e's E3-E8 and groups B-D: delivered through the batches' `Assets\art` (gather / test_stage copy them,
  the 3D kit checks them, the plot-art check refuses a named pack model that is not staged). E1 / E2: section 3.
* Painted buttons (`PAINTED_BUTTONS = True` in the writers' generators): `art\build_art.py` has no round-10 slice yet;
  when a round-10 art define names `Art/Interface/Buttons/Horizons/...`, `art\build_art.py` needs `R10_BATCHES` and its
  painters (round 9's pattern) - until then the artcheck would report the missing pictures.
* The plot-art generator's homes CN / CW / CE are in (4b); its OVERRIDE / scales are unverified until the pictures.

## 9. Open risks
* **Option index**: the entry must be the 96th GameOptionInfo (enum 95). The patch counts 95 entries before it; a mod
  update that adds an option breaks this on purpose (refused) - the DLL's enum must then move too.
* The plot-art file is a whole-file replacement generated from the original: any later change to the live
  `CIV4PlotLSystem.xml` (a mod update) makes the install refuse until re-assembled - by design, but note it.
* `engine\dllswap.py use` by hand (the bench) bypasses the tools' round-10 guard: switching to rebuilt7g while round 10
  is installed leaves tagged content as PRIMARIES (play changes, no crash). `integrate.py check` then exits 1 ("the DLL
  in use is not a rebuilt8 variant"). A guard in dllswap.py itself would close it (patch note for its owner).
* HzAtlas.py's edit lives in final/ and in the archive: after a removal of round 10, `check --deep` against the
  round-10 final shows HzAtlas.py as CHANGE until final/ is re-assembled without round 10 (or the kept round-9 final
  is used) - expected.
* Not tested in the game: everything here is file-level; that rebuilt8 + this plot-art file + the option load is the
  bench's job.

## 10. Round 9's behaviour unchanged (00:45-00:57)
* The clone assembled again with `--no-r10` (same tools, same staging): final/ = the REAL `HZ\final` (the installed
  round-9 assembly of 11:00) **byte for byte, 4,614 of 4,614 files** (Assets, weave, patches); its install plan against
  the round-9 sandbox: 4,602 same (`proofs_r10\logs_dryrun\assemble_clone_no_r10.log`).
* `python tools\integrate.py check --deep` on the real install with the final tools (00:57, read-only): **exit 0, 4,602
  of 4,602 same** (the bench had meanwhile taken its test text file out: no stale file, no round-10 block).
* `tools\selftest_r9.py`: 109 of 111 - the two misses are the "already installed" effect of section 3, not an edit.
* Scratch: clone and working sandbox deleted; the pristine round-9 sandbox is kept at
  `scratchpad\r10tools\sbx_pristine` (517 MB) for the next proofs.

## 11. Decision 40: the art-define overrides and the KFM rule (2026-11-17, after the F8 drawing crash)

Cause (bench, F8): a plot-art ArtRef WITHOUT a KFM on an improvement whose ART DEFINE has one kills the exe. Fix: the
five live improvements that draw new static models (MODERN_WINDMILL, SEA_MILL, GROUNDWATER_WELL, ARCHEOLOGICAL_SITE,
FOSSIL_DIG_SITE) get their art defines changed with them: NIF = the new model, KFM empty, fScale from the list; Button,
fInterfaceScale, bExtraAnimations as the core file has them.

**Mechanism: a Horizons MODULE art-define file, not a core patch** - the DLL source shows that a module entry of the same
Type REPLACES the core art define as a whole:
* `CvXMLLoadUtilitySet.cpp` 1632-1643: a Type that is already loaded -> `copyNonDefaults(old)` (unless bForceOverwrite),
  then the new object takes the old one's place;
* `CvInfos.cpp` 19940-19943 `CvArtInfoImprovement::copyNonDefaults` (and 19441-19444 `CvArtInfoAsset`) is EMPTY ("for Art
  files we stick to FULL XML definitions"): nothing of the core entry survives, so an empty `<KFM/>` stays empty (for an
  ordinary info class the empty KFM would be filled back from the core - not here);
* module files `modules\*_CIV4ArtDefines_Improvement.xml` load after the core file (1802-1817); no other module defines
  these five Types (checked: no module redefines any of the 108 core improvement art defines today), each is used by its
  own improvement only.
The file `Modules\Horizons\Horizons_GX_ArtOverrides_CIV4ArtDefines_Improvement.xml` (GX's code in its name: it is
installed, checked, fingerprinted and removed with batch GX like any batch file; uninstall deletes the folder) is
GENERATED by `tools\strata_unit.override_xml` from the list and the core entries (tag by tag in the core / schema order;
schema-valid against `Caveman2Cosmos.xsd`, checked with lxml): by gather into final/ (`integrate.gather_r10` ->
`r10_overrides`) and by `test_stage.py install` as a written file of the stage (removed by `remove`). The core
`Assets\XML\Art\CIV4ArtDefines_Improvement.xml` is never touched.
* The list: `content\r10\engine\gfx\artdefine_overrides.tsv` (the generator's; columns art define Type, improvements, NIF,
  KFM "-", fScale). Until it exists: `tools\artdefine_overrides_r10.fallback.tsv` (hand-written, the five types, models
  `Art/Terrain/Horizons/hz_impr_<wind_turbine | offshore_turbine | groundwater_well | archaeological_site |
  fossil_dig_site>/<same>.nif`, fScale 1.0); gather / test_stage / validate_r10 say "HAND-WRITTEN FALLBACK" while it is used
  and switch to the generated list by themselves when it appears. A row with a KFM is refused (static models only);
  every override model must be in final/ (gather) or in the game / stage (test_stage).
* **KFM rule** (`strata_unit.kfm_rule`): every ArtRef of the generated plot-art file's round-10 productions carries a
  `KFM:` line exactly when the improvement's effective art define (core + modules + staged round-10 files + the
  overrides) has a KFM. A mismatch stops gather, refuses the test stage, and is ERROR `R10-K1` in `validate_r10.py`
  (new part C: generates the plot-art file into a temporary folder against the original live file).
* `check`: the round-10 block names the override file and its entries; `check --deep` and the fingerprint see it as a
  module file.

Proofs (2026-11-17 10:2x-10:47, on copies; the bench's stage was in the game, so nothing under tools / staging was
written until `R10\engine\rc3run\F9A_DONE.txt` existed - the work was done in `scratchpad\r10tools\prep` and a second
clone whose mod copy was put back to the round-9 state):
* `validate_r10.py` on the eight staged batches: part A 0 / 0, part B 0 / 7 (the known C2 pairs), **part C 1 ERROR:
  `IMPROVEMENT_WINDMILL`'s atomic-era ArtRef (the turbine model, no KFM) against the live windmill art define (with a
  KFM)** - `layer_models.tsv` line 50 still holds the era split that decision 40 drops (patch note for r10-eng-probe's
  table). Without the overrides part C finds exactly the six crash types of F8; with them only that row.
* In the clone only, that row was dropped (as decision 40 rules) -> dry assembly exit 0: plot-art file 1,070,367 bytes,
  45 Types, 52 models (26 pack models, all in final/), overrides 5 written, **KFM rule: 65 ArtRefs, 0 mismatches**;
  install plan 4,680 files (78 new, 1 replaced).
* `prove_install_r10.py ... A D U T --dll rebuilt8-rc1`: **21 of 21 PASS** - install (79 files), check --deep 4,680 same,
  the core files + **the override file with 5 entries, none with a KFM**, install again 0 files, remove = round-9 state
  4,865 of 4,865, refusals, GK alone, uninstall, the test stage (86 files, overrides in, remove = round-9 state,
  fingerprint diff 0 / 0 / 0), stage killed at copy / at the DLL switch -> remove = round-9 state
  (`proofs_r10\RESULTS_overrides.md`).
* Remove note: unchanged commands - `python tools\integrate.py remove GX GW GS GL GO GE GU GK` takes the override file
  out with GX (the live art defines are back, being the core file's); `test_stage.py remove` the same for a stage.
* Owed by the game (bench, F9b): the art info's KFM reads empty for the five (`gc`/ArtFileMgr) and no exit at the F8
  address.
* 11:15, after `F9A_DONE.txt` (no stage in the game, no game running): the changed tools copied in (backups
  `*.bak_r10t40` of strata_unit.py, integrate.py, test_stage.py, validate_r10.py, proofs_r10\prove_install_r10.py).
  The GENERATED list `content\r10\engine\gfx\artdefine_overrides.tsv` exists now and is used (same five types, fScale
  1; the fallback stays only for a missing list); with it and the current `layer_models.tsv` (the windmill era split
  gone): **`validate_r10.py` on the eight batches ERRORS 0, WARNINGS 7; part C 65 ArtRefs, 0 mismatches**; the override
  file built from the generated list is schema-valid; `integrate.py check` on the real game exit 0, 4,602 same.

## 12. Batch XB: the "great person born" texts of every round (2026-11-17 11:2x) - INSTALLED 11:3x
* Cause: `Assets\Python\Sparth\GreatPersonBornDisplay.py` 92 shows `TXT_KEY_<name>_PEDIA`; the pack's 750 unique names
  (`<UniqueName>` in zDepend_Horizons_AG / KY / OG / PJ / QG / SG / TY_CIV4UnitInfos.xml) had none.
* `tools\gen_xb.py` (new batch XB in `integrate.BATCHES`, after XY - a pack-wide text batch, outside the round slices):
  keys from the installed + staged module's `<UniqueName>` tags, the English name from the pack's own name texts, the facts
  from the 44 `gp_names_<B>.tsv` tables (four column layouts) -> `staging\XB\XML\GameText\Modules\Horizons\
  Horizons_XB_CIV4GameText.xml`: 750 entries `[BOLD][H1]<name>[\H1][\BOLD][NEWLINE]<years>. <who>.` (English only, like
  the name texts; the pack's escaping: & -> and, non-ASCII as &#N;, % refused). **Names without a table row: 0; names
  with a character above 255 (cannot be shown): 0; differing duplicate rows: 0.** `--check` / `--verify <mod root>`.
* Rule (all rounds): every `<UniqueName>` needs its name text and its `_PEDIA` text - `integrate.py check` (installed
  game, exit 1 otherwise), gather (final/, stops), `validate_r10.py` R10-N1 (the given batches). assemble runs
  `gen_xb.py` after the catalogue pages.
* Proof without a game: well-formed, VALID against `Assets\XML\Schema\Civ4GameText.xsd` (lxml), 750 entries = 750 unique
  names, all distinct, no other text file defines a `TXT_KEY_GREAT_PERSON_HZ_*_PEDIA`;
  `TXT_KEY_GREAT_PERSON_HZ_BAO_ZHENG_PEDIA` -> "Bao Zheng / 999-1062. Song-dynasty official famed as the incorruptible
  Judge Bao."; `..._JANE_GOODALL_PEDIA` -> "Jane Goodall / English primatologist, 1934-2025; chimpanzees of Gombe from
  1960, tool use."
* Install (no game, no stage, bench idle, F9A_DONE present): `backups\final_r9_pre_xb` = final before; the staged file
  copied into final (what gather does for XB); `integrate.py check` 1 new / 0 replaced / 0 pruned; `integrate.py install`
  exit 0, 1 file, verified 4,603; `check --deep` **exit 0, 4,603 of 4,603 same, 750 names each with both texts**.
* Remove: `python tools\integrate.py remove XB` (the file only; check then reports the missing texts again). Take
  `backups\final_r9_pre_xb` as `HZ_FINAL_ROOT` to compare with the old final.

## 13. THE REAL INSTALL (2026-11-17 15:14:24-15:15:15, the user's go ~14:55; decisions 44-46)
* Before: no Civ4BeyondSword.exe, no test stage, bench idle (`dirty False`, nothing running); the game = round 9 + XB
  (`check --deep` 4,603 same; the ten round-10 core files byte-identical to `fingerprint_after_install_r9.json`); DLL
  rebuilt7g. Checked again right before the install.
* The final DLL registered: `engine\dll\rebuilt8\` = `rebuilt8-rc3` byte for byte (DLL 10,391,552 bytes sha1
  b1a184b308ac5106fc21de363a68e5aced99de04, PDB sha1 5a9a4dab072b, README.txt); `'rebuilt8'` added to dllswap's
  `KNOWS_AUTOMATE_PERFORM` (backup `engine\dllswap.py.bak_r10t`); rc3 and the other rebuilt8-* stay.
* `backups\final_pre_r10` = final before (round 9 + XB); `tools\fingerprint_before_install_r10.json` (--art).
* `python tools\assemble.py --no-weave --no-pack-models --dll rebuilt8` (no --keep-going): **"assembly complete", exit
  0**. Round-9 validation skipped (39 files = installed); `validate_r10.py` ERRORS 0 / WARNINGS 7 (part C 45 ArtRefs 0,
  R10-N1 0); gen_xb 750 entries; plot-art file **1,060,044 bytes, sha1 476f9f077f42** (as expected), 45 Types, 42
  models; overrides 5 from the generated list; KFM rule 45 ArtRefs 0 mismatches; plan 4,686 files: 83 new, 1 replaced
  (HzAtlas.py). GK's pages are taken AS STAGED (assemble does not run `staging\GK\_work\gen_gk.py`).
* `python tools\integrate.py install --dll rebuilt8`: exit 0 - 1 round-9 file archived (`backups\r9_state`: HzAtlas.py),
  engine record `backups\r10_engine.json` (before rebuilt7g), DLL rebuilt8, 84 files (83 new + HzAtlas.py), 0 pruned, core
  patches GX schema / r10 core / GU texts applied, "verified: all 4686 files".
* `python tools\integrate.py check --deep` 15:15:47: **exit 0, 4,686 of 4,686 same**; round 10 installed 8; engine in use
  rebuilt8 = the record; 750 great-person names with both texts.
* Fingerprint (--art) before -> after: added 91, removed 0, changed 11 (DLL, PDB, HzAtlas.py, CvGameUtils.py,
  CvRandomEventInterface.py, CIV4PlotLSystem.xml, CIV4GameOptionInfos.xml, the three GameText files, the schema).
* Mod files changed in place, original kept beside each as `.pre-horizons.bak`: the schema, CIV4GameOptionInfos.xml,
  CIV4PlotLSystem.xml, Global / Improvements / Build_CIV4GameText.xml, CvGameUtils.py (new backups);
  CvRandomEventInterface.py (its existing backup = the pre-pack original). DLL + PDB: dllswap's
  `.pre-horizons-perf.bak` (the shipped original) and the record.
* Game option: `GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS` = entry 96, index 95, `<bDefault>1</bDefault>` - ON by default in a
  new game.

**Remove** (= the pre-round-10 state, proved on copies): `python tools\integrate.py remove GX GW GS GL GO GE GU GK` -
core patches reverted, files out, HzAtlas.py back from `backups\r9_state`, then the DLL back to rebuilt7g. A game that
used stacked improvements only loads with rebuilt8 (decision 26): keep rebuilt8 for such saves.

## 14. The Sol size ladder rescaled (2026-11-17 evening, the user's word; installed)
* `mapfix\v3\C2C_Sol.py` `getGridSize`: Duel 22, Tiny 25, Small 28, Standard 31, Large 35, Huge 38, Giant 41, Gigantic 44
  cells (Gigantic 176 x 176 plots; the old 216 x 216 kills the exe at `+0x7a370`); unknown size = 44; comment and
  `getDescription` updated (backup of the source before: `mapfix\v3\C2C_Sol.py.bak_gigantic`). Table and history:
  `mapfix\v2\CHANGES.md` "Size and layout"; emulator proof (8 sizes x 3 options, both hosts byte-identical, every body,
  0 failed checks, starts = default civs): `mapfix\v3\proofs\ladder_2026-11-17\`; Python 2.4 screen clean.
* Guide text: batch PD's Sol 12 page (`staging\PD\_work\pd_build.py`, check `pd_check.py`; backups `*.bak_sol176`) - "a
  Standard Earth has about 0.6 of the plots of an ordinary map ... about 2.5 times an ordinary one's plots" (was "about as
  big ... nearly four times"); its two map checks follow the new ladder (6 older pd_check failures about worker builds and
  building counts are unrelated and unchanged).
* Through the pack: final\PrivateMaps\C2C_Sol.py and final's Horizons_PD_CIV4GameText.xml refreshed; `integrate.py install
  --dll rebuilt8` (no game, no stage): 1 pack file + the map script (its existing `.pre-horizons.bak` = the original v1 kept);
  `check --deep` exit 0, 4,686 of 4,686 same, map script same. `HorizonsDev` keeps its Hidden attribute; no tool trips on it.
* Not changed, keyed to world-size NAMES not dimensions: AY's Earth natural-wonder quotas (`HzAtlas.py` EARTH_QUOTA,
  Duel 8 ... Large 24, Huge+ all 28) now land on about 0.6 of the Earth plots they had - denser; BA's survey and the
  space-resource placement work per plot (`numPlots`, grid width) and scale with the map.

## 15. Sol sea levels one tier lower (2026-11-17, the user's word; installed 20:34)
* `mapfix\v3\C2C_Sol.py`: `LAND_PERCENT` 33 -> 40, `MAX_LAND_PERCENT` 50 -> 60 (very low reaches 54%), comments and one
  `getDescription` sentence (backup before: `C2C_Sol.py.bak_sealevel`). Land on Earth: very low 54 / low 47 / medium 40
  / high 33% of the disc. Emulator 96 jobs (8 sizes x 3 Earth options x 4 sea levels), both hosts byte-identical, 0
  problems (bodies, checks, starts for the default civs): `mapfix\v3\proofs\sea_2026-11-17\TABLE.md`. CHANGES.md
  "Land share" updated with the history.
* Looked at, nothing broke: the ocean rim stays outside the land-capable zone (Earth closed by ocean at 54%); the start
  distance modifier and the start-zone guarantee scale with `g_iEarthLand`; lakes / rivers / climate fix work per plot;
  round 6's three coastal-only wonders (Maelstrom, Twelve Apostles, Great Blue Hole) need a coastal plot and 46% of the
  disc stays water (not run in the emulator: its natural-wonder pass is a stub). The PD guide page quotes no land share.
* Installed after the bench's "S8 Sol ladder" block (heading present, no Civ4 for 2 minutes, bench idle): `integrate.py
  install --dll rebuilt8` (map script only), `check --deep` exit 0, 4,686 same, map script same.

## 16. Sol: no capital on polar ground (2026-11-17; installed 21:16)
* `mapfix\v3\C2C_Sol.py` `findStartingPlot`: both passes first take only GOOD plots (`goodStartPlot`: not TERRAIN_ICE /
  TERRAIN_PERMAFROST, at least 5 non-polar, non-peak land plots among the 8 neighbours); every open plot only when none
  is good. Tundra / taiga allowed. Backup before: `C2C_Sol.py.bak_polar`. (The strict emulator caught a `CyPlot.isNone`
  call: not bound in this DLL - replaced by a bounds test.)
* Cause in the emulator (diagnostic copy `instrument.py`): every polar capital came from the FOUND-VALUE pass, never
  the fallback, while a non-polar plot with a positive, almost equal value was open - not the distance rule. The
  emulator's found value is a stand-in for the DLL's (`civstub.found_value`), so this proves the rule and the "always a
  plot" property, not the DLL's numbers.
* 96 runs, both hosts byte-identical: polar capitals 116 in 63 runs before, 0 after; 0 failed checks; smallest
  distance between capitals drops by up to 2 plots on Standard / Large (`mapfix\v3\proofs\polar_2026-11-17\`).
* Installed (no Civ4 running): `integrate.py install --dll rebuilt8` (map script), `check --deep` exit 0, 4,686 same.

## 17. The plot-art file changed alone: `tools\plot_layout.py` (2026-12-23, art overhaul; installed 21:58)
* New step 5 of `make_layer_lsystem.py`: the ten improvements of `content\r10\engine\gfx\ground_fields.tsv` (fields, farm, township,
  woodland: a picture of the whole tile) are drawn from two pieces, so that roads and rivers run across the picture. Why and how:
  `art3d\SCULPT_GUIDE.md`, "two pieces"; the pieces are made by `art3d\fields.py` (at every `art3d\install_v2.py install`).
* With `--no-fields` the generator writes the former file byte for byte (sha1 476f9f077f42); with the table lines are only added
  (1,079,684 bytes, 45 Types, 58 models, KFM rule 55 ArtRefs 0 mismatches).
* `apply_core_patch_r10.py` does not replace one generated file by another. For a change of the tables or the generator alone:
  `python tools\plot_layout.py check | update` (from the original, checks first, writes `final\strata` and the game's file).
* Way back: empty the table's rows, `plot_layout.py update`. Copy of the record before: `C:\Users\jeffr\HorizonsStore\art_v1\strata_before_fields`.
