# Round 10 "Strata" - functional block F1 on `rebuilt8-rc3` with the real content (agent r10-bench, 2026-11-17)

Written as the runs go. `R10\` = `HZ\content\r10\`, `RUN\` = `R10\engine\rc3run\` (outputs). Decisions 30 / 31.
Bench runs: `HZ\bench\out\rc3*`.

## Stage (02:20)

* Before: no game, bench clean (last run `p0c_7g`), rebuilt7g, `integrate.py check` exit 0 with "stale files ... 0",
  Saves folder 16 files, `tools\fingerprint.py take tools\fp_before_teststage_r10.json --art` (7,182 files).
* `python tools\test_stage.py install GX GW GS GL GO GE GU GK --dll rebuilt8-rc3`: **exit 0**. 79 files, 11 mod
  files changed (copies kept): CvRandomEventInterface.py, HzAtlas.py, CvGameUtils.py, the generated plot-art file
  (1,072,434 bytes), CIV4GameOptionInfos.xml, the terrain schema, Build / Global / Improvements GameText (GU's core
  patch). DLL rebuilt8-rc3 (sha1 b1a184b308ac) in use, rebuilt7g noted as "before". Full output
  `RUN\stage_install.txt`.

## C1 rules - run `rc3_rules` (02:26-02:32): THE GAME EXITED DURING THE NEW-GAME START

`bench.py run rc3_rules timeout=1500 autorun=1 quickstart=1 WorldSize=WORLDSIZE_SMALL turns=2 ctl:scenario=<R10>\engine\core2\strata_core2_tests.py ctl:scn_mode=rules`
-> `GAME EXITED after 362 s`, no `bench.log` at all (the hook never wrote INIT), no message box seen, no minidump,
no Windows application-error event.
* The XML loaded completely ("uncached XML", App Init 292 s; `xml.log` 2,809 lines, the last ones Horizons_WA spawn
  infos, every file SUCCEEDED, no "fail" / "error" line). `HorizonsStrata.log` (02:31) is clean: `layers: 324
  improvement types, 45 complementary in 34 families, 16 land-use marks`, no LOAD ERROR line. `PythonErr.log` 0 bytes.
* The last signs of life: `init.log` "Begin MenuManager" (02:31:42), `initmgr.log` `CvInitMgr::GameCoreNew()`
  (02:31:44), `Checksum.log` complete (02:31:48), `LSystem.log` holds only the CITY LSystem (02:31:48). Then the
  process ended, around the first map / plot-art work of the quickstart game. `resmgr.log` was not written.
* rc3 has never run in the game before (P2 was not run), so DLL and content are both open. Split next: the same
  stage under rebuilt7g (tagged content then plays as primaries, per `R10_TOOLS.md` section 9 - no crash expected).

## Split - the cause is the GENERATED PLOT-ART FILE (02:48-03:05, three short new-game runs, all with the stage in place)

| run | DLL | plot-art file | result |
|---|---|---|---|
| `rc3_split7g` | rebuilt7g | staged (generated, sha1 2e1955817abd, 1,072,434 bytes) | GAME EXITED after 343 s, the same point (`GameCoreNew`, no bench.log) |
| `rc3_split7g_log` | rebuilt7g | staged, only `bEnableLogging:0` -> `1` | GAME EXITED after 344 s; `LSystem.log` again holds ONLY the city LSystem; the plot LSystem's "Initial System for XML/Buildings/CIV4PlotLSystem.xml" dump (written right after the city one when the file loads - seen in the probe runs) never appears |
| `rc3_split7g_liveart` | rebuilt7g | the LIVE file (sha1 17fde5f09c9b, from `probe
unackup`) | **the game starts**: INIT, START NEW (Small, 84x56), DONE turn limit |

**Finding: the exe dies (silently: no message box, no dump, no Windows error event) while it reads the generated
`Assets\XML\Buildings\CIV4PlotLSystem.xml`, before the plot LSystem is built. It does not depend on the DLL
(rebuilt7g and rc3 alike).** Everything else of the stage (XML, schema, option entry, texts, Python, the 29 new .nif /
.dds) loads: `xml.log` clean, `HorizonsStrata.log` "324 improvement types, 45 complementary in 34 families",
`PythonErr.log` empty, and the game starts with the live plot-art file.

Offline checks of the generated file (scripts `RUN\lsyscheck.py`, `RUN\lsysnames.py`, `RUN
ifcheck.py`; copy of the
file `RUN\CIV4PlotLSystem.staged.xml`), none of which found the fault:
* well-formed; 84 nodes / 129 productions (live 19 / 64); 65 new `Leaf_HzLayer_*_4x4` leaves (all 4x4, each with
  ArtRefs naming a NIF) and 65 `HzLayerProd_*` productions from PLOT_ROOT; no duplicate node name; every production
  target exists or is one of the live file's own (same list as live).
* every Improvement / Bonus / Era / ArtStyle name resolves as in the live file (the same 23 names unknown in both:
  the art-style families, `ERA_ALL`, `IMPROVEMENT_DESERT_WINDMILL`).
* new compared with live: `RegionTest 0NW` on 68 nodes (live 3), `bNotBFS:1` on 146 nodes / productions (live 16),
  **production NAMES reused** (`HzLayerProd_SOLAR_PANELS`, `_COLONY_SOLAR_ARRAY`, `_HZ_PHOTOVOLTAIC_PARK`, ... several
  productions with one name; the live file reuses only `LandImprovementProd`, `WaterWorkedProd`, `P4x2_F` and
  unnamed ones), fractional translates (`0.8,3.8`), 47 new NIF / KFM paths: the 23 staged Horizons models (all pass
  `nifkit.verify`), the rest pack paths of existing art (e.g. `Art/Units/FinalFrontier_Starbase/Starbase.kfm` /
  `.nif`, `Art/Structures/Improvements/Anti-Air Defense/SquadronDefense.nif`, `Tidal Harness/Tidal.nif`,
  `Windtrap/Windtrap.nif`, `Greenhouse/greenhouse.nif`, `buildings/Lighthouse/Lighthouse.nif`,
  `Terrain/Features/New Forest/new forest.nif`, `terrain/features/coral/coral.nif`) - not loose files, so they must be
  in the FPKs; not checked.
* For the writers / tools agent: bisect the 65 `HzLayerProd` productions + leaves (each half removed from a copy,
  one 6-minute new-game run per step, about 7 runs), or first try the cheap suspects one at a time: unique production
  names; no `RegionTest 0NW` on the new leaves; only the staged Horizons NIFs (drop the pack-path ArtRefs).

## End of block F1 (03:08): stopped after the load finding, as briefed

C1, C7, C5, A2 NOT run (the stage cannot start a game with its own plot-art file; the content fault goes back to the
writers). With the live plot-art file the rest of the stage starts (`rc3_split7g_liveart`), so the functional tests
could run that way if the coordinator wants them before the fix (they test rules / save, not drawing).
Prepared for that: `RUN\strata_core2_tests_c7.py` (copy with `scn_optionoff=1`: switches the option OFF through
`CyGame.setOption` at the run's start, instead of editing the staged option file); compiles in Python 2.4.

Restore: the generated file was put back before `python tools	est_stage.py remove` (exit 0: 71 files, 13 empty art
folders removed, 11 changed mod files byte-identical to before, DLL back to rebuilt7g; output `RUN\stage_remove.txt`).
`toolsingerprint.py diff toolsp_before_teststage_r10.json toolsp_after_teststage_r10.json`: **added 0, removed
0, changed 0, unchanged 7182** (after resetting the DLL file time). `integrate.py check` exit 0, no manifest left, bench
clean, no game, Saves folder 16 files. No save copy was made.

## Block F1 with the LIVE plot-art file (decision 32; `RUN1b.sh`, 03:33-04:15)

Stage as before (`test_stage.py install GX GW GS GL GO GE GU GK --dll rebuilt8-rc3`, exit 0, 79 files, 11 mod files),
then the generated `CIV4PlotLSystem.xml` (sha1 2e1955817abd) copied aside to `RUN\CIV4PlotLSystem.staged2.xml` and the
live file (17fde5f09c9b) put in its place. Save copy: `bench
10savesig_3310.CivBeyondSwordSave` (sha256
82a6a09cfa19c84e = the player's "jeffr March 21, AD-0895", read only). After the runs: the generated file back, then
`test_stage.py remove` (exit 0: 71 files, 13 empty art folders, 11 mod files byte-identical), DLL rebuilt7g.

| test | run(s) | result |
|---|---|---|
| C1 rules | `rc3_rules` (scenario as delivered) | **not run, test-script setup:** `E2 option True; layer flags: turbine 1 solar 1 tower 1; families turbine 52 windmill 52`, then `E2 FAIL SETUP player 0 owns only 0 bonus-free land plots`. At onStart of a quickstart game player 0 has no city yet and owns no plot. The game with the staged content and rc3 started and ran its 2 turns normally |
| C7 option OFF | `rc3_off` (`RUN\strata_core2_tests_c7.py`, `scn_optionoff=1`) | the switch works (`E2 option switched OFF by script: isOption now False`, `E2 START mode off, option False`), then the same setup gap: `IndexError` in `off()` at `landPlots(0, 1)[0]` |
| **C5 save round trip with real tagged types** | `rc3_rt2_write` / `rc3_rt2_read` (rc3, `strata_core1_layers.py`; IMPROVEMENT_WATERMILL and IMPROVEMENT_ARCHEOLOGICAL_SITE, both tagged by GX now) | **PASS**: 12 plots written (6 with one, 6 with two places, one repacked), `WRITE LAYERS rows=12 md5=ddff3baf...` = `READ LAYERS rows=12 md5=ddff3baf...`, `OK READ packing`, `OK roundtrip layers.tsv identical`, `OK roundtrip plots_old.tsv identical`, option 95 = 0 (an old save) |
| **A2 the old save under rc3 with all content** | `rc3_old_7g` (rebuilt7g, stage in place, dump) / `rc3_old_8` (rc3, read) | **PASS**: both load the 189-city save; plots md5 c51e14c05d472df55d9e2a17ab348bfb under both (= the unstaged loads of the E1 runs: the staged content changes no plot of the old save), `READ LAYERS rows=0`, `OK READ packing`, `OPTION index 95 = 0`, `OK roundtrip plots_old.tsv identical` |

Load notes with the content staged (A2 / C5): the hook's runs show no message box; the human seat is on autoplay,
so the "modifiers recalculated" question does not stop them (as in E1). The rc3 load of the big save reached LOADED in about
the time of the unstaged runs.

Fix for C1 / C7 (test script only, content untouched): `RUN\strata_core2_tests_rc3.py` = the C7 copy plus
`ensureCity()` at onStart: player 0 founds its capital on its starting plot, as the probe scenario did; compiles in
Python 2.4. C1 and C7 are rerun with it next (one more stage cycle).

### C1 / C7 rerun with `strata_core2_tests_rc3.py` (`RUN1c.sh`, 04:18-04:40; same stage, live plot-art, remove exit 0)

* **C7 `rc3_off2`: PASS**: `E2 option switched OFF by script: isOption now False`, `E2 OK OFF tagged-type-replaces-primary
  option False, IMPROVEMENT_WINDMILL + [NONE, NONE]`, `E2 SUMMARY ok 1 fail 0`. With the option off, the tagged
  windmill replaces the farm as the primary, as rebuilt7g would play it.
* C1 `rc3_rules2`: the capital is founded (22,14), but this coastal start owns only 1 bonus-free land plot, and rules()
  wants at least 12 (of 30): `E2 FAIL SETUP player 0 owns only 1 bonus-free land plots`. The copy now also gives
  player 0 the nearest unowned bonus-free land plots (rings 1-8) until 30 are owned; rerun of C1 alone follows.

### C1 third pass `rc3_rules3` (`RUN1d.sh`, 04:42-04:58; same stage, live plot-art, remove exit 0): 14 OK, 5 FAIL

Setup: capital (22,14), 38 owned bonus-free land plots. Option ON; layer flags turbine 1 / solar 1 / tower 1; the
windmill and turbine share family 52.

* **OK (14):** R1a turbine allowed on a farm; R1b turbine beside the farm; **R1c yields add up (farm [2,0,0] + turbine
  = [2,7,6])**; **R2a solar refused on a farm (refusal 4 = land use)**; R2b solar allowed on a mine; R3a two places
  filled (windmill + wooden watchtower); R3b third refused (3 = no free place); **R4a family upgrade in place
  (windmill -> modern windmill)**; R4b no downgrade by building (2); **R5 primary build destroys the conflicting
  complementaries**; **R8 mutation loop: 600 mutations, 0 dirty checks, 0 mismatch entries, sight checked**; R10
  pillage order (layers 2, 1, 0, then the road); R12a windmill refused on a lumberjack forest; **R11 the solar pedia
  text names cropland (441 chars)**.
* **FAIL (5), all judged test-setup, not content (my reading):**
  - R6 "no worked land plot in the first city" and R7 "no owned resource plot connected to the capital": the city is
    founded at onStart of turn 0, size 1, and has not yet picked a worked plot or connected a resource.
  - R12z (the CONTROL: windmill allowed on a bare forest hill) `canBuild(windmill) 0`, and R12b (windmill on a bare
    hill) 0 as well. With the control failing, R12a / R12c prove nothing. R12c `canBuild(airborne wind)` on the
    lumberjack forest also 0 (GS's Airborne Wind Station is in the game now; no SKIP line). Likely cause: the test
    plot `plots[6]` comes from my ring-filling (outside the new city's work radius), and a Windmill build needs
    more than ownership there. Not narrowed further.
* To finish C1: run the copy one turn later (onTurn instead of onStart, so the city works its plots), or pick R6 /
  R7 / R12 plots inside the city radius. That is a test-script change for the next job, not content.

## Block F1 - end state (05:00)

C5 PASS, A2 PASS, C7 PASS, C1 14 / 19 (5 setup FAILs, above). Three stage cycles, each removed with exit 0, the
generated plot-art file put back before every remove. Afterwards: `fingerprint.py diff toolsp_before_teststage_r10.json
toolsp_after_teststage_r10.json` **added 0, removed 0, changed 0, unchanged 7182**; `integrate.py check` exit 0; DLL
rebuilt7g (sha1 e8f88e9b500d, file time reset); no manifest; bench clean; no game; save copies deleted
(`bench
10saves` removed); Saves folder 16 files.

## Plot-art variants (decision 32; `engine\gfxariants\README.md`; `RUNar.sh`, 06:35-06:52)

Stage as before (rc3, eight batches); for each variant its `CIV4PlotLSystem.xml` copied over the staged file, then a
new Small game, 1 turn; "loads" = the hook wrote `START NEW`. Order per the README: V1, then V2 because V1 loaded.

| variant | sha1 | result |
|---|---|---|
| `V1_generic_live` (only the generic production's Improvement list = the live text, 371 chars) | e05b30ce222f | **LOADS** (`START NEW ... WORLDSIZE_SMALL`, `DONE turn limit`, 291 s) |
| `V2_band_one_prod` (only: one production per band Type; the long list kept, 1,627 chars / 59 items) | 666411da5bf3 | **EXITS** (`GAME EXITED after 313 s`, no bench.log - the same silent exit) |

**README table row 1: the cause is the long attribute** - the generic PLOT_ROOT production's `Improvement`
attribute with 59 items / 1,627 characters (the live file's longest is 371 / 16). The 75 PLOT_ROOT productions, the
reused production names, `RegionTest 0NW` and the new art paths are innocent (V1 has all of them and loads). Fix per
the README: generator default without exclusions in the generic production (`--generic-budget=0`); **V1 is the fixed
file.** (Exactly where the exe's limit sits - characters or items, between 430 / 18, which loaded in the probe, and
1,627 / 59 - is not measured.)

Restore: the generated file put back, `test_stage.py remove` exit 0, DLL rebuilt7g; fingerprint diff **0 / 0 / 0**
(7182 unchanged), `integrate.py check` exit 0.

## Cut run (decision 35, 05:20): `rc3_rules5`

The C1 rerun with `RUN\strata_core2_tests_rc3b.py` (setup fixed: capital grown to 6, a connected test resource
BONUS_BARLEY with a road beside it, test plots nearest the capital, rules run one game turn later, `r12diag` logging
why `canBuild` refuses) and plot-art V1 in the stage: its game ended at 246 s before the hook wrote anything (stopped
from outside, decision 35). The script's own end ran: `test_stage.py remove` exit 0, rebuilt7g; fingerprint diff 0 / 0
/ 0, `integrate.py check` exit 0. (The run before it, `rc3_rules4`, reached the game but the scenario's onTurn raised
`AttributeError: 'CyCity' object has no attribute 'getNumCityPlots'` - fixed in the copy.) Rerun in block F2 below.

## Block F2 (decision 35; `RUN2.sh`, 06:02-06:25): stage + plot-art V1, C1 rerun, drawing run - both stopped at setup

Step 3(a) (the variants) was already done before decision 35 (section "Plot-art variants": V1 loads, V2 exits, cause
named), so V1 went straight into the stage.
* C1 `rc3_rules6` (`RUN\strata_core2_tests_rc3b.py`): setup ran (BONUS_BARLEY with a road beside the capital,
  37 owned plots, capital grown); at turn 1 `capital pop 5 works (23,14)`, then `E2 FAIL SETUP player 0 owns only 0
  bonus-free land plots`. The turn's culture pass took back the ownership my setup had given by script. Fix in the
  copy: the ownership is filled again right before the rules run (`fillOwned`).
* C4 `rc3_gfx` (`engine\gfx\strata_gfx_tests.py` as delivered): `E3 map 96 x 64; option MAP_MULTIPLE_IMPROVEMENTS
  True`, `E3 batch GL installed: (j) gets an Apiary (CE), site (k) mine + Qanat (CW) + Pumpjack (CE)`, then `E3 no
  two land plots next to the capital - stop`, `DONE strata_gfx: setup failed`; no picture. Counters start at 0,
  PythonErr.log empty, no `PROXY POINTER`. Cause: `pickLand` is greedy. On the bench's map (capital (52,11), sea to
  the west) its first pick (east) blocks the other land neighbours, which all lie within 1 of it, although
  north-east + south-east are two apart. Fix in a copy: `RUN\strata_gfx_tests_rc3.py` adds `pickPair()` (tries every
  pair) as the last fall-back.
* Restore: generated file back, `test_stage.py remove` exit 0, rebuilt7g.

## Block F3 (`RUN3.sh`, 06:27-07:05): stage + plot-art V1; C1 16 / 19, drawing run complete

### C1 `rc3_rules7` (copy rc3b with the ownership re-filled before the rules): 16 OK, 3 FAIL

New passes against F1: **R6 worked-farm-plus-turbine** (tile [7,1,4] -> [7,8,10], turbine adds [0,7,6], city [8,8,18] ->
[8,15,25]) and **R7 resource-kept-by-the-other-provider** (BONUS_BARLEY: bare 0, two providers 1, one 1, none 0,
validator clean); R1-R5, R8 (600 mutations, 0 mismatches), R10, R11, R12a as before.
R12z / R12b / R12c still FAIL. The diagnostic `r12diag` (logged before R12z and R12b, plot (26,13)): build tech 269
yes, improvement tech 269 yes, feature tech 168 yes, `canHaveImprovement` True, hills make it valid, no flatland /
river need, owner 0 / team 0, workers able: UNIT_WORKANIMAL / WORKBUFFALO / WORKMULE / WORKELEPHANT, **working city
none**, `canBuild(testVisible)` True, `canBuild` False. In `CvPlot::canBuild` the only non-visible condition left is
`GET_PLAYER(ePlayer).getTeam() != getTeam() || !isInCultureRangeOfCityByPlayer(getOwner())` -> the plot (4 from the
capital) is owned by script but lies outside the capital's culture range: **setup, not rc3**. Fix in the copy: the
capital gets 20,000 culture at founding (`changeCulture(0, 20000, True)`), so its range covers the test plots after
the first turn. Run in block F4.

### C4 drawing `rc3_gfx2` (copy `RUN\strata_gfx_tests_rc3.py`, pair search): 69 pictures, all accepted (pw2 1600x900)

Setup with the real content, all through the rules (`refusal before 0` for every placement): sites a (55,10)
FARM + [STONE_WATCHTOWER]; b (54,8) MINE on hills + [MODERN_WINDMILL, STONE_WATCHTOWER]; c (56,8) TOWN + [MODERN_WINDMILL];
d (61,11) forest, no primary + [STONE_WATCHTOWER] (far, unowned); e (50,9) FISHING_BOATS + [SEA_MILL]; f (57,10) FARM +
[WINDMILL]; g (52,12) no primary + [MODERN_WINDMILL, STONE_WATCHTOWER] beside the capital; h (55,6) MINE on hills +
[SOLAR_PANELS] (band); i (53,10) FARM + [MODERN_WINDMILL] beside the capital (worked); j (55,16) FARM +
[GROUNDWATER_WELL, HZ_APIARY]; k (57,16) MINE on hills + [HZ_QANAT, HZ_PUMPJACK]. Every `validate-*` OK.
Checks: `drawn-D1` OK (15 builders for 15 remembered complementaries); D3 era change done (no counter change);
D4a / D4b / D4c OK (fog memory kept, other team's memory, seen again forgets; builder destroyed 1);
**D5 FAIL twice**: pillage of (b) turned the newest layer STONE_WATCHTOWER into WOODEN_WATCHTOWER (`MINE +
[MODERN_WINDMILL, STONE_WATCHTOWER] -> MINE + [MODERN_WINDMILL, WOODEN_WATCHTOWER]`) instead of removing it, and so no
builder was destroyed. It looks like the watchtower's pillage DOWNGRADE (its `ImprovementPillage` chain) applied to a
complementary place; whether that is the intended rule is for the engine / rules owner. D6 counters 0 hits; D7
save, LEAVE TO THE MAIN MENU with 15 proxies alive, load in the same process: **no crash at the teardown**, all 11
sites' layers and memory loaded (D7a OK x11), builders 14 after the camera's visit (= the remembered
complementaries); second instance `E3 SUMMARY ok 12 fail 0`. `PROXY POINTER` 0, PythonErr.log empty.

Pictures (`HZench\out
c3_gfx2\shots\`; what each should show):
* `d1_<site>_default` / `_close` for a-k: each site's primary in the centre and its complementaries in their homes
  (watchtower NW, turbine / windmill / sea mill NE, solar band in the front S-SW-SE, well / qanat CW, apiary /
  pumpjack CE); `d1_overview`: the row of sites.
* `d2_b_frame1-3`, `d2_g_frame1-3`, `d2_i_frame1-3`: animation; the turbine of (i) (worked) should turn, (b) and (g)
  as their worked state says.
* `d3_b_industrial` / `_atomic`, `d3_f_...`, `d3_g_...`: era art of the mine (b), the windmill (f) and (g) redrawn.
* `d4_d_visible`, `d4_d_fogged`, `d4_d_fogged_removed`, `d4_d_seen_again`: fog memory of the watchtower on (d).
* `d5_b_before`, `d5_b_after_pillage`: (b) before / after the pillage (shows the downgrade above).
* `d6_b_unit`: a unit on (b) with the interface.
* `d7_reload_<site>_default` / `_close`: every site after leaving to the main menu and loading the save.
(I looked at `d1_h_close` only to rule out a capture fault: a real frame - mine with the panel band in front.)

Restore: generated file back, `test_stage.py remove` exit 0, rebuilt7g.

## Block F4 (`RUN4.sh`, 07:07-07:22): C1 `rc3_rules8` - **19 OK, 0 FAIL**

Copy rc3b with the capital's culture (20,000 at founding). Turn 1: capital pop 5 works (22,12) (23,12) (23,14) (24,13)
(24,14). **R12z windmill-allowed-on-bare-forest-hill OK (canBuild 1), R12a windmill-refused-on-lumberjack-forest OK,
R12c airborne-wind-allowed-on-the-forest OK (GS's Airborne Wind Station), R12b windmill-allowed-on-bare-hill OK**.
`r12diag` on the same plot (26,13) now says `canBuild True` (still "working city none": the culture range, not the
work radius, was the missing condition). With R1-R11 as in F3, rules C1 passes in full on rc3 with the real
content. No rule case fails against rc3. The three causes were all setup: no city / ownership at turn 0, a fresh
size-1 city working nothing, and test plots owned by script outside the culture range.

## End of the session's blocks (07:24)

`test_stage.py remove` exit 0 after every block (F2, F3, F4); the generated plot-art file was put back first each time.
Final: DLL rebuilt7g (sha1 e8f88e9b500d, original file time), `fingerprint.py diff toolsp_before_teststage_r10.json
toolsp_after_teststage_r10.json` **added 0, removed 0, changed 0, unchanged 7182** (also 0 / 0 / 0 against the
session's earlier `fp_before_t2.json`), `integrate.py check` exit 0, no manifest, bench clean, no game, no save copy
left, Saves folder 16 files. (One F3 "?" line - DLL file time only - came from the time F2 left. It is gone after the
time reset.)

## Block F5 (decision 36; `RUN5.sh`, 07:40-09:00): AI tests, counters, usage

Stage with rc3, eight batches; `gfx\out_v2` still carries the failing file (sha1 2e1955817abd, 03:06), so V1 was
swapped in. First attempt stopped and cleaned up (stage removed, 0 / 0 / 0): the delivered `strata_ai_tests.py` and my
C2 copy called `GC.getMAX_CIV_PLAYERS()`, which this DLL does not have (`AttributeError`; the loader has
`getMAX_PC_PLAYERS`). Fixed in copies: `RUN\strata_ai_tests_rc3.py`, `RUN\strata_core2_tests_rc3c.py`.

### C3 AI with layers (`rc3_city` safe automation OFF, `rc3_city_safe` ON; Small, Industrial, 30 turns)

Both runs play the same game (same seeds). Setup gave 0 farms / mines (at onStart the AIs have settlers only), so
the AI did all building by itself. Events: comp_added 2, comp_upgraded 0, comp_lost_with_primary_change 0,
primary_replaced 0, primary_removed 1, primary_added 20, conflict_tiles 0 (the 2 placed: an Archaeological Site on a
bare tile, a Shelterbelt beside a Pasture).
* OK: E1 complementaries-added (2), E1-Q2 never-removed-for-a-primary (0), E4 no-conflicting-tile (0), and with safe
  automation ON E2 safe-automation-replaces-no-primary (0). OFF: E3 note "primaries replaced 0".
* **FAIL E10 no-oscillation: 1 tile changed its layers more than twice** (both runs; the tile is in the ev lines of
  `bench\out
