# Round 14 "Cavalcade" - Stage B preparation (r14-tools, 2026-12-06 01:30-02:45)

Done inside `content\r14` and `HZ\art\out\r14_*` only. Nothing under `HZ\tools`, `HZ\staging`, `HZ\final`, `HZ\art\prod`,
`build_art.py` or the game was written (checked after the work: no new file in those folders, none in
`HZ\tools\__pycache__`). Shared tools were imported read-only or run on copies. Every script that could write ran
under `T\run_guarded.py` (refuses any write outside the roots it is given). `T` = `content\r14\tools`; logs in
`T\_round\`.

## For the coordinator first

1. **An installed round-12 technology loses an AND in the dry-run weave.** River Basin Planning (KT, installed) drops
   its AND prerequisite Perennial Irrigation, because after round 14 its OR Franchises already implies it (the
   weave's "implied AND" pruning). There is no change in play: Perennial Irrigation is still a necessary ancestor.
   The cause is a tool fault: the planner's copy runs round 14's rows as generation r12, so round 12's KT rows are
   not frozen. **Recommendation:** the real generation r14 (runbook step 3) freezes rounds 7, 8, 11 and 12. The AND
   then stays and is reported as a side effect, as round 12 did. Nothing to decide unless you prefer the pruned form.
2. **The Watch House fold needs round 14 installed first.** `tools\replace_apply.py plan` reads the installed
   `Assets`. Dry run: one new `mapping.tsv` row regenerates XR, which changes exactly 3 of its 118 definitions:
   Sheriff's Office, Police Station and Police Precinct, each with crime -10 more per turn. The Watch House's -1 gold
   is not folded (the tool folds benefits only). The other 115 definitions are identical to the installed file, and
   the plan entry has no edits, because ZJ's generator already writes `ObsoleteTech`, `ObsoletesToBuilding` and
   `ReplacementBuildings`. Consequence: removing round 14 must also drop the row and re-plan XR. Say if that coupling
   is acceptable; otherwise leave the Watch House as is (it already retires into the Sheriff's Office without the fold).
3. **Totals against the plan.** Every gap is one the decisions already explain: civics 51 of 54 (decisions 11 and
   21); infill 124 of 130 (decision 28); thread capstones and wonders re-homed by era (decisions 12 and 17). Threads:
   112 techs, 260 ordinary buildings, 52 World Wonders and 26 capstones. Part III: 48 World Wonders.
4. **Planner's weave copy, relaxed rules.** It sets `MAX_ARROW_R12` to 8 (round 12's limit was 3) and allows new
   columns. Round 14's arrows in fact span 1 column (159), 2 columns (4) and 3 columns (1: Genetics <- Chromatography,
   an arrow takeover). A real r14 profile with round 7's 3-column limit therefore passes as planned. No action needed.
5. **Judging base rebuilt after round 13's install.** `T\hz_refs_r14.json` and `T\names_existing_r14.tsv` were rebuilt
   from the game as it is now (R14_TOOLS A "Known limits"). The old files are kept as `*.pre_r13_install`. Techs,
   columns, eras and the cost table are identical. Round 13 added 35 buildings, 267 Types and 414 text keys and no
   technology. Every check below was run again on the new base, with the same results.
6. Twelve batches have no separate verifier: JF JL JS JT NF NH NK NM NP ZP ZQ ZR. Their generators run their own
   checks ("own checks: 0 problem(s)", "ZP: 0 fault(s)"), so this is not a gap.

## 1. Capstone flags (decision 25) - DONE

`T\cost_r14.py check` judges `CAPSTONE-LOW` / `CAPSTONE-HIGH` on the "counting copies" ratio: own iCost plus each gate
building's iCost times `iNumBuildingNeeded`. The distinct-only figure follows on the same line for reference.
All 26 capstones are `capstone-ok`, from 1.02 (JS) to 1.14 (JD). FIXLIST ticked; R14_TOOLS A updated.

## 2. Whole-round check (41 batches) - clean

Tools: `T\round_run_r14.py` (every generator, then names / verifier / validator / cost per batch, then the validator
over all 41 as one unit) and `T\round_facts_r14.py` (what a per-batch validator cannot see).

| check | result |
|---|---|
| generators (guarded) | 41 of 41 rc 0; **0 files changed** (staging byte-identical to the copy taken before) |
| `names_r14.py --batch` | 41 of 41 all `free`, 0 clashes (live game as now + round 13 + all round-14 batches + claims) |
| batch verifiers | 29 batches with one: all pass (see item 6 above) |
| `validate_r14.py` per batch | 41 of 41 ERRORS 0; warnings only ZK 1 (Film Archive -> ZL, decision 15) and ZV 5 (language rung, decisions 11/21; `iAIWeight` 1, decision 30) |
| `validate_r14.py` all 41 as one unit | **ERRORS 0, WARNINGS 6** (the same six); cross-batch references resolve; rung counts: 7 categories full at 21, none above |
| `cost_r14.py check` | 41 of 41: 0 PRICE / WEAK lines |
| Types / text keys / art ids defined twice, or already live | 0 (510 buildings, 51 civics, 2,132 text keys, 799 art rows) |
| prerequisites in column order (columns after the weave) | 217 requirements (`PrereqAmountBuildings`, `PrereqInCityBuildings`, `PrereqBuilding`, earliest `PrereqOrBuildings` option): 0 later than their building; 0 `ObsoletesToBuilding` gaps; 0 replacers earlier than what they replace; 0 unknown names |
| every item's button id has an art row; every World Wonder a splash row | yes |

Totals (staged / plan) by era of the main technology:

| group kind | Cla | Med | Ren | Ind | Ato | Inf | Nan | Tra | Ste | all |
|---|---|---|---|---|---|---|---|---|---|---|
| thread TECH | 10/10 | 10/10 | 15/15 | 11/11 | 34/34 | 8/8 | 4/4 | 12/12 | 8/8 | 112/112 |
| thread REG | 22/22 | 25/25 | 42/42 | 29/29 | 90/90 | 17/17 | 5/5 | 20/20 | 10/10 | 260/260 |
| thread WW | 4/4 | 6/6 | 11/10 | 7/7 | 17/18 | 7/4 | . | 0/3 | . | 52/52 (decision 12 re-homes) |
| thread NW | . | 2/3 | 4/5 | 6/4 | 8/8 | 1/1 | 1/1 | 4/4 | . | 26/26 (decision 17) |
| wonders WW | 3/3 | 4/4 | 6/6 | 7/7 | 10/10 | 10/10 | 6/6 | 2/2 | . | 48/48 |
| infill REG | 5/7 | 8/9 | 13/15 | 15/15 | 39/40 | 28/28 | 7/7 | 9/9 | . | 124/130 (decision 28) |
| civics | 1/1 | 2/2 | 1/1 | 6/6 | 17/20 | 13/13 | 9/9 | 2/2 | . | 51/54 (decisions 11, 21) |

## 3. The tech plan against the game as it is now, and the weave dry run - clean but for item 1

- **What round 13 changed in the tech tree: nothing.** The 1,484 TechInfos, their columns, rows, eras and flags, and
  the cost table are identical to the base the plan was made on. No tech file is newer than that base. The live tree
  is exactly round 12's emitted weave: pristine core + `content\r12\weave\out` patch + TX module = live, 0 of 1,484
  differ.
- **The planner's rows are the plan.** All 112 rows of `plan\techs_r14.tsv` equal the rows in the planner's weave
  copy in every field. The copy's rounds 7-12 rows equal round 12's installed plan except for item 1.
- **Dry run** in round 14's own copy `plan\_work\wv\r14`. It is the planner's r12x plus three things: `MOD` and `OUT`
  corrected, round 14's thread codes counted as text batches, and the module header marked "DRY-RUN CANDIDATE"
  (`weave_conf.py`, block at the end). It also has round 12's `apply_core_patch_techs.py`, and a read-only staging
  view (`make_view_r14.py`: author tables and GameText of `HZ\staging` plus round 14). Results:
  `check` 0 violations. `layout` gives a grid and change list byte-identical to the planner's (1,596 techs: 652 pack,
  681 existing shifted, 377 with changed prerequisites). `emit` writes 652 techs; every tech has author data, and
  0 placeholder texts are needed (all round-14 tech texts are staged). `verify` passes 55 checks with 0 failed
  (patch, idempotence, damage detection, revert to the original bytes).
- **Candidate in `content\r14\weave_out\`:** `Horizons_TX_CIV4TechInfos.xml` (652 techs), `core_patch_techs.json` +
  `apply_core_patch_techs.py` (681 moves, 419 prerequisite lists), the placeholder file (empty), `emit_summary.json`,
  `grid_after.tsv`, `changes_existing.tsv`, `columns.tsv`, `pruned_ands_r12.tsv`, `amendments_r12.tsv`,
  `check_last.txt`, `verify_last.txt` and `independent_check.txt`.
- **Independent check** (`T\weave_dryrun_check_r14.py`, its own parser): pristine core + candidate patch + candidate
  TX module = 1,596 techs.
  - Structure: one enabled tech per cell; every prerequisite exists, is enabled and stands to the left.
  - Reachability fixpoint: 1,476 of 1,476 enabled techs reachable (live: 1,364 of 1,364).
  - The 112 new techs: each in its plan cell, at column 46 or later (cut-off 40); none bGlobal or disabled; no
    bGlobal prerequisite; no leaf.
  - Existing techs: every one keeps its row and moves exactly by the seven new columns (after live 46, 60, 77, 95
    and three after 119).
  - Prerequisite changes: 73 ANDs added (38 core + 35 pack, as the plan says) and 24 arrows taken over by round-14
    techs (as the plan lists). The one other change is item 1.

## 4. Art - complete; sheets rebuilt

`T\art_check_r14.py`: 799 art rows (673 icons, 126 splashes) in 41 tables. Every master exists in its own
`out\r14_<b>\`, at round 13's sizes: `icon\` 64 x 64, `splash\` 720 x 480 (the sizes `promote` checks) and `big\`
192 x 192 (sheets only). There are **0 missing, 0 wrong size, 0 rendered twice with different bytes, and 0 stale
masters** (no master without a table row). `T\sheets_r14.py` (a copy of `r11kit.make_sheets`; no picture rendered)
removed the 123 old sheets, including every `_sel_` sheet, and wrote 110 sheets from the masters in table order:
`r14_<b>_icon_<n>.png` (15 per sheet) and `r14_<b>_splash_<n>.png` (6 per sheet). I looked at `r14_jf_icon_1.png`:
it shows pass-2 masters (the new staple mark). FIXLIST item "contact sheets are stale" is done.

## 5. Patch descriptions (not applied to shared tools)

**5a. Watch House -> core Sheriff's Office** (decision 24; proven by `T\xr_watch_house_dryrun.py`, log
`T\_round\xr_dryrun.txt`). Run it AFTER round 14 is installed (`replace_apply` reads the installed `Assets`):
1. `content\balance\replace\mapping.tsv`: append the row
   `BUILDING_HZ_WATCH_HOUSE	REPLACE	BUILDING_SHERIFFS_OFFICE	TECH_DEPUTIZATION	theme	policing / crime (round 14 ZJ, DECISIONS_R14 24)`.
   `candidates.tsv` needs no change: `plan()` uses only mapping rows and the game's entries.
2. `python tools\replace_apply.py plan`. Expected: "our buildings to edit: 307; replacement buildings rewritten: 118";
   `plan.json` entry for the Watch House `edits: []`; `targets_report.tsv` Sheriff's Office 24.7 -> 31.6, Police
   Station 28.6 -> 35.6, Police Precinct 57.7 -> 91.6.
3. Proof: compare the new `staging\XR\...\zDepend_Horizons_XR_CIV4BuildingInfos.xml` with the installed one, block by
   block. Exactly those three differ, and each differs only in the crime `iAmountPerTurn` (Sheriff's Office -45 -> -55,
   Police Station -50 -> -60, Police Precinct -95 -> -105). `python tools\replace_apply.py check <roots>` is clean.
4. Re-install XR with the game closed (`integrate.py`, as on 2026-11-18). Removing round 14: delete the row, re-run
   `plan`, re-install XR.

**5b. Language ladder row** (decision 21; proven in memory by `T\lang_ladder_proof.py`, log `T\_round\lang_proof.txt`):
- In `tools\validate_r11.py`, `LADDER_NAMES` (line 516), replace `'CIVIC_HZ_INTERSPECIES_ACCORD'` with
  `'CIVIC_HZ_LANGUAGE_REVITALIZATION'`.
  - The slot already holds `(56, 57)` in `LADDER_TABLE`. That slot belonged to the dropped Interspecies Accord, which
    is not in the game or in any tool (grep).
  - No other file changes. `tools\language_ladder.py` applies values only to CORE civics. The rung's own XML
    already carries 56/57.
- Proof with the patch: ZV gives ERRORS 0; the R14-LANG warning disappears; the ladder note reads
  `HZ_PLAIN_LANGUAGE@127=53/53 HZ_LANGUAGE_REVITALIZATION@137=56/57 UNIVERSAL_TRANSLATOR@148=61/61`.
  Without the patch: the same plus the R14-LANG warning.
- After the round-14 weave, `new_grid()` must read round 14's grid (step 4 below). The order stays the same:
  Language Models is at 144 and Universal Translator at 155 on the new grid.

## 6. Runbook "Stage B proper" (when DECISIONS_R14 says round 13 is installed and closed)

Every shared-tool change gets a `.bak_r14` copy first. After each step, run its proof and do not go on if it fails.
Baselines are in `T\_round\` (`run_summary.tsv`, `validate_UNIT.log`, `cost_*.log`, `facts.txt`, `art_check.txt`).

1. **Staging root.** Copy the 41 folders `content\r14\staging\<B>` to `HZ\staging\<B>` (`_work` included, as every
   round keeps it). In `T\hz_r14.py`, set `STAGING14` to `HZ\staging`. In `T\validate_r14.external_defs`, skip the
   second read (round 14 is then part of the chain's own read). Proof: `T\round_run_r14.py --skip-gen` and
   `round_facts_r14.py` reproduce the baselines line for line, with paths aside.
2. **Registry in the shared tools.** Write a new `tools\hz_r14.py` from `T\hz_r14.py` + `BATCHES_R14.tsv`, holding
   CODES (the 41) and `PACK_FILES {}`. Round 14 has no Python, no core patch of its own and no map. In
   `tools\integrate.py`, add a round-14 block after round 13's (lines 275-300, same form): `BATCHES += codes`,
   `R14_BATCHES`, `NEW_LAYOUT |= R14`, and a save note. Proof: `integrate.py status` lists 41 round-14 batches as
   staged and not installed; earlier rounds unchanged.
3. **Weave generation r14** in `content\r14\weave`, a copy of `content\r12\weave` (NOT the planner's copy).
   - `weave_conf`, profile r14:
     - `FROZEN_ROUNDS = (7, 8, 11, 12)`, `CURRENT_ROUND = 14`, `ROUNDS += (14,)`.
     - Plan `TECH_PLAN_R14.tsv` = round 12's installed plan + the 112 rows (round 14), built by
       `plan\_work\r14_rows.py`.
     - New columns allowed at era ends (the seven).
     - `MAX_ARROW_R14 = 3`, cut-off 39, round 14's threads as text batches.
     - Amendments (a round-14 row may append to an installed pack tech's ANDs; there are 35) are accepted as round 12's
       were; `INSTALLED_ICONS_SIDE_EFFECT` True.
   - Proof:
     - `check` 0 violations.
     - `emit`, then `verify` 55/0.
     - `T\weave_dryrun_check_r14.py`, with `OUT` pointed at the new out: 0 findings (item 1's CHANGE line gone).
     - A diff of the new TX module against `content\r14\weave_out`: only the River Basin Planning AND list and the
       header.
   - Tech unit: keep round 12's TX unit as `tools\tech_units\r12` (the remove path), the way round 11 swapped
     round 8's.
4. **Validator and cost view after the weave.**
   - `validate_r11.new_grid()` reads round 14's `grid_after.tsv`.
   - `global_techs()` also reads round 14's weave out. Round 14 has no bGlobal tech, but the path must be current.
   - Apply patch 5b.
   - `hz_r11` / `hz_r12.patch_cost_view` learn round 14's techs (cost_col of `plan\techs_r14.tsv`), so that
     `build_refs` prices them after the install.
   - Proof: `validate_r14` on all 41 gives ERRORS 0 and WARNINGS 5 (the R14-LANG line gone); `cost_r14 check`
     matches the baselines.
5. **Art build.**
   - In `art\build_art.py`: `R14_BATCHES` from `BATCHES_R14.tsv` (the 41 codes), `--r14` for `status` / `promote`
     (`rnd = 'r14'`, `out\r14_*\<mode>\`), and the manifest reads `art_<B>.tsv` from `staging\<B>\_work\` or
     `staging\<B>\` (painter modules `art\icons_r14_*.py`).
   - Proof: `promote --r14 --check` gives "799 requested ... 0 not painted, 0 of the wrong size", matching
     `T\_round\art_check.txt`. Then `promote --r14`, `pack`, `sheets`.
6. **Assembly and test stage.** `tools\assemble.py`: a round-14 block like round 13's (lines 446-457 and 689-701)
   that runs `validate_r14` over the wanted round-14 batches together, and copies the TX unit and patch of step 3.
   Proof: `assemble` OK; `test_stage.py install` on a test stage; the bench load test (the game loads; 0 lines in
   `Xml_MissingTypes.log`; every round-14 Type present).
7. **Bench soak** (FIXLIST): decision 30's civic questions (AI climbs each pack ladder; picks of Four-Day Week,
   Hazardous Waste Manifests, Race to the Moon; Detente upkeep), JP's `PrereqOrTerrain` loads, the ZK -> ZL edge,
   and the new columns drawn in the tech screen.
8. **Install** (game closed): `integrate.py install` for the round-14 batches, the TX unit and the core tech patch,
   with fingerprints before and after.
   Proof:
   - `apply_core_patch_techs.py check` reports "patched and current".
   - `build_refs_r14.py` shows 1,596 techs.
   - `weave_dryrun_check_r14.py` is green against the live tree.
9. **Watch House fold** (patch 5a) and an XR re-install.
10. **Catalogue, smoke steps, report.**
   - Remove path, in order: remove round 14's batches, put the r12 TX unit and patch back, delete the mapping row,
     re-plan and re-install XR.

## Files of this preparation (all under `content\r14`)

- **Tools** (`tools\`): `run_guarded.py`, `round_run_r14.py`, `round_facts_r14.py`, `build_refs_now_r14.py`,
  `weave_dryrun_check_r14.py`, `art_check_r14.py`, `sheets_r14.py`, `xr_watch_house_dryrun.py`,
  `lang_ladder_proof.py`; changed: `cost_r14.py`.
- **Logs:** `tools\_round\` (pass 1 on the old base in `_round\pass1\`).
- **Sandbox:** `tools\_stageb\xr\`.
- **Weave copy:** `plan\_work\wv\r14\`.
- **Candidate:** `weave_out\`.
