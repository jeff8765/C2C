# Round 14 "Cavalcade" - the installer's paper (r14-tools, Stage B proper, started 2026-12-06 02:20)

`<mod>` = the Caveman2Cosmos folder, `HZ` = `<mod>\HorizonsDev`, `R14` = `HZ\content\r14`, `T` = `R14\tools`.
Nothing of round 14 is installed into the live game until the coordinator says so in `DECISIONS_R14.md`. Every
step below was run WITHOUT the game (no game process, the bench not used, `<mod>\Assets`, `PrivateMaps` and
`My Games` not written - fingerprint proof in section 6).

## 1. What round 14 is, for the tools

- ONE install unit (DECISIONS_R14 15): the 41 content batches of `R14\BATCHES_R14.tsv` (26 thread batches JD..NX,
  infill ZI-ZN, wonders ZP-ZU, civics ZV ZW ZX) + the round-14 tech unit. Reserved codes GA ZH ZO ZY are
  registered (never reused) but never staged. No Python, no core patch of its own, no DLL, no map, no units /
  events / projects. Registry for the shared tools: `HZ\tools\hz_r14.py` (`UNIT`, `staged()`, `lacking()`,
  `mirror_problems()`, `cost_rows()`, `patch_cost_view()`).
- The tech unit is the FIFTH generation: `R14\weave\out` (652 pack techs = round 12's 540 unchanged but x_new and
  35 amended AND lists + round 14's 112). It replaces the installed round-12 unit under the same file names; the
  installed round-12 unit is ARCHIVED in `HZ\tools\tech_units\r12` (`HZ\tools\archive_r12_unit_r14.py`, made
  2026-12-06 02:29, proofs 1-3 ok: module = `content\r12\weave\out`, patch reproduces the live core file,
  fingerprint_after_install_r13 =).
- Decision 36: the weave freezes rounds 7-12 (River Basin Planning keeps Perennial Irrigation); the Watch House fold
  is DROPPED (no XR change, no `content\balance\replace` change); the Language ladder row is applied.

## 2. Staging: the mirror

Every round-14 generator finds the round's tools by its own position, so the authors' tree stays
`R14\staging\<B>` (THE source: generators and reviewers run there). `HZ\staging\<B>` is a byte-exact MIRROR plus
one file `MIRROR_R14.txt`, made by

    python -B content\r14\tools\sync_staging_r14.py sync        (check: exit 1 when any of the 41 differs)

The shared tools read the mirror as for every earlier round; `assemble.py` and `integrate.py gather` refuse while it
is stale; `test_stage.py` too. After ANY change to a batch: run its generator in `R14\staging\<B>`, then `sync`.
Proof (2026-12-06 02:20): `T\round_run_r14.py --skip-gen` with the mirror present = the Stage B prep baselines
(validator per batch and as one unit ERRORS 0 / WARNINGS 6; names, verifiers, cost unchanged; only the order of
equal-score near-name lines differs in 11 names logs).

## 3. Shared tools changed (each has a `.bak_r14` copy beside it; the patch scripts in `T\` are the record)

| file | change | patch script |
|---|---|---|
| `tools\hz_r14.py` | NEW: registry, unit, mirror check, cost view | - |
| `tools\integrate.py` | `R14_BATCHES` / `R14_UNIT` after round 13; `staged()`, `no_r14()`, `r14_wanted()`, `r14_installed()`; `unit_round_for` -> 14; gather: whole unit or nothing, on the whole round 13, mirror current; install: refusals (unit whole, round 13 installed, r12 archive whole); remove: round 14 first and as one unit, swap target `r12` (`tools\tech_units\r12`), SAVE_NOTE_R14, the after-check; check: final generation `r14` | `patch_integrate_r14.py`, `patch_integrate_r14b.py` |
| `tools\core_units.py` | `R14_WEAVE_OUT`, `R12_UNIT`, `weave_out(rnd=14)`, `unit_round` -> `r12` / `r14`, `check --r14` | inline (see `.bak_r14`) |
| `tools\archive_r12_unit_r14.py` | NEW (copy of `archive_r11_unit_r12.py`) | `make_archiver_r14.py` |
| `tools\assemble.py` | `--no-r14`; round 14's weave (emit + verify) instead of round 12's; the unit validated together by `R14\tools\validate_r14.py`; mirror check; `--no-r14` to gather / pack | `patch_assemble_r14.py` |
| `tools\test_stage.py` | round-14 stage: whole unit (`--r14-unit`), mirror, round 13 installed, r12 archive; the r14 unit SWAPPED for the installed r12 one; pictures packed; remove verifies against `tech_units\r12` | `patch_test_stage_r14.py` |
| `tools\validate_r11.py` | `new_grid()` reads `R14\weave\grid_after.tsv`; `global_techs()` also reads `R14\weave\out`; ladder rung 15 = `CIVIC_HZ_LANGUAGE_REVITALIZATION` (5b, decision 36.3) | inline |
| `tools\build_refs_r11.py` | `hz_r14.patch_cost_view` (adds round-14 cost rows only once they are LIVE) | inline |
| `art\build_art.py` | `R14_BATCHES` (= `hz_r14.UNIT`), `--r14` for status / render / promote, `--no-r14`, tables also in `_work`, TECH_PLAN_R14 techs, pack carries round 14 only when final/ does | `patch_build_art_r14.py` |

## 4. The weave, generation r14 (`R14\weave`, made by `T\make_weave_r14.py` from `content\r12\weave`)

- Copy of round 12's weave tools (no `out`, regress, caches, pictures) + `r12_frozen\` (round 12's installed plan
  `TECH_PLAN_R12.tsv` sha256 29a9f4d9... = the live patch's `plan_sha256`, its columns, core patch list, pruned /
  deviations / amendments) + the planner's `weave_build.py` and `r14_rows.py` + a GENERATION R14 block in
  `weave_conf.py` (`FROZEN_ROUNDS = (7, 8, 11, 12)`, `CURRENT_ROUND = 14`, `CUTOFF_COL = 39`, `R7_AMEND_ROUNDS =
  (12, 14)`, plan `R14\TECH_PLAN_R14.tsv`). One change in the copy of `techweave.py`: a round-7 row's amendment
  check accepts AND Types appended by an installed amending round (12) - without it round 12's own 5 amendments
  read as freeze violations.
