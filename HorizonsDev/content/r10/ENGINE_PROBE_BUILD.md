# Round 10 "Strata", step E0 - the drawing probe `rebuilt8-gfxprobe`

Agent `r10-eng-probe`, 2026-11-16. Built, binary-checked, test material prepared. **Not installed, game not started,
bench not touched** (only read). `S\` = `HZ\engine\c2c\Sources\` (canonical, read only); line numbers are canonical
unless they say "copy" (= `scratchpad\c2cbuild8\Sources`, the patched build copy).

## 0. Result

| item | value |
|---|---|
| DLL | `R10\engine\dll\rebuilt8-gfxprobe\CvGameCoreDLL.dll`, 10,342,400 bytes (rebuilt7g 10,326,016), sha1 `a3b99e060cc238bf79df322c42ef9b9b3383ba30` |
| PDB | same folder, 82,537,472 bytes, sha1 `dcad8875ff396306ecad250f22757aa2ff7ffdeb` (`sha1.txt`) |
| content | rebuilt7g (rounds 1-7 + G1) + `R10\engine\apply_patches8probe.py`; M1 (`apply_patches7m.py`) NOT in it |
| build | full build, `build8.sh 8probe`, 2026-11-16 17:07:17 - 17:47:57, `exit=0`; 63 objects 8.8 CPU min (-j6), link 36.4 CPU min; log `build8probe_FinalRelease.log` |
| warnings | only the pre-existing `CvPlayer.cpp(7226) C4244` and `LNK4089 VERSION.dll` - the same two as rebuilt7 (NOTES_REBUILT7 section 5) |
| interface | `engine\pecompare.py rebuilt7g probe`: 1302 = 1302 exports, ordinals equal, same 10 import DLLs with identical function counts, same machine / linker / image base / section names: "compatible at the interface level" |
| full diff | `R10\engine\rebuilt8-gfxprobe_vs_canonical.diff` (970 lines; 13 files = 12 probe files + `CvInfos.cpp` of G1) |

## 1. State check (task 1)

- `python apply_patches7g.py --check` on `S\`: all four G1 patches "applicable" = **G1 is NOT in the canonical tree**
  (as NOTES_REBUILT7 section 0 says). `apply_patches7.py --check`: E1 and F1 "applied already". `apply_patches7m.py
  --check`: M1 "applicable" (not in the tree).
- No file in `S\` is newer than 2026-11-14 23:16 (CvCity.cpp / CvInitCore.cpp = apply_patches7), i.e. older than the
  rebuilt7 build (23:19): the tree is the rebuilt7 source state; `git -C engine\c2c status` lists the 21 files of
  rounds 1-7.
- The copy = `robocopy engine\c2c` (without `.git`) + `apply_patches7g.py --src=<copy>\Sources` (four "applied",
  re-check "applied already") = the rebuilt7g source state. Then `apply_patches8probe.py --src=<copy>\Sources`.
- Side check: `apply_patches8core1.py` (the other Stage 3 agent's script in the same folder) and this script apply
  one after the other on a scratch copy of `S\` without a refused anchor (core1 first). Not compiled together.

## 2. What the patch does (`R10\engine\apply_patches8probe.py`, 50 anchored replacements, `--check`, `--src=`)

Proxy plots of ENGINE_MAP_GFX B1, drawing only:

- **Members** (P-A1): appended at the very END of `class CvPlot`, after `struct fn` (`S\CvPlot.h:1178-1212`; copy
  1214 ff.): `m_pVisualHost` (proxy -> host, NULL on map plots), `m_apVisualProxy[2]`, `m_pDebugVisualFeature`,
  `m_aeDebugVisualLayer[2]`, `m_aeDebugVisualSeen[2]` (active team's fog memory), `m_aiDebugVisualOffset[4]`,
  `m_eDebugVisualFeature`, `m_iVisualSlot`: 36 bytes per plot (about 0.8 MB on a 21,600-plot map). No virtual
  function added, nothing reordered; the class grows (risk E8, section 7).
- **Life cycle** (P-B1..B3, B5, B6, B19): members initialised in the constructor BEFORE `reset(0,0,true)` (whose
  `uninit -> hideGraphics` reads them; `S\CvPlot.cpp:103-145`). A host allocates a proxy (`new CvPlot()`, never in
  CvMap / paging / areas / plot groups / Python / save) the first time a slot has something to draw and KEEPS it
  (pool of two per host); `~CvPlot` deletes it after `uninit()` (`S\CvPlot.cpp:148-157`), i.e. when `CvMap::uninit`
  deletes the plot array (`S\CvMap.cpp:137`). `hideGraphics(FEATURE)` of the host destroys the proxies' builders
  next to its own (`S\CvPlot.cpp:435-444`); `destroyGraphics` (13280) and `uninit` (177) need no hook of their own,
  both go through `hideGraphics(ALL)`. A proxy's own `hideGraphics` only drops its builder. `reset()` clears the
  debug state, not the pool. Creating a CvPlot touches only the ASYNC random generator (`S\CvPlot.cpp:121-142`).
- **Builders** (P-B13): `setLayoutDirty` of a proxy only stores its flag (the exe clears it); of a host it first runs
  `updateVisualProxies()` (whenever `bDirty` and the plot has visual-layer state, after the graphics / viewport
  check 11727) and then the unchanged host code. `updateVisualProxies` creates the proxy builder with the host's two
  calls (`create()` + `init(builder, proxy)`, as 11757-11758), dirty flag first; drops it when the slot is empty or
  FEATURE graphics are paged out.
- **What a proxy answers** (P-B7..B10, B14..B18): `getVisibleImprovementState` = its own Type + the host's worked
  state; `getVisibleBonusState` = none; `isLayoutStateDifferent` / `setLayoutStateToCurrent` use
  `visualHost()->isBeingWorked()`; `getPointX/Y/getPoint` = host point + the slot's offset (P8, 0 by default); the
  host's worked-unimproved `LAND_IMPROVEMENT` fallback (11801) is skipped while a layer is shown. All other exported
  getters read MIRRORED fields (copied from the host at every host layout change and in `updateFog`): x, y, area,
  plot type, terrain, feature + variety, hills, rivers, river id, irrigated, owner, route, and per team revealed /
  revealed owner / revealed route / visible (0/1) / river crossings.
- **Normalisation** (P-C): `pPlot = CvPlot::toVisualHost(pPlot, "<where>")` at the top of every exported function
  that takes a `CvPlot*` from the exe - the list of B1, checked against every `DllExport` in our headers (no other
  export takes a plot): CvEventReporter::plotPicked / gotoPlotSet, CvGame::selectAll, getPlotUnit, getPlotUnits,
  cyclePlotUnits, selectionListMove, canHandleAction, startFlyoutMenu, getPlotHighlightColor, canDoPing, the four
  handleCity*Picked, CvGameTextMgr::getPlotHelp (both plots), CvSelectionGroup::canDoInterfaceModeAt / canMoveInto /
  canMoveOrAttackInto, CvUnit::atPlot / currCombatStrFloat / maxCombatStrFloat, estimateDirection (both plots),
  CyPlot(CvPlot*) (exported) and CyPlot(CvPlot*, bool), and `CvPlot::shouldDisplayBridge` (other plot normalised,
  a proxy `this` answered by its host). A proxy pointer arriving there is replaced by its host, counted, and logged
  as `PROXY POINTER at <where>: proxy ... -> host ... (x,y)` to `Logs\HorizonsVisualProxies.log` (check P7: the
  counter must stay 0). The same log records every proxy allocation, builder create / destroy (with pointers) and
  every debug setter call.
- **Python** (P-D): `CyPlot.setDebugVisualLayer(iSlot, iImprovement)` (-1 = none), `getDebugVisualLayer(iSlot)`,
  `setDebugVisualPointOffset(iSlot, iDX, iDY)` (world units, P8), `setDebugVisualFeature(iFeature)` (check g),
  `getDebugVisualInfo(iWhat)` (0 proxy pointers normalised, 1 proxies alive, 2 builders alive, 3 created, 4 destroyed,
  5 debug feature entities created). No game rule reads any of it; nothing is saved.
- **Without the setter**: every new branch tests a member that is NULL / NO_IMPROVEMENT / NO_FEATURE on map plots, so
  the rebuilt7g paths run unchanged; the only cost is those tests (one pointer compare in the normalised exports,
  two in `setLayoutDirty`, `hideGraphics`, `updateFog`, `setRevealed`). Proven by reading only: an option-off
  `verify_dll.py` run against rebuilt7g (needs the game) is owed before anything of this goes further.

## 3. Deviations from ENGINE_MAP_GFX (and where its assumptions did not hold)

Every line number the paper gives for A1-A4 / B1 was found where it says (setLayoutDirty 11725, updatePlotBuilder
11746-11765, getVisible* 11789 / 11820, hideGraphics 435-444, destroyGraphics 13261, uninit 173, setRevealedImprovement
9646-9649, getPoint* 549-591, the export list). Deviations, all the smaller choice:

1. **No ENGINE_MAP_CORE state.** The probe has no complementary game state, so its "revealed complementary" is a
   per-slot copy for the ACTIVE team only (`m_aeDebugVisualSeen`), refreshed where the primary's revealed state is
   (`setRevealed`, the un-reveal and the own-sight branches, 9552-9573; map trade is not handled) and by the setter
   when the plot is visible; debug mode shows the true layer (as `getRevealedImprovementType(.., true)` does).
2. **Proxies are dirtied on every host `setLayoutDirty(true)`**, also when the host's flag was already set (the
   host's own code acts only on a change, 11732) - "set whenever the host's is" taken literally would miss a layer
   change on an already dirty host.
3. **Mirroring through getters, all teams**, not by array size: a loaded plot's arrays have the SAVED count
   (`S\CvPlot.cpp:11031-11119`), so a fixed-size copy could read past them. Visibility is mirrored as 0/1 of
   `isVisible` (includes stolen visibility). `m_iRiverID` and `m_bIrrigated` were added to the paper's field list;
   the refresh also runs in `updateFog` (visibility changes do not dirty the layout).
4. **Pool per host**, two objects kept for the host's life (paper: "pooled for the life of the map"); builders come and
   go with paging. No global pool, so parallel maps cannot free each other's proxies.
5. **P8 offset is per slot** and setting it destroys and re-creates that proxy's builder (the proxy object stays), so
   the exe asks for the point again if it only does so at `init`.
6. **Check (g) needed DLL code**: a second feature entity per host (`m_pDebugVisualFeature`, `createFeature` + `init(f,
   0, 0, eFeature, this)` as 9977-9981), re-created by `updateGraphics(FEATURE)` (395-398; `updateFeatureSymbol`
   returns early on featureless plots, 9965-9972, so the hook cannot sit there), destroyed with `hideGraphics
   (FEATURE)`, hidden while the plot is unrevealed; no fog memory.
7. `CyPlot(CvPlot*, bool)` (internal) is normalised too; `getNewHighlightPlot` / `lastMissionPlot` / `plotExternal`
   return plots TO the exe and are real plots already.
8. Test LSystem: no `<Scale>` on the two ArtRefs (like the live `Leaf_LandImprovement_4x4` ArtRefs), NIF / KFM named
   explicitly from the art defines; the Sea Mill gets NO leaf on purpose ((e) tests the centre fallback inside a
   proxy); (f) uses `IMPROVEMENT_WINDMILL`, which the live file already draws in the centre leaf, so P8 is not mixed
   up with a corner translate.
9. P5 cannot test "rebuilt after load" in the real sense (debug layers are not game state): it tests "nothing after
   load, no crash, the same calls draw again".

## 4. Binary check (task 4)

`python engine\pecompare.py engine\dll\rebuilt7g\CvGameCoreDLL.dll R10\engine\dll\rebuilt8-gfxprobe\CvGameCoreDLL.dll`:
machine 0x14c, PE32, linker 7.10, characteristics 0x212e, subsystem 2, image base 0x10000000: same. Sections .text
7,765,050 -> 7,775,402 virtual (+10,352), .rdata 1,277,457 -> 1,279,345, .data 607,824 -> 607,848, .rsrc same, .reloc
716,880 -> 717,668. Exports 1302 = 1302 by name, ordinals equal. Imports: the same 10 DLLs and function counts
(msvcp71 152 = 152, boost_python 59 = 59, python24 34 = 34). Result: compatible at the interface level. The new strings
(`setDebugVisualLayer` ... `getDebugVisualInfo`, `HorizonsVisualProxies.log`, the entry labels) are in the binary.
Build warnings: identical to rebuilt7 (section 0).

## 5. Test material (task 5, prepared, NOT run) - `R10\engine\probe\`

| file | what |
|---|---|
| `make_probe_lsystem.py` | writes the test LSystem from the live file (read only): `bEnableLogging:1`; `!IMPROVEMENT_STONE_WATCHTOWER,!IMPROVEMENT_MODERN_WINDMILL` on the generic PLOT_ROOT production; leaves `Leaf_HzLayer_NW_4x4` / `_NE_4x4` + productions at Translate -4,4 / 4,4 |
| `stage\Assets\XML\Buildings\CIV4PlotLSystem.xml` | its output (1,013,921 bytes, parses) |
| `stage\Assets\Modules\Horizons\Horizons_ZP_CIV4FeatureInfos.xml` | dummy feature `FEATURE_HZ_PROBE_WATCHTOWER` (iAppearance -1, existing text keys) for (g) |
| `stage\Assets\Modules\Horizons\Horizons_ZP_CIV4ArtDefines_Feature.xml` | its art = `watchtower_eu.blend.nif`, fScale 1.2 |
| `probe_gfx.py` | bench scenario (Python 2.4; py3 parser accepts it; NOT checked in the game's python24.dll - `bench\py24_compile.py` was not run because the bench belongs to another session): sets up (a)-(g), takes the P1, P2, P8, P6, P3, P4, P7 pictures, logs `PROBE ...` lines + counters, saves for P5; mode `afterload` does P5 |

## 6. Staging and runs (for whoever owns the game and bench)

Before: round 9's session closed (DECISIONS 18 / 10). Move `R10\engine\dll\rebuilt8-gfxprobe\` to
`HZ\engine\dll\rebuilt8-gfxprobe\` and add `'rebuilt8-gfxprobe'` to `KNOWS_AUTOMATE_PERFORM` in `engine\dllswap.py`
(line 83; the probe contains round 6's AUTOMATE_PERFORM), then:

1. `python engine\dllswap.py use rebuilt8-gfxprobe` (sha1 a3b99e060cc2).
2. Back up `<mod>\Assets\XML\Buildings\CIV4PlotLSystem.xml`, copy `probe\stage\Assets\XML\Buildings\CIV4PlotLSystem.xml`
   over it.
3. Copy the two `Horizons_ZP_*.xml` into `<mod>\Assets\Modules\Horizons\`.
4. Run 1 (a land map; NOT C2C_Sol; Standard size so that P4 can go more than 15 plots away; bench sets
   `loggingenabled=1`, needed for both logs): `python bench.py run r10probe1 turns=50 timeout=1500 quickstart=1
   WorldSize=WORLDSIZE_STANDARD autorun=0 screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1"
   "ctl:front=1" "ctl:frontwhen=SCENARIO loaded" "ctl:scenario=<R10>\engine\probe\probe_gfx.py"`
5. Run 2: `python bench.py run r10probe2 load=<run 1 outdir>\probe_gfx_p5.CivBeyondSwordSave timeout=900 autorun=0
   screenwidth=1600 screenheight=900 "ctl:revpopup=0" "ctl:wake=1" "ctl:front=1" "ctl:frontwhen=SCENARIO loaded"
   "ctl:scenario=<R10>\engine\probe\probe_gfx.py" "ctl:scn_mode=afterload" "ctl:scn_sites=<run 1 outdir>\probe_gfx_sites.txt"`
   (run 1's bench.log prints both paths in its `PROBE P5 saved` line).
6. Read `bench.log` (`PROBE` lines), `Logs\HorizonsVisualProxies.log`, `Logs\LSystem.log` (unit size: does Translate
   4,4 put the turbine 60 units off centre?), the pictures.
7. Undo: `dllswap.py use rebuilt7g`; restore the LSystem file; delete the two `Horizons_ZP_*.xml`.

**What the scenario cannot do unattended:** P1 hover / plot help and P7's click, right-click flyout and exe-side
selection (they are exe calls driven by the mouse; the scenario only selects a unit and orders a move by Python and
reads the counter); P2, P3 (darkening), P6, P8 are pictures a person must judge (P2 = two frames 0.5 s apart to
compare); P4's working set is not measured from inside (the scenario logs builder counts only: created - destroyed
must equal alive after each cycle); WorldBuilder edits (P3 "remove in WorldBuilder") are replaced by the setter while
fogged. The site search needs a free land row 3-5 plots from the capital, a sea plot within 9 (else it makes one) and
an unowned land plot 8-11 away; on an odd start it logs `setup failed` and ends.

## 7. Open risks

- E1 / E2 (exe bookkeeping per coordinates, deferred builder destruction): untouched by the build, only the run can
  tell. Mitigation in code: proxies are never freed while their host lives; a builder is destroyed before the next
  one is created for the same proxy.
- E8 class size: `sizeof(CvPlot)` grows by 36 bytes. Safe only if the exe never allocates or indexes CvPlot itself
  (all plot access in our source goes through DLL functions; the modmod appended members the same way). UNVERIFIED.
- The exe may cache a builder's plot data at `init` only (then mirrored-field refreshes do nothing - harmless) or
  call exports not in A4 on the proxy; any of them reads a fresh CvPlot's defaults (no units, no city, no bonus).
- "Behaves as rebuilt7g without the setter" is by code reading; `verify_dll.py rebuilt8-gfxprobe` (option-off parity)
  is owed.
- Not compiled together with `apply_patches8core1.py` (only applied together textually).
