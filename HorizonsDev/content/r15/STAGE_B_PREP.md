# Round 15 "The Long Voyages" - Stage B preparation (r14-tools, 2026-12-06)

`HZ` = HorizonsDev, `R15` = `HZ\content\r15`, `SB` = `R15\tools\_stageb`, `SBX` = `SB\sbx\game` (the sandbox game),
`SH` = `SBX\HorizonsDev` (the sandbox tools tree). Nothing was written under `HZ\tools`, `HZ\staging`, `HZ\final`,
`HZ\art\prod` or `<mod>\Assets`; the game was not started; no save was touched. The only command run on live tools
was the read-only `integrate.py check`.

## For the coordinator first

- Content as frozen (decision 17) is clean: validator ERRORS 0 / WARNINGS 1 (the plate .dds, packed at assembly),
  xref 0 findings, 3 harmless name clashes (as before).
- Weave r15 (dry run): 0 violations, verify 55 checks / 0 failed, independent check 0 findings. 8 older
  technologies gain a prerequisite. Everything else of rounds 7-14 is byte-identical.
- 7 patch scripts for the shared tools plus 3 new tools are written. All 7 check clean against the LIVE unpatched
  tools (73 edits, each found exactly once; nothing written). They are applied and proven only in the sandbox.
- `integrate.py check` of the unpatched live tools: exit 0 (12:45 and again 13:20, 66 s), files 7650 all 'same',
  "generation installed: r14; final/ carries: r14", engine in use rebuilt18 (the record says rebuilt18).
- Sandbox rehearsal of the whole runbook: ALL PASS (section 4). It found two real bugs and one gap in the shared
  tools, all now fixed in the patch scripts:
  - `validate_r14` judges round 14's own civics as live once round 14 is installed. assemble now skips an older
    round's validator when every staged file of it is byte-identical to the installed one (as for rounds 9-13).
  - `import hz_r15` picked up `content\r15\tools\hz_r15.py` (the author tools) instead of `tools\hz_r15.py`. The
    shared tools now load it by path, as module `hz_r15_tools`.
  - `remove` left LO's screen plate behind. `Art/Interface/Screens/Horizons` is now one of the pack's own art
    folders (`PRUNE_DIRS`).
- One known departure from `blocks_LV.md`: the REI block goes after the deeptime block (STAY_AFTER + 'deeptime'),
  not at the very end of the file. It is functionally the same; the tapestry and atlas blocks stay last, as they
  are now.

## 1. Whole-round check (content as frozen, decision 17)

Re-run at 10:45 after the LO / LW / art changes of decisions 16-17:
- `R15\tools\validate_r15.py` over the eight batches gives ERRORS 0, WARNINGS 1 (`SB\validate_UNIT_frozen.log`,
  about 11 s).
  - The warning: `Art/Interface/Screens/Horizons/hz_lo_sky_chart.dds` does not exist yet; the assembly packs it.
  - Two validator rules were added for round 15:
    - R15-PYTEXT: a text key that only the staged Python reads is not "unreferenced". This drops 12 lines.
    - LO's InterfaceArtInfo is exempt from R15-KIND (decision 12).
- `SB\xref_r15.py` gives 0 findings (`SB\xref_r15_frozen.txt`). What it checked:
  - 313 Types, 553 text keys, 1075 reference leaves.
  - Every name read by HzVoyages.py (24), HzVoyagesData.py (116) and HzVoyagesScreen.py (77) exists with that
    exact Type or key.
  - 330 gate buildings of the events exist.
  - 23 story rules have their triggers.
  - Art defines against the art tables: 54 EventArt, 49 own-define paths, 5 movie defines.
  - `INTERFACE_CHANGES_R15.md` is honoured: the tab reads HzVoyages only through the ledger.
- Names: `names_r15.py --batch <B>` (`SB\names_<B>_frozen.log`) finds 3 clashes, all labels and not Types:
  - LV "landfall"
  - LV "worldship"
  - LO "Sun"
