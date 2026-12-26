# Round 13 "Deep Time" - install paper (tools agent, 2026-12-05 evening)

The exact sequence for the REAL install of Acts I + II (batches DT DM FD DX YA, plus the regenerated WA spawn file of
Act 0) onto the game as it is: round 12 installed (Stage H, 2026-12-03 00:41), engine `rebuilt15b`, map script
`mapfix\v3`. All commands from `<mod>\HorizonsDev` (`<mod>` = `...\Mods\Caveman2Cosmos`). The installer fills in the
Log at the end. Background: `tools\R13_TOOLS.md` (A-G), proofs `tools\r13proof\prove_r13.py` (40 / 40 PASS in a
sandbox, log `tools\r13proof\prove_r13.out.txt`), the round's reference `content\ROUND13_GUIDE.md`.

Never: start the game during the install, touch the player's saves (read a COPY only), run two assemblies at once.

## P. Preconditions (all must hold; stop and report otherwise)

    P0  the review's fixes are in the staged code and re-proven: review_DT.md M1, M2, S1-S6 and notes 2, 3, 5, 7, 8,
        10 and decisions 30 (the land road) and 31 (units never hold land) are BUILT in DT (staging\DT\_work\notes_DT.md
        "Review fixes and decision 30", "Second look fixes": test_dt.py 0 of 481 failed in 3.11 and 2.4.1); note 11 and
        the warm-ring capital rule are in mapfix\v4 (CHANGES.md). Re-proven 2026-12-05 late on these
        files (DT after both review rounds, mapfix\v4 with decision 29 and the warm-ring rule, rules at shift10 180):
        P7 ERRORS 0 / WARNINGS 34, art_wiring_r13.py 0 problems, python tools\r13proof\prove_r13.py ALL PASS (40
        checks; work dir C:\Users\jeffr\HorizonsStore\r13_proof_fixed). The C1 counts below are unchanged. The catalogue is rebuilt
        afterwards (content\r11\catalog_wip: sh run13.sh ... python check_r13.py), never before.
    P1  no Civ4BeyondSword.exe running
    P2  python tools\test_stage.py status        -> "no test install in place" (the bench's Stage C stage was removed
                                                    12:29; any new bench stage must be removed by its owner first)
    P3  python tools\integrate.py check          -> exit 0, every file "same" (round 12 as installed), and
                                                    "map script: same (live: mapfix/v3; final/: mapfix/v3)"
    P4  python engine\dllswap.py status          -> "in use: rebuilt15b (... sha1 6e189f3f0a7f)"
        (2026-12-05 evening the bench had rebuilt16-rc3 in use, swapped by dllswap OUTSIDE integrate's records,
        which still say rebuilt15b: put the recorded DLL back with python tools\integrate.py engine use rebuilt15b,
        or take section E with the final variant - never install with an unrecorded DLL in use)
    P5  python tools\hz_r13.py                   -> DT DM FD DX YA "staged True", NC "staged False";
                                                    "map script v4: present"
    P6  the FRONTIER (DECISIONS_R13 5: cut-off column 34; if the player's game knows a technology of column 35 or
        later, STOP and report): copy the player's newest save (My Games\Beyond the Sword\Saves\single\, newest file)
        to content\r13\research\save_copy_r13\newest.CivBeyondSwordSave (a COPY - never open or move the original), then
            python -I content\r13\research\_work_census\read_save.py content\r13\research\save_copy_r13\newest.CivBeyondSwordSave content\r13\research\_work_census\out\save.json
            python -I content\r13\research\_work_census\frontier.py content\r13\research\save_copy_r13\newest.CivBeyondSwordSave content\r13\research\_work_census\out\save.json content\r13\research\_work_census\out
        and read `out\frontier.txt`: the highest column with a known technology must be 34 or lower (census of
        2026-12-05: 32). (Argument order read from frontier.py lines 16-18; its docstring names the second argument
        differently. About 10 s; the tools of SAVE_FRONTIER_R13.md section 0.)
    P7  python tools\validate_r13.py staging\DT staging\DM staging\FD staging\DX staging\YA
                                                 -> "ERRORS: 0" (34 warnings at 2026-12-05 evening)
    P8  python tools\r13_shelf_spawns.py check   -> "= WA's SPAWN_HZ_WOOLLY_RHINOCEROS SPAWN_HZ_IRISH_ELK + TERRAIN_HZ_SHELF"
    P9  free space on C: at least 5 GB
    P10 python art\build_art.py promote --r13 --check   -> "99 requested pictures; 99 already in art/prod, 0 to copy,
                                                           0 not painted yet" (re-promote first if a painter repainted)

