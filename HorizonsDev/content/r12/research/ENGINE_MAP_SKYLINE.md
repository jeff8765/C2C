# Round 12 "Worldwright" - ENGINE_MAP_SKYLINE: wonder models in cities (Act II) and the art of Act I

Stage 1 research paper (agent `r12-eng-skyline`, 2026-12-01). Read only: nothing under `<mod>\Assets`, `HZ\engine`,
`HZ\tools`, `HZ\art3d`, `HZ\bench` was written; no game, no bench, no model built. Helper scripts and their outputs are
in `R12\research\_work_skyline\` (list at the end).

Notation: `S\` = `HZ\engine\c2c\Sources\` (the `rebuilt14` tree). `CLS` = `<mod>\Assets\XML\Buildings\Civ4CityLSystem.xml`.
`DM` = `<mod>\Assets\XML\Misc\CIV4DetailManager.xml`. Evidence classes as in round 10: **[src]** read in our DLL
source / XML / Python; **[game]** seen in the real game by an earlier round (paper named); **[infer]** my conclusion,
no direct proof; **UNVERIFIED** = only the game can tell (the probe is named).

## 0. Summary

* **Mechanism (all [src] except the layout itself):** a building gets a model in its city when its art define names
  a real NIF with a scale other than 0 and an `LSystem` value that some leaf of `CLS` accepts. The DLL drops every
  building whose art define has scale 0 or NIF `Art/Empty.nif` at load time (`CvBuildingInfo::setNotShowInCity`),
  then each time the city layout is dirty hands the exe a list sorted by `fVisibilityPriority` (ties: higher building
  index first), cut to `0.7 x (10 + 2 x int(pop^1.05))` entries (`CvCity::getVisibleBuildings`). The exe places them
  on the lots of `CLS` (a 16 x 16 grid, four 8 x 2 side strips and a ring of 16 overflow lots). For a pack wonder
  this needs **no LSystem edit and no DLL change**: the generic ArtRefs `building:LSYSTEM_2x2 / 3x3 / 4x4` already
  draw "the art define's own NIF" in the leaf of that size.
* **The pack today:** all 2,292 Horizons building art defines (715 World Wonders among them) say `<LSystem/>`,
  `<NIF/>`, `fScale 0` (generator `HZ\art\build_art.py` lines 1361-1367), so all are filtered out before the exe sees
  them - confirmed: no pack wonder can be drawn. C2C itself draws 210 of its 1,053 World Wonders and 265 of 4,195
  ordinary buildings; the rest are `Art/Empty.nif` / scale 0.
* **Size:** buildings are drawn at NIF units x `fScale` x `CITY_BUILDING_SCALE` 0.25 (`DM`). From `CITY_LAYOUT_SIZE`
  0.8 and the round-10 measurement of the plot LSystem, one city-LSystem unit is about 18 world units [infer]: a
  3 x 3 lot is about 54 units (0.3 plot), a 4 x 4 lot about 72. The stock wonders agree (Great Pyramid 297 x 0.25 =
  74 on a 4 x 4 lot). A wonder on the map is therefore SMALL - about 40-70 pixels at the default zoom - so silhouette
  and colour are everything; detail is wasted.
* **Limits:** the lots, not the DLL list, are the binding cap in big cities: the layout can hold on the order of
  20-40 large (3 x 3 / 4 x 4) models per city (my count of the productions; what the exe does with the rest is
  UNVERIFIED). Memory per model about 0.1-0.3 MB (NIF 10-90 KB + one 256 texture 44-88 KB), loaded only while drawn:
  80 models cost at most ~20 MB, nothing until a city shows them.
* **Running save:** art defines and `fVisibilityPriority` are not part of the asset checksum ([src]) - a model added
  to an EXISTING wonder shows in the player's running game after a restart of the program, with no new game and no
  recalculation popup. Wonders the player has already built light up at once. This makes early-era models the best
  value of the round.
* **Kit:** `art3d` plus round 8 / 10's building helpers (`scenes\_r8_gfx_improvements_common.py`: atlas + builder +
  house / wall / box / cone / post / tank tower; `_r10e_common.py`) already wrote 30 small static building-like models
  (90-1,424 triangles, one 128-256 texture) that load and draw in the game. A wonder is the same kind of object.
* **Proposal:** probe 3 models (Step Pyramid of Djoser 4 x 4, Stelae of Aksum 2 x 2, Pantheon of Rome 3 x 3) on a test
  stage with one bench scenario; then 40-60 of the 80 candidates (`skyline_candidates.tsv`) in waves of about 15,
  roughly 0.5-1 agent-hour and 0.06-0.18 MB each.

## A. The mechanism

### A1. From building to drawn model - the chain in our source

1. **Art define** (`CIV4ArtDefines_Building.xml`, module copies `*_CIV4ArtDefines_Building.xml`) [src]: read by
   `CvArtInfoBuilding::read` (`S\CvInfos.cpp:19785-19796`): `LSystem` (string), `bAnimated`, plus the scalable-asset
   fields `NIF`, `KFM` (`CvArtInfoAsset::read`, 19424-19440), `fScale`, `fInterfaceScale`, `Button`.
   `getLSystemName()` is `DllExport` (`S\CvInfos.h:6015`) - the exe reads it.
   Art infos are loaded once at program start (`CvXMLLoadUtility::SetGlobalArtDefines`, `S\CvXMLLoadUtilitySet.cpp:
   603-620`). A module entry with the same `Type` REPLACES the earlier one wholly (`LoadGlobalClassInfo`, 1631-1644:
   the new object takes the slot; `CvArtInfoBuilding::copyNonDefaults` is empty, 19798-19801, "for Art files we
   stick to FULL XML definitions"). An unknown tag falls back to the art info `ERROR` (`S\CvArtFileMgr.cpp:43-58`).
2. **The filter at load** [src]: `CvBuildingInfo::setNotShowInCity()` (`S\CvBuildingInfo.cpp:4284-4287`, called at
   read 2027 and after class copy 3292):
   `m_bNotShowInCity = (ArtDefineTag == "" || art->getScale() == 0.0 || stricmp(art->getNIF(), "Art/empty.nif") == 0)`.
   Case-insensitive, but the exact path text: `Art\Empty.nif` with a backslash would pass the filter and reach the exe.
3. **The list per city** [src]: `CvCity::getVisibleBuildings` (`S\CvCity.cpp:17990-18074`, `DllExport`, header
   comment `S\CvCity.h:1186`: "called whenever CvCity::setLayoutDirty() is called"):
   * nothing unless the city plot's CITY graphics are paged in (`plot()->isGraphicsVisible(ECvPlotGraphics::CITY)`,
     17993);
   * every building the city has (`getHasBuildings()`), minus `getNotShowInCity()` (18007), filtered by the define
     `SHOW_BUILDINGS_LEVEL` = 131 = wonders + defences + other, i.e. everything (`<mod>\Assets\XML\
     A_New_Dawn_GlobalDefines.xml:250-258`; flags 17985-17988; "wonder" = `isLimitedWonder`: world, team or national,
     `S\CvGameCoreUtils.cpp:365-368`);
   * sorted by `fVisibilityPriority` descending, ties broken by the HIGHER building index first
     (`VisibleBuildingComparator`, 17967-17983);
   * cut: `total = 10 + 2 x int(pop ^ GAME_CITY_SIZE_EXP_MODIFIER 1.05)` (method `METHOD_EXPONENTIAL`), uniques
     `<= int(GAME_CITY_SIZE_MAX_PERCENT_UNIQUE 0.7 x total)`, generics `= total - uniques + getCitySizeBoost()`
     (18038-18066; defines `<mod>\Assets\XML\GlobalDefines.xml:1103-1131`).
   * Worked out: population 3 -> 11 unique slots, 5 -> 14, 10 -> 22, 20 -> 39, 50 -> 91, 100 -> 182.
4. **When the list is asked for** [src]: `CvCity::setLayoutDirty(true)` (10512) is called by `processBuilding`
   (5215: every building added or removed), `setPopulation` (6969), `setupGraphical` (981: city graphics created,
   e.g. after a load), `setCitySizeBoost` (10314), wall overrides (10489, 16103), and for all cities of a player by
   `CvPlayer::setCurrentEra` (12641), `changeCiv` (1687), `setColor` (27463); plot graphics refresh dirties the city
   too (`S\CvPlot.cpp:416, 468`). The flag is not saved (16850): a loaded game rebuilds every layout. The exe polls
   `isLayoutDirty` (exported, `S\CvCity.h:837-838`), calls `getVisibleBuildings` and `getBuildingVisibilityPriority`
   (exported, `S\CvCity.h:300`; body 5344-5347) [src for the exports; what the exe does with the priority beyond the
   order of the list is UNVERIFIED].
5. **The layout** (`CLS`, read by the exe; [src] for the XML, the algorithm is exe behaviour):
   * `CITY_ROOT` -> `Node_16x16` + four `Node_8x2` strips at (+-9, 0) / (0, +-9) + `Emergency_Overflow` (`CLS:9689-9708`).
     `Node_16x16` has three alternative subdivisions into 6x6 / 6x5 / 5x6 / 5x5 / 6x2 / 3x2 / 2x2 nodes; those split
     further down to the leaves `Leaf_1x1 ... Leaf_4x4` (71 productions; `_work_skyline\prods_out.txt`).
   * `Emergency_Overflow` (`bGoalOnly`, priority boost -10000 = "explore this node ABSOLUTELY LAST",
     `CLS:9157-9170, 9718-9783`): 16 `EONode` 4 x 4 lots on a ring at distance 10 (up to (+-10, +-10)), each becoming one
     leaf of 4x4 / 3x3 / 3x2 / 2x2 / 2x1.
   * Leaves list `building:LSYSTEM_<name>` ArtRefs (`_work_skyline\city_lsys_survey_out.txt`): 62 distinct names. The
     GENERIC ones `LSYSTEM_1x1, 1x2, 1x3, 2x1, 2x2, 2x2_NO_ROTATE, 2x3, 2x4, 3x1, 3x2, 3x3, 4x2, 4x4` carry no `szNIF`
     and no Era / ArtStyle, only `<Scale>1.0</Scale>` (e.g. `CLS:9153-9155` for 4x4): they draw the art define's own
     NIF. NAMED ones (`LSYSTEM_PALACE`, `GREAT_PALACE`, `UNIVERSITY`, `SCOTLAND_YARD` ...) pick a `szNIF` by `Era` and
     `ArtStyle` (e.g. the palace rows `CLS:8691-8706`): that is how C2C gives a building per-era / per-culture looks.
   * Special layouts in the 1 x 1 node `BuildingsUsingCustomLayoutEngines` (`CLS:9171` ff.): walls
     (`szBuilder:WallBuilder`, post + wall NIFs), `GREAT_WALL` (`GreatWallBuilder`), aqueduct (`AqueductBuilder`),
     `ARCOLOGY` (city centre), `RIVER` (`szSpecialLayout:CityRiver`), `WATER` / `LIGHTHOUSE` / `HARBOR`
     (`szSpecialLayout:Water`, `bNoWaterTest`; `CLS:9267-9335`) and `COAST` (`szSpecialLayout:Coast` with a cost
     aligner, 9600 ff.) - water wonders such as the Great Lighthouse and the Colossus stand in the water this way.
   * An art define LSystem value that no leaf lists is never placed: `BUILDING_SNOWCASTLE_OF_KEMI` says `LSYSTEM_3x4`,
     which `CLS` does not have (the only such case; [src] for the mismatch, "never drawn" is UNVERIFIED).
6. **Size and units** [src values, infer the arithmetic]: `DM` `CITY_BUILDING_SCALE` 0.25 ("the actual size of a
   building is this value multiplied by CITY_SCALE", `DM:143-146`), `CITY_LAYOUT_SIZE` 0.8 ("how big a city is, in terms
   of numbers of plots", 82-85), `PLOT_LAYOUT_SIZE` 0.5 (182-184), `CITY_TWIST` -0.785 (the whole city layout is
   turned 45 degrees, 76-80). Round 10 measured the PLOT LSystem at 15 world units per unit for a 12-unit grid
   (`content\r10\ENGINE_PROBE_RUN.md` section 0) = one plot = `PLOT_LAYOUT_SIZE` 0.5 read as a half-width. Read the
   same way, the city's 16 units span 2 x 0.8 = 1.6 plots = 288 units: **18 world units per city-LSystem unit**.
   A drawn model is NIF units x `fScale` x 0.25 (x the ArtRef `Scale`, 1.0 for the generic refs). Stock check (my
   measurements, `_work_skyline\measure_wonders_out.txt`): Great Pyramid 4 x 4 (72 units): 297 x 3.03-scaled units ->
   74; Stonehenge 3 x 3 (54): 159 -> 40; Taj Mahal 3 x 3: 196-224 -> 49-56; Hagia Sophia 3 x 3: 163-205 -> 41-51;
   Eiffel Tower 2 x 2 (36): 153-202 -> 38-50 across and 226 -> 57 high; Statue of Liberty 3 x 3: 232 -> 58 high. So
   models fill their lot and may overhang it by a third. UNVERIFIED in the game (probe step S3 measures it).
7. **Era and culture**: generic ArtRefs have no Era / ArtStyle attribute, so a pack wonder drawn through
   `LSYSTEM_3x3` looks the same in every era and civilization - right for a unique wonder. A per-era look would need
   a NAMED LSystem value and new rows in `CLS` (a core file, no module mechanism; round 10's long-attribute crash,
   decision 40 / `ENGINE_RC3_RUN.md`, shows what a careless LSystem edit costs) - not proposed.

### A2. What C2C does with it (census)

`_work_skyline\art_census.py` joins every loaded building (core + the 8 loaded modules of
`Assets\Modules\MLF_CIV4ModularLoadingControls.xml`; `zWIP` and `P2K_Multimaps_Test` are not loaded) with its art
define after module replacement, and finds each NIF (mod FPKs, BtS / Warlords / vanilla loose art, vanilla
`Art0.FPK`). Output `art_census_out.txt`, one row per building in `art_census.tsv`.

| kind | origin | drawn (real NIF, scale > 0) | not drawn |
|---|---|---|---|
| World Wonder (`iMaxGlobalInstances 1`) | C2C | **210** | 843 |
| World Wonder | Horizons | **0** | 715 |
| National Wonder | C2C | 31 | 249 |
| National Wonder | Horizons | 0 | 185 |
| other building | C2C | 265 | 3,930 |
| other building | Horizons | 0 | 1,392 |

* Not-drawn art defines: 5,087 with an empty NIF and scale 0, 2,206 with `Art/Empty.nif` (both spellings) and scale 0.
* Drawn NIFs: 272 from the mod's FPKs, 133 vanilla `Art0.FPK`, 63 BtS loose, 37 Warlords loose, 1 missing on disk
  (`BUILDING_BANK_OF_CHINA_TOWER` -> `Art/Structures/Buildings/BOC Tower.nif`, a C2C fault, the exe presumably
  shows nothing or the error art - UNVERIFIED). The 209 drawn World-Wonder NIFs: median 31 KB, largest 484 KB,
  10.4 MB together.
* LSystem values of the 210 drawn C2C World Wonders: 2x2 72, 3x3 55, 4x4 17, 3x2 15, 2x4 10, 4x2 9, 1x1 6, COAST 5,
  2x1 / 2x3 4 each, 1x2 / 3x1 3 each, WATER / CASTLE 2 each, AQUEDUCT / GREAT_WALL / 3x4 1 each.
* `fVisibilityPriority` (BuildingInfo tag, default 0.0, `S\CvBuildingInfo.cpp:148, 2198`): drawn C2C wonders 1
  (156), 100 (48: the famous ones - Great Pyramid, Sphinx, Erechtheum, Pyramids of the Sun / Moon, Flavian
  Amphitheatre ...), 10, 2, one 10,240,000. Horizons wonders: 1 (691) or unset = 0 (24).

Five typical C2C entries (art define fields / `fVisibilityPriority`; my measurement of the model):

| building | LSystem | NIF | fScale | priority | model |
|---|---|---|---|---|---|
| `BUILDING_THE_GREAT_PYRAMID` | `LSYSTEM_4x4` | `Art/Structures/Buildings/Pyramid/Pyramid.nif` (vanilla) | 3.03 | 100 | 118 tris, 2 textures 16 KB |
| `BUILDING_THE_GREAT_LIGHTHOUSE` | `LSYSTEM_WATER` | `.../GreatLighthouse/GreatLighthouse.nif` (vanilla) | 2.2 | 1 | 260 tris |
| `BUILDING_THE_ORACLE` | `LSYSTEM_1x1` | `.../Oracle/Oracle.nif` (vanilla) | 2.43 | 1 | 254 tris |
| `BUILDING_AACHEN_CATHEDRAL` | `LSYSTEM_3x3` | `.../aachen/Aachen08.nif` (C2C FPK) | 0.6 (interface 0.3) | 1 | not measured |
| `BUILDING_10000_YEAR_CLOCK` | `LSYSTEM_1x1` | `Art/Empty.nif` | 0 | 1 | not drawn (the C2C majority) |

### A3. What the pack's wonders say today

* `Assets\Modules\Horizons\Horizons_CIV4ArtDefines_Building.xml`: 2,292 `BuildingArtInfo`, every one
  `<LSystem/> <bAnimated>0 <fScale>0 <fInterfaceScale>0 <NIF/> <KFM/>` + a painted `Button`. Header: "generated by
  build_art.py - do not edit by hand". Generator: `HZ\art\build_art.py:1361-1367` (one template for every building).
  -> `setNotShowInCity` is true for all of them; the exe never hears of a pack building.
* The splash paintings are separate (`Horizons_CIV4ArtDefines_Movie.xml`, `Art/Movies/Horizons/<stem>.dds`; masters
  `HZ\art\prod\splash\<stem>.png`, 1,002 files) and shown by `CvWonderMovieScreen.py` as a DDS - unaffected by a model.
* To give a pack wonder a model, the art define needs: `LSystem` = a generic size (`LSYSTEM_2x2`, `3x3`, `4x4`;
  `LSYSTEM_COAST` / `WATER` for a harbour wonder), `NIF` = the new model's path, `fScale` > 0, `KFM` empty and
  `bAnimated 0` (static models - the round-10 rule "ArtRef has a KFM iff the art define has one" is met trivially:
  the generic ArtRefs have no KFM and neither do we), `fInterfaceScale` for the pedia / production preview. Also
  `fVisibilityPriority` on the BuildingInfo (see B1).

### A4. What decides whether a building is drawn - every switch found

| switch | where | effect |
|---|---|---|
| art define scale 0 / `Art/empty.nif` / no tag | `CvBuildingInfo::setNotShowInCity` | never offered (all pack buildings today) |
| `SHOW_BUILDINGS_LEVEL` 131 | `A_New_Dawn_GlobalDefines.xml:257`, `CvCity.cpp:17999` | 1 wonders, 2 defences, 128 other; global, no in-game option |
| city graphics paged in | `CvCity.cpp:17993` | no list for a city whose CITY graphics are not shown |
| population cap | `CvCity.cpp:18037-18066` | at most `int(0.7 x (10 + 2 int(pop^1.05)))` buildings, priority order |
| `getCitySizeBoost` | `CvCity.cpp:10302-10316` | only adds generic houses |
| LSystem lots | `CLS` (exe) | finite; see B1 |
| BUG / Python options | none found: no Python file calls `getVisibleBuildings` or reads the define (grep over `Assets\Python`) | - |

No hook in our Python, no BUG option and no per-building flag other than the art define and the priority. The
paging rule of round 10 applies: in this DLL graphics are only paged IN; they are dropped only above the 2 GB working
set (`EvictGraphics`; `ENGINE_PROBE_RUN.md` P4) - so cities seen once keep their models for the session.

### A5. Exe behaviour we cannot read (UNVERIFIED, with the probe that settles it)

| question | probe |
|---|---|
| U1 the order in which the exe gives lots: does a high-priority building always get a lot before a lower one, and what happens to the rest when lots run out (dropped silently, overflow ring, overlap)? | S4: a test city with 40 modelled wonders of one size; count what is drawn; `bEnableLogging:1` in a TEST copy of `CLS` writes `Logs\LSystem.log` (header `CLS:1`) |
| U2 the city LSystem unit (18 world units?) and the effective scale 0.25 | S3: a model with a 54-unit marker frame in a 3 x 3 lot beside a known stock wonder; measure on the picture as round 10 did |
| U3 does a NIF path outside `Art/Structures` (the pack's `Art/Terrain/Horizons/...`) load for a building? (it does for features and improvements, rounds 6-10) | S1 |
| U4 what the pedia preview (`addBuildingGraphicGFC`, `PediaBuilding.py:239`, zoom 0.4; enlarged view `Pedia.py:1778`) and the production preview in the city panel (`CvMainInterface.py:4336`) show, and how `fInterfaceScale` frames it | S5 |
| U5 rotation: the city is turned 45 degrees (`CITY_TWIST`) and lots rotate by 90 degrees (`Rotate` in the productions) - which side of a model faces the camera? | S3 (a model with a red south face) |
| U6 the layout on hills / coasts (`CITY_GROUND_ZOFFSET_HILLS` 4.5) and the `bNoContour` / water tests | S3 on a hill city |
| U7 a missing building NIF: blank, error art or a crash? (the BOC Tower suggests "not fatal", unproven) | not needed if every NIF is verified before staging |

## B. Limits and traps

### B1. A city with 100-300 wonders

* **The DLL list** is not the problem: a 50-population city may offer 91 buildings, a 100-population city 182. But
  the list holds EVERY drawable building of the city - C2C's 265 drawn ordinary buildings (temples, markets,
  walls ...) and 241 drawn wonders compete with ours, in priority order.
* **The lots are the cap.** Counting the productions (`prods_out.txt`): the 16 x 16 grid splits into at most four
  6 x 6 / 6 x 5 / 5 x 6 / 5 x 5 blocks plus strips; a 6 x 6 block yields at most one 4 x 4 or four 3 x 3 leaves. So the
  main grid holds roughly 4-5 lots of 4 x 4 or up to about 16 of 3 x 3, the four 8 x 2 strips eight 4 x 2 or sixteen
  2 x 2, and the overflow ring 16 more lots of at most 4 x 4. Order of magnitude: **20-40 large models, or 60+ small
  ones, per city** [infer from the XML; exe behaviour U1]. Generic houses take lots too (their number grows with
  population: `iNumGenerics`), and per city the exe CHOOSES among alternative productions - the real number per
  city is lower and varies.
* **What this means for the design:**
  1. Give modelled pack wonders a priority that puts them ahead of ordinary buildings: **`fVisibilityPriority` 100**
     (the value C2C uses for its iconic wonders; ties then go to the higher index = ours, since Horizons loads
     after the core). Not checksummed (`S\CvBuildingInfo.cpp:1686` is commented out), so changing it does not
     disturb the running save. Unmodelled pack buildings need nothing: they never enter the list.
  2. Prefer `LSYSTEM_2x2` and `3x3`; keep `4x4` for a handful of giants (it competes with C2C's 17 4 x 4 wonders and
     the ring).
  3. Accept that in a capital with 30+ drawable wonders some will not show; the pictures of the probe tell how the
     exe drops them.
* **Frame rate**: each drawn model is 1-3 shapes (draw calls). A city of 40 models adds about 100 draw calls and
  ~30,000 triangles at most - the Firaxis wonders are 118-878 triangles, our improvement models 90-1,424. No
  measurable concern for a handful of on-screen cities [infer; the bench cannot measure frame rate].
* **Memory**: a model's NIF is 10-90 KB on disk (round 10: 7-88 KB), one 256 x 256 texture 44 KB (DXT1) / 88 KB
  (DXT5) with mips; in memory about the same plus vertex buffers - call it **0.1-0.3 MB per distinct model**, loaded
  when first drawn (and in the pedia), shared by all instances. 80 models worst case ~20 MB against the ~800 MB left
  in the Giant Sol game; only models in cities that are on screen are ever loaded. Cheap. [infer from file sizes;
  the working set with all 80 loaded is a measurable item in S4.]

### B2. Known crash rules and how they apply to building models

| rule (source) | applies? |
|---|---|
| A truncated / damaged `.nif` crashes the game at start (`HZ\art3d\README.md` "In-game proof", r8 brief hard rules) | YES. Verify every NIF and DDS with `nifkit.py verify` / `texkit.py verify` and VERIFY THE COPY in staging (the `stage()` helper of `_r8_gfx_improvements_common.py` does it) |
| KFM consistency: an ArtRef without `KFM:` on an art define WITH a KFM -> access violation at `Civ4BeyondSword.exe+0x545cc7` (r10 decision 40) | trivially met: static models, `KFM` empty, `bAnimated 0`, generic ArtRefs carry no KFM. Never put a KFM on a pack wonder |
| Over-long attribute in an LSystem file (1,627 characters / 59 items exited silently; r10 `ENGINE_RC3_RUN.md` around line 156) | not touched: no `CLS` edit is proposed |
| `resmgr.log` names a missing model (memory `bench-pictures`) | use it: the probe checks `resmgr.log` for our paths |
| Plot-sized ground plates show as slabs (`HZ\art3d\README.md` "no slabs, no walls") | YES in spirit: a city sits on uneven ground and the layout contours lots unless `bNoContour`; give every model a base that runs down to z = -20 (round 8/10 rule) and NO ground plate - the city's own ground (`CITY_GROUND_SCALE`) is already there |

### B3. Running save or new game?

[src] Art defines are read at program start and are not in the asset checksum (no `getCheckSum` in any
`CvArtInfo*`; `S\CvBuildingInfo.cpp:1686` leaves `fVisibilityPriority` out of the building checksum). The save stores
building types, not art. `setNotShowInCity` is recomputed at load from the art define. The city layout flag is not
saved and every city is laid out again when its graphics are set up (`setupGraphical`, `CvCity.cpp:981`). So:
* **art define + model + priority change -> shows in the running save after the game program is restarted**, with no
  recalculation popup [src + infer; the probe loads a COPY of the player's save and looks];
* no change takes effect while the program runs (no reload path for art infos).
* "Nothing before the current save" (rule 14) is about game content; a model changes no rule. I read it as not
  applying to art - the coordinator should confirm (question Q3).

### B4. Where else the model shows

* **Civilopedia** [src]: the building page draws the 3D model (`screen.addBuildingGraphicGFC("Preview|Min", ...,
  0.4, True)`, `Assets\Python\Screens\Pedia\PediaBuilding.py:239`), clicking it opens a full-screen view
  (`Pedia.py:1778`). Pack wonders show an empty box there today. With a model they get a rotating 3D view - a visible
  bonus for every modelled wonder. Framing by `fInterfaceScale` is UNVERIFIED (U4).
* **City panel** [src]: while a city builds a building, the main interface shows its model
  (`CvMainInterface.py:4336`, `addBuildingGraphicGFC(... , 1, False)`).
* **City screen**: the city screen is the same 3D map view zoomed on the city - models show there as on the map [infer].
* **Wonder splash** [src]: `CvWonderMovieScreen.py:23-104` shows the movie art define: our splash `.dds`
  (`addDDSGFC`). A `.nif` movie is possible (`fileExt in (".bik", ".nif")`, line 48), not proposed. The painted splash
  stays.

## C. The model kit for building-sized models

### C1. What `art3d` can make today

* **Core kit** (`HZ\art3d\README.md`, `NIF_NOTES.md`): `nifkit` writes static NIF 20.0.0.4 byte-compatible with
  Firaxis' exporter (self-test rebuilds `crater.nif` byte for byte), `meshkit` primitives (`cylinder` / `cone` / `dome`
  / `box` / `torus` / `extrude(polygon)` / `wall(path)` / `spline` / `terrace` / `column`, scatter + instance),
  `texkit` bakes textures with ambient occlusion and writes DXT1/3/5 with mips, `preview` renders the files from disk
  with the game's sun on the real terrain textures. Static only: no animation, no particles (README "Known limits").
* **Building helpers** from round 8 / 10 (scenes-level, not kit modules): `scenes\_r8_gfx_improvements_common.py`
  (1,270 lines) - one shared swatch `Atlas(256)` per model, a flat-shaded `Builder`, man-made pieces `house` (gabled /
  hipped, porch, chimney), `wall`, `box`, `flared` (blocks whose sides slope into the ground), `post`, `cone_mesh`,
  `tank_tower`, `fence`, `hedge`, trees, a soft blended ground `decal_mesh`, `review()` sheets (3 x 3 copies, beside
  live models, rough ground) and `stage()` (verify, copy, verify the COPY, compare bytes); `scenes\_r10e_common.py`
  adds bars / boxes / cylinders, a camera-facing ribbon, the ground sheet with a baked sun shadow and the review
  sheet. Every ground-touching solid runs down to z = -20 (nothing ends at z = 0).
* **What it has produced that is building-like** (`HZ\art3d\out\r10\*\report.txt`, `out\hz_impr_*`): 30 tile
  models - shrine 243 triangles, inn 356, pumpjack 428, seismic survey 562, airborne-wind station 628, wind turbine 90,
  open-air township 1,424 (several houses) - each ONE 128 or 256 texture (DXT1 44 KB / DXT5 88 KB), NIF 7-88 KB.
  The round-10 models were pictured in the real game (decisions 41 / 43 of `DECISIONS_R10.md`, frames
  `bench\out\rc3_gfx7` / `rc3_gfx8`) and are installed; the 46 natural wonders of round 6 were pictured in
  `bench\out\r6pic_nw4` [game].
* **Stock comparison** (my measurements, `_work_skyline\measure_wonders_out.txt`, 20 models): Firaxis / C2C wonders
  are LOW poly - Great Pyramid 118 triangles, Oracle 254, Lighthouse 260, Parthenon 274, Statue of Liberty 555,
  Taj Mahal 584, Notre Dame 618, Kremlin 878, Stonehenge 855; outliers Terracotta Army 2,985 and Hanging Gardens 4,961
  (408 KB NIF, 6 textures). Textures: usually two 128 x 128 DXT1 (16,680 bytes together), at most 93 KB (Statue of
  Liberty) - our one-256-texture standard is already richer than stock.
* **So a wonder model is the same object as a round-10 improvement model, only taller and more specific**: 300-1,500
  triangles, one 256 atlas (512 only for a reason in the scene script), no ground plate.

### C2. Scale, units and the lessons that apply

* Build in WORLD units as the model should appear (a 3 x 3 lot is about 54 x 54 units, a 4 x 4 lot 72 x 72 [infer,
  U2]) and set the art define `fScale 4.0` to cancel `CITY_BUILDING_SCALE` 0.25 (`fInterfaceScale` 1.0 to start; U4).
  Then the kit's previews show the true on-map size next to a plot of 180 and the probe needs only one number
  changed if U2 says otherwise. (Alternative: model at 4 x and `fScale 1` - same result, worse previews.)
* Footprint: fill 80-100 percent of the lot; overhang up to a third is normal for stock wonders. Height: stock
  wonders reach 35-60 units on the map (Eiffel Tower 57, Statue of Liberty 58; the Space Elevator 212 is the
  exception) - a 54-unit lot with a 60-unit tower is fine.
* Origin at the lot centre on the ground, front (main facade) toward -y. The whole city layout is turned 45 degrees
  (`CITY_TWIST`) and lots are rotated by 90-degree steps, so the camera may see any side (U5): give every model four
  readable sides, the silhouette matters more than the facade.
* **No slab, no wall**: the city draws its own ground (`CITY_GROUND_SCALE`), so a model needs no ground plate at all;
  plinths and terraces slope or run into the ground to z = -20 (round 8/10 rule; README "no slabs, no walls").
  A small soft contact-shadow sheet is allowed (round 10's `contact_decal`), nothing plot-sized.
* Read at game zoom: a plot is about 120 pixels at the default zoom (README), so a 54-unit wonder is about 36 pixels,
  a 72-unit one about 48. Recognition comes from outline and two or three colour masses (white limestone, gold
  spire, blue dome, red brick), not from detail. The previewer's game-zoom view is the review standard.
* Lighting: sun from east-south-east 44 degrees up + ambient 0.3 (`NIF_NOTES.md` section 5); bake only ambient
  occlusion.

### C3. What one model costs

* Agent time: `r10-art-e` built 8 improvement models with their shared helpers in about two hours (decision 24 at
  21:35, hand-back "ALL 8 MODELS BUILT AND VERIFIED" 23:45, `content\r10\stage4\r10-art-e\HANDBACK.md`), i.e. about
  15 minutes per simple model once the helpers exist. A wonder must be RECOGNISED, so add reference reading (the
  splash painting, the pedia text), a likeness check and one rework round: **0.5-1 agent-hour per model**
  (difficulty 1 about 0.5, difficulty 3 about 1.5). Per agent session 5-8 models.
* Disk: NIF 15-90 KB + one 256 texture 44-88 KB = **0.06-0.18 MB per model**; 60 models 4-11 MB in
  `Assets\art\Terrain\Horizons\` (removed by `integrate.py uninstall` with the rest of that folder, per the round-8
  helper's note).
* Memory in the game: the same order per DISTINCT model that is on screen (B1).
* Verification: kit checks (seconds), previews (about 60 s per sheet), then the game pictures (C4) once per wave.

### C4. Acceptance procedure (real game pictures)

Per wave (and first for the 3-model probe), by the one bench agent, on a TEST STAGE (`tools\test_stage.py install`
of the wave's staging batch; restored and fingerprinted afterwards as in round 10's probe):

1. Kit gates per model: `nifkit.py verify` + `texkit.py verify` on the copy in staging (`stage()`), previews:
   alone, game zoom, on 3 terrains, beside two stock wonders at their drawn size (Great Pyramid 4 x 4, Stonehenge
   3 x 3: the reference models must be scaled by `fScale x 0.25`, not the plain `refs.json` value).
2. Bench scenario `bench\scenarios\r12_skyline.py` (shotlib API, `bench\SHOTS.md`): `autorun=0`, `quickstart=1`,
   1600 x 900, `ctl:wake=1 ctl:front=1 "ctl:frontwhen=SCENARIO loaded"` (a declared picture session, memory
   `mouse-input-allowed`). For each model: found a city on flat grassland three plots from the last, population 6,
   `city.setNumRealBuilding(iWonder, 1)`; one city per model plus one "crowded" city. `revealAll()`,
   `interface("hideall")`, `look(x, y, 0.5)` + default zoom + one closer, `shot()`; `pedia("building", TYPE)` + shot;
   `city_screen(city)` + shot; `then_finish()`.
3. Pass per model: drawn (not blank), sits on the ground on all visible sides (no floating base, no slab), reads as
   the named wonder at the default zoom to someone who knows it (coordinator's eye), size plausible next to stock
   wonders and houses, pedia view shows it framed. `resmgr.log` names none of our files; `PythonErr.log` 0 bytes.
4. One rework round per wave; a model that fails twice is dropped for a reserve row (`wave R` in the TSV).

## D. Candidates

`R12\research\skyline_candidates.tsv` (80 rows; generator `_work_skyline\make_candidates.py`, my selection joined
with the live XML; all 715 pack wonders with era, column, technology and splash in `_work_skyline\ww_list.tsv`).
Columns: type, name, era, column (grid X of the technology), technology, why recognisable, shape class, difficulty
1-3, suggested lot (`LSystem` value), wave, placement flag of the building (`bWater` / `bRiver`), splash painting.

Selection rules used: (1) a silhouette people know (towers, pyramids, domes, bridges, columns, minarets, pagodas,
stepped temples); institutions, documents, gardens, mines, canals and anything underground were skipped (a
"Domesday Book" or "Magna Carta" has no shape; canals and dams belong to Act I's map works); (2) early first - the
running game is in the Ancient era (save frontier column 24 on 2026-11-28, `content\r11\DECISIONS_R11.md` item 3), so
anything up to the Medieval columns will be built in the coming sessions, and wonders the player or the AIs have
ALREADY built light up at once (B3); (3) simple strong geometry, so difficulty 1-2 dominates.

| | count |
|---|---|
| by era | Prehistoric 2, Ancient 9, Classical 17, Medieval 20, Renaissance 11, Industrial 10, Atomic 4, Information 6, Nanotech 1 |
| by difficulty | 1: 29, 2: 43, 3: 8 |
| by lot | 3x3 26, 2x2 16, 4x2 14, 4x4 10, 1x1 6, 3x2 4, 2x1 2, 2x3 1, 2x4 1 |
| by wave | probe 3, wave 1: 16, wave 2: 20, wave 3: 34, reserve 7 |
| water / river flag | 13 (lighthouses, harbour, bridges) - keep them on ordinary lots first; `LSYSTEM_COAST` only after a separate test (U1) |

Waves follow era: the probe + wave 1 + wave 2 (39 models) are 35 Prehistoric-to-Medieval models plus four
Renaissance icons (Selimiye, Saint Basil's, the Iron Bridge, Cordouan); wave 3 holds the later icons (and seven
Classical / Medieval models of difficulty 2-3). All 80 have a painted splash under
`HZ\art\prod\splash\` (the colour reference). No candidate duplicates a C2C wonder that already has a model (checked
by name against `art_census.tsv`).

**The probe three:** Step Pyramid of Djoser (col 23, 4 x 4: big, simplest, stepped - tests the lot size, the ground
contact of a massive base and the 4 x 4 competition; possibly already built in the running game), Stelae of Aksum
(col 37, 2 x 2: tall and thin - tests height, silhouette at zoom, shadows), Pantheon of Rome (col 39, 3 x 3: dome +
portico - tests curved surfaces, the atlas texture and the pedia framing).

## E. Art for Act I (brief answers)

* **Rivers** [src]: a river is a per-plot river entity (`CvPlot::updateRiverSymbol`, `S\CvPlot.cpp:10048-10109`:
  `createRiver()` + `init(river, 0, 0, 0, this)` - the type argument is always 0), drawn by the exe from the BASE
  game's `Assets\XML\Art\CIV4RiverModelInfos.xml` (32 models `River00a ... River05d` with `Connections`, `DeltaType`,
  `BorderFile`; loaded by `S\CvXMLLoadUtilitySet.cpp:1006`; the mod has no copy) and `Assets\XML\Misc\
  CIV4RiverInfos.xml` (one type, `RIVER_RIVER`). Creating one also cuts the terrain (`RebuildRiverPlotTile`, "cut out
  canyons") and forces tree cuts on the neighbours. **A dug channel made as a real river looks exactly like a
  river** - there is no type field to give it another look. A different look would need either a second river
  model set the exe would have to select by type (it is always called with 0; UNVERIFIED whether the exe honours
  another value) or something drawn ON the plot: a canal-bank improvement / complementary (stone banks, a lock) via
  the round-10 plot builder or proxy method. My advice: channels ARE rivers and look like them; the engineering
  shows in a small bank or lock model where the player built the channel.
* **Routes** [src]: a route is a per-plot route entity initialised with its `RouteType` (`CvPlot::updateRouteSymbol`, `S\CvPlot.cpp:9999-10034`),
  drawn from `Assets\XML\Art\CIV4RouteModelInfos.xml`: per route type 70 entries over 27 distinct NIFs, each with
  `Connections` over the eight directions (N NE E SE S SW W NW), `ModelConnections`, `Rotations`, an early and a
  `LateModelFile`; animated types exist (maglev, jump lanes). The exe contours the pieces to the terrain
  ("update position and contours", 10032). So **route models do connect tile to tile**, and a ship canal COULD be
  drawn as a route type with about 27 channel pieces (our kit can write them; a route piece is a strip, not a
  plate). The catch is the rules, not the art: one route per plot (a canal tile could not also hold a road or rail),
  and routes are land movement. That is ENGINE_MAP_EARTH's call; the art is feasible either way.
* **Polder, dam, terrace as improvement models**: ordinary static improvement art (art define NIF at the plot
  centre or a corner production, KFM empty, round 10 rules), built like round 8's plot-filling models: one soft
  blended ground sheet whose pattern repeats every 180 units (`tile_noise`) with an outline that is the same on
  opposite edges (`edge_mask`) so that neighbours join into one field (`scenes\hz_impr_pioneer_crust.py` docstring)
  - a polder = flat green strips with drainage ditches and a dyke edge that slopes into the ground; a terrace =
  stepped green bands (shares pieces with the Ifugao wonder); a dam = an embankment or wall across the plot whose
  ends run into the ground, plus a water sheet only on the lake side (never a second water plane over real water,
  README "Water landmarks"). 300-700 triangles, one 256 / 512 texture each; round 10's cost (C3).
* **Features covering a plot** [src + game]: round 6's natural wonders are features whose art define has one NIF
  drawn at the plot centre (`TILE_ART_TYPE_NONE`, `art3d\README.md` "Art define"); the lesson from the pictures was
  that plot-sized plates show as square slabs on uneven ground, flat decals must float 2.5 units up with a soft
  irregular alpha edge, and anything at the rim must slope down to -34 (README "RULE"). C2C's covering features
  join their neighbours through PIECES: forests are `TILE_ART_TYPE_TREES` with tree pieces per diagonal
  `Connections` (NW / NE / SE / SW combinations, `CIV4ArtDefines_Feature.xml:236` ff.), ice and asteroids are
  `TILE_ART_TYPE_HALF_TILING` (lines 5, 1680). So: **Martian forest** = a TREES feature from the kit's tree pieces
  (round 8's boreal woodland is the template); **Martian lichen** = scattered tufts / rosettes as cutout cards or a
  soft sheet in the pioneer-crust manner, never a solid carpet; **Martian grassland** is better a TERRAIN change
  (the live `TERRAIN_GREEN_MARS` already exists and colours the whole plot through the terrain shader at no model
  cost) than a feature carpet. The round-8 green-world models (pioneer crust, regolith gardens, tundra meadow) are
  installed; I found no game picture of them (UNVERIFIED how their sheets read in the game).

## What I would build

### Probe (3 models, one bench session)

1. Models (art agent, Opus): `HZ\art3d\scenes\hz_ww_step_pyramid_of_djoser.py`, `hz_ww_stelae_of_aksum.py`,
   `hz_ww_pantheon_of_rome.py` + one helper `scenes\_r12_skyline_common.py` (imports the round-8/10 helpers read-only;
   adds: lot frame, `fScale 4` export convention, a preview with stock wonders scaled by `fScale x 0.25` and a ring of
   generic houses, the 4-sided review sheet). Outputs `HZ\art3d\out\r12\hz_ww_<name>\`. About 3 agent-hours with the
   helper.
2. Staging batch `SK` (new): `HZ\staging\SK\Assets\art\Terrain\Horizons\hz_ww_<name>\` (nif + dds, verified copies)
   and a COMPLETE copy of `Assets\Modules\Horizons\Horizons_CIV4ArtDefines_Building.xml` with the three entries
   changed to `LSystem LSYSTEM_4x4 / 2x2 / 3x3`, `NIF Art/Terrain/Horizons/hz_ww_<name>/hz_ww_<name>.nif`,
   `fScale 4.0`, `fInterfaceScale 1.0`, `KFM` empty, `bAnimated 0` (replacing the file avoids any question of load
   order between two module files that define the same Type). For S4 only: a test copy of `CLS` that differs from the
   live file in ONE character (`bEnableLogging:1`, `CLS:25`). No DLL, no building XML, no Python.
3. Bench (the one bench agent): `bench\scenarios\r12_skyline.py`, steps S1-S6 below, one run of about 20 minutes plus
   the 8-minute load; then `test_stage.py remove`, fingerprint 0 / 0 / 0, `integrate.py check`.
   * S1 load clean: `resmgr.log` names none of our paths, `PythonErr.log` 0 bytes (U3, U7).
   * S2 one city per model, pictures at three zooms (looks, ground contact, U6 on a hill city for the pyramid).
   * S3 scale: a city with the Djoser model AND the Great Pyramid (both 4 x 4) - measure both on the frame (U2, U5).
   * S4 crowding: one city at population 20 with the 3 models + 30 stock wonders granted; count what is drawn, read
     `LSystem.log` (U1); with `fVisibilityPriority` unchanged (1) the pack wonders already sort before every core C2C
     priority-1 building (ties go to the higher index; Horizons loads after the core, only Thunderbrd, NotSoGood and
     Bad_Karma load later), so the priority change of B1 is only needed if S4 shows them
     losing their lots to C2C's priority-100 wonders.
   * S5 pedia pages of the three and the production preview of a city building the Pantheon (U4).
   * S6 a COPY of the player's newest save through `quickstart=1 "ctl:loadfile=<copy>"` on the same stage: no
     recalculation popup, and if Djoser (column 23) is built somewhere, a picture of it (B3).
4. Decision after the probe: lot sizes, `fScale`, the priority question, the review standard.

### Production line (40-60 models)

* Waves of about 15 models (wave 1: 16, wave 2: 20, wave 3: 34 in the TSV; reserve 7), 3 art agents per wave at
  5-7 models each (Opus; usage rule <= 8 agents), each wave ending in one picture run of all its models (the S2
  scenario looped over the wave) and one rework round.
* Generator change (the tool's owner, once): `HZ\art\build_art.py:1361-1367` reads a new table
  `HZ\art\skyline_models.tsv` (type, NIF path, LSystem, fScale, fInterfaceScale) and writes those fields for the
  listed types; every other building keeps the empty template. About 20 lines. The models go through the normal
  gather / install of `integrate.py` like round 10's improvement models (`Assets\art\Terrain\Horizons\hz_ww_*`).
* Cost: **0.5-1 agent-hour per model** (difficulty 1: 0.5, 2: 0.8, 3: 1.5) -> 40 models about 30 agent-hours,
  60 models about 45; plus about 1 agent-hour of bench per wave. **0.06-0.18 MB on disk per model** -> 4-11 MB for
  60; runtime memory only for the models on screen, at most about 20 MB if all 80 were loaded at once.
* Risks: likeness (the coordinator's eye at game zoom is the gate - two review rounds at most); the exe's lot
  allocation in crowded capitals (S4); a model that floats on hill cities (S2 / U6). Nothing in this act can crash
  the game except a damaged NIF, which `stage()` prevents.

### Questions for the coordinator (my recommendation in brackets)

* Q1 Adopt "art define + model only, generic LSystem lots, no `CLS` / DLL / building-XML change" as the Act II
  method? [yes]
* Q2 `fScale 4.0` convention with models built in world units? [yes, the probe confirms the 0.25]
* Q3 Models for wonders at technologies the player already has (columns <= 24) - rule 14 is about content, a model
  adds none? [allow: it is the most visible gain of the act]
* Q4 The 80-row list, waves by era, 40-60 built? [yes; Act I's canal / dam wonders stay out of Act II]
* Q5 Touch `fVisibilityPriority` only if S4 shows a need? [yes]

## UNVERIFIED

1. U1 how the exe allots lots in priority order and what it does with buildings that do not fit (dropped, overflow
   ring, overlap) - S4.
2. U2 18 world units per city-LSystem unit and the effective 0.25 building scale - S3.
3. U3 building NIFs under `Art/Terrain/Horizons/...` load like feature / improvement NIFs - S1.
4. U4 pedia / production-preview framing and the role of `fInterfaceScale` - S5.
5. U5 which side of a model faces the camera after `CITY_TWIST` and lot rotation - S3.
6. U6 ground contact on hill and coast cities (`CITY_GROUND_ZOFFSET_HILLS` 4.5, contouring) - S2.
7. U7 what the exe shows for a missing building NIF (C2C's `BOC Tower.nif` is missing on disk today).
8. `BUILDING_SNOWCASTLE_OF_KEMI` (`LSYSTEM_3x4`, no such leaf) is never drawn - one look at a city with it.
9. Load order of two Horizons module files that define the same art Type - avoided by design (single generated
   file), not determined.
10. Whether the exe honours a river type other than 0 (a canal look through the river system) - not needed if
    channels are rivers.
11. Frame rate with 30-40 models in view - not measurable by the bench; the triangle counts say it is small.
12. How round 8's green-world ground sheets read in the game (no picture found).

## Files

`R12\research\_work_skyline\` (run with `python -I`, read only):
* `city_lsys_survey.py` -> `city_lsys_survey_out.txt`: nodes, leaves, building LSystem names per leaf, attribute census.
* `prods.py` -> `prods_out.txt`: every `CLS` production in one line.
* `art_census.py` -> `art_census_out.txt` (summary) + `art_census.tsv` (7,820 buildings: kind, origin, art define,
  LSystem, NIF, scale, where the NIF is, size, drawn, priority, technology, source files).
* `measure_wonders.py` -> `measure_wonders_out.txt` + `models\<name>\` (read-only copies of 20 stock wonder models and
  their textures, measured with `nifkit.load`).
* `ww_list.py` -> `ww_list.tsv` (all 715 pack World Wonders: name, era, column, technology, splash).
* `make_candidates.py` -> `..\skyline_candidates.tsv` (the 80 candidates).