- Run (2026-12-06): build 0 problems, 652 techs, 51 inserted columns (7 new), 35 amendments; layout 1,596 techs,
  681 shifted, 377 with changed prerequisites (all `required_by` edges of the plan); check 0 violations
  (`weave\check_last.txt`); emit 652 techs, 681 moves, 419 lists, 0 placeholder keys (`weave\emit_last.txt`);
  verify 55 checks, 0 FAILED (`weave\verify_stdout.txt`).
- Against the Stage B prep dry run (`weave_out`): the TX file differs only in its header and River Basin Planning's
  `<AndPreReqs>` keeping Perennial Irrigation (decision 36.1); the plan differs in round 12 -> 14 on the 112 new rows,
  5 `required_by` bookkeeping fields of frozen rows and that 1 AND.
- Independent check (`T\weave_dryrun_check_r14.py`, its own reader, no weave code; `_stageb\independent_r14.txt`):
  1,476 of 1,476 technologies reachable (fixpoint from the start techs), 112 of 112 round-14 ones, none before live
  column 40, arrow spans 1: 159 / 2: 4 / 3: 1 (max 3), 73 ANDs and 24 ORs of the plan carried over: 0 findings.
- Grid / cost / bGlobal / R11-LANG: `validate_r11.new_grid()` reads `weave\grid_after.tsv`, the cost view adds
  round-14 rows once the TX module names them, bGlobal techs read from `weave\out`; the Language ladder row (5b)
  holds `CIVIC_HZ_LANGUAGE_REVITALIZATION`. `R14\tools\validate_r14.py` on the 41 as one unit: ERRORS 0, WARNINGS 5
  (`_stageb\validate_UNIT_after.log`; R14-LANG gone, the 5 are ladder positions moved by the new columns).

One more fix found by the sandbox proof (2026-12-06 03:05, direct edit of `tools\integrate.py`, see `.bak_r14`):
round 12's remove guard counted round-14 batches as "earlier" ones (`remove REFUSED: round 12 is installed`); it
now leaves `R14_BATCHES` out, as it left out round 13's.

## 5. Assembly, sandbox proof, test stage (2026-12-06, all without the game)