## I. The install

    F1  python tools\fingerprint.py take tools\fingerprint_before_install_r13.json --art
        (the game before round 13; X2 compares against it after a full removal)
    K1  robocopy final backups\final_r12_before_r13_<hhmm> /E        (assemble deletes final\; this is round 12's
                                                                      installed final, needed to take round 13 out again)
    N1  python tools\colon_fix.py status          (decision 35: the 120 names of rounds 1-12 with a colon)
        right: "table: 120 rows (3 by hand); manifest: applied", "staged sources: 0 old, 120 new", the three generator
               lines "new" (tools/gen_og.py, tools/gen_kx.py x2), "final/: 120 old, 0 new", "the game: 120 old, 0 new".
               (Applied to the staged sources 2026-12-05 night - the preparation; A1 carries it into final\, I1 into
               the game.) "staged sources" with old ones: python tools\colon_fix.py apply, then N1 again.
        python tools\validate_r13.py --colon-all   -> "ERRORS: 0" (231 staged batches)
    A1  python tools\assemble.py --no-pack-models --dll rebuilt15b --r13-acts=I,II
        right: "=== round 13: acts I,II - staged and wanted: DT DM FD DX YA (map v4)", "=== round 13 guide pages"
               (tools\gen_dx.py: "2 pages, 8 hints"), validate_r13 "ERRORS: 0", gather and "pack art" without failure,
               "=== no colon in a name, every staged batch (tools/validate_r13.py --colon-all)" with "ERRORS: 0",
               "assembly complete", the staging snapshot put back; no "WITH FAILURES", no "changed DURING" line.
        (Run three times in sandboxes 2026-12-05 night - HZ_FINAL_ROOT / HZ_MOD_ROOT, C:\Users\jeffr\HorizonsStore\
        r13_colon\assemble_[abc].log: exit 0, "assembly complete". The "changed DURING" line for DX that the first
        one printed is fixed: DX is an assembly writer in tools\assemble.py now.)
    C1  python tools\integrate.py check --dll rebuilt15b
        right: exit 0; "map script: CHANGE (live: mapfix/v3; final/: mapfix/v4)"; "round 13 act I: final/ DT DM FD DX;
               installed -", "round 13 act II: final/ YA; installed -"; the DT core-patch check ok / pending.
        expected file counts (sandbox assembly WITH decision 35, assemble_c.log): files: 6769 {'same': 6623,
               'CHANGE': 25, 'new': 121}. The 25 CHANGEs ("will replace:" lines): Horizons_WA_CIV4SpawnInfos.xml
               (Act 0, intended), the shared Horizons_CIV4ArtDefines_Building.xml and _Movie.xml (22 buildings, 20
               splashes), Python\Contrib\HzHistory.py (DT's World tab, patched into final's copy) - the 4 of round 13
               itself (the same assembly WITHOUT the fix: 'same' 6644, 'CHANGE' 4) - plus decision 35: the 20 text
               files Horizons_<B>_CIV4GameText.xml of AA AO AY DC DF DV EA KE KX OE OG QH QZ SA SB SR ZB ZD ZE ZF and
               Horizons_SG_CIV4GameText.xml (its races page quotes SR's quest texts). The 121 new = 99 pictures + 19
               module / text files + 3 pack Python files. Any other CHANGE: STOP and report. (The older gather-only
               proof saw PH, WN x2, KX, KZ as re-home differences as well; the real assembly does not.)
    I1  python tools\integrate.py install --dll rebuilt15b
        right: "installed now: ... DT DM FD DX YA", the map: PrivateMaps\C2C_Sol.py kept in backups\r13_map\ and
               replaced by mapfix/v4, "core patch DT (apply_core_patch_dt.py): ... patched" for the three files
               below, "verified: all ... files of final/Assets are installed byte for byte", the tech unit "whole"
               (944 core + 540 pack technologies - round 13 adds none). An interruption: the same command again.
    V1  python tools\integrate.py check --deep --dll rebuilt15b
        -> exit 0, every file "same", "map script: same (live: mapfix/v4; final/: mapfix/v4; kept before round 13:
           mapfix/v3)", "round 13 act I: final/ DT DM FD DX; installed DT DM FD DX", "round 13 act II: final/ YA;
           installed YA", no "!!!" line
    I2  python tools\integrate.py install --dll rebuilt15b     -> "installed 0 files"
    N2  python tools\colon_fix.py status        -> "final/: 0 old, 120 new", "the game: 0 old, 120 new"
    B1  python tools\build_refs_r11.py ; python tools\build_names_r9.py --out content\r11\names_existing_r11.tsv
        (the judging base of the validators and name tools now holds round 13)
    S1  the player's running game: no Ice Age content (no glacial record); on load DT activates, marks the states up
        to the leading column past silently, and asks the question 2 turns later. Older saves load (no Type removed).

