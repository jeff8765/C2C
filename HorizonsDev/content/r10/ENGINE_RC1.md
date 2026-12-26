# Round 10 "Strata" - `rebuilt8-rc1` / `rc2` / `rc3`: one DLL for every remaining game test (agent r10-eng-core1, 2026-11-16)

Nothing installed, no game, no bench. Details stay in the four build papers (`ENGINE_CORE1_BUILD.md`,
`ENGINE_CORE2_BUILD.md`, `ENGINE_AI_BUILD.md`, `ENGINE_GFX_BUILD.md`); this page is the recipe and the run order.

## 1. Recipe and binary

`R10\engine\dll\rebuilt8-rc1\RECIPE.txt` (the same, with sha1s): `HZ\engine\c2c\Sources` (git a08cb8cc, tag
v44.BETA.8419, + rounds 1-7 as found) + `engine\apply_patches7g.py` + `apply_patches8core1.py` + `apply_patches8core2.py`
+ `apply_patches8ai.py` + `apply_patches8gfx.py`, in this order, each with `--src=<copy>\Sources`.

- Tree proof: a from-scratch application of the five scripts to a fresh copy of the canonical Sources equals the build
  copy file for file (`diff -rq`: only the copy's dot files `.editorconfig`, `.gitignore`, `.vscode`, which the scratch
  copy did not take; no source differs). No script refused an anchor.
- Build: `dll\rebuilt8-rc1\build8.sh 8rc1`, incremental in `scratchpad\c2cbuild8core`, 20:50:55 - 21:36:45, `exit=0` (63 objects 10 m 42 s CPU, link 42 m 40 s). DLL `R10\engine\dll\rebuilt8-rc1\CvGameCoreDLL.dll` 10,387,456 bytes, sha1 b6d48e32b9b9434852cf685b1df647917aada549; PDB 82,988,032 bytes, sha1 ec99febf98cc; log, `sha1.txt`, `RECIPE.txt` beside it.
- `pecompare.py` against rebuilt7g: 1302 = 1302 exports, ordinals equal, the same 10 import DLLs with the same function counts, .text 7,765,050 -> 7,813,994 virtual: "compatible at the interface level". Warnings: only `CvPlayer.cpp(7228) C4244` (canonical 7226) and `LNK4089`, the set of every full build.

## 1b. `rebuilt8-rc2` = rc1 + decision 24 item 2 (SUPERSEDED by rc3, never tested; its change is in rc3 unchanged)

