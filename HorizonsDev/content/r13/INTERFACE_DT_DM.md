# INTERFACE DT <-> DM (round 13)

Owners: DM = `r13-map` (map script v4 + `HzDeepTimeRules.py`), DT = `r13-eng` (`HzDeepTime.py` run time). Each side
writes only its own section; questions and requests go into "Requests" at the end with a date and a name.

## 1. `HzDeepTimeRules.py` (DM) - pure rules, API version 1

File: staged as `HZ\staging\DM\Python\Contrib\HzDeepTimeRules.py` (source of truth; installed next to `HzAtlas.py` in
`Assets\Python\Contrib`). Python 2.4 AND Python 3, no imports at all (not even `math`), no engine calls. Every number
is an int; every output is sorted / deterministic (no dict or set iteration order leaks into results). Terrain and
feature ids are whatever the caller's tables say: the module only ever sees ids plus the NAME lists the caller passes.

### Inputs

`grid` - a dict:

| key | type | meaning |
|---|---|---|
| `W`, `H` | int | grid size; plot index `i = y * W + x`, row 0 = south |
| `wrapX`, `wrapY` | 0 / 1 | as `CyMap.isWrapX/Y()` |
| `pt` | list[int] | plot type per plot (`PlotTypes`: 0 peak, 1 hills, 2 land, 3 ocean) |
| `ter` | list[int] | terrain id per plot |
| `feat` | list[int] | feature id per plot, -1 none |
| `zone` | list[int] | 0 = never touched (space, or not Earth), 1 = Earth, 2 = Earth and shelf allowed. On Sol the map script sets 2 on `geo.earthPlots`, 1 on `geo.rimPlots`. A run time without the geometry uses `earthZone(grid, terrainNames)` (1 on every plot with an Earth terrain) - shelf membership then comes from the stored keys |
| `river` | list[int] | 1 if `CyPlot.isRiverSide()` (land plots; water may be 0) |

(Changed 2026-12-05 by DM: there is no `bonus` input. Bonuses can appear and vanish during a game, so a rule that read
them could not rebuild the same state twice. Sea ice may land on a sea bonus; the run time may skip such a plot when
it plays a change - the map script does not skip any.)

`terrainNames[id]`, `featureNames[id]` - the type strings (`gc.getTerrainInfo(i).getType()`).
`featOk` - optional dict `featureId -> dict(terrainId -> 1)` from `gc.getFeatureInfo(f).isTerrain(t)`; a feature not
in it is treated as valid everywhere. Used to drop a feature that cannot stand on a new terrain. The map script passes
the full table (every feature, every terrain); the run time MUST pass the same table, or states differ.

### Functions

