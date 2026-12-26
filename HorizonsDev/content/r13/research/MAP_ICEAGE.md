# MAP_ICEAGE - an Ice Age world on the C2C_Sol map (round 13, Stage 1, agent r13-map)

2026-12-05. Read-only research plus offline map generation. Nothing outside `content\r13\research\` was written.
Scratch, scripts and pictures: `content\r13\research\_work_map\` (`_work_map` below).

## 0. How the maps were made (the offline emulator, as it runs today)

- Script under test: the INSTALLED `<mod>\PrivateMaps\C2C_Sol.py` (sha1 f0e06824..., byte-identical to
  `HZ\mapfix\v3\C2C_Sol.py`, revision 3 + the 2026-11-17 ladder / sea-level / polar-start changes).
- Emulator: `HZ\mapfix\v3\proofs\` (`civstub.py` = port of the DLL's map generation; `host3.py` = Python 3 host;
  `mgu_copy\CvMapGeneratorUtil.py` is byte-identical to the live `Assets\Python\CvMapGeneratorUtil.py`, sha256 b615e40e...;
  `stubdata.py` terrains = the 102 terrains of `content\r12\research\terrains_r12.tsv` exactly; its feature list lacks
  only the 44 Horizons natural wonders, which the emulator does not place anyway).
- How to run it today: `python -B _work_map\dump_maps.py <size> <seed>...` (Python 3.11; `-B` keeps a `__pycache__`
  out of the shared proofs folder - my first run left one there, deleted again; size 3 = Standard, 6 = Giant;
  env `SOL_SEA` default 2 = medium, `SOL_CLIMATE` default 0 = temperate). It loads `host3.namespace()`,
  `install_modules()`, runs `generate_map()` + `assign_starts()` for 8 / 12 / 16 / 20 civs on the same map and writes
  every plot to `map_s<size>_seed<n>_c0_sea2.json` (4.5 s per Standard map, 7 s per Giant map). The old entry points
  (`run_py3.py <jobs> <out> [script]`, `run_py24.ps1`) still work; `run_py24.ps1` refuses paths with an apostrophe
  (copy the folder to a scratch path first, `v3\proofs\README.txt`).
- Not emulated (as before): bonuses (DLL `addBonuses`), goody huts, start normalisation, the AI's found values (a
  stand-in that ignores terrain), the Horizons natural wonders (HzAtlas). So no claim below is about bonuses.
- Data set: 8 Giant maps (seeds 1-8) and 3 Standard maps (seeds 1-3), Standard Earth option, medium sea level,
  temperate climate, generated with 14 players (Giant) / 8 (Standard). Scripts in `_work_map`: rules `shelf.py`,
  `glacial.py`; analyses `analyze_a.py`, `analyze_b.py`, `analyze_c.py`, `analyze_arid.py`, `analyze_ef.py`,
  `emu_starts.py` (start finder on the glacial map inside the emulator); pictures `render.py`; raw tables `out_*.md`;
  web sources for the dates `web_notes.txt` (Wikipedia, fetched 2026-12-05).

## A. The Sol map's Earth

### A1. Where Earth lies (PROVEN: `C2C_Sol.py` `getGridSize`, `SolGeometry`, `edgeLatitude`; emulator runs)

Earth is a round disc centred on the grid; the outer ring of the disc ("rim", `K_RIM`) is always ocean, the inside
(`K_EARTH`, "land-capable") holds all land. Row 0 is the SOUTH edge (engine y grows northwards).

| World size | Grid | Earth centre | Disc radius (plots) | Land-capable radius | Disc rows | Disc / land-capable plots | Engine latitude: grid edge / disc top row |
|---|---|---|---|---|---|---|---|
| Standard | 124 x 124 | (61.5, 61.5) | 34.5 | 31.8 | 27-96 | 3,728 / 3,168 | 25 / 14 |
| Giant | 164 x 164 | (81.5, 81.5) | 48.4 | 44.5 | 34-129 | 7,352 / 6,228 | 24 / 14 (south) and 13 (north) |

(Other sizes in `HZ\mapfix\v3\proofs\ladder_2026-11-17\out_ladder_py3.txt`: the disc top is always at engine
latitude 13-14, the grid edge at 22-31.) The start zone (`geo.startPlots`, 4,668 plots at Giant) reaches 71.6 nominal
degrees, i.e. it includes the ice band; only `goodStartPlot` keeps capitals off ice and permafrost.

### A2. Land census (PROVEN: emulator, `_work_map\out_a.md`)

| Per map (mean) | land | hills | peaks | coast (sea next to land) | open water | lake plots | land plots with a river edge |
|---|---|---|---|---|---|---|---|
| Giant (8 maps) | 2,931 (40% of the disc, exact by `LAND_PERCENT`) | 480 | 148 | 1,050 (about half in the ocean rim; seed 1: 511 of 979) | 3,359 | 12 | 563 |
| Standard (3 maps) | 1,487 | 254 | 80 | 749 | 1,487 | 5 | 244 |

Continents: Giant maps have 4-8 land areas, of which 1-3 are continents of >= 100 plots (seed list in B1).

### A3. Latitude - two different scales (PROVEN)

1. **Terrain latitude (map script only).** `SolTerrainGenerator.getLatitudeAtPlot` and `SolFeatureGenerator.getLatitudeAtPlot`
   return `geo.earthLatitude(y) = |y - cy| / (rEarth * ry)`, clipped to 1.0: 0 on Earth's equator row, 1.0 at the top
   and bottom rows of the disc. It depends on the ROW only - the Sol override drops MGU's `variation` fractal
   (`CvMapGeneratorUtil.py` `TerrainGenerator.getLatitudeAtPlot` adds it, Sol does not), so every cold line is a
   straight row. Below, "degrees" = this value x 90 ("nominal degrees"). At Giant one row is 1.86 nominal degrees;
   at Standard 2.6.
2. **Engine latitude (`CyPlot.getLatitude`).** The script defines BOTH `getTopLatitude` / `getBottomLatitude`
   (= +/- `edgeLatitude()`), so `CvMap::reset` takes them (`CvMap.cpp` 204-218) and saves them with the game
   (`CvMap.cpp` read 1373 / write 1432). `CvPlot::getLatitudeMinutes` (`CvPlot.cpp` 6550) is linear in y over the WHOLE
   grid for a map that wraps in neither direction: `y * (top - bottom) * 60 / (H - 1) + bottom * 60`, then
   `getLatitude = abs(minutes / 60)` (truncated). `edgeLatitude` = `poleLatitude() / rEarthShare`, and `poleLatitude()`
   finds the installed "Rescaled Latitude Limits" bonus XML and returns 14. Result: Earth plots get 0-14 (the disc
   edge is 13 or 14 because of truncation), integer steps of about 3.5 rows at Giant (5.4 rows per 10 nominal degrees
   = 1.5 engine degrees). Space plots get the same formula: Orbit / cislunar 0-18, inner system 0-23, outer system
   5-24, Oort cloud 21-24; a body beside Earth's equator (the Sun, Mars) has engine latitude near 0. So
   `getLatitude` is too coarse for one-row climate shifts and says nothing about which body a plot belongs to.
3. **Climate zone rows and sea variants.** `fixEarthClimate` (called in `afterGeneration`) re-sorts every row into
   polar (> 66.5 nominal) / temperate / tropical with the script latitude and swaps the polar / tropical water terrains
   to match. MGU's `placeC2CBonuses` first does the same with engine degrees (which call all of Earth tropical); the
   Sol fix overrides it.

Recommendation for every round-13 Python on Sol: compute latitude from the row, `abs(y - cy) / R`, with `cy` and `R`
stored at activation (see F1), never from `getLatitude`.

### A4. Order of generation (PROVEN: `CvMapGenerator.cpp` `generateRandomMap` 873, `addGameElements` 177-196,
`afterGeneration` 925; `CvGame.cpp` 651-672; `C2C_Sol.py`)

| # | Step | Who | Sol function |
|---|---|---|---|
| 1 | plot types (land / hills / peak / water) | script | `generatePlotTypes` -> `SolFractalWorld.generatePlotTypes` (exactly `LAND_PERCENT` of the disc is land) |
| 2 | terrain | script | `generateTerrainTypes` -> `SolTerrainGenerator.generateTerrain` (MGU `generateTerrainAtPlot` on Earth) |
| 3 | rivers | DLL | `CvMapGenerator::addRivers` (script has no `addRivers`) |
| 4 | lakes | script | `addLakes` (erases space rivers, then 1-in-160 lakes on inland Earth plots) |
| 5 | features | script | `addFeatures` -> MGU `FeatureGenerator` on Earth + `addSpaceFeatures` |
| 6 | bonuses | DLL | `CvMapGenerator::addBonuses` (script has no `addBonuses` / `addBonusType`; uses engine latitude 0-14 vs the rescaled XML) |
| 7 | goodies | DLL | `addGoodies` |
| 8 | after generation | script | `afterGeneration`: HzAtlas defer, `MGU.placeC2CBonuses` (climate rows, sea / lake terrains, bonus swaps, goody islands), `fixEarthClimate`, HzAtlas Earth wonders |
| 9 | start plots | DLL + script | `CvGame` 652 `assignStartingPlots` -> script `findStartingPlot` per player (`goodStartPlot` filter) |
| 10 | normalisation | DLL | `CvGame::normalizeStartingPlots` (2096: add river, remove peaks, add lakes, remove bad features / terrain, add food, good terrain, extras); the script overrides none |
| 11 | free units, then the Python `onGameStart` event | DLL / Python | `initFreeUnits` (672) |

**Where a glaciation pass hooks in.** Steps 1-8 all run before step 9, so anything the script does up to the end
of `afterGeneration` is the map the start finder and the normaliser see. Two hook points:

- **H1 = end of `addFeatures` (before step 6).** Bonuses are placed by the DLL on the glacial map (none under ice;
  `canHaveBonus` decides), so the thawed land comes back bonus-poor unless the thaw adds them. Shelf plots are land
  when bonuses are placed (land bonuses there, which then drown).
- **H2 = in `afterGeneration`, after `fixEarthClimate` and the HzAtlas wonders (recommended).** The baseline is the
  complete Holocene map INCLUDING bonuses and natural wonders; the pass stores each changed plot's (plot type,
  terrain, feature, variety, bonus, river flags) and hides bonuses that become invalid (bonus `-1`, restored at thaw =
  "the ice gives back the copper"). Start plots (step 9) and normalisation (step 10) then run on the glacial map.
  Natural wonder plots (`FEATURE_PLATY_*`) and their neighbours are left alone. Sea / climate-zone fixes must be
  re-run for the changed rows (the pass changes water to land and back).

Normalisation (step 10) edits plots near capitals AFTER the pass; the thaw must therefore restore a plot only if it
still holds the value the pass wrote (see G).

### A5. Earth terrain and features by latitude band (PROVEN: 8 Giant maps, `out_a.md`; temperate climate)

MGU thresholds for the temperate climate (`TerrainGenerator.__init__`; `CLIMATE_TEMPERATE` changes are 0):
ice >= 0.70 (63 deg), permafrost >= 0.633 (57 deg), tundra >= 0.60 (54 deg), taiga >= 0.55 (49.5 deg); below 49.5
degrees the terrain comes from the `rainmap` fractal ALONE - there is no latitude term. Mean plots per Giant map,
both hemispheres together:

| band (nominal deg) | 0-10 | 10-20 | 20-30 | 30-40 | 40-50 | 50-60 | 60-70 | 70-80 | 80-90 |
|---|---|---|---|---|---|---|---|---|---|
| rows (each hemisphere) | 5 | 6 | 5 | 6 | 5 | 5 | 6 | 5 | 5 |
| engine latitude | 0-1 | 1-3 | 3-4 | 4-6 | 6-7 | 8-9 | 9-11 | 11-12 | 12-14 |
| land | 264 | 433 | 473 | 606 | 435 | 316 | 266 | 127 | 12 |
| sea | 695 | 709 | 453 | 460 | 400 | 451 | 535 | 401 | 304 |
| grassland | 196 | 317 | 337 | 442 | 313 | 0 | 0 | 0 | 0 |
| plains | 29 | 54 | 62 | 76 | 54 | 0 | 0 | 0 | 0 |
| scrub / barren / rocky | 26 | 42 | 48 | 59 | 43 | 0 | 0 | 0 | 0 |
| desert / dunes / salt flats / badland | 9 | 15 | 17 | 18 | 16 | 0 | 0 | 0 | 0 |
| lush / muddy / marsh | 3 | 7 | 9 | 10 | 9 | 0 | 0 | 0 | 0 |
| taiga | 0 | 0 | 0 | 0 | 0 | 121 | 0 | 0 | 0 |
| tundra | 0 | 0 | 0 | 0 | 0 | 110 | 0 | 0 | 0 |
| jagged (cold rocky) | 0 | 0 | 0 | 0 | 0 | 30 | 0 | 0 | 0 |
| permafrost | 0 | 0 | 0 | 0 | 0 | 56 | 101 | 0 | 0 |
| ice (land) | 0 | 0 | 0 | 0 | 0 | 0 | 165 | 127 | 12 |
| forest (all four kinds) | 32 | 96 | 105 | 133 | 106 | 37 | 0 | 0 | 0 |
| jungle | 104 | 24 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| savanna / very tall grass | 34 | 49 | 53 | 66 | 48 | 0 | 0 | 0 | 0 |
| flood plains / swamp / oasis | 10 | 14 | 22 | 24 | 15 | 0 | 0 | 0 | 0 |
| polar rock features | 0 | 0 | 0 | 0 | 0 | 9 | 6 | 3 | 0 |
| reefs, kelp, sea grass (water) | 14 | 22 | 18 | 19 | 19 | 17 | 19 | 20 | 21 |
| sea ice (`FEATURE_ICE`) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Findings that matter for the design:

- Cold land is 24.6% of Earth's land today (ice 10.4%, permafrost 5.4%, tundra 3.8%, taiga 4.1%, jagged 1.0%).
- **There is no desert belt.** Desert, dunes, salt flats and scrub fall evenly from 0 to 50 degrees (rainmap only);
  salt flats are rare at Giant (7 per map) and common at Standard (51) because the rainmap grain differs. A
  "greener subtropical desert" rule must pick arid PLOTS, not a latitude band (C4).
- **There is no sea ice on Sol maps.** `FEATURE_ICE` needs polar water terrain, and the water becomes polar only in
  `afterGeneration`, after features were placed. Sea ice is free to use as a climate margin (F).
- Jungle sits at 0-20 degrees (MGU jungle latitude term), forests everywhere below 57 degrees.
- Standard maps show the same picture (`out_a.md`): cold land 28.3% (the disc is smaller, so the polar caps weigh more), same bands, 2.6 degrees per row.

## B. Shelf candidates and low-sea rules (PROVEN: `_work_map\shelf.py`, `analyze_b.py`, `out_b_s6.md`, `out_b_s3.md`)

### B1. Census (8 Giant maps)

Coast plots INSIDE the land-capable zone, by land neighbours (of 8), mean per map; the ~half of the coast that lies in
the ocean rim is excluded on purpose (the rim must stay sea: it keeps Earth closed and capitals 7 plots from space):

| land neighbours | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | all |
|---|---|---|---|---|---|---|---|---|---|
| plots per map | 176 | 131 | 157 | 81 | 26 | 6 | 2 | 0 | 579 |

Land masses and the water between them ("gap" = sea plots between the two nearest land plots, 8-connected areas as
`CvMap::calculateAreas`):

| seed | land areas | continents (>= 100 plots) | continent sizes | continent straits gap 1 / 2 / 3 / 4-6 | islands within 1 / 2 / 3 plots of a continent | islands farther |
|---|---|---|---|---|---|---|
| 1 | 5 | 1 | 2873 | 0 / 0 / 0 / 0 | 3 / 0 / 0 | 1 |
| 2 | 6 | 3 | 1527, 968, 417 | 0 / 1 / 0 / 1 | 1 / 1 / 0 | 1 |
| 3 | 5 | 3 | 1437, 862, 615 | 1 / 0 / 0 / 1 | 0 / 0 / 1 | 1 |
| 4 | 4 | 2 | 2491, 367 | 0 / 0 / 0 / 1 | 1 / 0 / 0 | 1 |
| 5 | 6 | 2 | 1476, 1441 | 0 / 0 / 0 / 0 | 1 / 0 / 1 | 2 |
| 6 | 8 | 1 | 2875 | 0 / 0 / 0 / 0 | 2 / 1 / 3 | 1 |
| 7 | 7 | 2 | 2688, 177 | 0 / 0 / 0 / 0 | 1 / 1 / 1 | 2 |
| 8 | 4 | 2 | 2747, 182 | 0 / 0 / 0 / 1 | 1 / 0 / 0 | 1 |

So: continents on the Sol Earth are mostly far apart (2 maps in 8 have a strait of 1-2 plots between continents);
small islands near a continent are common (15 within 3 plots on 8 maps). A "Beringia" exists on about one map in
four; a "Sunda" (islands joined to the mainland) on nearly every map.

### B2. Three draft rules (one pass on the Holocene map, land-capable zone only, lakes untouched)

- **S1 mild**: a sea plot with >= 4 land neighbours falls dry; straits of 1 plot between land areas of >= 8 plots are bridged.
- **S2 medium**: >= 3 land neighbours; then a second pass on that result takes sea plots with >= 5 land neighbours
  (fills the new bays); straits up to 2 plots bridged.
- **S3 bold**: >= 2 land neighbours; second pass >= 5; straits up to 3 plots bridged.

Bridges are drawn as a straight 8-connected line between the two nearest land plots. Mean per map:

| rule | size | shelf plots | % of Holocene land | bridge plots | land areas | areas >= 20 plots | largest area | lakes (enclosed water < ocean minimum) / their plots | inland seas | sea features lost (reef, kelp, sea grass) |
|---|---|---|---|---|---|---|---|---|---|---|
| Holocene | Giant | 0 | 0 | 0 | 5.6 | 2.6 | 2,264 | 9.8 / 12.0 | 0.1 | 0 |
| S1 mild | Giant | 115 | 3.9 | 0.5 | 4.9 | 2.2 | 2,372 | 10.1 / 14.9 | 0 | 18 |
| S2 medium | Giant | 288 | 9.8 | 1.0 | 3.8 | 2.1 | 2,563 | 10.1 / 16.2 | 0.1 | 46 |
| S3 bold | Giant | 422 | 14.4 | 2.1 | 2.9 | 2.0 | 2,683 | 10.0 / 14.6 | 0.1 | 65 |
| Holocene | Standard | 0 | 0 | 0 | 5.3 | 3.0 | 870 | 4.7 / 5.0 | 0 | 0 |
| S1 mild | Standard | 82 | 5.5 | 1.3 | 3.0 | 2.3 | 998 | 4.7 / 5.0 | 0 | 12 |
| S2 medium | Standard | 189 | 12.7 | 2.0 | 2.3 | 2.0 | 1,079 | 4.7 / 5.0 | 0 | 27 |
| S3 bold | Standard | 285 | 19.2 | 3.0 | 2.0 | 1.7 | 1,301 | 4.7 / 5.0 | 0 | 42 |

("Ocean minimum" = `CvWorldInfo::getOceanMinAreaSize`, 26 at Giant, 14 at Standard: `CvArea::isLake`, `CvArea.cpp` 499.)

**Recommendation: S3 bold.** It is the only rule near the real "about a sixth more land" (14% Giant, 19% Standard),
it merges most near islands into their continent (land areas 5.6 -> 2.9) and gives a real land bridge where
continents come within 3 plots. The shelf by itself makes almost no lakes or inland seas (+2.6 lake plots per Giant
map): pluvial lakes must come from the climate rule (C1). Each shelf plot gets a drowning key: second-pass plots
(farthest out) drown first, then plots by fewest land neighbours, bridges last (`shelf.py`; real order: the Bering
land bridge was covered by the sea about 11,000 years ago, Doggerland drowned between 10,000 and 7,000 years ago -
both late in the thaw, so bridges-last fits; `_work_map\web_notes.txt`).
65 reef / kelp / sea-grass features per Giant map sit on S3 shelf plots: store them, they return with the sea.

## C. Glaciation rules against the real bands (PROVEN: `_work_map\glacial.py`, `analyze_c.py`, `emu_starts.py`; `out_c_s6.md`, `out_c_s3.md`, `out_emu_starts_G2.json`)

### C1. The rule (state = function of baseline and glacial fraction f; f = 1 glacial maximum, f = 0 Holocene)

Every plot's glacial value is computed from its STORED BASELINE and f only (deterministic per-plot hash, no RNG), so
any stage can be recomputed and "thawing" = setting the plots whose value changes between two f to the new value; at
f = 0 the function returns the baseline exactly (checked: 0 plots differ on all 8 Giant maps for all four sets).
A plot moves through ice -> permafrost -> tundra -> taiga -> baseline over the stages (a pure "glacial value, then
baseline" toggle would put ice next to grassland; the coordinator can still choose it - one stored value per plot).

- **Cold lines** (MGU's four rows) move equatorwards by `shift x f` degrees: ice >= 63 - s, permafrost >= 57 - s,
  tundra >= 54 - s, taiga >= 49.5 - s. Only plots whose band changes are touched; terrain becomes the band's terrain
  (hills: 24% jagged by hash, as MGU does by dice); forests are removed under ice / permafrost / tundra, kept on taiga.
  A cold line never warms a plot.
- **Mountain ice**: peaks at or above `peak_ice` (rising to 63 as f falls) get ice terrain.
- **Cold steppe** (the mammoth steppe): a belt of `steppe x f` degrees below the new taiga line: lush -> grassland,
  muddy / marsh -> plains, 60% of forests and other vegetation features removed (by hash).
- **Dry tropics**: below 20 degrees a share `dry_tropics x f` of jungle becomes savanna (the LGM tropics were drier).
- **Low sea**: the shelf rule (B2); the dry share of the shelf is f, drowning by key order.
- **Pluvial lakes** (Great Basin type, 28-45 degrees): the 4 largest clusters of inland arid plots (>= 3 plots, no sea
  neighbour) become lake while f >= 0.5 and below the taiga line; their core (>= 3 lake neighbours) stays until f = 0.25.
  Giant maps hold about 10 such clusters per map (3-6 plots: 9.2, 7+: 0.9; `out_arid.md`), Standard about 6.
- **Green desert (thaw only)**: at 0.2 <= f <= 0.6, arid plots at 10-30 degrees turn greener (desert -> scrub, dunes ->
  desert, scrub -> plains, barren -> scrub, inland salt flats -> lake). Science check, which changes the guide: the LGM
  Sahara was DRIER than today (Lake Chad area "Kanemian dry period" 20,000-13,000 years ago); the green Sahara is the
  African humid period, about 14,600 to 6,000-5,000 years ago, i.e. the late thaw and the early Holocene. Lake
  Bonneville, by contrast, really was high in the glacial: it rose after 24,000 years ago, peaked about 17,500 years
  ago and was down to Great Salt Lake level by 13,000 (`_work_map\web_notes.txt`). So: pluvial lakes in the
  mid-latitudes at the start; the green subtropics in the middle and end of the thaw; their drying is Act II's first
  epoch.

Three parameter sets:

| set | shift (deg) | steppe belt (deg) | peaks iced from (deg) | shelf rule | dry tropics |
|---|---|---|---|---|---|
| G1 gentle | 7 | 5 | 45 | S2 medium | 0 |
| G2 glacial | 13.5 | 8 | 35 | S3 bold | 33% of jungle |
| G3 deep | 18 | 10 | 30 | S3 bold | 50% of jungle |

### C2. Plots changed at the glacial maximum (mean per Giant map)

| set | shelf | ice | permafrost | tundra | taiga | steppe | mountain ice | dry tropics | pluvial lake | all |
|---|---|---|---|---|---|---|---|---|---|---|
| G1 | 288 | 206 | 194 | 152 | 174 | 68 | 32 | 0 | 20 | 1,133 |
| G2 | 422 | 399 | 322 | 90 | 283 | 93 | 60 | 42 | 10 | 1,722 |
| G3 | 422 | 633 | 268 | 192 | 191 | 116 | 80 | 62 | 3 | 1,969 |
| G2L | 422 | 426 | 264 | 143 | 231 | 100 | 60 | 42 | 11 | 1,700 |

### C3. Thaw stages (Giant, mean of 8 maps; "cold" = ice + permafrost + tundra + jagged; starts: see C4)

| set | f | plots differing from baseline | Earth land | ice % of land | cold % of land | dry shelf | lake plots (pluvial / green) | good start plots | good + >= 8 two-food tiles | starts packable at spacing 8, mean (min) |
|---|---|---|---|---|---|---|---|---|---|---|
| Holocene | 0 | 0 | 2,931 | 10.3 | 20.5 | 0 | 0 | 1,962 | 1,671 | 28.0 (25) |
| G1 | 1.0 | 1,133 | 3,199 | 18.9 | 31.1 | 288 | 20 | 1,959 | 1,579 | 26.6 (24) |
| G2 | 1.0 | 1,722 | 3,343 | 26.6 | 40.8 | 422 | 10 | 1,747 | 1,372 | 23.2 (19) |
| G2 | 0.8 | 1,434 | 3,253 | 23.7 | 37.3 | 338 | 16 | 1,805 | 1,473 | 25.4 (23) |
| G2 | 0.6 | 1,280 | 3,166 | 18.7 | 31.2 | 254 | 19 | 1,794 | 1,470 | 26.1 (22) |
| G2 | 0.4 | 996 | 3,088 | 16.2 | 28.0 | 169 | 12 | 1,882 | 1,562 | 27.9 (25) |
| G2 | 0.2 | 660 | 3,014 | 14.0 | 22.7 | 85 | 2 | 1,913 | 1,598 | 27.9 (25) |
| G3 | 1.0 | 1,969 | 3,350 | 35.2 | 50.6 | 422 | 3 | 1,586 | 1,229 | 20.5 (15) |
| G2L | 1.0 | 1,700 | 3,342 | 27.6 | 41.6 | 422 | 11 | 1,761 | 1,407 | 24.1 (20) |
| G2L | 0.8 | 1,439 | 3,254 | 23.6 | 36.6 | 338 | 15 | 1,779 | 1,451 | 25.1 (22) |
| G2L | 0.6 | 1,273 | 3,164 | 19.6 | 32.0 | 254 | 20 | 1,802 | 1,488 | 26.1 (23) |
| G2L | 0.4 | 1,008 | 3,088 | 16.2 | 27.6 | 169 | 12 | 1,864 | 1,545 | 27.9 (25) |
| G2L | 0.2 | 643 | 3,014 | 13.3 | 23.5 | 85 | 2 | 1,917 | 1,608 | 28.0 (25) |

G2L = G2 with lobed cold lines: each column's four lines move by an extra `4 x f x lobe(x)` degrees, `lobe(x)` a smooth
-1..1 curve fixed per map (two sines, 23 and 9 plots long; `glacial.py` `lobe`). It was added after looking at the
pictures (D): with straight rows the ice margin reads as a ruler line.

Standard (3 maps, `out_c_s3.md`): Holocene ice 12.3% / cold 22.3%, packable starts 15.0 (14); G2 at f = 1: ice 30.0% /
cold 41.0%, packable 14.3 (14); G2L 30.4% / 42.9%, packable 13.3 (12) - at Standard the shelf gives back most of what
the ice takes.

**Calibration.** The USGS figure (via Wikipedia "Last Glacial Maximum"): year-round ice covered about 25% of the
land at the LGM and 10.7% today. The unmodified Sol script gives 10.3% (Giant) - the baseline share is already right, though not its geography (D) - and
G2 gives 26.6%, G2L 27.6%. **Recommend G2L** (same numbers as G2 within one point, better margin), with 5 thaw stages after the maximum (f = 0.8, 0.6, 0.4, 0.2, 0): each stage
changes 515-770 plots per Giant map (measured plot by plot between consecutive f: 720, 771, 645, 515, 660;
many plots step through two or three bands, e.g. ice -> permafrost -> tundra), out of 1,722 touched in all.

### C4. Do starts survive? (8 Giant maps)

Yardsticks: "good" = the script's `goodStartPlot` (not ice / permafrost, >= 5 non-polar non-peak land neighbours);
"decent" = good and >= 8 plots of the 20 around it with >= 2 food (terrain food from `terrains_r12.tsv`, coast 2,
jungle / swamp -1, flood plains +1); "packable" = how many decent plots can be chosen at Chebyshev spacing >= 8
(the smallest capital distance in the v3 proofs). The emulator's own start finder (`findStartingPlot` with the
stand-in found value, which ignores terrain) was also run on the G2 maximum (G2L differs from G2 by +1 packable start) (`emu_starts.py`, hook H2):

| civs | good starts, Holocene / G2 max | starts on ice or permafrost | decent starts among them, Holocene / G2 (mean, min) | smallest capital distance, Holocene / G2 |
|---|---|---|---|---|
| 8 | 64 / 64 of 64 | 0 / 0 | 5.9 (3) / 4.8 (4) | 14 / 14 |
| 12 | 96 / 96 of 96 | 0 / 0 | 9.5 (7) / 7.2 (6) | 12 / 12 |
| 16 | 128 / 128 of 128 | 0 / 0 | 13.1 (11) / 9.8 (7) | 10 / 9 |
| 20 | 160 / 160 of 160 | 0 / 0 | 16.1 (14) / 12.1 (10) | 9 / 8 |

Reading: the script's polar rule keeps every capital off the ice in every run; the start zone (4,668 plots) still
holds about 1,750 good plots at G2. What shrinks is the share of FOOD-rich starts: packable decent starts fall from
28 to 23 per Giant map (per map at G2: 26, 22, 25, 27, 19, 22, 22, 23; at G2L: 26, 23, 25, 28, 20, 24, 24, 23; at G3:
20, 23, 21, 24, 15, 21, 19, 21). So 8, 12 and 16 civilizations always find decent starts at G2 / G2L; 20 fit on 7 of
8 maps at G2 and on all 8 at G2L (worst exactly 20); G3 fails 16 civilizations on one map in 8. The stand-in found value cannot say which
plots the DLL's `AI_foundValue` would prefer (it does weigh food), so the "decent among chosen" column is a lower
bound; the packable column is the real capacity. A Stage 2 probe in the game settles it (G, open points).

## D. Preview pictures (PROVEN: `_work_map\render.py`; Giant seed 2: three continents, a 2-plot strait)

One 6 x 6 pixel square per plot, Earth disc only, north up; hills darker, forest / jungle = dark centre, peaks =
triangles, river = blue dot, dry shelf = orange edge. Legend: `preview_legend.png` (also on the sheets).

| picture (`_work_map\`) | what |
|---|---|
| `preview_seed2_G2L_sheet.png` | recommended set: maximum, the two middle stages f 0.6 and f 0.4, Holocene + legend |
| `preview_seed2_G2L_f10.png`, `_f06.png`, `_f04.png`, `_f00.png` | the same, one file per stage |
| `preview_seed2_G2_sheet.png` (+ 4 singles) | the same with straight cold lines (G2), for comparison |

Honest reading (I looked at both sheets):

- **It reads as an Ice Age Earth at the maximum**: a white sheet over the northern third of both northern land masses,
  a grey permafrost / tundra fringe, a dark taiga belt where the Holocene has grassland, fat coasts, and a shelf bridge
  that ties the eastern continent to the southern polar land. The thaw stages read as a retreat.
- **Straight rows look artificial** (G2): the ice margin is a ruler line and every band is a stripe. G2L's lobes fix
  most of it; real ice tongues down valleys would need the plot heights, which the script does not keep.
- **The Holocene end state is itself icy**: the Sol script puts ice on all land above 63 nominal degrees and permafrost
  from 57 (A5). The real Holocene has taiga and tundra there except in Greenland and Antarctica. The change from
  maximum to Holocene is therefore smaller in the far north than the player may expect; making the BASELINE greener
  (moving MGU's lines poleward in `SolTerrainGenerator` for new games) is a separate decision for the coordinator.
- The low-latitude changes (steppe thinning, dry tropics, pluvial lakes, green desert) are small at this scale: 11-100
  plots each per map, scattered, hard to see at 6 pixels. They need in-game pictures (Stage 2) to judge.

## E. Other map scripts (the pass runs at game start, after start plots exist)

Facts (PROVEN unless marked):

- 11 of the 26 PrivateMaps scripts define `getTopLatitude` / `getBottomLatitude` (Arboria 50, Inland Sea 60,
  Balanced 70, Tectonics 90 or 65, PerfectWorld, PerfectMongoose, Totestra, World, World Remixed, Planet Generator 90,
  Sol). For the other 13 `CvMap::reset` leaves `m_iTopLatitude` / `m_iBottomLatitude` at the constructor's 0
  (`CvMap.cpp` 48-49, 196-212) unless the exe passes `CvMapInitData` (defaults 90 / -90, `CvMapInterfaceBase.h` 33);
  revision 2 of Sol found latitude 0 on every plot for exactly that reason (`mapfix\v2\CHANGES.md` item 7). Whether
  the exe passes init data for a generated map is UNVERIFIED for scripts other than Sol - a game on C2C_Fractal
  that prints `CyMap().getTopLatitude()` settles it.
- MGU's own terrain bands use `|H/2 - y| / (H/2)` plus a variation fractal - ROW latitude, not `getLatitude`; scripts
  with their own climate (PerfectWorld, Totestra, Planet Generator) use their own models.
- `CyMap().getMapScriptName()` exists (`CyMapInterface.cpp` 66).

Measured on the Sol maps as a stand-in for "capitals first, pass afterwards" (G2L maximum, 16 capitals from the
emulator, mean per Giant map; `out_ef.md`):

| clamp radius N | plots the pass changes | of them within N of a capital | capitals with any change within N | capitals with new ice / permafrost within N |
|---|---|---|---|---|
| 2 | 1,700 | 189 (11%) | 14.0 of 16 | 5.8 |
| 3 | 1,700 | 376 (22%) | 15.2 | 7.1 |
| 4 | 1,700 | 616 (36%) | 15.9 | 7.5 |
| 5 | 1,700 | 883 (52%) | 16.0 | 8.0 |

6 of the 128 capitals were coastal and all 6 would lose the sea to the shelf. Recommended generic rule:

1. **Do nothing** when: the game started from a scenario / WorldBuilder file; the map is not generated by one of the
   known scripts (a whitelist is safer than a blacklist); `getTopLatitude() - getBottomLatitude() < 60`
   (no usable latitude, including the 0 / 0 case); fewer than about 100 land plots per civilization (my heuristic:
   after the clamp of 3, 49 plots per capital, too little would change to be worth a stage); fewer than 2% of land plots are ice / permafrost / tundra / taiga (the script made
   no cold zone to shift); the map holds space terrain and is not C2C_Sol (other space scenarios).
2. **Measure the lines, don't assume them**: per hemisphere and per column band, take the row where land first
   becomes taiga / tundra / permafrost / ice on the generated map, and shift THOSE rows by the set's degrees converted
   with the map's own rows per degree. That works whatever latitude scale the script used.
3. **Clamp**: no plot within N = 3 of any start plot changes (`CITY_PLOTS_RADIUS` 3, 37 plots, `CvDefines.h` 116-119:
   the capital's largest work area keeps its Holocene value); in ring 4-5 nothing becomes ice or permafrost (cap at tundra);
   no shelf within 4 of a coastal start, so a coastal capital stays coastal. At N = 3 the pass keeps 78% of its
   changes on Sol-like maps.
4. Units: at game start the settlers / free units stand on the start plots, inside the clamp - none is moved.

## F. Mid-game activation (Act II in the running game)

What a module must store at activation ("the map as it is now" = the baseline):

| item | why | size (Giant) |
|---|---|---|
| Earth frame: equator row `cy`, disc radius in rows `R`, rows per degree | all lines are rows; `getLatitude` is too coarse (A3). Measure from the plots with Earth terrains (min / max y of Earth water and land), not from the map script (importing `C2C_Sol` in a running game is UNVERIFIED) | 3 numbers |
| the four cold lines per hemisphere as rows (from the Holocene bands: the row where land first turns taiga / tundra / permafrost / ice) | epochs shift these; on a played map they are still where the script put them (workers do not change terrain) | 8 rows |
| margin lists: plot index -> class + key (row distance to its line; aridity score; lake / marsh adjacency) | an epoch walks a short list instead of scanning 26,896 plots (guide principle 3) | 2,000-3,000 entries |
| per plot, on FIRST change only: plot type, terrain, feature + variety, bonus, improvement | restore exactly; never overwrite a later change made by someone else (G) | grows with the epochs |

Margin sizes on the Holocene Giant maps (mean per map, `out_ef.md`; one row = 1.86 nominal degrees):

| margin | 1 row | 2 rows |
|---|---|---|
| cold bands (all four lines move): land plots that change band, colder / warmer | 254 / 235 | 522 / 457 |
| tree line (tundra / taiga line): land plots that cross it, colder / warmer | 66 / 63 | 137 / 124 |

| other margin (Holocene Giant map) | plots per map |
|---|---|
| arid land (desert, dunes, salt flats, scrub, barren, badland), below 49.5 deg | 231 (nearly all are edge plots: deserts are speckled, A5) |
| arid plots with <= 1 arid neighbour (green first in a wet epoch) | 116 |
| non-arid land with >= 2 / >= 3 arid neighbours (dry first in a dry epoch) | 306 / 91 |
| lake plots / land next to a lake | 12 / 81 |
| marsh, muddy, swamp, peat bog, flood plains / land next to them | 106 / 612 |
| polar sea (sea ice possible: `FEATURE_ICE` needs `_POLAR` water) | 880 |
| polar sea within 2 rows of the 66.5 deg line / temperate sea within 2 rows below it | 175 / 178 |

So a "one-row" cold epoch touches about 250 land plots plus whatever sea ice is added; a desert step should use the
aridity score (91 plots at >= 3 arid neighbours) rather than a ring around every arid plot (838 plots in ring 1).
Lake and marsh margins are small (81 and 612). The running game's map may not be the 164 x 164 Giant measured here
(it was generated before 2026-11-17's ladder, possibly 200 x 200); the census paper reads it from the save.

## G. Traps and open points

Traps (PROVEN from code unless marked):

1. **No wrap, but a disc edge.** Sol does not wrap (`getWrapX/Y` False). Every Earth rule must stay inside the
   land-capable zone: the rim is ocean by design and land in it would put capitals and AI settlers within reach of
   space (`START_MARGIN_PLOTS`). The shelf rules above already skip the rim (about half of the coast lies in it).
2. **Space is LAND.** Space plots are flat land (`SolFractalWorld`), so any "land neighbour" or area test must ignore
   non-Earth plots (my first coast count did not: the rim edge looked like coast). The same holds for lakes: the DLL
   would call an enclosed space pocket a lake; the script already removes rivers outside Earth (`addLakes`).
3. **Engine latitude is not Earth's.** Space plots get 0-24 from the same linear formula; the Moon, the Sun and Mars
   sit at Earth-like latitudes. Never use `getLatitude` to decide "polar" on Sol; and the climate must skip every
   plot that is not Earth (the scope fence in DECISIONS 4). Round 12's terraforming of other bodies changes their
   terrain, not their latitude.
4. **Hook order.** Bonuses come from the DLL BEFORE `afterGeneration`; normalisation runs AFTER the start plots. A pass
   in `afterGeneration` (H2) must store bonuses of changed plots, and the thaw must check that a plot still holds the
   glacial value before restoring it (normalisation, workers, Earthworks and events may have changed it).
5. **Climate zones and sea variants are per row.** `fixEarthClimate` sets them once; a shelf plot that drowns needs
   the right coast / polar / tropical water terrain for its row, and water next to new land must become coast
   (`placeC2CBonuses` logic). Areas must be recalculated after plot-type changes (round 12's papers: what goes stale).
6. **Rivers under ice.** River edges stay on plots that become ice (nothing removes them); the DLL draws them. Whether
   that looks wrong is a picture question (UNVERIFIED).
7. **Natural wonders**: HzAtlas places Earth wonders on specific terrains in `afterGeneration`; their plots and
   neighbours must be excluded from every change (a reef wonder on drained shelf would be invalid).
8. **Cities on doomed land.** A capital or city founded on dry shelf keeps its plot (guide: city plots never change),
   so a drowned shelf leaves one-plot island cities - intended, but the AI's found value does not know the shelf will
   drown (it will happily settle Doggerland). A warning and a found-value penalty are Stage 2 questions.
9. **Little land near the poles**: the coast taper leaves 12 land plots per Giant map at 80-90 degrees and 127 at
   70-80 (A5); the ice sheet's growth is felt at 40-63 degrees, where the people are.
10. **Lakes made from land** become water areas below the ocean minimum (26 at Giant) = lakes (`CvArea::isLake`);
    a pluvial lake that touches the sea would instead join the ocean - the rule keeps them inland.

Open points only a game run can settle (Stage 2):

- Start quality with the DLL's real found value on the G2L maximum (the emulator's stand-in ignores food), for 8, 12,
  16, 20 civs; how often the AI founds its second and third cities on shelf land.
- What bonuses the DLL places on a glacial map (H1) vs. what the H2 pass hides; whether hidden bonuses come back
  cleanly.
- Cost of a stage: 515-770 `setTerrainType` / `setPlotType` / `setFeatureType` calls per Giant map at once, plus area
  recalculation and graphics rebuild (round 12 measured single changes; a batch of 700 is unmeasured).
- Looks: ice terrain on hills and peaks, rivers across ice, the shelf coastline, sea ice at the margin.
- Whether the exe passes latitude init data for scripts without `getTopLatitude` (E).
