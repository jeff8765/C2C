# Round 11 "Grandeur" - install plan (tools-B, 2026-11-28; rewritten after the sandbox proof 2026-11-29)

The EXACT command sequence for (S) the staging steps, (1) a test stage of all round-11 batches with the round-11
tech unit and (2) its removal (bench owner), (3) the real install and (4) the removal of round 11 (install engineer):
what each prints when it is right, the fingerprints to take, what is NOT proved. Every command below was run in this
order on a sandbox copy of today's game (section 0) and gave the "right" lines quoted. Tools changed for it:
`tools\R11_TOOLS.md` (entries "tools-B Part 1-4").

All commands from `HZ` (`<mod>\HorizonsDev`), Python 3.11 `python`, in PowerShell (`cd` lines as written). `<R11>` =
the 58 codes in registry order (`python tools\hz_r11.py status`, "staged folders"; on 2026-11-29:
`RW RP RH RC RF RM RG RB RU RJ RK RO RD RA RT RE RL RY RN RZ RX RR RV RQ LB LF LQ LE LM LA UB UC UD UE UM UR NA NB PA PB
PC PF PG PH IA IB IC ID IE JB JC EA EB EC WM WN LG KZ`). `<V>` = the DLL in use (`rebuilt14`:
`python tools\integrate.py engine status`).

**Nothing of this has been run on the game.** Only the coordinator's word starts (1) or (3).

---------------------------------------------------------------------------------------------------------------------

## 0. The sandbox proof (DONE 2026-11-29 00:49-03:00 UTC, tools-B; logs in C:\Users\jeffr\HorizonsStore\r11proof)