Same five scripts in the same order (`R10\engine\dll\rebuilt8-rc2\RECIPE.txt`); only `apply_patches8core2.py` changed
(rc1's exact scripts are archived in `dll\rebuilt8-rc1\scripts\`). The from-scratch tree of the five scripts equals the
build copy (`diff -rq`: no source differs); against the rc1 tree exactly three files differ (CvPlot.cpp, CvGameTextMgr.cpp,
CvDLLWidgetData.cpp).

- **The rule** (`CvPlot::isLayerRequiredFeatureRemoved`, core2 PLOT_FUNCS): a build of a type placed as COMPLEMENTARY may
  not remove the feature the PRIMARY requires (`isRequiresFeature`). Example: `BUILD_WINDMILL` removes forest
  (`Assets\XML\Units\CIV4BuildInfos.xml` 4974-5006), the Lumberjack requires a feature (`Assets\XML\Terrain\
  CIV4ImprovementInfos.xml` 7259); without the rule `setFeatureType` would then delete the Lumberjack (canonical
  CvPlot.cpp 7066-7072). The old part (a staying complementary that needs the feature) is unchanged. Call sites:
  `CvPlot::canBuild` (core2 P22, gate now `(hasComplementaryImprovement() || isComplementaryPlacement(build
  improvement)) && isLayerRequiredFeatureRemoved(eBuild)`) and the build help (T12, the same gate). A primary build
  that replaces the primary is not affected.
- **Invariant:** the new test runs only for a type that `isComplementaryPlacement` (tagged `bSecondaryLayer` AND the
  option on). With the option off or untagged XML `bComplementaryBuild` is false and the function returns what rc1's
  returned (false without complementary layers): the parity runs are untouched.
- **AI:** every AI path reaches the guard through `CvPlot::canBuild` (`GetFastestBuildForImprovementType` ->
  `CvPlayer::canBuild` -> `CvPlot::canBuild`; `AI_irrigateTerritory`, `AI_improveBonus`, `ImproveBonus` call `canBuild`
  for every candidate; `groupBuild` executes only builds that passed `canBuild`), and `isBuildAdditive` calls the same
  function: the AI never plans such a build. No change in `apply_patches8ai.py`.
- **Hover (decision 22 D2):** the upgrade list of the primary uses `canUpgradeImprovementInLayer(0, ...)` (core2 T15) and a
  line names an upgrade that waits because it would remove a complementary (core2 T2). Text only.
- **Test case:** `core2\strata_core2_tests.py` R12 - Windmill on a Lumberjack forest hill refused (R12a), on the bare hill
  allowed (R12b; R12z, the control: allowed on the forest hill without the Lumberjack), Airborne Wind Station allowed on the forest (R12c; a SKIP line while the type does not exist, it comes
  with batch GS). Python 2.4.1 compile check OK.
- **Text keys for `r10-wr-text`** (decision 24: GL merges into GE):
  - `TXT_KEY_STRATA_UPGRADE_WAITS` (NEW, in `R10\engine\core1\xml\Horizons_GE_CIV4GameText.xml`): English
    `[COLOR_WARNING_TEXT]The upgrade to the %s1_ImpName waits: it cannot share the tile with the %s2_ImpName[COLOR_REVERT]`
    (%s1 the upgrade, %s2 the complementary improvement in the way).
  - `TXT_KEY_STRATA_ACTION_FEATURE_NEEDED` (reworded, in `R10\engine\core2\xml\Horizons_GL_CIV4GameText.xml`): English
    `[COLOR_WARNING_TEXT]Would clear the %s2_FeatureName that the %s1_ImpName needs[COLOR_REVERT]` (%s1 the improvement
    that needs it, now possibly the primary; %s2 the feature).
- rc2 was built (2026-11-16 22:56-23:29, `exit=0`; DLL sha1 7e56bdd52b21, 10,387,456 bytes, in `dll\rebuilt8-rc2\`
  with its log and recipe; no PDB kept) and is superseded by rc3 (decision 26): not to be staged.

## 1c. `rebuilt8-rc3` = rebuilt7g + det + core1 + core2 + ai + gfx (THE DLL FOR THE TESTS) and the reference `rebuilt7h`

Why and what: `R10\ENGINE_PARITY_FIX.md` (the e1 parity failure is an address-dependent walk order of the AI's plot
sets, not core1 logic). New script `R10\engine\apply_patches8det.py` (fix D1, applied right after 7g); core2 also
carries the rc3 to-do of decision 25 (`TXT_KEY_STRATA_UPGRADE_WAITS` for a waiting complementary upgrade). The parity
reference is `rebuilt7h` = rebuilt7g + det only (`R10\engine\dll\rebuilt7h\`); `rebuilt7g` stays the reference for
loading OLD saves (A2).

- Builds (2026-11-17, both `exit=0`, started together 01:08:41, FBuild -j6 each):
  - `rebuilt7h` (`R10\engine\dll\rebuilt7h\`, full build in its own copy `scratchpad\c2cbuild7h`, end 01:41:50,
    33 m 06 s): DLL 10,326,016 bytes (= rebuilt7g's size), sha1 468032d4c5ad721172a200508381badab6af8223; PDB
    82,471,936 bytes, sha1 f97394de83b9. Warnings: `CvPlayer.cpp(7226) C4244` and `LNK4089` only.
  - `rebuilt8-rc3` (`R10\engine\dll\rebuilt8-rc3\`, incremental in `scratchpad\c2cbuild8core`, end 01:40:36,
    31 m 53 s): DLL 10,391,552 bytes, sha1 b1a184b308ac5106fc21de363a68e5aced99de04; PDB 82,979,840 bytes, sha1
    5a9a4dab072b. Warning: `LNK4089` only (CvPlayer.cpp was not recompiled).
  - `pecompare.py` against rebuilt7g, both: 1302 = 1302 exports, ordinals equal, the same 10 import DLLs with the
    same function counts: "compatible at the interface level"; .text virtual 7,765,050 -> 7,765,354 (7h) /
    7,815,610 (rc3). Reports `pecompare_vs_7g.txt` beside each DLL; recipes `RECIPE.txt`, scripts in `scripts\`.
- Function sizes (`R10\engine\parity\symsizes.ps1` + `symdiff.py`): rebuilt7h differs from rebuilt7g only in the
  plot-set code (ENGINE_PARITY_FIX section 3), which proves the base.

## 2. The drawing script's three own hooks against the core and AI code

| hook | feeds | game result? |
|---|---|---|
| G-B10 `getVisibleImprovementState`: no worked-land art under a tile that shows complementaries | the exe and `CvPlot::shouldUsePlotBuilder` / the layout state only (READ: no other caller) | no - picture only |
| G-B14 `CvPlayer::setCurrentEra`: also redraws tiles whose active-team memory holds a complementary but no primary | `setLayoutDirty(true)` only (copy CvPlayer.cpp 12634-12638) | no - picture only |
| G-B12 `getVisibleBonusState`: the bonus counts as improved when ANY remembered complementary trades it | the exe, `shouldUsePlotBuilder`, **and `CvCityAI::AI_findBestImprovementForPlot` (copy CvCityAI.cpp 10196)**, which takes `bonusIsImproved` for the CURRENT value of the tile (x5 when connected) | **YES, on tiles with layers**: the city's best build for a tile whose resource a complementary connects changes. Without layers nothing changes (the hook is behind `hasVisualLayerState()`), so the parity runs are unaffected |

On G-B12: the change goes in the direction of the AI patch (the AI's candidate values already count a kept layer that
connects the resource, ENGINE_AI_BUILD B.1.1; before G-B12 the current value of such a tile was "not connected", so a
candidate could look better than it is). But it is the active (human) team's memory, in debug mode the truth - the
pre-existing quirk that decision 11 Q6 left alone - now reaching complementary layers: in multiplayer the AI's choice on
such a tile could differ between machines (the same kind of risk the primary already has), and Q6 said "the AI's bonus
view stays as it is". Coordinator: accept for single player (recommended), or the drawing script gives the exe its own
answer and the AI keeps the primary-only one (a small change in `apply_patches8gfx.py`; I did not touch it).

## 3. The Assets Python fix (staged, NOT installed): `R10\engine\python\strata_py_patch.py`

`check | apply | revert [--root <dir>]`, in the manner of `HZ\tools\core_patch.py`: each edit replaces ONE line in
place with a one-line equivalent that works under both DLLs (`getattr` with a fallback: under rebuilt7g the old call,
under rebuilt8 the layer API), the edited line carries the marker `# Horizons r10 Strata (was: <original>)`, from which
`revert` rebuilds the original; refuses unless every original line occurs exactly the expected number of times; a
second apply changes nothing; `<file>.pre-horizons.bak` once (kept if it exists); refuses while the game runs unless
`--root` points outside the mod. Tested on copies in the scratchpad: apply, apply again (unchanged), check, revert =
byte-identical to the originals, apply. Python 2.4.1 compile check in the game's own `python24.dll` (no game,
`HZ\staging\QP\py_check\run_py24.ps1` + `R10\engine\python\py24_r10_check.py`): the three patched files and the four
round-10 scenarios (core1, core2, AI, gfx) all `OK` (`R10\engine\python\py24_result.txt`). `check` against the live
files: every edit can apply.

| file | line(s) | edit | why |
|---|---|---|---|
| `Assets\Python\CvGameUtils.py` | 173 `doPillageGold` | `getImprovementType()` -> `getattr(CyPlot, "getPillageImprovementType", CyPlot.getImprovementType)()` | the gold of the layer the pillage hits (the DLL calls it before the downgrade); without it a tile with only complementary layers reads `getImprovementInfo(-1)` |
| `Assets\Python\EntryPoints\CvRandomEventInterface.py` | 6221 `doVolcanoPlot` | `pPlot.setImprovementType(-1)` -> `getattr(pPlot, "clearImprovements", lambda: pPlot.setImprovementType(-1))()` | the tile becomes the volcano: every layer |
| same | 6669, 6671, 6681, 6683, 6699, 6701 (global-warming flooding: land to ocean, salt flats, muddy ground) | the same form | the tile is wiped (the DLL's own global warming clears every layer since core2, G11) |
| same | 5093 (earthquake), 6173 (volcano eruption) | the same form (the tool edits every occurrence of an identical line; these two share the text with the flooding lines) | the event destroys "the improvement": now every layer, the ruins branch (`setImprovementType(iRuins)`) still the primary only - acceptable, listed below for the content batch to confirm |
| `Assets\Python\Contrib\HzAtlas.py` | 828 | the same form | a natural wonder replaces the tile's improvement: every layer. Horizons round-6 file: the same change belongs in its pack source |

Reviewed and left as they are (read; semantics "the primary" is right, or not a game rule):
`CvEventManager.py` 1174, 1182 (bonus-placing / forest-growing pseudo improvements remove themselves: primary),
1390, 1490, 1520-1566, 1610, 1904, 2544 (place or test a primary); `CvOutcomeInterface.py` 480-796 (bonus placement
clears / sets the PRIMARY; the layers may stay beside a new pasture or resource - content batch may decide otherwise);
`CvRandomEventInterface.py` 353, 675, 925, 1001, 1413, 5052-5064 (place or test a primary); `WoodlandCycle.py` 52-70,
`Partisan.py` 128, `RevUtils.py` 185, `BarbarianDiplomacy.py` 47, `CvMapGeneratorUtil.py`, `MapScriptToolsOld.py`
(map generation, no layers yet), `CvInfoScreen.py` 1335, `HzTapestry.py` 858, `HzAtlas.py` 752 / 822 / 868, the bench
hook `HorizonsBench.py` 551.

For the content / screens batch (not one-line changes): WorldBuilder (`WorldBuilder.py` 293 / 376 / 1215,
`WBPlotScreen.py` 218-690, `WBInfoScreen.py` 430: place / remove / show complementary places), `pyWB\CvWBDesc.py`
1478-1479 / 1701 (WB text saves: one `AdditionalImprovementType=` line per place, core paper E.4), the hover module of
`CvMainInterface.py` (core paper E.4), and the earthquake / eruption ruins rule above.

 (for the bench agent)

Corrections taken over from `ENGINE_PROBE_RUN.md`: a save is loaded with `quickstart=1 "ctl:loadfile=<save>"` (never
`load=`; `ab.py` and `parity8.py` do this already); front / wake switches for picture runs; `CyUnit.isNone` does not
exist. Read `ENGINE_CORE1_RUN.md` (its `ctl:loadfile` path rules, the 8.3 path trap, `xmlstage.sh`) and run
`ENGINE_PARITY_FIX.md` section 6 (P0-P2) FIRST: the phases below wait for P2 = PASS.
`<R10>` = `HZ\content\r10`, `<SAVE>` = a COPY of a big late save made before rebuilt8 (it then also serves as "an older
save"), one game at a time, `python HZ\bench\bench.py status` before each run.

**0. Before:** game closed; `python HZ\tools\fingerprint.py take <R10>\engine\fp_before_rc3.json --art`; copy
`<R10>\engine\dll\rebuilt8-rc3\` to `HZ\engine\dll\rebuilt8-rc3\` and `<R10>\engine\dll\rebuilt7h\` to
`HZ\engine\dll\rebuilt7h\`; add `'rebuilt8-rc3'` and `'rebuilt7h'` to `KNOWS_AUTOMATE_PERFORM` (`HZ\engine\dllswap.py`
line 83).

**Phase A - nothing else installed (untagged XML, no option entry):**

| # | test | command | pass |
|---|---|---|---|
| A1 | option-off parity: state at load and after every player, save written by rc3 read by rebuilt7h, det1 60 turns, det2 50 turns (= P2 of ENGINE_PARITY_FIX, not repeated) | `python <R10>\engine\core1\parity8.py rebuilt8-rc3 <SAVE> ref=rebuilt7h tag=rc3a` | four PASS lines, `ALL PASS` |
| A2 | an older save loads (core1 test c) | `python HZ\bench\ab.py rc3_old_7g <SAVE> dll=rebuilt7g ctl:scenario=<R10>\engine\core1\strata_core1_layers.py ctl:scn_mode=dump "stop=^E1 DONE" maxwait=600`, then `python HZ\bench\ab.py rc3_old_8 <SAVE> dll=rebuilt8-rc3 ctl:scenario=<R10>\engine\core1\strata_core1_layers.py ctl:scn_mode=read ctl:scn_refold=HZ\bench\out\rc3_old_7g\plots_old.tsv "stop=^E1 DONE" maxwait=600` | `E1 OK roundtrip plots_old.tsv identical`, `E1 READ LAYERS rows=0`, `E1 OK READ packing`, option line "not in the XML ... reads OFF" |
| A3 | save round trip with layers (core1 test b; debug writer, no tags needed) | `python HZ\bench\ab.py rc3_rt_write <SAVE> dll=rebuilt8-rc3 ctl:scenario=<R10>\engine\core1\strata_core1_layers.py ctl:scn_mode=write ctl:scn_savefile=HZ\bench\out\rc3_rt.CivBeyondSwordSave "stop=^E1 DONE" maxwait=600`, then `python HZ\bench\ab.py rc3_rt_read HZ\bench\out\rc3_rt.CivBeyondSwordSave dll=rebuilt8-rc3 ctl:scenario=<R10>\engine\core1\strata_core1_layers.py ctl:scn_mode=read ctl:scn_ref=HZ\bench\out\rc3_rt_write\layers.tsv ctl:scn_refold=HZ\bench\out\rc3_rt_write\plots_old.tsv "stop=^E1 DONE" maxwait=600` | `E1 OK READ packing`, both `E1 OK roundtrip ... identical`, rows > 0 |
| A4 | worker speed, option off | `python HZ\bench\series.py rc3_speed <SAVE> minidle=600 rebuilt7h rebuilt8-rc3 rebuilt8-rc3 rebuilt7h` | rc3 within the noise of rebuilt7h (quiet PC only) |

**Phase B - core1's XML installed** (`<R10>\engine\core1\xml\`: `CIV4GameOptionInfos.xml` -> `<mod>\Assets\XML\GameInfo\`
(full replacement: keep the live file), `C2C_CIV4TerrainSchema.xml` -> `<mod>\Assets\XML\Schema\` (keep the live
file), `Horizons_GE_CIV4GameText.xml` -> `<mod>\Assets\XML\GameText\Modules\Horizons\`; re-run
`<R10>\engine\core1\make_core1_xml.py` first if the live files changed):

| # | test | command | pass |
|---|---|---|---|
| B1 | option ON (new games), nothing tagged | `python <R10>\engine\core1\parity8.py rebuilt8-rc3 <SAVE> ref=rebuilt7h steps=det1,det2 tag=rc3b` | det1 / det2 PASS |

**Phase C - test content too** (`<R10>\engine\core2\xml\zDepend_Horizons_GX_CIV4ImprovementInfos.xml` ->
`<mod>\Assets\Modules\Horizons\`, `Horizons_GL_CIV4GameText.xml` -> `<mod>\Assets\XML\GameText\Modules\Horizons\`; back
up `<mod>\Assets\XML\Buildings\CIV4PlotLSystem.xml` and copy `<R10>\engine\gfx\out\Assets\XML\Buildings\CIV4PlotLSystem.xml`
over it (re-run `make_layer_lsystem.py` if the live file changed); `python <R10>\engine\python\strata_py_patch.py apply`;
`python HZ\engine\dllswap.py use rebuilt8-rc3`):

| # | test | command (from `HZ\bench`) | pass |
|---|---|---|---|
| C1 | core2 rules R1-R8, R10, R11 | `python bench.py run rc3_rules timeout=1500 autorun=1 quickstart=1 WorldSize=WORLDSIZE_SMALL turns=2 ctl:scenario=<R10>\engine\core2\strata_core2_tests.py ctl:scn_mode=rules` | `E2 SUMMARY ok N fail 0` (pass lines: ENGINE_CORE2_BUILD section 7, plus rc3's `E2 OK R12z windmill-allowed-on-bare-forest-hill` (control), `E2 OK R12a windmill-refused-on-lumberjack-forest` and `E2 OK R12b windmill-allowed-on-bare-hill`; `R12c` OK once batch GS adds the Airborne Wind Station, a SKIP line before) |
| C2 | counters after 50 turns of autoplay (R9) | `python bench.py run rc3_auto timeout=3600 autorun=1 quickstart=1 WorldSize=WORLDSIZE_STANDARD turns=55 ctl:scenario=<R10>\engine\core2\strata_core2_tests.py ctl:scn_mode=autoplay ctl:scn_turns=50` | `E2 OK R9a`, `E2 OK R9b counters-after-autoplay` |
| C3 | AI with layers, safe automation OFF, then ON | `python bench.py run rc3_city timeout=3600 autorun=1 quickstart=1 WorldSize=WORLDSIZE_SMALL Era=C2C_ERA_INDUSTRIAL turns=35 ctl:scenario=<R10>\engine\ai\strata_ai_tests.py ctl:scn_mode=cityai ctl:scn_safe=0 ctl:scn_turns=30`; the same as `rc3_city_safe` with `ctl:scn_safe=1` | `EAI SUMMARY ... fail 0` (ENGINE_AI_BUILD section 7) |
| C4 | drawing (D1-D7) | `python bench.py run rc3_gfx turns=50 timeout=2400 quickstart=1 WorldSize=WORLDSIZE_STANDARD autorun=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded" "ctl:scenario=<R10>\engine\gfx\strata_gfx_tests.py"` (+ `"ctl:scn_mouse=1"` with `python <R10>\engine\probe\run\mouseserver.py HZ\bench\out\rc3_gfx 2300` when the PC is free); run 2 if the in-process reload fails: ENGINE_GFX_BUILD section 6 step 5 with run names `rc3_gfx`/`rc3_gfx_b` | `E3 SUMMARY ok N fail 0`, no `PROXY POINTER` in `Logs\HorizonsVisualProxies.log`, `PythonErr.log` empty, the pictures |
| C5 | save / WorldBuilder-Python round trip with REAL layers | A3's two commands as `rc3_rt2_write` / `rc3_rt2_read` (the scenario's types are tagged now) | as A3 |
| C6 | fixed-seed new game, option on: speed and "does the AI use it" | `python HZ\engine\dllswap.py use rebuilt7h`, `python bench.py run rc3_new_7h timeout=5400 autorun=1 quickstart=1 WorldSize=WORLDSIZE_STANDARD Era=C2C_ERA_INDUSTRIAL maprandseed=777 syncrandseed=31337 turns=100 ctl:fingerprint=1`; `python HZ\engine\dllswap.py use rebuilt8-rc3`, the same as `rc3_new_8` plus `ctl:scenario=<R10>\engine\ai\strata_ai_tests.py ctl:scn_mode=usage ctl:scn_turns=100 ctl:scn_every=10` | T lines compared (report, not equal by design); `EAI USE T ...` above 0 |
| C7 | option OFF with tagged content (core2 test C) | set `bDefault` of `GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS` to 0 in the STAGED `CIV4GameOptionInfos.xml` for this run only, then `python bench.py run rc3_off timeout=900 autorun=1 quickstart=1 WorldSize=WORLDSIZE_SMALL turns=2 ctl:scenario=<R10>\engine\core2\strata_core2_tests.py ctl:scn_mode=off`; put `bDefault` back to 1 | `E2 OK OFF tagged-type-replaces-primary` |
| C8 | hover lists the layers (eyes) | on C1's or C4's tiles with the mouse (C4's mouse half) | "X (beside)" lines under the primary |

**Undo:** `python HZ\engine\dllswap.py use rebuilt7g`; `python <R10>\engine\python\strata_py_patch.py revert`; the two
core files (option list, schema) and the LSystem back from their copies; delete the three new text / merge files;
`python HZ\tools\fingerprint.py take <R10>\engine\fp_after_rc3.json --art` and `fingerprint.py diff` against the
before file: added 0, removed 0, changed 0 (the dllswap file time as the probe run handled it).

Not covered by any script (needs a person or a war save): AI pillage of layered tiles (paper AI E8), map trades of
layer memory, eviction under memory pressure.
