# Round 12 "Worldwright" - what the tools do for round 12, and the proofs (r12-tools)

Written as the work goes. Parts A (Skylines on the stage) and B (History on the stage): DONE 2026-12-01 evening.
Parts C (engine on the stage), D (round 12 in integrate / assemble / validators / names / re-homes) and E (sandbox
proofs of the real install path per act): sections C, D, E below. The exact command sequence per act:
`tools\INSTALL_PLAN_R12.md`.

Every changed shared tool has a `.bak_r12` copy beside it taken before the first change: `art\build_art.py`,
`tools\test_stage.py`, `integrate.py`, `assemble.py`, `core_units.py`, `strata_unit.py`, `validate_r10_layers.py`,
`validate_r11.py` (not changed in the end), `engine\dllswap.py`. New: `tools\skyline_unit.py`, `hz_r12.py`,
`apply_core_patch_jk.py`, `apply_core_patch_kp.py`, `apply_core_patch_r12.py` (KA's schema), `archive_r11_unit_r12.py`,
`r12_as_r11.py`, `validate_r12.py`, `names_r12.py`, `rehome_r12.py`, `proofs_r12\sbx12.py`, `r12proof\` (proof
scripts and logs), `tech_units\r11\` (the archived round-11 unit), `content\r12\BATCHES_R12.tsv`,
`content\r12\rehome_r12.tsv`.

**For authors and reviewers - usable now:** `python tools\validate_r12.py staging\<B> [staging\<B2> ...]` (read only;
last line "ERRORS: n  WARNINGS: m"; `--rules` lists R11-* and R12-*); `python tools\names_r12.py "<name>" | <TYPE>`;
`python tools\rehome_r12.py check`. Per-batch state: `content\r12\review\VALIDATOR_R12.md`. Painters:
`python art\build_art.py status --r12`, `render --r12` (only round 12's ids; modules `art\icons_r12_*.py` are found by
`scene_registry()` - no registration lines needed), `promote --r12 [--check]` (masters of `art\out\r12_*\<mode>\` ->
`art\prod`).

`integrate.py check` (read only, on the real game): exit 0 before part A, after A + B and after C + D; its output
gains one line only ("JK (apply_core_patch_jk.py): staged, but final/ does not carry batch JK - not applied by install").

## Batch registry (`content\r12\BATCHES_R12.tsv`, `tools\hz_r12.py`)

Columns `code act kind status note`; codes of the guide: KA KB KT KS KE KP KX (act I; no KU - the two units are inside KA, coordinator 2026-12-01), VK VL VM (act II), JK (act
III). `tools\hz_r12.py` reads it at import (fallback: the guide's list) and holds the round's install facts:
`PACK_FILES` (JK's three modules, KP's `HzWorldwright.py` - optional until written), `TOOL_PATCHES` (JK:
`tools\apply_core_patch_jk.py`), `pack_source()` (see "layout" below), `staged()`, `act_batches()`, the cut-off column
26, the engine prefix `rebuilt15`. `python tools\hz_r12.py` prints the registry and what is staged.
**integrate.py does not know round 12 yet** (part D): only `test_stage.py` reads `hz_r12` today.

**Layout decision (INSTALL_JK.md 1 asked for one):** JK stages its modules as `staging\JK\Assets\Python\Contrib\...`
and its payload in `staging\JK\_work\blocks\`. Nothing was moved: `hz_r12.pack_source()` accepts
`staging\<B>\<path>` (rounds 6-11) or `staging\<B>\Assets\<path>` and REFUSES a batch holding both (two copies drift);
`apply_core_patch_jk.py` reads its payload from `--payload`, else `final\patches\JK`, else `staging\JK\Python`, else
`staging\JK\_work\blocks`. (`staging\JK\Assets\Python\Contrib\__pycache__` is never copied: only the named pack files
are.)

## A. Skylines: wonder models (batch VK, later VL / VM)

### `art\build_art.py` (the patch of `staging\VK\_work\build_art_patch.md`, reviewed and applied)

Reviewed: correct and opt-in. Applied with three small changes: (1) the art-define entry is written by ONE function,
`building_art_define(btype, button, mo=None)`, which `cmd_pack` and the stage both use (the stage cannot drift from
the art build); (2) `skyline_models(names=None)` takes the batch list as an argument (the stage passes its batches;
`None` = `--skyline=` / `HZ_SKYLINE` as in the patch); (3) a scale that is not a number is a refused row, not a
traceback, and `finterfacescale` must be a number too. Usage line added to the docstring.

    python art\build_art.py pack <out_assets> ... --skyline=VK[,VL,VM]     (or HZ_SKYLINE=VK,VL)

**Proof, byte-identical without the option** (`tools\r12proof\compare_trees.py`): `pack <scratch> --no-manifest`
before the patch and after it, 5,357 files each: **0 only-in-A, 0 only-in-B, 0 differing**. With `--skyline=VK`:
exactly one file differs, `Modules\Horizons\Horizons_CIV4ArtDefines_Building.xml`, in exactly the three entries
(Step Pyramid 4x4 fScale 4.0 / 0.70, Pantheon 3x3 4.0 / 1.00, Stelae of Aksum 2x2 4.0 / 1.20; lines 226, 436, 21176);
the pack prints `SKYLINE: 3 wonder models written ...`, exit 0. The live game's file is byte-identical to the
unpatched pack output (sha256 3b4d6ae7892c...), so the stage's starting point is exactly what the art build writes.

### `tools\skyline_unit.py` (new)

`plan(mod, batches)`: for the model batches among `batches` (a batch with `staging\<B>\_work\models_<B>.tsv`) it
reads the rows through `build_art.skyline_models`, then switches each wonder's entry in the INSTALLED shared file from
`building_art_define(t, button)` to `building_art_define(t, button, row)` (button taken from the entry). Refused: an
entry missing or present twice (wonder not installed), an entry that is not exactly the empty template (a model there
already, an edited file), a file that is not ASCII / has CR line ends, a model Type defined in another
`*ArtDefines_Building*` module file, a switch back that does not give the installed bytes. Read-only CLI:
`python tools\skyline_unit.py plan VK` (HZ_MOD_ROOT works).
**Proof: the stage's bytes = the art build's bytes.** `plan` on the live file gives sha256 e58c8167b83952c5..., the
same as `pack --skyline=VK`'s file (`r12proof\pack_vk.log`; prove_vk step 1 compares the bytes).

### `tools\test_stage.py install VK` / `remove`

* The six model files (`staging\VK\Assets\art\Terrain\Horizons\hz_wm_*\*.nif|dds`) are copied by the existing art
  step (round 6; temporary name, size + hash compared, renamed).
* NEW: every NIF named by the new entries and its DDS must be staged or in the game, else REFUSED.
* NEW: the shared `Horizons_CIV4ArtDefines_Building.xml` is copied to `test_stage_manifest.files\skyline\` and its
  hashes put in the manifest (`skyline`: path, copy, sha before / after, batches, types) BEFORE anything is written;
  it is swapped (temporary file, hash checked, renamed) only AFTER the models are in place.
* NEW in `remove`: the art-define file goes back FIRST (from the kept copy; a version somebody else wrote meanwhile is
  saved to `test_stage_conflict_<time>\`) and is verified byte for byte; if that fails, NOTHING else is removed (an
  art define naming a deleted model can crash the game). Then the models go, then their empty folders.
* `status` names the skyline state (as installed / as before / CHANGED since).

**Sandbox proof** (`tools\r12proof\prove_vk.py`, log `prove_vk.log`; sandbox = copy of `Assets\Modules\Horizons`,
`art\Terrain\Horizons`, `Python`, `Config`, `XML\Technologies`, `XML\GameText\Modules\Horizons`, `res\Fonts`, 1,259
files, `HZ_MOD_ROOT`): ALL PASS -
install VK exit 0; art define = `pack --skyline=VK` bytes; six models byte-identical to staging; status; a second
install refused; remove exit 0; art define back (sha = before); models and folders gone; **fingerprint 0 / 0 / 0**;
install killed at `copy`, `copied`, `skyline` -> remove -> **0 / 0 / 0** each time; refused + nothing changed: an
entry that is not the empty template, a model file already in the game; an art define changed by something else
during the stage -> kept aside, file put back, **0 / 0 / 0**.

## B. History: batch JK (Act III)

### `tools\apply_core_patch_jk.py` (new, tools-side; `check | apply | revert --root R [--payload D]`)

Written to `staging\JK\_work\INSTALL_JK.md` section 2 from round 11's `apply_core_patch_lg.py`: TAG `history`, files
`Assets\Python\Screens\CvMainInterface.py` (4 insertions, `#` fences) and `Assets\Config\init.xml` (1 insertion, XML
comment fences - the fence pattern accepts both), anchors exactly once at a line start, revert = exact text out, "upgrade"
of an older payload, hand-edited fence = check exit 1 and nothing changed, all files or none, LG's backup rule
(`<file>.pre-horizons.bak` once, deleted by revert when equal to the reverted file). **Line ends are never
normalised** (LG's `_lf()` + whole-file write-back would turn init.xml's 111 LF lines into CRLF): an anchor matches in
LF form, else CRLF form, and its block gets the matched line end - init.xml's WoodlandCycle anchor ends CRLF.
Refuses on the live mod while the game runs. It is a tools-side script (round 8's `TOOL_PATCHES` precedent) because
`staging\JK` belongs to r12-history; `hz_r12.TOOL_PATCHES['JK']` names it.
Scratch proof: apply on copies of the live files gives exactly the bytes of JK's own proof
(`staging\JK\_work\proof\CvMainInterface_live_plus_jk.py`, `init_plus_jk.xml`); apply again = "already applied";
revert = byte-identical, backups removed.

### `tools\test_stage.py install JK` / `remove`

* the three pack files (`hz_r12.PACK_FILES`, found by `pack_source`) are copied (missing one = REFUSED);
* the script joins the stage's core patches: `check` before anything (REFUSED on failure), `apply` after the files,
  `revert` first at `remove` (reverse order) - the round-7 machinery: every file below the watched folders is copied
  and hashed before, compared after, put back when the revert left a difference;
* NEW: `Assets\Config` is a watched folder (init.xml is changed; a `.pre-horizons.bak` the script makes there is
  recorded and removed);
* NEW, the city governor (`HorizonsDev\governor\install_governor.py`, outside the pack's tools): when a watched file
  differs from its kept copy ONLY by the governor's `# CITYGOVERNOR-...` blocks (`GOV_BLOCK`), the governor was
  installed or removed during the stage: the stage's own changes are out, the governor's state is kept (not "restored"
  from the copy); the conflict note says "the city governor was installed / removed".
* refuses while the game runs (unchanged code of rounds 6-11; proven read-only below).

**Sandbox proof** (`tools\r12proof\prove_jk.py`, log `prove_jk.log`; same sandbox, taken with the governor installed;
the governor's REAL installer copied to `<sandbox>\HorizonsDev\governor\` so that its MOD is the sandbox, its
`install()` / `undo()` called through an import - its own `__main__` game check is skipped because the bench game was
running; nothing of the game was read or written): ALL PASS -
0. with Civ4BeyondSword.exe running: `apply_core_patch_jk.refuse_if_running(<live mod>)` is True and
   `test_stage.game_running()` is True on the live mod (both are checked before anything is changed); a sandbox root is
   never refused.
1. plain stage on the governor game: install JK exit 0; pack files byte-identical; 4 + 1 blocks; governor untouched;
   = JK's own proof bytes; script check "applied"; remove exit 0; both files byte-identical; **0 / 0 / 0**.
2. **governor installed, then JK, then governor --undo, then JK remove**: JK's blocks survive the undo; remove exit 0
   ("identical to before apart from the city governor's blocks"); JK gone, governor still absent; init.xml
   byte-identical; pack files gone; governor re-installed -> both Python files = original bytes; **0 / 0 / 0**.
3. **the reverse - governor removed, JK, then governor install, then JK remove**: both block sets present; remove
   leaves exactly the governor-installed original bytes; governor --undo -> the no-governor bytes; **0 / 0 / 0**.
4. install killed at `copied` and at `scripts`, then remove: **0 / 0 / 0** each.
5. VK and JK on one stage: install, remove, **0 / 0 / 0**.
("touched 2" in some fingerprint lines = same bytes, other time: the governor installer's own writes.)

### For the bench owner (game CLOSED, `HZ` = HorizonsDev)

    python tools\test_stage.py install VK          the three wonder models (the art define of the installed wonders)
    python tools\test_stage.py install JK          the History screen: modules + button blocks + init.xml line
    python tools\test_stage.py install VK JK       both
    python tools\test_stage.py status
    python tools\test_stage.py remove              everything out again, byte for byte (the governor may stay installed)

Right output of install VK: three `skyline:` lines, `... swapped for the art build's --skyline=VK bytes (sha256
3b4d6ae7892c -> e58c8167b839)`, `6 art files copied`, exit 0. Of remove: `skyline: ... VERIFIED byte-identical`,
`test install removed: 6 files, 3 empty art folders`. Install JK: `HzHistory*.py copied` (3), `CvMainInterface.py:
patched`, `init.xml: patched`, `2 mod files changed (copies kept)`. Remove JK: `JK blocks removed` (2), `byte-identical
to before the test install` (2), `test install removed: 5 files`.

## C. The engine on the stage, the schema lines

* `tools\strata_unit.py`: `DLL_PREFIX` + `rebuilt15`; `DLL_SOURCES` = `content\r10\engine\dll`, `content\r12\engine\dll`
  (`variant_source`, `variant_state`, `ensure_variant` copy a variant from either into `engine\dll` as round 10 did).
  `engine\dllswap.py`: no "AUTOMATE_PERFORM" warning for `rebuilt15*` (built on rebuilt14's source).
* `tools\test_stage.py`: an Act I batch needs `--dll <rebuilt15-name>` (refused without, or with another DLL); ANY
  stage may name `--dll` (e.g. `install JK --dll rebuilt15-perf` for the History bindings) - the round-10 engine unit:
  the DLL switched first, the DLL and .pdb watched, `remove` puts the one before back byte for byte.
* Schema (ENGINE_BUILD_R15.md section 3, exactly its lines): `tools\apply_core_patch_r12.py` = TOOL_PATCHES['KA'],
  `check | apply | revert --root R`: `PlotTypeChange` / `iRiverChannel` ElementTypes after `FeatureChange`'s, the two
  elements in BuildInfo right after `<element type="FeatureChange" .../>`, fenced `horizons-worldwright`; refuses
  when the tags are declared outside its fence; line ends kept; backup rule as the others. Runs on a stage with KA
  (test_stage: a staged file using the tags without KA = REFUSED; `Assets\XML\Schema` is now a watched folder) and at
  install / remove through integrate (core script of KA).
* NOT built: KFM / art-define rules for Act I's improvement models (round 10's rule R10-K1 runs in validate_r12's part C
  as before); AIPERF 9-10 (waiting for the coordinator, ENGINE_BUILD_R15.md 2).
* Proofs: `r12proof\prove_engine.py` (stage `JK --dll rebuilt15-proof` - a stand-in variant, a copy of rebuilt13, in
  the SANDBOX's variants home -: switched, status, remove = the DLL and .pdb of before byte for byte, fingerprint
  0 / 0 / 0; Act I batch without --dll and with --dll rebuilt14: REFUSED, nothing changed) ALL PASS; KA's script on a
  copy of the live schema: apply, "applied", well-formed, revert byte-identical, backup removed.

## D. Round 12 in the real tools

* `content\r12\BATCHES_R12.tsv` + `tools\hz_r12.py`: the registry (codes, act I / II / III, kind, status), the pack
  files (JK's three, KP's two), `TOOL_PATCHES` (JK, KA, KP), `PATCH_PAYLOAD` (JK: `_work\blocks`, KP: `Python`),
  `NEEDS` (KE ships with KP: its 30 triggers name KP's wrapper), the build tags, the global defines, the cut-off 26.
* `tools\integrate.py` (docstring "Round 12"): BATCHES += the registry (R12_BATCHES, R12_ACT1/2/3; R11_BATCHES ends
  before them); `staged()` / `in_final()` / `installed_batches()` know model-only and Python-only batches; gather takes
  the wanted acts (`--r12-acts=I,II,III`, `HZ_R12_ACTS`, `--no-r12`) on top of the whole staged round 11, Act I only
  with KT, NEEDS enforced, build tags only with KA, round-12 art may not replace a file of the round-11 game, JK's /
  KP's pack files and payloads; round-12 re-home marks are taken back in final/ when Act I is not gathered; the tech
  unit of an assembly with Act I is generation 12 (`content\r12\weave\out`); install onto the installed round 11 only,
  archives the round-11 files a round-12 install replaces (`backups\r11_state`, keyed on
  `tools\fingerprint_before_install_r12.json`, taken once), refuses an installed round-12 batch that final/ does not
  carry, Act I needs the archived round-11 unit and a rebuilt15 DLL (`backups\r12_engine.json` records the DLL before
  Act I; round 10's record follows); remove: nothing of round 11 or earlier while round 12 is in, a model batch's art
  defines back to the empty template BEFORE its models go (`skyline_unit.revert_live`), the last Act I batch out puts
  the DLL and the archived round-11 unit back (`swap_target` 'r11'), the last round-12 batch out the round-11 files;
  `check` prints round 12 per act, the archives, the engine record, and `r12_problems()`; `engine use` refuses a
  non-rebuilt15 DLL while Act I is in; **uninstall reverts the round-12 core patches (JK, KA, KP) by their scripts
  BEFORE restoring the `*.pre-horizons.bak` files** (the gap of part B: JK's backup taken with the governor in would have
  undone the governor's state) - proven below.
* `tools\core_units.py`: the fourth generation (`R12_WEAVE_OUT`, `R11_UNIT`, `weave_out(rnd=12)`, `unit_round` 'r12',
  `check --r12`). `tools\archive_r11_unit_r12.py` (round 11's archive_r8_unit_r11.py with round-11 sources): RUN
  2026-12-01, read only toward the game: final\weave module = installed, its patch gives the installed core file,
  fingerprint_after_install_r11.json agrees -> `tools\tech_units\r11` (518 technologies, module 92d87fb59e34, core
  6c693afdeff9). `--check` compares it with the game.
* `tools\assemble.py`: the wanted acts; round-12 re-homes (`rehome_r12.py apply`, Act I only); the round-12 weave
  (`content\r12\weave\techweave.py emit / verify`, r12-kt's - not a second weave) instead of round 11's when Act I is in;
  `gen_kx.py` when it exists; `validate_r12.py` over the staged wanted round-12 batches; gather / pack get
  `--r12-acts` / `--no-r12` and `--skyline=<model batches>`; round-11 files that differ from the installed ones only by
  round-12 re-home marks count as validated (`unmark_r12`).
* `art\build_art.py`: round 12's request tables (R12_BATCHES from the registry; `--no-r12`), pack takes a round-12
  batch only when the assembled folder carries it (`r12_carried`: module files, pack files or staged art), stand-ins,
  `status --r12`, the round-12 plan's technologies. Proof: `pack` without options still byte-identical to the
  unpatched one (5,357 files, 0 differing - run again after these changes).
* `tools\validate_r12.py`: `validate_r11.py` with round 12's facts (`tools\r12_as_r11.py`: registry, cut-off 26, the
  technologies of `content\r12\TECH_PLAN_R12.tsv` (round 12 rows; else `plan\techs.tsv`), the frozen cost view completed
  with rounds 11 AND 12 - after the round-11 install round 11's technologies had no cost row: every building on one was
  "iCost cannot be checked") plus R12-TAG (the build tags: values, one per build, schema order, PLOT_OCEAN needs
  TERRAIN_LAKE_SHORE, KA staged), R12-GD (module GlobalDefines file: name, root, only the two decided defines, ints;
  the loader takes `Horizons_KA_GlobalDefines.xml` in MLF mode - CvXMLLoadUtilitySetMod.cpp 296-303, read), R12-PCB (no new
  ordinary per-city building without a line `WAIVER <BUILDING_TYPE>: <why>` in the batch's notes), R12-MOD (model
  tables), R12-PY (pack files registered), R12-HOOK (KP's wrapper hooks known), R12-FEAT (round 6's natural-wonder
  naming and start-position rules not applied to KS's stage features), R12-ACT (Act II / III naming Act I things: WARN);
  `bCanMoveSeaUnits` is an engine-read improvement tag (CvImprovementInfo.cpp 924). Part B runs
  `validate_r10_layers.py --r11 --r12`. Synthetic test (`scratchpad stg\KA`): every R12 rule fires as written. On the
  staged KA KB KT KS KE KP VK JK (19:2x): **ERRORS 0, WARNINGS 87** (`r12proof\validate_r12_staged.log`).
* After the coordinator's notes (20:3x): technologies also from `plan\tech_types_KT.tsv` and the weave's module file;
  round 6's natural-wonder rules only for `_PLATY_` Types (all of them dropped for KS's FEATURE_HZ_*, iAppearance kept);
  R12-MARK for KB's markers; `rehome_r12.py` also reads `staging\<B>\rehome_<B>.tsv` (KA's); `build_art.py render --r12`
  and `promote --r12`. Per-batch result: `content\r12\review\VALIDATOR_R12.md` (KA KB KE KS KT KP: ERRORS 0).
* `tools\names_r12.py`: names_r11's search with round 12's registry and plan + the no-duplicates list
  `research\earthworks_buildings.tsv` ("Suez Canal" -> CLASH and NO-DUPLICATES).
* `tools\rehome_r12.py` + `content\r12\rehome_r12.tsv` (DECISIONS_R12 11.1 / 11.4: IMPROVEMENT_HZ_POLDER and BUILD_HZ_POLDER
  -> TECH_HZ_DIKES_AND_SLUICES, BUILDING_HZ_SUPER_GREENHOUSE_WORKS -> TECH_HZ_SUPER_GREENHOUSE_GASES): own-mode marks
  `<!-- hz-rehome r12: was OLD -->` in the staged WN / PH files, owner KT (`REHOME_OWNERS['r12']`). `check` on the real
  staging: 3 pending, 0 refused. NOT applied to the real staging (assemble applies it in its Act I step). Proof on a
  copy of WN + PH (`HZ_STAGING`): apply 3, check "applied", `integrate.unmark_rehomes(.., ['r12'])` gives the original
  bytes of all three files, revert byte-identical.
* `tools\apply_core_patch_kp.py` (TOOL_PATCHES['KP'], INSTALL_KP.md 2): the wrapper appended after the rounds 8 / 9 / 11
  blocks and before TX / AY's ("crescendo, firmament, grandeur, worldwright, tapestry, atlas"), the init.xml line
  after WoodlandCycle and after any other horizons block there (JK). Proof `r12proof\prove_kp_blocks.py` on a copy:
  every other installed script (DA, BA, LG, TX, AY) still "applied" with KP in; revert byte-identical; JK and KP in
  both orders, each revert exact - ALL PASS.

## E. Sandbox proofs of the real install path

* Acts II and III (`r12proof\prove_acts.py`, `prove_acts.out.txt`, steps in `prove_acts_steps.log`): sandbox =
  `proofs_r12\sbx12.py make` (today's game, 6,7xx files); final_a = the installed round-11 final + `gather
  --r12-acts=II` + `pack --skyline=VK` (check: 6389 files, CHANGE 1 = the shared art define, new 6); final_b = + `gather
  --r12-acts=II,III`. ALL PASS: install Act II (round-11 state: 1 file archived), models in the art define, check --deep
  every file same; install II + III (JK patched, governor kept), check --deep, a second install "installed 0 files";
  remove JK = the Act II state (fingerprint 0 / 0 / 0); remove VK (models out of the defines first, round-11 files back)
  = the start (0 / 0 / 0, the three watched files the start bytes); both at once and out together = the start; remove
  of a round-11 batch while round 12 is in: REFUSED; install of a final without JK while JK is in: REFUSED; uninstall:
  JK reverted by its script first, the governor's blocks stay, CvMainInterface.py = the start bytes. (A first run
  started from a sandbox copied while the bench's JK stage was in the game - JK "installed" at the start; the proof now
  refuses such a start, and sbx12 undoes a stage in its copy from the stage's own manifest.)
* Act I and the whole round (`r12proof\prove_act1.py`, `prove_act1.out.txt`, steps `prove_act1_steps.log`), with what
  was staged at 19:5x (KA KB KT KS KE KP; KX not yet), the round-12 weave output of r12-kt (19:00) and a STAND-IN
  DLL "rebuilt15-proof" (a copy of rebuilt13 in the sandbox's variants home - no rebuilt15 is built yet). The sandbox
  was copied while the bench's VK stage was in the game: sbx12 undid it in the copy (6 files deleted, the art define
  put back; checked = the round-11 install's art define). final_1 = installed final + `gather --r12-acts=I` + `pack
  --standins`: 6560 files, CHANGE 3 (the building and movie art defines, the module tech file), new 177. ALL PASS:
  check exit 0; install Act I --dll rebuilt15-proof (tech unit generation r12, the stand-in DLL in use, KA's schema
  patched, KP's blocks); check --deep: every file same, "round 12 Act I: final/ carries KA KB KT KS KE KP; installed
  KA KB KT KS KE KP", no "!!!"; a second install: 0 files; `remove KA KB KT KS KE KP`: the archived round-11 unit back
  (generation r11), the DLL and the schema the start bytes, fingerprint 0 / 0 / 0; the whole round (I + II + III,
  `--skyline=VK`) installed, check --deep clean, every round-12 batch removed: fingerprint 0 / 0 / 0, DLL and schema
  the start bytes. (Config\init.xml is not hashed by fingerprint.py: compared by hand = the clean file, 3807 bytes.)

## F. After the reviews (coordinator's list of 2026-12-01 ~20:40)

1. **Art.** `build_art.py render --r12` / `status --r12` / `promote --r12 [--check]` (round 11's flow; painter modules
   `art\icons_r12_*.py` are found by `scene_registry()`, masters in `art\out\r12_*\<mode>\`; `promote --r12 --check` at
   20:4x: 152 requested, 141 to copy, 11 KB splashes not painted). **History button:** `staging\JK\art_JK.tsv` (the row of
   `_work\art_JK.md`: `hz_history_button`, icon) and `staging\JK\Modules\Horizons\Horizons_JK_CIV4ArtDefines_Interface.xml`
   (`INTERFACE_HZ_HISTORY_BUTTON` -> `Art/Interface/Buttons/Horizons/hz_history_button.dds`). No Python change is needed:
   `HzHistory._buttonArt()` already takes that define and falls back to the Writing icon without it. The loader reads
   module `CIV4ArtDefines_Interface` files like the others (`LoadGlobalClassInfo`, CvXMLLoadUtilitySet.cpp 621); no live
   module has one - UNVERIFIED in the game (bench: the book on the HUD disc). The picture reaches the game after
   `promote --r12` + pack (until then a stage copies a stand-in, or none where the folder has no picture). validate_r12
   on JK: 0 / 0; the JK stage proof re-run: ALL PASS. **Thread seal:** `art\r11kit.py` (.bak_r12) gets
   `THREADS['KT']` (a sluice gate over a wave, water blue) and `auto_thread()`: an icon of the `tech` decorator without a
   `thread=` takes the seal of the thread batch whose `art_<B>.tsv` lists its id (AUTO_THREADS = KT) - the painter's
   module is unchanged, round 11's icons too. Rendered into a scratch prod: both test icons carry the seal.
2. **KU** is out of `BATCHES_R12.tsv`, `hz_r12.FALLBACK` and the papers (the two units are in KA).
3. **KX:** `tools\gen_kx.py` (gen_kz's model; HZ_STAGING works) wrote `staging\KX`: 10 pages "Worldwright 1-10" (the
   round; the works with their full rules and the six placeholders' texts; canals and the two units; great works of the
   land with the markers each needs and the 37 live wonders that count as works; the markers; the thread in column order;
   new worlds - stages, what starts each, the pace at Snail, projects, hand builds; the History screen and Alt+Ctrl+H;
   settings - the two caps and where they live, the automation default and where to switch it on) and 13 hints. Every
   name, rule and number comes from the staged files and HzWorldwrightData.py; it stops on anything unresolved.
   validate_r12 on KX: 0 / 0. assemble runs it in its Act I step.
4. **techweave verify** (review_KT N5): `content\r12\weave\apply_core_patch_techs.py` (.bak_r12): for "patched but
   stale" (the live file is ANOTHER unit's patched form) the line now says this unit's patch is not applied and the crash
   is only an "if"; exit codes unchanged. Emitted again (`techweave.py emit`: the four files byte-identical, only
   emit_summary.json new); `verify`: 55 checks, 0 FAILED.
5. **Global defines fallback:** `tools\apply_core_patch_r12defs.py`, KA's second tools-side script: the two defines
   (values from the module file) at the end of `Assets\XML\GlobalDefinesAlt.xml`, fenced, when the switch is ON (file
   `content\r12\engine\DEFINES_IN_CORE`, or `HZ_R12_DEFINES=core`); OFF (default): apply takes any block out. Watched by the
   test stage (`hz_r12.EXTRA_WATCH`), in the sandbox maker. Copy test: OFF check; ON apply / "applied" / well-formed;
   switched OFF again, apply = the original bytes, backup removed. The bench: create the flag file, stage KA, compare.

6. **R12-ART** (decision 21): `validate_r12.py`'s own part C replaces round 11's for round-12 folders - an improvement art
   define that draws a model the batch delivers (`staging\<B>\Assets\art\...`) is accepted when the file exists and
   passes `art3d\nifkit.py verify`; a Horizons model named but not delivered is an ERROR; other art defines (features,
   units) naming a Horizons model get the same check; R10-K1 unchanged. KA's two canal tiles pass. To re-run when KA's
   variants and KS's varieties land: `validate_r12.py staging\KA staging\KS` and `r12proof\prove_act1.py <new folder>`.
8. (~22:00) R12-VAR (canal variants share the base's name), R12-REPEAT (`<FeatureVariety>` may repeat), R12-ART reads
   every NIF below an entry (KS's varieties). KA's `gen_ka.py` CANAL_MODELS fixed to the staged paths of models_KA.md
   (variants in the base canal's folder; re-run: only the improvement art define and works_for_KP.tsv changed;
   gen_kp --check unchanged). All ten staged round-12 batches: ERRORS 0. `prove_act1.py` now copies the kept round-11
   final (`backups\final_r11_*`, complete: 6383 files + fonts - HZ\final may be mid-assembly) and removes every installed
   round-12 batch (VL too); with KA KB KT KS KE KP KX + VK VL JK and the stand-in DLL: ALL PASS, 0 / 0 / 0 twice.
7. `build_art.py promote --r12 --batch=<B>[,<B2>]` promotes single batches (JK's book icon promoted 20:5x).

## G. rc1: the round assembled and proven with the real engine (2026-12-01 22:00-23:00)

1. **Pictures.** `python art\build_art.py promote --r12`: 165 requested, 164 copied into `art\prod` (JK's book icon was
   already there), 0 not painted; `promote --r12 --check` afterwards: 165 in prod, 0 to copy.
2. **Assembly into a SCRATCH final.** `tools\assemble.py` (.bak_r12 kept) now honours `HZ_FINAL_ROOT` like integrate.py
   (FINAL and the two `'final'` literals of the balance-plan / validate steps); without the variable nothing changes.
   Run: `HZ_FINAL_ROOT=<scratch>\asm12\final python tools\assemble.py --dll rebuilt15-rc1 --r12-acts=I,II,III` -> exit
   0, "assembly complete"; 6670 files; round-12 weave emit + verify 55 / 0; re-homes applied (3 staged files marked
   `hz-rehome r12`, ledger `content\r12\rehome_applied_r12.tsv`); every per-batch validator ERRORS 0; install plan
   "round 12 Act I: final/ carries KA KB KT KS KE KP KX; Act II VK VL; Act III JK". `validate_r12.py` on each staged
   round-12 batch: KA 0/7, KB 0/1, KT 0/0, KS 0/7, KE 0/0, KP 0/0, KX 0/0, VK 0/0, VL 0/0, JK 0/0 (errors / warnings; the
   KA / KS warnings are the installed round-10/11 C2 pairs, KB's one a word count). The real `HZ\final` was not
   written by this run. **INCIDENT (mine):** the bench ran its own Act III assembly (`bench\runs\a1_act3b.*`, 22:09-22:27)
   at the same time as this one (about 22:05-22:30) - the game was closed and no stage was in, but I did not look at
   the bench's run folder. Both runs wrote the shared staging steps (round-7 / round-8 re-home ledgers, the round-12
   re-homes, the weave emit, gen_* "unchanged" files). Checked afterwards: the bench's Act III final has NO round-12
   re-home marks (gather un-marks them in a final without Act I - correct), its KZ text = the installed bytes; its C1
   check shows CHANGE 2 (QG = the known regenerated guide page; KZ = staging's KZ guide differs from the installed one
   in the "Great companies" line - staging\KZ written 22:20 by one of the two runs; my run's log says "unchanged" for
   KZ). Rule for me from now on: before an assembly also look at `content\r12\bench\runs\` for a run of the last minutes.
3. **`r12proof\prove_act1.py`** (rewritten; the stand-in version kept as `prove_act1_standin.py`): `--dll rebuilt15-rc1`
   (the variant comes from `content\r12\engine\dll\` through `strata_unit.ensure_variant`, as for the game),
   `--assembled <final>` = the scratch assembly above as final_all. Output `prove_act1.out.txt`, steps
   `prove_act1_steps.log`. **ALL PASS** (36 checks): Act I with the defines switch OFF - check exit 0 (6607 files, CHANGE
   8, new 224), install, tech unit r12 + DLL = rc1 + schema patched, GlobalDefinesAlt.xml untouched, check --deep every
   file same, second install 0 files, remove KA KB KT KS KE KP KX -> unit r11, DLL / schema / GlobalDefinesAlt the start
   bytes, fingerprint 0 / 0 / 0; the same with the switch ON (`HZ_R12_DEFINES=core`): the block in GlobalDefinesAlt.xml,
   remove -> 0 / 0 / 0; the whole round from the ASSEMBLED final (switch ON): check, install, re-home marks in the game
   copy, check --deep clean, second install 0 files, remove every round-12 batch -> 0 / 0 / 0, DLL / schema /
   GlobalDefinesAlt the start bytes. (init.xml and the DLL show "time differs without a hash" - same size; compared by
   their sha in the checks.)
4. **The bench's test stage** - `r12proof\prove_stage_rc1.py <clean sbx12 copy>` (full outputs of every step in
   `r12proof\stage_rc1\stage_<n>_*.txt`, summary `prove_stage_rc1.out.txt`): **ALL PASS** (24 checks): Act I without
   `--dll` REFUSED, nothing changed; Act I OFF; Act I ON; the whole round on one stage; each removed -> 0 / 0 / 0, the
   DLL, schema, GlobalDefinesAlt, art define, CvMainInterface.py and CvRandomEventInterface.py the start bytes.

### For the bench: Act I on a test stage with rebuilt15-rc1 (game CLOSED, no stage in, run from `HZ`)

```
python tools\test_stage.py install KA KB KT KS KE KP KX --dll rebuilt15-rc1
```
Expected (exit 0; condensed - the full sandbox output is `r12proof\stage_rc1\stage_1_act1_off_install.txt`), in this order:
```
  engine unit: rebuilt14 in use (sha1 dcd90ab698c5); the stage uses rebuilt15-rc1 (present)
  tech unit: weave output ...\content\r12\weave\out - SWAPPED for the stage ...
  tech unit preflight ok (scratch copy): ... 540 new technologies ... core file 1106602 -> 1135657 bytes ...
  engine unit: variant rebuilt15-rc1: present in ...\HorizonsDev\engine\dll\rebuilt15-rc1
    in use now: rebuilt15-rc1  (10440704 bytes, sha1 0c6dca52a0e0)
  32 art files copied from the batches' Assets/art folders
  Python/Contrib/HzWorldwright.py copied
  Python/Contrib/HzWorldwrightData.py copied
  core patch tools\apply_core_patch_r12.py: apply      -> C2C_CIV4UnitSchema.xml: patched
  core patch tools\apply_core_patch_r12defs.py: apply  -> GlobalDefinesAlt.xml: switch OFF - nothing to apply
  core patch tools\apply_core_patch_kp.py: apply       -> EntryPoints/CvRandomEventInterface.py: patched; Config/init.xml: patched
  tech unit: core patch (apply_core_patch_techs.py apply) -> core tech file patched (1135657 bytes, sha256 6cd224c18e51 ...)
test install: 228 files (164 pictures: 164 painted, 0 stand-ins ...); 6 mod files changed (copies kept)
  tech unit: installed: 944 core technologies + 540 in Horizons_TX_CIV4TechInfos.xml; every prerequisite resolves ...
```
**With the defines in the core file:** create the empty file `content\r12\engine\DEFINES_IN_CORE` (or set
`HZ_R12_DEFINES=core` in that shell) BEFORE the install; the only differences (`stage_2_act1_on_install.txt`):
`GlobalDefinesAlt.xml: patched (backup GlobalDefinesAlt.xml.pre-horizons.bak created; values from
Assets\Modules\Horizons\Horizons_KA_GlobalDefines.xml)` and `test install: 229 files ...; 7 mod files changed`. Keep the
switch in the same position until `remove` (remove takes the block out in either position). Delete the flag file
afterwards unless the coordinator decides the fallback stays.
**The whole round on one stage:** `python tools\test_stage.py install KA KB KT KS KE KP KX VK VL JK --dll rebuilt15-rc1`
-> exit 0, adds 18 `skyline:` lines (VK 10 + VL 8 wonder models; the shared building art define swapped for the
`--skyline=VK,VL` bytes, "put back by remove"), `core patch tools\apply_core_patch_jk.py: apply` (CvMainInterface.py
patched), `test install: 270 files (165 pictures ...); 7 mod files changed`.
**Status / remove:** `python tools\test_stage.py status` ("batches: KA KB KT KS KE KP KX", "state: complete", "files
created: 228 (still present: 228)", changed init.xml / DLL / PDB ...); `python tools\test_stage.py remove` -> exit 0,
"test install removed: 226 files, 5 empty art folders, 7 changed mod files checked", the round-11 tech unit back
(VERIFIED byte-identical). Two lines "CIV4TechInfos.xml...: the revert left differences - RESTORED from the copy taken at
install (now byte-identical)" are EXPECTED (the round-12 unit's revert gives round 11's patched form only through the
copy). Then `fingerprint.py diff` against your F1: 0 / 0 / 0. rebuilt15-rc2 later: the same lines with its name.

## H. Blocker fix: assemblies never leave changes in staging (2026-12-01 ~23:00-00:30)

Found by the bench (INSTALL_R12.md attempt 3): `rehome_r12.py apply` (assemble's Act I step) left the three Act I marks
in the REAL staging (WN x2, PH); a later `--r12-acts=III` assembly took them out of final\ in gather, but gen_kz had read
the marked staging and wrote "Polder (improvement, TECH_HZ_DIKES_AND_SLUICES)" - a raw key - into KZ's guide text.
* **One-time clean-up of the real staging:** `rehome_r12.py revert` (3 lines) and `gen_kz.py` once: staging\KZ = the
  installed KZ again; all 693 staged rounds 1-11 XML files with a game counterpart = the game's bytes, except QG
  (the accepted "Automata"). Staging fingerprint before the clean-up / after: 5 files (WN x2, PH, KZ text, KZ notes).
* **`tools\assemble.py`:** `staging_guard_begin()` at the start of main - round-12 marks left by an older assembly are
  reverted (persistent), then a snapshot of staging\ (`backups\assemble_staging_snapshot\`, 210 MB, + state.json with
  the pid); every step runs as before (so re-homes and ALL guide pages are generated from the state gather reads);
  atexit puts staging\ back byte for byte (changed files restored, created files deleted; list in
  `backups\assemble_staging_restore.log`). A start while another assembly's pid lives: REFUSED, nothing changed
  (proven with a fake live state.json); a cut-off assembly's snapshot is restored by the next start.
* **`tools\gen_kz.py`** (.bak_r12): names round-12 technologies from staged KT texts (TXT_KEY_<type>; else
  `content\r12\plan\tech_types_KT.tsv`), so inside an Act I assembly KZ says "[LINK=TECH_HZ_DIKES_AND_SLUICES]Dikes and
  Sluices[\LINK]". On clean staging its output is unchanged ("unchanged" for all KZ files).
* `content\r12\weave\out\apply_core_patch_techs.py.bak_r12` moved to `content\r12\weave\bak_r12\` (final\weave carried
  it); techweave verify 55 / 0.
* **Proof** `r12proof\prove_assembly_acts.py` (outputs `r12proof\assembly_acts\`): three real assemblies into scratch
  finals, staging fingerprint (`r12proof\stagefp.py`) before / after each - ALL PASS: (a) `III`: Assets differ from
  the round-11 final by the 5 History files + QG only; staging 0 paths put back; (b) `II,III`: + 36 model files and the
  building art define only; 0 paths; (c) `I,II,III` (rc1): KZ links Dikes and Sluices; staging put back 5 paths; (d)
  staging byte-identical after each (rounds 1-11 and round 12: 0 / 0 / 0). No raw round-12 tech key in any text of
  the three finals. Predicted lists for C1 in `INSTALL_PLAN_R12.md` section 2a.
* Note: `content\r12\rehome_applied_r12.tsv` (the ledger) records the last Act I assembly's apply, not staging.

## I. After Act III went in (2026-12-02): re-home checker, held models, Stage D

1. **Re-home checker vs the pack's data tables.** `tools\rehome_model.py` (.bak_r12) - its allow-list `PACK_PY` (the
   pack's own Python that the rule "the mod's Python names it" does not count; already HzAtlas, HzTapestry,
   HzCrescendo + HzCrescendoData, HzFirmament, HzGrandeur + HzGrandeurData) gets exactly two more names, with the reason
   in the code: `HzHistoryData.py` (JK's Ledger list) and `HzWorldwrightData.py` (KP's works / marker list) - generated
   tables that only LIST Types for display or counting. NOT added: HzHistory.py, HzHistoryText.py, HzWorldwright.py
   (logic). One rule site serves rounds 7 / 8 / 11 (`rehome_check.py`; r8 / r11 import its model); round 12's
   `rehome_r12.py` applies decided rows and has no Python rule. `rehome_check.py BUILDING_HZ_LEGACY_CONSERVATION
   TECH_HZ_CONSERVATION_BIOLOGY` on the game with Act III: VERDICT SAFE-SAME (was FORBIDDEN). The model reads the REAL
   game's Python (`survey\c2c_model.MOD`), read only.
2. **Held models.** The bench held Lalibela back by moving its row to `staging\VL\_work\models_VL_held.tsv`; the art
   define then had 17 models but gather still copied 18 models' files. `tools\integrate.py` (.bak_r12): `r12_held_dirs(b)`
   (the folders of the nif paths in `models_<B>_held.tsv`) and `art_walk(b, root)` (os.walk without them), used by every
   walk of `staging\<B>\Assets\art` (gather, `r12_art_rel` / installed / in_final, the art checks, check, remove) and by
   `test_stage.py`'s art copy. A held model stays staged, is not gathered, installed, expected or removed with its batch.
   VL: 14 files (7 models), VK 20 - 34 files in all.
3. **Stage D with JK installed** (answer for the bench): name only the Act I batches (+ VK VL if wanted), NOT JK:
   `python tools\test_stage.py install KA KB KT KS KE KP KX [VK VL] --dll rebuilt15-rc2`. test_stage treats the installed
   JK as part of the game: it keeps the watched files (init.xml, CvMainInterface.py, CvRandomEventInterface.py) as they
   are and restores them byte for byte at remove; KP's tools-side patch puts its init.xml line after any other
   `horizons-` block (JK's included) and its wrapper into CvRandomEventInterface.py (JK does not touch that file); JK's
   four CvMainInterface blocks are not touched. Proof: item 4.
4. **Proof** `r12proof\prove_after_act3.py` (outputs `r12proof\after_act3\`), sandbox = `sbx12.py make` of the game
   at 02:0x with Act III installed (sbx12 now also copies `backups\r11_state` and `backups\r12_engine.json`; the proof
   refuses a copy whose DLL is not rebuilt14 - my first copy caught the bench's perf2 run). **ALL PASS** (26 checks):
   (1) `assemble --no-pack-models --dll rebuilt14 --r12-acts=II,III` exit 0 - the round-7 re-home step passes; against
   the round-11 final: the 5 History files + 34 model files (17 models, no Lalibela) added, the building art define and
   QG changed, nothing else; its check against the Act III game: `files: 6422 {'same': 6387, 'CHANGE': 1, 'new': 34}`.
   (2) install Act II: check --deep "Act II installed VK VL", "Act III installed JK", second install 0 files, JK's
   blocks and modules unchanged; `remove VK VL`: JK unchanged, round-12 installed = JK, fingerprint 0 / 0 / 0.
   (3) `--r12-acts=I,II,III --dll rebuilt15-rc2` exit 0: `files: 6646 {'same': 6381, 'CHANGE': 7, 'new': 258}` against
   the Act III game (the 7 "will replace" = the 8 of section 2a minus QG, which Act III installed); staging put back
   5 paths. (4) Stage D `test_stage install KA KB KT KS KE KP KX VK VL --dll rebuilt15-rc2` (JK installed, not staged):
   exit 0, 261 files; init.xml holds JK's and KP's lines, JK's 4 CvMainInterface blocks stay, KP's wrapper in;
   status lists the nine; remove: JK as installed, fingerprint 0 / 0 / 0. The bench's timing runs (r12_CHI_*) were
   left alone: the proof was started only after three quiet minutes. Real game afterwards: `integrate.py check` exit 0,
   `files: 6388 {'same': 6388}`.
5. `tools\rehome_selftest.py` (round 7's sandbox test, last run in round 7) now reports 6 of 65 failed: its fixtures are
   stale - the scratch copies of HN / AO / OP carry the marks of rounds 8 / 11 and technologies the round-7 validator
   does not know (TECH_HZ_GAME_PLAYING_MACHINES, TECH_HZ_CIVILIZATIONAL_REFUGES ...). Its Python-rule check (UNIT_CARAVEL
   "named in Python") passes. It writes only its scratch copy (real staging checked unchanged). Not fixed - open.

## Open

(Updated 2026-12-02 after the install, r12-tools2. The items below were written before the final engine; all closed.)

* CLOSED - Act I was proven with rc1 (section G), then installed 2026-12-02 10:22 with `rebuilt15` = rc2 byte for byte
  (section J 1; `content\r12\INSTALL_R12.md`, Status). Its behaviour in play is the bench's record there.
* CLOSED - DLL names are fixed: the installed engine is `rebuilt15` (= `rebuilt15-rc2`); ENGINE_BUILD_R15.md section 6
  records perf / perf2 / rc1 / rc2 / rc3 (rc3 = rc2 + A4, not used). The schema lines are still exactly its section 3.
* CLOSED - the engine paper now documents both defines of decision 11.2 (section 4, "Global defines": read with
  `GC.getDefineINT(name, -1)` at every legality test, a missing define = no cap), plus the bench-only `HZ_MAPWORK_AI_LOG`
  (rc3). KA's `Horizons_KA_GlobalDefines.xml` carries the two caps (R12-GD).
* CLOSED - `integrate.py check` now shows round 12 as installed (Acts I-III), no test stage.
* Still open: section I 5 (`rehome_selftest.py`'s stale round-7 fixtures, 6 of 65 fail).

## J. Stage E ready

2026-12-02 ~10:00, r12-tools. The bench may start Stage E: the command list with the exact expected lines is
`INSTALL_PLAN_R12.md` section **2b** (K1, A1, C1, I1, V1, I2, S1; removal of Act I alone below it).

1. **Engine name.** `engine\dll\rebuilt15\` = the rc2 files byte for byte (DLL sha1 df91ef0b6f48..., PDB 38d27a6b...;
   `README.txt` there, as `engine\dll\rebuilt8\README.txt` for rc3 in round 10). `dllswap.py status` lists it;
   `tools\strata_unit.py` (.bak_r12) also looks in the real `engine\dll\` for a variant, so a sandbox gets `rebuilt15`
   from there. `assemble.py --dll rebuilt15` and `integrate.py install --dll rebuilt15` take it (DLL_PREFIX rebuilt15);
   the Act I install writes `backups\r12_engine.json` (before = rebuilt14) and round 10's record follows (rebuilt15 while
   Act I is in, back to rebuilt14 at its removal). `rebuilt15-rc3` is NOT used anywhere.
2. **`rehome_selftest.py` on the pre-change checker** (`rehome_model.py.bak_r12` swapped in for the run, the current file
   put back and verified by hash): the SAME 6 of 65 fail - stale round-7 fixtures, not the section-I allow-list.
3. **Sandbox proof from the game's PRESENT state** (`r12proof\prove_stage_e.py`, outputs `r12proof\stage_e\`): sandbox =
   `sbx12 make` of the game with Acts II + III, rebuilt14, 17 models; KS's pass-3 models staged. **ALL PASS**: A1
   `--no-pack-models --dll rebuilt15 --r12-acts=I,II,III` exit 0 (staging put back: 5 paths, nothing foreign); C1 exit 0
   `files: 6646 {'same': 6415, 'CHANGE': 7, 'new': 224}`; I1 exit 0 (tech unit r11 -> r12, rebuilt15 in use, schema
   patched, the three re-homes in the game, KZ links Dikes and Sluices, KP's line next to JK's in init.xml, KP's wrapper
   in CvRandomEventInterface.py, JK's four blocks kept, defines only in the module file); V1 `{'same': 6646}`, no "!!!";
   I2 0 files; R1 `remove KA KB KT KS KE KP KX` -> rebuilt14, tech unit r11, schema / GlobalDefinesAlt / init.xml /
   event interface the start bytes, Acts II + III untouched, fingerprint **0 / 0 / 0**; I3 install again + V2 clean;
   afterwards removal + `check` with the Acts II + III final: exit 0, round 10's record back to rebuilt14.
   Two tools fixes came out of it: (a) `integrate.py` `restore_r11_files_of_act1()` - removing Act I while Act II / III
   stay now puts back the round-11 batch files Act I replaced from the round-11 archive (KZ's guide page stayed in its
   Act I form before; the archive stays for the last round-12 removal); (b) **`assemble.py`'s staging guard no longer
   puts back files it did not write**: at 08:35 my dry-run assembly reverted KS's stage-feature models (pass 2, copied
   into staging by the modeller DURING the assembly) and `staging\KS\_work\models_KS.md`. Recovered the same morning: the
   24 model files from `art3d\out\r12\hz_ft_*` (old ones kept in `backups\ks_before_recover_0835`; nifkit verify 0
   failures, validate_r12 KS 0 errors); the modeller's 08:2x edit of `models_KS.md` could NOT be recovered - it is at
   its 12-01 21:19 text (the modeller has since done pass 3). The guard now restores only the batches the assembly's own
   steps write (`ASM_WRITERS`: guide pages, re-home merge files, legacy anchors, Sol 12 page, round-6 model pack) and
   files whose only changed lines carry an `hz-rehome` mark; anything else changed meanwhile is LEFT and listed ("===
   staging: N paths changed DURING the assembly ..."); every byte it does put back is kept in
   `backups\assemble_staging_undone\<time>\`.
4. **README.md:** header with rounds 10-12 and the engine; the remove commands of rounds 10-12 (`remove JK`, `remove VK
   VL`, `remove KA KB KT KS KE KP KX` with the engine back to rebuilt14 and the save note, round 11, round 10); the
   stale "Known engine limit" paragraph replaced (the food overflow is fixed by F1 since rebuilt7; ENGINE_MAP_AIPERF
   item 1) plus a line on rebuilt8-rebuilt15 and rebuilt15's known AI limit. `content\r12\INSTALL_R12.md` untouched (the
   bench's records).

State at this heading: game closed, no test stage, no assembly snapshot / lock, staging of rounds 1-11 = the installed
bytes (693 of 693 compared files), real `integrate.py check` exit 0 `files: 6422 {'same': 6422}`, rebuilt14 in use,
`content\r12\engine\DEFINES_IN_CORE` absent.

## K. After the install

2026-12-02 (after 10:22), r12-tools2. `build_refs_r11.py` stopped on "22 live technologies have no row in
content/r7/cost_columns.tsv" (the 22 `TECH_HZ_*` of Act I). Fixed as round 11 did it - the frozen r7 table is NOT edited
(its plan rows follow round 7's plan; `build_cost_columns.py --check` still "up to date"):
1. `hz_r12.py`: `cost_rows()` (rows with round 12 of `content\r12\TECH_PLAN_R12.tsv`: cost_col; pos = cost_col + 0.5 in a
   column any weave inserted, `content\r12\weave\columns.tsv` - 12 of the 22) and `patch_cost_view(hz_r7)`, as
   hz_r9 / hz_r11's. `build_refs_r11.py` applies it after hz_r11's ("NOTE: 22 round-12 technologies ...").
2. `build_cost_columns.py --r12 [--check]` writes the record `content\r12\cost_columns_r12.tsv` (22 rows) and stops on a
   mismatch with `plan\tech_types_KT.tsv` or the installed module tech file's iGridX: none.
3. Proof: `build_refs_r11.py` exit 0 (1484 techs; `hz_refs_r11_installed.json` rebuilt), `build_names_r9.py` ok
   (24674 rows), `validate_r12.py staging\KA` ERRORS 0 / WARNINGS 7 (the C2 plot-kind notes), `integrate.py check`
   exit 0 `{'same': 6646}`. Copies `.bak_r12b`: hz_r12.py, build_cost_columns.py, build_refs_r11.py, this paper,
   hz_refs_r11_installed.json. Nothing in Assets or staging touched.

## L. test stage over an installed batch (`--over-installed`)

2026-12-02, r12-bench3 (Stage G1, coordinator's go-ahead). Need: new models for KS (installed since Act I) had to be
pictured without a real removal; `test_stage.py install KS` REFUSED ("31 files ... exist in the game already").

    python tools\test_stage.py install KS --dll rebuilt15 --over-installed
    python tools\test_stage.py status        (lists "swapped (KS): <path>  installed sha1 ... -> staged ...  (state)")
    python tools\test_stage.py remove

1. **Opt-in only.** Without the switch the refusal is exactly as before (same check, same text).
2. **What may be replaced** (`over_owner()`): an existing game file the stage would copy is the batch's OWN installed
   file only when (a) its batch is named on the command line AND installed (`integrate.installed_batches()`), (b) the
   install record `final/Assets` (`integrate.FINAL`, `HZ_FINAL_ROOT` for proofs) holds the same path, (c) the game's
   bytes equal final's (it IS the installed file - a file changed since the install is refused), and (d) it is the
   batch's module / text file (`integrate._batch_file`) or one of the files the batch stages under
   `staging/<B>/Assets/art` (`integrate.r12_art_rel`). Anything else that exists - a generated stand-in define, another
   batch's file, a file not in final/ - REFUSES the whole install, nothing changed, each file named with the reason.
3. **Kept before replaced:** every original goes to `tools/test_stage_manifest.files/over/<path below Assets>` (copy2,
   compared by sha256 + sha1) and into the manifest (`over`: batch, copy, sha1, sha256, the staged sha1 / sha256)
   BEFORE the first file is copied; the over files are NOT in `created` (remove never deletes them). New files of the
   batch are created as always.
4. **remove** puts every replaced file back FIRST (right after the skyline file), from the kept copy, and verifies sha1
   AND sha256 (stat copied too, so the fingerprint sees no time change); a file already back is skipped, a file
   changed by something else during the stage is saved to `test_stage_conflict_<time>/` before it is put back; if one
   cannot be put back NOTHING else is removed and the manifest stays (fix, run `remove` again). An interrupted install
   (manifest written before the copies) or remove is finished by running `remove` again.
5. `tools/proofs_r12/sbx12.py` `unstage()` also puts the `over` originals into a sandbox copy made while such a stage is
   in place. `.bak_r12g1` copies: test_stage.py, sbx12.py, this paper.

**Proof** `tools\r12proof\prove_over_installed.py <work dir outside the mod>` (sandbox = `sbx12 make` of the real
game, a partial install record in `fin/`; two installed KS models altered in sandbox + record so the swap shows):
**ALL PASS** (2026-12-02 16:5x, `C:\Users\jeffr\HorizonsStore\g1proof`): A no switch -> REFUSED as before, sandbox
fingerprint (--art) unchanged, no manifest; B a KS file missing from the record -> "REFUSED (--over-installed)" naming
hz_ft_venus.dds "not in the install record", unchanged; C install exit 0, 31 swapped (2 differ), status lists all 31;
D remove exit 0, "31 replaced installed files VERIFIED", fingerprint 0 / 0 / 0 (no "t" lines); E install killed after
the 10th copy, remove -> 0 / 0 / 0; F remove killed after the first put-back, status shows one back / one staged,
remove again -> 0 / 0 / 0. Real use and its fingerprint / `check --deep` result: `content\r12\BENCH_R12.md` Stage G1.

**Fix after the first real use (17:33):** the real game's fingerprint after the last remove showed ONE "touched" file
(hz_ft_venus.dds: same bytes, other time) - a re-staged file with the installed bytes but a new time stamp was copied
in, and remove skipped files whose bytes were already right. Now remove also puts the kept original's time stamp back
on a same-bytes file (`shutil.copystat`). That one time was restored by hand (os.utime from the fingerprint, bytes
untouched); real game afterwards 0 / 0 / 0 (9243 files) and `check --deep --dll rebuilt15` exit 0, 6646 same. Proof
re-run with the fix (the staged Venus files now carry new time stamps, so case D covers it): ALL PASS
(`tools\r12proof\prove_over_installed.out.txt`).

**Addendum (Stage G3, 2026-12-02, r12-bench3): Act II model batches.** (1) For an Act II batch (VK, VL, VM) named with
`--over-installed` the per-file record (path in final/, game bytes = final's, a file the batch stages) replaces the
"batch installed" test - integrate counts an Act II batch as installed only while ALL its staged models are in the game,
so a held model put back into `models_<B>.tsv` would refuse every file. (2) `skyline_unit.plan(mod, batches,
over_installed=True)` (test_stage passes the switch) leaves the art-define entries that already carry their installed
model as they are and switches only the empty-template ones (the switch-back check covers only those). Without the switch
both behave as before. `.bak_r12g3`: test_stage.py, skyline_unit.py. Proof `tools\r12proof\prove_over_installed_vl.py`
(VK VL + Lalibela on the G1 sandbox): ALL PASS (`prove_over_installed_vl.out.txt`); the KS proof re-run: ALL PASS.
Real use: BENCH_R12.md Stage G3.

**K, after Stage H (2026-12-03 00:41, r12-bench3):** engine in use = **rebuilt15b** (`engine\dll\rebuilt15b\` = rebuilt15-rc5, DLL sha1 6e189f3f0a7f057b31167e02575c158d945f4553); Acts I / II (VK VL, 18 models with Lalibela) / III installed; `integrate.py check --deep --dll rebuilt15b` exit 0 {'same': 6648}. Two tool notes from the install: (1) `engine\dllswap.py` names the DLL in use by its sha1 - two variant folders with the same DLL make `install --dll <one>` stop ("<other> is in use after the switch"): keep only one folder per DLL in `engine\dll`; (2) `staging\KA\_work\gen_ka.py` reads the LIVE game and, with KA installed, also rewrites KA's unit files (merge entries for its own units) - not idempotent on an installed game (INSTALL_R12.md Stage H).