ONE snapshot: `devclone.py` of staging / content / art (without art\out) / tools at 00:48:59-00:51:14 UTC; the
painters' round-11 masters (`art\out\r11_*\icon|splash|event`, which devclone did not copy then) at 01:28:45-01:30:41
UTC. Sandbox = `tools\proofs_r11\sbx11.py make` (today's round-10 game, 5,063 files, unchanged by five assemblies).
Proved, in this order: weave check / emit / verify (0 violations, **0 author-row rejections**, 13 FLAVOR_MILITARY
warnings of RP / others, "55 checks, 0 FAILED"); ladder pack v2 + TI / VB regenerated (3 + 4 lines of the two civic
files, no text); balance plans on staging (0 values written); re-home check / accept / check (33 rows: 14 earlier, 17
later, 2 same; 0 refused); **assembly exit 0 without --keep-going** (round-11 validation of all 58 together ERRORS 0,
1 stand-in picture: `event:hz_lg_surveyors`); test stage install (1,698 files, 14 WM + 18 JC glyph cells painted, LG
Python patches) and remove -> the sandbox = the start, **every file** (5,063, sha256); check; install (exit 0, "all
6383 files ... byte for byte", "tech unit whole ... 944 core + 518", round-10 state 23 files archived); `check --deep`
exit 0, "generation installed: r11"; **a second install: "installed 0 files", 0 files changed**; ladder v2 on the
sandbox's core civic file (10 numbers; Codified 34/35); fingerprint diff before / after install: added 1,696, changed
29 (list in 3/F2), removed 0; `remove <R11>` + ladder v1 -> the sandbox = the start **byte for byte** (5,063 files; the
fingerprint diff "added 0, removed 0, changed 0", 6 time-only "t" lines).
Refusals and failures met on the way, all fixed in the tools (none in a staged batch) - R11_TOOLS "tools-B Part 4":
round 7 / 8 re-home apply refused 6 rows and REWROTE the installed TX / DA merge files (XR's complete definitions of
2026-11-18 made re-homed core buildings "the pack's own": `rehome_model.py`); the catalogue and the round-6 guide
stopped on the 2026-11-18 balance values / replacement tags (`gen_xx.py`, `gen_ag.py`); 7 buildings with an
ObsoleteTech of disabled FTL content from the replacement chains stopped validate_r8 (now a WARNING naming the
mapping row - **coordinator: the 7 never obsolete; a content ruling, not a tool one**); round-11 re-home marks broke
round 7 / 8 cost checks and made round 9 "changed" (`validate_r8.py`, `assemble.py` un-marks); gen_bk had no round-11
tech names; validate_r11 over all 58 at once called civic-to-thread-building names ERRORS (per batch WARNINGS);
**art: the painters' masters never reached art\prod** (new `art\build_art.py promote`); **the assembly would have put
back FutureBuildings10's pre-rebalance values** (retrofit starts from the pre-pack backup; assemble now re-applies the
three balance plans to final\). Not proved in the sandbox: section 5.

## P. Preconditions (every part)

    P1  no Civ4BeyondSword.exe; python bench\bench.py status  -> idle; C: well above 5 GB free (assembly ~25 min)
    P2  python tools\hz_r11.py status   -> "plan state: final ...", "staged folders: ..." = <R11>, no dropped code
    P3  python tools\core_units.py check --r11      -> "tech unit: installed (generation: r8)" + the round-11 preflight
    P4  python tools\archive_r8_unit_r11.py --check  -> the archive equals the game (module 5fe6077e, core 9c28ee51)
    P5  python tools\integrate.py check --deep       -> exit 0, every file same, round 11 "installed 0 (-)"
    P6  no tools\test_stage_manifest.json

## S. Staging steps (write only HZ\staging, content, art\prod - install engineer, once, before (1))

    S1  python art\build_art.py promote --check      -> "round 11 masters: 1511 requested pictures; ... N to copy, M not
                                                        painted yet"  (lists every id not painted; the art fix pass ends
                                                        when M = 0, else assemble with --standins and name them)
        python art\build_art.py promote              -> "... N copied from art/out/r11_*" (skips r11_sample; an id two
                                                        painters rendered takes the newer file and is listed)
    S2  python tools\language_ladder_v2_pack.py check    -> "state: v1 (decision 1)"
        python tools\language_ladder_v2_pack.py apply    -> "applied (v2): 9 edits"
        cd staging\TI\_work ; python gen_ti.py ; cd ..\..\VB\_work ; python gen_vb.py ; cd ..\..\..
            right: only Horizons_TI_CIV4CivicInfos.xml (3 lines) and Horizons_VB_CIV4CivicInfos.xml (4 lines) change.
            verify_ti / verify_vb / selftest_* print the SAME counts before and after the patch (TI 222 errors, VB 106,
            one selftest case each) - every one "already exists in the live game": TI / VB are installed, the verifiers
            were written for a game without them. Compare the counts with the pre-patch run, not with 0.
        Decision 22's ladder = tools\language_ladder.py v2 column (Codified 34/35, Auxiliary 38/38 via IE, Telepathic
        70/70, Xenosemiotic 82/90 ...); `python tools\language_ladder.py --check` prints the table.
    S3  python tools\wonder_rebalance.py apply staging ; python tools\capstone_plan.py apply staging
            right: "0 values written" (else a generator rewrote values: keep the new ones - that is the step's purpose)
    S4  python tools\rehome_check_r11.py --all ; python tools\rehome_apply_r11.py accept ; python tools\rehome_apply_r11.py check
            right: "33 rows ... SAFE-EARLIER 14, SAFE-LATER 17, SAFE-SAME 2", "accepted: 33; refused: none", "0 refused"
    S5  cd content\r11\weave ; python techweave.py check ; python techweave.py emit ; python techweave.py verify ; cd ..\..\..
            right: "violations: 0"; emit "WARNING ..." lines only (13; no rejected row); "55 checks, 0 FAILED"

## 1. A test stage of all round-11 batches with the tech unit (bench owner)

    python tools\fingerprint.py take tools\fp_before_teststage_r11.json --art
    python tools\test_stage.py install <R11>
        right:  "tech unit: weave output ...content\r11\weave\out - SWAPPED for the installed round-8 unit", the
                preflight "518 new technologies ... every prerequisite resolves", "font unit: 14 new resource cells and
                18 religion / corporation / property cells", 14 "cell -68 ... -55: painted glyph of hz_glyph_*" and 18
                "code 8712 ... 8729: painted (star) glyph of hz_corp_*" lines, "test install: 1698 files (1511 pictures:
                1510 painted, 1 stand-ins ...)", "tech unit: installed: 944 core technologies + 518 ..."
        refused (nothing changed) when: the plan is not final; rounds 9 / 10 not all installed; a dropped code; a file
                of the stage exists in the game already
    ... bench: the tech screen at 181 columns (DECISIONS_R11 5), new games, the save ("recalculate modifiers": Yes),
        the glyph and memory items of section 5
    What a stage does NOT carry: language ladder v2 (TI / VB / the core civic file are installed files), re-homes of the
    pack's own earlier lines (own mode). It DOES apply and remove LG's Python patches.

