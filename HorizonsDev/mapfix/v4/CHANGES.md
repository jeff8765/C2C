# C2C_Sol.py revision 4 (Horizons round 13, batch DM) - 2026-12-05, r13-map

Source of truth: this folder's `C2C_Sol.py` (sha1 fef746fb..., with decision 21, the all-or-nothing pass and the warm-ring capital rule) and `HZ\staging\DM\Python\Contrib\HzDeepTimeRules.py`
(sha1 f629e620... = rows -3..+3 clamp, decision 29's shift10 180, no cold rows on a wrap-Y map, patch 13.1 sea ice; API: `content\r13\INTERFACE_DT_DM.md` section 1). The map script is not staged (tools\R13_TOOLS.md:
its one source is mapfix\v4). Design: `content\r13\DECISIONS_R13.md` 6, 7, 9, 10; numbers: `research\MAP_ICEAGE.md`.
Revision 3 = `..\v3\C2C_Sol.py` (the installed map). Full text diff: `proofs\diff_v3_v4.txt`.

## What changed in the map script

1. Custom map option 1 "World age": 0 Ice Age (default), 1 Holocene. Option 0 (Earth size) is unchanged.
2. `afterGeneration` calls `iceAgePass()` last, after the HzAtlas Earth natural wonders. It does nothing (the
   revision 3 map stands) unless: option 1 = 0, `TERRAIN_HZ_SHELF` is among the terrain infos (batch DT installed),
   `import HzDeepTimeRules` works, and the rules ran without an exception. A game with only one option reports
   -1 (harness) - also Holocene.
3. The pass reads the finished map (plot type, terrain, feature of every plot; river side on Earth), the feature /
   terrain validity table (`CvFeatureInfo.isTerrain`) and `getOceanMinAreaSize`, and asks the rules for state T0
   (cold 1000, sea 1000, green 0). Then:
   * every plot T0 changes gets `HzDT1:pt,ter,feat,variety,bonus,improvement,shelfKey` (its Holocene value) as
     plot script data BEFORE it changes; plot 0 (a space corner) gets the header `HzDT1H:...` (frame, cold lines,
     lobe phases, ocean minimum, pluvial set);
   * the changes are made in `diff({}, T0)` order: land terrains / features and sea ice first, then sea -> shelf
     land (feature, bonus, improvement cleared; `TERRAIN_HZ_SHELF`, or ice / permafrost / tundra in those bands),
     then land -> pluvial lake (`TERRAIN_LAKE_SHORE`), then the coast / sea terrains next to the new land; the rows
     of the glacial polar seas get `CLIMATE_ZONE_POLAR`; one `recalculateAreas()` at the end;
   * natural-wonder plots (`FEATURE_PLATY_*`) and their 8 neighbours never change (rules `prepare`; test
     `content\r13\research\_work_map\test_nwlock.py`: 40 wonders placed on T0 plots, 354 locked plots, 0 changed);
   * land bonuses stay under new ice (decision 6). Rivers are never touched.
4. `goodStartPlot` refuses, on an Ice Age map only, a dry shelf plot and a plot with more than
   `MAX_SHELF_NEIGHBOURS` = 3 shelf neighbours (`g_dtShelf`, emptied in `generatePlotTypes` for every new map).
5. Decision 21 point 1 (2026-12-05): on an Ice Age map `goodStartPlot` also counts every shelf neighbour as WATER
   (so the 5 good land neighbours must be Holocene land), and refuses a plot whose Holocene land area
   (`g_dtHoloArea`: 8-connected Earth land of the map before the pass, as CvArea) has fewer than
   `MIN_START_AREA` = 40 plots. The floor: revision 3's smallest start area on the 11 proof maps was 8 plots
   (Standard 3, 16 civs; also 12, 24 and 33-plot islands), so the decision's minimum of 40 applies
   (`proofs\v3_start_areas.py`). If no plot passes all rules, `findStartingPlot` falls back to non-shelf plots
   on a Holocene area of >= 40 before the old any-open-plot fallback (`g_dtStartFallbacks` counts it; 0 on all
   proof maps). Holocene maps: unchanged (all three new tests read empty globals).

## The rules module (summary; details in the interface file)

