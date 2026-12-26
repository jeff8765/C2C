# r10-art-a - model group A (solar ground): hand-back, 2026-11-16, UPDATED 2026-11-17 (section 0 first)

`HZ` = `<mod>\HorizonsDev`, `A3D` = `HZ\art3d`, `OUT` = `A3D\out\r10`. Nothing installed, nothing staged, no game,
bench or shared tool touched. All five models are built, verified and previewed; none has been seen in the game.

## 0.4 UPDATE 2026-11-17 late morning - ONE merged band model per solar Type (picture run rc3_gfx7, decision 40 context)

The game draws only one of the three band pieces whatever the productions are called, and places a model at the
PLOT CENTRE's ground height (d1_m_close: the -40 legs became tall stilts on the falling front of a hill tile). So
each band Type now has `<stem>_band.nif`: ONE model in TILE coordinates (origin = tile centre, plot 180), the band
continuous across the front, drawn by one ArtRef at translate 0,0, scale 1, no rotation, no KFM, no ground scalars.

| Type | file | what | tris (= sum of the 3 pieces) | bounds x / y / z |
|---|---|---|---|---|
| SOLAR_PANELS | `hz_impr_solar_panels/hz_impr_solar_panels_band.nif` | 4 rows x 6 fixed-tilt tables (25.8 wide, gaps 3) | 1,056 | -85..85 / -86.6..-36.2 / -6..6.5 |
| HZ_PHOTOVOLTAIC_PARK | `hz_impr_photovoltaic_park/hz_impr_photovoltaic_park_band.nif` | 15 N-S tracker rows (11.5 apart) x 2 segments, ONE inverter hut (front of the east row) | 830 | -83.5..84 / -87..-36 / -6..7.2 |
| HZ_TANDEM_SOLAR_PARK | `hz_impr_tandem_solar_park/hz_impr_tandem_solar_park_band.nif` | 5 rows x 6 tables (27 wide), the two battery containers at both ends of the front row | 1,044 | -85..85 / -87.5..-35.9 / -6..7.6 |
| COLONY_SOLAR_ARRAY | `hz_impr_colony_solar_array/hz_impr_colony_solar_array_band.nif` | A1's band on ballast sleds, gold foil | 1,248 | -85..85 / -87.2..-35.8 / -6..6.5 |
| HZ_RECTENNA_FIELD | `hz_impr_rectenna_field/hz_impr_rectenna_field_band.nif` | 3 rows x 6 mesh screens (cutout, two-sided) | 900 | -85..85 / -78.7..-44.3 / -6..13 |