## 2. Its removal (bench owner)

    python tools\test_stage.py remove
        right:  "core tech file reverted ...", 4 "...: LG blocks removed", "the round-8 module tech file is back
                (VERIFIED byte-identical)", "= the archived round-8 unit in tools/tech_units/r8 ...: VERIFIED", "core
                tech file: VERIFIED ... sha256 9c28ee51c2d65b86", both fonts "VERIFIED byte-identical", "test install
                removed: 1698 files, 0 empty art folders, 10 changed mod files checked"
    python tools\fingerprint.py take tools\fp_after_teststage_r11.json --art
    python tools\fingerprint.py diff tools\fp_before_teststage_r11.json tools\fp_after_teststage_r11.json
        right:  "added 0, removed 0, changed 0" (time-only "t" lines are harmless)
    python tools\integrate.py check --deep      -> exit 0, as P5
Interrupted at any point: `python tools\test_stage.py remove` once more.

## 3. The real install (install engineer, on the coordinator's word; S done, (1) / (2) done)

    F1  python tools\fingerprint.py take tools\fingerprint_before_install_r11.json --art
        (the round-10 game as it is NOW - the key of backups\r10_state; install refuses without it)
    K1  xcopy /E /I /Q final backups\final_r10_<hhmm>      (the installed round-10 final - assemble deletes final\)
    A1  python tools\assemble.py --no-pack-models --dll <V> [--standins]       (--standins only while S1 lists ids)
        right:  ends "END" without "assembly finished WITH FAILURES"; on the way: "round 8 weave: not run - round-11
                batches are staged", "round 11 weave" emit / verify, "round 7 re-homes ... 0 refused" and "round 8 ...
                0 refused", "round 11 re-homes", "Horizons_BK_CIV4GameText.xml: guide texts rewritten (the same 54 text
                keys as installed, ASCII) - counted as validated", "validate round 9: every staged round-9 file (39)
                ... (not run again)", "validate round 10: ... (30) ...", round-11 validation "ERRORS: 0  WARNINGS:
                140", gather "delivered art verified ... 0 problems", "STANDINS (N ...)" = the S1 list, "fonts: 45
                resource cells and 47 religion / corporation / property cells", three "balance plan on final/" steps
                ("apply: 2 values written" for wonder_rebalance - FutureBuildings10 - then 0, 0), art check "problems 0"
    C1  python tools\integrate.py check --dll <V>
        right:  exit 0; "files: 6383 {'same': 4663, 'CHANGE': 24, 'new': 1696}" (24 "will replace" = BQ CI CN CU HC
                HR MB QC TR (re-home lines), TI VB (ladder v2), TX tech file, TY concepts, the two generated art-define
                files, HzTapestry.py (LG), guide texts AG BK KY QG TY XX, the two fonts); NO FutureBuildings file;
                "round 11: final/ carries 58 batches ...; installed 0 (-)"; "technology plan: final; archived round-8
                unit ...: ok; fingerprint of the round-10 game ...: present"; "generation installed: r8; final/ carries:
                r11"; core patch LG "pending" lines (8 wrappers, 2 + 2 insertions)
    I1  python tools\integrate.py install --dll <V>
        right:  "tech unit: the installed core patch is not what final/ gives - taking it off before the files change",
                "round-10 state: 23 files of the round-10 game archived ... (backups\r10_state)", "installed 1720 files
                (2 mod files replaced with backup, 22 pack files refreshed)", "core patch LG ...": 3 Python files
                "patched (existing backup kept)" + "HzTapestry.py: patched (pack file, no backup)", "core tech file
                patched (1135164 bytes ...)", "verified: all 6383 files of final/Assets are installed byte for byte",
                "verified: tech unit whole - installed: 944 core technologies + 518 ..."
        an interruption: run the same command again
    V1  python tools\integrate.py check --deep --dll <V>  -> exit 0, "files: 6383 {'same': 6383}", "round 11: ...
                                                            installed 58 (...)", "generation installed: r11"
    I2  python tools\integrate.py install --dll <V>      -> "installed 0 files (0 mod files replaced with backup, 0 pack
                                                            files refreshed)"   (the idempotence proof; changes nothing)
    L3  python tools\language_ladder.py --v2             -> "v2 applied: 10 numbers changed, 183 civics in the file"
        (the core civic file; its backup .pre-language-ladder.bak stays the pre-ladder file)
    F2  python tools\fingerprint.py take tools\fingerprint_after_install_r11.json --art
        python tools\fingerprint.py diff tools\fingerprint_before_install_r11.json tools\fingerprint_after_install_r11.json
        right:  "added 1696, removed 0, changed 29": C1's 24 "will replace" + the core tech file + CIV4CivicInfos.xml
                (L3) + CvRandomEventInterface.py, CvForeignAdvisor.py, CvCivicsScreen.py (LG); "t" HzAtlas.py
    B1  python tools\build_refs_r11.py ; python tools\build_names_r9.py --out content\r11\names_existing_r11.tsv
    S1  the player's save: on load, "Should the modifiers be recalculated?" -> Yes; saves made with round 11 do not load
        after its removal

