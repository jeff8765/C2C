# Round 16 - can the RUNNING game's map grow to give the Sun more room? (`r16-eng`, study)

Status: DONE (2026-12-08). Read only; nothing built, nothing outside `R16\research\` changed, the game not started.
Brief: `R16\MAPGROW_BRIEF_R16.md`.
Engine source = `C:\Users\jeffr\HorizonsStore\engine\c2cbuild18\Sources` (the installed `rebuilt18`); file:line are
from there unless a path is given. Python = `<mod>\Assets\Python\Contrib\`. Tags: **[SRC]** read in source now;
**[SAVE]** read in the player's save COPY `R16\research\save_copy_r16\save_bc4580.CivBeyondSwordSave` with my read-only
scripts; **[GAME]** proven in the real game by an earlier paper (named); **UNVERIFIED**.
Scratch: `R16\research\_work_r16-eng\` (`grow_sun.py`, `grow_sun_east.py`, `body_sections.py`, `grid_edges.py`).

## 0. Verdict

**FEASIBLE - shape (a): grow EAST by 24 columns (164 x 164 -> 188 x 164) and draw the Sun anew in the widened east
band; method (i): a one-time conversion in the engine when the save loads, keyed to this game's id; then a one-time
Python pass that re-indexes two records and paints the new space. About 6 agent-days. Proof = a converted COPY of
the player's save loads, every Earth-side plot / city / unit / player matches the unconverted copy at load (exact),
20 turns play without errors with Earth-side numbers inside the noise band of two unconverted runs (a literal
"identical" test cannot pass - section 3.5), it saves and reloads without growing again.**

Why it works:
- The DLL save holds **no plot indices**. Every saved plot reference is an (x, y) pair or a grid-independent id
  (section 1). So growing on the east, where every (x, y) stays valid, needs only a change in where `CvMap::read`
  puts each plot, plus initialising the new plots.
- Nothing the exe writes in the save depends on the map size: after the DLL objects there are 78 bytes [SAVE].
- In Python only two live records store plot indices: Deep Time and Earthworks. Sunward's record is not active in
  this game yet (BENCH_R16 W7).
- No space plot is owned and no city stands in space [SAVE, CENSUS_SWARM C4]. So rule 11 cannot be touched by
  painting space.

What it buys: at ring depth 2 (`HzSunwardData.RING_DEPTH`) the places grow from **104 today to about 312**
(+24 columns). +12 columns gives about 248, +36 columns about 408 (section 6).

The cheaper alternative the coordinator should weigh: **no growth at all**. Move the Sun on today's map into the
north-east outer region (centre about (130, 147), radius 11) and paint its ring as inner-system space: about
**200 places** with Python only, about 2 agent-days. The cost is a schematic one: the Sun then sits where the map shows
the outer system. Inside the inner band no spot on today's map beats today's 104 (section 6.2).

Not recommended:
- Shape (b), grow WEST so the Sun grows where it stands. Every saved x in the DLL, in Python and in the exe's signs
  moves; section 3.
- Method (ii), offline on the save file. Our save tools only read; the save mixes tagged elements with raw reads
  and LZ4-packed parts.

The three biggest risks:
1. **The exe on a map that changed under it** (graphics, minimap, landscape, signs). The save shows no size-bound
   exe data, but only loading a converted copy proves the exe takes it. That is the bench's first test, and an hour
   decides it.
2. **A plot-indexed record missed or remapped wrongly.** Deep Time is the dangerous one: if its baseline string no
   longer fits, it re-freezes it from the live map (HzDeepTime.py 627-629), but its `base` / `known` / `road`
   dictionaries would still point at OLD indices. Climate changes would then land on the wrong plots, silently.
   The remap must be tested record by record.
3. **The 32-bit address space and Earth-side drift.** +3,936 plots (+14.6 %) cost memory the bench must measure on
   the player's late game (section 4). The +17 % land plots also shift a few map-size formulas: barbarian-civ
   settling weight, the land part of the victory score, AI land share (section 3.5).

## 1. G1 - how a save holds the map (engine) [SRC]

Stream order in the player's save [SAVE, `body_sections.py`]: `CvGame` -> `CvMap` (its plots, then its areas) ->
51 `CvTeamAI` -> the players (each with free lists of cities, units, selection groups, plot groups, ...).
- The body is 61.7 MB unpacked. Only 268 KB is untagged: raw reads inside the DLL, such as `CvSelectionGroup::read`
  and plot conditionals.
- After the last zlib block the file has **78 trailing bytes**. The uncompressed shell (632 KB) holds InitCore, the
  tag dictionary and the class maps (`c2csave.py` 1-12).
- So the map is read **before** teams and players exist. A conversion inside `CvMap::read` may only write raw plot
  fields. Counters that touch areas, players or teams must wait for `CvGame::onFinalInitialized(false)`
  (CvGame.cpp 485, already run after every load: per-plot corrections loop at about 540).

| what | where | holds | shape (a) east / rows | shape (b) west |
|---|---|---|---|---|
| grid width, height | `CvMap::read` CvMap.cpp 1348-1414 (read first, then `getCurrentViewport()->resizeForMap()`) | numbers | set to the new size before the plots are read | same |
| plot order | CvMap.cpp 1348-1414: `m_pMapPlots = new CvPlot[numPlots()]`, `m_pMapPlots[iI].read` in index order; `plotNum = y * W + x` (CvMap.h 126) | **index order** | read plot i into slot `(i / 164) * 188 + i % 164` | slot `(i / 164) * W' + i % 164 + k` |
| climate zones | end of `CvMap::read` | one entry per ROW | unchanged (rows N/S: grows) | unchanged |
| land / owned plot counts, bonus counts | CvMap.cpp 1371-1372 | numbers | `m_iLandPlots` += new land plots (space is `PLOT_LAND`) | same |
| path finders | `CvMap::setup` CvMap.cpp 294-308 (end of read): 7 FAStar finders sized `getGridWidth() x getGridHeight()` | built on load | right size automatically | same |
| each plot's own x, y | `CvPlot::read` CvPlot.cpp 13156 on | **(x, y)** | valid | x += k after read |
| plot -> area | CvPlot.cpp 13156 on: `m_iArea` (id); areas = free list after the plots; `m_pPlotArea` pointer rebuilt lazily (6603) | id | new plots take the area id of the old east-edge plot of their row; tile counts fixed after load | same |
| plot -> city / working city / override | `CvPlot::read`: `m_plotCity`, `m_workingCity`, `m_workingCityOverride` = (owner, city id) | id | valid | valid |
| plot -> units | CvPlot.cpp 13507 `m_units.Read` (IDInfo list) | ids | valid | valid |
| plot groups per player | `CvPlot::read` `m_aiPlotGroup` (ids); `CvPlotGroup::read` CvPlotGroup.cpp 685 `m_numPlots`, 703-704 `m_seedPlotX/Y` | ids + **(x, y)** seed | valid | seed x += k |
| per-player / team plot arrays (culture, visibility, revealed, danger, build progress, round-10 layers, landmarks, script data) | `CvPlot::read` | inside the plot | move with the plot | move with the plot |
| plot extra yields | CvStructs.cpp 234-235 `PlotExtraYield m_iX, m_iY` (CvGame::read "PlotYieldCount"); used by `CvPlot` via `getPlotExtraYield(m_iX, m_iY, ...)` | **(x, y)** | valid | x += k |
| city position, rally | CvCity.cpp 16794-16797 `m_iX, m_iY, m_iRallyX, m_iRallyY` | **(x, y)** | valid | x += k |
| city worked plots, AI best builds | CvCity.cpp 16953 `m_pabWorkingPlot[NUM_CITY_PLOTS]`; CvCityAI.cpp ~12200 `m_aiBestBuildValue`, `m_aeBestBuild` | index **relative to the city** | valid | valid |
| unit position and memory | CvUnit.cpp 21464-21468 `m_iX, m_iY, m_iReconX, m_iReconY`; 21476-21477 attack plot; 21802-21803 attack-from plot; 22779-22780 `m_iXOrigin, m_iYOrigin` | **(x, y)** | valid | x += k (7 pairs) |
| unit AI | CvUnitAI.cpp 26466 on: garrison city id, group lead | ids | valid | valid |
| selection group missions | CvSelectionGroup.cpp 5702 on: raw `m_missionQueue.Read`; `MissionData {eMissionType, iData1, iData2, iFlags, iPushTurn}` (CvStructs.h 520-527); iData1 / iData2 = target (x, y) for move / route missions, other meanings for others | **(x, y)** per mission type | valid | x += k only for the coordinate missions (a per-type table) |
| group AI | CvSelectionGroupAI.cpp 1306-1318 (raw): `m_iMissionAIX/Y`, `m_iGroupAttackX/Y`; `m_missionAIUnit` (id) | **(x, y)** | valid | x += k |
| player | CvPlayer.cpp 18514-18515 `m_iStartingX/Y`; 19541-19542 `m_iFocusPlotX/Y`; 19864-19865 command-field plots | **(x, y)** | valid | x += k |
| triggered events | CvStructs.cpp 63-64 `EventTriggeredData m_iPlotX/Y` | **(x, y)** | valid | x += k |
| replay messages | CvReplayMessage.cpp 109-110 `m_iPlotX/Y`; `m_pReplayInfo` not saved (CvGame.cpp read, "m_pReplayInfo not saved") | **(x, y)** | valid | x += k |
| last nuke strike | CvGame.cpp ~8358 `m_iLastNukeStrikeX/Y` | **(x, y)** | valid | x += k |
| areas | CvArea.cpp 214 on: counts, `m_iNumStartingPlots`, per-player / team arrays, target cities (ids) | ids, counts | tile counts += new plots | same |
| viewport | viewports OFF (`Assets\XML\ParallelMaps_GlobalDefines.xml` ENABLE_VIEWPORTS 0); CvViewport.cpp 84-85: the viewport = the whole map, sized on load | built on load | right size | same |
| signs | `CvPlot::addSign` CvPlot.cpp 15543 -> Python `AddSign` (`EntryPoints\CvAppInterface.py` 15) -> `EventSigns` (key (x, y), EventSigns.py 370-375) + the exe's `CyEngine` signs | **(x, y)** in Python; exe storage UNVERIFIED | valid | Python x += k; exe signs: clear and re-add from EventSigns |
| minimap, landscape, fog of war, plot paging | exe + `CvPlot::setupGraphical` (CvMap.cpp 311), CvPlotPaging.cpp 227 | built on load | built from the new map (UNVERIFIED: bench) | same |
| property solvers, choke points | per plot / `ensureChokePointsEvaluated` in onFinalInitialized | in the plot / rebuilt | new plots evaluated after load (UNVERIFIED) | same |
| world size | InitCore `m_eWorldSize` stays GIANT; no DLL code reads `CvWorldInfo::getGridWidth` (grep: none) - the map script alone turns size into grid | enum | unaffected | unaffected |

