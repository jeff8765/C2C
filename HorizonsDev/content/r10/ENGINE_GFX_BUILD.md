# Round 10 "Strata", step E3 - the drawing joined to the real layer state (`rebuilt8-e3`)

Agent `r10-eng-probe`, 2026-11-16. Built, binary-checked, test material prepared. **Not installed, game not started,
bench not touched.** `S\` = `HZ\engine\c2c\Sources\` (canonical, read only); "copy" = `scratchpad\c2cbuild8\Sources`
after 7g + core1 + core2 + gfx. The probe papers (`ENGINE_PROBE_BUILD.md`, `ENGINE_PROBE_RUN.md`) are the base.

## 0. Result

| item | value |
|---|---|
| patch | `R10\engine\apply_patches8gfx.py`: 45 anchored replacements in 13 files (CvPlot.h/.cpp, CvPlayer.cpp, the 7 files of the entry points, CyPlot.h/.cpp, CvPythonPlotLoader.cpp), `--check`, `--src=`; applies on top of rebuilt7g + core1 + core2 and refuses a tree without core1 or with the probe patch in it. It REPLACES `apply_patches8probe.py` (left as it was) |
| build | BUILT: `R10\engine\dll\rebuilt8-e3\build8.sh 8e3` in `scratchpad\c2cbuild8` (deps present), 2026-11-16 19:57:16 - 20:43:03, `exit=0`; 63 objects recompiled (14 m 16 s CPU, -j6; CvPlot.h changed), link 41 m 40 s; log `build8e3_FinalRelease.log` |
| DLL | `R10\engine\dll\rebuilt8-e3\CvGameCoreDLL.dll` 10,379,264 bytes (rebuilt8-e2 10,375,168, rebuilt7g 10,326,016), sha1 `0d419feeed55da9b5a2db15972f6678780060aae`; PDB 82,955,264 bytes, sha1 `5b96261ece52abeac13149e4bbc831c267d955d6` (`sha1.txt`) |
| interface | `engine\pecompare.py` against rebuilt7g: 1302 = 1302 exports, ordinals equal, same 10 import DLLs with the same function counts (msvcp71 152, boost_python 59, python24 34 ...), same machine / linker / image base / section names; .text 7,765,050 -> 7,808,298 virtual. Against rebuilt8-e2: identical exports and imports, .text +5,232. "compatible at the interface level" both times. Strings in the binary: `getDebugVisualInfo`, `HorizonsVisualProxies.log`, `PROXY POINTER at` present; `setDebugVisualLayer` absent |
| warnings | `CvPlayer.cpp(7228) C4244` (the pre-existing 7226, moved by core2) and `LNK4089` - the warning set of every full build, none from a patched line |
| plot art | `R10\engine\gfx\make_layer_lsystem.py`: version 2 -> `gfx\out_v2\Assets\XML\Buildings\CIV4PlotLSystem.xml`, `--v1` -> the E3 test file `gfx\out\...` (each with `make_layer_lsystem.report.txt`; section 4b), NOT installed |
| scenario | `R10\engine\gfx\strata_gfx_tests.py`, NOT run |

## 1. Tree state (task 3)

The copy held the probe state (rebuilt7g + probe). It was brought back with `robocopy S\ <copy>\Sources /MIR` (every
source file = the canonical file, the build folder kept), then `engine\apply_patches7g.py`, `apply_patches8core1.py`,
`apply_patches8core2.py`, `apply_patches8gfx.py` with `--src=<copy>\Sources`, in that order, none refused. Proof that
the build equals a from-scratch tree: `scratchpad\fresh_tree.ps1 -Gfx` copies `S\` into a new folder, applies the four
scripts there and hashes every file against the copy: **0 files differ** (run before the build started; the copy was
not touched afterwards). Before the gfx step the same comparison (7g + core1 + core2 only) gave 0 differences too.
Note: `apply_patches8core1.py --check` on such a tree reports 3 "NOT APPLICABLE" / 2 "applicable" - core2 rewrites
text that core1 inserted; core1's apply on the clean tree printed no refusal, so this is an artefact of re-checking,
not a missing patch.

## 2. What `apply_patches8gfx.py` does

The probe's proven mechanism with its debug state replaced by core1's state:

- **What a proxy draws** (G-B13 `getShownVisualLayer`, copy CvPlot.cpp 14825 ff.): slot i = complementary place i =
  `getRevealedImprovementInLayer(activeTeam, i + 1, true)` - the ACTIVE team's memory (core1), the truth in debug mode
  (core1's `bDebug` branch, as `getRevealedImprovementType(team, true)` does for the primary). No state of its own.
- **What redraws it**: core1's `setRevealedImprovementInLayer` calls `setLayoutDirty(true)` when the team is the
  active team (core1 PLOT_FUNCS, its own code), and every path that changes the memory goes through it: the mutator
  (`changeImprovementInLayer`: every team that sees the plot copies both places), the three `setRevealed` hooks
  (un-reveal clears, seeing copies the truth, map trade), `CvTeam::resetPlotAndCityData`. The host's
  `setLayoutDirty(true)` then creates / dirties / drops the proxies' builders (G-B6, `updateVisualProxies`) before the
  host's own builder code. Debug-mode toggling re-dirties every plot (`CvGame::toggleDebugMode` -> `CvMap::
  updateVisibility` -> `CvPlot::updateVisibility` -> `setLayoutDirty(true)`, S\CvGame.cpp 4373-4381, S\CvPlot.cpp 1185).
- **After a load** nothing needs to be called: the layers and every team's memory are in core1's save block, the plots
  are new objects, and the first `updateGraphics -> setLayoutDirty(true)` of each paged-in plot builds its proxies.
- **No layer, no proxy** (the invariant): `hasVisualLayerState()` (G-B13) is true only if core1's memory array exists
  (created lazily, only for a non-empty value) or place 0 is occupied, or a proxy exists. On a map that never had a
  complementary improvement all of them are NULL / NO_IMPROVEMENT, so no proxy is created and every new branch falls
  through to the rebuilt7g + core1 + core2 code (one pointer + one short compare in `setLayoutDirty`, two pointer
  compares in `hideGraphics(FEATURE)` and `updateFog`, a member test in the proxy branches).
- **Life cycle, mirroring, normalisation**: unchanged from the probe (ENGINE_PROBE_BUILD section 2): proxies pooled per
  host, freed in `~CvPlot` after `uninit()` (map teardown); mirrored fields refreshed at every host layout change and
  in `updateFog`; `toVisualHost` at the 23 exported entry points + both CyPlot constructors + `shouldDisplayBridge`.
- **Log**: `Logs\HorizonsVisualProxies.log` lines only while `GC.getLogging()` (the ini's logging switch) is on; the
  counter `g_iHzVisualProxyHits` always. `CyPlot.getDebugVisualInfo(iWhat)` reads the counters (0 proxy pointers
  normalised - must stay 0, 1 proxies alive, 2 builders alive, 3 created, 4 destroyed).
- **Dropped from the probe**: `setDebugVisualLayer`, the per-team "seen" copy and its `setRevealed` hooks (core1 does
  this), the point offset in `getPointX/Y/getPoint` (P8 failed), the second feature entity (check g, not needed),
  the debug members (the proxy members are now `m_pVisualHost`, `m_apVisualProxy[MAX_COMPLEMENTARY_IMPROVEMENTS]`,
  `m_iVisualSlot`: 14 bytes per plot, after core1's block and the `fn` struct - copy CvPlot.h end of class).

## 3. Hooks core1 / core2 did not have (added here, core scripts not edited)

Core2's paper (D6) left `getVisibleImprovementState`, `getVisibleBonusState`, `setCurrentEra` and the sound scripts
to this step.

| hook | where | what |
|---|---|---|
| G-B10 | `getVisibleImprovementState` (S\CvPlot.cpp 11801) | decision 13 G15: the worked-unimproved `LAND_IMPROVEMENT` / `WATER_IMPROVEMENT` art is not drawn while the tile shows a complementary; with no primary and no bonus the host has no builder at all (`shouldUsePlotBuilder`, 11853-11865), so such a tile draws through its proxies only |
| G-B12 | `getVisibleBonusState` (11843-11849) | the host's bonus counts as "improved" (and worked) when ANY remembered complementary trades it, not only the primary (e.g. a well or a mine-side layer on a resource) |
| G-B14 | `CvPlayer::setCurrentEra` (S\CvPlayer.cpp 12619-12623) | an era change of the owner also redraws tiles whose active-team memory holds a complementary but no primary (place 1 is enough: places are packed), so their era art changes too; with no layer the extra test returns NO_IMPROVEMENT from the NULL memory |
| not done | `getSoundScriptId` (12517-12535) | the host plays its primary's soundscape (or feature / terrain); a proxy, if the exe asks it, answers its complementary's. Left as it is - nothing to fix that a person could hear as wrong |

## 4. The plot-art file (task 2) - `R10\engine\gfx\make_layer_lsystem.py`

Reads the live `CIV4PlotLSystem.xml`, `LAYERS_R10.tsv` (rows with layer C: 21 Types), the improvement and art-define
files of the core and every module (XML parser, comments ignored); writes `gfx\out\Assets\XML\Buildings\
CIV4PlotLSystem.xml` (1,032,403 bytes, well-formed) and a report. Run with `python -I`; it fails loudly on a missing
anchor, Type or art.

- Logging off (`bEnableLogging:0`).
- Every PLOT_ROOT production: the complementary Types are taken out of the positive lists (the windmill and watermill
  were in the two centre-leaf productions `PLOT_ROOT -> Node_12x12 + Leaf_LandImprovement_4x4` and
  `LandImprovementProd`), and the generic production gets `!IMPROVEMENT_X` for the 19 not yet excluded. A proxy
  therefore expands only its Type's own production (the probe showed the corner productions work; without the
  exclusion the windmill would be drawn twice).
- One leaf + one production per Type at its home: NE (4,4), NW (-4,4), C = back middle square (0,4), BAND = front
  middle square (0,-4); 1 unit = about 15 world units (probe run).
- Art: the Type's LIVE goal ArtRefs where the plot-art file has them (the windmill: both era variants), else one
  ArtRef with the art define's NIF / KFM (core or module art define, last one in load order). The live watermill
  ArtRef carries `bExtraGoalOnly:1` (placed only as an extra) and is NOT taken: its art define names the same NIF.
- Scale (`<Scale>`, absolute LSystem scale; the probe drew everything at the default and the turbine looked right):
  NE Types none (turbine, windmill, sea mill as live); towers 0.7 (stone / steel watchtower; the wooden tower's model
  is half as tall, 1.5; radar 0.45 = the dish row 64 wide; radio 1.4, plus a translate for its off-centre model);
  aquatic anti-air 0.7.
- **PLACEHOLDERS (new art later)**: SOLAR_PANELS, COLONY_SOLAR_ARRAY, SPACE_SOLAR_ARRAY, SOLAR_CONCENTRATOR,
  HZ_MIRROR_SWARM (all `soltown.nif` at 0.45 in the front square: one block, not the band of ground pieces);
  WATERMILL (0.6), HZ_TIDE_MILL (its art define names WaterMill.nif, 0.6), HYDRO_DAM (0.35), ARCHEOLOGICAL_SITE and
  FOSSIL_DIG_SITE (ForestPreserve.nif, 0.4), TIDAL_HARNESS (0.5), all in the back middle square with a translate that
  puts the model's measured centre there. GROUNDWATER_WELL (0.8) is not a placeholder but its model is authored in
  the NE corner, so it gets a translate back to the middle square.
- Every scale and translate is derived from ENGINE_MAP_GFX section C's measured bounds and is UNVERIFIED until the
  pictures; the per-Type table is `OVERRIDE` at the top of the generator and the report lists the result per Type.
- Two Types with the same home on one tile (e.g. well + watermill, both C) would overlap; the rules allow it. Not
  solved here (ENGINE_MAP_GFX C rule 4: an alternate placement per Type when the pictures demand it).

### 4b. Version 2 (layer table v2, homes CN / CW / CE, three-piece BAND, batches GS / GL / GW / GO) - 2026-11-16 later

- Modes: **default = version 2** -> `gfx\out_v2\Assets\XML\Buildings\CIV4PlotLSystem.xml` (1,068,646 bytes, sha1
  3d713dea1b19..., well-formed) + `gfx\out_v2\make_layer_lsystem.report.txt`; **`--v1`** writes the E3 test file
  exactly as before (`gfx\out\...`; byte-identical to the copy kept in `gfx\ref_e3\CIV4PlotLSystem.e3.xml`, sha1
  985811b986ae...; only the report's table line and one reason text differ).
- Types: the complementary rows of `LAYERS_R10.tsv` v2 (22) + the complementary rows of `CONTENT_R10.tsv` not in it
  (the new Types of GS / GL / GW / GO, 23) = **45 drawn, 0 skipped**. Their ArtDefineTags and stand-in models are read
  from Assets and then `HZ\staging\G*\Modules\` (staged files win); a Type that no loaded or staged file defines is
  left out with a `SKIPPED` line (the plot-art file may only name Types that exist when it loads), so the generated
  file must be re-made against what is actually installed.
- Homes (one table line each, `HOME`): NE (4,4), NW (-4,4), CN (0,4) (= v1 "C", still accepted), **CW (-5,0), CE
  (5,0)**: x = 75 world units, so a model up to 30 wide spans 60-90 from the centre - outside the live Mine.nif's heaps
  (-65..55 east-west, ENGINE_MAP_GFX C), clear of the corner models (y 30..90) and the front band (y -90..-30). A town's
  houses fill the whole grid: nothing clears them (accepted, decision 12 risk 5). CW/CE use 5, not the handback's 4:
  at 4 a 30-wide model would reach the mine's heaps on the west side.
- **BAND = three leaves per Type** (`Leaf_HzLayer_<TYPE>_SW_4x4` / `_S_` / `_SE_`, one PLOT_ROOT production per piece,
  all named `HzLayerProd_<TYPE>`, at (-4,-4) (0,-4) (4,-4) - the pattern of the live `WaterWorkedProd`, r10-art-a's
  spec; first written as one production with three `To` nodes, changed on that spec), each with its own model, translate, rotation and scale from **`gfx\layer_models.tsv`**
  (empty today: header + column notes for the model makers' hand-backs; several rows per piece = era variants).
  Until a piece has a row it is the Type's stand-in (art define model) at 0.35 x its fScale, three times. The three
  space collectors (plan group B: single floating models) get one piece S. A one-model Type can be given its new
  model through the same table (piece `-`).
- Scale of a NEW Type without an OVERRIDE = its art define's fScale (the stand-in scale its batch chose, e.g. Apiary
  Camp.nif 0.5, Navigation Buoy Lighthouse.nif 0.3, Propellant Depot Starbase.nif 0.2). New OVERRIDE lines: Listening
  Node 0.45 (plan 7), Broadcast Mast 1.8 + the radio tower's off-centre translate (-3.4,5.4), Pumpjack (stand-in
  OilWell.nif authored in the NE corner) 0.7 + (2.1,-3.0), Groundwater Well now CW: (-8.3,-3.4) (v1 C keeps
  (-3.3,0.6)). All UNVERIFIED until pictures.
- PLACEHOLDERS in v2 (report column): every BAND Type (3 stand-in pieces each), the CN mills / dam / digs / tidal
  types as in v1, and every NEW Type drawn with its batch's stand-in (Airborne Wind, Apiary, Shrine, Qanat, Inn,
  Centre Pivot, Seismic Survey, Carbon Capture, Buoy, Artificial Reef, Offshore Wind Farm, Propellant Depot, Laser
  Relay); the new art of plan section 7 replaces them through `layer_models.tsv` or the art defines.
- **Filled (2026-11-16, r10-art-a handback section 3):** 15 rows in `layer_models.tsv` for Solar Panels, Photovoltaic
  Park, Tandem-Cell Solar Park, Colony Solar Array, Rectenna Field (`Art/Terrain/Horizons/<stem>/<stem>_sw|s|se.nif`,
  scale none, no rotation, no KFM). New optional column `scalars`: extra ArtRef scalars such as `bForceGround:1` /
  `bZMode_Ground:1` are written ONLY when a row asks for them (never by default; the solar rows ask for none).
  Regenerated `out_v2`: 1,072,916 bytes, sha1 b836afdec569...; `--v1` still byte-identical to the E3 file. The piece
  NIFs are in `HZ\art3d\out\r10\` today: the art build must put them under `Assets\Art\Terrain\Horizons\<stem>\`.
- **Filled (r10-art-e handback section 3):** 8 one-model rows (both dig sites, Wayside Shrine, Wayside Inn, Pumpjack,
  Seismic Survey, Carbon Capture at 4.8,0, Airborne Wind), scale 1, translate written out; the stand-in OVERRIDEs
  (dig sites' 0,3.8 and scale 0.4, the Pumpjack's 0.7 + 2.1,-3.0 and its KFM) no longer apply to them. A row's "-"
  translate falls back to the OVERRIDE translate if one exists, else the home - so the explicit values are right.
  **The two dig sites keep their live art defines (ForestPreserve.nif): their new models reach the game ONLY through
  this table** (as complementaries; as primaries with the option off they still show ForestPreserve.nif).
  Regenerated `out_v2`: 1,072,434 bytes, sha1 2e1955817abd...; `--v1` still byte-identical to the E3 file.
- Same-home pairs the plan accepts (CONTENT_PLAN section 2) still overlap: e.g. Qanat + Centre Pivot (CW), Apiary +
  Pumpjack (CE), watchtower + Broadcast Mast (NW).
- The mechanism was exercised with a test models table (two BAND pieces with translate and rotation, an Apiary with two
  era rows): the pieces, `<Rotate>`, the era ArtRefs and the report columns come out as intended (scratch run, not
  kept).
### 4c. After the RC3 load fault and the rc3_gfx2 pictures (2026-11-17, decision 36)

- **Load fault, fixed:** the RC3 file killed the exe's plot-art reader with the generic PLOT_ROOT production's
  Improvement list of 59 items / 1,627 characters (variants: V1 = that list as live loads, V2 = only the band change
  exits; `gfx\variants\README.md`). **New default = V1's form:** no `!IMPROVEMENT_X` exclusions in the generic
  production (`--generic-budget=0`; `all` = the old form, test only). **Hard check:** no Attribute value in the
  written file may be longer than the longest in the source file + 512 (371 + 512 = 883); otherwise `REFUSED`, nothing
  written (`--allow-long-attributes` = test only, needed to re-make the E3 file). **Second guard:** a source file that is
  already a generated plot-art file (it holds `Leaf_HzLayer_` / `HzLayerProd_`) is refused - the Assets file was a
  staged generated file at the time of this work, and generating on top of it doubles every production. The install
  tool passes the ORIGINAL (`tools\strata_unit.generate_lsystem`, `--live=<original> --out=...`), so it is not
  affected; by hand: `--live=<R10>\engine\probe\run\backup\CIV4PlotLSystem.xml.live` (sha1 17fde5f0...).
- **Solar band drew ONE piece** (site h: one 2 x 3 group of tables = exactly one A1 piece, `r10-art-a` handback 1, in
  front of the mine): the three productions of a band Type all had the SAME name (`HzLayerProd_SOLAR_PANELS`, r10-art-a's
  spec after the live `WaterWorkedProd`). Same-named productions are ALTERNATIVES - one is expanded (the live five
  `WaterWorkedProd` place one boat at one of five places); differently named productions all expand (every proxy drew
  beside the generic production in rc3_gfx2). **Fix: one production per piece with its own name**
  (`HzLayerProd_<TYPE>_SW` / `_S` / `_SE`; `--band-prods=same-name` = the rc3 form, `one` = one production with three
  `To`). With all three pieces the band spans x -85..85 along the front (y -77..-42 for A1). For the "blanketed" look
  the pieces could be deeper: up to about 55 (y -88..-33) still clears the centre square; the mine's own front heaps
  reach y -76, so on a mine tile the band always stands among the heaps. Side pieces (W / E) would collide with the
  CW / CE homes (solar + Pumpjack or Carbon Capture are planned common pairs) - not added.
- **Tower scales (version 2 only; `--v1` keeps the E3 values):** NW default 0.7 -> 0.6 (Stone / Steel Watchtower,
  Aquatic Anti-Air), Wooden Watchtower 1.5 -> 0.8, Radar Tower and Listening Node 0.45 -> 0.4, Radio Tower 1.4 -> 1.2
  (translate -3.6,5.0), Broadcast Mast 1.8 -> 1.5 (translate -3.5,5.2). The new models of the tables (Inn, Airborne Wind
  ...) keep scale 1.
- **Wind Turbine's box and sand base: the live model.** Its art define and our NE leaf name
  `Art/Structures/Improvements/WindMill/windmill_mod.nif`, which is NOT in the mod's FPKs (they hold
  `.../windfarm/windmill_mod.nif`, unused) but in the base game's `Art0.FPK` (19,081 bytes): the BtS modern windmill,
  mast + brick hut + a sand ground disc. One model, drawn once (one leaf, one ArtRef per Type). On the hill of site (b)
  the disc sits at the leaf's height and the hill falls away under the NE corner, so the part of mast and hut that the
  model carries below its disc shows under it ("box floating at mid-mast"); on water (e) the same disc shows as a sand
  base. Not ours; the live turbine as a primary does the same on slopes. A new turbine model without a ground disc
  would cure it (art, not generator).
- **Open (needs a picture): the Windmill in the atomic era (site f).** Industrial: the stone windmill at NE, as meant.
  After the era change to atomic the NE corner is empty and a smaller stone windmill stands right beside the farmhouse,
  near the centre - that is the windmill's art-define model (WindMill.nif, fScale 0.66) at the fall-back centre place,
  i.e. the atomic ArtRef of our leaf (`WindMill_mod.nif`, copied from the live `Leaf_LandImprovement_4x4`) was not placed
  and the exe used the fixed placement. The probe's P6 drew the same ArtRef in the live centre leaf. Not explained
  offline; the next picture run has (y) a windmill alone on flat land in both eras (`strata_gfx_tests.py` set 2).
- Other pictures (d1 a-k, d3, d5): watchtowers and turbines stand at the back corners, CW / CE models at the tile's
  side edges inside the tile (j, k), the farm / mine / town primaries unchanged; nothing sunk or outside the tile
  apart from the turbine base above.
- Regenerated `out_v2` (from the original source): 1,071,260 bytes, sha1 323e9abf131e..., longest Attribute 371,
  production names used more than once 3 (= the live file). `--v1 --generic-budget=all --allow-long-attributes` still
  re-makes the E3 file when Assets holds the round-9 art defines; with the round-10 stage in Assets the Solar Panels
  art define names the new combined NIF, so that one line differs (an input change, not a generator change).

- **2026-11-17 later (decisions 37 / 39):** 6 more rows in `layer_models.tsv` (r10-art-a handback 0.3): the new Wind
  Turbine for MODERN_WINDMILL, the offshore turbine for SEA_MILL (0.8) and HZ_OFFSHORE_WIND_FARM, the new
  Groundwater Well at -5,0 scale 1, and the Windmill's two era rows (stone windmill kept WITH its live KFM - the
  handback row had none; the new turbine from the atomic era). The deeper solar pieces (y about +-25 at y -60 = -85..-35,
  x to 88) stay inside the tile and 5 clear of the centre square; the CN home (y 30..90) and the band do not meet; the
  mine's front heaps (to y -76) and a town's houses still overlap the band, a vertical farm's condenser (y to -35) just
  touches it. **Generated with the tools' own entry point** (`tools\strata_unit.generate_lsystem` into a scratch
  folder, the Assets file being the original sha1 17fde5f0): 1,070,921 bytes, **sha1 2c9b15a509cc...** = `out_v2`
  regenerated by hand; V1 form (the generic list is the live 371-char text), longest Attribute 371, duplicate
  production names only the live three. 52 models named: 48 found (FPKs or `staging\G*`); NOT found: the new
  `hz_impr_wind_turbine.nif` and `hz_impr_groundwater_well.nif` (being staged by GX) and the Propellant Depot's
  stand-in `Art/Units/FinalFrontier_Starbase/Starbase.nif` / `.kfm` (GO's art define; in no FPK and not loose).
  The bench's 2e1955817abd at 08:50 cannot have come from `out_v2` (written 06:43 as 323e9abf131e); the tools never read
  `out_v2` anyway - they regenerate at every stage. `strata_gfx_tests.py` compiles in the game's Python 2.4.1
  (`run_py24.ps1`: OK, 814 lines).

- **2026-11-17, decision 40 (F8 drawing crash):** the generator checks **an ArtRef has a KFM if and only if the
  improvement's art define has one** (art defines now resolved as FULL definitions, a later file replaces an earlier
  one - `CvArtInfoAsset::copyNonDefaults` is empty); a mismatch stops it (`REFUSED`, nothing written), the other
  direction is reported (none today). It writes `gfx\artdefine_overrides.tsv` (art_define_type, improvement_types,
  nif, kfm `-`, fscale 1) for every LIVE type with a static model from `layer_models.tsv`: Archaeological Site,
  Fossil Dig Site, Groundwater Well, Modern Windmill, Sea Mill (two types on one art define with different models =
  error); the rule treats them as overridden. WINDMILL: one row, the live stone mill with its live KFM, every era (no
  era-split row of ours is left: 0 Era attributes in the generated part). The old table is refused (the atomic-era
  windmill row). Generated (tools' entry point = by hand, source sha1 17fde5f0): **1,070,239 bytes, sha1
  c89089c5df95..., longest Attribute 371**; the tools hold no expected size / sha in code (`strata.json` records what
  was generated). Scenario: D4 site (d) re-chosen at least 8 from every site and the capital; check K1 per override
  (the loaded art-define files: no KFM, the override's model - this DLL's Python has no `getKFM`); compiles in Python 2.4.1.

- **2026-11-17, merged band models:** rc3_gfx7 still drew ONE of the three band pieces per tile although all three
  leaves expanded - every piece leaf held a `goal:IMPROVEMENT_<type>` ArtRef and the builder places a Type's goal art
  once (the live file draws its many-model improvements with one goal ArtRef - often `bPlace:0` - plus non-goal
  `art:` ArtRefs / `szExtra`); reading, not proven. The five solar Types now have ONE production and ONE ArtRef each:
  `..._band.nif` (r10-art-a, tile coordinates), translate 0,0, scale 1, **`bApplyRotation:0`** (the live file writes it
  so on 17 ArtRefs; 1,321 of its 1,414 ArtRefs leave the line out, 76 set 1; our production has no `<Rotate>`, so
  nothing can turn it). The art-define overrides stay five (Horizons art defines `ART_DEF_IMPROVEMENT_HZ_*` are the
  batches' own). The remaining stand-in BAND Types (Terraces, Hedgerows, Shelterbelt, Floating Solar, Wave Converter)
  still use three stand-in piece leaves and so will also show one piece until they get merged models. Generated:
  1,061,378 bytes, sha1 a84f4797e889..., longest Attribute 371; all five band NIFs were staged (GS 4, GL rectenna).
- **2026-11-17, band stand-ins on the live multi-model construct:** Terraces, Hedgerows, Shelterbelt, Floating Solar
  and Wave Converter (BAND Types without a merged `-` row) are now written as the live FARM draws its farmhouses -
  the example followed, original live file (sha1 17fde5f0): production `From="Farm_4x4"` (lines 16126-16143:
  `bNotBFS:1`, `<To Name="Leaf_Farm_4x4"/>` + five `<To Name="Leaf_Farm_1x1">` with offsets), the goal ArtRef in
  `Leaf_Farm_4x4` carrying `szExtra:art:IMPROVEMENT_FARM1` / `FARM2` (13844-13851), and `Leaf_Farm_1x1` (11839 ff.:
  `fPriorityBoost:1000.0`, `bNotBFS:1`) holding `art:IMPROVEMENT_FARM1/2` ArtRefs with NIF, `bExtraGoalOnly:1`, Era /
  ArtStyle, Scale - no Improvement attribute, no KFM. Ours: `PLOT_ROOT -> HzBand_<T>_4x4` at the S home (0,-4);
  `HzBand_<T>_4x4 -> Leaf_HzLayer_<T>_4x4` (ONE `goal:IMPROVEMENT_<T>` ArtRef = the S piece, plus
  `szExtra:art:HZ_<T>_BAND_SW` / `_SE`) + `Leaf_HzLayer_<T>_SW_4x4` / `_SE_4x4` at -4,0 / 4,0 holding the
  `art:HZ_<T>_BAND_SW/SE` ArtRefs (NIF, `bExtraGoalOnly:1`, Scale). Differences from the farm, on purpose: the extra
  leaves keep our `RegionTest 0NW` (the farm's leaf has 0); our intermediate node has an LNode entry (the live
  `Farm_4x4` has none; `Node_4x4` shows the plain 4x4 form we copied). KFM: the rule of decision 40 applies to the goal
  ArtRef (the stand-in art define's KFM, as before); the `art:` refs carry NO KFM - the live file puts a KFM on 6 of
  its 1,061 `art:` refs (only the silk spinner's animated wheel, with `iPlayAnimationID`), and the farm's extras have
  none although its art define has one. The three space collectors (SINGLE_PIECE) keep one goal leaf, one production.
  The old three-leaf forms stay reachable for tests only (`--band-prods=three|one|same-name`). Not proven in the game
  that `szExtra` places the extras for a goal ArtRef inside a PROXY plot's builder: the scenario's new sites z
  (pasture + Shelterbelt), A (farm on hills + Terraces), B (farm + Hedgerows) and C (Floating Solar on a lake, else
  Wave Converter on open ocean, within 12 of the capital; logged and left out if none) show whether all three pieces
  draw. If they show one piece, the fallback is the single S piece (one model). Generated (tools' entry point and
  `out_v2` agree): **1,060,044 bytes, sha1 476f9f077f42..., longest Attribute 371** (limit 883); KFM rule 45 goal
  ArtRefs, 0 errors; overrides still 5; `tools\validate_r10.py` on GE GK GL GO GS GU GW GX: ERRORS 0, WARNINGS 7.
  `--v1` is unchanged by this (the default `--v1` differs from the E3 file only by the V1 length fix; `--v1
  --generic-budget=all --allow-long-attributes` is still byte-identical to `ref_e3`, sha1 985811b9). Model search:
  the BtS, Warlords and base-game loose `Assets\Art` folders are now searched too - the Propellant Depot's
  `Art/Units/FinalFrontier_Starbase/Starbase.nif/.kfm` are loose in Beyond the Sword's Assets; 42 models named, 0
  not found.

## 5. Scenario (task 4) - `R10\engine\gfx\strata_gfx_tests.py` (Python 2.4; parsed with Python 3 only, not yet in the game's python24.dll)

Placed through the real rules: `CyPlot.setImprovementType(tagged type)` = core2's redirect into a complementary place;
the refusal code (`getPlacementRefusal`) is logged first, the result checked (`place-<site>`), `validateLayers()` after
each site. Ten sites: (a) farm + stone watchtower, (b) mine on hills + turbine + watchtower, (c) town + turbine, (d)
forest without primary + watchtower far away and unowned, (e) fishing boats + sea mill, (f) farm + windmill, (g)
NO primary + turbine + watchtower, worked (G15), (h) mine + solar (BAND placeholder), (i) farm + turbine, worked, (j)
farm + groundwater well (CW; with batch GL also an Apiary, CE), and with batch GL (k) mine on hills + Qanat (CW) +
Pumpjack (CE): the side homes beside a mine's heaps; without GL the scenario leaves those out and says so. Checks: D1 pictures + "builders alive >= remembered complementaries"; D2 animation frames;
D3 era change industrial -> atomic (b, f, g); D4 fog memory per team on (d) (another team sees it once; the watchtower
is removed while (d) is fogged: still drawn, the active team AND the other team remember it; seen again: gone and
forgotten); D5 `pillageImprovement()` on (b): the newest layer goes and its builder is destroyed; D6 scripted selection
and move order (+ real hover and clicks with `ctl:scn_mouse=1` and `probe\run\mouseserver.py`); D7 save, then
**`CyInterface().exitingToMainMenu(save)`** - the same call the hook uses for `ctl:loadfile` - so the map with live
proxies is torn down, the game leaves to the main menu and loads the save in the same process; the scenario runs again
(flag file in the run folder) and checks the loaded layers and memory against a file written before the save, then
"drawn without any call". Every counter line also checks "proxy pointers 0" and "builders alive = created -
destroyed". Ends with `E3 SUMMARY ok N fail M`. Since 2026-11-17 (base = r10-bench's rc3 copy with its pair search): D5 expects the pillage CHAIN (decision 36: Stone -> Wooden Watchtower, builder kept; a second pillage empties the place, builder destroyed), and picture set 2 adds sites l-y when their Types are loaded: Solar Panels alone, the three solar rungs each beside a mine, town + solar, Airborne Wind, Shrine, Inn + Broadcast Mast (same-home pair NW), Pumpjack, Seismic Survey, Carbon Capture, both dig sites, a windmill alone on flat land (also in the D3 era pictures). Taken over from the probe run: the plot-type label order, no
`CyUnit.isNone`, the `ctl:loadfile` way of loading (mode `afterload` for a separate run 2).

Cannot be judged unattended: the pictures (corners, scale, overlap, animation, era art, fog darkening, the placeholder
look); the mouse half needs the game in the foreground and the PC free. Not tested by it: memory pressure eviction,
map trades.

## 6. Staging for the run

Game closed, `bench.py status` clean, one game at a time; files back afterwards (fingerprint before / after, as the
probe run did).

1. `R10\engine\dll\rebuilt8-e3\` -> `HZ\engine\dll\rebuilt8-e3\`; add `'rebuilt8-e3'` to `KNOWS_AUTOMATE_PERFORM`
   (`HZ\engine\dllswap.py` line 83); `python HZ\engine\dllswap.py use rebuilt8-e3`.
2. core1 XML (`R10\engine\core1\xml\`, ENGINE_CORE1_BUILD section 5): `CIV4GameOptionInfos.xml` ->
   `<mod>\Assets\XML\GameInfo\`, `C2C_CIV4TerrainSchema.xml` -> `<mod>\Assets\XML\Schema\`, `Horizons_GE_CIV4GameText.xml`
   -> `<mod>\Assets\XML\GameText\Modules\Horizons\`.
3. core2 test content (`R10\engine\core2\xml\`): `zDepend_Horizons_GX_CIV4ImprovementInfos.xml` ->
   `<mod>\Assets\Modules\Horizons\`, `Horizons_GL_CIV4GameText.xml` -> `<mod>\Assets\XML\GameText\Modules\Horizons\`.
4. Back up `<mod>\Assets\XML\Buildings\CIV4PlotLSystem.xml` (the probe run's copy `probe\run\backup\CIV4PlotLSystem.xml.live`
   is the same live file, sha1 17fde5f0...) and copy a generated file over it: the E3 test file `gfx\out\...` (`--v1`,
   sites a-j) or, with batches GS / GL / GW / GO staged into Assets as well, the version-2 file `gfx\out_v2\...`
   (all sites). Re-run `make_layer_lsystem.py` (with or without `--v1`) right before, against what is installed.
5. Run (from `HZ\bench`; a new game, so the checksum change of steps 2-3 does not matter):
   `python bench.py run r10e3a turns=50 timeout=2400 quickstart=1 WorldSize=WORLDSIZE_STANDARD autorun=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded" "ctl:scenario=<R10>\engine\gfx\strata_gfx_tests.py"`
   (+ `"ctl:scn_mouse=1"` and, in parallel, `python <R10>\engine\probe\run\mouseserver.py <bench>\out\r10e3a 2300`).
   If the in-process reload fails: run 2 = `python bench.py run r10e3b turns=50 timeout=1200 quickstart=1 WorldSize=WORLDSIZE_DUEL autorun=0 screenwidth=1600 screenheight=900 "ctl:loadfile=<bench>\out\r10e3a\strata_gfx_d7.CivBeyondSwordSave" "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded" "ctl:scenario=<R10>\engine\gfx\strata_gfx_tests.py" "ctl:scn_mode=afterload" "ctl:scn_sites=<bench>\out\r10e3a\strata_gfx_sites.txt"`.
6. Read `bench.log` (`E3` lines, the SUMMARY), `Logs\HorizonsVisualProxies.log` (no `PROXY POINTER`), `PythonErr.log`,
   the pictures.
7. Undo: `dllswap.py use rebuilt7g`; the LSystem back from the backup; delete the five staged XML files (the core
   option file back from its live copy - core1's is a full replacement of the core file).

## 7. Open risks

- Map teardown with live proxies and a second game in one process: covered by D7 for the first time.
- Paging hides nothing below 2 GB working set (probe run): every proxy-carrying plot that was ever near the camera
  keeps its builders. A late game with hundreds of complementaries: measure the working set (owed since the probe).
- Option off: tagged Types are primaries and are drawn at their home instead of the centre (accepted, decision 12);
  the windmill and watermill also lose their centre productions in the plot-art file.
- Scales and translates are unverified; the BAND / C placeholders are single shrunk models.
- Parity: `R10\engine\core1\parity8.py rebuilt8-e3 <SAVE> ref=rebuilt8-e2` (option off, no layers) should show the
  drawing part changes no game state; not run.
