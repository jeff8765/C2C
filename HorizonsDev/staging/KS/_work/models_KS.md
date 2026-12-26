# KS - models of the seven stage features (modeller r12-model-c, 2026-12-01)

## STAGE G1 FIX (r12-bench3, 2026-12-02 17:2x) - the three Venus features - read this first

**What was wrong:** Cooling Crust, Carbon Snowfields and Temperate Basins hardly showed on TERRAIN_VENUS (the bright
yellow-green ground, `venusblend.dds`) although every plot carried the feature; on Venus Lowlands / Highlands they
showed. Their flat decals ('ground', and Cooling Crust's 'glow') were ALPHA-BLENDED parts (NiAlphaProperty 0x12ED, no
depth write) - the same material as Mars' Thaw Fields decals, which show on Mars. In the game the TERRAIN_VENUS ground
is drawn OVER blended parts; parts WITHOUT blending show. Seen on the bench (`content\r12\BENCH_R12.md` Stage G1, runs
r12_G1_pic1-4, sheets `content\r12\bench\runs\G1_sheet_*.png`): blend (as installed) hidden; blend + depth write
(blend_zw) hidden; blend lifted 12 units partly hidden; opaque (no alpha property) shows everywhere; alpha TEST only
(no blending) shows everywhere. Why the exe draws this one terrain after the sorted alpha pass is UNVERIFIED (exe
behaviour; the three Venus terrains' art defines differ only in texture and LayerOrder 36 / 37 / 38).

**The fix:** the Venus decals use the new nifkit kind **`cutout_nb`** - NiAlphaProperty flags **0x1200** (alpha test
GREATER, threshold **128**, NO blending, so not in the sorted alpha pass), depth write from the root. The soft fringe
becomes a hard but irregular edge (the painted alpha outline at 50 %); nothing else changed (same layouts, same
texture, same triangle counts; steam wisps stay blended, reed cards stay 'cut'). Switch: `_r12_ft_common.DECAL_MODE`
= {'mars': '', 'moon': '', 'venus': 'cutnb'} (mode '' = the old spec: the three Venus scripts rebuilt with mode '' gave
the installed bytes exactly; the Mars / Moon scripts were not re-run and their files are untouched - staged = out =
installed, checked by sha1).
`HZ_FT_DECAL_MODES=<v0>,<v1>,<v2>` builds test variants (one mode per variety file), `HZ_R12_OUT=<dir>` writes them
outside `art3d\out\r12`. Copies before the change: `_r12_ft_common.py.bak_g1`, `_r12_model_c_common.py.bak_g1`,
`art3d\nifkit.py.bak_r12g1` (nifkit: only the added kind; selftest PASSED).

**Files changed** (art3d\out\r12\hz_ft_venus = staging\KS\Assets\art\Terrain\Horizons\hz_ft_venus, kit-verified,
identical bytes; the pass before is kept in `content\r12\bench\g1\ks_venus_before`, sha1 lists `g1\sha1_before.txt` /
`g1\sha1_after.txt`). sha1 old -> new:

| file | old sha1 (installed today) | new sha1 |
|---|---|---|
| hz_ft_cooling_crust.nif | bb96f6e66cfd8b6c2f86e7d906b7854ad500af45 | ffd818823925ff643915c31aa6f2affcd9e4e913 |
| hz_ft_cooling_crust_v1.nif | e06a7557d91953aebb8cf727dc76c170315e55c8 | 4e4ca2c1d5cbf777cfe6e67eca835e83fc9572cb |
| hz_ft_cooling_crust_v2.nif | 8cc66143c9a71dbe3d9ca36bf5e074135a7aed6d | 98213ef230cce29454bf19197a566a20745ae75c |
| hz_ft_carbon_snowfields.nif | 049af5b46d593be2939c6c28c12b390c964a6baf | 3929ba9ae5e252c04b3c6572a0f4139470045947 |
| hz_ft_carbon_snowfields_v1.nif | af1db4b222e777a0a3e92ebd62b3c4c185ceb39b | 0f12dc57a07a27a770009d72d6cf981a01371cb9 |
| hz_ft_carbon_snowfields_v2.nif | 529c72b33b5dc8e5010f97f8fe96621ff0aba78b | 805901a2acffc56e0fd8285b33f9fb84021f83ac |
| hz_ft_temperate_basins.nif | 0f9e7ca2da483ccc2f289c317c6eb3ed5ec10f7b | b4958579ec9ce539773faa1ded78d455590fbca8 |
| hz_ft_temperate_basins_v1.nif | 040123182f3f13d2837b3d65fa13abea33ed45a9 | 1473686842bb11493cfb9d00f45fc815ec0d38cf |
| hz_ft_temperate_basins_v2.nif | 64cefd623c16ecb550a97aec7ec94f149248354a | 6d1055856f65b2d13db84f97b8f20b0e8120eaf3 |
| hz_ft_venus.dds | ca2cba862ea240642f284efbf393d9d80d3c09f1 | unchanged |

NOT installed: the game still has the old models (`integrate.py check --deep` 6646 same against final/); the small
re-install (assemble + install of KS's art) brings them. Rule for new models on space ground: decals that must show on
TERRAIN_VENUS take `cutout_nb`, not a blended kind.

## PASS 2 (decision 21, 2026-12-01 evening) - read this first; the pass-1 sections below are history

**Three layout varieties per feature**, wired as three `FeatureVariety` entries of the SAME art define
(`ART_DEF_FEATURE_HZ_<X>`, fScale 1.0), in this order:

| variety index | ModelFile |
|---|---|
| 0 | `Art/Terrain/Horizons/hz_ft_<body>/hz_ft_<name>.nif` |
| 1 | `Art/Terrain/Horizons/hz_ft_<body>/hz_ft_<name>_v1.nif` |
| 2 | `Art/Terrain/Horizons/hz_ft_<body>/hz_ft_<name>_v2.nif` |

Same objects and the shared body texture; each variety its own scatter (seeds) and, for the hand-placed layouts
(Roofed Vales' vaults, Temperate Basins' pools / crops / shrubs), the layout turned by 90 degrees (v1) or turned
and mirrored (v2). Coverage raised toward half the plot (9-10 patches of 32-42 units instead of 6-7 of 28-38;
wrap-around spacing still places 6-10 depending on the seed). Triangles per model 128-296 (vales 296 with a fourth
vault). 24 files staged and verified (source and copy, identical bytes): 21 nifs + 3 body textures.

**What Python must pass (engine read in `C:\Users\jeffr\HorizonsStore\engine\c2cbuild14\Sources`):**
- `CyPlot.setFeatureType(iFeature, iVariety)` (exported `CvPythonPlotLoader.cpp:101` -> `CyPlot.cpp:379` ->
  `CvPlot::setFeatureType(eNewValue, iVariety, bImprovementSet=false)`, `CvPlot.cpp:7085`). Pass `iVariety = plot
  index % 3` (0, 1 or 2; **Changed 2026-12-24:** the plain look comes from `LOOK_TILE` (an uneven mixture, no rows), and a cover with a road gets the variety that carries it (Venus; since 2026-12-25 Mars and the Moon too): `HzWorldwright._coverLook`) - the index into the art define's `FeatureVariety` list in file order (loaded by
  `CvArtInfoFeature::read`, `CvInfos.cpp:20149-20231`, one entry per sibling `<FeatureVariety>`).
- The engine clamps the value to `0 .. getNumVarieties()-1` (`CvPlot.cpp:7096`), so a wrong value cannot crash but
  silently gives variety 0 or 2. **`-1` must not be passed**: it means "by latitude" (`numVarieties * (latitude *
  9/8) / 90`, `CvPlot.cpp:7092-7094`), which on the Sol map gives one variety for whole bands of plots. Any other
  code path that places these features without a variety (map scripts, `setFeatureType(eFeature)` with the default)
  gets that latitude choice.
- Re-setting the same feature with another variety changes the number but does NOT redraw the plot (corrected 2026-12-24,
  rebuilt21: `CvPlot::updateFeatureSymbol`, `CvPlot.cpp:12343`, makes a new picture only when the feature TYPE differs from the
  one drawn; otherwise it only moves it). To show another variety set another feature first, then the real one - never
  "no feature", which can take improvements away (`HzWorldwright._coverSettle`). The variety is saved with the plot
  (`m_iFeatureVariety`, a short).

**Cooling Crust now reads at game zoom:** the seams are in the crust texture itself, wider, a bright orange core in a
dull-red halo fading to black toward the patch rim, and the crust patches are drawn in the emissive part (emissive
0.5: dark texels stay dark, the seams glow); slabs lighter grey (#5d5852). The separate glow decals are gone
(the old `glow` swatch stays unused in the atlas). Previews: `art3d\out\r12\hz_ft_venus\hz_ft_cooling_crust_preview.png`.
Lunar Heath patches got a denser green crust between the cushions; Thaw Fields' seeps a wider wet core.

**Previews** (`art3d\out\r12\hz_ft_<body>\<name>_preview.png`): close-up, alone at game zoom, a 3 x 3 field and a 5 x 4
field with varieties by plot index modulo 3 (a 164-wide map, as KP will do), the three varieties side by side;
`<name>_terrains.png`, `<name>_rough.png` (variety 0).

**gen_ks.py (art paths only):** `own_models` now maps name -> (body folder, fScale); `art_model(f)` returns the
three variety paths (`variety_suffixes = ['', '_v1', '_v2']`, lower case so the check does not take it for a Type);
the art-define writer emits one `FeatureVariety` per path; the `--check` rule tests that all three files are staged.
Re-run: only `Horizons_KS_CIV4ArtDefines_Feature.xml` changed (21 FeatureVariety entries). `gen_ks.py --check`:
**0 problems**.

**`validate_r12.py staging\KS`: 7 ERRORS, all "tag <FeatureVariety> appears 3 times in one entry"** (one per feature;
part A, `tools\hz_validate.py:552-555` counts every repeated child tag as an error). FALSE POSITIVE: the schema allows
it (`Assets\XML\Schema\Caveman2Cosmos.xsd:288`, `<xs:element maxOccurs="unbounded" ref="FeatureVariety"/>`), the live
`ART_DEF_FEATURE_CACTUS` has three, and the engine reads every sibling. The shared tool is not mine to edit (rule 3):
r12-tools must exempt `FeatureVariety` (and other XSD-repeatable children) from that count. Everything else in
the validation: 0 errors (part C, the KFM rule, R11-ART), warnings 7 as before.

## What is staged (pass 1)

One folder and ONE shared 256 x 256 DXT5 texture per body (bare file name beside the nifs, as the game and
`nifkit.verify` find it), under `staging\KS\Assets\art\Terrain\Horizons\`:

| feature | model (art define ModelFile, fScale 1.0) | triangles | what stands on the plot |
|---|---|---|---|
| THAW_FIELDS | `hz_ft_mars/hz_ft_thaw_fields.nif` | 135 | 6 soft dark-wet seeps (some with a brine puddle in a pale salt rim), 3 frost streaks NW of 3 small rocks (max 3.4 high) |
| LICHEN_FIELDS | `hz_ft_mars/hz_ft_lichen_fields.nif` | 278 | 7 patches of crust rosettes (black-green, grey-green, ochre, orange; rust soil between), 10 low cushions, 2 rocks (max 2.8) |
| ROOFED_VALES | `hz_ft_moon/hz_ft_roofed_vales.nif` | 222 | 3 glazed vault segments (half-ellipsoids 7-9 high, ends slope to the ground) over lamp-lit green field strips, 2 white masts each (max 13) |
| LUNAR_HEATH | `hz_ft_moon/hz_ft_lunar_heath.nif` | 259 | 7 patches of moss / sedge / dwarf-shrub cushions with tiny pale flowers, 11 low cushions, 1 stone (max 3.0) |
| COOLING_CRUST | `hz_ft_venus/hz_ft_cooling_crust.nif` | 160 | 6 dark cracked basalt patches, 4 of them with a faintly glowing red seam decal (emissive), 4 low slabs, 2 steam wisps (max 13) |
| CARBON_SNOWFIELDS | `hz_ft_venus/hz_ft_carbon_snowfields.nif` | 172 | 5 white-blue snow patches along one wind direction, 4 low drifts, 1 dark rock, a stack of 3 cut blocks (max 5.4) |
| TEMPERATE_BASINS | `hz_ft_venus/hz_ft_temperate_basins.nif` | 136 | a small lake and a pond (decals: dark blue-green water, pale shore, green reed rim), reed tufts, 3 crop patches, 4 shrubs (max 5.5) |

Textures: `hz_ft_mars.dds`, `hz_ft_moon.dds`, `hz_ft_venus.dds` (87,536 bytes each, full mips). Every nif and dds
passed `nifkit.verify` / `texkit.verify_dds` at the source and as the staged COPY (identical bytes). Static: the art
define has no KFM (feature art has none), `bAnimated 0`, `TILE_ART_TYPE_NONE` (unchanged).
Rules kept: no plot-sized sheet (every decal is a 10-gon of at most ~76 units with an irregular alpha outline that is
0 beyond 0.9 of its radius), decals at z 2.5-2.75 (README: flat decals on land / space ground), every solid sinks to
z -1.5 (no vertical side), wrap-around spacing (round 8's `wrap_scatter`) so a field of identical plots does not
crowd at the plot lines. Parts per model: 2-4 (ground = blend; solid = opaque; vales: cutout fields + blend glass;
crust: + emissive blend glow + blend steam).

Scripts: `HZ\art3d\scenes\hz_ft_<name>.py` (`quick | full`), shared `_r12_ft_common.py` (swatch painters, decal /
lump / vault helpers, the per-body atlas - painted deterministically, so every script writes the identical body
texture), `_r12_model_c_common.py` (writing, previews, `stage_folder`). Previews `HZ\art3d\out\r12\hz_ft_<body>\`:
`<name>_preview.png` (close-up, alone at game zoom, 3 x 3 field), `<name>_terrains.png` (every terrain of the body),
`<name>_rough.png`.

## Generator change (gen_ks.py - art paths and scale only)

- New table `own_models` after `FEATURES` (feature name -> (ModelFile, fScale)), helper `art_model(f)`; the art-define
  writer takes ModelFile and fScale from it (stand-in values stay in `FEATURES` and are used when a name is missing:
  empty the table to revert). The art-define file's header comment says which is which. `art_KS.tsv` (generated) is
  unchanged - it still records the stand-ins as the request's "stands in today".
- The `--check` rule "stand-in model used by a live art define" now applies only to stand-ins; an own model must
  exist in `staging\KS\Assets` instead. (The table was first named in capitals and the check took it for a Type -
  hence the lower-case name.)
- Re-run: only `Modules\Horizons\Horizons_KS_CIV4ArtDefines_Feature.xml` changed (7 ModelFile lines, 5 fScale lines
  0.5 / 6.0 -> 1.0, the header comment). `gen_ks.py --check`: 0 problems. `python tools\validate_r12.py staging\KS`:
  ERRORS 0, WARNINGS 7 (as before).

## Open points for the coordinator

- **Repetition**: hundreds of plots show the same scatter. Two cheap remedies need a change of the art-define
  STRUCTURE (not mine to make): `bGenerateRotations 1` (the live Cactus uses it; what the exe does with it - random
  90-degree turns? - is UNVERIFIED) or two or three `FeatureVariety` entries per feature (the Cactus has three; the
  exe picks one per plot, CvPlot::setFeatureType reads getNumVarieties()). I can deliver mirrored variants if wanted.
- Coverage is about a third of the plot, clustered toward the middle (patches keep 28 units from the plot edge so
  nothing overhangs) - the brief's "about half" is approached only with the soft fringes. Easy to raise if the
  pictures read too sparse.
- Cooling Crust: the red seams are thin and read only up close; at game zoom the feature reads as dark patches.
- Roofed Vales: glass is a blended part over a cutout field strip; the draw order of blended parts against units,
  borders and the fog is exe behaviour - picture needed.

## What the bench must picture (KS staged; a Sol game, the stages present on plots)

1. Each feature on one plot amid bare plots AND as a field of 3 x 3 or more, at the default zoom and close, on its
   body's main terrains (Mars: plains, barren, rocky, permafrost; Moon: regolith, highland, mare; Venus: highlands,
   lowlands, plain venus).
2. Each with an improvement / a city's edge on the same plot (they must stay low and not hide it).
3. Roofed Vales with a unit on the plot and under fog of war (blended glass); Cooling Crust's glow in the dark and in
   fog; the steam wisps.
4. `resmgr.log` names none of the seven nifs or three textures as missing; the stage change at run time (process of
   KP) swaps the model without a reload.
