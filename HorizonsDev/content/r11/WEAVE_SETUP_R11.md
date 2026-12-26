# Round 11 - the weave tool, ready for a third generation (weave engineer, 2026-11-28)

`HZ\content\r11\weave` = round 8's weave scripts + one profile **r11** (the only one; `HZ_WEAVE_PROFILE` unset or `r11`).
Rounds 7 and 8 are installed and frozen: `build` does NOT rebuild them from `weave_src.py` / `weave_src_r8.py` (kept as
records) but CARRIES their 316 rows from `weave\r8_frozen\TECH_PLAN_R8.tsv` (= `content\r8\TECH_PLAN_R8.tsv`, sha256
c3804bb8..., checked) and their 27 columns from `r8_frozen\columns_R8.tsv`; only `x_new` may change. Round 11's rows
come from `weave_src_r11.py` + the coordinator's `content\r11\TECH_DRAFT_R11.tsv`. Output: `content\r11\TECH_PLAN_R11.tsv`
(today = round 8's plan byte for byte: 0 round-11 rows) and `weave\out\` (same five file names as rounds 7 / 8).

## 1. How the architect works (commands in order, in `content\r11\weave`)

    python survey_r11.py [--cells]      capacity, era ends, clean rows (writes survey_r11.txt); --cells lists every free cell
    (edit weave_src_r11.py: COLUMNS + N(...) rows)
    python techweave.py build           -> ..\TECH_PLAN_R11.tsv, columns.tsv, deviations_r11.tsv, pruned_ands_r11.tsv
    python techweave.py layout          -> grid_after.tsv, changes_existing.tsv, columns.tsv (derived fields)
    python techweave.py check > check_last.txt      exit 1 on any violation
    python techweave.py render          pictures into weave\pics (55 PNGs: per era part, overview_after / _before)
    python techweave.py emit            -> weave\out (reads staging\<thread>\techs_<thread>.tsv and staged texts)
    python techweave.py verify          55 checks on a scratch copy; log verify_last.txt
    python regress_r8.py                any time: proves the tool still reproduces round 8 (writes only weave\_regress_r8)
    python selftest_r11.py              single-fault tests of the round-11 rules
`techweave.py report` is gone (round 7's prose; model for a writer: `content\r8\weave\weave_report_r8.py`); round 8's
placement helpers (`place_r8.py`, `place_r8_ovr.py`, `explore_r8.py`) were NOT copied (they hard-wire round 8).

**Row format** (full text at the top of `weave_src_r11.py`):
`N(type, slot, row, or_, and_=(), to=(), dev=None, leaf=False, era=None, thread=None, name=None, note='')`.
`slot` in OLD numbering (live = old for 1-25): `'40'` an existing column, `'31+2'` the 2nd inserted column after old 31
(round 8's `'31+'` is the 1st; round 11's columns stand RIGHT of the earlier rounds' in a gap and keep those columns'
slots and costs). `COLUMNS = [(old_col, note), ...]`. `or_` / `and_` / `to` take display names, `TECH_` Types or the
draft's form "Name (TECH_TYPE)". `to` = CORE dependents with form `a` / `b` / `c` (as rounds 7-8); round-11 dependents
are found by themselves (form n). Draft rows: `batch` is the plan's `thread`; `priority` `spare` rows (64 today) are
optional - used only when they have an entry (`weave_conf.R11_SKIP_PRIORITIES`; `R11_SKIP_THREADS` like round 8's);
the 212 `must` rows each need an entry or build lists a problem. A difference from the draft needs `dev='reason'`.

## 2. Rules of `check` (all of round 8's are kept; new ones marked NEW)

One OR (the arrow) strictly left; 0-3 ANDs; arrow span: round 7 rows 3, round 8 rows 8, round 11 rows
`MAX_ARROW_R11` = 8 (weave_conf; my assumption = round 8's, the coordinator may lower it); one tech per cell, odd rows
1-19, no arrow through a cell, no tangles; era gateway a necessary ancestor, no later gateway; every non-leaf new tech has
a dependent, a chain to an existing tech and lies on the mandatory path to `TECH_KARDASHEV_ASCENSION`; nothing optional
becomes mandatory; never easier; `MIN_PER_NEW_COLUMN` 3; one era / one cost per column, cost rises left to right.
* NEW `frozen`: rows of rounds 7 + 8 = `r8_frozen\TECH_PLAN_R8.tsv` in all 14 fields but `x_new` (round 7 also against
  `r7_frozen\TECH_PLAN_R7.tsv`, in force); no round-11 `to` naming a round-7 / round-8 tech, no form a / b taking one out.
  A round-11 tech MAY require round-7 / round-8 / core techs (declared on its own side only).
* NEW `cutoff` (`CUTOFF_COL` = 24, DECISIONS_R11 3): no round-11 tech at column <= 24; every tech of live columns 1-24
  stays where it is installed and nothing new arrives there (so no column is inserted at or before 24); no tech at
  column <= 24 gains or changes a prerequisite (compared with the plan minus its round-11 rows).
* NEW `column`: a round-11 column only right of an era's LAST old column (`R11_COLUMNS_AT_ERA_ENDS`).
* CHANGED `arrow`: a frozen row's arrow lengthened only by round-11 columns is reported as information (like a core arrow).
* Costs: one cost LAYER per round in a gap (`Columns.cost_of`): the k-th of the f columns of a layer costs
  `lo * (right/lo) ** (k/(f+1))`, lo = the previous layer's last column (or old a), right = old a+1. With round 7 / 8
  layers this is exactly round 8's rule; an existing column keeps its cost (old column cost, about +5 % per column,
  +20-30 % at gateways); content is priced by `cost_col` (= old a for an inserted column), never by the live column.

## 3. Proof lines (2026-11-28)

    regress_r8.py   (log weave\regress_r8_last.txt) - build / layout / check / emit / verify all exit 0, then:
    SAME   plan = content\r8\TECH_PLAN_R8.tsv; columns.tsv; grid_after.tsv; changes_existing.tsv; out\apply_core_patch_techs.py;
           out\Horizons_TX_placeholder_CIV4GameText.xml (byte-identical)
    SAME*  out\Horizons_TX_CIV4TechInfos.xml   line 2 only (header: "+ round 11 Grandeur", r11 paths) of 10765
    SAME*  out\core_patch_techs.json           key "about" only; plan_sha256 and every tech identical
    SAME*  out\emit_summary.json               "generated" + the hashes of the two files above
    SAME   check output = content\r8\weave\check_last.txt;  SAME* verify: 55 checks, every line equal (plan name aside)
    SAME   installed module file = content\r8\weave\out (5fe6077e); = ours with line 2 put back
    SAME   installed core CIV4TechInfos.xml = OUR patch applied to the pre-horizons backup (9c28ee51); live check
           "patched and current"            ->  REGRESS R8 OK
    selftest_r11.py -> SELFTEST R11: 22 of 22 pass (log selftest_r11_last.txt: S1-S9 one fault each for the new rules,
           O1-O6 old rules on a round-11 row, P0-P5 valid cases incl. cost layers);  real check -> violations: 0
No later tool touched the tech files: the installed module and core file are exactly round 8's emit (both install
fingerprints r8 and r10 agree); `trait_tech_free.py` / `flu_gate.py` / `language_ladder.py` edit other files.

## 4. Capacity (survey_r11.txt; columns right of live 24, without gateway columns and the capstone column 164)

| era | live cols | free cells | clean free | era end (old) -> 1st new live x | clean rows of a new column | OR arrow into next gateway | 1 new column costs |
|---|---|---|---|---|---|---|---|
| Ancient | 19-33 | 10 | 3 | 31 -> 34 (round 8's 31+ there) | 9 (all but 11) | Monarchy 2 | 387 |
| Classical | 34-44 | 23 | 11 | 40 -> 45 | 9 (all but 9) | Paved Roads 2 | 1,004 |
| Medieval | 45-55 | 19 | 9 | 49 -> 56 | 9 | Anatomy 2 | 2,143 |
| Renaissance | 56-69 | 25 | 13 | 60 -> 70 | 9 | Representative Democracy 2 | 4,725 |
| Industrial | 70-84 | 29 | 12 | 70 -> 85 (4 round-8 columns there) | 9 | Radio 5 | 8,946 |
| Atomic | 85-104 | 50 | 13 | 85 -> 105 (3 there) | 9 | Composites 4 | 18,821 |
| Information | 105-122 | 61 | 16 | 98 -> 123 (2 there) | 9 | 3 arrows of 3 | 34,205 |
| Nanotech | 123-136 | 22 | 11 | 109 -> 137 (2 there) | 9 | 6 arrows of 3 | 59,289 |
| Transhuman | 137-149 | 25 | 15 | 122 -> 150 | 6 (1 11-19) | 2 arrows of 1 | 107,107 |
| Stellar | 150-164 | 55 | 36 | - (no era end) | - | - | - |
| total | | 319 | 139 | | | | |

"Clean" = no existing arrow passes through the cell (a new tech there is a `crossing` violation). Each column inserted at
an era end lengthens every arrow crossing it - the next gateway's arrow among them - by one. Inside eras right of 24, 71
of 103 boundaries have NO clean row, 11 have one: era ends are the only real room (part C of the survey).
Two, three columns in one gap: costs 2 / 3 values between the left and right column (part B), e.g. Industrial 8,897 /
8,995. Historical density: round 7 put 3.8 techs into each of its new columns, round 8 4.2 (r8_frozen columns).

**Where 185 fit** (spread like the draft's 212 `must` rows: Ancient 4, Classical 14, Medieval 17, Renaissance 31,
Industrial 39, Atomic 34, Information 17, Nanotech 17, Transhuman 11, Stellar 1): at the very least **13 new columns**
(every clean free cell used, 9 per new column): Ancient 1, Classical 1, Medieval 1, Renaissance 2, Industrial 3, Atomic 3,
Information 1, Nanotech 1, Transhuman 0, Stellar 0 -> 177 live columns. Realistically (about 60 % of the clean cells
usable, 4-5 techs per new column as in rounds 7-8) **about 28**: Ancient 1, Classical 2, Medieval 3, Renaissance 5,
Industrial 7, Atomic 6, Information 2, Nanotech 2, Transhuman 0-1 -> about 192 live columns. All 212 `must` rows: about
31 (195 columns). Industrial and Atomic carry the load: 7 more Industrial-end columns make Radio -> Atomic Lifestyle span
12 columns (now 5), Atomic's 6 make Composites -> Information Lifestyle 10.

## 5. The tech screen beyond 164 columns

`Assets\Python\Screens\Advisors\CvTechChooser.py` (patched twice by us: `.pre-hide-disabled.bak`, `.pre-r7-scrollfix.bak`;
neither touches widths) has NO column limit and no hard-coded scroll width: `maxX = (largest visible iGridX + 1) *
xCellDist` (lines 251-265), `addScrollPanel(..., self.maxX + self.xCellDist, ...)` (133), `xCellDist = CELL_GAP (72) +
wCell`, `wCell = 128 + xRes/6` (231-233), `scrollTo` clamps to `maxX - xRes - minX` (1175), the minimap scales by
`(xRes - 100) / (maxX - minX)` (275). At 1920 px: 520 px per column, 164 columns = 85,800 px (already above 65,535, so no
16-bit limit has bitten), 192 columns = 100,360 px; minimap cells shrink from about 11 to 9.5 px. The DLL only stores
`iGridX` (CvInfos.cpp 1466, no bound). So nothing must change for about 185-195 columns; UNVERIFIED in the game - one
bench picture run (scroll to the far right, Kardashev visible and clickable, minimap lens) after the first test stage.
If a limit appears, the lever is `wCell` (line 231).

## 6. Open risks

* The draft has 212 `must` + 64 `spare` rows, more than "about 185": the coordinator's cut decides the column count.
* Long gateway arrows at the Industrial and Atomic ends (above); frozen round-7 arrows (limit 3) lengthened by round-11
  columns are only reported - a picture review should judge them.
* Stellar can get no column (no era end left of the capstone); 36 clean cells are there for its 1 draft tech. Lifting
  the era-end rule (`R11_COLUMNS_AT_ERA_ENDS = False`) would open Stellar interior boundaries (old 129: 5 clean rows,
  old 134: 8) and the rest of section C - a coordinator decision.
* The round-11 unit REPLACES the installed one (same file names); content gated on a `TECH_HZ_*` the unit lacks would be
  free from turn 0 - keep the gather / install refusals.
* `tools\tech_units\r8` holds the fonts AS INSTALLED NOW (= fingerprint_after_install_r10; rounds 9-10 changed them after
  round 8's fingerprint) - right for a round-11 removal, which must give the pre-round-11 state.

## 7. Round 8's unit archived (`tools\archive_r8_unit_r11.py`, run 2026-11-28 04:22; `--check` re-compares)

`tools\tech_units\r8`: final\weave's five files (= content\r8\weave\out) + `unit.json` (round-7 form, round 8) +
`installed\Assets\...` (core file 9c28ee51, its pre-horizons backup 00968807, module 5fe6077e) + `fonts\` (GameFont.tga
fea99e2f, GameFont_75.tga 627e0c9f, `unit.json`) + `MANIFEST_SHA1.txt` (sha1, sha256, size, origin). Proven first:
module = installed, patch on a scratch copy of the backup = installed core, tech files = fingerprints r8 and r10.

## 8. What a later engineer must still change (not done here)

* `tools\hz_r7.py` `PLAN` / `COLUMNS` / `TECHWEAVE` (37 / 41 / 46) -> `content\r11\TECH_PLAN_R11.tsv`, `content\r11\weave\columns.tsv`, `content\r11\weave\techweave.py`.
* `tools\hz_r7.py` `EXPECTED_TECHS` (47) 316 -> 316 + round 11's count; `THREADS` (50) += the round-11 codes (R?, L?); `DRAFT` -> TECH_DRAFT_R11.tsv.
* `tools\hz_r7.py` `plan_position`: round-11 columns stand right of rounds 7 / 8 in a gap (pos shifts; costs frozen).
* `tools\hz_r8.py` `R8` / `PLAN` (26 / 29) -> the round-11 plan (round 8's rows are in it unchanged); `THREADS` (38) += round-11 codes.
* `tools\assemble.py` `WEAVE_R8` (72) and its emit / verify block (273-281) -> a `WEAVE_R11` = `content\r11\weave`; docstring line 33.
* `tools\test_stage.py` `need_r8` (172) -> a round-11 test; `CU.weave_out(weave, 11)` (217).
* `tools\core_units.py` `R11_WEAVE_OUT` + `R8_UNIT` = `tools\tech_units\r8` beside `R8_WEAVE_OUT` / `R7_UNIT` (75-77).
* `tools\core_units.py` `weave_out(rnd=11)` (82-91), `tech_sources` message (179), `check --r11` (1284).
* `tools\core_units.py` `unit_round` (617-630): 'r8' = module sha of the ARCHIVED r8 unit, 'r11' = more techs than it.
* `tools\core_units.py` `archive_problems(R8_UNIT)` in `check`; a `font_put_r8` from `tools\tech_units\r8\fonts`.
* `tools\integrate.py` `unit_round_for` (620): 11 for any round-11 batch (rounds 9-10 stay on 8).
* `tools\integrate.py` `swap_back_needed` (2528) and its users (2542-2545, 2567, 2615-2618, 2717-2720, 2814-2815, 2985-2987): removing round 11 swaps back `tools\tech_units\r8`, not r7.
* `tools\integrate.py` messages 67, 87, 840, 1748 (round-8 unit / archive wording) and an install refusal when `tools\tech_units\r8` is missing or damaged.
* Also (PRIMER 3 item 4): `gen_ty.py` / `gen_ky.py`, `build_cost_columns.py` (old rows frozen), `rehome_dryrun.py`, the validators' plan paths.