- LO's extra art-define file `Horizons_LO_CIV4ArtDefines_Interface.xml` is carried by `integrate._batch_file`
  (pattern `Horizons_<B>_*.xml`; precedent: JK's `Horizons_JK_CIV4ArtDefines_Interface.xml`, installed). The
  sandbox install below puts it in the game.

## 2. Weave generation r15 (dry run, `R15\weave_out\wv\weave`)

Made by `SB\make_weave_r15.py` from `content\r14\weave` (the installed generation r14).
- The freeze is `r14_frozen\`:
  - plan sha 0d8bd6bb..., equal to plan_sha256 of the live patch
  - columns sha 7bfc1bea...
  - the live TX module equals `content\r14\weave\out`
- Settings: rows from the planner with slot + 7 = the live column; FROZEN_ROUNDS 7, 8, 11, 12, 14; cut-off column
  170; no new column; arrow limit 3.

| Step | Result | Time |
|---|---|---|
| build | 661 techs, 0 problems, 6 amendments of 5 installed techs, 3 implied ANDs pruned, 0 inserted columns | 4.5 s |
| layout | done | 0.3 s |
| check | 0 violations | 0.5 s |
| emit | 661 techs, 0 placeholders | 2.2 s |
| verify | 55 checks, 0 failed | 17 s |

- `SB\compare_weave_r15.py` (`compare_weave_r15.txt`) gives 0 findings:
  - 9 of 9 rows equal `plan\techs_r15.tsv`.
  - The 652 older rows are identical except the AND field of 5 rows.
  - The TX module is byte-identical to round 14's except those 5 AndPreReqs and the header.
  - The core patch has 692 entries; they are equal except the AND lists of 3 core techs.
- `SB\weave_check_r15.py` (independent check) gives 0 findings: reachability 1485 / 1485, method proof YES.
- Older technologies that gain a prerequisite:

  | Older technology | Gains |
  |---|---|
  | TECH_ARTIFICIAL_STARS | DEEP_SPACE_PARALLAX |
  | TECH_HZ_EMBRYO_COLONIZATION | MISSION_AUTONOMY |
  | TECH_HZ_GENERATION_SHIPS | INTERSTELLAR_DUST_SHIELDING |
  | TECH_HZ_INTERSTELLAR_DECELERATION | LOCAL_INTERSTELLAR_MEDIUM |
  | TECH_HZ_INTERSTELLAR_LASER_LINKS | DELAY_TOLERANT_NETWORKING |
  | TECH_HZ_STELLAR_HUSBANDRY | RED_DWARF_HABITABILITY, WAIT_CALCULATION |
  | TECH_JOVIAN_TERRAFORMING | EXOCARTOGRAPHY |
  | TECH_PLANET_SCANNING | ATMOSPHERIC_BIOSIGNATURES |

- LT has not changed since the dry run, and the plan is the same, so these results stand for the frozen content.
- The sandbox rehearsal of `make_weave_r15.py --real` + build / layout / check wrote `TECH_PLAN_R15.tsv` and
  `grid_after.tsv` byte-identical to the dry run.

## 3. Patch scripts for the shared tools (NOT applied live)

All scripts are in `SB\patches`; the frame is `patchkit.py`.
- Modes: `check` writes nothing; `apply` first makes `<file>.bak_r15` (and refuses if it exists); `revert` puts
  the backup back.
- Every edit must be found exactly once; a marker refuses a second apply.
- On the live HZ, `apply` and `revert` also need `--stage-b`.
- `patch_all_r15.py check|apply|revert` runs all seven and compiles the patched files.

| Script | File | Edits | What |
|---|---|---|---|
| `patch_core_units_r15.py` | tools/core_units.py | 7 | R15_WEAVE_OUT, R14_UNIT (tools/tech_units/r14), weave_out(15) / HZ_WEAVE_OUT_R15, unit_round 'r14' (archive sha) / 'r15' (more techs than the archive), check --r15, archive problems r14 |
| `patch_integrate_r15.py` | tools/integrate.py | 25 + 3 new files | registry after round 14's (hz_r15 loaded by path as `hz_r15_tools`: 8 codes, LI never staged), SAVE_NOTE_R15; PRUNE_DIRS + Art/Interface/Screens/Horizons (the plate goes with remove); PACK_FILES / PATCH_PAYLOAD / TOOL_PATCHES (LV: apply_core_patch_lv.py, round name "voyages") / NEW_LAYOUT; staged / no_r15 / r15_wanted / r15_installed; unit_round_for 15; gather: whole unit + whole round 14 + mirror current; check generations; install refusals (part of the unit, round 14 missing, r14 archive damaged); remove: round 15 first and as ONE unit, swap target 'r14' (archived unit back), texts, after-check |
| `patch_assemble_r15.py` | tools/assemble.py | 7 | --no-r15; mirror check; LV's core patch check (read only); round 15's weave emit + verify instead of round 14's; round 14's validator skipped when every staged round-14 file equals the installed one (`as_installed`, as rounds 9-13); validate_r15 over the 8 together; --no-r15 to gather and pack |
| `patch_test_stage_r15.py` | tools/test_stage.py | 13 | hz_r15 by path; --r15-unit; refusals (unit, LI, mirror, round 14 installed, r14 archive); swap r14 -> r15 and back (compared with tools/tech_units/r14); init.xml watched; PIC_DIRS + interface/screens (the plate) |
| `patch_validate_r11_r15.py` | tools/validate_r11.py | 2 | global techs also from content/r15/weave/out; new_grid reads r15's grid_after.tsv |
| `patch_build_refs_r15.py` | tools/build_refs_r11.py | 1 | hz_r15 (by path).patch_cost_view (round 15's techs priced once live) |
| `patch_build_art_r15.py` | art/build_art.py | 18 | R15_BATCHES / r15_wanted / --no-r15; tables in _work; TECH_PLAN_R15 techs; status / render / promote --r15; NEW kind plate (master at `art\out\r15_lo\<id>.png` or `...\plate\`, promote -> `prod\plate\`, pack -> opaque DXT1 `Art/Interface/Screens/Horizons/<id>.dds`, 512 x 512; also in pack_subset for test stages); promote --r15 checks event 256 x 256 and plate 512 x 512 |

New tools, in `SB\new_tools`; `patch_integrate_r15.py` copies them into `HZ\tools`:
- `hz_r15.py`: the registry, pack files, LV's tool patch and payload, mirror check, cost view.
- `apply_core_patch_lv.py`: made by `SB\make_patch_lv.py` from `apply_core_patch_dt.py`; TAG `voyages`. It reads
  the two fenced blocks of `staging\LV\_work\blocks_LV.md`: REI (36 lines) and init.xml (3 lines, after the
  deeptime block, before HorizonsBench).
- `archive_r14_unit_r15.py`: made by `SB\make_archiver_r15.py` from `archive_r12_unit_r14.py`. It writes
  `tools\tech_units\r14`. Its fingerprint of record is `tools\fingerprint_before_install_r15.json`, taken in step
  S0 below.

Proof against the live tools: `patch_all_r15.py check` (`SB\patch_check_live.txt`, 12:45) shows 73 edits, each
found exactly once, 0 failures, nothing written. In the sandbox (`SB\patch_apply_sbx.txt`) revert -> apply, 0 of 7
failed, 10 files compile. The whole rehearsal of section 4 ran on these patched copies.

## 4. Sandbox rehearsal (SBX = copy of the game, rounds 1-14; SH = patched tools)

STATUS (13:17): ALL PASS. The runbook of section 5, steps S0-S8, ran in the sandbox on the frozen content and the
patched tool copies. The env was `HZ_MOD_ROOT=SBX`, run from `SH`; the logs are in `SB`.

How the sandbox is made (all scripts in `SB`):
1. `make_sbx_r15.py hz` copies the tools trees.
2. `make_sbx_r15.py game` copies the game with `tools\proofs_r12\sbx12.py make` (rounds 1-14, unit r14).
3. `sbx_merge.py` moves `sbx\HZ` to `SBX\HorizonsDev`, so every relative path matches the live layout.
4. `sbx_fill_core.py` copies 535 core files that sbx12 leaves out, missing files only.
5. `patches\patch_all_r15.py apply --root SH` patches the tool copies.

What the copy needed, learned from failures (all added to `make_sbx_r15.py`): `survey`, `content\r8|r9|r11`
`tools_wip`, `content\r8|r9\research\coordinator`, `engine\c2c\Sources`, `art3d` (vendor, ref, terrain and the
38 MB of `out\hz_r8_wa_*` re-skin donors), and `content\r10\engine` without its DLL builds.

| Step | Sandbox result | Time |
|---|---|---|
| S0 fingerprint | 7969 files | 4 s |
| S2 mirror sync | new mirror; check: 0 differ | 3 s |
| S3 weave --real + build / layout / check | `TECH_PLAN_R15.tsv` and `grid_after.tsv` byte-identical to the dry run; 0 violations | 6 s |
| S4 archive r14 unit | 10 files in `tools\tech_units\r14`; --check ok | 3 s |
| S5 promote --r15 + status | 57 copied; LO plate 1, LT 9, LH 10, LW 6 icons + 5 splashes, LK 8, LS 12 events, LP 6 events, all rendered | 16 s |
| S6 assemble | "assembly complete" (`SB\sbx_asm_ok.log`) | 956 s (16 min) |
| S7 check | exit 0; files 7730 (same 7647, CHANGE 3, new 80); "final/ carries: r15" | 28 s |
| S7 weave proofs on the sandbox weave | compare 0 findings, independent check 0 findings (reachability 1485 / 1485) | 20 s |
| S8 install / remove / install proof (`SB\prove_r15.py --dll rebuilt18`) | 26 checks ALL PASS (`SB\prove\prove_r15.out.txt`) | 13 min |

What S6 printed:
- round 15's weave emit, then verify 55 / 0.
- validate_r15 over the 8 together: ERRORS 0, WARNINGS 1 (the plate, packed in the same run).
- Rounds 9-14 skipped as installed.
- packed: 1 screen plate (round 15), 18 event pictures, 33 buttons, 5 movies.
- The three CHANGE files are the shared art-define files (Building, Movie) and the TX module, as in round 14.

`prove_r15.py` in phases (from the file times): A 7.8 min, C 1.0 min, D 3.5 min.
- **A:** check, then install (unit r15, all 23 files, the voyages fence once in REI and init.xml), then check
  --deep (no "!!!"), then install again (0 files).
  - `remove LS` alone is REFUSED.
  - `remove JD` (round 14) is REFUSED while round 15 is installed.
  - `remove` of the 8 brings back the archived r14 unit and leaves no fence. The fingerprint equals the start
    byte for byte; only 2 install records differ.
- **C:** `test_stage.py install --r15-unit` (unit r15, 23 files, fence, LO plate packed into the stage), then
  status, then remove. Unit r14 is back and the fingerprint is unchanged.
- **D:** install again, then check --deep, then the python24 import (`SB\py24_sbx_import.py`, 9 checks, 0 failed):
  - the three modules import from the sandbox `Contrib`, and each equals its staged copy;
  - REI with the voyages block compiles under 2.4;
  - init.xml loads HzVoyages once.

Rehearsal notes (not faults of the content):
- The core-patch scripts refuse while ANY `Civ4BeyondSword.exe` runs if the root is under the mod folder, and the
  sandbox is under it. The bench game came and went (12:41, 12:47), and two proof runs failed half-way on that
  refusal, so the guard itself was seen working. The final run puts `SB\prove_shim` on PYTHONPATH for its tool
  processes only. Its `sitecustomize.py` answers "not running" when `HZ_MOD_ROOT` is this sandbox; no tool file
  is changed.
- The live DLL changed to rebuilt18 at 12:59. The sandbox copy caught the engine record while it still said
  rebuilt16, so the A1 check flagged one "!!!" before the install; the install with `--dll rebuilt18` set the
  record. The live check at 13:20 is clean.
- The embedded python24.dll has no standard library, so `py24_sbx_import.py` uses no `re`.
- The plate's pack folder in `build_art` was corrected to `Art/Interface/Screens/Horizons` after S6 ran. The
  sandbox `final\` holds it as `art/Interface/screens/horizons`; Windows does not care, and C1 proved the
  corrected pack path.

## 5. Runbook - Stage B proper

Run this only after "CONTENT FROZEN" (decision 17, given) AND the coordinator's line "the tools and the game are
round 15's".

Rules for the whole run:
- Game closed, and it stays closed: the core-patch scripts refuse while it runs. No test stage in place.
- `<dll>` = the engine `integrate.py check` reports in use (rebuilt18 at 13:20).
- Run every command from `HZ` with `python -B`. `SB` = `content\r15\tools\_stageb`.
- Each step's proof must pass before the next step starts. Times are from the sandbox; the live disk is the same.

| Step | Commands | Proof | Time |
|---|---|---|---|
| S0 preconditions | `tools\integrate.py check` (exit 0, "final/ carries: r14"); `tools\fingerprint.py take tools\fingerprint_before_install_r15.json` | fingerprint written | 1 min |
| S1 tools | `SB\patches\patch_all_r15.py check`, then `apply --stage-b` | 0 of 7 failed, 10 files compile, `.bak_r15` beside each | 10 s |
| S2 mirror | `content\r15\tools\sync_staging_r15.py sync --stage-b`, then `check` | 0 differ | 5 s |
| S3 weave | `SB\make_weave_r15.py --real`, then `content\r15\weave\techweave.py build`, `layout`, `check` (cwd `content\r15\weave`) | 0 violations; `TECH_PLAN_R15.tsv` and `grid_after.tsv` byte-equal to `weave_out\wv\weave` | 10 s |
| S4 unit archive | `tools\archive_r14_unit_r15.py`, then `--check` | 10 files in `tools\tech_units\r14`, ok | 5 s |
| S5 art | `art\build_art.py promote --r15 --check`, then `promote --r15`, then `status --r15` | 0 not painted / wrong size; every kind "rendered" | 20 s |
| S6 assembly | `tools\assemble.py --no-pack-models --dll <dll> --r13-acts=I,II` (background job) | "assembly complete"; validate_r15 ERRORS 0; weave verify 55 / 0 | 16 min |
| S7 check | `tools\integrate.py check --dll <dll>`; `SB\compare_weave_r15.py content\r15\weave`; `SB\weave_check_r15.py` (`HZ_R15_WEAVE_CHECK_OUT` = `content\r15\weave\out`) | exit 0, "final/ carries: r15", about 80 new + 3 CHANGE; 0 findings twice | 2 min |
| S8a test stage (bench load test) | `tools\test_stage.py install --r15-unit`; the coordinator's bench load test; then `tools\test_stage.py remove` | stage holds 23 files + fence + plate; after remove the fingerprint is unchanged | 1 min + bench |
| S8b install | `tools\integrate.py install --dll <dll>`, then `check --deep` | unit r15, no "!!!", install again = 0 files | 4 min |
| S8c after | `tools\build_refs_r11.py`; python24 import (32-bit PowerShell `staging\LV\_work\py_check\run_py24.ps1 -Script SB\py24_sbx_import.py -Dir <mod folder> -Out <file>`); `tools\fingerprint.py` diff against S0 | 1605 techs; 9 checks 0 failed; only round-15 files and the records changed | 2 min |

Total about 25 min of tool time, plus the bench load test.

Back out:
- After S8b: `python -B tools\integrate.py remove LV LO LT LH LW LK LS LP`. It brings back the r14 unit and removes
  both fences and the plate; proven byte-identical in the sandbox.
- Then (or after any step before S8b): `SB\patches\patch_all_r15.py revert --stage-b` puts the 7 tool files back
  from `.bak_r15` and deletes the 3 new tools.
- Before S6 the live `final\` is untouched. After S6 without an install, re-run assemble with the reverted tools,
  or leave `final\` (check then reports "carries: r15" until the next assembly).

## 6. Files of this preparation (all under `content\r15`)

- `STAGE_B_PREP.md` (this file).
- `tools\validate_r15.py` (R15-PYTEXT, the LO exemption).
- `tools\_stageb\`, with the logs (`*_frozen.*`, `sbx_steps.log`, `sbx_asm_ok.log`, `prove\`):
  - `patches\`: patchkit plus 7 patch scripts and `patch_all_r15.py`
  - `new_tools\`: `hz_r15.py`, `apply_core_patch_lv.py`, `archive_r14_unit_r15.py`
  - `make_patch_lv.py`, `make_archiver_r15.py`, `make_weave_r15.py`
  - `compare_weave_r15.py`, `weave_check_r15.py`, `xref_r15.py`
  - `make_sbx_r15.py`, `sbx_merge.py`, `sbx_fill_core.py`, `sbx_steps_r15.py`
  - `prove_r15.py`, `prove_shim\`, `py24_sbx_import.py`
  - the sandbox `sbx\` (3.0 GB; delete when round 15 is closed)
- `weave_out\wv\weave` (the dry-run weave).