## What changes in the installed game

- Files: 121 new (Assets\Modules\Horizons: 7 DT files incl. zDepend_Horizons_DT_CIV4SpawnInfos.xml, 3 FD, 3 YA, 2 DX;
  4 GameText files; Python\Contrib\HzDeepTime.py, HzDeepTimeData.py, HzDeepTimeRules.py; 99 pictures under
  art\Interface\Buttons\Horizons, art\Movies\Horizons, art\Event_Images\Horizons), 9 replaced (list in C1).
- Three core patches by `tools\apply_core_patch_dt.py` (fence `horizons-deeptime`): Assets\Config\init.xml (one
  `<events module="HzDeepTime"/>` line), Python\EntryPoints\CvRandomEventInterface.py (the story / question / guard
  wrappers), Python\Contrib\HzHistory.py (the World tab; pack file of round 12, no backup - final carries it patched).
- Map script: PrivateMaps\C2C_Sol.py mapfix/v3 (sha1 f0e068244afe, 45,848 bytes) -> mapfix/v4 (sha1 fef746fb37a0,
  57,642 bytes - as installed 2026-12-06; the 6b57d4ecfc7a / 53,278 of the first draft was v4 before decisions 29 / 33
  and the warm-ring rule); v3 kept in backups\r13_map\ with r13_map.json.
- Act 0: Horizons_WA_CIV4SpawnInfos.xml (installed sha1 67d38b1ca1ae -> staged 4bc59f2cc36b): all 16 rules rescaled.
  It is round 8's file: removing round 13 does NOT put the old one back (the rescale is a repair that stays).
- Engine: unchanged (rebuilt15b) unless section E is taken. No technology, no tech-tree change.
- Decision 35: 120 names of rounds 1-12 lose their colon (": " -> " - ", 3 reworded by hand; table
  tools\colon_fix_table.tsv) in 20 installed text files, + SG's races page and KX's overview page that quote them.
  Text only - no key, Type or number: saves are not affected. Like Act 0 it STAYS when round 13 is removed.

## E. Engine rebuilt16 - a SEPARATE step after the content install (decision 36: rebuilt16 = rebuilt16-rc3)