## 4. The removal of round 11 (install engineer)

    D1  python tools\integrate.py remove <R11>          (all 58; V1 lists them)
        right:  "tech unit: taking the core patch off ...", 9 "...: N re-homed lines put back to their old technology"
                (BQ CI CN CU HC HR MB QC TR), "removed 1511 pictures and models ...", "round-10 state: files of the
                round-10 game put back" with "back as round 10 had it" lines (TI TY VB, AG BK KY QG TY XX ...), "tech
                unit: the archived round-8 unit comes back", "tech unit swapped: r8 (316 technologies), core tech file
                sha 9c28ee51c2d6", "removed 183 files of batches ...", the NOTE on saves; exit 0, no "!!!" line
        refused (nothing changed) when: a round-10 or earlier batch is named too; a staying batch names a removed Type
        interrupted: the same command again
    D2  python tools\language_ladder.py                  -> "v1 applied: 10 numbers changed, 183 civics in the file"
    D3  $env:HZ_FINAL_ROOT='backups\final_r10_<hhmm>'; python tools\integrate.py check --deep ; Remove-Item Env:HZ_FINAL_ROOT
        -> exit 0, every file same. Do NOT re-assemble final\ without round 11 BEFORE D1.
    D4  python tools\fingerprint.py take tools\fp_after_remove_r11.json --art
        python tools\fingerprint.py diff tools\fingerprint_before_install_r11.json tools\fp_after_remove_r11.json
        right:  "added 0, removed 0, changed 0" (time-only "t" lines harmless; the sandbox had 6)
    D5  staging back to round 10 (only if round 11 is abandoned): python tools\rehome_apply_r11.py revert ;
        python tools\language_ladder_v2_pack.py revert + gen_ti.py / gen_vb.py ; assemble with --no-r11
    D6  python tools\build_refs_r11.py ; python tools\build_names_r9.py --out content\r11\names_existing_r11.tsv

## 5. Not proved / open

* Not in the sandbox: D3 (no kept round-10 final there - the sandbox's whole-file snapshot proved the same state),
  the interruption points (HZ_TEST_KILL_AT=copy|tech|engine) of the round-11 paths, an engine change (none: `<V>` stays
  rebuilt14), `--no-pack-models` off (round 6's model packer; no round-11 model is packed by it).
* Content rulings for the coordinator: (a) the 7 buildings whose replacement chain (2026-11-18) ends in a disabled FTL
  building never obsolete (TQ Inland Dry Port, TS Discotheque, TE Battery Storage Farm, 4 in round 8) - now WARNINGS;
  (b) with the round-11 grid, round 7's re-home of BUILDING_BLOCKCHAIN_FINANCIAL_SERVICES (column 90.5) is RISKY: the
  Crowdfunding Platform it replaces now exists from column 93 (the ledger note; the merge file is unchanged).
* Pictures: the proof's masters are those of 01:30 UTC; three painter groups were still rendering (RW RP RH RC RF; RL
  RY RN RZ RE; LB RQ RR RX RV) - S1 must be run again after them and after the art fix pass (QUANTUM tradition icon).
* BENCH, fonts: negative-index glyphs at the SMALL size (GameFont.tga) never seen drawn - a WM resource in the city
  screen's resource list and tile help, the same in the Civilopedia (GameFont_75), a JC corporation and its HQ star.
* BENCH: the tech screen at 181 columns; memory (32-bit virtual size with and without round 11 before I1).
* WN's improvements: KFM rule ran in the assembly (R11-ART, part C "45 ArtRefs checked, ERRORS 0"); a wrong KFM kills
  the exe - the bench picture run before I1 stays.