All paths under `Art/Terrain/Horizons/`; each band shares its Type's existing `<stem>.dds`. Supports are now SHORT:
posts, sleds, hut and container walls end at z -6 (`BAND_BASE` in `scenes\_r10_solar_common.py`); panel rows stay
low (3.0-4.4 above the origin, A5 6.6). On a tile whose front falls away the rows therefore hover over the slope
without stilts (the choice asked for); there is NO ground-following option in the kit or the plot-art file that has
worked for our models (`bForceGround` is the crop decals' flag, unproven for 3D models and not used). The piece files
and the art-define combined models are unchanged (pieces with -40 legs; unused this round).

Built by the Types' own scripts (`band()` in each `scenes\hz_impr_<stem>.py`), verified: `nifkit.write` round trip +
verify on each, then `python scenes\_r10_solar_compare.py` -> `ALL VERIFIED` (now 28 NIFs + 8 DDS). Previews
`OUT\<stem>\<stem>_band_preview.png` (close oblique beside the modern mine, three plots at game zoom, coast-like and
hill ground with the band at the centre height, terrains): one unbroken band of panels across the front half.

STAGING (done 2026-11-17 ~11:10, after `R10\engine\rc3run\F9A_DONE.txt` appeared): the four GS bands copied to
`staging\GS\Assets\art\Terrain\Horizons\<stem>\<stem>_band.nif`; the RECTENNA's band went to
`staging\GL\Assets\art\Terrain\Horizons\hz_impr_rectenna_field\` because that is where its pieces and texture are
staged (same `Art/...` path; one folder in two batches would collide). Each copy re-verified with `nifkit.verify`
and byte-compared with the source (identical); the staged `<stem>.dds` textures were already byte-identical to the
current ones (no re-copy needed). Script: scratchpad `stage_band.py` (copy + verify + compare). Validator:
`python tools\validate_r10.py HZ\staging\GS` -> ERRORS 0, WARNINGS 1 (missing pedia text
`TXT_KEY_IMPROVEMENT_HZ_SOLAR_PANELS_PEDIA` - the writers', not art); `... HZ\staging\GL` -> ERRORS 0, WARNINGS 2
(same-home pairs NW / CE, not art). Pieces stay staged, unused.

## 0. UPDATE 2026-11-17 - fixes from the rc3_gfx2 pictures (decision 36). This section wins over sections 1-7.

Nothing staged or installed; no game. Verify pass after all rebuilds: `python scenes\_r10_solar_compare.py` (from
`A3D`) -> `ALL VERIFIED` (23 NIFs + 8 DDS: the five solar Types and the three new models).

**0.1 Solar band pieces deeper, legs longer (same file names and paths - `layer_models.tsv` rows unchanged).**
All five Types rebuilt; every leg / sled / hut / container wall now runs to z **-40** (was -14; d1_h_close showed
the -14 legs ending in the air on the hillside). Pieces deepened to about 50 (y -86..-34 of the plot at translate
y -4: still 4 clear of the centre square), widths unchanged (side pieces do not grow toward CW / CE):

| Type | rows per piece | piece y extent | tris (3 pieces) |
|---|---|---|---|
| A1 Solar Panels | 4 rows x 2 tables (pitch 14.5) | -25.1..25.1 | 1,056 |
| A2 Photovoltaic Park | 5 N-S rows x 2 segments, 25 long each; hut moved to the front | -25.5..25.5 | 830 |
| A3 Tandem-Cell Solar Park | 5 rows x 2 tables (pitch 11.5); batteries on the front row | -26..25.6 | 1,044 |
| A4 Colony Solar Array | A1's 4 rows on sleds | -25.7..25.7 | 1,248 |
| A5 Rectenna Field | not asked: depth unchanged (3 rows), legs to -40 | -16.2..16.2 | 900 |

Triangles now exceed plan section 7's 900 for A1, A3, A4 (the extra rows); I kept the posts rather than thin them
(they are what reads as "panels on frames"). Look: `OUT\_compare_grassland.png` - the front half of the tile reads
as a field of panels. The writers must RE-COPY the solar files into staging (all 25 changed; same names).

**0.2 New models** (one NIF + one 128 DXT1 texture each, in `OUT\<name>\`, previews `<name>_preview.png`):

| file stem | for | what | tris | bounds x / y / z |
|---|---|---|---|---|
| `hz_impr_wind_turbine` | Wind Turbine (MODERN_WINDMILL), land, NE | white tapered tower sunk to z -40, no ground disc, no hut; nacelle (yawed 20 deg), spinner, three 28-long blades with grey edges and red tips; hub z 68, top tip z 95.6 = the live windmill_mod.nif as drawn (side by side in the preview) | 90 | -23.4..21.9 / -13.2..5.4 / -40..95.6 |
| `hz_impr_offshore_turbine` | Sea Mill, Offshore Wind Farm, NE | the same top on a monopile: dark pile z -30..-1, yellow transition piece -1..8 with a boat ladder, octagonal grey deck r 4.6 at z 8, tower 8..66; origin = water surface | 140 | -23.4..21.9 / -13.2..5.4 / -30..95.6 |
| `hz_impr_groundwater_well` | Groundwater Well, CW | galvanised water tank r 5.8 on four legs (top 25.2), steel casing with a green electric pump, rising main, down-pipe, concrete stock trough with water; legs / casing / trough walls to z -54 | 196 | -12.8..14.3 / -10.3..11.6 / -54..25.2 |

Static (no KFM): the kit writes no animation. Scripts: `A3D\scenes\hz_impr_wind_turbine.py` (writes both
turbines), `A3D\scenes\hz_impr_groundwater_well.py`; helpers `A3D\scenes\_r10_single_common.py`.

**0.3 Rows for `R10\engine\gfx\layer_models.tsv` (the drawing agent's; I did not edit it).** Columns type / piece /
nif / kfm / scale / translate / rotate / era / source / scalars:

    MODERN_WINDMILL	-	Art/Terrain/Horizons/hz_impr_wind_turbine/hz_impr_wind_turbine.nif	-	1	4,4	-	-	r10-art-a handback 0.3	-
    SEA_MILL	-	Art/Terrain/Horizons/hz_impr_offshore_turbine/hz_impr_offshore_turbine.nif	-	0.8	4,4	-	-	r10-art-a handback 0.3 (smaller than the farm, as the live 0.75 vs 1.0)	-
    HZ_OFFSHORE_WIND_FARM	-	Art/Terrain/Horizons/hz_impr_offshore_turbine/hz_impr_offshore_turbine.nif	-	1	4,4	-	-	r10-art-a handback 0.3	-
    GROUNDWATER_WELL	-	Art/Terrain/Horizons/hz_impr_groundwater_well/hz_impr_groundwater_well.nif	-	1	-5,0	-	-	r10-art-a handback 0.3 (centred model: the OilWell OVERRIDE translate -8.3,-3.4 and scale 0.8 must NOT apply - both written out)	-

Optional, for the drawing agent to judge (site f, the atomic Windmill): the live Windmill's atomic+ ArtRef is the
same `WindMill_mod.nif` with the disc and hut. Two era rows would give it our turbine:

    WINDMILL	-	Art/Structures/Improvements/WindMill/WindMill.nif	-	-	4,4	-	C2C_ERA_ANCIENT,C2C_ERA_CLASSICAL,C2C_ERA_MEDIEVAL,C2C_ERA_RENAISSANCE,C2C_ERA_INDUSTRIAL	r10-art-a 0.3 (live stone windmill kept)	-
    WINDMILL	-	Art/Terrain/Horizons/hz_impr_wind_turbine/hz_impr_wind_turbine.nif	-	1	4,4	-	C2C_ERA_ATOMIC,C2C_ERA_INFORMATION,C2C_ERA_NANOTECH,C2C_ERA_TRANSHUMAN,C2C_ERA_GALACTIC,C2C_ERA_COSMIC,C2C_ERA_TRANSCENDENT,C2C_ERA_FUTURE	r10-art-a 0.3	-

(the era lists are the live ones, `CIV4PlotLSystem.xml` 15944 / 15952). The live art defines of Wind Turbine, Sea
Mill and Groundwater Well (core `CIV4ArtDefines_Improvement.xml` 293 / 727 / 411) stay as they are: the new models
reach the game only through these rows (as complementaries). `HZ_OFFSHORE_WIND_FARM` is a new Type: its batch (GW,
`r10-wr-lwo`) may also point its art define at the offshore turbine, fScale 1.0.

**0.3b Staging (writers' folders; I did not copy).** Copy `<stem>.nif` + `<stem>.dds` (no png / preview / report)
to `staging\<B>\Assets\art\Terrain\Horizons\<stem>\` and verify the copies (`python A3D\nifkit.py verify ...`,
`python A3D\texkit.py verify ...`): wind turbine and groundwater well with the batch that re-tags those live Types
(GX, `r10-wr-xs`); offshore turbine with GW (`r10-wr-lwo`). Solar: GS (four Types) and GL (rectenna) as in section
4, all files again.

**0.5 Correction to section 3:** my spec said three productions of the SAME name (after the live `WaterWorkedProd`).
Wrong: same-named productions are alternatives, so only one piece drew in rc3_gfx2 (ENGINE_GFX_BUILD 4c). The
generator now names them `_SW / _S / _SE`; nothing else in section 3 changes.

**0.6 What a game picture must settle:** the turbine's height and blade reading beside the live one (the preview
puts them level; on snow the blades rely on their grey edges); on a hill the tower sinks into the slope without a
disc (nothing to float); the offshore turbine with the game's water plane (pile seen at half strength under it, the
yellow piece at the surface) beside Fishing Boats; the well at the CW home beside a farm (it is 27 wide: about 18 px
at the default zoom - a grey tank and a light trough); the solar bands deeper - with a mine the band now meets the
mine's front heaps (y -76) over more of its depth.

## 1. What I made

Five Types, each = THREE piece NIFs (south-west, south, south-east of the front band) + ONE combined NIF (the three
pieces at their band positions around the plot centre = the art define's model) + one 256 texture. All in
`OUT\<name>\`.

| id | Type | name (folder / file stem) | look | tris (3 pieces = combined) | texture | piece bounds x / y / z |
|---|---|---|---|---|---|---|
| A1 | IMPROVEMENT_SOLAR_PANELS | `hz_impr_solar_panels` | 3 east-west rows x 2 fixed-tilt tables (27 deg, facing the camera), bright polycrystalline blue, silver frames, 4 posts per table | 264 + 264 + 264 = 792 | 256 DXT1, 43,832 B | +-25 / -17.4..17.6 / -14..6.5 |
| A2 | IMPROVEMENT_HZ_PHOTOVOLTAIC_PARK | `hz_impr_photovoltaic_park` | 5 NORTH-SOUTH single-axis tracker rows (2 segments each) turned 30 deg east, navy monocrystalline with white cell corners; white inverter hut in the SE piece | 280 + 280 + 270 = 830 | 256 DXT1, 43,832 B | +-25 (hut to 25.5) / +-20 / -14..7.2 |
| A3 | IMPROVEMENT_HZ_TANDEM_SOLAR_PARK | `hz_impr_tandem_solar_park` | 4 dense east-west rows of dark violet bifacial tandem tables, 35 deg, raised (low edge 4.4) so the ground shows under and between them; white battery container at the outer end of the SW and SE front rows (two in all) | 270 + 288 + 270 = 828 | 256 DXT1, 43,832 B | +-28.3 / -18..18.3 / -14..7.6 |
| A4 | IMPROVEMENT_COLONY_SOLAR_ARRAY | `hz_impr_colony_solar_array` | A1's geometry; dark gunmetal cells with a dust film, gold-foil rims / edges / undersides, dust-grey posts on ballast sleds (no posts in the soil) | 312 x 3 = 936 | 256 DXT1, 43,832 B | +-25 / -18..18 / -14..6.5 |
| A5 | IMPROVEMENT_HZ_RECTENNA_FIELD | `hz_impr_rectenna_field` | 3 rows x 2 open wire-mesh dipole screens at 45 deg, z 6.6-13, on thin posts; ALPHA-CUTOUT, two-sided; the crop shows through | 300 x 3 = 900 | 256 DXT5, 87,536 B | +-27.5 / +-16.2 / -14..13 |

Files per Type: `<name>.nif` (combined), `<name>_sw.nif`, `<name>_s.nif`, `<name>_se.nif`, `<name>.dds` (+ `.png`
master), `<name>_preview.png`, `report.txt`. Every NIF: one or two NiTriShapes sharing the one texture; A1-A4 one
opaque part (8 blocks), A5 an opaque `posts` part + a `mesh` part (cutout = alpha 0x12ED threshold 128, stencil
draw-both; 15 blocks). Comparison sheets: `OUT\_compare_grassland.png`, `_compare_desert.png`, `_compare_barren.png`,
`_compare_lunar_regolith.png`.

Budget against plan section 7 (150-900 triangles per model, one 128/256 texture): A4 is 936 (the ballast sleds; the
posts are already triangular there); the others 792-900. Per piece 264-312.

Rules kept (plan section 7, `A3D\README.md` "no slabs"): no plate, no flat base, no ground decal at all; every post,
sled, hut and container wall runs on down to z -14 below the piece origin (so a piece on falling ground never shows a
floating foot); panels start 3.0 (A1/A4), 4.0 (A2), 4.4 (A3), 6.6 (A5) above the origin (flat plots vary +-2); rows
have gaps, posts and ground between them; origin = each piece's own centre on the ground; fScale 1.0, world units.

## 2. How to regenerate and check (from `A3D`, about 30 s each)

    python scenes\_r10_solar_live.py                 (once: copies the live stand-ins mine / modern mine / town /
                                                       condenser / soltown + textures from the FPKs to OUT\_live)
    python scenes\hz_impr_solar_panels.py
    python scenes\hz_impr_photovoltaic_park.py
    python scenes\hz_impr_tandem_solar_park.py
    python scenes\hz_impr_colony_solar_array.py       (imports A1's rows)
    python scenes\hz_impr_rectenna_field.py
    python scenes\_r10_solar_compare.py               (verify pass over all 20 NIFs + 5 DDS, then the comparison sheets)

Shared code: `A3D\scenes\_r10_solar_common.py` (geometry, painting, write_type, the dithered cutout texture writer,
the review sheets); it imports `Atlas`, `Builder`, camera helpers read-only from round 8's
`scenes\_r8_gfx_improvements_common.py` (not edited).

**Checks run, with results.** Every NIF is written by `nifkit.write`, which re-reads it from disk, checks the PyFFI
round trip is byte-identical, compares every block field by field with what was meant, and runs `nifkit.verify`
(counts, index ranges, degenerate triangles 0, unit normals, bounds, texture present beside the NIF, power-of-two).
`python scenes\_r10_solar_compare.py` then re-verifies every file on its own: **`ALL VERIFIED`** (20 NIFs, 5 DDS;
last run 2026-11-16 after the final rebuild). Textures: `texkit.verify_dds` on each (full 9-level mip chain, header
0xA1007 / 0x401008, decodes, PSNR vs master 37-41 dB colour). The A5 texture's levels 1-8 have DITHERED alpha
(`save_cutout`: averaged coverage turned into a 4x4 ordered 0/255 stipple) so a fine wire mesh tested at alpha > 128
does not vanish in the small levels; level 0 is the master unchanged.

## 3. What the plot-art generator needs (for its owner; I did not edit `R10\engine\gfx\make_layer_lsystem.py`)

**Important first:** once the writers' art defines point at my combined NIFs (`r10-wr-xs` re-runs `gen_gs.py`), the
generator as it is today would draw the combined model through `DEFAULT_SCALE['BAND'] = 0.45` at `Translate 0,-4`:
a shrunk band in the wrong place. So one of the two changes below is needed for these five Types.

**Preferred: three leaves + three productions per Type** (each piece follows the ground under its own centre):

| | sw | s | se |
|---|---|---|---|
| NIF | `Art/Terrain/Horizons/<name>/<name>_sw.nif` | `..._s.nif` | `..._se.nif` |
| `<Translate>` (grid units, 1 = about 15) | `-4,-4` | `0,-4` | `4,-4` |
| `<Scale>` | none (1.0) | none | none |
| `<Rotate>` | none (authored facing south, toward the camera) | none | none |

- Leaf per piece: `Leaf_HzLayer_<TYPE>_<SW|S|SE>_4x4`, Width 4, Height 4, `bNotBFS:1`, RegionTest `0NW` (as the proven
  homes; see game question 6 for `1NW`).
- ArtRef in each leaf: `Name="goal:IMPROVEMENT_<TYPE>"`, `Improvement` = the Type, `bIsPartOfImprovement:1`,
  `bApplyRotation:1`, `NIF:` as above, NO `KFM` (static), NO `bForceGround` and NO `bZMode_Ground` (those are for the
  flat crop decals; `bZMode_Ground` turns off depth write / test, which would break 3D rows).
- Three productions `From="PLOT_ROOT"` with the Type in `Improvement`, `bNotBFS:1`, one `<To>` each with its
  translate - the same pattern as the live five `WaterWorkedProd` productions (`CIV4PlotLSystem.xml` 16069-16103),
  which shows several productions of one Type all expand.
- Types and stems: `SOLAR_PANELS` -> `hz_impr_solar_panels`; `HZ_PHOTOVOLTAIC_PARK` -> `hz_impr_photovoltaic_park`;
  `HZ_TANDEM_SOLAR_PARK` -> `hz_impr_tandem_solar_park`; `COLONY_SOLAR_ARRAY` -> `hz_impr_colony_solar_array`;
  `HZ_RECTENNA_FIELD` -> `hz_impr_rectenna_field`.
- Fit: the pieces' y extent is at most -20..20 around their centre at y = -60, so the nearest edge is at -40: 10 clear
  of the centre square (|y| < 30) as plan section 7 asks; x reaches at most +-88.3 (A3), inside the plot's +-90. No
  per-Type translate correction is needed.
- A shape for the generator: a table `PIECES = {'SOLAR_PANELS': 'hz_impr_solar_panels', ...}`; for a Type in it,
  emit three leaves / productions from the stem instead of the one art-define leaf, and drop it from the
  PLACEHOLDER list.

**Minimum fall-back (one line per Type in `OVERRIDE`):** `(1.0, (0.0, 0.0), 'combined band model')` - the art define's
combined NIF at the plot centre, unscaled, draws the band at the right place; but rigidly, so on a hill or coast the
outer pieces can float or sink by the plot's relief (no per-piece ground following).

## 4. For the writers

- `r10-wr-xs` (GS): your names match (`hz_impr_solar_panels`, `hz_impr_photovoltaic_park`, `hz_impr_tandem_solar_park`,
  `hz_impr_colony_solar_array`; art define NIF `Art/Terrain/Horizons/<name>/<name>.nif`, fScale 1.0). I did NOT copy
  into `staging\GS` (not my folder). Copy per Type, from `OUT\<name>\`: `<name>.nif`, `<name>_sw.nif`, `<name>_s.nif`,
  `<name>_se.nif`, `<name>.dds` (no png / preview / report) to `staging\GS\Assets\art\Terrain\Horizons\<name>\`, then
  verify the COPIES (`python A3D\nifkit.py verify <copy>`; `python A3D\texkit.py verify <copy.dds>`). The piece NIFs
  must be shipped too: the art define names only the combined one, the plot-art file names the pieces.
- `r10-wr-lwo` (GL, Rectenna Field): stem `hz_impr_rectenna_field`, art define NIF
  `Art/Terrain/Horizons/hz_impr_rectenna_field/hz_impr_rectenna_field.nif`, fScale 1.0, same five files into
  `staging\GL\Assets\art\Terrain\Horizons\hz_impr_rectenna_field\`. Your hand-back does not yet name an art define
  for it.
- No buttons made (the GS hand-back says painted buttons are a later job).

## 5. Where I left the plan, and why

- Each Type ships a FOURTH NIF (the combined one) besides the three pieces: an art define has one NIF and the writer
  points it at `<name>.nif`; the combined model also serves the pedia and the fall-back above.
- A2 "turned 30 degrees" read as the tracker's turn (panels tilted 30 deg toward the east about a north-south axis),
  with the rows running north-south - the real layout, and the silhouette that differs most from A1.
- A3 is 36 deep, not 44 (four rows at pitch 10.5 fill it); 58 wide as planned. "Two battery blocks" = one per side
  piece. Its cells came out lavender in the first version and were darkened (now dark violet at game zoom,
  `_compare_grassland.png`); thin silver rails top and bottom of each row are kept so the rows separate on dark
  ground.
- A4 936 triangles (plan cap 900) for the sleds; posts triangular there. A4's centre stand-in in the previews is the
  modern mine (no lunar mine model extracted).
- A5 mesh is a single two-sided quad per screen (6 per piece) with the frame and two cross-beams painted solid in the
  cutout texture, and the dithered mip alpha described above (the kit's `texkit.save` averages alpha; I wrote my own
  writer in `_r10_solar_common.save_cutout` instead of changing the kit).

## 6. What only a game picture can settle (look here first)

1. Ground following: that the plot-art file places each piece at the terrain height under ITS translate point (the
   whole design assumes it; the previews place them so). On hills (solar may now stand on hills): the rising side
   buries the low edge of the nearest rows (rows start 3-4.4 high; a hill plot can rise ~6-7 across a 40-deep
   piece - preview "hill" view shows the S piece half sunk on one side); posts reach -14, so the falling side never
   floats unless the drop under a piece exceeds 14.
2. The modern mine beside the band: `Mine_Modern.nif` reaches y -56 (bounds), into the band's back edge (-40); the
   previews show it just touching the S piece. ENGINE_MAP_GFX measured the old mine's heaps at 65-76 from the centre.
3. Towns: in the game a town is the LSystem's houses spread over the whole 12x12 grid, not `town.nif` (my stand-in),
   so the band will stand AMONG front-row houses. Decision 24 item 10 already says this is judged on the E3 pictures.
4. Scale at the default zoom: rows of 4-6 world units are 3-4 pixels at about 120 px per plot; whether rows and gaps
   still separate in the real renderer with its texture filtering and fog tint.
5. The rectenna's cutout + dithered mips in the real game (DXT5 alpha test, mip choice), against crops (drawn with
   `bZMode_Ground`), and on ICE / SALT_FLATS where light wires are weak (the dark frame is what shows there).
6. RegionTest `0NW` vs `1NW`: with `1NW` a road or river on the tile may drop a whole piece (good or bad - look).
7. Colony array on Venus (yellow ground) and Mars: gold rims are subtle there; dark cells carry it.
8. Camera rotation, if a player rotates the view: the backs (north sides) are closed but plain.

## 7. What I could not do

No game pictures (not my job: game and bench belong to `r10-bench`). No buttons. Nothing copied into staging.