Pure, ints only, no imports; Python 2.4 and 3 give identical results (proved below). `prepare` measures the
Earth frame (rows of the Earth zone) and the cold lines (majority cold family per half-row distance, per
hemisphere, made monotone), finds lakes (< ocean minimum), shelf rule S3 with drowning keys (pass 1: >= 2 land
neighbours, key 10 - n; pass 2: >= 5, key 1; bridges over straits up to 3 plots between land areas >= 8, key
20 + gap - 1), pluvial lakes (4 largest inland arid clusters 28-45 degrees, no river side, below the Holocene taiga
line), aridity scores and the wonder locks. `state(cold, sea, green)` = set G2L of MAP_ICEAGE with lobed margins
(two integer sines), steppe belt, dry tropics, peak ice, pluvial lakes, green subtropics, sea ice and polar water
poleward of 90 - 30 x cold degrees; `state(0, 0, 0) == {}` on every map. `margins(rows, dry)` = Act II.
`diff(A, B)` = phases 1 terrain / features, 2 lake drying / emerging, 3 lake filling, 4 drowning (outside in by
cardinal steps from state A's salt water; key 1000 = no cardinal path, held to a pulse's last turn), 5 water
terrains.
Changes against the paper's prototype (`_work_map\glacial.py`): integer arithmetic throughout; no bonus input
(bonuses change in play, so states would not rebuild); pluvial lakes judged against the Holocene taiga line (the
shifted line made lakes fill while the world warmed); glacial polar seas also take the polar water terrain, so sea
ice can stand there (FEATURE_ICE is valid only on polar water).

## Proofs (all offline; `proofs\`)

Harness = revision 3's (copies) + four stub methods the DLL binds (`CyPlot.getScriptData / setScriptData`,
`CvFeatureInfo.isTerrain`, `CvWorldInfo.getOceanMinAreaSize`; checked against `apidata.py` at load), option
tuples, `stubdata_dt.py` (= stubdata.py + `TERRAIN_HZ_SHELF` appended). `prove_v4.py <size> <seed>` per map,
`summarize.py` -> `results\SUMMARY.md` (all tables), `preview.py` -> `results\preview_seed2_T0-T5.png`.

* Holocene = revision 3 bit for bit on Giant seeds 1-8 and Standard 1-3 (every plot array, river edges, climate
  rows, script data, starts for 8 / 12 / 16 / 20 civs) in three ways: option Holocene; option Ice Age without the
  shelf terrain (silent fallback); a set-up with only option 0. 11 of 11 maps, 33 of 33 runs identical.
* Ice Age, Giant (8 seeds, medium sea), shift10 135 as first built: Earth land 2929-2933 -> 3266-3411; ice
  5.9-15.0 % -> 17.9-38.7 % of land; cold 13.1-31.8 % -> 28.0-55.1 %; dry shelf 356-501; pluvial lake plots
  11-24; new sea ice 883-1308 plots; 2989-3520 plot strings. Standard (3 seeds): land 1485-1490 -> 1721-1757,
  shelf 258-311. With shift10 180 (decision 29; current numbers in `results\SUMMARY.md` sections 2 and 6):
  ice 22.5-47.1 %, cold 34.9-63.3 %, plot strings 3211-3580 at Giant.
* Capitals for 8 / 12 / 16 / 20 civs on all 11 Ice Age maps: all placed by the script, none on shelf, ice or
  permafrost, none beside more than 3 shelf plots.