Done 2026-12-05 late night (tools, decision 36): E2 and E3 for <V> = `rebuilt16`. `engine\dll\rebuilt16\` = DLL + PDB of
`content\r13\engine\dll\rebuilt16-rc3\` (DLL sha1 dfdc436ff5e3; NOTE_R13.txt there); `engine\dll\rebuilt16-rc3\`
REMOVED (the same bytes; the content source keeps recipe, log, scripts); `engine\dll\rebuilt16-rc1\` kept (other
bytes, f77dcc507c44). `python engine\verify_dll.py rebuilt16 content\r13\research\save_copy_r13\newest.CivBeyondSwordSave
steps=iface` -> "iface PASS exports: 1302 vs 1302 names". Left: E1, E4, E5 (after V1 of the content install).

Facts (tools, 2026-12-05 late): integrate.py knows rebuilt16 - `hz_r12.ENGINE_PREFIX` = ('rebuilt15', 'rebuilt16'),
`strata_unit.DLL_PREFIX` ends with 'rebuilt16', and `content\r13\engine\dll\<name>\` is a variant source (copied into
`engine\dll\<name>` when used). `integrate.py engine use <V>` and `install --dll <V>` write <V> into BOTH records
(`backups\r10_engine.json` and `backups\r12_engine.json`); the record's "before" stays rebuilt14, so removing round 12
Act I still puts rebuilt14 back, whichever engine is in use. `check`, `install` and `remove` work with rebuilt15b or a
rebuilt16 variant in use; an install without `--dll` keeps the variant the records name. `engine\dllswap.py` warns about
AUTOMATE_PERFORM only when the DLL's own bytes lack that name (rebuilt6 and later carry it). Sandbox proof:
`python tools\r13proof\prove_engine_r13.py <work dir> [<variant>]` (log `tools\r13proof\prove_engine_r13.out.txt`).

<V> below = the final variant's folder name as r13-eng delivers it (e.g. `rebuilt16`); its DLL and PDB sit in
`content\r13\engine\dll\<V>\` (ENGINE_BUILD_R16.md names the sha1).

    E1  no game running; python tools\integrate.py engine status   -> "engine unit: in use rebuilt15b ..."
    E2  robocopy content\r13\engine\dll\<V> engine\dll\<V> CvGameCoreDLL.dll CvGameCoreDLL.pdb
        Only ONE folder under engine\dll may hold the same bytes: dllswap names a DLL by its sha1 (round 12 Stage H's
        trap, INSTALL_R12.md). engine\dll\rebuilt16-rc1 is there now (bench Stage R); if an rc folder there holds <V>'s
        bytes (e.g. rebuilt16-rc2 = rebuilt16), name that folder as <V> or have its owner remove it first.
    E3  python engine\verify_dll.py <V> <a save copy> steps=iface        -> "iface PASS exports 1302 vs 1302"
    E4  python tools\integrate.py engine use <V>
            -> "in use now: <V> (... sha1 <first 12 of ENGINE_BUILD_R16.md's sha1>)"
            -> "engine unit: round-12 Act I record now names <V> (the DLL before Act I stays rebuilt14)"; no WARNING line
    E5  python tools\integrate.py check            -> exit 0; "Act I engine record: before rebuilt14, Act I uses <V>"
    E6  the way back: python tools\integrate.py engine use rebuilt15b       (both records follow)
    With round 13's own install: use --dll <V> in place of --dll rebuilt15b in A1, C1, I1 and V1 - the same files are
    installed, the engine step records <V>. Saves move freely between rebuilt15b and rebuilt16 (no save-format change,
    ENGINE_BUILD_R16.md 4). Never run E4 while the bench's game runs (integrate refuses: "close the game first").

## R. Removal (game closed, from `<mod>\HorizonsDev`)

    Act II alone      python tools\integrate.py remove YA
    the guide alone   python tools\integrate.py remove DX
    the map alone     python tools\integrate.py remove DM
                      right: "map script: PrivateMaps\C2C_Sol.py back (mapfix/v3, sha1 f0e068244afe) VERIFIED
                             byte-identical to before round 13"; DT stays (Act II keeps working on any map)
    everything        python tools\integrate.py remove DT DM FD DX YA
                      right: the core patches DT reverted ("horizons-deeptime" blocks removed from the three files),
                             the map v3 back VERIFIED, "removed N files of batches ...", the save NOTE; exit 0
    refused (nothing changed): DT while FD, DX, YA or DM stays (DT goes last; any order on one command line is sorted
    NC YA FD DX DM DT); any batch of round 12 or earlier while round 13 is in.
    X1  python tools\integrate.py check --deep with HZ_FINAL_ROOT=backups\final_r12_before_r13_<hhmm>  -> exit 0
        (decision 35's 21 text files then read "CHANGE" against that old final - expected: they stay)
    X2  python tools\fingerprint.py take tools\fp_after_remove_r13.json --art ;
        python tools\fingerprint.py diff tools\fingerprint_before_install_r13.json tools\fp_after_remove_r13.json
        -> only Horizons_WA_CIV4SpawnInfos.xml changed (Act 0 stays) and decision 35's 21 text files (the 20 of
           C1 + SG), plus whatever the earlier rounds' re-home files of C1 became; the shared art defines and the
           map script as before. (Sandbox proof with the fix: prove_r13.py ALL PASS 39 - the text files are among
           "earlier rounds' files this final changes (they stay)".)
    X3  the names with the colon back (only if wanted): python tools\colon_fix.py apply --undo (staged sources and
        the generators back, verified against tools\colon_fix_manifest.json), then A1 and I1 again (or, with round 13
        removed, an assembly with --no-r13 and install); python tools\colon_fix.py status -> "the game: 120 old".
        Before that, the guard (validate_r13.py --colon-all, an assembly step) must be taken out, else A1 stops.
    Saves made while round 13 was installed hold round-13 Types and cannot be loaded after the removal of DT, FD or
    YA (integrate prints SAVE_NOTE_R13); a game started on an Ice Age map needs DT. Saves from before and new games
    are fine.

## Log

(installer: date, who, each step with its exit code and the "right" lines seen; anything unexpected and what was done)

2026-12-06 00:00-01:00, tools agent - the read-only part and the preparation (the game NOT changed):
- P0: decision 37 built (FD MIN_POP 1 in T0-T5, DT's STORY_REQ regenerated; R13_TOOLS.md K); validate_r13 ERRORS 0 /
  WARNINGS 34; prove_r13.py ALL PASS 40 (C:\Users\jeffr\HorizonsStore\r13_d37); test_dt.py py3 0 of 504, py2.4 1 of
  501 = the idle timing check only (PC noise, R13_TOOLS.md K).
- P1 no Civ4BeyondSword.exe. P2 "no test install in place". P3 exit 0, files 6648 {'same': 6648}, "map script: same
  (live: mapfix/v3; final/: mapfix/v3)". P4 "in use: rebuilt15b (... sha1 6e189f3f0a7f)"; engine status record
  rebuilt15b. P5 DT DM FD DX YA staged True, NC False, map v4 present. P6: the player's newest save is still
  "jeffr July 1, BC-4580" (2026-12-04 15:11, sha1 a86dada15ba7 = the copy in research\save_copy_r13); frontier.txt:
  turn 1887, "highest known col 32; full through col 29" -> 32 <= 34, go. P7 = the validation above. P8 "= WA's
  SPAWN_HZ_WOOLLY_RHINOCEROS SPAWN_HZ_IRISH_ELK + TERRAIN_HZ_SHELF". P9 167 GB free. P10 "99 requested pictures; 99
  already in art/prod, 0 to copy, 0 not painted yet".
- F1 tools\fingerprint_before_install_r13.json taken 00:12: 9245 files (--art).
- K1 backups\final_r12_before_r13_0006 (byte-identical to final\ before A1: diff -rq empty).
- N1 colon_fix status: 120 rows (3 by hand), applied; staged 0 old / 120 new; generators new; final 120 old; game 120
  old. validate_r13 --colon-all ERRORS 0.
- A1 python tools\assemble.py --no-pack-models --dll rebuilt15b --r13-acts=I,II: exit 0 (log
  content\r13\A1_assemble.log): "=== round 13: acts I,II - staged and wanted: DT DM FD DX YA (map v4)", guide "2
  pages, 8 hints", R13-COLON 0, "assembly complete", staging put back; no FAILED, no "changed DURING".
- C1 python tools\integrate.py check --dll rebuilt15b: exit 0 (log content\r13\C1_check.log): files 6769 {'same':
  6623, 'CHANGE': 25, 'new': 121} = the paper's counts (decision 37 changes only files that are "new" anyway); the 25
  "will replace:" lines exactly the paper's list; "map script: CHANGE (live: mapfix/v3; final/: mapfix/v4)"; round 13
  act I final/ DT DM FD DX, act II YA, installed -; "DT (apply_core_patch_dt.py check): ok". colon_fix status: final/
  0 old / 120 new. final\'s FD triggers: 24 x iMinPopulation 1.

2026-12-06 01:09-01:28, tools agent, on the lead's GO - THE INSTALL (logs content\r13\<step>_*.log):
- before I1: no Civ4BeyondSword.exe, test_stage "no test install in place"; HorizonsDev hidden (attrib H).
- I1 01:09:44-01:10:53 python tools\integrate.py install --dll rebuilt15b: exit 0. "installed 146 files (0 mod files
  replaced with backup, 25 pack files refreshed)"; "map script before round 13 kept: mapfix/v3 (sha1 f0e068244afe) ->
  ...\backups\r13_map"; "map script: C2C_Sol.py installed (CHANGE, backup C2C_Sol.py.pre-horizons.bak)"; "core patch DT
  (apply_core_patch_dt.py): CvRandomEventInterface.py: patched (existing backup kept); init.xml: patched (existing
  backup kept); HzHistory.py: already applied"; "verified: all 6769 files of final/Assets are installed byte for
  byte"; "verified: tech unit whole - installed: 944 core technologies + 540". Two wordings differ from the "right"
  lines above, both as in the sandbox proof (prove_r13.py's first install printed the same): the head line "round 13:
  final/ carries DT DM FD DX YA (acts I,II); installed now: -" is the state BEFORE the copy (I2 prints "installed now:
  DT DM FD DX YA"), and HzHistory.py says "already applied" because final\ carries it patched (see "What changes").
- V1 01:11:12 check --deep --dll rebuilt15b: exit 0; files 6769 {'same': 6769} (byte for byte); "map script: same
  (live: mapfix/v4; final/: mapfix/v4); kept before round 13: mapfix/v3"; act I installed DT DM FD DX, act II YA; "DT
  (apply_core_patch_dt.py check): ok"; no "!!!" line.
- I2 01:11:42: "installed 0 files (0 mod files replaced with backup, 0 pack files refreshed)"; "installed now: DT DM
  FD DX YA".
- N2: colon_fix status "final/: 0 old, 120 new", "the game: 0 old, 120 new".
- B1 01:12:48: build_refs_r11.py exit 0 (tools\hz_refs_r11_installed.json); build_names_r9.py exit 0
  (content\r11\names_existing_r11.tsv, 24,883 rows, Horizons module rows 7,619).
- Removal check, dry run in a SANDBOX copy of the installed game (C:\Users\jeffr\HorizonsStore\r13_remove_dry; sbx12
  make + backups\r13_map copied in as backups_r13_map): check = 6769 same; remove DT DM FD DX YA exit 0 ("DT blocks
  removed" x3, "map script: PrivateMaps\C2C_Sol.py back (mapfix/v3, sha1 f0e068244afe) VERIFIED byte-identical to
  before round 13", "removed 19 files of batches DT DM FD DX YA, 42 art-define entries, 99 pictures", the save NOTE);
  X1 with HZ_FINAL_ROOT=backups\final_r12_before_r13_0006: exit 0, files 6648 {'same': 6626, 'CHANGE': 22} = WA's
  spawn file + decision 35's 21 text files (they stay, as written in R); X2 against the game's
  fingerprint_before_install_r13.json: changed 22 = the same 22 (added / removed lines = the sandbox's narrower copy
  scope, e.g. PrivateMaps\Multimaps). Engine way back in the same sandbox: engine use rebuilt16 -> dfdc436ff5e3,
  engine use rebuilt15b -> 6e189f3f0a7f, records follow.
- S1: OWED - the bench's smoke on the installed game (the lead's order), not done by tools.
- E1 01:24 engine status "in use rebuilt15b (sha1 6e189f3f0a7f)"; E2 / E3 done before (above). E4 01:24:18
  python tools\integrate.py engine use rebuilt16: exit 0, "in use now: rebuilt16 (10457088 bytes, sha1 dfdc436ff5e3)",
  "engine unit: round-12 Act I record now names rebuilt16 (the DLL before Act I stays rebuilt14)", no WARNING.
  E5 check: exit 0, files 6769 same, "Act I engine record: before rebuilt14, Act I uses rebuilt16", "round 10 uses
  rebuilt16"; backups\r12_engine.json dll rebuilt16 (before rebuilt14), backups\r10_engine.json dll rebuilt16 (before
  rebuilt7g). dllswap status "in use: rebuilt16 (... dfdc436ff5e3)".
- AFTER 01:27:49: tools\fingerprint_after_install_r13.json (9,366 files, --art); diff against before
  (content\r13\fp_install_diff.txt): added 121, changed 30 = C1's 25 + init.xml + CvRandomEventInterface.py (DT's
  blocks) + CvGameCoreDLL.dll / .pdb (rebuilt16) + PrivateMaps\C2C_Sol.py (v3 -> v4, 57,642 bytes, sha1 fef746fb37a0);
  removed 0; 2 touched with the same bytes (HzAtlas.py, HzTapestry.py). The player's saves were not read or written
  (the frontier read a COPY made 2026-12-05).
- In the game now: Horizons rounds 1-13 (Acts I + II of round 13: DT DM FD DX YA), map mapfix/v4, engine rebuilt16
  (dfdc436ff5e3). Catalogue NOT rebuilt; round 13 NOT closed (bench smoke first).

ROUND 13 CLOSED: 2026-12-06 02:00 local. Installed = Acts I + II (batches DT DM FD DX YA; C2C_Sol map script v4, sha1 fef746fb37a0; DT patches in init.xml / HzHistory.py / CvRandomEventInterface.py) + CF (120 names of rounds 1-12 with " - " for ": ", 21 text files); Act III deferred (batch code NC reserved, decision 28). Engine = rebuilt16 (rc3, sha1 dfdc436ff5e3; rivals patch R1-R4), recorded by integrate. Tech generation: UNCHANGED from round 12 (no tech added, moved or re-priced; cut-off column still 34, the player's save knows column 32). Tools changed this round: assemble.py (`--r13-acts`, colon check on every assembly, DX as own output), validate_r13.py (rule R13-COLON, `--colon-all`), integrate.py + hz_r12.ENGINE_PREFIX (accepts rebuilt16), engine\dllswap.py (reads DLL bytes), test_stage.py (stage CF), new colon_fix.py / gen_dx.py / r13_shelf_spawns.py / r13proof\*, generators gen_og.py gen_kx.py gen_sg.py gen_ag.py (titles with a dash), catalogue builders in content\r11\catalog_wip (build_r13.py, build_data.py regex). Game, bench and tools are FREE. Open items: all pictures / look-and-feel OWED (no foreground session approved); decision-30 land road never seen in a game; Maya / Netherlands / Tibet / Mongolia still do not expand (settler waiting inside its city gets no escort; escort churn) - next engine build; weak art lists art\out\r13_*\WEAK.md; test_dt.py's 3 ms idle-timing check is flaky under load in Python 2.4. Catalogue: https://claude.ai/artifact/6hJVfmheQRCHLB2ss3zZiY (new private artifact; the round-12 link was not reachable from this session).

PATCH 13.1 INSTALLED 2026-12-06 15:39 by r14-tools (round 14 decisions 44 / 46; adopted by the round-14 coordinator): the five files of PATCH_13_1_HANDOVER.md + the regenerated DX guide text (overlay key "magenta"), tools gen_dx.py / assemble.py patched (backups *.bak_p131); Log, sha1s and take-back steps in content\r14\INSTALL_R14.md, section "Log - patch 13.1".
