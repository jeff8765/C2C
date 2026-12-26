# Round 15 "The Long Voyages" - the tools (tools agent, 2026-12-06)

`HZ` = `<mod>\HorizonsDev`, `R15` = `HZ\content\r15`, `T15` = `R15\tools`. Python 3.11, always `python -B`. Every
tool here reads the live game and `HZ\tools` READ ONLY and writes only inside `R15`.

## A. Author tools ready

Proven 2026-12-06 on the throw-away probe batch ZZ: `python -B T15\prove_r15.py` -> `T15\_proof\prove_r15.txt`,
last line `PROOF: PASS` (clean probe ERRORS 0 and priced right; a faulted copy with ten faults, each caught by its
rule; claim / clash / plan row / release). The probe folders are deleted again.

### Where you write

`R15\staging\<B>\` (never `HZ\staging`), laid out as PRIMER section 1:

| what | path under `R15\staging\<B>\` |
|---|---|
| module XML | `Modules\Horizons\Horizons_<B>_CIV4BuildingInfos.xml`, `..._CIV4ProjectInfo.xml`, `..._CIV4EventTriggerInfos.xml`, `..._CIV4EventInfos.xml` |
| texts | `XML\GameText\Modules\Horizons\Horizons_<B>_CIV4GameText.xml` |
| Python (LV, LO only) | `Python\Contrib\HzVoyages.py` ... as it will sit under `Assets` |
| LT only | `techs_LT.tsv` at the batch root (the weave reads it; section D) |
| generator, notes, art requests, sources | `_work\gen_<b>.py`, `_work\notes_<B>.md`, `_work\art_<B>.tsv`, `_work\...` (anything under a `_` folder is never installed or validated) |

### The commands (run from anywhere; paths may be relative)

    python -B HZ\content\r15\tools\names_r15.py "Some Name" TYPE_X="Some Name"     search (exit 1 on an exact clash)
    python -B HZ\content\r15\tools\names_r15.py --mine LH BUILDING_HZ_X="Some Name" search + CLAIM the free ones for LH
    python -B HZ\content\r15\tools\names_r15.py --batch LH                        your staged names against everything
    python -B HZ\content\r15\tools\names_r15.py --release LH TYPE | "Name"         drop a claim;  --claims [LH] lists them
    python -B HZ\content\r15\tools\validate_r15.py HZ\content\r15\staging\LH       last line "ERRORS: n  WARNINGS: m"
    python -B HZ\content\r15\tools\validate_r15.py --rules                         every rule (R11-*, R13-*, R15-*)
    python -B HZ\content\r15\tools\cost_r15.py TECH_HZ_EXOCARTOGRAPHY              house prices at that technology
    python -B HZ\content\r15\tools\cost_r15.py WW TECH_HZ_EXOCARTOGRAPHY           one price (REG NW WW CAPSTONE PROJECT)
    python -B HZ\content\r15\tools\cost_r15.py check HZ\content\r15\staging\LW     every building / project priced,
                                                                                  World Wonders against the era median
    python -B HZ\content\r15\tools\hz_r15.py                                       registry, plan counts, files present

- **Names** are judged against every Type and display name of the game AS INSTALLED (rounds 1-14,
  `T15\names_existing_r15.tsv`, 25,556 rows + city names), the other round-15 batches, the claims
  (`T15\claims_r15.tsv`, written under a lock) and the nine planned technologies. A plan row of ANOTHER batch
  (`plan\items_r15.tsv`, `events_r15.tsv`, `techs_r15.tsv`) prints a `PLANNED` line and is never claimed for you;
  your own plan rows are no clash.
- **Validator** = round 13's validator stack (tag whitelist, identifiers, technologies, text keys, art paths, new
  and unique Types, house cost table at the technology's cost column, GameText schema, names against every kind,
  no ":" in a Description, no percent sign) run with round 15's facts (`T15\r15_as_r11.py`): registry
  `BATCHES_R15.tsv`; nothing before LIVE column 171; the nine techs with their planned live column and cost column;
  every Type the plan names is a FIXED Type (one batch may name another's - LS names LK's markers - and an
  unstaged one is a warning, R11-FIX, until its owner stages it); judging base `T15\hz_refs_r15.json` (the game
  as installed today, round 14 included). Plus the round-15 rules:

| rule | what |
|---|---|
| R15-CUTOFF | main technology (building PrereqTech, project TechPrereq, trigger AND / OR techs) at live column 171 or later |
| R15-GATE | a trigger with no technology passes when every building of its BuildingsRequired exists only after column 171: a Departure Hall of a ship at 171+, a round-15 plan building or marker, The Fleet Is Away, a live building at 171+ |
| R15-KIND | by group: LV / LO event trigger + event + Python; LT GameText + `techs_LT.tsv` only (a TechInfo is an ERROR - the weave writes it); LH BuildingInfo; LW BuildingInfo + ProjectInfo; LK BuildingInfo + its own BuildingArtInfo; LS / LP EventTriggerInfo + EventInfo; LI no XML. Python only in LV / LO |
| R15-EVERY | no `GlobalBuildingExtraCommerces` in any round-15 building (doubles on a recalculation) |
| R15-MARK | LK stages only `BUILDING_HZ_LV_<STAR>_S1..S4`, iCost -1, no PrereqTech, bNeverCapture 1, tags of the live Departure Hall; no other batch defines a marker |
| R15-STORY | every trigger is gated (PythonCanDo of round 15 or BuildingsRequired); a plan row whose python_rule names `hzVoyagesStory` carries it; the pulse names `hzVoyagesPulse`; an older round's hook or bPickPlot 1 is a warning |
| R15-PLAN | a Type the plan gives to another batch is an ERROR; a Type the plan does not name is a WARNING (say why in notes); the note line lists your plan rows not staged yet |
| R15-HOME | no disabled or bGlobal technology in PrereqTech / TechTypes / TechPrereq |
| R15-ASCII | ASCII bytes only in staged XML |
| R15-HOOK | `hzVoyagesStory` / `hzVoyagesPulse` (and every `def hz...` in `staging\LV\_work\blocks_LV.md`) are known hooks: the installer writes them into `CvRandomEventInterface.py` in Stage B |

- **Prices** (PRIMER 3, unchanged): house cost table at the technology's COST column (`cost_col` of
  `plan\techs_r15.tsv`, never the live column): ordinary x1, National Wonder x2, World Wonder x6, team project x8.
  Example: Mission Autonomy (live 171, cost column 122): 7,805 / 15,610 / 46,830 / 62,440; Exocartography (183,
  cost column 132): 11,355 / 22,710 / 68,130 / 90,840. World Wonder strength: the model value against the era
  median (`cost_r15.py check` prints it; ROUND14_GUIDE "House numbers").
- **Python (LV, LO)**: the validator checks placement only. The game's Python is 2.4: test under python24 as
  `PY_BRIEF_R15.md` says.
- **Art requests**: `_work\art_<B>.tsv` with the columns `id kind subject brief` (round 14's form; the art build
  reads `_work` for this round as for round 14 - Stage B registers the codes). Ids: `hz_tech_` (technology),
  building / wonder `hz_<name>`, project `hz_proj_<name>` (+ splash), event `hz_<b>_<name>`.
- **Leftovers**: `T15\_cache` (the validator's merge-entry cache) and `T15\_proof` are the tools' own.

Rebuild the judging base only after an install (reads the live game, ~2 min each, writes into `T15`):
`python -B HZ\content\r14\tools\run_guarded.py "<R15>" HZ\content\r15\tools\build_refs_r15.py` and the same with
`build_names_r15.py`.

## B. Stage B notes (NOTHING RUN - round 14 still owns the game and the engine swap)

Stage B follows round 14's proven Stage B (`R14\tools\*_r14.py`, `R14\INSTALL_R14.md`): one patch script per
shared tool, each idempotent, refusing when its marker is present, with a `.bak_r15` backup; all of them in `T15`.
Nothing of an older round's CONTENT is edited (rule 10); the shared tools under `HZ\tools` / `HZ\art` learn round
15 by appended registry blocks, as they learned rounds 13 and 14.

1. **Tools facts for Stage B.** `HZ\tools\hz_r15.py` (the Stage B registry, as `HZ\tools\hz_r14.py`): CODES from
   `BATCHES_R15.tsv` (9; LI holds pictures only - it stages no game file, so it is in the registry but not in
   UNIT), UNIT = LV LO LT LH LW LK LS LP, `R15_DIR`, `WEAVE_OUT = R15\weave\out`, `TECH_PLAN = R15\TECH_PLAN_R15.tsv`,
   `FIRST_COLUMN = 171`, `PACK_FILES` = the LV / LO Python files under `Assets\Python\Contrib`,
   `TOOL_PATCHES = {'LV': ('apply_core_patch_lv.py',)}`, `PATCH_PAYLOAD = {'LV': ('wrappers_LV.py', 'patch_init_LV.md')}`
   (made from LV's `_work\blocks_LV.md`), `patch_cost_view()` for the nine techs once live.
2. **Mirror.** `T15\sync_staging_r15.py check | sync` (copy of `sync_staging_r14.py`): `HZ\staging\<B>` = byte copy
   of `R15\staging\<B>` + `MIRROR_R15.txt`; assemble refuses while `check` fails. The authors' tree stays the source.
3. **Weave, generation r15 with round 14 frozen.** `T15\make_weave_r15.py` (copy of `make_weave_r14.py`): copy
   `R14\weave` (the installed generation r14, NOT the planner's copy) to `R15\weave` without `out`; `r14_frozen\` =
   `R14\TECH_PLAN_R14.tsv` as installed (its sha256 must equal `plan_sha256` of the live
   `R14\weave\out\core_patch_techs.json`) + `R14\weave\columns.tsv`; `weave_conf.py` gets a GENERATION R15 block:
   ROUNDS (7, 8, 11, 12, 14, 15), FROZEN_ROUNDS (7, 8, 11, 12, 14), CURRENT_ROUND 15, CUTOFF_COL 170, NO new column
   (`R12_NEW_COLUMNS = False`: the slots ARE the live columns 171-184 of the plan - the planner's `r15_rows.py` in
   `plan\_work\wv\r14x` uses "live column minus 7" only because that copy was still generation r14; the real
   rows take `x_new` = `col_live`), arrow limit 3, plan `R15\TECH_PLAN_R15.tsv` (= the frozen plan + the nine rows,
   `round` 15), THREAD_DEFAULTS['LT'] = ('ADVISOR_SCIENCE', (('FLAVOR_SCIENCE', 4), ('FLAVOR_CULTURE', 2))). The 9
   `required_by` edges into installed techs (11 in all; 2 run between round 15's own) are amendments (an AND gained, as rounds 12 and 14 did) and go into
   `amendments_r15.tsv`. Then `techweave.py emit --staging=HZ\staging` (after the mirror) + `verify`: 0 violations,
   9 new techs, only the planned AND edges changed. Output = the ONE tech module `Horizons_TX_CIV4TechInfos.xml` +
   `core_patch_techs.json` of generation r15 (the sixth generation).
4. **integrate.py learns round 15** (`T15\patch_integrate_r15.py`, model `patch_integrate_r14.py` +
   `patch_integrate_r14b.py`): the registry block after round 14's (`_r15_codes`, clash check, `R15_BATCHES`,
   `--no-r15 / HZ_NO_R15=1`); the tech generation chooser gains `'r15'` (gen r15 when any R15 batch is in final,
   else r14 as today: removing round 15 re-applies generation r14's core patch and module file); the round name
   **`voyages`** for the two fenced blocks (PYTHON_SPEC_R15 1): `# horizons-voyages begin / end` in
   `Assets\Python\EntryPoints\CvRandomEventInterface.py` (wrappers `hzVoyagesPulse`, `hzVoyagesStory`, after the
   run of rounds 8-13 blocks) and `<!-- horizons-voyages begin / end -->` around `\t<events module="HzVoyages"/>` in
   `Assets\Config\init.xml` (after HzHistory / HzWorldwright / HzDeepTime's blocks). The applier is
   `HZ\tools\apply_core_patch_lv.py`, a copy of `apply_core_patch_dt.py` with `TAG = 'voyages'` and no History
   insertion (the tab registers itself through `HzHistory.registerTab` at run time: no edit of HzHistory.py).
5. **One install unit, its own remove command.** `test_stage.py install --r15-unit` and `integrate.py install` take
   the eight codes together (`NEEDS` = each needs the other seven; LO and LS / LP name LV's hooks and LK's markers);
   the remove command, for the guide and `INSTALL_R15.md`:
   `python tools\integrate.py remove LV LO LT LH LW LK LS LP` (removes the files, the two voyages blocks, and
   puts back generation r14's tech patch; the record stays in saves unread, PYTHON_SPEC_R15 10).
6. **assemble.py** (`T15\patch_assemble_r15.py`): `WEAVE_R15 = R15\weave\out` gathered like round 14's; refuses
   when the mirror differs or the weave's `emit_summary.json` is older than any staged `techs_LT.tsv`.
7. **Art promote** (`T15\patch_build_art_r15.py`, model `patch_build_art_r14.py`): `R15_BATCHES`, the request
   tables in `_work\art_<B>.tsv`, the technologies of `TECH_PLAN_R15.tsv` as `hz_tech_` ids, LK's own art define
   file honoured by `own_building_defines('LK')` (round 13) AND its 8 ids `hz_lv_world_s1..4`, `hz_lv_seed_s1..4`
   packed as BUTTONS (`Art/Interface/Buttons/Horizons/<id>.dds`) although no staged Type carries those ids - check
   that `load_r6_batch` does not file them as event pictures (it would for an id that is no Type; add an
   `own_button_ids` rule if so). Then `build_art.py status --r15`, `render`, `promote` into `final`; `art_check`.
8. **Sandbox proof** (round 14's `prove_r14.py` / `round_run_r14.py`): assemble with and without round 15 into a
   scratch root; install into a scratch copy of `<mod>` (`--root`), then remove: the scratch tree is byte-equal to
   the generation-r14 state (fingerprint `fp_r15.py`), the two voyages blocks in and out exactly, the tech module
   and core patch back to generation r14; `final_refs_r15.py` (every Type, text key, art define of the 8 batches
   resolves; techs at 171+); the python24 harness of LV run on the assembled files.
9. **Test stage** (after round 14 closes and the game is free): `test_stage.py install --r15-unit` on the bench
   copy, a new game + the player's-save copy, the pulse timed (spec 11), then the install by `INSTALL_R15.md`.

## C. Batch LK - the 48 stage markers (done)

`R15\staging\LK\_work\gen_lk.py` -> `Modules\Horizons\Horizons_LK_CIV4BuildingInfos.xml` (48 markers),
`Horizons_LK_CIV4ArtDefines_Building.xml` (48 defines, 8 buttons), `XML\GameText\...\Horizons_LK_CIV4GameText.xml`
(144 texts), `_work\art_LK.tsv` (8 button requests). Validator ERRORS 0 WARNINGS 0; names 0 clashes. Notes, the
replacement and recalculation behaviour, the text sources and the one reading of the plan (great people points
1 / 1 / 1 / 4): `R15\staging\LK\_work\notes_LK.md`.

## D. Batch LT - the frame for the author (`r15-xml`)

`R15\staging\LT\_work\gen_lt.py` writes `techs_LT.tsv` (the weave's author table: type advisor flavors effects
quote_source), `XML\GameText\Modules\Horizons\Horizons_LT_CIV4GameText.xml` (TXT_KEY_TECH_HZ_<X>, _PEDIA, _QUOTE,
_STRATEGY) and `_work\art_LT.tsv` (hz_tech_<x> icons). **No TechInfo**: the weave writes the technologies (step B3);
Types, cells, prerequisites and weave edges are the plan's. The author fills ONLY the table `TECHS` at the top
(per technology: name - prefilled with the plan's -, advisor, flavors 2-4, at most one effect of the weave's white
list, quote, quote_src, pedia, strategy in words, icon brief); the generator checks each field against the
weave's lists, writes what is filled and prints what is still empty, so it runs at every moment. Then
`validate_r15.py R15\staging\LT` and `names_r15.py --batch LT` (frame as delivered: ERRORS 0, 0 clashes).