* Decision 21 (`results\SUMMARY.md` section 5): every Ice Age capital (56 per map, 616 in
  all) stands on a Holocene land area of >= 43 plots (worst: Giant 1, area 43, also v3's there); no fallback used.
  Permanent (Holocene, non-shelf) land in rings 1 and 2: 9 to 24 of 24; worst Standard 2, 12 civs, plot (46,58),
  9 of 24 on a 234-plot area (v3's worst on the same maps: 7, and v3 put capitals on 8 / 12 / 24 / 33-plot
  islands that are now refused). Holocene option still identical to v3 on all 11 maps (33 of 33 runs); the
  python24.dll run of `jobs_dt.txt` is still byte-identical to Python 3.
* Rebuilt from the stored plot data alone (live map + strings + header, `earthZone`, `prepare(header, stored)`):
  baseline = the Holocene map on every plot, stored bonus / improvement / variety right, live map = T0 of the
  rebuilt rules, T0-T5 and 16 Act II margin sets identical to the map script's own context: 11 of 11 maps.
* python24.dll (the game's interpreter, `run_py24.ps1` in a scratch copy - it refuses paths with an apostrophe):
  jobs `jobs_dt.txt` / `jobs_nodt.txt` (Giant 2 and Standard 1 Ice Age, Holocene, one-option, no-shelf fallback)
  give byte-identical result files to Python 3 (`out4_*_py24.txt` = `out4_*_py3.txt`, incl. the script-data
  checksum); the run-time path (`rt_check.py` on `rt_case_data.py`: all states, diffs, margins) likewise
  (`rt_answers_py24.txt` = `rt_answers_py3.txt`, runner `run_rt.ps1`).
* `py24_check.py`: no construct newer than 2.4 in either file.

## Decision 29 (2026-12-05): G2L shift10 135 -> 180

* The number lives in one place: `HzDeepTimeRules.PARAMS["shift10"]` (the map script and DT both read it). The
  map script is unchanged (sha1 6b57d4ec...).
* Re-proved on 8 Giant + 3 Standard (medium sea), capitals for 8 / 12 / 16 / 18 / 20 civs (`results\SUMMARY.md`
  sections 1-6; the 135 reference run in `proofs\results_135`, made with the same harness):
  - The Holocene option is still identical to v3 on all 11 maps (33 of 33 runs).
  - Rebuilding from the HzDT1 strings is still exact on all 11 maps: baseline, live T0, T0-T5, 16 margin sets.
  - No capital on shelf, ice or permafrost. Holocene area >= 43 everywhere (decision 21), 0 fallbacks at 135
    and at 180.
  - 14-58 of each map's 74 capitals sit on another plot than at 135 (found values move with the ice; the
    emulator's found value ignores terrain).
  - Good land in rings 1-2 (not ice / permafrost / tundra / shelf at T0), worst capital per map: 135 -> 180
    changes by -3..+1. The worst case is Giant 6: a capital at (109,105) with 0 such plots, i.e. a start
    inside the cold belt. The start rule counts tundra (and taiga) as good land. Not changed: a
    "no tundra ring" rule would be a design call.
* python24.dll: `jobs_dt.txt` and the run-time case are byte-identical to Python 3 again (`out4_dt_py24.txt`,
  `rt_answers_py24.txt`). `rt_case_data.py` was regenerated at 180 (1727 strings; the 135 copy is kept as
  `content\r13\research\_work_map\dt_test\rt_case_data_shift135.py`).
* DT's own test (`staging\DT\_work\test_dt.py`, Python 3, run unchanged):
  - With the 180 rules on the old 135 case: 0 of 250 failed.
  - On the regenerated 180 case: 0 of 249 failed. The one check fewer is E "map = the rules' state after LN";
    it runs only when that state is reached in the run, and no check pins the old number.
  - Outputs: `content\r13\research\_work_map\dt_test\`.
* Why the game's Earth is larger: the player's `CivilizationIV.ini` (copy at `HZ\bench\backup`) has `SeaLevel =
  SEALEVEL_VERY_LOW` and `Climate = CLIMATE_TEMPERATE`; the proofs used medium sea. The emulator at very low sea
  (Giant, 18 civs, `results_vlow`) gives Holocene land 3958-3963 plots (the game: 3956), so the sea level
  explains it. On that setup, shift10 180:
  - 0 bad capitals, 0 fallbacks, Holocene area >= 1163; Holocene identical to v3; the string rebuild is exact.
  - BUT ice 28.2-43.1 % and cold 40.4-57.6 % of land at T0 on the 8 seeds (135: 22.5-35.7 % / 34.0-50.1 %,
    `results_vlow135`).
  - The game's map, warm in its continent, gives only 22.8 % / 33.2 % at 180. The emulator seeds suggest that
    on the player's setup 180 usually puts more than a third of the land in the cold classes, above decision
    29's aim; bench C4 should watch that.
* Picture: `content\r13\pictures\game_T0_iceage_shift180.png` (the game's map, baseline = the after-thaw save):
  the northern belt is about two rows deeper and the southern cap larger. Two capitals of the 135 game now sit
  at the edge of the tundra.

## Code review DT (2026-12-05): notes 11, 8, 3, 5 - the DM side

* Note 11, fixed: `iceAgePass` is now all or nothing. Everything from the strings on runs inside one try: the
  Holocene land areas, the HzDT1 strings + header, the changes, the climate rows and `recalculateAreas`. On any
  exception `iceAgeUndo` does the following:
  - puts every touched plot back: plot type, terrain, feature + variety, bonus, improvement and river id;
  - empties every HzDT1 string and the header;
  - resets the rows by fixEarthClimate's rule and recalculates the areas;
  - writes one line to the Python log ("C2C_Sol: the Ice Age pass failed and was undone - this is the Holocene
    map"). The start-rule globals are set only after success.
  The river id was found by the test: a pluvial lake plot made water loses its river id, and the first undo did not
  restore it.
  Proof `proofs\test_fault.py` -> `results\fault_test.txt`: a setter raises at 9 points (first / 700th string,
  header, first feature, 300th terrain, 50th plot type, 5th bonus, 2nd climate row, recalculateAreas) on Standard 1
  and Giant 2. 0 of 18 cases failed: every map = v3 bit for bit, no string left, same starts. (Harness: an empty
  `setScriptData("")` now reads back as no data, as `getScriptData` does in the game.)
  NOT covered: an exception inside the undo itself (it logs "could NOT be undone completely"). Also, the successful
  pass leaves a pluvial lake plot without its river id and the strings do not store it; DT's lake drying does not
  give it back. Low impact: the id names the river, the river edges are untouched. UNVERIFIED in the DLL.
* Note 8, DM part done: `prepare` sets `coldOK` 0 on a map that wraps north-south (no poles), so `margins` cold
  rows do nothing there; dry steps still work. Sol does not wrap: no Sol result changes. DT's `_mapAllowed` is
  DT's call.
* Note 3 (polar rows never restored) and note 5 (header version re-measure not logged) are DT run-time items. The
  rules give what they need: `polarRows(ctx, cold)`, and `unpackHeader` returns None on a version mismatch.
* Re-proved after these changes and decision 29, with the final files:
  - Holocene option identical to v3 on all 11 maps; strings rebuild exactly; no bad capital; 0 fallbacks.
  - The player's setup (very low sea, 18 civs) as in the decision 29 section.
  - python24.dll = Python 3 for `jobs_dt` / `jobs_nodt` and the run-time case.
* DT's own test after this change (`staging\DT\_work\test_dt.py`, run unchanged):
  - 55 of 249 failed, from DT's in-progress edit of `HzDeepTime.py` (13:13-13:20; `r13-eng` is changing it now),
    not from DM.
  - Isolated on a scratch copy: the same 55 fail with this rules module with or without the wrap-Y line, and the
    old 135 case that passed 0 of 250 at 13:0x now fails 73 of 250 with the same rules.
  - Before DT's edit, the 180 rules passed 0 of 249 (`content\r13\research\_work_map\dt_test\`).
  - Rerun at 13:40 on DT's files of 13:37-13:38 (with the warm-ring rule below): 0 of 447 failed
    (`_work_map\dt_test\out_warm.txt`).

## Warm-ring capital rule (2026-12-05, after decision 29; lead's request)

Why: at shift10 180 the worst capital (medium Giant 6) had 0 non-cold land plots in rings 1-2. The old start rule
counted tundra and taiga as good land.

* Rule, Ice Age maps only. Every new check is gated on `g_dtShelf`, which is empty under the Holocene option and on
  a map where the pass did not run, so the Holocene code path is unchanged.
* A start plot needs at least `MIN_WARM_RING` = 12 of its 24 ring 1-2 plots to be non-cold land on the T0 map.
  Non-cold land is: not water, not peak, not `WARM_RING_COLD` (ice, permafrost, tundra, jagged, Shelf Plain), and
  not a dry shelf plot (`shelfKey` > 0).
* `iceAgePass` step 0b counts it once for every start-zone plot from the rules' T0 state, before any change, into
  `g_dtRing` (set only on success, like the other globals).
* `findStartingPlot` ladder, after decision 21's own step:
  1. plots with 12 or more;
  2. else plots with 8 or more (`MIN_WARM_RING_LOW`), one fallback;
  3. else the plots with the highest count, one more fallback.
  All steps are counted in `g_dtStartFallbacks`. The found value, then the distance rule, picks within the set.
* The DLL calls the script's `findStartingPlot` once per player (emulator `civstub.assign_starts`, as
  `CvGame::assignStartingPlots`). So civilizations beyond the world size's count (19+ on Giant here) get the same
  rule; there is no second path.
* Proof (`proofs\warm_compare.py`, `results\SUMMARY.md` sections 0 and 8). Before = `proofs\C2C_Sol_before_warm.py`,
  the same script with both thresholds 0 (the rule off). Worst / median non-cold count at 18 civs, before -> after:
  - Very low sea (the player's setup, Giant 1-8): worst 2-7 -> 12-13; medians 14-22.5 -> 18.5-23; 0 fallbacks.
  - Medium sea, Giant 1-8: worst 0-7 -> 12-13; 0 fallbacks.
  - Medium sea, Std 1-3 (8 civs): worst 13 / 6 / 9 -> 13 / 12 / 14; 0 fallbacks.
  - Over all counts 8-20, every map's worst capital after is 12 or more.
* The ladder itself, forced with thresholds 25/8 and 25/25 (`proofs\C2C_Sol_ladder_*.py`, `results_ladder\`,
  Std 1 medium + Giant 1 very low):
  - 25/8: exactly 1 fallback per capital, every capital at 9 or more.
  - 25/25: 2 per capital, every capital at the best available (24).
  - Both: no bad capital, none under area 40, Holocene = v3.
* All earlier checks, re-run with the final file:
  - Holocene = v3 bit for bit (H1-H3, starts) on all 19 maps;
  - strings rebuild every state;
  - no capital on shelf / ice / permafrost or with more than 3 shelf neighbours;
  - minimum Holocene area 43 (none under 40), minimum Holocene ring 12;
  - fault test 0 of 18;
  - python24.dll = Python 3 for `jobs_dt` / `jobs_nodt` (only the host line differs);
  - the rules module is unchanged (1f6cf5f3), so the run-time case stands.
* Effect: capitals move away from the ice margin to warmer land; the Ice Age start set is no longer v3's (Holocene
  starts are unchanged). UNVERIFIED in the game: the real found value (terrain-aware, unlike the emulator's) picks
  within the warm set; bench C1 shows whether start quality looks right.

## Patch 13.1 (2026-12-06, decision 38 g / h): sea ice - open leads and a ragged edge

Cause, from the bench pictures (`content\r13\pictures\game\PA2_p2_ice_sheet_sea_ice_*.png`, save D2_T40):
- `state()` iced all polar water beyond one latitude (`seaThr`), so the field ended on one row. In the save, rows
  114+ are sea ice from the disc edge (x 47) eastwards, and row 113 is open water.
- The ice sat directly against the land ice sheet.
- The straight WESTERN edge in the far picture (about x 61) is NOT in the map data: the sea ice runs on to the
  Earth disc's edge at x 47 (`content\r13\research\_work_map\seaice_ascii.py` on a copy of D2_T40). Probably the
  edge of what P0 had revealed at turn 40 - UNVERIFIED (the save's revealed flags were not decoded).

Change, in `HzDeepTimeRules.py` only (sha1 1f6cf5f3 -> f629e620). The map script calls the rules, so `C2C_Sol.py`
is unchanged (fef746fb).
* g: `state()` (glacial) and `margins()` (cold epochs) put no sea ice on water with an Earth land neighbour in
  that state (8 neighbours; the dry shelf counts, a pluvial lake does not). Space plots are LAND typed
  (`TERRAIN_ORBIT`) and are not land here. Without that exception, the margins band at the disc's polar edge
  would vanish.
* h: the threshold moves per plot by `iceNoise(ctx, i, amp)`: value noise along the columns plus one half row of
  jitter. One node every `iceRagCols` = 5 columns, linear in between, separate nodes per hemisphere, amplitude
  disc radius / `iceRag` = 16 half rows (3 rows on Giant), scaled by rows / 3 in `margins`.
  - It is a pure function of x, the plot index, the hemisphere and the frame (cy2, R2, which the header carries):
    no random draw, no seed. So the map script and every load agree; proved by the rebuild check
    (`state_mismatch` 0) and python24.dll = Python 3.
  - In `state()` the polar water terrain follows the same ragged line. `polarRows` (the climate rows) is
    unchanged.
* The Holocene map's own sea ice is never touched: T5 = the Holocene map, and every state with cold 0 and margin
  rows <= 0 is bit-identical to before (run-time case answers, `proofs\rt_answers_py3*.txt`).
* Numbers (`results\SUMMARY.md` 0c and 9, before = `proofs\HzDeepTimeRules_pre131.py` in the same run):
  - Very low sea Giant 1-8, T0: 702-1140 -> 552-1016 sea-ice plots. Medium Giant: 883-1308 -> 709-1225.
    Standard: 423-459 -> 335-386.
  - Sea ice beside land: before 73-193 per map at T0, after 0 in every state and margin.
  - Holocene margin rows +1 / +2 / +3 (Giant): 71-82 / 204-215 / 313-384 -> 91-103 / 202-245 / 294-414.
  - Longest straight edge on very-low-sea Giant 1, north / south: 45 / 6 columns -> 5 / 8.
  - Pictures: `content\r13\pictures\patch131_whole.png` and `patch131_coast.png` (`_work_map\render_131.py`).
* A game already running:
  - The player's Holocene game (DT from L3, column 32): nothing at load. L3 (rows 0, dry 2) and L4 (rows -1) are
    bit-identical. The first sea ice of that game is L5's (column 45, rows +1), made by the new rules alone.
  - An Ice Age game begun before the patch (bench saves only): nothing at load. DT does not compare the map with
    the rules; the header format is unchanged; PARAMS are not in the header.
  - At each later state DT plays the new rules' diffs. A plot the old T0 iced and no new state ices is never named
    again, so its ice stays for good, after T5 too. Per Giant map: 140-196 such plots, plus 2-44 polar water plots
    whose terrain stays. The old straight edge and the ice on the coasts therefore remain in such a game.
  - The stored HzDT1 baseline makes a cure possible but not automatic. A one-time DT sweep would do it: live
    FEATURE_ICE on water, baseline feature not ICE, the current state's target not ICE, so remove it and play the
    water terrain to target. That is r13-eng's call. For the bench: picture a NEW Ice Age game, not D2_T40.
* DT's test (`staging\DT\_work\test_dt.py`, unchanged, run case regenerated with these rules):
  - Python 3: 3 of 504 failed; python24.dll: 5 of 501 failed (`_work_map\dt_test\out131_*.txt`).
  - Mine: "a stack moved off sea ice ... (bench A2 Q3)" in A, C and D. The stack is moved twice: to 11105, the
    nearest free water, which the same T1>T2 pulse ices later, then to 10980. Each move is the unit's own; the
    stack ends on one plot in one group. The test expects one move. With a ragged edge DT's evacuation should
    skip plots the running pulse will still ice (r13-eng).
  - Not mine: the land-road message checks (S1/S2 in python24.dll: `CyPlot` stub has no `getPlotCity`). This
    is DT's patch 13.1 item a, being edited now (`HzDeepTime.py` 10:54). With the pre-patch rules on the same DT
    files, a scratch mirror fails 9 of 504, all land-road, and the stack passes.
* Also re-run with these rules: Holocene = v3 on all 19 maps, rebuild from strings, capitals (the warm-ring tables
  are unchanged), fault test 0 of 18, python24.dll = Python 3 for `jobs_dt` / `jobs_nodt` and the run-time case.

## Not covered / UNVERIFIED

* The real DLL: map generation with the pass, the shelf terrain's look, `setPlotType(..., False, False)` + one
  `recalculateAreas()` at generation time, normalisation after the pass (it may add features / bonuses near
  capitals; DT compares the live plot with the diff's FROM value). For the bench's Stage C.
* Natural wonders and bonuses are not placed by the emulator (`placeC2CBonuses` runs; core / HzAtlas wonders do
  not); the wonder lock is proved on the rules only. Found values are the harness stand-in.
* Per-stage change counts include sea ice and coast terrains (Giant T2>T3 up to 1895; on seed 2 they are 561 of
  its 1604). DT's per-turn budget must expect that.
* Open for the tools owner (R13_TOOLS.md B / rule R13-IMP): DT-2 says `HzDeepTime.py` imports HzDeepTimeRules,
  so DT needs DM's pack file - `NEEDS['DT'] = ('DM',)` or move the module into DT.

## Revert

Patch 13.1 alone: copy `proofs\HzDeepTimeRules_pre131.py` over `staging\DM\Python\Contrib\HzDeepTimeRules.py`
and `proofs\rt_case_data_pre131.py` / `rt_answers_py3_pre131.txt` back.
Warm-ring rule alone: set `MIN_WARM_RING` and `MIN_WARM_RING_LOW` to 0 in `C2C_Sol.py` (= `proofs\C2C_Sol_before_warm.py`).
Nothing is installed. Delete `mapfix\v4` and `staging\DM`; the live map stays revision 3. After an install, the
tools' `remove DM` puts the kept revision-3 script back (R13_TOOLS.md).
