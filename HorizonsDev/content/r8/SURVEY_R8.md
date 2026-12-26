# Round 8 survey - the live game after round 7 (agent `r8-survey`, 2026-11-14)

All numbers come from the LIVE files (`Assets\XML` + every module the load file switches on, Horizons pack through
round 7 as installed 18:51 today), read with the round-7 loader (`tools\build_names_r7.py` `scan()`: load order,
sparse merges, `bForceOverwrite`, `ReplacementID` skipped, comments stripped). Nothing was run in the game.
Scripts live in `content\r8\research\r8-survey\`; re-run them after round 8 in this order:
`python survey_r8.py` (all five TSVs + `survey_r8_facts.json`), `python report_tables_r8.py`,
`python theme_check_r8.py themes_final_r8.tsv`, `python make_topics_r8.py`. One full run takes about 12 seconds.

## 1. Verdict

1. **Names** (`names_existing_r8.tsv`, `survey_r8.py`): 20,649 rows in 76 kinds (r7 columns kept, three added:
   `tech`, `bclass` REG/NW/WW, `dead` = dead | not-loaded). Event triggers are now a kind of their own (854 rows,
   catalogue title where the pack has one). SAFE to use as the collision list; still run the validator's name check.
2. **Tech tree** (`tech_tree_r8.tsv`, `tech_columns_r8.tsv`): 1,085 techs, 965 enabled (824 core + 141 pack), 120 dead
   (119 `bDisable` + `TECH_DUMMY`); live grid columns 1-149, 10 rows (odd `iGridY` 1-19), 1,490 cells, 525 free.
   ROOM: Stellar (75 usable free cells), Information (57), Atomic (41), Renaissance (40), Transhuman (38), and the
   12 columns round 7 inserted (75 free cells, already priced). TIGHT: Industrial (12), Nanotech (15), Ancient (19).
3. **A second weave on top of the first: NOT supported as a separate layer** (one patch script, one data file, one
   backup, one module tech file, constants fixed to 141 / TX / `TECH_PLAN_R7.tsv`). **SUPPORTED by design as ONE
   EXTENDED weave**: add round-8 columns and techs to the round-7 authoring source (`weave_src.py`, old-column
   slots such as `'57'`, `'53+'`, `'25+2'`), rebuild, emit, verify; the install replaces the patch in place. Needs
   small tool edits (section 2.4), keeps every `TECH_HZ_*` Type unchanged (saves remap techs by Type name).
4. **Thin spots of the pack** (`content_by_era_r8.tsv`): units (44 in all; 1-3% of the live units in every era up to
   Nanotech), civics after Nanotech (0 of 42 in Transhuman + Stellar), map resources (34; none in Classical,
   Industrial, Atomic), projects (10), National Wonders before the Renaissance (1-2 per era), Prehistoric techs (2).
   The core itself has NO event triggers after the Information era - the pack holds all 52 there.
5. **Costs** (`cost_levels_r8.tsv`): `content\r7\cost_columns.tsv` is STILL RIGHT - all 965 enabled techs have a
   row, every old row matches the 12 inserted columns exactly. Price by `cost_col`, never by the live `iGridX`:
   74% of the mod's priced buildings (79% of the pack's) equal the house rule at `cost_col`, only 18% (11%) at
   the live column. The new table adds unit medians per column.
6. **Pack after round 7** (live files): 776 buildings (461 ordinary, 50 NW, 265 WW), 141 techs, 70 civics + 2 civic
   categories, 44 units, 364 event triggers / 1,118 event entries, 10 projects, 34 resources, 29 leaders, 20
   civilizations, 46 features, 4 improvements, 95 guide pages, 7,060 text entries, 2,059 art files, 166 XML files.
7. **Topics** (`pack_topics_r8.md`): digest of all 78 batches + 70 open themes over every era (each theme's example
   names checked unused).

## 2. Details

### 2.1 The names file

`names_existing_r8.tsv` columns: `kind type name source hz_batch tech_era state tech bclass dead`.

* Same rules as round 7 (`tools\R7_TOOLS.md` "Names"; READ in `build_names_r7.py`): a merged entry is
  `core (+merge A,B)`; event choices longer than 70 characters are left out; modules that are switched off appear as
  `NOT LOADED: <folder>` (dead = `not-loaded`).
* `state` / `dead`: `disabled` (tech), `gated:TECH_DUMMY`, `gated:tech-disabled(X)`, and NEW
  `gated:and-tech-disabled(X)` (a building or unit whose `<TechTypes>` lists a disabled tech). `dead` = `dead` for
  all of these. Triggers with `iWeight 0` get `inactive:iWeight0` (the engine never rolls them,
  `CvPlayer.cpp:23035` READ; Python can still fire them), not `dead`.
* NEW kind `eventtrigger` (one row per `EventTriggerInfo`): name = the catalogue title (`catalog\data.json`, built
  19:29 today, round 7 included) or the first trigger text cut to 70 characters, or the Type. It replaces round 7's
  `eventtrigger-title`; `saga-title` is kept.
* `tech`: the `PrereqTech` / `TechPrereq` (bonus: `TechReveal`); for triggers `or:` / `and:` lists
  (`OrPreReqs` / `AndPreReqs`, `CvInfos.cpp:22645-22646` READ); for events `trigger:<the trigger that lists it>`.
* Dead / not loaded rows: tech 120, building 374 + 60, promotion 161, build 33, improvement 29 + 6, unit 20 + 26,
  outcome 16, bonus 15 + 10, civic 3. The pack has NO dead entry.

### 2.2 Content per era (`content_by_era_r8.tsv`; cells core / other modules / **pack**)

Era of a building, unit, civic, project = era of its `PrereqTech` / `TechPrereq`; of a trigger = the latest era of
its AND techs and the earliest of its OR techs; of an event = that of the trigger listing it; of a resource = era of
`TechReveal`. Dead content is not counted. "Other modules" are mostly FutureBuildings (an earlier Claude module, not
the pack), P2K, the space modules and the heritage/wonder modules.

| era | techs | ordinary bldg | NW | WW | units | civics | projects | triggers | events | resources |
|---|---|---|---|---|---|---|---|---|---|---|
| Prehistoric | 98 / 0 / **2** | 410 / 2 / **38** | 15 / 0 / **1** | 34 / 49 / **12** | 76 / 56 / **3** | 12 / 0 / **2** | - | 75 / 0 / **12** | 94 / 0 / **30** | 150 / 0 / **10** |
| Ancient | 94 / 0 / **18** | 432 / 17 / **26** | 20 / 0 / **2** | 42 / 145 / **31** | 82 / 142 / **3** | 19 / 0 / **10** | - | 41 / 0 / **30** | 62 / 0 / **82** | 67 / 0 / **5** |
| Classical | 59 / 0 / **7** | 193 / 0 / **19** | 15 / 0 / **1** | 68 / 64 / **22** | 38 / 136 / **3** | 16 / 0 / **10** | - | 22 / 0 / **29** | 43 / 0 / **82** | 17 / 0 / **0** |
| Medieval | 54 / 0 / **14** | 120 / 0 / **23** | 21 / 0 / **1** | 52 / 69 / **23** | 46 / 181 / **3** | 14 / 0 / **9** | - | 19 / 0 / **21** | 35 / 0 / **61** | 13 / 0 / **1** |
| Renaissance | 59 / 0 / **22** | 154 / 1 / **36** | 14 / 0 / **11** | 46 / 57 / **37** | 57 / 207 / **3** | 21 / 0 / **12** | 2 / 0 / **2** | 33 / 0 / **32** | 59 / 0 / **94** | 19 / 0 / **1** |
| Industrial | 67 / 0 / **22** | 283 / 1 / **42** | 24 / 0 / **9** | 53 / 12 / **35** | 38 / 50 / **3** | 10 / 0 / **6** | 0 / 0 / **2** | 17 / 0 / **30** | 29 / 0 / **86** | 31 / 0 / **0** |
| Atomic | 102 / 0 / **18** | 335 / 1 / **28** | 25 / 1 / **4** | 87 / 9 / **27** | 124 / 81 / **3** | 15 / 0 / **8** | 6 / 0 / **3** | 34 / 0 / **31** | 64 / 0 / **85** | 50 / 2 / **0** |
| Information | 79 / 0 / **15** | 234 / 3 / **25** | 17 / 6 / **4** | 26 / 21 / **17** | 40 / 20 / **2** | 4 / 0 / **9** | 7 / 0 / **1** | 2 / 0 / **25** | 3 / 0 / **75** | 31 / 3 / **2** |
| Nanotech | 85 / 0 / **11** | 197 / 222 / **54** | 7 / 13 / **5** | 20 / 6 / **18** | 48 / 21 / **2** | 12 / 0 / **2** | 2 / 0 / **1** | 0 / 0 / **14** | 0 / 0 / **40** | 29 / 1 / **7** |
| Transhuman | 76 / 0 / **7** | 121 / 255 / **60** | 12 / 22 / **7** | 20 / 25 / **21** | 19 / 14 / **8** | 11 / 0 / **0** | 8 / 0 / **1** | 0 / 0 / **24** | 0 / 0 / **70** | 33 / 0 / **6** |
| Stellar | 51 / 0 / **5** | 114 / 239 / **32** | 0 / 36 / **5** | 10 / 53 / **22** | 2 / 14 / **11** | 31 / 0 / **0** | - | 0 / 0 / **14** | 0 / 0 / **40** | 28 / 4 / **2** |
| (no tech) | - | 493 / 6 / **78** | 19 / 0 / **0** | 17 / 9 / **0** | 497 / 0 / **0** | 15 / 0 / **2** | - | 241 / 1 / **102** | 440 / 2 / **373** | 0 / 399 / **0** |
| **all** | 824 / 0 / **141** | 3086 / 747 / **461** | 189 / 78 / **50** | 475 / 519 / **265** | 1067 / 922 / **44** | 180 / 0 / **70** | 25 / 0 / **10** | 484 / 1 / **364** | 829 / 2 / **1118** | 468 / 409 / **34** |

`content_by_era_r8.tsv` also has the `buildable_*` columns (`iCost > 0`): most "(no tech)" buildings and units are
not buildable (auto-built, granted, animals, heroes). The 399 module resources without a tech are manufactured goods.

Pack share of the live content per era:

| era | techs | ordinary bldg | NW | WW | units | civics | projects | triggers |
|---|---|---|---|---|---|---|---|---|
| Prehistoric | 2% | 8% | 6% | 13% | 2% | 14% | - | 14% |
| Ancient | 16% | 5% | 9% | 14% | 1% | 34% | - | 42% |
| Classical | 11% | 9% | 6% | 14% | 2% | 38% | - | 57% |
| Medieval | 21% | 16% | 5% | 16% | 1% | 39% | - | 52% |
| Renaissance | 27% | 19% | 44% | 26% | 1% | 36% | 50% | 49% |
| Industrial | 25% | 13% | 27% | 35% | 3% | 38% | 100% | 64% |
| Atomic | 15% | 8% | 13% | 22% | 1% | 35% | 33% | 48% |
| Information | 16% | 10% | 15% | 27% | 3% | 69% | 12% | 93% |
| Nanotech | 11% | 11% | 20% | 41% | 3% | 14% | 33% | 100% |
| Transhuman | 8% | 14% | 17% | 32% | 20% | 0% | 11% | 100% |
| Stellar | 9% | 8% | 12% | 26% | 41% | 0% | - | 100% |

**Where the pack is thin relative to the core:**
* **Units in every era** - 3 per era up to Atomic against 38-207 of the core and modules. Ancient-Atomic are where
  units matter most and the pack has none of its own beyond UA's one-per-era.
* **Civics of the last three eras**: 2 in Nanotech, 0 in Transhuman and Stellar (core: 12 / 11 / 31).
* **Map resources**: 34 in all; 0 in Classical, Industrial, Atomic; 1 in Medieval and Renaissance.
* **Projects**: 10 in all, none before the Renaissance (the core has none there either - an open field).
* **National Wonders** before the Renaissance: 1-2 per era (the round-7 capstones).
* **Prehistoric**: 2 techs, 1 NW, 3 units, 2 civics - the pack's thinnest era.
* **Ordinary buildings**: 5-10% in Ancient, Classical, Atomic, Information - the core is densest there.
* **Events**: the reverse - the core has no triggers after the Information era; the pack carries Nanotech-Stellar
  alone (52 triggers). Pre-Information eras have 17-75 core triggers each.

### 2.3 The tech tree now (`tech_tree_r8.tsv`, `tech_columns_r8.tsv`)

* `tech_tree_r8.tsv`: Type, name, era, iGridX, iGridY, iCost, AND / OR prerequisites, enabled, source (core, or
  `module:Horizons TX`), round-7 thread code (from `TECH_PLAN_R7.tsv`) for the 141 `TECH_HZ_*`.
* Rows: 10 (odd `iGridY` 1-19; ENGINE_FACTS_R7_TECH (e) 8, READ there; `techweave.py:67 ROWS`). Columns: no fixed
  count (panel width = maxX + pitch; ENGINE_FACTS_R7_TECH line 302, READ there).
* Every era opens with a **gateway column** holding only its "Lifestyle" tech (x = 19, 33, 43, 53, 66, 77, 94, 110,
  122, 135). Its 9 empty cells are unusable: the weave refuses a new tech in a gateway column
  (`techweave.py:1045-1046`, READ) and an era-E tech placed there could not have the gateway as an ancestor.
* Column 148 is empty (the old empty 136); 149 holds only Kardashev Ascension (6,000,000).

| era | columns | enabled techs | cells | free | free outside the gateway column | full columns | columns with >= 5 free | median arrows crossing a column edge |
|---|---|---|---|---|---|---|---|---|
| Prehistoric | 1-18 (18) | 100 | 180 | 80 | 80 | 0 | 6 | 19.5 |
| Ancient | 19-32 (14) | 112 | 140 | 28 | 19 | 4 | 3 | 44 |
| Classical | 33-42 (10) | 66 | 100 | 34 | 25 | 3 | 4 | 37 |
| Medieval | 43-52 (10) | 68 | 100 | 32 | 23 | 0 | 2 | 44 |
| Renaissance | 53-65 (13) | 81 | 130 | 49 | 40 | 1 | 5 | 36 |
| Industrial | 66-76 (11) | 89 | 110 | 21 | 12 | 5 | 2 | 39 |
| Atomic | 77-93 (17) | 120 | 170 | 50 | 41 | 3 | 3 | 36 |
| Information | 94-109 (16) | 94 | 160 | 66 | 57 | 1 | 6 | 29.5 |
| Nanotech | 110-121 (12) | 96 | 120 | 24 | 15 | 5 | 2 | 30 |
| Transhuman | 122-134 (13) | 83 | 130 | 47 | 38 | 3 | 5 | 24 |
| Stellar | 135-147, 149 | 56 | 140 | 84 | 75 | 0 | 11 | 12 |

Where the room is, column by column (free cells; `tech_columns_r8.tsv` lists the free rows):
* Prehistoric: 1 (7), 2 (8), 12 (6), 15 (5), 17 (7), 18 (8); the middle (3-11) has 2-4 per column.
* Ancient: only 20 (6) and the round-7 column 26 (6); 23, 24, 28, 31 are full.
* Classical: 38 (7, round-7 column), 40 (5), 42 (5); 34-36 are full.
* Medieval: 48 (7, round-7 column); every other column 1-3.
* Renaissance: 57 (7) and 60 (5) (both round-7 columns), 61 (5), 65 (6); 63 is full.
* Industrial: only 74 (5, round-7 column); 67, 68, 71, 72, 73 are full.
* Atomic: 83 (7) and 89 (7) (round-7 columns), 91-93 (4 each); 80, 81, 86 full.
* Information: 96 (6), 100 (7), 103 (5) (round-7 columns), 107 (7), 109 (5).
* Nanotech: only 118 (6, round-7 column); 111-113, 115, 116 full.
* Transhuman: 130 (7), 132 (8), 133 (7), 134 (6) - the far end; 123-128 dense.
* Stellar: 4-8 free in nearly every column.
* **The 12 columns round 7 inserted (26, 38, 48, 57, 60, 74, 83, 89, 96, 100, 103, 118) hold only 3-5 techs each:
  75 free cells that need no new column and already have a cost column.**

Tightly coupled pairs (direct prerequisite links from column x into x+1; inserting a column between them
lengthens all of these arrows): Transhuman 127->128 (29), 123->124 (27), 126->127 (23), 125->126 (22), 124->125
(20), 128->129 (17); Nanotech 112->113 (18), 113->114 (16), 116->117 (16), 120->121 (15), 111->112 and 119->120
(14); Ancient 21->22 (18), 20->21 (13); Industrial 71->72 (13). Most arrows crossing one edge: 28|29 (54),
70|71 (52), 25|26, 27|28, 69|70 (50 each). Loose edges (<= 3 direct links into the next column; from the
`links_to_next` column) sit at era ends and around the round-7 columns: x = 1, 17, 18, 26, 32, 37, 38, 39, 42, 47,
48, 56, 57, 60, 65, 76, 82, 89, 91, 96, 99, 100, 103, 106, 108, 118, 130, 131, 132, 139, 146, 147.
OR arrows that are already 3+ columns long and would become longer: up to 4 cross the edges 88|89 and 89|90, 2-3
in 98-105 (column `or_arrows_3plus_crossing`); the round-7 check reports a lengthened EXISTING arrow only as info
(`techweave.py:1028-1030`, READ), a NEW arrow over 3 columns is an error (`:1004-1005`, `:1027`).

### 2.4 Can the round-7 weave tools do a second weave?

How round 7 works (READ: `content\r7\weave\techweave.py` docstring and `Columns`, `weave_build.py`,
`weave_emit.py:181-217`, `apply_core_patch_techs.py` docstring, `tools\R7_TOOLS.md` lines 22-63):
* Input: `tech_graph.tsv` = snapshot of the UNWOVEN core tree (944 techs, 2026-11-14), and the authoring source
  `weave_src.py`: `COLUMNS` = (old column after which a column is inserted, note) and `NEW` = one `N(type, slot,
  row, or, and, to)` per tech, the slot in OLD-column numbering (`'21'` existing column, `'25+'` the first column
  inserted after old 25, `'25+2'` the second, `weave_build.parse_slot`).
* `techweave.py build` -> `TECH_PLAN_R7.tsv` + `columns.tsv` (x_new, cost, cost_col computed from the slots);
  `check` / `layout` / `render` / `report`; `emit` -> `weave\out`: ONE module file `Horizons_TX_CIV4TechInfos.xml`
  with every planned tech, `core_patch_techs.json` + `apply_core_patch_techs.py` (grid shifts and prerequisite
  edits of ENABLED core entries only), placeholder texts; `verify` replays it on a scratch copy.
* The patch is always generated FROM THE BACKUP (`CIV4TechInfos.xml.pre-horizons.bak`, made once): `apply`
  "replaces an older version of the patch in place" (docstring lines 29-30); `weave_emit.original_core_path()` takes
  the backup when the live file is patched. Install = module file first, then patch; removal the reverse.

Verdict:
* **A separate second layer (round 8 patch on top of round 7's): NOT supported.** A second patch script would see
  round 7's edits and report `damaged` / `stale`, or rebuild from the same backup and drop round 7's edits
  (inferred from the state rules in the docstring of `apply_core_patch_techs.py`, not run); there is
  one `.pre-horizons.bak`; the module tech file name, `EXPECTED_TECHS = 141` (`tools\hz_r7.py:47`),
  `TECH_PLAN_R7.tsv`, `WEAVE_BATCH` TX and the thread list are fixed in `hz_r7.py`, `core_units.py`,
  `hz_validate_r7.py`, `gen_ty.py`, `test_stage.py`. A weave over the WOVEN tree would also need the module techs
  in its snapshot and would have to edit the module file, which no tool does.
* **One extended weave (round 7 + round 8 in one plan): supported by the design.** Add round-8 entries to
  `weave_src.py` (`COLUMNS` in old numbering - a second column after old 25 is `'25+2'`; `NEW` rows whose
  OR / AND may name round-7 techs by display name, and whose `to` may name existing core techs with forms a / b / c);
  a round-7 tech that must require a round-8 tech gets it in its own `and` list (new-to-new links are found by
  `build`, `weave_build.py:101-105`). `build` recomputes x_new of every planned tech; `emit` writes one module file
  with 141 + N techs and one patch; `integrate.py install` swaps the old patch for the new (proof C1-C2,
  `R7_TOOLS.md:357`). `tech_graph.tsv` stays valid because it describes the backup, not the live file.
* Edits the tools need (GUESS on effort: small, constants and file names): `hz_r7.EXPECTED_TECHS` and the thread
  table (`hz_r7.py:182` refuses unknown threads), the plan file name (or keep `TECH_PLAN_R7.tsv` and append), the
  draft file (`weave_build` requires every `NEW` type to be in the draft, `:66-71`), `gen_ty.py` (stops unless
  `hz_r7.plan_is_final()`, which compares with `EXPECTED_TECHS`, `:174-175`). `build_cost_columns.py` already adds plan rows and freezes old rows.
* RISK, saves: techs are saved and loaded by Type string (ENGINE_FACTS_R7_TECH section 5, lines 345-410, READ
  there), so a longer module file and moved grid cells load; removing or renaming any round-7 `TECH_HZ_*` breaks
  every save that owns it - keep all 141 Types verbatim.
* RISK, old games: "The Old Books" (`HzTapestry.py:56` `PREFIX = "TECH_HZ_"`, READ) would also offer round-8
  `TECH_HZ_*` techs, but its trigger is non-recurring (`bRecurring 0`, `Horizons_TX_CIV4EventTriggerInfos.xml`):
  a game that already saw it will not be asked again - round 8 needs its own trigger if catch-up is wanted.

### 2.5 Costs (`cost_levels_r8.tsv`, check in `research\r8-survey\costcol_check_r8.txt`)

* `content\r7\cost_columns.tsv` (frozen old-column numbering, `tools\R7_TOOLS.md` "Frozen cost columns"):
  965 of 965 enabled techs have a row; every old tech's `cost_col` = its x in `tech_graph.tsv`, and its live x = that
  + the number of inserted columns before it; every `TECH_HZ_*` has the cost column of the column it was inserted
  after (or of its old column). **It is current; nothing moved after the install.**
* Test of the rule on live buildings with `iCost > 0` (REG x1, NW x2, WW x6 of `survey\house_cost_rule.txt`):
  mod 3,080 of 4,177 exactly at `rule(cost_col)` (3,288 within 15%), only 762 at `rule(live iGridX)`; pack 551 of
  698 (591 within 15%), 77 at the live column. Keep pricing by `cost_col`.
* `cost_levels_r8.tsv` per live column: `cost_col` (range if the column mixes), the rule's REG / NW / WW price,
  count and median `iCost` of live priced REG / NW / WW buildings and of units (with min / max), and the pack's own
  REG / WW medians. The median unit price follows roughly the column's REG building price - e.g. x 9: 45 (REG 50),
  25: 132 (153), 37: 245 (243), 49: 310 (344), 61: 425 (495), 73: 720 (800), 81: 1,090 (1,080), 97: 1,912
  (1,925), 113: 2,900 (3,525), 125: 5,600 (5,455) - with outlier columns where heavy units dominate (x 45: 1,240,
  65: 2,320); see `min_unit` / `max_unit`.
* A round-8 tech in a NEW inserted column takes the cost column of the old column it follows
  (`weave_build.py:88` `cols.cost_of(x)`), as in round 7.

### 2.6 The pack after round 7 (live files, 2026-11-14)

| kind | live | notes |
|---|---|---|
| buildings | 776 | 461 ordinary, 50 National Wonders, 265 World Wonders (round 7: 201 / 19 / 88, as the README says) |
| technologies | 141 | all round 7 (`Horizons_TX_CIV4TechInfos.xml`) |
| civics | 70 | + 2 civic categories (Justice, Foreign Affairs) |
| units | 44 | UA 16, QP 9, UN 8, AX 6, OU 5 |
| event triggers | 364 | 1,118 event (choice) entries |
| projects | 10 | PJ |
| resources | 34 | TR 17, RS 14, OP 3 |
| leaders / civilizations | 29 / 20 | LD 12 / 4, AP 9 / 8, AQ 8 / 8 |
| features | 46 | natural wonders AN 28, AS 18 |
| improvements / builds | 4 / 4 | OT |
| missions / outcomes | 3 / 3 | AX, OU, QP |
| guide pages (concepts) | 95 | |
| merge entries into others' Types | 82 buildings, 5 resources, 3 units (TX re-homes); 13 improvements (TR); 8 civilizations (LD); 39 units (great-people names: AG, OG, OT, PJ, QG, SG, TY) | |
| text entries | 7,060 | `<TEXT>` in `Assets\XML\GameText\Modules\Horizons` |
| art files | 2,059 | buttons 1,082, splash / movie pictures 397, event pictures 326, leaderheads 58, flags (TeamColor) 40, terrain textures 93 + .nif models 63 |
| module XML files | 166 | flat `Assets\Modules\Horizons`, no sub-folders |
| Python | 2 own files | `Contrib\HzAtlas.py`, `Contrib\HzTapestry.py` (+ patches of 6 mod files, README) |

## 3. Author checklist

* **Name**: grep `names_existing_r8.tsv` (column 3, case-insensitive) for every new name - all kinds, dead and
  not-loaded rows included (a dead or unloaded name still confuses the pedia). Near misses matter too
  ("Retreat Center" exists; "Retreat at York" is free). `theme_check_r8.py <file>` does it for a theme table
  (columns `id theme era kinds keywords examples`).
* **Era / tech**: pick the tech from `tech_tree_r8.tsv` (enabled = yes). Never a tech with `enabled = no` or
  `TECH_DUMMY` (dead content).
* **Price**: `cost_col` of the tech (`content\r7\cost_columns.tsv`, or column `cost_col` of `cost_levels_r8.tsv`)
  -> `survey\house_cost_rule.txt`: REG x1, NW x2, Group x4, WW x6, project x8. Units: the column's `median_unit`.
* **A new tech in an existing column**: a free row of `tech_columns_r8.tsv` (`free_row_list`), not a gateway column,
  OR prerequisite strictly left and at most 3 columns away, AND icons at most 3 new / 4 total (`techweave.py:68-70`),
  entry in `weave_src.py` form, live example (`weave_src.py:60`):
  `N('TECH_HZ_SPINNING', '21', 7, 'Agriculture', ['Weaving'], [('Textile Loom', 'c')])`.
* **A new inserted column**: `COLUMNS` entry `(after_old_col, 'ERA: note')`, at least 3 techs in it
  (`MIN_PER_NEW_COLUMN`, `techweave.py:71`), prefer loose edges (2.3), avoid the Transhuman 123-129 and Nanotech
  111-117 blocks.

## 4. Tests needed in the game

1. After an extended weave: T1-T6 of ENGINE_FACTS_R7_TECH (d) on a save made AFTER round 7 that owns round-7 techs:
   loads, owned techs and research queue unchanged, round-8 techs researchable, tree pictures at a round-8 column.
2. The Old Books on that save: confirm it does NOT fire again (non-recurring) - then decide on a round-8 trigger.
3. Tech screen and minimap with more than 149 columns (no fixed limit in the code, but never seen above 149).
