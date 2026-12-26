# Round 10 "Strata" - ENGINE_MAP_GFX: how a second and third improvement model get on screen

Stage 1 research paper (agent `r10-eng-gfx`, 2026-11-16). Read only: nothing under `<mod>\Assets`, `HZ\engine`,
`HZ\tools`, `HZ\bench` was written; no game, no build, no art build. Helper scripts and their outputs are in
`R10\research\eng_gfx\` (list at the end).

Notation: `S\` = `HZ\engine\c2c\Sources\`. `LSYS` = `<mod>\Assets\XML\Buildings\CIV4PlotLSystem.xml`.
Evidence classes: **[src]** read in our DLL source / XML; **[game]** seen in the real game by an earlier round;
**[modmod]** stated by the third-party package's documents or found in its files as data; **[infer]** my
conclusion from interfaces, no direct proof; **UNVERIFIED** = only the game can tell.

## 0. Summary

* The brief's premise needs one correction: the exe does not draw "one model" per plot. Each plot has ONE plot
  builder entity (`S\CvPlot.h:1053` `m_pPlotBuilder`), and that builder asks the plot for ONE improvement type and ONE
  bonus type (`getVisibleImprovementState` / `getVisibleBonusState`, `S\CvPlot.cpp:11789-11851`). For that one
  improvement the LSystem (`LSYS`) can place MANY models (a farm = fields + farmhouses through `szExtra`, `LSYS:13850`).
  So the limit is one improvement Type per builder, not one model.
* **Recommended method: visual proxy plots** (the modmod's method): per drawn complementary improvement, one extra
  `CvPlot` object that is never part of the map, owns its own plot builder and answers the exe "my improvement is
  the complementary one, no bonus". Linear cost: zero merged models, one LSystem production per complementary Type
  (to put it in its corner), works with era variants, art styles, KFM animation, fog memory and paging exactly like
  today's improvements. Everything it needs is in our DLL; the risk is the exe's unknown bookkeeping (section E).
* **Composite render-only Types** (pre-merged or LSystem-composed) are combinatorial: 9,285 Type combinations for
  the version-0 list of 23 complementaries (upper bound), 34,000 to 210,000 once Stage 2 adds 10 to 40 new
  complementaries (`combo_count_out.txt`). Fine for a handful of curated exceptions (the modmod's nets-over-reef),
  impossible as the general method.
* **Layout rule:** primary in the centre (unchanged); TALL complementaries in the two BACK corners (north, away
  from the camera) - power family NE, signal family NW; GROUND complementaries (solar) as a U-shaped band of tiles
  W-SW-S-SE-E around a free centre, built from small LSystem pieces that follow the terrain. Solar, archaeological /
  fossil sites, watermill / hydro dam and tidal harness need new or re-arranged models; towers, windmills, turbines,
  sea mill and the well fit a corner as they are.
* **Proof:** one debug DLL + a 7-plot scenario (section D) proves or kills proxies in one bench session; fall-back
  = feature-entity dummies for static complementaries plus a few curated composites.

## A. How an improvement gets drawn today

### A1. The chain in our source

1. Game state changes: `CvPlot::setImprovementType` (`S\CvPlot.cpp:7296`) stores `m_eImprovementType` (7379) and
   copies it into every team's fog memory that sees the plot: `setRevealedImprovementType(team, e)` (7386-7392).
2. `CvPlot::setRevealedImprovementType` (9628-9653): when the team is the ACTIVE team it calls `updateSymbols()`
   and `setLayoutDirty(true)` (9646-9649). (In debug mode `setImprovementType` also dirties directly, 7458-7461.)
3. `CvPlot::setLayoutDirty(bool)` (11725-11744): returns at once without graphics or outside the viewport
   (`!GC.IsGraphicsInitialized() || !isInViewport()`, 11727); sets `m_bPlotLayoutDirty`; if there is no builder yet
   it calls `updatePlotBuilder()` and clears the flag again if no builder is wanted (11736-11741).
4. `CvPlot::updatePlotBuilder()` (11746-11765): only if FEATURE graphics are paged in (`isGraphicsVisible(FEATURE)`,
   11748) and `shouldUsePlotBuilder()` (11853-11865: a visible bonus or a visible improvement) it creates the entity:
   `m_pPlotBuilder = gDLL->getPlotBuilderIFace()->create(); gDLL->getPlotBuilderIFace()->init(m_pPlotBuilder, this);`
   (11757-11758). The interface is `S\CvDLLPlotBuilderIFaceBase.h:16-26` (`init(CvPlotBuilder*, CvPlot*)`, `create()`,
   `destroy()` -> `CvDLLEntityIFaceBase::destroyEntity(CvEntity*&, bSafeDelete = true)`, `S\CvDLLEntityIFaceBase.h:28`).
5. From here the exe owns the entity. It keeps the `CvPlot*` it was given and calls EXPORTED `CvPlot` functions on
   it. Evidence that the exe (not the DLL) drives the rebuild **[src]**: nothing in the DLL ever calls
   `setLayoutDirty(false)`, `isLayoutStateDifferent()` or `setLayoutStateToCurrent()` (grep over `S\`: only the
   definitions 11772-11785 and the exports `S\CvPlot.h:837-844`), so the exe polls `isLayoutDirty()`, rebuilds the
   LSystem, clears the flag and records the "worked" state (`m_bLayoutStateWorked`, 11776-11785).
6. What the builder reads **[src+infer]**: `getVisibleImprovementState(eType, bWorked)` (11789-11818) =
   `getRevealedImprovementType(activeTeam, true)` - i.e. the ACTIVE TEAM'S FOG MEMORY, not the true improvement -
   and, for a worked unimproved plot, the defines `LAND_IMPROVEMENT` / `WATER_IMPROVEMENT` (11801-11811, set in
   `S\CvXMLLoadUtilitySet.cpp:336-342`); `getVisibleBonusState(eType, bImproved, bWorked)` (11820-11851) = the
   revealed bonus, "improved" if the revealed improvement trades it. The `.def` file re-points the exe's names at
   these functions (`S\CvGameCoreDLL.def:7-8`) and at the viewport versions of the coordinates
   (`getX -> getViewportX`, `getY -> getViewportY`, `getTerrainType -> getTerrainTypeExternal`,
   `getFeatureType -> getFeatureTypeExternal`, `isWater -> isWaterExternal`, `.def:2-6`).
7. Art lookup **[src+infer]**: the exe turns the type into art through exported info getters:
   `CvImprovementInfo::getArtInfo()` (`S\CvImprovementInfo.h:97`, body `S\CvImprovementInfo.cpp:398-401` =
   `ARTFILEMGR.getImprovementArtInfo(getArtDefineTag())`), `CvArtInfoAsset::getNIF/getKFM` (`S\CvInfos.h:5855-5856`),
   `CvArtInfoImprovement::getShaderNIF` and `isExtraAnimations` (`S\CvInfos.h:6090-6111`). The art define gives
   NIF, KFM, `fScale`, `bExtraAnimations` (e.g. `CIV4ArtDefines_Improvement.xml`).
8. The LSystem (`LSYS`, its own header comment lines 1-23 documents it) **[src]**: the plot root expands through
   `LProduction From="PLOT_ROOT"` rules (16041-16100) filtered by `Improvement` and `Bonus` attributes into nodes
   (`Node_12x12`, `Node_6x6`, ... `Leaf_*`); each node picks ONE `ArtRef` that matches Improvement, Bonus, Era,
   ArtStyle, Rotation (attribute census in `lsys_survey_out.txt`: Era 1,277, ArtStyle 1,169+7, Rotation 654,
   Improvement 1,083, Bonus 414). An ArtRef marked `bIsPartOfImprovement:1` stops "the fixed placement alg"
   (header lines 9-10): improvements without such an ArtRef are drawn by the fallback = the art define's NIF at the
   plot centre **[src comment + infer]**. Only 28 of 301 live improvement Types are named in `LSYS`
   (`models_table.tsv` column `lsystem`); the other 273 use the fallback.
   * Mines, windmill, watermill, fort, bunker, geothermal: `PLOT_ROOT -> Leaf_LandImprovement_4x4` (16051-16060)
     with era / art-style ArtRefs (15453 ff.; mine ancient-industrial `Mine.nif` vs atomic+ `Mine_Modern.nif`,
     15459-15478; forts by era AND art style, 15511 ff.).
   * **"Mines growing with bonuses"**: with a bonus the same improvements take the production
     `PLOT_ROOT -> Node_12x12 + Leaf_LandImprovement_4x4` (16045-16050): the bonus pieces spread over the 12x12 grid,
     the improvement model sits in the centre 4x4 leaf.
   * Farms / vertical farm: `Node_4x4 -> Farm_4x4 + GNode_4x4` and the rice / wheat / potato variants placing
     `Farm_4x4` at (+-3, +-3) (productions in `lsys_survey_out.txt` lines 15-21); fields are ground pieces
     (`GLeaf_2x1..4x2`, `bZMode_Ground`, `bForceGround`, `bImprovementWorkedOnly`, `bIrrigatedOnly`, `LSYS:38-290`);
     farmhouses come through `szExtra:art:IMPROVEMENT_FARM1/2` on the goal ArtRef (13850-13851) and land on
     `Leaf_Farm_1x1` nodes (11839 ff.) placed at five offsets (production line 14 of `lsys_survey_out.txt`).
     Note: `IMPROVEMENT_VERTICAL_FARM` is drawn with the FARM fields here (`LSYS:44` and others), although its art
     define names `condenser.nif` - what the game really shows is UNVERIFIED.
   * Towns, hamlets, cottages, villages, suburbs: hundreds of house ArtRefs on `BLeaf_1x1 / 2x1` (counts 638-669 in
     `lsys_survey_out.txt`) spread over the whole 12x12 grid.
   * Water: `PLOT_ROOT -> Leaf_Water_Improvement_4x4` for fishing / whaling boats (16062-16068); worked water ->
     `Water_Worked_4x4` at five offsets (16069-16100).
   * Grid scale **[infer]**: `PLOT_ROOT` expands to `Node_12x12` untranslated and 4x4 farm nodes go to (+-3, +-3),
     so one LSystem unit is 180 / 12 = 15 world units (plot = 180, `HZ\art3d\NIF_NOTES.md` section 5). UNVERIFIED in
     the game; the proof run measures it.
9. Era and art style **[src]**: `CvPlayer::setCurrentEra` (`S\CvPlayer.cpp:12600-12627`) dirties every plot whose
   revealed improvement is owned by that player (or unowned when it is the active player), so the LSystem `Era`
   attribute follows the OWNER's era. Art style by the owner's civilization **[infer]** from the `ArtStyle`
   attributes. `CvPlot::checkLateEra` (12595-12616, exported) is another owner-era query the exe can make.
10. Other triggers of a rebuild **[src]**: visibility update (1185), irrigation change (6132, farm crops have
    irrigated variants), plot type / terrain change (6844-6846), route change (10028: roads cut LSystem regions),
    river change (10103), worked-state change (`CvCity::processWorkingPlot` -> `updatePlotBuilder()`,
    `S\CvCity.cpp:14158-14159`), bonus revealed by tech (`S\CvTeam.cpp:6110-6118, 6400-6408`), map init
    (`S\CvMap.cpp:1482`), and a timed `RebuildAllPlots()` (`S\CvGame.cpp:2228-2231`).

### A2. What shares the plot with the improvement model

| thing | drawn by | DLL handle |
|---|---|---|
| improvement + bonus | the ONE plot builder (LSystem) | `m_pPlotBuilder` |
| feature (forest, reef, lighthouse-reef ...) | a feature symbol entity, its own type passed at init: `createFeature()` + `init(feature, 0, 0, eFeature, this)` (`S\CvPlot.cpp:9974-9981`), hidden by fog `Hide()` (9924-9949) | `m_pFeatureSymbol` |
| trees under an improvement | cut by ArtRef scalars `bCutTrees`, `fCenterCut` (e.g. `LSYS:15466-15467`) **[infer: exe]** | - |
| route | route symbol, connection mask (`S\CvDLLSymbolIFaceBase.h:56-70`) | `m_pRouteSymbol` |
| river | river symbol | `m_pRiverSymbol` |
| yield icons | symbols (`S\CvDLLSymbolIFaceBase.h:21-35`) | `m_symbols` |
| units, flag | unit entities, flag entity | `m_pCenterUnit`, `m_pFlagSymbol` |

The reef beacon / lighthouse trick **[src]**: `IMPROVEMENT_BEACON_*` / `IMPROVEMENT_LIGHTHOUSE_*` are graphical-only,
`bPlacesFeature` improvements (`models_table.tsv` column `placesfeature`; e.g. `CIV4ImprovementInfos.xml:11217-11239`):
building one swaps the plot's FEATURE (`setImprovementType` 7341-7349) to `FEATURE_REEF_LIGHTHOUSE` etc., whose art
is a single model (`CIV4ArtDefines_Feature.xml:551-592`, `ReefBeacon.nif`, `ReefLighthouse.nif`, `fScale 0.45`),
and the improvement itself is removed (`isChangeRemove`, 7370-7373). So 6 of the 23 version-0 complementaries are
drawn by the feature entity, not by any plot builder - they need no new drawing at all (the modmod says the same:
"No duplicate feature model is drawn through an improvement proxy").

`bGraphicalOnly` on an improvement **[src]**: only hides it from WorldBuilder (`S\CvGameTextMgr.cpp:35180-35193`)
and the Civilopedia (`Assets\Python\Screens\Pedia\Pedia.py:1344`); no rule effect in the DLL
(`S\CvInfos.cpp:67`). The modmod's render-only Type relies on exactly that.

### A3. Paging, viewports, memory

* Per-plot graphics flags `ECvPlotGraphics` (`S\CvPlot.h:99-131`): SYMBOLS, FEATURE (= feature symbol AND plot
  builder, "High memory, slow"), RIVER, ROUTE, UNIT, CITY.
* `CvPlotPaging::UpdatePaging` (`S\CvPlotPaging.cpp:210-290`, called every game update `S\CvGame.cpp:2235`) sorts
  all plots by distance to the camera's look-at plot and requires FEATURE graphics inside `PAGE_IN_DIST_FEATURES`
  (code default 7, line 259; **live value 15**, `Assets\XML\GlobalDefines.xml:58-61`) -> about pi x 15^2 = 707 plots
  carry builders. Out of range: `hideGraphics(FEATURE)` destroys the feature symbol AND the plot builder
  (`S\CvPlot.cpp:435-444`). Memory pressure (`NeedToFreeMemory`, `CvPlotPaging.cpp:85-133`, working set above
  `MAX_DESIRED_MEMORY_USED` 2,000,000 KB, `GlobalDefines.xml:29-32`) evicts the oldest plots (`EvictGraphics`, 135).
* Paging is a BUG option, default on (`S\CvGlobals.cpp:3014`, `Assets\Config\BUG Main Interface.xml:32`). Off ->
  every plot in the viewport keeps its builder (`CvPlotPaging.cpp:282-289`).
* Viewports: the exe sees viewport coordinates; it reaches plots only through `CvMapExternal::plot / plotByIndex /
  pointToPlot` (`S\CvMapExternal.cpp:148-170`), which return REAL map plots of the current viewport. A plot
  outside the viewport does not take layout changes (`setLayoutDirty` 11727).
* Teardown order already used today: `CvPlot::~CvPlot -> uninit -> hideGraphics(ALL)` destroys the builder, then the
  plot's memory is freed (`S\CvPlot.cpp:148-157, 173-210`); `destroyGraphics` (13261-13289) for map switching.

### A4. Exported `CvPlot` functions the exe can call on a builder's plot

Full list with the fields each body reads: `research\eng_gfx\exported_plot_funcs_out.txt` (55 exports,
`S\CvPlot.h:171-934`). The ones that matter for drawing: the four layout functions, the two visible-state
functions, `getPointX/getPointY/getPoint` (549-591, viewport point + heightmap Z via
`CvDLLEngineIFaceBase::GetHeightmapZ`), `getViewportX/Y`, `getTerrainTypeExternal`, `getFeatureTypeExternal`,
`isWaterExternal`, `isHills`, `isPeak`, `isLake`, river getters, `isIrrigationAvailable`, `getFeatureVariety`,
`getOwner` (inline export, `CvPlot.h:686`), `getRevealedOwner`, `isRevealed`, `isActiveVisible`, `isRoute`,
`checkLateEra`, `getBonusType`, `getImprovementType`. All array-backed getters NULL-check their arrays
(`getRevealedOwner` 9166-9173, `isRevealed` 9406-9415, `getRevealedImprovementType` 9619-9622), so a `CvPlot`
object without those arrays answers "nothing" instead of crashing.

The modmod's DLL has exactly our 105 `CvPlot`-related exports and no new RTTI class names
(`modmod_dll_probe_out.txt`, `rtti_probe_out.txt`): its proxies are plain `CvPlot` objects behind the same
exports **[modmod data + infer]**.

## B. The candidate methods

### B1. Proxy plots (RECOMMENDED)

**What it is.** For each complementary slot that has something to draw, the host plot owns a proxy: a `CvPlot`
object created with `new`, never entered in `CvMap`, the paging table, plot groups, areas, Python or the save.
The proxy gets its own builder through the same two calls as the host (`create()` + `init(builder, proxy)`). The exe
then calls the same exported functions on the proxy pointer - all of them compiled in OUR DLL, so we decide every
answer.

**What a proxy must answer** (from A4; `exported_plot_funcs_out.txt`):

| export | proxy answer | how |
|---|---|---|
| `getVisibleImprovementState` | the slot's REVEALED complementary type for the active team; `bWorked` = host's | special branch (not a hot function) |
| `getVisibleBonusState` | `NO_BONUS` (the host draws the bonus) | special branch |
| `isLayoutDirty` / `setLayoutDirty` / `isLayoutStateDifferent` / `setLayoutStateToCurrent` | own flag, set whenever the host's is; worked state = host's `isBeingWorked()` | own members + branch in `setLayoutDirty` (no builder creation from the proxy itself) |
| `getViewportX/Y`, `getPointX/Y`, `getPoint` | the host's (same plot) - or host point + slot offset (test P8) | mirror `m_iX`, `m_iY` |
| terrain, plot type, hills, peak, lake, feature + variety, river flags / crossings, owner, revealed owner / revealed flags, route, area | the host's | MIRRORED fields, copied at every host layout change |
| `getBonusType`, `getImprovementType`, `getPlotCity`, `isCity`, `getYield`, units, flag / route / river symbols | none / the slot's type | defaults of a fresh `CvPlot` |

Mirroring (copying `m_iX, m_iY, m_iArea, m_ePlotType, m_eTerrainType, m_eFeatureType, m_iFeatureVariety, m_bHills,
m_bNOfRiver, m_bWOfRiver, m_eRiverNSDirection, m_eRiverWEDirection, m_eOwner, m_eRouteType` and the active team's
entries of `m_abRevealed / m_aiRevealedOwner / m_aiVisibilityCount / m_abRiverCrossing`) keeps every HOT function
(`getOwner`, `isHills`, `getBonusType`, `isRevealed` ...) untouched - only the two visible-state functions and
`setLayoutDirty / updatePlotBuilder` get a proxy branch. New `CvPlot` members go at the END of the class (the
modmod appended its new members for "callers in the original executable", Implementation.md lines 135-142;
precaution, our CvPlot layout already differs from vanilla).

**Hooks in the host** (all `S\CvPlot.cpp`): `setLayoutDirty` (11725) -> also dirty / create / drop proxies BEFORE the
early `return false` path of `updatePlotBuilder` (a plot with complementaries but no primary and no bonus has no
host builder); `hideGraphics(FEATURE)` (435-444) -> destroy proxy builders with the host's; `destroyGraphics`
(13261) and `uninit` (173) the same; the complementary fog memory setter (ENGINE_MAP_CORE's
`setRevealedComplementary`) -> `setLayoutDirty(true)` like 9646-9649. `getVisibleImprovementState` of the HOST must
not fall back to `LAND_IMPROVEMENT` (11801) when a complementary is revealed (else worked-land art appears under a
lone solar park).

**Exe-side questions (from the headers only).**
* Does the exe find plots by x / y? It can: `getX/getY` are re-pointed to the viewport coordinates (`.def:2-3`)
  and `CvMapExternal::plot(x, y)` is exported (`.def:31`). Any such lookup returns the REAL plot (A3), never a
  proxy - harmless for drawing neighbours (roads, rivers, region tests). What the exe CANNOT do is find the proxy
  by coordinates; it only knows it through the builder. The open risk is an exe-internal registry of builders keyed
  by coordinates (two builders on one key) - UNVERIFIED, test P1 / P4.
* `getPlotBuilder()` is not exported (commented out, `S\CvPlot.h:847`): the exe never asks a plot for its
  builder **[src]**.
* Could a proxy pointer come BACK into game code? Only if the exe maps a picked entity to its plot. Plot picking
  is most likely terrain based (`CvMap::pointToPlot` is exported, `.def:35`; `CvDLLEngineIFaceBase::pickPlot`,
  `S\CvDLLEngineIFaceBase.h:85`) **[infer]**. Insurance: normalise `pPlot = pPlot->visualHost()` at the exported
  entry points that take a `CvPlot*` from the exe (from `modmod_dll_probe_out.txt`: `CvGame::canHandleAction,
  canDoPing, cyclePlotUnits, getPlotUnit(s), getPlotHighlightColor, handleCity*Picked (4), selectAll,
  selectionListMove, startFlyoutMenu`, `CvSelectionGroup::canDoInterfaceModeAt, canMoveInto, canMoveOrAttackInto`,
  `CvUnit::atPlot, currCombatStrFloat, maxCombatStrFloat`, `CvEventReporter::plotPicked, gotoPlotSet`,
  `CvGameTextMgr::getPlotHelp`, `CyPlot::CyPlot(CvPlot*)`, `estimateDirection`, `CvPlot::shouldDisplayBridge`).

**Judgement.**
* DLL alone: yes (all calls exist today: `S\CvPlot.cpp:11757-11758`).
* 2 and 3 improvements: host + 1 or 2 proxies; each draws its own improvement with its own era / art style /
  KFM / worked-state art - nothing new to model for the drawing itself.
* Fog: proxies show the active team's REVEALED complementary (needs per-team revealed slots in the game state;
  ENGINE_MAP_CORE). Fog tint is per plot position **[infer]**, so the proxy's models should darken with the host -
  test P3.
* Paging / memory: proxies exist only while the host's FEATURE graphics are paged in (<= ~707 hosts with the live
  `PAGE_IN_DIST_FEATURES 15`), at most 2 per host -> <= ~1,400 extra builders, realistically far fewer (only
  plots with revealed complementaries). Object cost: one `CvPlot` + the constructor's arrays (`S\CvPlot.cpp:80-89`:
  2 x 3 shorts, 51 bools, 51 shorts; `MAX_TEAMS 51`, `S\CvDefines.h:91`) - well under 1 KB each, a few hundred
  KB in total; the real cost is the exe's builder + model instances (UNVERIFIED size; covered by the existing
  eviction). With paging switched OFF every viewport plot keeps its proxies: up to 2 x the plots with
  complementaries on a 21,600-plot map - the option text should say so.
* Art files: none for the drawing. Per complementary Type one LSystem production (to place it in its corner) and
  one goal ArtRef per era variant (an ArtRef without a NIF scalar uses the art define's NIF: the modmod's ancient
  nets ArtRef, `modmod_diffs\...CIV4PlotLSystem.xml.modmod.diff` lines 12-17 vs the art define line 14 of the
  ArtDefines diff) - roughly 15-40 XML lines per Type. Also add each proxied Type to the `!IMPROVEMENT_...` list of
  the generic production (`LSYS:16041-16044`) so the builder does not expand the whole 12x12 grid for nothing.
* Crash risk: medium, concentrated in two places - entity lifetime (destroy is `bSafeDelete=true`, possibly
  deferred: never free a proxy right after destroying its builder; pool proxies for the life of the map and reuse)
  and the unknown exe bookkeeping above. The modmod shipped this and reports in-game runs without crashes
  (Implementation.md 169-206) **[modmod]**, but nothing in its papers shows a picture of a proxy-drawn model (its
  only pictured case is the render-only nets).

### B2. Composite render-only improvements

**What it is.** The plot reports, for drawing only, a generated graphical-only Type meaning "this combination"
(the modmod: `IMPROVEMENT_FISHING_BOATS_ABOVE_REEF`, `modmod_diffs\...CIV4ImprovementInfos.xml.modmod.diff`
lines 162-170, chosen in `getVisibleImprovementState`), with its own model (merged .nif) or its own LSystem
composition (B3).

**Count** (`research\eng_gfx\combo_count.py`, output `combo_count_out.txt`; upper bound: land / water and terrain
lists only, ignoring hills, features, rivers, eras and the land-use marks):

| complementary set | primary + 1 | primary + 2 | total Types |
|---|---|---|---|
| version 0 (modmod's 23 Types, 18 families; 183 non-graphical primaries) | 1,742 | 7,543 | **9,285** |
| + 10 new land complementaries (Stage 2) | 3,422 | 30,833 | 34,255 |
| + 25 | 5,942 | 97,268 | 103,210 |
| + 40 | 8,462 | 201,503 | 209,965 |

Collapsing Types that share a model (15 distinct complementary NIFs, 69 distinct primary NIFs) still leaves
1,050 two-model and 7,350 three-model pictures before era / art-style variants.

**Files** (`model_survey.py table` -> `models_table.tsv`): the 301 live improvement Types (the census's 314 counts
entries; module merges collapse to 301 Types) use only 85 distinct art-define NIFs, 6.6 MB together, median 46.6 KB,
largest 620 KB; 192 Types carry a KFM (animated); one NIF is missing on disk (`IMPROVEMENT_FACTORY` ->
`German_Assembly_Plant.nif`). A merged pair or triple is ~100-160 KB; 9,285 composites ~1 GB before era variants
(mines 2 eras, windmill 2, forts ~10 era x art-style ArtRefs, `LSYS:15511-15700`). The modmod's single case already
needed 5 era files of 39-165 KB.

**Animated models.** A KFM names KF sequences whose controllers target node NAMES in the NIF. Two animated models
can in principle be merged (one root, renamed nodes, merged sequences; PyFFI ships a `kfm` reader,
`HZ\art3d\vendor\pyffi\formats\kfm`), but our pipeline has never written KF / KFM and writes static models only
(`HZ\art3d\README.md:305`); the worked / idle animation IDs (`iPlayAnimationID`, `bExtraAnimations`) would apply to
the whole merged model. Three NIF versions are in use and PyFFI cannot parse the 4.2.2.0 files
(`HZ\art3d\NIF_NOTES.md` section 1).

**Lazy generation** does not exist: improvement Types are fixed when the XML loads (the LSystem resolves its
`Improvement` attribute strings at load; per-player / per-area arrays are sized by `GC.getNumImprovementInfos()`),
so the DLL cannot add a Type when a combination first occurs **[infer]**. Every possible combination would have to
be generated beforehand, each one also a real `CvImprovementInfo` that every improvement loop walks.

**Judgement:** DLL alone yes; fog fine (the composite is chosen from revealed state); paging free (one builder);
crash risk low; cost combinatorial -> only for a few curated pairs where placement cannot fix an overlap (nets +
sea mill / tidal harness, maybe fort + watchtower). Not the general method.

### B3. LSystem / plot-builder composition

**What the modmod's 52 LSystem lines are** (`modmod_diffs\Assets__XML__Buildings__CIV4PlotLSystem.xml.modmod.diff`):
one new leaf `Leaf_Reef_Nets_4x4` with five era ArtRefs for the render-only Type (ancient / classical uses the art
define's NIF, the other four name `Nets_Above_Reef_<era>.nif` + `Nets.kfm`), and one production
`PLOT_ROOT -> Leaf_Reef_Nets_4x4` at `Translate 0,0`. That is B2 for one case; it does not compose two models.

**Can the LSystem compose existing models?** Yes, for ONE improvement Type: a production can send several nodes to
different `Translate` offsets (the farm: `Farm_4x4` + five `Leaf_Farm_1x1`), and a goal ArtRef can pull named
extra ArtRefs (`szExtra:art:...`, `LSYS:13850`, extras have only Era / ArtStyle filters, `LSYS:11848-11878`). So a
composite Type could draw "mine centre + turbine NE + watchtower NW" from the three existing NIFs with no merged
file. But the LSystem's only selectors are the plot's ONE improvement, ONE bonus, era, art style, rotation and
scalars (`lsys_survey_out.txt` attribute census) - it cannot see a second improvement. So composition still needs
one Type per combination (B2's table), only without new NIFs: ~80 XML lines per combination -> ~750,000 lines and
+9,285 `CvImprovementInfo` objects for version 0. Same verdict as B2: good for curated exceptions.

**What the LSystem IS good for here:** placing each complementary in its corner (one production per Type, B1) and
drawing solar as a band of small terrain-following pieces (section C).

### B4. Attached effects and feature-like dummies

What the DLL can ask the engine to place at a plot (`S\CvDLL*IFaceBase.h`):

| call | what | usable for a permanent model? |
|---|---|---|
| `CvDLLFeatureIFaceBase::createFeature + init(f, 0, 0, eFeatureType, pPlot)` (`CvDLLSymbolIFaceBase.h:40-41`) | a feature entity of ANY feature type at a REAL plot; the DLL holds the pointer, can `Hide`, `destroy` | yes, static models (the reef lighthouse is exactly this). Needs one graphical-only FeatureInfo + FeatureArtInfo per complementary model; no KFM (FeatureArtInfo has none), no era / art-style choice, centre placement only (offset baked into the NIF); the exe reads `getFeatureVariety()` of the plot (exported) - a dummy feature needs at least as many varieties as the plot's real feature or it may index past its art (`getFeatureVariety` asserts the bound, `S\CvPlot.cpp:5827-5832`) **[infer]**; whether the exe tolerates two feature entities on one plot (tree cutting, tile art `RebuildTileArt`) is UNVERIFIED |
| `CvDLLFeatureIFaceBase::addDummyModel(feature, dummyTag, modelTag)`, `setDummyVisibility`, `setDummyTexture` (`CvDLLSymbolIFaceBase.h:43-47`; `CvPlot::addFeatureDummyModel` 7098-7105) | attach a model at a named dummy node of the plot's FEATURE model | only on plots that have a feature model with dummy nodes; every live FeatureArtInfo has `<FeatureDummyNodes/>` empty (`CIV4ArtDefines_Feature.xml:111` ff.); semantics of `modelTag` UNVERIFIED -> no |
| `CvDLLEngineIFaceBase::addLandmark(plot, caption)` (line 79) | a text sign | no model |
| `CvDLLEngineIFaceBase::TriggerEffect(iEffect, point, rotation)` (line 81) | a one-shot effect, no handle returned | cannot be removed or re-shown under fog -> no |
| `CvDLLFlagEntityIFaceBase::create(ePlayer)` / `setPlot` | the unit flag | no |
| `CvDLLEntityIFaceBase::createUnitEntity(CvUnit*)` | needs a real `CvUnit` | a dummy immobile unit is a game object (stacks, AI, hover, combat) -> no |
| `CvDLLSymbolIFaceBase` symbols | yield icons by `SymbolTypes` | billboards, no 3D model -> no |

**Judgement:** the extra feature entity is the only real alternative. It passes the REAL plot to the exe (no proxy
object at all) - its strength; it loses animation, eras and art styles and adds FeatureInfos. **Fall-back** for
static complementaries if proxies fail.

### B5. Anything better?

* **Proxy point offset instead of LSystem productions.** `getPointX/getPointY/getPoint` are exported and compute
  the plot's world point in the DLL (`S\CvPlot.cpp:549-591`; the debug text "exe wants the X point for plot" shows
  the exe calls them). If the exe places a builder at its plot's `getPoint()`, a proxy returning host point + slot
  offset moves ALL its models into the corner with zero XML (and `getPoint` would even give the corner's own
  ground height via `GetHeightmapZ`). UNVERIFIED which entity uses it -> test P8; if it works it replaces the
  per-Type LSystem productions for fallback-drawn models. I still recommend explicit LSystem productions as the
  default (visible in XML, no reliance on exe internals).
* **Family home corners instead of slot variants.** Placement by FAMILY (power family always NE, signal family
  always NW, ground covers always in the U band) needs no "slot 1 / slot 2" render variants: the corner is a
  property of the Type's own production. Only a family pair that shares a home needs an alternate placement: one
  extra graphical-only Type per affected complementary, chosen by the proxy (at most one per complementary Type,
  never combinatorial).
* Nothing else in the interfaces gives a DLL-owned, removable, animated model at a plot except a plot builder.

## C. Model layout

Measured with `HZ\art3d\nifkit.load` on copies extracted read-only into `research\eng_gfx\models\`
(`model_survey.py bounds` -> `models_bounds.txt`). World units after the art define's `fScale`; plot = 180, centre
= 0, +x east, +y north (away from the camera). "Above z3" = geometry higher than 3 units (drops ground plates and
shadow decals) = the visible footprint.

| model (Type) | fScale | above-z3 footprint x / y | height | verdict |
|---|---|---|---|---|
| WindMill.nif (WINDMILL, LSystem) | 0.66 | -14..20 / -22..11 | 42 | corner as is; its LSystem ArtRef (`LSYS:15942-15949`) has no `<Scale>` - whether 0.66 or 1.0 applies there is UNVERIFIED |
| windmill_mod.nif (MODERN_WINDMILL) | 1.30 | -42..30 / -30..17 | 126 | corner as is (blades overhang slightly) |
| windmill_mod.nif (SEA_MILL) | 0.75 | -24..17 / -18..10 | 73 | water corner as is |
| wooden_tower.blend.nif (WOODEN_WATCHTOWER) | 2.00 | -12..12 / -12..13 | 85 | corner as is |
| watchtower_eu.blend.nif (STONE / STEEL_WATCHTOWER) | 1.20 | -16..17 / -16..17 | 110 | corner as is |
| Radar.nif (RADAR_TOWER) | 0.60 | -43..43 / -18..19 | 81 | wide dish row: corner at scale ~0.45 |
| RadioTower.nif (RADIO_TOWER) | 1.50 | -17..3 / -29..-8 | 66 | authored OFF-centre (SW); translate must compensate |
| OilWell.nif (GROUNDWATER_WELL) | 1.00 | 38..88 / 39..90 | 48 | authored IN the NE corner already; collides with the power home -> move to SE with a translate |
| soltown.nif (SOLAR_PANELS, also colony / space / Mercury arrays) | 1.00 | -63..64 / -35..36 | 32 | a centred block of buildings: CANNOT share -> new solar pieces |
| WaterMill.nif (WATERMILL) | 1.00 | -55..13 / -35..45 (+ GROUND plate) | 38 | ground plate: needs a re-arranged corner / river-edge model |
| HydroPlant/watermill.nif (HYDRO_DAM) | 1.20 | -57..120 / -42..54 (+ GROUND) | 42 | spills 30 units into the east neighbour: needs a new model |
| ForestPreserve.nif (ARCHEOLOGICAL_SITE, FOSSIL_DIG_SITE) | 1.00 | -64..59 / -58..75 (+ ground plane, fence) | 35 | plot-filling: needs a compact dig model |
| Tidal.nif (TIDAL_HARNESS) | 1.00 | -71..35 / -44..63 | 15 | half the water plot, overlaps the nets: needs an edge model |
| condenser.nif (VERTICAL_FARM art define) | 0.15 | -35..38 / -34..30 | 49 | centre; but the LSystem draws farm fields for it (A1.8) - look in the game |
| Mine.nif (MINE, SHAFT_MINE ancient-industrial) | 1.00 | -65..55 / -76..52 | 26 | primary centre; its heaps reach the corners' inner edges |
| Mine_Modern.nif | 1.00 | -49..33 / -46..25 | 22 | primary centre |
| coremine.nif (CORE_MINE) | 1.20 | -38..44 / -42..38 | 32 | primary centre |
| eu_med_fort.nif (FORT art define) | 0.50 | -17..14 / -13..18 | 20 | primary centre (LSystem fort pieces vary by era / style, scale 0.35-0.85) |
| Town.nif (TOWN fallback) | 1.00 | -28..36 / -25..27 | 75 | towns are really drawn as LSystem houses over the whole 12x12 grid |
| Pasture.nif | 1.00 | -27..81 / -54..69 (ground 180 x 180) | 32 | plot-filling primary |
| Nets.nif (FISHING_BOATS) | 1.00 | -72..67 / -85..51 | 38 | plot-filling water primary |
| crops (farm fields) | LSystem 0.5 | ground pieces over the 12x12 grid | 0 | ground cover: anything can stand in it |

Other measured models (cottage, quarry, workshop, lumbermill, plantation, bunker, geothermal, fort LSystem piece) are
in `models_bounds.txt`. Not measured: `SquadronDefense.nif` (aquatic anti-air), `StarFortress.nif` (aquatic
forcefield, 511 KB).

**Placement rule (proposal).** The LSystem grid is 12 x 12 cells of 15 units **[infer, A1.8]**; think of nine
4x4-cell squares of 60 x 60 units:

```
          north (back, away from the camera)
     +--------+--------+--------+
     |  NW    |   N    |  NE    |    NW = signal family home (watchtowers, radio, radar, masts, weather station)
     | TALL-2 | ground |  TALL-1|    NE = power family home (windmill, turbine, airborne wind, sea mill, well alt.)
     +--------+--------+--------+
     |   W    |   C    |   E    |    C  = primary (unchanged: today's productions)
     | ground |PRIMARY | ground |
     +--------+--------+--------+
     |  SW    |   S    |  SE    |    W-SW-S-SE-E (+ N if no tall item) = GROUND band (solar, rectenna, hedgerows,
     | ground | ground | ground |      irrigation works, floating solar, kelp, artificial reef)
     +--------+--------+--------+
          south (front, toward the camera)
```

1. Primary keeps the centre and its present LSystem (bonus pieces keep spreading over the grid as today).
2. Every complementary Type is classed TALL (vertical, small footprint) or GROUND (flat cover). TALL Types get a
   home corner by family: NE for power, NW for signal; tall things stand at the BACK so they never hide the
   primary from the game camera (it looks north). Production: `PLOT_ROOT -> Leaf_Layer_NE_4x4` at
   `Translate 4,4` (NW: `-4,4`) - 60 units from the centre; the proof run fixes the exact value.
3. Scale: a TALL model's footprint must fit 60 x 60 (all towers and mills above do); height up to ~125 is fine
   (turbine 126, stone watchtower 110).
4. A pair from the same home (rare: e.g. well + turbine both NE) -> the second one takes its family's alternate
   corner through one extra graphical-only Type (B5), chosen by the proxy.
5. GROUND Types are not one big model but 5-6 LSystem pieces of 60 x 60 (or 2x4-cell rows) on the band, each
   with `bForceGround:1` / contour geometry (as the crop pieces, `LSYS:38-94`) so they follow hills and coasts, and
   `RegionTest 1` so roads and rivers cut them. One big flat array would show as a square slab on uneven ground
   (**[game]**, `HZ\art3d\README.md:62-75`, round 6 pictures).
6. Plot-filling primaries (towns, pastures, nets): TALL items in the back corners will stand among the houses /
   fences - accept, or give the few TALL Types a "compact" alternate (same mechanism as 4) if the pictures say so.

**Solar - the hard case.** "Blanketed with panels, still showing a mine or a vertical farm":
* Solar is GROUND: the proxy draws the band W-SW-S-SE-E (+ N when no TALL item is present) with panel-array pieces;
  the centre square stays free, so the mine / vertical farm / town core is seen through the middle. The band covers
  5 of 9 squares = 56 % of the plot (6 of 9 = 67 % with N), which reads as "blanketed" from the camera's southern
  view where the front band is nearest.
* The live Mine.nif heaps reach 65-76 units from the centre (table) and will touch the inner edge of the band; panel
  pieces should therefore keep a 10-15 unit gap toward the centre (pieces of ~45 x 60 placed toward the outer edge).
* Art: per rung 2-3 static pieces (a 4x4-cell array, a 4x2-cell row, a 2x2 cluster), 200-600 triangles, one 256
  texture each, posts and gaps between rows, no ground plate (`HZ\art3d\README.md` rules). Rung 1 flat-plate PV,
  rung 2 tracker rows, rung 3 bifacial / tandem rows - three looks, ~9 small NIFs; well within what `art3d` does.
* Solar over a town ("rooftop solar"): the band would cut through houses; the proxy can choose a compact
  graphical-only variant (small panel clusters in the gaps) when the primary is a town-like Type - one extra Type
  per rung (3 in all).
* The space solar arrays (Colony Solar Array on lunar / Martian mines, Space Solar Array, Solar Concentrator,
  Mercury Solar Array) all use the same `soltown.nif` today (`models_table.tsv`): the same pieces, re-textured for
  regolith, serve them.

## D. Recommendation and proof plan

**Recommendation:** proxy plots (B1) with per-Type LSystem placement by family home (C), solar as an LSystem band of
small pieces; feature-entity dummies (B4) and a few curated composites (B2/B3) only as fall-backs / exceptions.

**Smallest experiment** (needs one DLL build and the bench: Stage 3, after round 9's session closes):

Build `rebuilt8-gfxprobe` = rebuilt7g + only the drawing part:
1. Proxy support in `CvPlot` (two slots, pooled objects, members appended at the end, the hooks of B1).
2. A debug-only setter, e.g. `CyPlot.setDebugVisualLayer(iSlot, iImprovement)` (and a mode switch for test P8),
   that makes slot `iSlot` show `iImprovement` with NO game-rule effect (the full rules come from ENGINE_MAP_CORE).
3. A test copy of `LSYS` (bench staging only) with two productions: `IMPROVEMENT_STONE_WATCHTOWER -> NW 4x4 leaf at
   (-4,4)`, `IMPROVEMENT_MODERN_WINDMILL -> NE 4x4 leaf at (4,4)`, both added to the generic production's `!` list,
   and `bEnableLogging:1` (`LSYS:26`) so `Logs\LSystem.log` records every expansion.

Scenario (a WorldBuilder save; seven plots in a row, a unit of the active player beside them):
* (a) Farm + watchtower proxy - (b) Mine (atomic era owner) + turbine + watchtower (two proxies) - (c) Town + turbine
  - (d) forest, no primary + watchtower (host has no builder of its own) - (e) Fishing Boats + Sea Mill proxy -
  (f) Farm + windmill proxy in point-offset mode (P8) - (g) fall-back probe: a second feature entity of a
  graphical-only dummy feature showing the watchtower NIF on a grassland plot.

Steps and pictures (default zoom and one step closer, `bench.py ... ctl:wake=1 ctl:front=1`, memory
`mouse-input-allowed`):
* P1 all seven drawn where intended; hover each plot (plot help = host's text; no Python error).
* P2 animations: windmill / turbine KFM turn in proxies.
* P3 fog: move the unit away; models stay (revealed memory) and darken like the host; remove the watchtower in
  WorldBuilder while fogged -> it stays until seen again.
* P4 paging: scroll > 15 plots away and back ten times; models reappear; no crash; working set does not climb.
* P5 save and load: proxies not saved, rebuilt after load.
* P6 era: change the owner's era (cheat) -> mine and windmill swap to their era ArtRefs in host and proxy.
* P7 click / right-click / select a unit on (b) and (c); move a unit onto (b); the selection and flyout name the real
  plot (log the plot pointer in the debug DLL: never a proxy).
* P8 point offset: on (f) the whole windmill moves to the offset - yes or no decides B5's shortcut.
* Read `LSystem.log` for the LSystem unit size (Translate 4,4 -> 60 units?) and expansion counts.

**Pass:** P1-P7 clean. **Fall-back** if proxies crash or do not draw: (g) decides whether extra feature entities
work; then static complementaries go through dummy features with corner-offset NIFs (animated ones lose their
animation), and the most common pairs get curated LSystem composites (B3) with existing NIFs.

## E. Risks (ranked) and open questions

1. **Exe bookkeeping keyed by plot coordinates** (a second builder at the same x / y overwrites or confuses an exe
   table) - UNVERIFIED; the modmod's shipped DLL is the only evidence that it is fine. Test P1, P4.
2. **Entity lifetime**: `destroy(..., bSafeDelete=true)` may defer; a proxy freed while the exe still holds its
   pointer crashes later. Mitigation: proxies pooled for the map's life, builder destroyed first, objects only
   reused, freed at map `uninit` exactly like plots are today (`S\CvPlot.cpp:148-157`).
3. **A proxy pointer reaching game code** through picking / flyout / plot help. Mitigation: `visualHost()`
   normalisation at the exported entry points listed in B1 + an assert; P7.
4. **Memory without paging**: up to 2 extra builders per plot with complementaries when the BUG paging option is
   off. Mitigation: say so in the option help; optionally keep proxies only within `PAGE_IN_DIST_FEATURES` even
   with paging off.
5. **Visual clutter / clipping** in plot-filling primaries (towns, pastures, nets) and with bonus pieces. Pictures
   in P1; compact alternates where needed.
6. **Rebuild cost**: every rebuild of a host now rebuilds up to three LSystems (era change dirties all owned improved
   plots at once, `S\CvPlayer.cpp:12619-12626`) - a one-time hitch per era; per-frame cost is the exe's. Keep the
   proxied Types out of the generic `Node_12x12` production.
7. **Game option off**: complementary Types become primary again but keep their corner productions -> drawn
   off-centre. Cosmetic; accept or add centred alternates.
8. **Class layout**: new `CvPlot` members must be appended (modmod precaution); never reorder.

**Open questions for the coordinator (my recommendation in brackets):**
1. Adopt proxy plots as the drawing method for `rebuilt8`, gated by the gfxprobe run before the rules engine is
   finished? [yes - the probe needs no game rules and can run first in Stage 3]
2. Adopt the family-home layout (TALL NE / NW at the back, GROUND as the front U band)? [yes; Stage 2 classifies
   every complementary Type TALL or GROUND and gives each family its home]
3. Solar as LSystem panel pieces (about 9 new small static NIFs for three rungs + 3 rooftop variants)? [yes]
4. New / re-arranged models for archaeological + fossil sites, watermill, hydro dam, tidal harness; radar at
   ~0.45? [yes; 5-6 models for art3d]
5. Allow curated composite Types for a few water pairs (nets + sea mill / tidal) if P1 shows overlap? [yes, at most
   a handful]
6. Use the proxy point offset (P8) if it works? [keep LSystem productions as the default; the offset is a shortcut
   for fallback-drawn models only]
7. Fog: complementary improvements need per-team revealed memory like `m_aeRevealedImprovementType`
   (`S\CvPlot.h:1032`) - confirm with ENGINE_MAP_CORE [yes, required for proxies to draw the remembered state].

## Files

`HZ\content\r10\research\eng_gfx\` (scripts read only, run with `python -I`):
* `lsys_survey.py` -> `lsys_survey_out.txt` - LSystem attribute census, PLOT_ROOT productions, improvements per leaf.
* `modmod_dll_probe.py` -> `modmod_dll_probe_out.txt` - export tables of the modmod DLL vs ours (read as data via
  `HZ\engine\pecompare.py`'s PE reader) and its strings of interest.
* `rtti_probe.py` -> `rtti_probe_out.txt` - RTTI class names and plot / improvement strings only in the modmod DLL.
* `model_survey.py` -> `models_table.tsv` (`table`: every live improvement's art, NIF, where found, size, KFM,
  LSystem, modmod layer flag) and `models_bounds.txt` + `models\<key>\*.nif` (`bounds`: read-only copies of 35
  models and their world bounds).
* `combo_count.py` -> `combo_count_out.txt` - composite Type counts (section B2).
* `exported_plot_funcs.py` -> `exported_plot_funcs_out.txt` - every exported `CvPlot` function, its definition line
  and the fields it reads.