A. Assembly into `HZ\final` (log `T\_stageb\assemble_r14.log`):

    python -B tools\assemble.py --no-pack-models --dll rebuilt16 --r13-acts=I,II          -> EXIT 0

   right: "=== round 14: the unit is staged and wanted - 41 batches"; "=== round 14 weave: techweave.py verify"
   "55 checks, 0 FAILED"; "=== validate the round-14 unit (content/r14/tools/validate_r14.py, 41 batches)" ERRORS 0
   WARNINGS 5 (ZK -> ZL R11-F4, two civics iAIWeight 1, Language Revitalization's 56 / 57 commerce - all ruled in
   decisions 24 / 30); colon check "272 staged batches: 0 name texts with a colon", ERRORS 0; gather "round 14: the
   whole unit gathered (41 batches ...); mirror current", "tech unit: round 14 (content\r14\weave\out)"; pack art
   "4552 icons, 1186 splashes"; art check "art defines 4740, references 4726 ... problems 0"; balance plans 2 / 0 / 0
   values written (= round 13's assembly); "assembly complete"; no "WITH FAILURES", no "changed DURING".
   Install plan: files 7650 {'same': 6766, 'CHANGE': 3, 'new': 881}. The 3 CHANGEs: `Horizons_TX_CIV4TechInfos.xml`
   (the r14 unit), the shared generated `Horizons_CIV4ArtDefines_Building.xml` (+510 entries) and `_Movie.xml`
   (+126 splashes). The 881 new = 41 module files + 41 text files + 799 pictures. Any other CHANGE: STOP.
   "generation installed: r12; final/ carries: r14"; tech unit preflight 652 pack techs, 577 core techs require them.
B. `final\` validates (read-only checks of the assembled tree):
   - `final\weave` and final's TX = `R14\weave\out` byte for byte; the independent weave check on `final\weave`
     (`HZ_R14_WEAVE_CHECK_OUT`, `_stageb\independent_final_r14.txt`): reachability fixpoint 1,476 / 1,476, 112 / 112
     round-14 techs, arrows max span 3, 0 findings.
   - `T\final_refs_r14.py` (`_stageb\final_refs_r14.txt`): the 82 round-14 files in final against core + other modules
     + final's Horizons: 2,635 Type references, 1,691 text keys, 636 art-define uses resolve; no round-14 Type
     defined twice; 112 / 112 round-14 techs in final's TX, lowest iGridX 46 (live column 40): 0 findings.
   - `T\final_art_r14.py` (`_stageb\final_art_r14.txt`): 510 buildings (100 World Wonders, 26 capstones), 51 civics,
     112 techs - every button file present (673, all painted pictures of `art\prod`, 0 stand-ins), 126 of 126
     wonders / capstones with a splash whose movie file exists: 0 findings.
   - Load order: round 14 adds only plain `Horizons_<B>_*` files to the registered Horizons module (no zDepend file,
     no MLF change, no schema tag); cross-file references are delayed-resolution tags (validated per batch and as one
     unit by validate_r14).
C. Sandbox proof `T\prove_r14.py C:\Users\jeffr\HorizonsStore\r14_proof` (copy of the game by
   `tools\proofs_r12\sbx12.py make`: rounds 1-13 installed, unit r12; log `r14_proof\prove_r14.out.txt`):
   ALL PASS (20 checks) - check; install exit 0 ("verified: all 7650 files ... byte for byte", "tech unit whole -
   944 core + 652"); unit r14 installed; all 82 module / text files; check --deep exit 0 without "!!!"; install
   again = 0 files; remove ZK alone REFUSED (ONE unit); remove DX (round 13) REFUSED while round 14 is installed;
   remove the 41 exit 0 (82 files, 636 art-define entries, 799 pictures; the archived r12 unit back, VERIFIED);
   sandbox fingerprint after install + remove = the start (0 / 0 / 0 of 7,243 files); test_stage install
   --r14-unit exit 0 (883 files: 799 painted pictures, 0 stand-ins; 510 + 126 art defines; unit r14 swapped in),
   status, remove exit 0 ("= the archived round-12 unit in tools/tech_units/r12: VERIFIED", core file
   byte-identical) -> 0 / 0 / 0. (Run 1 failed on the integrate guard fixed above; run 2 on a fresh sandbox.)
D. The test stage for a bench agent (the ONE agent that owns the game; the game CLOSED while staging):

       python tools\test_stage.py install --r14-unit       (= the 41 codes; refuses a part, a stale mirror, a game
                                                            without round 13, a damaged tools\tech_units\r12)
       python tools\test_stage.py status
       python tools\test_stage.py remove                   (always, before anything else is installed)

   No DLL, map or Python change; engine stays rebuilt16.

## 6. Fingerprints (`T\fp_r14.py`; `T\_stageb\fp\before_stageb.json` 02:20, `after_stageb.json` 03:15, `diff_stageb.txt`)

17 changed, 3,078 added, 0 removed (of 142,838 / 145,916). The LIVE game (`<mod>\Assets`, `PrivateMaps`, size and
time of 9,366 files) shows NO difference. Every file of rounds 1-13 in `HZ\staging` and `HZ\final` is byte-identical
except the three shared generated files of the install plan (TX module, building and movie art defines - round 14
appends; round 13's entries inside are unchanged) and `final\weave` (now the r14 unit). Added: the mirror
`staging\<41>` (+ MIRROR_R14.txt), final's 82 files + 799 pictures, 799 painted masters in `art\prod`, the archive
`tools\tech_units\r12`, `tools\hz_r14.py`, `tools\archive_r12_unit_r14.py`, the `.bak_r14` copies, the assembly's own
records (`backups\assemble_staging_undone\20261206_024751`: the 8 generated staging files of KX KZ PH SG WN that every
assembly puts back after it ran).
Changed besides: the 7 patched tools (section 3), `art\prod\manifest.json` (promote --r14), last-run records
`content\r7\weave\verify_last.txt`, `backups\assemble_staging_restore.log`, `tools\rehome_model.cache.json`.

## 7. Install (ONLY when the coordinator says so in DECISIONS_R14) and remove

Game closed, no test stage in place (`python tools\test_stage.py status` -> nothing installed), no bench run.

    P1  python -B content\r14\tools\sync_staging_r14.py check        -> "41 batches, 0 differ"
    A1  python tools\assemble.py --no-pack-models --dll rebuilt16 --r13-acts=I,II
        right: as section 5A (the same counts; a new date in the assembly records only)
    C1  python tools\integrate.py check --dll rebuilt16
        right: files 7650 {'same': 6766, 'CHANGE': 3, 'new': 881}, the 3 CHANGEs of 5A; "generation installed: r12;
               final/ carries: r14"; tech unit preflight ok. Anything else: STOP and report.
    I1  python tools\integrate.py install --dll rebuilt16
        right: "verified: all 7650 files of final/Assets are installed byte for byte", "tech unit whole - installed:
               944 core technologies + 652 in Horizons_TX_CIV4TechInfos.xml". Interrupted: the same command again.
    V1  python tools\integrate.py check --deep --dll rebuilt16     -> exit 0, every file "same", no "!!!"
    I2  python tools\integrate.py install --dll rebuilt16          -> "installed 0 files"
    B1  python tools\build_refs_r11.py ; python tools\build_names_r9.py --out content\r11\names_existing_r11.tsv
        (the judging base now holds round 14; hz_r14.patch_cost_view adds the 112 cost rows once TX names them)
    S1  the player's saves are never touched. Round 14 removes no Type; 73 AND prerequisites are added to installed
        technologies (the plan's `required_by` edges, decision 36.1). A bench agent loads a COPY of the player's save before anyone says
        the running game carries on.

Remove (proven in the sandbox, 5C):

    python tools\integrate.py remove JD JM JV JT JL JI JP JF JY JQ JH JO JE JN JU JS NP NM NX JR JG NF NH NL NK NR ZI ZJ ZK ZL ZM ZN ZP ZQ ZR ZS ZT ZU ZV ZW ZX
    python tools\integrate.py check --deep --dll rebuilt16

-> 82 files, 636 art-define entries and 799 pictures go; the archived round-12 unit (`tools\tech_units\r12`) comes
back VERIFIED. No other round's file changes (decision 36.2: no XR step). Saves made with round 14 do not load after
it. Undo of the tools: the `.bak_r14` copies (section 3) and `assemble.py --no-r14`.

STAGE B PROPER DONE: 2026-12-06 03:20 (r14-tools). Proven without the game: weave r14 (0 violations, 55 verify
checks, independent check 0 findings), assembly EXIT 0, final validated (refs / art / weave: 0 findings), sandbox
install / remove / test stage ALL PASS (20), fingerprint diff as section 6. NOT installed; the test stage is READY
for one bench agent (5D). Open for the bench: load, Xml_MissingTypes.log, the tech screen's new columns, the
pictures, a copy of the player's save.

## Log - the install (decision 38, r14-tools, 2026-12-06)

- 05:40 before: no `Civ4BeyondSword.exe` running; `test_stage.py status` -> "No test install in place"; `dllswap.py
  status` -> in use rebuilt16 (sha1 dfdc436ff5e3); `integrate.py check --dll rebuilt16` exit 0, files 7650 {'same':
  6766, 'CHANGE': 3, 'new': 881}, "generation installed: r12; final/ carries: r14", tech unit preflight ok
  (`T\_stageb\inst_pre_check.txt`); fingerprint `T\_stageb\fp\before_install.json` (145,916 files). C: 163 GB free.
- P1 `sync_staging_r14.py check` exit 0: "check: 41 batches, 0 differ".
- A1 05:41-06:04 `assemble.py --no-pack-models --dll rebuilt16 --r13-acts=I,II` exit 0, "assembly complete", staging put
  back (8 paths); the log (`T\_stageb\inst_A1.log`) equals Stage B's `assemble_r14.log` line for line but one: "DXT
  pictures: 0 compressed, 1810 taken from the cache" (Stage B compressed the 126 splashes; now cached).
- C1 `integrate.py check --dll rebuilt16` exit 0, identical to the pre-check: files 7650 {'same': 6766, 'CHANGE': 3,
  'new': 881}; "generation installed: r12; final/ carries: r14"; tech unit preflight ok. The 3 CHANGEs (by size, live ->
  final): Horizons_CIV4ArtDefines_Building.xml 701,768 -> 854,084, Horizons_CIV4ArtDefines_Movie.xml 156,138 -> 175,108,
  Horizons_TX_CIV4TechInfos.xml 575,642 -> 697,620 - the three of 5A, nothing else.
- I1 06:05-06:06 `integrate.py install --dll rebuilt16` exit 0: "installed 884 files (0 mod files replaced with backup,
  3 pack files refreshed)" (= 881 new + the 3 CHANGEs); "verified: all 7650 files of final/Assets are installed byte
  for byte ..."; "verified: tech unit whole - installed: 944 core technologies + 652 in Horizons_TX_CIV4TechInfos.xml;
  every prerequisite resolves; core file patched (backup present)" (`T\_stageb\inst_I1.txt`).
- V1 `integrate.py check --deep --dll rebuilt16` exit 0: files 7650 {'same': 7650} (every byte), no "!!!";
  "generation installed: r14; final/ carries: r14".
- I2 `integrate.py install --dll rebuilt16` exit 0: "installed 0 files (0 mod files replaced with backup, 0 pack files
  refreshed)", both "verified" lines again.
- B1 `build_refs_r11.py` exit 0 (`tools\hz_refs_r11_installed.json`: 1,596 technologies, TECH_HZ_STANDARD_MEASURES in
  it); `build_names_r9.py --out content\r11\names_existing_r11.tsv` exit 0 (25,556 rows; round-14 names in it).
- S1 the player's saves were not opened, copied or touched; the game was never started.
- Fingerprint `after_install.json` (146,805 files) against `before_install.json` (`T\_stageb\fp\diff_install.txt`):
  live `<mod>\Assets` = 881 ADDED (41 module + 41 text + 799 pictures) and 6 CHANGED, nothing removed, PrivateMaps
  unchanged. The 6: the 3 planned CHANGEs; `Assets\XML\Technologies\CIV4TechInfos.xml` 1,135,657 -> 1,138,059 bytes =
  the tech unit's core patch taken off and applied again with round 14's core edges (decision 36.1; I1's "core file
  patched (backup present)" - part of the unit, outside final's 7650-file count, so not in the "3 + 881" plan line);
  `Assets\Python\Contrib\HzAtlas.py` and `HzTapestry.py` rewritten by the install's Python step with the SAME bytes
  (same size; equal to final's copies, whose sha1 did not change) - time stamp only. Outside the game: tool records
  (assembly restore log + 8 staging-undo backups, weave verify / emit summaries, refs, model cache).
- After: `dllswap.py status` -> rebuilt16 (sha1 dfdc436ff5e3), engine unchanged; `test_stage.py status` -> no test
  install in place; no game running; map script unchanged.
- REMOVE (the command of this section, above): NOT run live. It is proven by the sandbox proof of section 5C
  (`T\prove_r14.py`, ALL PASS 20, log `C:\Users\jeffr\HorizonsStore\r14_proof\prove_r14.out.txt`: remove exit 0, the
  archived round-12 unit back VERIFIED, deep check clean). Saves made with round 14 do not load after a remove.

ROUND 14 INSTALLED: 2026-12-06 06:06 (verified 06:12, r14-tools). Next: `r14-bench`'s live load proof (decision 38).
- E0 (decision 39, r14-tools, 2026-12-06): `tools\hz_r12.py` ENGINE_PREFIX = ('rebuilt15', 'rebuilt16', 'rebuilt17') and
  `tools\strata_unit.py` DLL_PREFIX + 'rebuilt17' (backups `*.bak_r14e17` beside them); no other code compares the engine
  name (integrate / test_stage use these two prefixes; `engine\dllswap.py` decides by the DLL's own strings; the bench
  tools name rebuilt16 only in a comment - the BENCH BRIEF's restore line "dllswap status = rebuilt16" becomes rebuilt17
  after E4). Proofs: `integrate.py check` on the live game (rebuilt16) exit 0 (`T\_stageb\e17_check_live.txt`);
  `T\dryrun_engine17.py` ALL PASS (9): both prefixes take rebuilt16 + rebuilt17 and nothing else, the variant is
  present in engine\dll, it knows AUTOMATE_PERFORM, the Act I preflight with --dll rebuilt17 passes, `engine use
  rebuilt17` would not be refused, and `check` with rebuilt17 in use (records as E4 leaves them, in memory) exit 0
  (`T\_stageb\e17_check_dryrun.txt`). Note: a bare dllswap to rebuilt17 WITHOUT `integrate.py engine use` makes check
  fail ("the round-10 record says rebuilt16") - use E4. Nothing swapped; the live DLL is still rebuilt16.

## Log - patch 13.1 (round 14 decisions 44 / 46, r14-tools, 2026-12-06)

Round 13's five staged files (hand-over `PATCH_13_1_HANDOVER.md`) plus DX's guide text regenerated from them; engine
rebuilt18. Scripts and logs: `content\r15\tools\_stageb\p131\` (`run_p131.py`, `live_*.log`, `sbx_*.log`);
tool patches `content\r15\tools\_stageb\patches\patch_assemble_p131.py`, `patch_gen_dx_p131.py`.
- Dry run 13:25-15:16 (sandbox = copy of the game + HorizonsDev mirrored from live, `p131\sbx_refresh.py`): staging
  differs from the pre-13.1 copy in exactly the 5 payload files (+ gen_dt.py, gen_wa.py, round 13's _work notes /
  tests / backups). Unpatched tools fail twice: `validate_r14` judges round 14's own installed civics as LIVE (51 x
  R14-CIVIC) - every re-assembly since 06:06 stops there; gen_dx: "overlay colour COLOR_MAGENTA has no word" (13.1
  paints freeze / sea ice forming magenta, was white). With both tool patches: 6 files change (the 5 + DX GameText:
  overlay key white -> magenta, the Living / Gentle / Still texts follow 13.1's new data). Decision 46 adopted it.
- 15:18 before: no `Civ4BeyondSword.exe` (checked before every live step); `test_stage.py status` -> no test install;
  `dllswap.py status` -> rebuilt18 (436ee9b6258d); staged sha1s = the hand-over's; live sha1s = the hand-over's
  "before"; `validate_r13.py staging\DT staging\DM staging\FD staging\DX staging\YA` ERRORS 0 / WARNINGS 34 (= round
  13's own P7), `--colon-all` ERRORS 0.
- P1 15:18 `patch_assemble_p131.py apply --go-p131` (tools\assemble.py 7787faaf8b0b -> d33783bd169a, backup
  `assemble.py.bak_p131`); `patch_gen_dx_p131.py apply --go-p131` (tools\gen_dx.py bb4d501c698f -> a844d72a24cc,
  backup `gen_dx.py.bak_p131`); both compile; byte-equal to the dry run's tools.
- F0 fingerprints `content\r14\tools\_stageb\fp\before_p131.json` (fp_r14 method, as the benches use) and
  `p131\fp\live_before.json` (tools\fingerprint.py --art).
- A1 15:25-15:37 `assemble.py --no-pack-models --dll rebuilt18 --r13-acts=I,II` exit 0 (743 s); no "changed DURING"
  line; rounds 9-14 validated at their own install (round 14 by the new skip); "assembly complete".
- C1 `integrate.py check --dll rebuilt18` exit 0: files 7650 {'same': 7644, 'CHANGE': 6}; "generation installed: r14;
  final/ carries: r14"; tech unit preflight ok. final vs live: exactly the six, final's sha1s = the dry run's.
- I1 15:39 `integrate.py install --dll rebuilt18` exit 0: "installed 6 files (0 mod files replaced with backup, 6 pack
  files refreshed)", both "verified" lines. V1 `check --deep --dll rebuilt18` exit 0: files 7650 {'same': 7650}, no
  "!!!". I2 `install` again: "installed 0 files".
- After (`p131\live_diff.log`, sha level): added 0, removed 0, changed 6, touched 2 (HzAtlas.py, HzTapestry.py: same
  bytes, new time - as at round 14's install):

  | live file | before | after |
  |---|---|---|
  | Assets\Python\Contrib\HzDeepTime.py | eb2f03bfc0f3 | 1862100bcc92 |
  | Assets\Python\Contrib\HzDeepTimeData.py | c9a5a9cb2995 | 80d67a526959 |
  | Assets\Python\Contrib\HzDeepTimeRules.py | 1f6cf5f34d14 | f629e620f8ee |
  | Assets\XML\GameText\Modules\Horizons\Horizons_DT_CIV4GameText.xml | b12f1c8272ab | 6c8c87a0c9b1 |
  | Assets\Modules\Horizons\Horizons_WA_CIV4UnitInfos.xml | ccd6ef78159f | e5ffbdbf6bac |
  | Assets\XML\GameText\Modules\Horizons\Horizons_DX_CIV4GameText.xml | e080b3be5225 | 50342ac22789 |

- py24: `p131\py24_dt_import.py` (game's python24.dll) on the live game: HzDeepTimeData, HzDeepTime, HzDeepTimeRules
  import; each = its staged copy; the World tab registration in place - 7 checks, 0 failed. INCIDENT: Python 2.4 wrote
  HzDeepTime.pyc, HzDeepTimeData.pyc, HzDeepTimeRules.pyc beside them (15:43:05); deleted at once (no other .pyc under
  Assets); both py24 scripts now remove the .pyc they create (proved on the sandbox: "none left behind").
- REFERENCE for the benches: `content\r14\tools\_stageb\fp\after_patch_13_1.json` (fp_r14, 146,956 entries, taken after
  the .pyc deletion, carries the rebuilt18 DLL). Against `before_p131.json`, live: 8 CHANGED (the six + the two
  same-byte rewrites, fp_r14 compares size and time), 0 added, 0 removed; PrivateMaps unchanged
  (`fp\diff_patch_13_1.txt`; the rest = HorizonsDev records: final\, staging-undo backups, r11_state).
- Saves: no type added or removed; the player's saves were not touched; the game was never started.
- TAKE BACK (not run; game closed): the six previous copies are kept in `content\r14\tools\_stageb\p131_prev\<live
  path>` (sha1s = "before" above). (1) Copy the five DT / DM / WA ones over their staged files (`staging\DT\Python\
  Contrib\HzDeepTime.py`, `HzDeepTimeData.py`, `staging\DT\XML\GameText\Modules\Horizons\Horizons_DT_CIV4GameText.xml`,
  `staging\DM\Python\Contrib\HzDeepTimeRules.py`, `staging\WA\Modules\Horizons\Horizons_WA_CIV4UnitInfos.xml`);
  (2) assemble + `integrate.py install` as above (gen_dx writes "white" again from the old data; the tool patches may
  stay - both are no-ops for the old data); or, quickest, copy all six over the live paths AND over `final\Assets`, then
  `integrate.py check --deep --dll rebuilt18`. Tool patches alone: `python -B content\r15\tools\_stageb\patches\
  patch_gen_dx_p131.py revert --go-p131` (and `patch_assemble_p131.py revert --go-p131` - but every later assembly
  needs that skip while round 14 is installed). NOTE: after round 15's Stage B, final\ carries round 15 - take back
  through staging and a new assembly then.

PATCH 13.1 INSTALLED: 2026-12-06 15:39 (verified 15:46, r14-tools).

ROUND 14 CLOSED: 2026-12-06 15:50 - rounds 1-14 + patch 13.1, engine rebuilt18