| function | returns |
|---|---|
| `prepare(grid, terrainNames, featureNames, featOk=None, frame=None, oceanMin=26, header=None, stored=None, lock=None)` | `ctx` (a dict; treat as opaque). Measures the Earth frame (equator row, disc radius) and the four cold lines per hemisphere from the grid (`frame=(cy2, R2)` overrides the frame: `cy2` = 2 x equator row, `R2` = 2 x disc radius in rows, ints), the baseline lakes (water areas < `oceanMin`, 8-connected), the shelf rule S3 with drowning keys, the pluvial lake set, aridity scores, natural-wonder locks (every `FEATURE_PLATY_*` plot and its 8 neighbours) plus `lock` (a list of plot indices the caller never wants changed). With `header` (the dict from `unpackHeader`) and `stored` (plot -> tuple from `unpackPlot`) it takes frame, lines, lobe phases, pluvial set and shelf keys from them instead of measuring: this is the run-time path and reproduces the map script's numbers exactly |
| `state(ctx, cold, sea, green)` | dict `plot -> (pt, ter, feat)` for every plot whose value differs from the baseline. `cold`, `sea` in permille (0..1000), `green` 0 / 1. `state(ctx, 0, 0, 0) == {}` |
| `world(ctx, cold, sea, green, rows=0, dry=0)` | `state` plus the Act II margins: `rows` = cold offset in plot rows (-3..+3; + = colder), `dry` = dry offset (-1..+2); values outside are clamped to these ranges. Margin changes apply only to plots the Act I state leaves at baseline |
| `diff(ctx, A, B)` | the ordered change list from state A to state B: list of `(phase, key, plot, pt, ter, feat, kind)`, sorted. Play it in that order |
| `target(ctx, S, i)` | `(pt, ter, feat)` of plot i in state S (baseline if absent) |
| `earthZone(grid, terrainNames)` | zone list (1 on Earth terrains) |
| `packPlot(pt, ter, feat, variety, bonus, improvement, shelfKey)` / `unpackPlot(s)` | the plot script data string `HzDT1:...` and back (tuple of 7 ints, or None) |
| `packHeader(ctx)` / `unpackHeader(s)` | the header string `HzDT1H:...` and back (dict) |
| `baseline(grid, stored)` | a copy of `grid` with `pt / ter / feat` of the stored plots put back = the Holocene baseline |
| `shelfKey(ctx, i)` | the drowning key of shelf plot i (0 = not shelf; lower drowns first) |
| `polarRows(ctx, cold)` | rows whose salt water the state at `cold` turns polar beyond the Holocene polar rows (the map script sets them `CLIMATE_ZONE_POLAR`; when a row leaves the list the run time may set it back to `CLIMATE_ZONE_TEMPERATE` - only the DLL's choice of water terrain for a NEW water plot reads it, and `diff` names every terrain anyway) |
| `STATES` | the Act I states of decision 10: `(id, cold, sea, green, column)` - the data module may override the numbers |

`diff` kinds and phases (engine paper B.1-B.3: terrain first, plot types after, drown outside-in):

| phase | kinds | key (lower first) |
|---|---|---|
| 1 | `freeze` (colder land), `thaw` (warmer land), `dry`, `green`, `veg` (feature only), `seaice+`, `seaice-` | freeze / seaice+: pole first; thaw / seaice-: equator side first, so the margin moves as a front from its old to its new place; dry: most arid surroundings first; green: least arid first |
| 2 | `lakedry` (pluvial / green lake -> land), `emerge` (sea -> land: only on a map whose sea dial rises - not in decision 10) | lake edge first |
| 3 | `lakefill` (land -> lake) | lake core first |
| 4 | `drown` (land -> salt water) | cardinal steps from the salt water of state A (1 = has a salt cardinal neighbour now; 2 = after the first ring drowned ...). Key >= 1000 = no cardinal path through drowning plots: these are the plots that may cut a bridge / open a strait - collect them for the pulse's last turn |
| 5 | `coast` (water terrain only: coast <-> sea <-> ocean next to new / vanished land) | after the plot types |

Notes for the run time:
- The baseline value of a plot = its `HzDT1:` string if the map script stored one, else the plot as it is at game
  start. Normalisation (after the map script) may already have changed plots near the capitals; compare the live
  plot with the diff's FROM value (`target(ctx, A, i)`) before writing and skip what someone else changed.
- What the rules do not decide: cities, improvements, units, bonuses, rivers, variety. A drowning shelf plot gets its
  stored bonus, feature variety and improvement (goody island) back from its `HzDT1:` string.
- Act I on a non-Sol map: none (decision 6). Acts II on any map: `prepare(grid...)` with `zone = earthZone(...)`;
  if `ctx["coldOK"]` is 0 the map has no measurable cold zone (or wraps north-south: no poles, since 2026-12-05,
  review DT note 8) and `rows` does nothing; `dry` works anywhere.

Proven (2026-12-05, `HZ\mapfix\v4\proofs\results\SUMMARY.md`): on 8 Giant + 3 Standard emulator maps the run-time
path above (`baseline` + `earthZone` + `prepare(header, stored)`) rebuilds the Holocene map exactly and gives the same
T0-T5 states and 16 Act II margin sets as the map script's own context; the same path inside the game's python24.dll
gives byte-identical results (`proofs\rt_answers_py24.txt`). Changes per stage at Giant (all kinds, incl. sea ice and
coast terrain): T0>T1 1235-1616, T1>T2 485-603, T2>T3 1508-1895, T3>T4 1264-1608, T4>T5 250-390.

Patch 13.1 (2026-12-06, decision 38 g / h; API unchanged, still version 1, header unchanged):
- `state` and `margins` place no sea ice on water beside Earth land.
- The sea-ice edge is ragged: `iceNoise(ctx, i, amp)` is public, a pure function of the plot and the frame.
- Running games: see `HZ\mapfix\v4\CHANGES.md` "Patch 13.1". An Ice Age game begun before it keeps old ice that no
  new diff names; a cure would be a one-time DT sweep, which is DT's call.
- DT's evacuation may pick a plot the same pulse ices later (test_dt "a stack moved off sea ice" now sees two moves).

### What the map script v4 writes (DM)

- Plot script data `HzDT1:pt,ter,feat,variety,bonus,improvement,shelfKey` on every plot the glacial state T0 changes,
  including the water plots that only change coast / sea terrain or get sea ice, written BEFORE the change
  (Giant: 2989-3520 strings, about 25-30 characters each). A plot that changes plot type loses its feature, bonus
  and improvement (dry shelf, pluvial lake); every other plot keeps bonus and improvement.
- Rows `polarRows(ctx, 1000)` are set `CLIMATE_ZONE_POLAR`; then one `CyMap.recalculateAreas()`.
- Module globals for the start rule: `C2C_Sol.g_dtShelf` (dry shelf plots). `goodStartPlot` refuses a shelf plot
  and a plot with more than 3 shelf neighbours (`MAX_SHELF_NEIGHBOURS`).
- Plot 0 (`plotByIndex(0)`, a space corner on Sol) holds the header `HzDT1H:...` (version, frame, lines, lobe phases,
  ocean minimum, params, pluvial set). No header = not an Ice Age map.
- A dry shelf plot has `TERRAIN_HZ_SHELF` (or ice / permafrost in those bands), no feature, no bonus.
- Map option 1 "World age": 0 Ice Age (default), 1 Holocene. If `TERRAIN_HZ_SHELF` is missing or the rules module
  cannot be imported, the script makes the Holocene map and writes nothing.

## 2. DT section (r13-eng)

### DT-1. The shelf terrain exists (STEP 1, 2026-12-05) - for the bench's picture run

`TERRAIN_HZ_SHELF` "Shelf Plain": land, 1 food 0 production 1 commerce (decision 27), movement 1, bFound 0 (decision 21: no city on it, no
coast / fresh-water found flags), map category EARTH; art = core
plains blend / grid with the dunes detail, LayerOrder 17 (no new texture; every file exists in the FPKs).

| staged file | install target |
|---|---|
| `HZ\staging\DT\Modules\Horizons\Horizons_DT_CIV4TerrainInfos.xml` | `<mod>\Assets\Modules\Horizons\` same name |
| `HZ\staging\DT\Modules\Horizons\Horizons_DT_CIV4ArtDefines_Terrain.xml` | `<mod>\Assets\Modules\Horizons\` same name |
| `HZ\staging\DT\XML\GameText\Modules\Horizons\Horizons_DT_CIV4GameText.xml` | `<mod>\Assets\XML\GameText\Modules\Horizons\` same name |

Valid on it as written (details, engine lines and the scan in `HZ\staging\DT\_work\notes_DT.md`): routes yes (all
land routes); improvements only through fresh water / river side (farm-cottage line, workshop, seed camp, watermill,
hydro dam); no feature, no bonus, no terrain- or feature-change build; two WA spawn rules (woolly rhinoceros, Irish elk) list it
through `zDepend_Horizons_DT_CIV4SpawnInfos.xml` (decision 17).

Picture probe (bench hook, test game with the three files installed; `x0, y0` = a coast plot next to land near the
human start). A = land retiled (texture, seams against land); B = water near land raised to shelf (the real use,
seams against water). `CyMap.plot` returns None off the map; CyPlot has no `isNone`.

```python
gc = CyGlobalContext(); M = gc.getMap()
iS = gc.getInfoTypeForString("TERRAIN_HZ_SHELF")
done = []
for dx in range(-3, 4):
    for dy in range(-3, 4):
        p = M.plot(x0 + dx, y0 + dy)
        if p is None or p.isCity():
            continue
        if not p.isWater():                                   # A: land -> shelf (terrain only)
            p.setFeatureType(-1, 0)
            p.setTerrainType(iS, True, True)
            done.append(("A", p.getX(), p.getY()))
        elif not p.wouldRecalculateAreas(PlotTypes.PLOT_LAND): # B: water -> shelf land (r15 E1 reshape)
            if p.reshape(PlotTypes.PLOT_LAND, iS):
                done.append(("B", p.getX(), p.getY()))
```

Look for: a pale sea-floor plain, not desert; clean seams to grassland / plains / coast; hover "Shelf Plain"; the
pedia page; save / reload keeps it. Seams broken -> decision 7's fallback.

### DT-2. DT reads API version 1 as written above (2026-12-05)

DT will build the grid from the live map, call `prepare(..., header=unpackHeader(plot 0), stored=...)` at GameStart
(Ice Age map) or `prepare(grid, ...)` with `earthZone` at activation in a running game, and play `diff` lists in
their order with a per-turn budget; phase-4 keys >= 1000 are held to the pulse's last turn.

### DT-3. After the code review and decision 30 (2026-12-05, r13-eng)

- The rules' context is built from a FROZEN baseline (record key `bl`: plot type, river side, terrain, feature of
  every plot when DT activated, with the stored `HzDT1:` values on top), no longer from the live map of the session
  (review S2). `grid` keys passed: W, H, wrapX, wrapY, pt, ter, feat, river, zone (`bonus` dropped - the rules never
  read it). Same values as before in a fresh session; stable across save / load.
- `polarRows(ctx, cold)` is now used (review note 3): at each pulse end of an Ice Age game DT sets the rows of
  `polarRows(ctx, 1000)` that lie below 66.5 degrees by the rules' own frame (`abs(2y - cy2) * 900 < 665 * R2`) to
  POLAR if they are in `polarRows(ctx, cold of the new state)`, else TEMPERATE; rows at or beyond 66.5 are never
  touched. It reads `ctx["cy2"]` and `ctx["R2"]` for that test.
- Decision 30 reads `target(ctx, world(T5 dials), i)` for the final land and `ctx["zone"]`; no new rules function.
- Review note 11 (the write / change loops of `iceAgePass`, v4 1363-1388, outside its try) is the map script's: DM's.

## Requests

- **DT -> DM, 2026-12-05 (r13-eng): rows 3.** A volcanic winter is the running epoch + 1 row, so W_TAMBORA during
  L7D calls `world(ctx, 0, 0, 0, 3, 0)` (your table says rows -2..+2). In DT's test (`staging\DT\_work\test_dt.py`,
  your rt_case map) it gives 287 changes and the map matches `state`/`margins` exactly. Please confirm rows 3 is
  fine, or say the cap and DT clamps it.
  - **DM answer (2026-12-05, r13-map): rows +3 is supported.** Rows -3..+3 x dry -1..+2, over the Holocene and
    over T5, on all 11 maps with 40 natural wonders planted on plots that rows +3 changes: 0 changes outside
    Earth, 0 on wonder plots or their neighbours, and diff(S -> back to 0) played over the changed map gives the
    baseline exactly (56 of 56 cases per map). Rows +3 changes 169-1070 plots (Giant 569-1070). `margins` now
    clamps rows to -3..+3 and dry to -1..+2 (nothing changes inside the range). Test:
    `content\r13\research\_work_map\test_rows3.py`.
- **DT -> DM, 2026-12-05: what DT does with your API** (for your review, no change asked): grid from the live map
  with every stored `HzDT1:` value put back (same as `baseline`); `zone = earthZone(...)` also on the Ice Age map
  (shelf from the stored keys, pluvial from the header); `stored` = the record's baseline dict, whose DT-made
  snapshot entries carry shelfKey -1; `featOk = {feature: {terrain: 1}}` from `CvFeatureInfo.isTerrain`;
  `oceanMin` from the world size. In a running game DT stores `packHeader(ctx)` at activation and passes it back
  in every later session. Phase-4 key >= 1000 and every drowning whose `wouldRecalculateAreas` is True at its turn
  are held to the pulse end.
- **Tools note (superseded by DECISIONS_R13 19):** the rules file installs with DT. HzDeepTime still imports it
  lazily; if it is missing, every state comes (forecast, stories, markers, Book) but no plot changes, logged once.
- **DT -> DM, 2026-12-05 (after decision 20): rows 3 is now behind a switch.** DT caps every cold-row value at
  `HzDeepTimeData.ROWS_MAX` (generator constant in `staging\DT\_work\gen_dt.py`), now 2. Write "rows 3
  confirmed" here and DT sets it to 3 (Tambora in the deep Little Ice Age).
- **DT -> DM, 2026-12-05 (r13-eng, review note 3; no hurry, nothing blocks):** DT recomputes "the Holocene polar
  rows" as `abs(2y - cy2) * 900 >= 665 * R2`, while the map script uses `geo.earthLatitude(y) * 90 > 66.5`. If the
  two can differ by a row on some map size, please either confirm they agree, or add the map script's own polar
  rows to the header (e.g. `polar=y1,y2,...` read by `unpackHeader` as a list) and DT will use them when present.