Also seen [SRC]:
- **The game depends on memory order.** `CvPlot*` hash-map walks: memory `c2c-address-order-parity`. A new plot array
  changes every plot's address. So even a perfect conversion does not replay the old game number for number.
- Map land size feeds these formulas: `CvMap::getLandPlots` at CvGame.cpp 6524 (global warming defence), 6904
  (barbarian civs' "occupied area" weight; Barbarian Civs is ON in this game), 7444 (domination threshold);
  CvTeam.cpp 7465 (land part of the victory score); CvPlayerAI.cpp 22181 (AI land percent); CvTeamAI.cpp 1921.
  `m_iMaxLand` (CvGame.cpp 3838) is fixed at game start.

## 2. G2 - our Python data that stores plots [SRC]

| store | holds | east strip (x, y valid, index = y*W+x changes) | west strip |
|---|---|---|---|
| Deep Time `("Horizons","deeptime")` (HzDeepTime.py 18-33) | `base`, `known`, `fp`, `fx` keyed by **plot index**; `road` {index: [city indices]}, `roadMsg`; the running pulse's `walk` / `cut` / `wet`; `bl` = ONE string over all W x H plots (`_blDecode(rec["bl"], w * h)` 627, 640, 874); `hdr` holds W, H (HzDeepTimeRules.py 1091) | **remap every index**; re-encode `bl` with the new plots' baseline (their painted terrain); `hdr` W. Climate frame uses rows only (`cy2`, `R2`, HzDeepTimeRules.py 264-286), so columns do not move Earth's frame | same + x |
| Earthworks `("Horizons","worldwright")` | `"w"`: {counter: [key x 1000 + builder]} with key = **plot index**, or plot x 4 + side for dug river edges (HzWorldwright.py 17, 449, 520); `"sol"`: `"b"` {body: [plot indices]} for MARS / MOON / VENUS + scan cursor `"cur"` (1019, 1264) | remap keys (edge keys: index part only); `sol.b` remap or set `cur` back to 0 to rescan | same |
| Sunward `("Horizons","sunward")` | `f`, `q` keyed by plot index; `sun`, `ring` index lists (HzSunward.py 22-24, 543, 798) | **not active in the player's game** (BENCH_R16 W7 "no active record"). It activates later by scanning the map, so after the grow it scans the new Sun. If it is ever active before a grow, remap like Deep Time | same |
| HzGrandeur | record has Types and turns only (HzGrandeur.py 1-4 of section 1, line 210); survey scan cached per session with key (numPlots, W, H) (557, 568) | nothing | prospect log (x, y) is session only |
| HzCrescendo | Mars cache keyed (numPlots, W, H) (284), session | nothing | nothing |
| HzAtlas, HzTapestry, HzFirmament | session scans with W, H read live (HzAtlas 261 / 279 / 425, HzTapestry 835, HzFirmament 526); no record | nothing | nothing |
| HzHistory | facts with a city's (x, y) (782, 1078) | nothing | x += k |
| HzVoyages | no plot stored (city coordinates only when spawning, 697, 1077) | nothing | nothing |
| EventSigns (BUG) | `gSavedSigns` keyed **(x, y)** (370-375), SdToolKit (79) | nothing | x += k |
| CvStrategyOverlay (BUG) | `CityDataDict`: per player a set of (x, y) dots (266, 293-299) | nothing | x += k |
| CityGovernor, Reminders, Revolution data, SDTK per-unit "Promo" (CvEventManager.py 921) | per city / unit / player | nothing | nothing |
| plot script data | `CvPlot m_szScriptData` (written by DT's map-script baseline "HzDT1:" etc.) | moves with the plot | moves with the plot |

Session caches that key on `(numPlots, W, H)` re-read by themselves. `HzSunward._geometry`, `HzDeepTime`'s and
`HzWorldwright`'s `_geo` are filled lazily after load (HzSunward.py 324-336), so they see the new size.

## 3. G3 - the two shapes, methods, non-square grids

### 3.1 Shape (a): strip on the EAST (or rows N / S)
- **Engine** (method i):
  - In `CvMap::read`, after width and height: if the grow switch matches, set the new width; resize the viewport;
    allocate W' x H; read old plot i into slot `(i / W) * W' + i % W`.
  - Each new plot gets raw fields only: x, y, `PLOT_LAND`, the terrain of the old east-edge plot of its row, no
    feature, the area id of that edge plot, unowned, unrevealed.
  - Then `setup()` sizes the path finders.
  - In `onFinalInitialized(false)`: `m_iLandPlots` and the area tile and unowned counts += new plots, and the
    per-plot caches of the new plots (choke values, yields).
  - One CyMap getter tells Python "grown this session, by k, east".
- **Rows N / S** in addition (not needed for the Sun):
  - the climate-zone array per row grows;
  - every y in the save moves, unless rows are added only at the north;
  - Deep Time's frame `cy2` moves.
  - So stay with columns.
- **Python** (one-shot `HzGrow`, after load, before any module reads its record): remap Deep Time and Earthworks
  (section 2), then paint (section 5). It writes a record `("Horizons","grow")` = {from: [164,164], to: [188,164],
  side: "E", turn} so it never runs twice.
- **Switch**: a Horizons global define (e.g. `HZ_MAP_GROW` = "164x164>188x164:E") plus this game's id. CvGame is read
  before CvMap ([SAVE] order), so `CvGame::m_gameId` is already known when the map is read.
  - The converted save is 188 wide, so it never matches the "from" size again: reloading cannot grow it twice.
  - The player's OLDER saves of the same game WOULD grow if loaded while the define is set. They are left unwritten,
    but say it; remove the define after the conversion.

### 3.2 Shape (b): strip on the WEST (the Sun grows where it stands)
Everything in (a), plus x += k in:
- the engine: the plot's own x, cities (2 pairs), units (5 pairs), selection-group mission data (per mission type),
  group AI (2 pairs), players (3 pairs), triggered events, replay messages, plot extra yields, plot group seeds,
  last nuke strike (section 1);
- Python: Deep Time, Earthworks, HzHistory, EventSigns, StrategyOverlay;
- the exe's own signs (clear and re-add);
- the camera (harmless).

The mission table is the weak point. A coordinate missed in a raw read (`MissionData` has no type tag per field)
sends a unit or a group to the wrong plot, and no load-time check sees it. **Not recommended:** about twice the
engine work and a class of silent errors that (a) does not have.

### 3.3 Methods
- **(i) engine one-time conversion on load**: recommended. It is small in (a): one loop in `CvMap::read`, a fix-up
  in onFinalInitialized, a define, a getter.
- **(ii) offline on the save file**: NOT recommended.
  - `HZ\engine\savetools` only READ (c2csave / save_rows / save_rawcmp). A writer would have to re-emit the tagged
    stream with its dictionary, re-pack the LZ4 parts (rebuilt10 `HzPackedWrite`) and the zlib blocks.
  - It would also have to fill about 78 tagged elements per new plot (memory `save-compaction-rebuilt9`: plots =
    2.1 M of 3.2 M elements).
  - Raw sections (missions) would have to be parsed blind. More work than (i), and harder to prove.
- **(iii) not at all**: today's map has no better spot for the Sun inside the inner band (6.2). Without growth only a
  Sun repainted into the outer region gains room (200 places, Python only).

### 3.4 What no quick test would catch
- A remapped Deep Time / Earthworks key pointing at the wrong plot. It shows only when a climate state or a recount
  next touches it, possibly hundreds of turns later. Test: after the remap, every record key maps to a plot whose
  (x, y) equals the old key's (x, y), compared against the unconverted copy's record dump.
- Area tile and unowned counts off by the new plots: barbarian spawning and AI area values drift slowly. Test: after
  load, recount from the plots and compare with `CvArea` (the debug check exists in spirit in CvPlot.cpp 9507).
- An exe-side structure sized at first load of the session: a second save and reload in the SAME session must work too.

### 3.5 Can the proof be "20 turns identical in every Earth-side number"? No, literally
- New plots change plot addresses, and the game walks `CvPlot*` hash maps (memory `c2c-address-order-parity`:
  "judge parity as set equality over several runs"; memory `spirit-not-exact-parity`: the user accepts that).
- The land count grows by 3,936 of 22,962 (+17 %) [SAVE `m_iLandPlots` 22962]. That changes the formulas listed in
  section 1.

The proof that can pass:
1. **At load** (exact): fingerprint every Earth plot (terrain, feature, bonus, improvement, route, owner, culture,
   revealed), every city, unit, player and team by (x, y) / id, in the original and the converted copy. They must
   be equal.
2. **20 turns** on each, twice: no Python / engine error; Earth-side totals (cities, population, units, gold,
   score) inside the spread of the two unconverted runs.
3. Save, reload in the same and in a fresh session: same fingerprint, width still 188.

### 3.6 Non-square grid (e.g. 188 x 164)
- **Exe / DLL: allowed.** Normal Civ4 maps are non-square. The DLL keeps width and height apart everywhere read:
  `plotNum`, `setup`, viewport 84-85, paging 233.
- **C2C_Sol.py:** `SolGeometry` keeps `cx, cy, rx, ry` apart, but `dist()` divides dx by rx = W / 2.
  - On a 188 x 164 grid a NEW game would draw an elliptical Earth stretched east-west.
  - `fEdge` uses `min(W, H)`.
  - So new games need a script change (section 6), but the converted game never re-runs the script.
- **Our Python:** every module reads W and H separately (section 2). The Swarm tab draws places relative to the Sun
  centre (HzSunwardScreen.py 547-600), not the whole map. Whether its picture scale fits a radius-19 Sun with about
  300 places is UNVERIFIED (a picture is owed).
- **Tools:** `HorizonsBench.py` 179 / 611 log W and H separately; census tools read the grid from the save.

## 4. G4 - memory

Measured:
- the player's save copy on 164 x 164: **peak private 1,617 MB** (BENCH_R16 W7, 59 cities, 2,134 units);
- new Giant Sol 200 x 200 = 40,000 plots **started at 3.0 GB virtual and played 23 turns**;
- 216 x 216 = 46,656 crashes in the exe (fixed buffer at `Civ4BeyondSword.exe+0x7a370`);
- a Gigantic 176 x 176 also started at 3.0 GB virtual: "the start footprint does not follow the plot count" (memory
  `sol-map-size-limit`).

So every size below stays inside what has been PLAYED: 200 wide, 40,000 plots.

Per plot, from source:
- `CvPlot` has about 123 data members, roughly 0.5-0.7 KB per object.
- Always allocated: base yields, yields, border-danger cache [51], visibility count [51 shorts] (CvPlot.cpp 91-100):
  about 0.25 KB with heap headers.
- Allocated on first use: plot groups [51 ints], danger [51], last seen [51], revealed owner / revealed / revealed
  improvement / route [51 each], invisible counts, build progress per build (CvPlot.cpp 10864-13402).
- An unrevealed, unworked space plot costs about **1 KB in the DLL**; a plot seen by every team up to about 2.5 KB.
- The save: plots are about 1 KB each raw (memory `save-compaction-rebuilt9`).
- The exe's graphics per plot (landscape, fog-of-war texels, paging) are not readable here: **UNVERIFIED**, guessed
  2-8 KB.

| growth | grid | plots (+) | DLL (+) | exe graphics (+), guess | save raw (+) |
|---|---|---|---|---|---|
| +12 columns | 176 x 164 | 28,864 (+1,968, +7.3 %) | 2-5 MB | 4-16 MB | ~2 MB |
| **+24 columns** | **188 x 164** | **30,832 (+3,936, +14.6 %)** | 4-10 MB | 8-32 MB | ~4 MB |
| +36 columns | 200 x 164 | 32,800 (+5,904, +22 %) | 6-15 MB | 12-48 MB | ~6 MB |
| square | 188 x 188 | 35,344 (+8,448, +31 %) | 8-21 MB | 17-68 MB | ~8 MB |

Estimate: **under 100 MB at +24 columns**, small beside 1.6 GB private. The danger is not the plots. It is the
32-bit address space of a long late game: a 300-turn Standard soak grew 1.1 GB.

What the bench must measure on the player's COPY, original vs converted, back to back:
- virtual size, peak private and the largest free block after load and after 20 turns;
- save time and file size;
- turn times over turns 1887-1906.

## 5. G5 - who draws the new room

- **The engine** gives the new plots only a neutral start (3.1): the terrain of the row's old edge plot.
- **Python paints** (one-shot `HzGrow`), as rounds 12 / 13 change terrain in a running game.
  - [GAME] Deep Time's terrain swaps: memory `deep-time-round`. Earthworks' `hzReshape`: `worldwright-round`.
  - Calls: `CyPlot.setTerrainType(t, True, True)` / `setFeatureType`.
  - Every write goes through a rule-11 guard: not on a city plot or its 8 neighbours, not under a unit, never on an
    owned plot. On the player's map no space plot is owned or a city (CENSUS C4). Whether units stand in space was
    not checked; skip those plots and log.
- **What it paints:**
  1. **The bands of the widened east side**, re-laid by `SolGeometry`'s rules with Earth's centre fixed at
     (81.5, 81.5) and the east half-width stretched by k (inner / NEA / belt / outer / TNO / Oort by distance; belt
     asteroid features at the script's densities). Only space plots that are unowned and unimproved are touched.
     This covers the old east band and the strip.
  2. **The Sun**: `TERRAIN_SUN` disc at the new place (6.1). Its ring to depth 3 is painted
     `TERRAIN_INNER_SOLAR_SYSTEM` without features. Sunward counts places as inner-system plots within 2 of a Sun
     plot: `HzSunwardData.py` 13, 80.
  3. **The old Sun disc** (109 plots, x 7..17, y 51..61) becomes inner system.
  4. **Optional (decision 2):** Mercury (29 plots, holds the natural wonder Caloris) and Venus mirrored to the east
     beside the new Sun. Earthworks' `sol.b` then rescans VENUS.
- **Reusable from `PrivateMaps\C2C_Sol.py` v4:**
  - `ringRadii`, `SolGeometry.dist` / `discPlots` / `classify` (lines 191-555): the band rules and the disc rule;
  - `quota` / `pickSome` (571-616) for feature densities;
  - `addSpaceFeatures` (1036) for what goes where.
  - The geometry depends only on (W, H, option). A converted game and a new game match if both use the same
    "layout square + extra columns" variant (section 6).
  - Keep one shared helper so the two cannot drift: in the script, or a `HzSolLayout.py` both import, as Deep Time
    shares `HzDeepTimeRules.py` with the script.
- **What round 16's module must re-read:**
  - nothing in this game: no active record;
  - `_geometry()` and `_ids` are per session;
  - it activates by scanning `TERRAIN_SUN`;
  - `MIN_PLACES` 8, `STAGE_PCT` and the AI shares are percentages, so 312 places only make each stage take more
    fields;
  - the Swarm tab's scale must be checked with a radius-19 Sun (picture owed).

## 6. G6 - places per choice, and new games

### 6.1 Numbers
Method: `_work_r16-eng\grow_sun.py` and `grow_sun_east.py` on the exact emulation of the player's map
(`_work_census\giant_geo_opt1.json`; CENSUS C3: it matches the save). The Sun is a disc by the script's rule.
Constraints:
- every plot within ring depth D of the disc keeps one free step from cislunar space, Earth and every other body
  (Mercury, Venus, Mars, giants, moons);
- disc + ring + 3 plots stay inside the map edges.

Bands beyond the ring are re-laid around it (section 5). Places = ring plots at d <= 2 (Sunward's `RING_DEPTH` 2).

| choice | grid | Sun radius | Sun plots | ring d1 / d2 / d3 | **places (d <= 2)** |
|---|---|---|---|---|---|
| today | 164 x 164 | 5.95 | 109 | 48 / 56 / 64 | **104** |
| no growth, Sun moved to the NE outer region (130, 147) | 164 x 164 | 11.0 | 377 | 96 / 104 / 112 | **200** |
| west +12 (Sun grows in place, row 56) | 176 x 164 | 11.75 | 437 | 96 / 104 / 112 | 200 |
| west +24 | 188 x 164 | 17.5 | 973 | 144 / 152 / 160 | 296 |
| west +36 | 200 x 164 | 23.5 | 1,741 | 192 / 200 / 208 | 392 |
| **east +12** (Sun redrawn in the east band) | 176 x 164 | 14.75 | 673 | 120 / 128 / 136 | **248** |
| **east +24** | **188 x 164** | **18.75** | 1,101 | 152 / 160 / 168 | **312** |
| east +36 | 200 x 164 | 24.0 | 1,793 | 200 / 208 / 216 | **408** |

With ring depth 3 kept free as well, west results drop by 8-16 places (west +24: 280 at d <= 2, 432 at d <= 3).

Places grow with the Sun's circumference: about 8 more per ring for each plot of radius. A deeper ring (D = 3) adds
about 50 % more places at the same Sun.

### 6.2 What does NOT work
- **Inside the inner band** (the Sun kept among inner / NEA / belt plots), the best disc anywhere on today's map has
  radius 5, 104 places. That is today. Without growth, room only comes from painting the Sun into the outer region.
- **Growing rows N / S** does not widen the band the Sun sits in.

### 6.3 New games: what the map script needs
Today's ladder (`getGridSize` 80-104, cells of 4 plots): ... Huge 38, Giant 41 (164), Gigantic 44 (176). Both sides are
equal and Earth is centred.

For "same Earth, more Sun", add a map option "Sun room" (0 / +12 / +24 / +36 columns):
- `getGridSize` returns (cells + 3 / 6 / 9, cells).
- `SolGeometry` lays everything out in an H x H square at x offset 0, so Earth, cislunar space and the giants are
  identical to today. `dist()` uses `rx = ry = H / 2` about the square's centre.
- The extra columns carry the bands outward on the east, and the Sun is placed in the widened east band. Mercury and
  Venus are mirrored too (bearings 200 / 172 / 250 -> 340 / 8 / 290) if decision 2 says so. Mars sits at 15: the
  placement must keep its gap, as `grow_sun_east.py` does.
- `EARTH_OPTIONS` (128) stays. "Large Earth" keeps Sun x 0.85 only for the default layout; with "Sun room" the Sun
  radius comes from the band.
- Widths stay within what was PLAYED: 200.
- Converted and new games then match when the converter uses the same helper.

## 7. Plan and cost (shape a, method i)

| part | who | agent-days |
|---|---|---|
| engine: grow switch (define + game id), `CvMap::read` placement, new-plot raw init, onFinalInitialized counters, CyMap getter; build `rebuilt19` | engine agent | 1.5 |
| Python `HzGrow`: record remaps (Deep Time, Earthworks, Sunward if active), audit (every remapped key -> same (x, y)), painting (bands, Sun, old Sun, optional Mercury / Venus), rule-11 guard, log | Python agent | 1.5 |
| map script "Sun room" option + shared layout helper; emulator check | map agent | 1 |
| bench on the player's COPY: load, fingerprints, memory, 20 turns x 2 (plus 2 unconverted), save / reload twice, pictures of the new Sun and the Swarm tab | bench | 1.5 |
| review | reviewer | 0.5 |
| **total** | | **about 6** |

Order:
1. A throwaway engine build that only grows (no painting) and the load test on a copy. Risk 1 is decided first,
   before anything else is built.
2. If the exe refuses, the answer becomes "FEASIBLE FOR NEW GAMES ONLY" (section 6.3, about 1.5 agent-days) or the
   no-growth repaint (200 places, about 2 agent-days).

## 8. Decisions for the coordinator
1. Grow (+24 east: 312 places, about 6 agent-days) or repaint without growth (200 places, about 2 agent-days, Sun in
   the outer region of the schematic)?
2. Move the Sun alone, or mirror Mercury and Venus with it (keeps the inner planets beside the Sun; touches Caloris
   and Earthworks' Venus record)?
3. How much: +12 / +24 / +36 columns (248 / 312 / 408 places; memory per section 4)?

## 9. UNVERIFIED
- That the exe loads a DLL map whose size differs from the one it last saw. No size-bound exe data was found in the
  save, but the bench must load a converted copy.
- How the exe stores signs (CyEngine) across saves.
- Exe graphics memory per plot (section 4 guesses 2-8 KB).
- Whether Deep Time's record is active in the player's game. Likely: it activates on the first turn without a
  record, HzDeepTime.py 35-40. The save copy's BugData was not decoded.
- Whether any unit stands in space in the player's game.
- That the Swarm tab picture scales to about 300 places.
- The choke-point and property state of new plots after load.
