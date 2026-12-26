# The round-8 copy of the tech weave tool - what changed against `content\r7\weave` (Stage 1, 2026-11-14)

Copied from `HZ\content\r7\weave` (scripts only; not `__pycache__`, `out`, `pics` or the generated tables, which the
copy writes itself). Round 7's folder is untouched. Every path the copy reads or writes now comes from ONE file,
`weave_conf.py`; outside `content\r8\weave` it only READS the pristine core tech file
(`Assets\XML\Technologies\CIV4TechInfos.xml.pre-horizons.bak` while the live file is patched), the authors' tables and
staged texts under `HZ\staging`, the coordinator's draft `content\r8\TECH_DRAFT_R8.tsv`, and it WRITES only
`content\r8\TECH_PLAN_R8.tsv`. `verify` still runs the patch script's read-only `check` against the live game folder,
as round 7's did.

## 1. Files of the folder

| file | what |
|---|---|
| `weave_conf.py` | NEW. All paths and constants that differ between round 7 and the extended weave; two profiles (below) |
| `weave_src.py` | round 7's decisions, **byte-identical** to round 7's (sha256 `07bb6766...be643`, checked by `build`) |
| `weave_src_r8.py` | NEW. Round 8's decisions: `COLUMNS` (old-column numbering) and `NEW` (`N(...)`, same signature as round 7) |
| `inputs\tech_graph.tsv` | copy of `content\r7\tech_graph.tsv` (the UNWOVEN core tree, 944 techs; it describes the backup, so it stays valid) |
| `r7_frozen\TECH_PLAN_R7.tsv` | copy of round 7's final plan as installed: the FREEZE reference |
| `r7_frozen\TECH_PLAN_R7_draft.tsv`, `TECH_RENAMES_R7.tsv` | round 7's draft and renames (build rebuilds round 7 from them) |
| `techweave.py`, `weave_build.py`, `weave_emit.py`, `weave_report.py`, `weave_report5.py`, `explore_*.py` | edited as listed in section 3 |
| `apply_core_patch_techs.py`, `weave_render.py`, `weave_questions.py`, `explore_cell.py`, `draft_feasibility.py` | unchanged copies (`apply_core_patch_techs.py` byte-identical: sha256 `4e1a919f...`) |
| `regress_r7.py` | NEW. The Stage-1 proof (section 4); log `regress_r7_last.txt` |
| `freeze_selftest.py` | NEW. 17 negative tests of the freeze and the new rules (section 5) |
| `_regress_r7\` | output of profile r7 (plan, tables, `out\`, logs); `_logs_r8\` logs of the profile-r8 run |

## 2. Profiles (`HZ_WEAVE_PROFILE`)

* **r8** (default, the real one): plan `content\r8\TECH_PLAN_R8.tsv`; `columns.tsv`, `grid_after.tsv`,
  `changes_existing.tsv`, `deviations.tsv` / `pruned_ands.tsv` (round 7's) + `deviations_r8.tsv` / `pruned_ands_r8.tsv`,
  `pics\`, `out\`, `verify_last.txt`, `_verify\` in `content\r8\weave`.
* **r7** (regression only): the round-7 block alone, written exactly as round 7 wrote it, into `weave\_regress_r7\`.
* `HZ_WEAVE_R8_EMPTY=1`: profile r8 with the round-8 block taken as empty (the regression run; the coordinator's
  `TECH_DRAFT_R8.tsv` already exists, 142 rows, and is otherwise read).

## 3. Every constant / rule generalised (for the matching edits in `HZ\tools`)

| was (round 7) | now | where |
|---|---|---|
| `R7 = dirname(HERE)` = `content\r7`; `GRAPH`, `PLAN`, `DRAFT` there | `weave_conf`: `GRAPH = inputs\tech_graph.tsv`, `PLAN = content\r8\TECH_PLAN_R8.tsv`, `R7_DRAFT`, `R7_RENAMES`, `R8_DRAFT = content\r8\TECH_DRAFT_R8.tsv`, `R8_RENAMES` (optional) | techweave.py 37-51, weave_build.py |
| plan file name `TECH_PLAN_R7.tsv` (also in messages) | `conf.PLAN_NAME` = `TECH_PLAN_R8.tsv` | weave_emit.py (author tables, verify) |
| `PLAN_FIELDS` (12 columns) | + `round` as the LAST column (7 or 8); `load_plan` reads a missing `round` as 7 | techweave.py |
| `COLUMN_FIELDS` of `columns.tsv` | + `round` (LAST); `load_columns.frozen` = round-7 columns per old column | techweave.py |
| `Columns(before, inserted)`, cost of an inserted column = geometric share of its gap | `Columns(before, inserted, frozen)`: round 7's columns are the FIRST k of their gap and keep round 7's cost; a round-8 column in the same gap stands right of them, priced between round 7's last column and the next old column (identical to round 7's rule wherever round 8 adds nothing) | techweave.py `Columns.cost_of` |
| every new-to-new link declared as `:n` on BOTH sides | a round-8 tech that requires a ROUND-7 tech is declared on the round-8 side only (the round-7 row is frozen, its `required_by` included) | techweave.py `expected_after` |
| - | new rule **frozen** in `check` (and so in `emit` / `verify`): every round-7 row equal to `r7_frozen\TECH_PLAN_R7.tsv` in every field but `x_new`; all 141 Types present, marked round 7 | techweave.py `frozen_violations` |
| `weave_build.cmd_build` (one block) | `build_block(round, ...)`: round 7 rebuilt from `weave_src.py` alone (exactly round 7's code path, nothing of round 8 can reach it), then round 8 on top; build refuses a `to` naming a round-7 tech and a form a / b that would take a round-7 tech out of a core tech's list; `(R8)` marks in draft names are ignored | weave_build.py |
| module header comment: "round 7 Tapestry ... content/r7/TECH_PLAN_R7.tsv ... content/r7/weave/techweave.py" | `conf.MODULE_HEADER` (profile r8: "round 7 Tapestry + round 8 Crescendo", r8 paths) | weave_emit.py `module_xml` |
| `core_patch_techs.json` "about": "Round 7 tech weave: ..." | `conf.PATCH_ABOUT` ("Round 7 + round 8 tech weave: ...") | weave_emit.py `patch_data` |
| file names `Horizons_TX_CIV4TechInfos.xml`, `Horizons_TX_placeholder_CIV4GameText.xml`, `apply_core_patch_techs.py`, `core_patch_techs.json`, batch **TX** | **kept** (`conf.MODULE_XML`, `conf.PLACEHOLDER`, `conf.WEAVE_BATCH`): the tech unit is swapped as a whole, the new module file overwrites the old one in place and never coexists with it | weave_conf.py |
| staged texts of new techs searched in every staging folder whose name is two letters starting with `T` | `conf.is_text_batch(name)`: the same + `conf.R8_TEXT_BATCHES` (round 8's batch codes - to fill in at Stage 3) | weave_emit.py `staged_text_keys` |
| `THREAD_DEFAULTS`: the 19 round-7 threads | `+ conf.R8_THREAD_DEFAULTS` (round 8's threads - to fill in at Stage 3; until then the fallback default) | weave_emit.py |
| `OUT = weave\out`, `VERIFY_LOG`, scratch `weave\_verify`, `PICS`, report `TECH_WEAVE_REPORT.md` | `conf.OUT`, `conf.VERIFY_LOG`, `conf.VERIFY_SCRATCH`, `conf.PICS`, `conf.REPORT` (`TECH_WEAVE_REPORT_R8.md`) | weave_emit.py, weave_report*.py |
| `weave_report.py` prose | still round 7's text (only its paths changed); the round-8 report is Stage 2's | weave_report.py |

What `HZ\tools` will need (the tools engineer's edits; exact list at Stage 3):

* `hz_r7.py`: `PLAN` -> `content\r8\TECH_PLAN_R8.tsv` (it reads by header, so the extra `round` column is harmless);
  `COLUMNS` -> `content\r8\weave\columns.tsv` (same); `TECHWEAVE` -> `content\r8\weave\techweave.py`;
  `EXPECTED_TECHS` 141 -> 141 + round 8's count; `THREADS` + round 8's thread codes (`load_plan` refuses unknown
  threads, line 181); `DRAFT` - round 7's draft is only consulted while the plan is short of `EXPECTED_TECHS`;
  `plan_position`: a round-8 column in a gap round 7 used changes `m`, i.e. the `pos` of round-7 techs (cost is not
  affected; keep round-7 rows of `cost_columns.tsv` frozen).
* `core_units.py:62` `weave_out()` default and `:150` message, `integrate.py` (messages lines 38-40, 398, 406),
  `assemble.py:39` `WEAVE`, `test_stage.py:30`, `hz_validate.py` / `hz_validate_r7.py` (paths and messages naming
  `content/r7/weave` and `TECH_PLAN_R7.tsv`), `gen_ty.py:174-175`, `rehome_dryrun.py:37`, `build_cost_columns.py`.

## 4. The regression proof (`python regress_r7.py`, log `regress_r7_last.txt`, 22 s)

Profile r7: `build`, `layout`, `check`, `emit`, `verify` all exit 0; BYTE-IDENTICAL to round 7: `TECH_PLAN_R7.tsv`
(sha256 7ca67b88...), `columns.tsv`, `deviations.tsv`, `pruned_ands.tsv`, `grid_after.tsv`, `changes_existing.tsv`,
`out\Horizons_TX_CIV4TechInfos.xml` (5b0d9c2c...), `out\core_patch_techs.json` (b448b6a2...),
`out\apply_core_patch_techs.py`, `out\Horizons_TX_placeholder_CIV4GameText.xml`; `check` output = round 7's
`check_last.txt` (0 violations); `verify` 55 checks, 0 failed, every check line equal to round 7's `verify_last.txt`.

Profile r8 with no round-8 entries: all five steps exit 0, and the outputs equal round 7's except, down to the byte:
* `TECH_PLAN_R8.tsv` and `columns.tsv`: one more column, `round` (all 7); with it cut off, byte-identical.
* `Horizons_TX_CIV4TechInfos.xml`: line 2 only, the header comment ("round 7 Tapestry + round 8 Crescendo", the paths
  `content/r8/TECH_PLAN_R8.tsv` and `content/r8/weave/techweave.py`); the other 4,846 lines identical.
* `core_patch_techs.json`: the lines `"about"` (rounds 7 + 8) and `"plan_sha256"` (d4993d64... = the plan file with its
  `round` column); every tech line identical. The live game's patch `check` against it says "patched and current".
* `verify`: 55 checks, 0 failed, every line identical but the plan file name. `emit_summary.json` differs in its time
  stamp and `plan_sha256` (it is metadata, not part of the unit).

## 5. How round 7 is kept apart (decision of Stage 1)

* **Two source blocks**: `weave_src.py` (round 7, frozen by sha256) and `weave_src_r8.py` (round 8). Build makes round 7
  from its block ALONE - the same code path as round 7's build, with round 7's draft and renames - and round 8 on top.
* **One plan with a `round` column** (last column): round-7 rows first, in round 7's order, then round 8's.
* **The freeze** (rule `frozen` of `check`, run again inside `emit` and `verify`, and by `build`): each round-7 row equals
  `r7_frozen\TECH_PLAN_R7.tsv` in every field except `x_new` - Type, name, era, row, cost, cost_col, OR, AND,
  required_by, note. So: round-8 techs may REQUIRE round-7 techs, but no round-7 tech may require a round-8 tech, no
  round-8 tech may take a round-7 tech out of a core tech's list (forms a / b), and a draft `to` naming a round-7 tech
  must be replaced by a core dependent (a deviation with its reason). Round 7's own effects on core techs therefore
  stay as they are (the declared forms of the frozen `required_by` must still be found in the graph).
* **Columns**: round 8 numbers its columns in OLD numbering like round 7; in a gap round 7 used, round 8's column is
  `'<a>+2'`, right of round 7's, and round 7's keeps its cost (section 3).
* `freeze_selftest.py`: 17 of 17 pass - a changed and / or / required_by / cost / cost_col / y / name / note of a
  round-7 row, a missing, renamed or re-labelled round-7 Type are each caught; x_new may move; the column-cost rule keeps
  round 7's "25+" at 175 (it would become 171 without the freeze) and prices a round-8 "25+2" at 181 (< 187); a round-8
  tech may require a round-7 tech without touching the round-7 row, while inside round 7 the old two-sided rule holds.

## 6. Open for Stage 2 (known now)

* The tool's rules `required` (every new tech has a dependent; every new tech is on the mandatory path to
  `TECH_KARDASHEV_ASCENSION`) would reject the LEAF technologies of thread FR (new religions); they need an explicit
  leaf exception (a marker in `weave_src_r8.py`, checked against the tags of the 29 live religion techs).
* `MIN_PER_NEW_COLUMN`, `MAX_ARROW`, the gateway and cost-rise rules apply to round 8 unchanged.
* `weave_report.py` still writes round 7's prose: Stage 2 writes `TECH_WEAVE_REPORT_R8.md` with its own writer.

## 7. Stage 2 additions (2026-11-14)

* Plan column `leaf` (LAST, after `round`): 1 = religion founding tech. `check` rule `leaf`: nothing may require it and
  it is not on the mandatory path; the rules "needs a dependent" / "chain ends in an existing tech" / "mandatory for
  the capstone" skip leaves. `regress_r7.py` now compares the first twelve plan columns.
* `weave_conf.R8_LEAF_TABLES` (staging FA, FB `techs_*.tsv`: their rows are the leaves' draft rows, `leaf_under` =
  OR then ANDs) and `R8_SKIP_THREADS` = ('D',) (Stage 2b rows skipped by build until placed).
* `N(..., leaf=True, era='RENAISSANCE')` in `weave_src_r8.py`; build records an era change as deviation kind `era`.
* `layout` writes the `round` of each inserted column.
* Placement tools: `place_r8.py` (writes `weave_src_r8.py`; geometry, mandatory-path and icon rules), hand decisions
  in `place_r8_ovr.py`, `explore_r8.py` (clean sources per unplaced tech), `r8_analyze.py`, `weave_report_r8.py`.
* For `HZ\tools`: `hz_r7` THREADS must also know FA FB and the 20 C* codes (+ D* at 2b); EXPECTED_TECHS = 290 now
  (141 + 149), 316 after 2b if all 26 destinies are placed.

* Part 2b placed in the same plan (2026-11-15): `R8_SKIP_THREADS` is now ('#',) (nothing skipped); the plan holds 316 techs (141 + 175), so `EXPECTED_TECHS` = 316 and `THREADS` += DS DV DG DC DK DF.


## 8. Repair pass of the arrow sources (2026-11-15)

* `weave_src_r8.py` is now generated by `_rep_apply.py` = `_valid_0012\weave_src_r8.py` (the 00:12 placement) + the hand
  edits in `_rep_edits.py` / `_rep_edits_b.py`; `./_rep_run.sh` = apply + build + layout + check. `place_r8.py` refuses
  to overwrite the source unless given `--force-overwrite`. Report: `REPAIR_REPORT_R8.md`. No change to the tools'
  rules or to what `HZ\tools` must do (EXPECTED_TECHS stays 316).

## 9. Stage 3 (2026-11-15; FINAL emit 09:37 after all reviews): the emitted tech unit - what `HZ\tools` must know (for r8-tools-int)

`python techweave.py emit` then `verify` (FINAL run 09:37: emit without warning or rejection, verify 55 checks, 0 failed,
not stale, `verify_last.txt`; plan sha256 c3804bb87ad32965...). Output in `content\r8\weave\out`,
same file names and batch code (TX) as round 7, so the new unit replaces the installed one in place:

| file | content | sha256 |
|---|---|---|
| `Horizons_TX_CIV4TechInfos.xml` | 316 TechInfo (141 round 7 + 175 round 8); 310 with `bTrade` 1; the 6 religion leaves (FA: The Dreaming, Bon, Mithraism; FB: Manichaeism, Spiritism, Gaianism) with `Advisor` ADVISOR_RELIGION, `bGlobal` 1, `FirstFreeProphet` UNIT_PROPHET and NO `bTrade`, as all 29 live founding techs | 5fe6077e3638c30a... (09:37) |
| `core_patch_techs.json` | 681 existing techs move (iGridX), 259 prerequisite lists change; plan_sha256 c3804bb8... | f8a007cbcc38efe4... (unchanged since 08:54) |
| `apply_core_patch_techs.py` | byte-identical to round 7's (`check` / `apply` / `revert`); on the live file it now says "patched but stale" (round 7's patch): `apply` rebuilds from `CIV4TechInfos.xml.pre-horizons.bak` | 4e1a919feac8a856... |
| `Horizons_TX_placeholder_CIV4GameText.xml` | 0 keys: all 1264 text keys of the 316 techs are staged in the thread batches | c04d9567700bcca7... |
| `emit_summary.json` | metadata (47 author tables, 0 techs on defaults, 0 rejected, 0 warnings, 60 effects, 0 placeholders) | 9fdd0a524539f786... (time stamp only) |

Edits `HZ\tools` needs (section 3 made concrete; line numbers as surveyed 2026-11-14):
1. `hz_r7.py`: `PLAN` -> `content\r8\TECH_PLAN_R8.tsv` (two extra columns at the END: `round` 7/8 and `leaf` 1 = religion
   leaf; read by header); `COLUMNS` -> `content\r8\weave\columns.tsv` (extra last column `round`); `TECHWEAVE` ->
   `content\r8\weave\techweave.py`; `EXPECTED_TECHS` 141 -> **316**; `THREADS` (line 50; `load_plan` refuses unknown
   threads, line 181) += the 28 round-8 codes: CA CB CS CT CI CL CF CM CW CV CD CH CR CU CP CZ CG CC CO CN (threads),
   DS DV DG DC DK DF (destinies), FA FB (faith leaves); `DRAFT` only matters while the plan is short (round 8's is
   `content\r8\TECH_DRAFT_R8.tsv`). `plan_position`: round-8 columns stand right of round 7's in the same gap
   (`70+1`..`70+4` after round 7's `70+`), which shifts `pos` of round-7 techs; cost is not affected - keep the round-7
   rows of `cost_columns.tsv` frozen and take round 8's cost from the plan (`cost`, `cost_col`).
2. Any validator that wants every module tech required by something, on the capstone's mandatory path, or with
   `bTrade` 1 must exempt the 6 plan rows with `leaf` = 1 (nothing may require them; `check` rule `leaf`).
3. Paths / messages naming `content/r7/weave` or `TECH_PLAN_R7.tsv`: `core_units.py:62` (`weave_out()`) and `:150`,
   `integrate.py` 38-40 / 398 / 406, `assemble.py:39` (`WEAVE`), `test_stage.py:30`, `hz_validate.py`,
   `hz_validate_r7.py`, `gen_ty.py:174-175`, `rehome_dryrun.py:37`, `build_cost_columns.py`.
4. Texts: emit decides placeholders from what is STAGED (`conf.R8_TEXT_BATCHES` = the 28 codes, plus round 7's T*).
   Install the 28 batches' GameText together with TX, or the techs of a missing batch show raw keys. The 6 extra keys
   `TXT_KEY_TECH_HZ_<faith>_ADJECTIVE` (FA, FB) are religion adjectives, not tech keys.
5. Staleness: author data (advisor, flavours, effects) is read from `staging\<thread>\techs_<thread>.tsv` at emit time
   (CG's table appeared on the morning of 2026-11-15). After any change there or in staged tech texts: `techweave.py
   emit`, then `verify` (it ends STALE otherwise). Never run `regress_r7.py` after an emit: its part B rewrites `out\`
   (and the plan) with a round-7-only run; if it was run, `./_rep_run.sh` then emit + verify restore everything.
