# Round 15 "The Long Voyages" - install paper (r14-tools)

`HZ` = HorizonsDev, `SB` = `content\r15\tools\_stageb`. The runbook is `STAGE_B_PREP.md` section 5; Stage B proper
(decision 18 of `DECISIONS_R15.md`) ran its steps S0-S7 on 2026-12-06 15:50-16:10, engine rebuilt18, from the game as
patch 13.1 left it (rounds 1-14 + 13.1). S8 (test stage, live install) was NOT run: it belongs to the bench and to a
later decision.

## 1. State now (16:10)

- **The game** (`<mod>\Assets`, `PrivateMaps`): rounds 1-14 + patch 13.1, engine rebuilt18 - unchanged by Stage B:
  `tools\fingerprint.py diff tools\fingerprint_before_install_r15.json SB\fp_after_s7.json` -> added 0, removed 0,
  changed 0 (10,247 files). No test stage (`test_stage.py status` -> "no test install in place").
- **The tools and HZ are round 15's:** the 7 tool patches applied (`*.bak_r15` beside each), the mirror
  `HZ\staging\L?` synced, `content\r15\weave` + `TECH_PLAN_R15.tsv`, `tools\tech_units\r14` archived, round 15's 57
  pictures in `art\prod`, and `final\` assembled WITH round 15.
- **What `integrate.py check --dll rebuilt18` reports in this in-between state** (exit 0, 38 s): files 7730 {'same':
  7647, 'CHANGE': 3, 'new': 80}; "generation installed: r14; final/ carries: r15"; "installed core file DIFFERS from
  what final/ gives; installed module tech file DIFFERS from final's - install takes the old patch off, copies, patches
  again"; LV's core patch check ok; no "!!!". Those lines are the PLAN of the next install, not faults: final\ is
  ahead of the game, as it is between every Stage B and its install.
- **Is the game safe to play now?** Yes. The game reads only `<mod>\Assets`, which is exactly rounds 1-14 + 13.1
  (fingerprint above); nothing of round 15 is in it. A save made now continues after round 15's install (decision 3:
  round 15 works in a running game - the ledger is seeded from existing Departure Halls). Only rule while the player
  plays: no install / test stage / remove may run (the tools refuse while `Civ4BeyondSword.exe` runs).

## 2. How the round-15 tool patches sit on the two 13.1 patches

Patch 13.1 (round 14 decision 46) patched `tools\assemble.py` (the "same14" skip of round 14's validator, backup
`assemble.py.bak_p131`) and `tools\gen_dx.py` (COLOR_MAGENTA, backup `gen_dx.py.bak_p131`). Round 15's
`patch_assemble_r15.py` contains the same same14 edit; it sees the 13.1 marker and leaves that one edit out (7 of 8
edits applied, printed "carries patch 13.1 (the same14 skip): that edit is left out"), so its backup
`assemble.py.bak_r15` IS the 13.1 file. No round-15 patch touches gen_dx.py. Layers, newest on top:
`assemble.py` = original -> 13.1 (`.bak_p131`) -> round 15 (`.bak_r15`). Taking round 15's tools back
(`patch_all_r15.py revert --stage-b`) returns assemble.py to the 13.1 state, which every later assembly needs while
round 14 is installed. Proven before the live apply on a copy (apply 7 edits, compile, revert = the 13.1 file).

## 3. Log - Stage B proper (2026-12-06, r14-tools; full output `SB\live_stageb.log`, runner `SB\stageb_live_r15.py`)

Before every command: no `Civ4BeyondSword.exe` (the runner checks and stops); never seen during the run.

| step | result | time |
|---|---|---|
| S0 | `integrate.py check --dll rebuilt18` exit 0 ("final/ carries: r14"); `tools\fingerprint.py take tools\fingerprint_before_install_r15.json` (10,247 files, the 13.1 state) | 30 s |
| S1 | `patch_all_r15.py check` then `apply --stage-b`: 0 of 7 failed; core_units 7, integrate 25 (+ hz_r15.py, apply_core_patch_lv.py, archive_r14_unit_r15.py), assemble 7 (on 13.1), test_stage 13, validate_r11 2, build_refs_r11 1, build_art 18 edits; 10 files compile | 3 s |
| S2 | `sync_staging_r15.py sync --stage-b`: LV 14, LO 29, LT 53, LH 61, LW 29, LK 7, LS 77, LP 61 new files; `check` 0 differ | 3 s |
| S3 | `make_weave_r15.py --real`, `techweave.py build / layout / check`: 661 techs, 0 problems, 0 violations; `TECH_PLAN_R15.tsv`, `grid_after.tsv`, `columns.tsv`, amendments / changes / pruned ANDs / deviations byte-identical to the dry run `weave_out\wv` | 6 s |
| S4 | `archive_r14_unit_r15.py`: the 3 proofs ok (module file = weave out r14, patch on the pre-horizons backup = installed core file, fingerprint S0's tech files and fonts =); 10 files into `tools\tech_units\r14`; `--check` ok | 3 s |
| S5 | `build_art.py promote --r15 --check` (57 requested, 57 to copy, 0 not painted; exit 1 = "a copy is due", by design), `promote --r15` (57 copied), `status --r15` (LO plate 1, LT 9, LH 10, LW 6 + 5 splashes, LK 8, LS 12, LP 6 events - all rendered) | 8 s |
| S6 | `assemble.py --no-pack-models --dll rebuilt18 --r13-acts=I,II` exit 0: LV's core patch check ok; weave emit + verify 55 / 0 failed; rounds 9-14 validated at their own install; validate_r15 over the 8 ERRORS 0 / WARNINGS 1 (the plate, packed in the same run); packed 1 screen plate; "assembly complete" | 998 s |
| S7 | `integrate.py check --dll rebuilt18` exit 0 (section 1); `compare_weave_r15.py content\r15\weave` 0 findings; `weave_check_r15.py` (OUT = content\r15\weave\out): method proof YES, reachability 1485 / 1485, 0 findings | 40 s |

Deviation from the runbook: S5's `--check` exits 1 by design when copies are due - the runner judges it by its line
(0 not painted, none of the wrong size), as the sandbox showed the same exit code.

STAGE B PROPER DONE: 2026-12-06 16:10 (r14-tools). Round 15 is NOT installed; no test stage in place.

## 4. Test stage commands for the bench (S8a)

Game closed for install / remove; from `HZ`:

    python -B tools\test_stage.py install --r15-unit      (= LV LO LT LH LW LK LS LP; about 1 min)
    python -B tools\test_stage.py status
    python -B tools\test_stage.py remove                  (takes out exactly what install put in)

What the stage holds (sandbox proof C, `SB\prove\prove_r15.out.txt`): the round-15 tech unit swapped in for the
installed round-14 one (944 core + 661 module technologies; preflight on a scratch copy first); the 8 batches' 23
module / text / Python files; `HzVoyages.py`, `HzVoyagesData.py`, `HzVoyagesScreen.py`; LV's "voyages" blocks in
`CvRandomEventInterface.py` and `Config\init.xml`; the 57 pictures as the art build packs them, LO's screen plate
included (`Art\Interface\Screens\Horizons`); 20 generated art-define entries (15 buildings, 5 splashes); 82 files in
all. Refused unless: all 8 named, mirror = authors' tree, round 14 whole, `tools\tech_units\r14` present. After
`remove` the module and core tech files are compared with the archive; the sandbox fingerprint was equal to before.

## 5. Live install and checks for later (S8b / S8c - only on the coordinator's word)

Game closed throughout; no test stage in place; from `HZ`:

    python -B tools\integrate.py install --dll rebuilt18        (about 1-2 min)
    python -B tools\integrate.py check --deep --dll rebuilt18   -> exit 0, every file "same", no "!!!"
    python -B tools\integrate.py install --dll rebuilt18        -> "installed 0 files"
    python -B tools\build_refs_r11.py                           -> 1,605 technologies
    python -B tools\fingerprint.py take content\r15\tools\_stageb\fp_after_install.json
    python -B tools\fingerprint.py diff tools\fingerprint_before_install_r15.json content\r15\tools\_stageb\fp_after_install.json

Expected (sandbox proof A): 80 new + 3 changed pack files (the shared Building / Movie art-define files and the TX
module), the core `CIV4TechInfos.xml` re-patched, the voyages fence once in `CvRandomEventInterface.py` and
`init.xml`; unit r15. Python 2.4 import (32-bit PowerShell; the script removes the .pyc files it makes):

    C:\Windows\SysWOW64\WindowsPowerShell\v1.0\powershell.exe -NoProfile -ExecutionPolicy Bypass -File
      content\r15\staging\LV\_work\py_check\run_py24.ps1 -Script content\r15\tools\_stageb\py24_sbx_import.py
      -Dir <mod folder> -Out content\r15\tools\_stageb\py24_live.txt          -> "RESULT: 12 checks, 0 failed"

Remove (proven in the sandbox: byte-identical game afterwards, the archived r14 unit back):

    python -B tools\integrate.py remove LV LO LT LH LW LK LS LP
    python -B tools\integrate.py check --deep --dll rebuilt18

Round 15 goes as ONE unit (a single batch is refused) and must go before any round-14 batch. Tools back:
`python -B content\r15\tools\_stageb\patches\patch_all_r15.py revert --stage-b` (assemble.py returns to its 13.1
state, section 2).

## 6. Log - decision 20: the rivals' constants, `final\` re-assembled (2026-12-06 19:20-19:45, r14-tools)

Files and logs: `content\r15\tools\_stageb\d20\` (copies before the change `*.pre_d20`, `s6_assemble.log`,
`s7_check.txt`, `run_tests_d20.py`, `py3_shim.py`, `fp_live_d20.py` + `fp_live_d20.json`).

- **Change** (`DECISIONS_R15.md` 20): `staging\LV\Python\Contrib\HzVoyagesData.py` lines 46-47, AI_POP_MARGIN 25 -> 3,
  AI_GOLD_PERCENT 100 -> 10 (comments name decision 20); nothing else. Not generated (`gen_lv.py` writes only the ships
  block). Brought into line: `_work\py_check\test_lv.py` E3 (price 2,400 = 10 % of 24,000), E7 / E8 (city 12 too small
  and 13 enough for Lalande's 10 + 3; gold 2,399 / 2,400); `_work\notes_LV.md` new section "Decision 20";
  `PYTHON_SPEC_R15.md` 127-129; `CONTENT_PLAN_R15.md` 147.
- **sha1 of `HzVoyagesData.py`:** before `e20a3c844120b5d4bcc4ee9332ac591dbf8384a3` (content\r15\staging, HZ\staging and
  final\ alike); after `e391e85f93d076c0819c774d50e124ba3b414027` in all three. `HzVoyages.py` (b9b32d9341c7) and
  `HzVoyagesScreen.py` (7afd790afda1) unchanged; final = staging for all three.
- **Checks (python24.dll):** LV test_lv 84 / 0 failed, test_lv_review 24 / 0; LO test_lo 76 / 0, test_lo_review 24 / 0;
  0 .pyc left under staging. Python 3.11 compiles the three modules, but the harnesses and the modules are Python 2.4 code
  (the game's interpreter; e.g. `dict.keys().sort()`): a Python 3 run of the checks stops in the module (`py3_shim.py`),
  so python24 is the test of record, as for every Python batch of rounds 11-15.
- **S2** `sync_staging_r15.py sync --stage-b`: LV 4 changed (the module, test_lv.py, out_py24.txt, notes_LV.md); `check`
  0 differ. S3 (weave), S4 (tech-unit archive) and S5 (art) do not depend on this file: not repeated.
- **S6** `assemble.py --no-pack-models --dll rebuilt18 --r13-acts=I,II` 19:27:00-19:40:58, exit 0: LV's core patch check
  read only, weave verify 55 checks / 0 failed, every validator ERRORS 0 (warnings as at Stage B).
- **S7** `integrate.py check --dll rebuilt18` exit 0: files 7730 {same 7647, CHANGE 3, new 80} - as at Stage B.
- **The game:** closed at every step (no `Civ4BeyondSword.exe`), nothing installed, `test_stage.py status` = "no test install
  in place". Live `<mod>\Assets` against `content\r14\tools\_stageb\fp\after_patch_13_1.json` (method of `bench\fp15.py`):
  0 changed / 0 added / 0 removed of 10,194, no .pyc.
- **For the bench (U11):** the test stage from this `final\` with the commands of section 4, unchanged, from `HZ`:
  `python -B tools\test_stage.py install --r15-unit`, `... status`, then `... remove` at the end. The staged
  `HzVoyagesData.py` must show sha1 `e391e85f...` and `AI_POP_MARGIN = 3`, `AI_GOLD_PERCENT = 10`.

## 7. Log - LIVE INSTALL (decision 21; r14-tools, 2026-12-06)

- Before (20:41): no `Civ4BeyondSword.exe`; `test_stage.py status` = no test install in place. EXPECTED against
  `content\r14\tools\_stageb\fp\after_patch_13_1.json` (LIVE:Assets, size:mtime), stated before the install: added 80
  (Modules\Horizons 12, Python\Contrib 3, XML\GameText 8, Event_Images 18, Buttons 33, Interface\Screens 1, Movies 5),
  changed 6 (Horizons_CIV4ArtDefines_Building.xml, Horizons_CIV4ArtDefines_Movie.xml, Horizons_TX_CIV4TechInfos.xml, core
  XML\Technologies\CIV4TechInfos.xml, Python\EntryPoints\CvRandomEventInterface.py, Config\init.xml; tolerated 7th: the
  CIV4TechInfos.xml.pre-horizons.bak time stamp), removed 0, no .pyc.
- S8b `integrate.py install --dll rebuilt18` 20:41:55-20:43:08, exit 0: "installed 83 files (0 mod files replaced with backup,
  3 pack files refreshed)" = 80 new + 3 refreshed; the r14 core tech patch taken off first and the r15 unit applied
  (944 core + 661 module technologies, every prerequisite resolves); engine rebuilt18 already in use (436ee9b6258d);
  "verified: all 7730 files of final/Assets are installed byte for byte". (The line "strata_py_patch.py: 4 of 5 edits
  applied (1 pending)" is old: rounds 12 and 14 printed it too.) Output `tools\_stageb\live\s8b_install.txt`.
- S8c `check --deep --dll rebuilt18` exit 0: files 7730 {same 7730} byte for byte, no "!!!", "generation installed: r15;
  final/ carries: r15"; install again: "installed 0 files"; `build_refs_r11.py`: 1605 technologies (types 46512,
  buildings 8415, text keys 66612); python24 import (`live\run_py24_live.py` -> `tools\_stageb\py24_live.txt`):
  "RESULT: 12 checks, 0 failed" (three modules import, installed = staged, fence once, init.xml once, no .pyc left);
  0 .pyc under Assets\Python.
- Fingerprints: `tools\fingerprint.py diff tools\fingerprint_before_install_r15.json
  content\r15\tools\_stageb\fp_after_install.json`: added 80, removed 0, changed 6, touched 2 (HzAtlas.py, HzTapestry.py
  same bytes, other time - as in round 14's install) = EXPECTED. Against `content\r14\tools\_stageb\fp\after_patch_13_1.json`
  (fp_r14 method): LIVE:Assets 80 added, 8 changed (the 6 + those 2 same-byte rewrites), 0 removed; PrivateMaps
  unchanged; the rest of that diff is HorizonsDev records (round 15's papers, final\, tool backups, tech_units\r14).
- NEW REFERENCE for the benches: `content\r15\tools\_stageb\fp\after_r15.json` (fp_r14 method, 147,557 entries, taken
  20:45-20:51 after the install; sha1 9f0764706187).
- After: no game process, no test stage, the player's saves not touched, the game never started.

ROUND 15 INSTALLED: 2026-12-06 20:43 (verified 20:51) - rounds 1-15 + patch 13.1, engine rebuilt18.

## 8. Log - PATCH 15.1 (decision 24; r14-tools, 2026-12-06)

Files and logs: `content\r15\tools\_stageb\p151\`.
- Sources (sha1 as handed over): `HZ\staging\JK\Assets\Python\Contrib\HzHistory.py` a128ebc5 (F1),
  `R15\staging\LO\Python\Contrib\HzVoyagesScreen.py` 566490cf (F2-F4), `R15\staging\LV\Python\Contrib\HzVoyages.py`
  3d904e12 (F6), `HZ\staging\DT\Python\Contrib\HzDeepTime.py` 3e326b4f (F5); eight civic buttons in
  `HZ\art\out\p151\art\Interface\buttons\civics\sparth\` (F7, sha1s in its README.md).
- Checks under python24 (`p151\run_checks_p151.py`, outputs beside it): LV test_lv 87 / 0 failed, review 24 / 0; LO
  test_lo 84 / 0, review 24 / 0; DT test_dt 517 / 0 (Python 3: 520 / 0); JK test_history 99 / 0 (Python 3: 99 / 0); no
  .pyc left under staging.
- Mirror: `sync_staging_r15.py sync --stage-b` LV 4 + LO 6 files; `check` 0 differ.
- Assembly, first try 22:47 EXIT 1, nothing written to `final\` (all 7,730 sha1 equal): round 7's re-home step refused
  UNIT_HZ_WORLDSHIP_ALPHA_CENTAURI / _BARNARDS_STAR, "the mod's Python names it (Contrib/HzVoyagesData.py)" - the live
  round-15 data table, read by `tools\rehome_model.py` since the install. Fixed as round 12 fixed the same refusal for its
  data tables: `hzvoyagesdata.py` added to `PACK_PY` (a generated list; it already names the re-homed technology;
  backup `tools\rehome_model.py.bak_p151`); `rehome_check.py UNIT_HZ_WORLDSHIP_ALPHA_CENTAURI TECH_HZ_GENERATION_SHIPS`
  -> SAFE-SAME. Every later assembly needs this line.
- Assembly 22:50-23:04 EXIT 0: weave verify 55 / 0 failed, every validator ERRORS 0 (warnings as at decision 20). `final\`
  against before (sha1 of all files): exactly 4 changed - Python\Contrib\HzHistory.py (JK + round 13's World-tab
  insertions: `_titlePlace` and `registerTab` both present), HzDeepTime.py, HzVoyages.py, HzVoyagesScreen.py (each =
  staging); 0 added, 0 removed. `integrate.py check --dll rebuilt18` exit 0: files 7730 {same 7726, CHANGE 4}.
- F7 placement: not a pack file - the buttons belong to the August civics round (core `CIV4CivicInfos.xml`). Placed as
  loose files by `tools\civic_buttons_p151.py` (apply / --check / --undo, the `flu_gate.py` pattern) at the exact path
  each civic's <Button> names: `Assets\art\Interface\buttons\civics\sparth\<name>.dds`. `integrate.py` neither checks
  nor removes them (outside its PRUNE_DIRS); a round's remove leaves them; `--undo` deletes exactly these eight (only
  if the bytes are ours) and the two folders if empty.
- EXPECTED live change against `content\r15\tools\_stageb\fp\after_r15.json`, stated before the install: changed 4 (the
  four Python files above), added 8 (the buttons), removed 0; tolerated: same-byte rewrites (HzAtlas.py, HzTapestry.py
  as in every install).
- Install (game closed, no test stage) 23:05:36-23:06:42: `integrate.py install --dll rebuilt18` EXIT 0, "installed 4
  files", verified 7730 files byte for byte + tech unit whole; `civic_buttons_p151.py` placed 8 of 8, each civic's
  <Button> path read from the live `CIV4CivicInfos.xml` resolves to its file with the README sha1 (`p151\civic_buttons.txt`).
  `check --deep --dll rebuilt18` exit 0 (7730 same, generation r15); install again: 0 files. python24: import of the
  voyages modules 12 / 0 failed, compile of the four files 4 / 0 failed; 0 .pyc under Assets.
- Fingerprint against `after_r15.json` (`fp_r14.py`, `p151\fp_after_p151.txt`): LIVE changed 4 Python files as
  expected, added the 8 buttons, removed 0; time-only (same size): HzAtlas.py, HzTapestry.py (same bytes, by
  `tools\fingerprint.py`) and `Assets\Config\init.xml` (4470 bytes both; rewritten by core patches DT / LV at every
  install - "patched (existing backup kept)", as in decision 21's install-again; both patchers unchanged since 12-06
  10:30, so the same bytes - by argument, no earlier hash of it exists). Nothing else under LIVE moved; the other rows
  are HorizonsDev's own (final\weave, logs). New reference: `content\r15\tools\_stageb\fp\after_p151.json`.
- Papers: ROUND15_GUIDE.md "Patch 15.1" + Rivals sentence; SMOKE_R15.md X1-X7 (pictures owed).

PATCH 15.1 INSTALLED: 2026-12-06 23:06 (verified 23:08; fingerprint after_p151)

## 9. Log - PATCH 15.2 (decision 28; r14-tools, 2026-12-07)

Files and logs: `content\r15\tools\_stageb\p152\`.
- Source: `R15\staging\LO\Python\Contrib\HzVoyagesScreen.py` 579e947e (was 566490cf): wide layout sets `L["capH"]`
  (3-4 caption rows), the caption uses `L.get("capH", 2 * lh + 4)`.
- python24: LO test_lo 84 / 0 failed, review 24 / 0 (`run_checks_p152.py`); no check pins the old numbers. The module's
  own `_layout`, old against new (`layout_p152.py`, font scales 0-2): every value equal except the new `capH`; 1920 x
  1080 chart 768 px, capH 4 rows (88 px at scale 1, at least 3 rows = 67); 1024 x 768 narrow layout, no capH (unchanged
  2 rows); 1280 x 720 and 1366 x 768 (scale 1-2) wide, capH 4 rows within the room under the chart.
- Mirror synced (LO 1 changed, 0 differ). Assembly 09:26-09:42 EXIT 0, 0 FAILED, every validator ERRORS 0 (warnings as
  at 15.1); `final\` against before: changed 1 (HzVoyagesScreen.py), 0 added, 0 removed; `integrate.py check` exit 0
  {same 7729, CHANGE 1}.
- EXPECTED live change against `fp\after_p151.json`, stated before the install: changed 1
  (Assets\Python\Contrib\HzVoyagesScreen.py), 0 added, 0 removed; time-only rewrites tolerated (HzAtlas.py,
  HzTapestry.py, Config\init.xml - see section 8).
- Install (game closed, no test stage) 09:44:03-09:45:20: `integrate.py install --dll rebuilt18` EXIT 0, "installed 1
  files", verified 7730 byte for byte + tech unit whole. `check --deep --dll rebuilt18` exit 0 (7730 same); install
  again: 0 files. python24: voyages import 12 / 0 failed, compile of the four Contrib files 4 / 0; 0 .pyc under Assets.
  `civic_buttons_p151.py --check` exit 0: all 8 placed and resolving. HorizonsDev still hidden.
- Fingerprint against `after_p151.json` (`p152\fp_after_p152.txt`): LIVE changed 1 (HzVoyagesScreen.py), 0 added, 0
  removed; time-only: HzAtlas.py, HzTapestry.py (same bytes, `tools\fingerprint.py`), Config\init.xml (sha1 4cc6126a...
  = its value after 15.1: same bytes, now proven). New reference: `content\r15\tools\_stageb\fp\after_p152.json`.

PATCH 15.2 INSTALLED: 2026-12-07 09:45 - Assets\Python\Contrib\HzVoyagesScreen.py sha1
566490cf97931e242698cbd7a81eb3dacebaed4b -> 579e947e0952ff40b888c527600d2ba097db6384 (fingerprint after_p152)