c3_cityench.log`; the only removal is the Fort at (47,21), built, removed, and then a Pasture +
  Shelterbelt there).
* **FAIL VALID map-validator: 40 `MISMATCH plot x,y yield k cached n, recount n-1` lines** (yield 1 production and 2
  commerce; e.g. `plot 28,9 yield 2 cached 2, recount 1`, `plot 27,14 yield 1 cached 5, recount 4`). The plots lie in
  rings around AI cities and nearly all carry NO complementary improvement, so this looks like a yield source
  the validator's recount does not know (a city- or route-based +1), not a layer fault. For the engine agent. The
  same check passed in C1's fresh game (no grown cities).
* EAI SUMMARY: OFF ok 3 fail 2, ON ok 4 fail 2.

### C2 counters after 50 turns of autoplay (`rc3_auto`, copy rc3c: placement delayed to game turn 10)

At turn 10 the players own only 1-5 bonus-free land plots each; the random placement put **0** complementaries
(`R9a validator-at-start` OK, trivially). **R9b FAIL after 50 turns: plot-group zobrist mismatches for every player**,
e.g. `MISMATCH plot group 16391 of player 1 zobrist 0/-51324049, recount -51324049/-51324049` (10 lines). With no
complementary improvement anywhere, this is the validator against the unchanged engine's plot-group hash
(cached 0, recount nonzero), not a layer fault, but it is the validator's verdict. For the engine agent. As a layer
test C2 proved nothing this time: a delayed start in a prehistoric game owns too little land. An Industrial-era start
would fill it.

### C6 "does the AI use it" (`rc3_new_8`, Standard, Industrial, seeds 777 / 31337, usage scenario)

**Complementary improvements on AI land: T 740 0, T 750 5, T 760 29, T 770 51, T 780 60, T 790 94, T 800 110, T 810 117, T 820
130.** At T 820 per player (primary only / +1 / +2 / complementary only): p0 21/8/1/0, p1 29/0/0/1, p2 23/4/2/0,
p3 30/9/9/0, p4 24/1/0/0, p5 20/7/11/1, p6 8/4/4/0, p7 13/4/18/1. Types seen in the ev lines: Watermill, Shelterbelt,
Windmill, Wayside Inn, Terraces, Apiary. No conflict-tile line. Mean turn time 3.39 s over 81 turns.
**The game ended silently after `T 820`**, in game turn 821, 658 s after launch: `GAME EXITED`, no message box, no
minidump, no Windows error event, PythonErr.log empty. The run stops 19 turns short of 100. Not narrowed: a possible
crash in turn 821 of this fixed-seed game under rc3, reproducible by rerunning `rc3_new_8` (fixed seeds).
(Side find: two minidumps of this morning, `Beyond the Sword\MiniDump-v44.BETA.8419-20261017-030800.dmp` (33,394
bytes) and `...-031839.dmp` (32,022), belong to the two version-1 trace runs, `t1a_7htr` and `t2a_7gtr`, that ended in
the XML load: the crash dumps of the first trace build.)

## Measure M1 (blocks F6 / F6b / F6c, 09:00-10:15; scenario `RUN\m1_measure.py`; stage + V1; a fresh copy of the player's "jeffr March 21, AD-0895", sha256 82a6a09cfa19c84e, deleted after each block)

City: **London (61,42), population 82, 36 worked land tiles**; player 0 got the 561 missing technologies (now
every one). Figures of the city (`getYieldRate`, after modifiers; base = `getPlotYield`):

| state | production base / city rate | commerce yield base / city rate | food city rate |
|---|---|---|---|
| (a) as it stands, every technology | 546 / **14,771** (modifier 1074%) | 364 / **4,600** (223%) | 3,813 |
| (b) turbine + Tandem park placed, same 36 worked tiles (unchanged by the placement) | 1,766 / **27,874** | 1,416 / **6,946** | 3,813 |
| (c) one turn later (the governor kept the 36 tiles; pop 83) | 1,766 / **27,932** | 1,416 / **6,975** | 3,818 |

**Production +88.7 % (b against a), +89.1 % after one turn; commerce yield +51.0 % / +51.6 %** (the worked tiles alone:
production 502 -> 1,722, +243 %; commerce 340 -> 1,392, +309 %). Placement through the real rules
(`getPlacementRefusal`, then `setImprovementType`): **turbine on all 36; Tandem park on 28, refused on 8 (refusal 4,
land use: 6 Hybrid Forests = woodland, 2 Wildlife Sanctuaries = preserve)**. Final tiles: 10 Mountain Mines, 8
Modern Mines, 1 Quarry and **9 Vertical Farms** with turbine + park; 6 Hybrid Forests and 2 Sanctuaries with the
turbine only. No tile took neither; no primary changed. Note for the ruling: the Vertical Farm takes the park, because
its marks do not include cropland (example tile (58,42): 36/3/13 -> 36/44/48). Commerce rates after (b): research
28,311 -> 33,101 (gold, culture, espionage unchanged: research is the city's commerce slider target).

**Two invalid runs before it, kept for the record:** `m1_rc3b` measured with the save's own option state. The save
predates the option, so it reads OFF (core1 D1), and every tagged build REPLACED the primary (C7's rule): the
tiles ended as bare Tandem parks, with food 3,813 -> 2,950 and production "only" +55.8 %. `m1_rc3d` switches the option
ON by script (`CyGame.setOption`) before anything is placed; that is the run above. (`m1_rc3` was stopped by a call
error, `getBaseYieldRateModifier` needs two arguments.)

## End of block F5 / F6 (10:17)

C3 2 runs, C2, C6 and M1 done; every block ended with `test_stage.py remove` exit 0 (generated file put back first), save
copies deleted. Final: DLL rebuilt7g (original file time), `fingerprint.py diff toolsp_before_teststage_r10.json
toolsp_after_teststage_r10.json` **added 0, removed 0, changed 0, unchanged 7182**, `integrate.py check` exit 0, no
manifest, bench clean, no game, Saves folder 16 files.

## F7 - the turn-821 exit of `rc3_new_8` (decision 38; `RUN7.sh`, `RUN7b.sh`, 07:55-08:22)

Same stage (rc3, eight batches, plot-art V1), same command and seeds as `rc3_new_8`, scenario copy
`RUN\strata_ai_tests_f7.py` (= the C6 copy + proxy counters at every usage line, a usage line every turn from 810, a
save at turn 815 into the run folder; neither draws a random number). Watcher `RUN\memwatch.py`: attached to the game
as a debugger through kernel32 (`DebugActiveProcess`, kill-on-exit off; first-chance exceptions passed on, a full
minidump on a second-chance one, the exit code at the end), plus every 10 s working set / private bytes / virtual size
/ largest free block below 4 GB and the game turn. No software installed, no registry change. No crash catcher
(procdump, cdb) is on this PC, hence the own one.

| run | reached | game vs `rc3_new_8` | exit | second-chance exceptions |
|---|---|---|---|---|
| `rc3_new_8b` | T 839, `DONE turn limit` (687 s) | the same game T 740-792, another from T 793 | code 1 = the bench's kill at the end | none, no dump |
| `rc3_new_8c` | T 839, `DONE turn limit` (672 s) | the same game T 740-807, another from T 808 | code 1 (bench) | none, no dump |

**Not reproduced in two runs, with a caveat:** neither run reached turn 821 in the ORIGINAL game's state, because the
games part from `rc3_new_8` at T 793 and T 808 (the known two-games effect, decision 34). A replay of exactly that state is
impossible without its save, which the original run did not write. The turn-815 saves of both runs
(`bench\out
c3_new_8b7_t815.CivBeyondSwordSave`, `...8c\...`) were kept as short repros of THESE games (both
passed 821 without a fault, so the step-2 save runs did not trigger).
Memory (`RUN7\mem_rc3_new_8b.txt`, `..._8c.txt`): working set 1,118 MB (T 750) -> 1,235 MB (T 839), private 1,074
-> 1,171 MB, virtual 2,737 -> 2,833 MB, largest free block 1,317 -> 1,222 MB (free 1,264 MB) - flat from T 815 on
(+2 MB per 10 turns); no sign of address-space exhaustion. Proxy counters (`EAI F7 counters`): 0 proxy pointers
throughout; proxies / builders alive 0 (T 750), 8 (760), 23 (770), 35 (790), 40 (815-820), 54 (T 837-840), destroyed 0.
Complementaries on AI land at T 840: 171. Mean turn times 3.66 s (8b) / 3.61 s (8c) over 100 turns.
Restore: generated file back, `test_stage.py remove` exit 0 after each run, rebuilt7g; final fingerprint diff
**0 / 0 / 0** (7182 unchanged), `integrate.py check` exit 0, bench clean, no game, Saves folder 16 files.

## F8 (decision 39; `RUN8.sh`, 08:26-09:12; every game with `RUN\memwatch.py` attached)

**Stage / load:** `test_stage.py install` exit 0, 85 files; the stage's own generated plot-art file **1,070,921 bytes**
(sha1 2c9b15a509cc) - the expected size; **no V1 swap, and it loads** (three games started on it). `xml.log` 0 fail
lines, `PythonErr.log` 0 bytes, `HorizonsStrata.log` `324 improvement types, 45 complementary in 34 families, 16 land-use
marks`, `resmgr.log` names **no** Horizons / round-10 path (only the known core lines: Helmschmuck, Grenadier,
camelarcher textures and the empty-name scene).

### Picture run 2: **the exe crashes right after the setup, twice, before the first picture**

`rc3_gfx3` (watcher with debugger) and `rc3_gfx4` (watcher without debugger, `RUN8p.sh`) both: setup complete,
every site placed through the rules and checked (`E3 OK place-l` ... `place-y`, `validate-*` all OK, pair search used,
sites `l(55,12) m(49,16) n(58,8) o(58,6) p(51,17) q(53,17) r(59,11) s(59,16) t(46,18) u(48,18) v(55,18) w(57,18)
x(59,18) y(60,9)`), `SCENARIO onStart done`, then the game ends **6-8 s later with exit code 0xC0000005**, before the
first picture (the bench's "FRONT FAILED" of the first try was this crash, not the debugger). The game's own
minidump of `rc3_gfx4` (`Beyond the Sword\MiniDump-v44.BETA.8419-20261017-092032.dmp`, read with `RUN\dmpread.py`):
**access violation reading 0x0000002C at `Civ4BeyondSword.exe+0x545cc7`** (ecx = eax = 0: a NULL object's member at
+0x2c), in the exe's drawing path (exe frames +0x55f878 / +0x51a4ac / +0x4f6cd6, nvd3dum below), not in our DLL; no
CvGameCoreDLL frame near the top. All 40 round-10 .nif models pass `nifkit.verify` offline (`RUN
ifcheck2.py`,
bad 0), so a broken model file is not shown. Picture set 1 drew without a crash on the V1 file (F-runs).

**Cause narrowed (3 more runs, same crash address each time):**
- `rc3_gfx5` (`RUN8s.sh`, copy `RUN\strata_gfx_tests_f8.py` with `scn_step=1`: set-2 sites placed one at a time on
  camera): crashes before the first step, so **set 1 alone** (sites a-k) crashes the exe with the generated file
  (dump `MiniDump-...-093243.dmp`, same `exe+0x545cc7`).
- `rc3_gfx6` (`RUN8g.sh`): variant **G1** = the generated file with only its 5 hunks that give the three new
  KFM-less models (`hz_impr_wind_turbine`, `hz_impr_offshore_turbine`, `hz_impr_groundwater_well`) taken back to V1's
  text (`RUN\mkvariant_g1.py` -> `gfxariants\G1_gen_kfm_models_v1`). Set 1 draws; set-2 steps l ... v draw; **it crashes
  on step (w), Farm + ARCHEOLOGICAL_SITE** (dump `...-094515.dmp`, same address).
- **The pattern:** every crashing type is a LIVE improvement whose art define has a KFM (WINDMILL / MODERN_WINDMILL /
  SEA_MILL -> `windmill(_mod).kfm`, GROUNDWATER_WELL -> `OilWell.kfm`, ARCHEOLOGICAL_SITE and FOSSIL_DIG_SITE ->
  `ForestPreserve.kfm`), and its plot-art ArtRef now names a new static NIF with no `KFM:` line. The new HZ types
  (art define `<KFM/>`: pumpjack, shrine, solar parks, ...) draw fine with KFM-less models. **Reading: a KFM-less ArtRef
  on a type whose art define has a KFM -> NULL animation object in the exe (+0x2c).** Not tested: (x) fossil dig site
  (left out; same art define as (w)). V1 also carries the new archaeological-site model, so the C6 exit at T 821
  (V1) and the soak's T 956 exit fit this cause (AI-built archaeological sites); not proven.

**Picture run 2 proper, `rc3_gfx7` (`RUN8h.sh`): G1 swapped in, sites w / x left out, full queue: DONE, 122 pictures**
(`bench\out
c3_gfx7\shots`), no crash, `E3 SUMMARY ok 24 fail 0` after the reload, plus the pre-reload lines:
`OK drawn-D1` (28 builders), **D5 OK both steps: STONE -> WOODEN_WATCHTOWER (builder kept), then a second pillage ->
empty (builder destroyed)**, D7 reload without a teardown crash, D7a all 24 sites (incl. l-v, y) loaded. **D4a FAIL is
setup trouble**: (d) stayed visible after the fog unit left (`visible True`; the new set-2 ownership near (d) gives
sight), so the plot was never fogged; D4 passed in F3 with this DLL. Not rerun.
Pictures and what each should show: `d1_<site>_default / _close` for a-v, y (l solar alone, blanket; m / n / o mine +
the three solar rungs as a SW-S-SE band; p town + solar band; q farm + Airborne Wind NW; r farm + Wayside Shrine; s farm +
Inn + Broadcast Mast as one NW pair; t pumpjack; u seismic survey; v carbon capture beside a mine; y windmill alone);
`d1_overview`; `d2_b|g|i_frame1-3` (only i, worked, turns); `d3_b|f|g|l|y_industrial / _atomic` (era art);
`d4_d_visible / fogged / fogged_removed / seen_again` (invalid this run, see D4a); `d5_b_before / after_pillage /
after_pillage2`; `d6_b_unit`; `d7_reload_<site>_default / _close`. Also `bench\out
c3_gfx6\shots8step_l ... v`.
G1 uses live models for windmill / sea mill / well, so sites b c e f g i j y show live art, not the new turbines / well.
**Windmill corner (asked):** **no.** `d3_f_industrial`: stone windmill at the farm's NE corner; `d3_f_atomic`: a smaller
stone windmill at the tile centre beside the farmhouse. The lone windmill (y) does the same (`d3_y_industrial` NE,
`d3_y_atomic` centre). Both atomic pictures show the art define's stone model, not the atomic ArtRef's model, which
under G1 is the live `windmill_mod`. So the era-split ArtRef is not chosen, with or without a primary, and the corner
is lost with it. My reading.

### C3 once more `rc3_city2` (corrected `enginei\strata_ai_tests.py`): ok 3, fail 2

Same game as before (comp_added 2, primary_removed 1, conflict_tiles 0). OK: E1 complementaries-added (2), E1-Q2 (0),
E4 (0). **E10 FAIL "1 tiles went back to an earlier layer state"**: the tile is (47,21): bare -> FORT -> bare
(`primary_removed`, the AI's own fort removed again) -> PASTURE + Shelterbelt. The return to the earlier state is the
fort on a bare tile, a primary-only event. **VALID FAIL**: the new NOTE classes 24 lines as stale engine caches
(outer-ring yields, plot-group hint hash), but **32 lines stay in the FAIL**, all of the same kind (`MISMATCH plot 28,9
yield 2 cached 2, recount 1`, ... `plot 43,33 yield 1 cached 2, recount 1`: commerce / production cached one higher
than the recount, tiles around AI cities); the classifier does not catch them yet.

### The soak `rc3_soak` (Standard, Industrial, seeds 777 / 31337, 300 turns asked): **ACCESS VIOLATION in turn 956**

| T | complementaries on AI land | proxies / builders alive | save |
|---|---|---|---|
| 740 | 0 | 0 | - |
| 790 | 94 | 35 | `soak_t790` |
| 840 | 171 | 54 | `soak_t840` |
| 890 | 305 | 78 | `soak_t890` |
| 940 | 464 | 97 | `soak_t940` (the last) |

0 proxy pointers throughout, builders destroyed 0. **The game ended after `T 955`, at 09:09:12, 216 turns in, by
itself: exit code 0xC0000005 (access violation)**, recorded by the watcher as the process's exit code. **No
second-chance exception reached the debugger, so no dump**: the game's own handler ended the process after a FIRST-chance
access violation, which my watcher passed on without logging. The watcher now logs every first-chance exception
and dumps on the first two first-chance access violations, for the next run. Without a debugger the game writes its own
dump to `Beyond the Sword\MiniDump-*.dmp` (see the picture runs), so a crash hunt can also run with no debugger. No message box, PythonErr.log empty. The validator's end
check did not run. Memory at the end: working set 1,314 MB, private 1,239 MB, virtual 2,896 MB, largest free block
1,159 MB (free 1,199 MB) - no address-space exhaustion (start: virtual 1,795 MB). Mean turn time T 740-789 2.84 s, last
50 turns 9.42 s. Kept: the last save `bench\out
c3_soak\soak_t940.CivBeyondSwordSave` (and t790 / t840 / t890), the
last 50 log lines `RUN8\soak_last50.txt`, the memory log `RUN8\mem_rc3_soak.txt`. Not rerun (as briefed).
This is very likely the same kind of silent end as `rc3_new_8` in turn 821 (that run had no watcher; its exit code is
unknown).

**Restore (F8, after the last run 10:22):** test stage removed every time (staged plot-art put back first in the G1 runs,
sha1 2c9b15a509cc); `rebuilt7g` in use (sha1 e8f88e9b500d), DLL time reset; fingerprint diff **added 0, removed 0,
changed 0** (7,182); `integrate.py check` exit 0; bench clean, no game running; the player's Saves folder 16 files
(never touched, no copies made). Kept: the four soak saves and the two G1 picture-run saves in `bench\out`, the game's
dumps `MiniDump-v44.BETA.8419-20261017-092032 / 093243 / 094515.dmp` in `Beyond the Sword`.

## F9a (decision 40; `RUN9a.sh`, 10:19-11:09; staging UNCHANGED, generated plot-art 1,070,921 bytes sha1 2c9b15a509cc; watcher without debugger)

Save `bench\out
c3_soak\soak_t940.CivBeyondSwordSave` loaded through `ab.py` (8.3 folder path + long name), usage scenario
copy `RUN\strata_ai_tests_f9a.py` (every layer event with its turn, era log of every player, census every turn).
- **Try 1 `rc3_f9a`: setup fault.** `ab.py`'s default `killhuman=1` removed player 0's 161 units at the load, and the
  hook's autoplay was reset before player 0's next turn (known bench fact: a loaded save needs `keepAutoplay` in
  onPlayerBegin). So the game waited at the human's turn 941. It ended at 10:32:44 with **exit code 1, no dump**.
- **Try 2 `rc3_f9a2`: same autoplay fault** (killhuman=0 now). Window picture `RUN99a2_window.png`: the human's
  units are waiting for orders, and the profile `RUN9\profile_f9a2.txt` shows only drawing (DLL 3.5%). I ended it
  myself (`bench.py finish`).
- **Run 3 `rc3_f9a3` (the scenario sets autoplay again at every player-0 turn): played T 941 -> 970, then the game
  ended by itself during the AI part of turn 971** (after `P 0 end 1.52`). It ended at 11:08:10 with **exit code
  0x00000001 and NO minidump**. The last dump in `Beyond the Sword` is still F8's 09:45. So this is **not shown to be
  the `exe+0x545cc7` fault**: each of the three times that fault hit without a debugger, it exited with 0xC0000005
  and wrote a dump.
  - Try 1 also ended with code 1 and no dump, while idle at the human's turn, so exit code 1 does not need a turn to
    be playing.
  - Code 1 is also what a `taskkill /F` leaves. Nothing of mine sent one (ab.py only watches). Another agent's
    `tools/assemble.py --dll rebuilt8-rc1` (started 10:28) and `integrate.py gather` (10:35) were running during these
    runs. Neither contains a kill, and the round-10 staging was not changed (no G* file newer than 10:15).
  - Era: every player stayed in C2C_ERA_INDUSTRIAL from T 940 to 970 (active player 0: Industrial, no change).
  - KFM-type events in T 941-970: 33 Windmills added (industrial art = live WindMill.nif + KFM, not a KFM-less
    model), the last at T 970 (64,51) owner 4 and (69,55) owner 3. One FOSSIL_DIG_SITE at T 965 (66,56) owner 3.
    No archaeological site, modern windmill, groundwater well or sea mill added.
  - Memory at the end: virtual 2,846 MB, largest free 1,210 MB. Turn time 11-16 s. Proxies alive 136 at T 970,
    complementaries on AI land 630.
  - The brief's "second try" was used by try 2 (a setup fault, not a test), so I did not run again.
  - To see an exit with code 1, the watcher needs the debugger (`memwatch.py --debug`, which now logs every
    first-chance exception and dumps on the first two access violations). Proposed for F9b; not done here.
- Restore: stage removed after each try; `rebuilt7g` in use, DLL time reset; fingerprint diff **0 / 0 / 0** (7,182)
  after each try; `integrate.py check` exit 0; bench clean, no game; Saves 16 files. The bench's own `AutoSave_Initial`
  was restored by the bench and its scratch file WBQuickSave was noted; no player save was touched. `F9A_DONE.txt` was
  written.

## F9b-1 (decisions 40-42; `RUN9b1.sh`, 11:20-11:58; new fingerprint baseline 7,183 files incl. batch XB)

**Stage / load:** `test_stage.py install` exit 0, 91 files. Generated plot-art file **1,060,044 bytes, sha1 476f9f077f42**
(as expected), `Modules\Horizons\Horizons_GX_ArtOverrides_CIV4ArtDefines_Improvement.xml` present (2,533 bytes).
Both games: `xml.log` 0 fail lines, `PythonErr.log` 0 bytes, `HorizonsStrata.log` 324 / 45 in 34 families / 16 marks,
`resmgr.log` names no Horizons / round-10 path. Text key `TXT_KEY_GREAT_PERSON_HZ_BAO_ZHENG_PEDIA` resolves to a text
(104 characters, starting `<b>`), not the key. No pack tool (assemble / integrate / test_stage / generators) was
running before or after either game (process list checked at each point).

**Picture run 3 `rc3_gfx8`** (copy `RUN\strata_gfx_tests_f9b.py` = the new `gfx\strata_gfx_tests.py` + the text line;
watcher without debugger): **DONE, no crash, no new dump; `E3 SUMMARY ok 30 fail 0`, 146 pictures**
(`bench\out
c3_gfx8\shots`). Every site placed and validated, including dig sites w / x and z / A / B / C (C =
Floating Solar on lake shore (62,7)). D4 re-picked ((d) moved to (42,6)): **D4a / b / c OK**. D5 OK (Stone -> Wooden
-> empty). D7 reload OK.
- **K1 was SKIPPED in the game** (my copy looked for `artdefine_overrides.tsv` beside itself). I ran the same check
  outside the game on the installed files while the stage was in (`RUN\k1_offline.py`): **ok 5, fail 0**. The
  archaeological site, fossil dig site, groundwater well, modern windmill and sea mill art defines all come from the
  override module, each with its new NIF and an empty KFM.
- **Picture name collision (scenario fault):** sites A / B / C write `d1_A_...`, which on Windows is the same file as
  `d1_a_...`, so **`d1_a|b|c_*.png` and `d7_reload_a|b|c_*.png` hold sites A / B / C**. The pictures of a / b / c are
  lost from this run (`shots.tsv` lists both). The `.res` files keep their numbered names.
- What the pictures show (descriptions; the verdicts are yours):
  - **l** (`d1_l_close`): an unbroken band of 6 x 4 panel rows across the whole front half of the tile.
  - **m**: the same band in front of the mine.
  - **n**: one long row of upright, tilted panels across the front, with a small white box at the SE end.
  - **o**: a two-tier band of dark panels with a box at each end.
  - **p**: the town behind the full band.
  - **wind turbine** (`d1_i_close`): a white three-blade turbine at the farm's NE corner.
  - **offshore turbine** (`d1_e_close`): a turbine on a yellow base at the NE of the fishing-boats tile.
  - **groundwater well** (`d1_j_close`): a water tower with a trough at the west (CW), and the apiary tents at the east.
  - **x fossil dig site**: a small tripod-and-dish model at the N corner behind the mine.
  - **w archaeological site**: **no separate dig model is visible**. The farmhouse stands at the tile's N corner,
    where the CN piece would be, so it is hidden there or not drawn.
  - **Windmill, industrial era** (`d3_f_industrial`, `d3_y_industrial`): the stone windmill at the NE corner,
    beside the farm and alone.
  - **Windmill, atomic era** (`d3_f_atomic`, `d3_y_atomic`): the stone windmill at the TILE CENTRE (f: in front of
    the farmhouse and silo), the same as in F8. **It does not keep its corner.**
  - **z** (pasture + Shelterbelt): three teal domes at SW / S / SE, all three drawn.
  - **A** (`d1_a_close`, farm on hills + Terraces): three small barrel pieces at SW / S / SE, all three drawn.
  - **B** (`d1_b_close` and `d7_reload_b_close`, farm + Hedgerows): **no clear pieces**, only a few dark specks
    near the front edge.
  - **C** (`d1_c_close`, Floating Solar): three panel-pair pieces on the lake front, all three drawn.

**C3 `rc3_city3`** (corrected `ai\strata_ai_tests.py`): **ok 5, fail 0** (E1 2, E1-Q2 0, E4 0, E10 OK with notes, VALID OK
with 56 lines classed as old-engine caches).

**Exit codes:** both games ended with code 1, at 11:48:13 and 11:57:22. Each was the bench closing the game AFTER its
`DONE` line (taskkill in `bench.py finish`), so neither is an unexplained exit.

**Restore:** stage removed (83 files), `rebuilt7g` in use, DLL time reset, fingerprint diff **0 / 0 / 0** (7,183),
`integrate.py check` exit 0, bench clean, Saves 16 files.
**Part 2 is prepared, not started:** `RUN9b2.sh` + generator `RUN\mk_soak2.py` -> `RUN\strata_ai_tests_soak2.py`. The
soak is the fixed-seed Industrial game, 300 turns, with the debugger watcher, a save every 50 turns, era log and the
validator at the end. Then the option-OFF control (`scn_optionoff=1`) for the same 300 turns, only if the soak ended
normally.

## F9b-2 (decision 42 gate (2) + (3); `RUN9b2.sh`, 12:01-14:14; follow-up `RUN9b3.sh` 14:15-14:35)

Both games: fixed staging (plot-art 1,060,044 bytes, sha1 476f9f077f42), eight batches + rebuilt8-rc3, Standard,
Industrial, seeds 777 / 31337, 300 turns (T 740-1039), scenario `RUN\strata_ai_tests_soak2.py` (generated by
`RUN\mk_soak2.py` from the current `ai\strata_ai_tests.py`), and the **debugger watcher** (every first-chance exception
logged, dump on access violations). Turn table: `RUN	urntimes.py`.

**(2) Soak `rc3_soak2`, option ON: ran all 300 turns and ended normally (`DONE turn limit`, 4,554 s).**
- No access violation. The only first-chance exception was one 0x406D1388 (a thread-name notice at 12:11:37). No dump.
- The process ended at 13:17:58 with code 1: that was `bench.py finish` closing it after DONE.
- Complementaries on AI land, every 50 turns: 0 / 94 / 171 / 294 / 422 / 588 / 751. Proxies alive at the end: 234
  (builders 224, 10 destroyed), 0 proxy pointers throughout.
- Saves every 50 turns, `soak_t790` ... `soak_t1040` in `bench\out
c3_soak2`.
- Eras: every player reached Industrial between T 783 and 891 (active player 0 at T 877). Nobody went beyond.
- Memory: virtual 1,867 MB at the start, 3,004 MB at the end; largest free block 1,058 MB.
- **End validator: 6,144 plots, 506 with complementary improvements, 71 mismatch entries** (raw lines in the log:
  my generated copy printed them without the classifier). Follow-up `rc3_valsave` (`RUNalsave.py`): `soak_t1040`
  loaded, validator run once: **55 entries on 51 plots**.
  - None of the 51 plots is worked.
  - 48 hold NO complementary: 36 bare, the rest shaft mine / farm / quarry / orchard / mountain mine / fort. Most
    have the same pattern: food cached 2, recount 5 and commerce cached 1, recount 4, i.e. +3 / +3 missing from the
    cache, on unowned / AI tiles.
  - **3 hold one:** (29,20) owner 1 `-+[HZ_QANAT,-]` (food 1/2, commerce 2/5); (64,40) owner 7 `-+[HZ_QANAT,-]`
    (0/1, 2/3, 1/5); (71,43) owner 7 `-+[HZ_TERRACES,HZ_QANAT]` (production cached 2, recount 1). These three are for
    the engine agent.

**(3) Control `rc3_off300`, option OFF by script at the start (`isOption now False`, 0 complementaries all game):
ended normally (`DONE`, 3,281 s).** Exit code 1 at 14:13:30 was again bench's finish after DONE. Only the same one
thread-name exception, no dump. Virtual memory 1,716 -> 2,942 MB.

| | soak ON | control OFF |
|---|---|---|
| mean turn T 740-789 | 5.15 s | 3.03 s |
| mean turn T 890-939 | 13.64 s | 11.14 s |
| mean turn last 50 (T 990-1039) | 22.86 s | 18.25 s |
| T 790 cities / units / pop | 24 / 437 / 163 | 22 / 517 / 148 |
| T 890 | 30 / 1,046 / 424 | 31 / 995 / 401 |
| T 940 | 35 / 1,359 / 607 | 36 / 1,362 / 524 |
| T 1039 (end) | 71 / 2,169 / 1,281 | 45 / 1,945 / 873 |
| total turn time | 3,873 s | 2,860 s |

- **Equal size at T 940** (35 vs 36 cities, 1,359 vs 1,362 units): ON is 13.64 s vs 11.14 s over T 890-939, **+22%**.
- At the end the ON game is much bigger (71 vs 45 cities, 1,281 vs 873 pop, after a jump from 37 to 71 cities in
  T 966-1039), so its last 50 turns (+25%) are not a like-for-like comparison.
- T 740-789 is +70%, on 2-4 s turns where single slow turns weigh heavily.
- Both games ran under the debugger, so absolute times are higher than in un-debugged runs (F8's soak: 2.84 s for T 740-789).

**Answer (F9a exits):** neither was the bench's timeout or finish.
- Both F9a games were started through `ab.py` with **`turns=45 maxwait=5000`** and no `timeout=` (that parameter
  exists only for `bench.py run`; `bench.launch`, which `ab.py` calls, has no timer).
- The hook's own turn limit (45 turns) was not reached: try 1 played 1 turn, `rc3_f9a3` 30.
- `ab.py` reported `GAME EXITED after 854 s` / `975 s`. That status means it SAW the process gone for 60 s; it does
  not kill. Its `finish` ran only after that (the output folders date from 10:33:48 and 11:09:15).
- The exits (10:32:44 and 11:08:07-10) therefore came from outside the bench.

**Restore:** stage removed after each script, `rebuilt7g` in use, DLL time reset, fingerprint diff **0 / 0 / 0** (7,183)
after each, `integrate.py check` exit 0, bench clean, Saves 16 files (only the bench's own AutoSave_Initial restored and
the WBQuickSave scratch noted). Kept: the soak's six saves, `RUN9\soak2_last50.txt`, `RUN9\off300_last50.txt`,
the memory logs `RUN9\mem_rc3_soak2.txt` / `mem_rc3_off300.txt`.

## F10 (cancelled by the user's word, 14:39)

Only the first of the four games (`rc3_ab_on1`, option ON) had started (14:35:37). It was still loading when I stopped
it at 14:39, so **nothing was measured** (no T line). The mid-phase step could not have run either: the control game
`rc3_off300` kept no saves. Ended by hand:
- `f10.sh` and its two subshells (sh 59932 / 30640 / 44368), the `bench.py run` driver (python 32068) and the watcher
  (python 46068), killed as process trees;
- the bench's game (pid 56352, a child of the driver; its own launch at 14:35).

Then `bench.py finish` (settings restored, Saves 16, 0 new), `test_stage.py remove` exit 0, `rebuilt7g` back, DLL time
reset, fingerprint **0 / 0 / 0** (7,183), `integrate.py check` exit 0. No bench / watcher / driver process left.
The analysis helper `RUN10_table.py` exists, unused.

## Bench fix: the bench only ever ends a game it launched itself (2026-11-17, after F10)

**The hazard:** `bench.py finish()` force-closed every `Civ4BeyondSword.exe` that `running()` listed. That included a
game the user was playing.

**Changed** (copies of the old versions: `benchench.before-ownpid.py`, `bench\wincap.before-ownpid.py`,
`RUN\memwatch.before-ownpid.py`):
- **`benchench.py`:**
  - `launch()` records `launch_ft`, the system time (FILETIME) just before it starts the game.
  - `own_game()`: while a run is open (state dirty), a Civ4 process CREATED after `launch_ft` is the bench's game and
    is recorded as `game_pid` + `game_ctime`. Its creation time is read with OpenProcess +
    PROCESS_QUERY_LIMITED_INFORMATION and GetProcessTimes. A recorded pid counts only while its creation time
    matches and the process is still active.
  - `running()` now returns ONLY that pid. `all_games()` is the old list. `foreign()` lists the rest.
  - `finish()` closes only `running()`. Every foreign game is reported as
    `a game not started by the bench is running - left alone (pid [...])` and never closed.
  - With no open run and no recorded game, `finish` touches no process.
  - `protect()` (start of a run) and `stop_steam_if_started()` still look at ALL games: no run starts, and Steam is
    not closed, while any game runs.
  - `status` / `finish` print the foreign games.
- **Callers covered without edits:** the run loop and its timeout, `ab.py` (it calls `bench.running()`), and the wait
  tools `r7tools` / `r8tools` / `r9tools` `waitrun.py` / `waitbatch.py`. Those stop only their own python driver
  processes and then call `bench.py finish`. My scripts' traps (`cleanup`, `ensure`) also call `bench.py finish`.
- **`bench\wincap.py`:** `game_window()` (pictures, the front switch) takes the bench's own game only (`bench_pids()`).
- **`RUN\memwatch.py`:** the watcher attaches only to the bench's own game (it used to take any Civ4 over 200 MB,
  which with `--debug` would have attached a debugger to the user's game).
- **Not changed:** the read-only listings (`wincap.py list`, `handles.py`, `procmon.py`, `sampler.ps1`) and
  `dllswap.py`, which refuses while ANY game runs.

**Proofs, without the user's game:**
- **(A) `fixproof_a`:** a bench Duel run. The state recorded `game_pid 58896` (Steam already running, so the stub is
  the game). At T 0 I ran `bench.py finish` by hand: the game was closed, settings restored, `running [] foreign []`.
  The driver then reported `GAME EXITED`.
- **(B) `fixproof_b`** (`RUNixproof_b.py`, result `RUN10ixproof_b_result.txt`): during the bench's own run,
  the state was swapped for a few seconds for one naming the game's pid 8996 with a creation time 1 s off and no open
  run, i.e. what a foreign game looks like.
  - `bench.py finish` printed `a game not started by the bench is running - left alone (pid [8996])`, and the game
    was still running 3 s later.
  - With the real state back, `finish` closed it.
- Without a bench game, `memwatch.game_pid()` returns None and `wincap.game_window()` returns None.
- After the proofs: no game, bench clean, fingerprint 0 / 0 / 0, `integrate.py check` exit 0, Saves 16.

**What it cannot tell:** a game the user starts AFTER a bench launch, while that run is still open and before the
bench has seen its own game, would be claimed. The run loops claim the bench's game within seconds of its start, and
no run starts while any game runs, so the window is a few seconds right after a launch.

**Question 3 (ending about 15 minutes in), reading only:** nothing found.
- `ab.py` ends only when it SEES no game for 60 s, or at `maxwait` (5,000 s in F9a). It kills nothing, and its
  sampler is off unless `sample=` is given.
- The hook's loadfile logic re-requests a load at most 3 times, and only until the load event arrives. Both F9a games
  logged one `LOADFILE request 1` and then loaded. Its other timers only measure (gaps, unit fingerprint).
- The f9a scenario's callbacks set autoplay and log. `f9a.sh` has no timeout of its own; its trap ran only after
  `ab.py` returned.
- Left for real play reports, as decided.

## S5 (checks on the INSTALLED round 10; `RUN\s5.sh`, 15:18-16:03; no stage, no DLL swap, `rebuilt8` sha1 b1a184b308ac)

Baseline fingerprint of the installed state first (`toolsp_installed_s5.json`, 7,274 files). Four bench games, each
closed by the bench's own `finish` after its `DONE` line (exit code 1 at 15:29:46 / 15:38:41 / 15:50:27 / 16:02:11).
The watcher ran without the debugger. No crash, no new minidump.

**1. Load (all four games):** `xml.log` 0 fail lines, `PythonErr.log` 0 bytes, `HorizonsStrata.log` `324 improvement
types, 45 complementary in 34 families, 16 land-use marks`, `resmgr.log` names no round-10 path.
K1 again ran outside the game on the installed files (`RUN\k1_offline.py`): ok 5, fail 0. My scenario copy still
looks for `artdefine_overrides.tsv` beside itself, so the in-game K1 was skipped.

**2. New-game default:** a fresh bench game started WITHOUT passing the option reports
`MAP_MULTIPLE_IMPROVEMENTS True` (picture game) and `EAI START mode usage, option True` (the 60-turn game).
- The bench's quickstart starts from the ini's `[GAME]` section. The user's `CivilizationIV.ini` has a
  `GameOptions = ...` bit string of 63 characters (all 0), shorter than option index 95, so index 95 falls back to
  the XML default (bDefault 1).
- **The Custom Game screen is the exe's own menu**, not this path, and may remember the player's previous ticks. A
  scenario cannot open it (E1 note), so it is NOT checked here. The user should see the box "Map - Several
  Improvements per Tile" ticked when setting up the new game.

**3. Rules / AI:** C1 `s5_c1` (`RUN\strata_core2_tests_rc3b.py`): **ok 19, fail 0** (R8 mutation loop 600 mutations, final
validator 0 mismatch). C3 `s5_c3` (`ai\strata_ai_tests.py`): **ok 5, fail 0**.

**4. Pictures** `s5_pics` (copy `RUN\strata_gfx_tests_s5.py`, short queue): 16 pictures in `bench\out\s5_pics\shots`, all
OK, lower-case names only.
- `s5_l|m|i|w|x|z_default|close`, `s5_overview`: the same drawing as F9b-1. Solar band unbroken, turbine at the NE
  corner, fossil dig model at N, no separate archaeological model visible at w, Shelterbelt's three pieces.
- The overview shows the stacked sites with no missing models.

**5. Fixed-seed Industrial game, option ON, 60 turns** (`s5_ind60`, seeds 777 / 31337): **DONE, no exit**.
- Complementaries on AI land: 51 at T 770, **110 at T 800**. 36 proxies alive, 0 pointers.
- Mean turn time **3.21 s** over T 740-799 (2.69 s mean / 2.63 s median for 740-769; 3.76 / 3.54 for 770-799).
- T 799: 25 cities, 498 units, pop 184, fp 1209cce9.

**6. Mouse:** the guarded mouse server refused all four requests (`SKIP the game window is not the foreground window`,
15:29:27-41). The window had been brought to the front at the start, but something else held the foreground by then.
Nothing was sent to any window.
- `s5_hover_b` / `s5_click_b` therefore show the stacked tile (b) correctly drawn (mine + turbine NE + stone
  watchtower NW), but with the help pane of whatever plot the pointer happened to rest on (a forest tile), not
  decision 25's line.
- Left as briefed.

**Restore:** game closed by the bench's own finish each time (`running [] foreign []`). Fingerprint of the installed
state **unchanged** (added 0, removed 0, changed 0 of 7,274). `integrate.py check` exit 0. `rebuilt8` in use. Bench
clean. Saves 16 files.

## S6 launch time (2026-11-17 18:46-19:30; the user's order: fix the launch time before testing map sizes)

**State when stopped:** `bench\out` (14,105 files) and `backups` (24,531) had been moved to `C:\Users\jeffr\HorizonsStore`.
Three Sol games had run:
- `s6_std` (Standard, 152 x 152): started and played 3 turns. CIV Init -> Mod Loaded took 107.6 s on the bench's way.
- `s6_gig` (Gigantic): ended during map creation at 19:01:35 with exit code 1 and no dump.
- `s6_gig2` (Gigantic, debugger watcher): ended at 19:09:22 with exit code 0xC0000005, no exception event caught, no
  dump.

I then stopped its driver scripts (sh 32960 / 33128, python 59676; the game had already ended) and ran `bench.py
finish`. Problem 2 is dropped as ordered.

**Measurement:** `RUN\launchtime.py`, one launch to the `Mod Loaded` line of init.log (init.log's own clock), then the bench
closes its own game.
- Launched the USER'S way as far as the bench can: no mod argument (a new `bench.py` option `ctl:modarg=0`; copy
  `bench\bench.before-modarg.py`), the mod from the ini's `mod = Caveman2Cosmos`, through Steam.
- But with the bench's temporary ini: windowed, and logging ON, which the user's ini has OFF, so the user's own
  launches write no init.log.
- "Other ops" = the process's file-system queries / opens (GetProcessIoCounters). Read ops stay 174 and 13 MB in
  every launch: the files are listed and queried, not read.

| step | mod folder | CIV Init -> Mod Loaded | other ops |
|---|---|---|---|
| today before the move | ~77,000 files (HorizonsDev 66,743) | 481-507 s | 1.4 million (coordinator) |
| 1 archives away (`bench\out`, `backups` in the store) | 38,847 (HorizonsDev 28,185) | **140.8 s** | 713,084 |
| 2 `bench\out` = junction to the 14,105 moved files | 38,847 + 14,105 behind the junction | **156.3 s** | 804,931 |
| 3 the 14,105 files back as a real folder, `attrib +h +s` | 52,952, 14,105 of them in the hidden folder | **155.6 s** | 712,735 |
| 4 the whole `HorizonsDev` folder `attrib +h` (hidden only) | 10,662 visible (Assets 7,221 + the rest) | **17.0 s** | 128,843 |

- **Junctions ARE walked** (+91,847 ops for 14,105 files).
- **Hidden folders are skipped**: step 3's ops equal step 1's. Its time was 15 s higher anyway, so single launches
  vary by about +-15 s.
- **Hiding all of `HorizonsDev` brings the launch to 17 s**, the 11-11 level of 3-13 s plus the round-10 Assets.
- **Not linear in the file count:** about 20 file-system ops per HorizonsDev file. Time per 1,000 dev files is
  4.4 s at 28 k files (141 vs 17 s) and 7.1 s at 67 k (490 vs 17 s), so it grows faster than the count, likely with
  the folder depth or count.
- **Estimate without a dev folder:** the step-4 figure, about 17 s.
- **What happens per file:** in that phase the exe lists and queries about 20 times per file (attributes / opens,
  no reads) before "FILE Cat Init". This looks like a catalogue of every file in the mod folder. My reading.

**Left in the shortest state (step 4):**
- `HorizonsDev` carries the hidden attribute (undo: `attrib -h`).
- The old runs are in `C:\Users\jeffr\HorizonsStore\bench_out_until_2026-11-17`. `backups` is in the store too,
  temporarily; it could come back into the hidden folder without cost.
- `bench\out` is a fresh real folder (only today's S6 / lt runs).
- Notes: `HorizonsDev\backups_MOVED.txt`, `bench\OUT_MOVED.txt`.
- Tools reach hidden folders as before (Python and Git Bash do not skip hidden ones). Explorer shows the folder only
  with "show hidden items".

**Checks:** installed-state fingerprint unchanged (0 / 0 / 0 of 7,274). **`integrate.py check` exit 0 with `backups`
away.** No game running, bench clean, Saves 16 files, `rebuilt8` in use.

## S7 Sol sizes (2026-11-17 19:22-19:41; the user's ini: Map C2C_Sol, Snail, sea level Low, Temperate, Prehistoric, the user's GameOptions string)

Every game was a new game launched the user's way (`ctl:modarg=0`), through `RUN\s7run.sh` + `RUN\s6_info.py`. The
watcher ran without the debugger, and the bench closed only its own game. The scenario logged the 18 options
actually ON in each game: 3, 8, 9, 10, 11, 23, 24, 26, 35, 47, 54, 55, 57, 60, 78, 79, 82, 95, the user's set.
Launch (`CIV Init` -> `Mod Loaded`) took **16.5 s / 16.3 s**, with `HorizonsDev` hidden.

| size | plots | result | where it died / turn time | memory |
|---|---|---|---|---|
| Standard (`s6_std`, 18:51) | 152 x 152 = 23,104 | starts, 3 turns played | T 0 4.9 s, then 1.2-1.3 s | - |
| **Giant** (`s7_giant`, `s7_giant20`) | 200 x 200 = 40,000 | **starts, 3 and then 20 turns played, no exit** | T 0 10.9 s; T 1-19 mean **3.65 s** (2.8-5.4 s) | after the start: working set 1,330 MB, **virtual 2,969 MB, largest free block 1,082 MB**; at T 19: 1,418 MB / **3,061 MB / 987 MB** |
| Gigantic (`s6_gig`, `s6_gig2`, the user's 18:44) | 216 x 216 = 46,656 | dies before the first turn, every time | after the map script finished, at the engine's game start | just before: virtual 2,523 MB, largest free 1,462 MB |

Huge and Large were not run: Giant works, so the climb down stopped there, as briefed.

- **Gigantic, where it dies:** the map script ran to its end. PythonDbg has the full C2C map statistics "Before /
  After adjustment", bonuses and goody huts placed, and the NPC players got their starting techs. init.log stops
  after `Engine: Camera Initialized`, where a Standard game logs `SyncRandSeed ...` 5 s later.
- Ends seen: exit code 1, no dump (`s6_gig`); 0xC0000005 under the debugger, no dump (`s6_gig2`); the user's dump: a
  WRITE fault at `Civ4BeyondSword.exe+0x7a370` with the fill loop past its buffer.
- **Not an address-space exhaustion:** it died at 2.5 GB virtual with 1.46 GB in one free block, while Giant runs at
  3.0 GB with 1.0 GB left. My reading is a fixed-size buffer in the exe that 216 x 216 overruns (an exe limit
  between 200 and 216 per side, or between 40,000 and 46,656 plots), not something the mod can enlarge.
- No option experiment: nothing in the logs points at More Rivers / More Resources; the map script finished.
- **For the user:** Giant is the largest size that starts. Expect about 3-4 s per turn at the start on Snail and
  11 s for the first turn.
- **Watch item:** Giant starts at 3.0 GB virtual with about 1 GB of free address space left. The F9b soak on a
  Standard map grew by about 1.1 GB over 300 turns. A long Giant game may run into the 32-bit address-space limit
  late on.

**Checks:** installed-state fingerprint unchanged (0 / 0 / 0 of 7,274), `integrate.py check` exit 0, no game running,
bench clean, Saves 16 files.

## S8 Sol ladder (2026-11-17 19:58-20:30; the rescaled C2C_Sol installed; `RUN\s8run.sh` + `RUN\s8_sol.py`)

Every game was new, launched the user's way (`ctl:modarg=0`) with the user's ini: Snail, sea level Low, Temperate,
Prehistoric, and the 18 options logged ON in every game (3 8 9 10 11 23 24 26 35 47 54 55 57 60 78 79 82 95). The
watcher ran without the debugger, and the bench closed only its own game. There was no crash and no new dump; every
exit code 1 was the bench's own finish after `DONE`. Launch (`CIV Init` -> `Mod Loaded`) took 14-16 s.

| game | map (game's own size) | civs placed, starts | turns | turn time | memory after the start -> end (working set / virtual / largest free) |
|---|---|---|---|---|---|
| Gigantic, Standard Earth (`s8_gig2`) | **176 x 176 = 30,976** | **16**, all on Earth land (13 grassland, 2 lush, 1 marsh) | 30, DONE | T 0 12.7 s, T 1-29 mean **3.37 s** | 1,341 / **2,992** / 1,062 MB -> 1,374 / **3,024** / 1,030 MB (T 27) |
| Standard (`s8_std`) | **124 x 124 = 15,376** | 8 | 5, DONE | T 0 4.6 s, then 0.9-1.2 s | - |
| Gigantic, Large Earth (`s8_gig_large`) | **176 x 176**, Earth option 1 | 16, all on Earth land (11 grassland, 2 plains, lush, marsh, scrub) | 5, DONE | T 0 8.3 s, then 1.9-2.3 s | 1,271 / **2,909** / 1,137 MB -> 1,314 / 2,958 / 1,102 MB (T 4) |

- **Bodies on the Gigantic map** (plots per terrain, from the game):
  - Sun 177, Mercury 37, Venus 69 (in three terrains), Moon 97 (five lunar terrains), Mars 109 (seven Martian
    terrains), asteroid surface 29.
  - Jupiter 137 with Io / Europa / Ganymede / Callisto 9 / 9 / 21 / 21; Saturn 101 with Titan 42 and Enceladus 9.
  - Uranus 69 with Umbriel 21; Neptune 69 with Triton 21; Kuiper-belt objects 38, methane ocean 3.
  - Space: inner system 9,771, cislunar 5,619, outer 4,346, trans-Neptunian 912, orbit ring 612. 64 terrain kinds.
- **Large Earth vs Standard Earth:** Earth land and sea grow (grassland 2,581 vs 2,248, ocean 2,122 vs 1,825) for
  the same 176 x 176 map, and memory is a little lower.
- **How the option was set:** a quickstart takes the map script's default, so for this one game `PrivateMaps\C2C_Sol.py`
  returned 1 from `getCustomMapOptionDefault`. The file was copied aside and put back byte for byte
  (sha256 9a234b18d62a72e6 before and after; `RUN\s8large.sh`).
- **Pictures** (`bench\out\s8_gig2\shots`: `s8_earth`, `s8_moon`, `s8_jupiter`): the map was revealed for them. That
  raised the discovery popup of the natural wonder **Arrokoth**, which covers the centre of all three. Around it:
  Earth's continents fill the view; the grey Moon disc; Jupiter's banded edge with Io's ice and the belt asteroids.
  Not redone ("if cheap").
- **Scenario fault, fixed in the copy:** this DLL's `CyPlot` has no `isNone()`. The first Gigantic try (`s8_gig`)
  stopped at turn 0 for that reason and was closed by the bench. Its map and terrain lines are the same as `s8_gig2`.

**Checks:** installed-state fingerprint against the baseline taken at the start of S8: **0 / 0 / 0** of 7,274 (the map
script is back). `integrate.py check` exit 0. No game running, bench clean, Saves 16 files.

## S9 Sol sea level (2026-11-17 20:36-20:42; sea levels shifted one tier lower, installed 20:34; `RUN\s9run.sh` + `RUN\s9_sol.py`)

One new game was launched the user's way: C2C_Sol, GIGANTIC 176 x 176, Standard Earth (option 0), SEALEVEL_LOW, Snail,
Temperate, the user's 18 options. It reached `DONE` after 20 turns of autoplay; there was no crash and no new dump. The
exit code 1 at 20:41:41 was the bench's own finish.

- **Earth** (every plot whose terrain is not a space or body terrain):
  - **land 4,046** (flat 3,221, hills 607, peaks 218), against the emulator's 4,041;
  - water inside the rim 4,582, of it 30 lake plots;
  - **0 land plots touch a space plot**, so Earth is closed by ocean all round.
- **Starts:** 16 civs placed, all on Earth land (none on water or space): 11 grassland, 2 plains, 1 lush, **2 on ICE**:
  Hatti (83,47) and Gran Colombia (95,46), the two closest starts. The **smallest start distance is 12 plots**, between
  those two. The two ice starts at the polar edge are for the map script's start rules.
- **Natural wonders:** all 46 on the map at the start and still at turn 19 (28 Earth, 18 space).
  - Maelstrom at (50,52), Twelve Apostles at (125,51) and Great Blue Hole at (136,88), all on Earth.
  - Counted from the features on the map. `HzAtlas.selfCheck()` was not run (it compares placement rules, not counts).
- **20 turns:** T 0 9.3 s, T 1-19 mean **2.88 s**.
  - Memory after the start: working set 1,332 MB, **virtual 3,005 MB, largest free block 1,061 MB**.
  - At T 17: 1,378 / 3,038 / 1,024 MB.
- **Picture** `bench\out\s9_gig\shots\s9_earth.png`: Earth zoomed out. Only Earth plots WITHOUT a natural wonder were
  revealed, plot by plot, so no discovery popup came up; the wonder plots show as black dots. A large northern landmass,
  a southern continent with ice at its southern edge, inland seas, ocean all round.
- **Checks:** installed-state fingerprint against the new S9 baseline 0 / 0 / 0 (7,274), `integrate.py check` exit 0, no
  game running, Saves 16 files.

## S10 Sol starts (2026-11-17 21:18-21:31; start rule changed, installed 21:16; `RUN\s10run.sh` + `RUN\s10_sol.py`)

New games launched the user's way: C2C_Sol, Standard Earth, SEALEVEL_LOW, Snail, Temperate, the user's 18 options. The
start plot of every civ is its capital site (checked at game start, before founding). All three reached `DONE`, with
no crash and no new dump. Each exit code 1 was the bench's own finish.

| game | seeds | civs | capital terrain | on ice / permafrost | tundra / taiga / desert | smallest distance | land in the inner ring (8 neighbours) |
|---|---|---|---|---|---|---|---|
| Gigantic `s10_gig_a`, 5 turns | S9's (bench default 20261111 / 424242) | 16 | grassland 12, plains 3, dunes 1 | **0** | 1 on DUNES (desert family): Poland (81,88), 8 land around | **10**: Gran Colombia (82,63) - Majapahit (92,62) | 8: 10 civs, 7: 4, 6: 1, 5: 1 |
| Gigantic `s10_gig_b`, 5 turns | 777 / 31337 | 16 | grassland 11, muddy 2, plains, lush, scrub | **0** | none | **12**: Majapahit (104,70) - Greece (110,61) | 8: 8, 7: 6, 6: 2 |
| Standard `s10_std`, 3 turns | S9's | 8 | grassland 4, plains 2, lush, marsh | **0** | none | **12**: Scandinavia (51,71) - Korea (62,68) | 8: 5, 7: 2, 5: 1 |

- With S9's seeds the map is the same, but the civs now sit elsewhere. Hatti and Gran Colombia's ice starts are gone,
  and no capital has an ice / permafrost plot among its neighbours (0 everywhere).
- The fewest land neighbours is 5 (one civ each in `gig_a` and `std`), so no one is boxed in.
- On Standard the smallest distance is 12 here, not the emulator's 8. That emulator figure is for another seed, or for
  the emulator's own players.

**Checks:** installed-state fingerprint against the S10 baseline 0 / 0 / 0 (7,274), `integrate.py check` exit 0, no game
running, Saves 16 files.
