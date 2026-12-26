# art3d - 3D landmark models for the Horizons pack

> **Since December 2026 the models are sculpted with a newer kit: read `SCULPT_GUIDE.md` first** (kits `sculpt.py`, `patch.py`, `trees_v2.py`, `k_*.py`,
> scenes in `scenes_v2\`, installer `install_v2.py`). The file format, the terrain table and the conventions below still hold.

A small Python toolkit that makes NEW static 3D models (Gamebryo NIF 20.0.0.4 + DDS textures) for natural wonders
standing on one map plot. Background facts (format, scale, lighting, budgets) are in `NIF_NOTES.md`.

| file | what |
|---|---|
| `nifkit.py` | write a model (`Part`, `write`), read any static model (`load`), `verify`, `dump`, `selftest` |
| `meshkit.py` | geometry: `Mesh`, heightfields with skirts, primitives, rock `column`, walls, noise displacement, terraces, scatter / instance, uv mapping incl. the automatic atlas `box_unwrap`, `budget` |
| `texkit.py` | texture baking (`bake` + noise, ramps, strata `bands`, `HeightProbe` ambient occlusion / shadow, snow, water tint, soft alpha) and DDS writing (`save`: DXT1 / DXT3 / DXT5 with full mipmaps) / reading / `verify_dds` |
| `preview.py` | software renderer that loads the finished `.nif` + `.dds` from disk and draws them like the game does, on the real terrain textures (one terrain, or a contact sheet of several) |
| `terrains.py` | the game's terrain looks: extracts every terrain's blend + detail texture and composes them like the terrain shader (`terrain\`: one png per terrain, `terrains.json`) |
| `landmark.py` | `finish()`: the last step of every scene - textures, model, button, previews, report, all re-read and checked |
| `scenes\*.py` | one script per landmark (`grand_canyon`, `zhangjiajie`, `great_red_spot`, `example_butte`) |
| `out\<name>\` | results: `<name>.nif`, textures (+ `.png` masters), `<name>_button.dds`, `<name>_preview.png`, `<name>_alone.png`, `report.txt` |
| `make_spike.py` | writes the in-game test batch `HorizonsDev\staging\_spike3d\` (the pattern for the real batches) |
| `pack_models.py` | round 6: copies every verified `out\hz_nw_<name>\` into `staging\AN|AS\Assets\art\Terrain\Horizons\` and writes `Horizons_AN|AS_CIV4ArtDefines_Feature.xml`; wonders without a good model fall back to an existing model of the mod (`--fallback`: all of them); `--status` table, `--check` one line per wonder; every entry's Button / VarietyButton is the painted icon `Art/Interface/Buttons/Horizons/hz_nw_<name>.dds` (the model's render `*_button.png` is only the stand-in) |
| `survey_existing.py` | measures the mod's existing natural wonders (the table in NIF_NOTES.md) |
| `ref\` | copies of existing models used as scale references in previews (`refs.json` holds their fScale) |
| `templates\` | Firaxis models the self-test compares against |
| `vendor\` | PyFFI 2.2.3, installed privately (`pip install --no-deps --target vendor ...`) |

Run everything from `HorizonsDev\art3d` with `python`. numpy, PIL, lxml are needed; scipy is not used.

## Worked example (`scenes\example_butte.py`, runs as is)

```python
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import landmark, nifkit, meshkit as mk, texkit as tk

NAME = 'hz_example_butte'
X, Y = mk.field(40, 40, 170)                                 # 40 x 40 grid over 170 x 170 units (plot = 180)
r = np.hypot(X, Y * 1.4)                                     # an oval footprint, longer east-west
cliff = mk.edge_falloff(X, Y * 1.4, 34, 40)                  # 1 inside r = 34, 0 beyond r = 40: a steep wall
apron = np.clip((70 - r) / 36, 0, 1) ** 1.5                  # a talus slope out to r = 70
H = 58 * cliff + 12 * apron                                  # 58 units of cliff on 12 of talus (Everest's model: 114)
H += 3 * (tk.fbm(tk.p3(X, Y), 1 / 14.0, 3, 1).reshape(X.shape) - 0.5) * (H > 1)
H = np.where(H < 0.5, -4.0, H)                               # off the landmark: sink (OLD - breaks the RULE below; slope to -34 instead)
m = mk.heightfield(H, 170, skirt=4, uv=False).crease_normals(50)
m = mk.box_unwrap(m, texels=512)                             # atlas: cliffs get their own charts
probe = tk.HeightProbe(m)

def shader(S):
    P, N = S['P'], S['N']
    col = tk.bands(P[:, 2] + 3 * tk.fbm(P, 1 / 25.0, 2, 4), [10, 22, 34, 46, 54],
                   ['#9a5a3a', '#b8683f', '#c98a5c', '#a5502f', '#c7774a', '#d9b08a'], soft=2.0)
    col = tk.mix(col, tk.C('#8a7a55'), (N[:, 2] > 0.8) * 0.5)          # flat ground: dusty scrub
    return col * (0.55 + 0.45 * probe.ao(P, N))[:, None]                 # baked ambient occlusion

img = tk.bake(m, 512, shader)
print(mk.budget(m))
landmark.finish(NAME, [nifkit.Part('butte', m, NAME + '.dds')], {NAME + '.dds': (img, 'dxt1')},
                terrain='desert', refs=['uluru', 'everest'])
```

`python scenes\example_butte.py` prints the budget and the report and writes `out\hz_example_butte\`. Then LOOK at
`out\hz_example_butte\hz_example_butte_preview.png` (Read the png) and iterate until the landmark reads at the
"game zoom" view, where a plot is about 120 pixels wide.

## RULE: no slabs, no walls (learned from the in-game pictures, 2026-11-13)

**No opaque part with a straight edge or a vertical side may be visible above the ground.** Ground that belongs to
the landmark is either **absent** (the game's terrain shows), **blended** with a soft, irregular edge (alpha fading
to 0, `'blend'` / `'blend_zw'`), or **slopes down below the ground on every side** (a slope to about -34 - never a
vertical drop, never a flat rim at -4).

Why: the pictures of all 46 models in the real game (`HorizonsDev\bench\out\r6pic_nw4\shots\nw_<name>_z08.png`,
sheets in `...\sheets\`) showed square plates (Dallol, Great Geysir, Grand Canyon, Bear Lodge), thick disc walls
(Caloris) and dark vertical bands where a -34 sink met the air (Erebus). The game's terrain around a landmark is not
flat: it falls toward coasts and lower neighbours, and the model's origin is the terrain height of the plot centre
but **never below the water level** - on a coast the whole plot can lie several units under the origin, so a plate
"sunk" to -4 floats in full view. The old previewer drew flat ground plus a white plot square and hid all of this.

**Check every model on rough ground before handing it in** (from `HorizonsDev\art3d`, about 60 s):

    python preview.py out\hz_nw_<name>\hz_nw_<name>.nif out\_rough\hz_nw_<name>.png --terrain <T> --rough
    python preview.py out\hz_nw_<name>\hz_nw_<name>.nif out\_rough\hz_nw_<name>_inland.png --terrain <T> --rough --drop 0

`--rough [relief]` (default 16) draws the real terrain texture as an uneven mesh 5 plots wide (bumps +-10, falling
away toward the camera like a coast, no white square); `--drop D` (default 6) lowers the whole ground D units under
the origin (0 = inland plot, 12 = low coast). Water terrains ignore it (flat sea floor + water plane as before).
`python review.py rough [NAMES]` renders every land wonder this way (coast / inland / east dip / game zoom) into
`out\_review\rough_<n>.png`; with `REVIEW_STAGED=1` it renders the installed (staged) copies.

## Conventions

* **Units**: model units = world units. One plot is **180 x 180** (GlobalDefines `PLOT_SIZE`). Art defines use
  `fScale 1.0`.
* **Axes and origin**: +Z up, +X east, +Y north (the game camera looks north and down). The origin is the centre of
  the plot at ground level. Triangles wind counter-clockwise seen from the side that should be drawn (meshkit does
  this for you; `verify` and the previewer agree with the game here).
* **Footprint**: fill most of the plot - about 150-175 units across; never beyond +-90 except small overhangs (the
  neighbours' features and units stand there). Existing wonders cover 130-240.
* **Height**: up to about 115 (Everest's model 114, Devil's Table 94, Kilimanjaro 57, Uluru 17). Terrain peaks are
  probably about 85 above flat land (estimate, see NIF_NOTES).
* **Hills**: a wonder with `bCountsAsPeak` may stand on a HILLS plot (guide rule 1): the hill heightmap rises up to
  about 30 units (fHillScale 0.13 x 230, estimate) somewhere in the plot. Such landmarks (Matterhorn, Kailash, Torres
  del Paine, ...) need a broad, high base that swallows a hump of that size; the previewer shows flat ground only.
  Review 2026-11-13: measured with the game's 15 hill tiles (relief 0-32 units) in `review.py hills` - a hill plot's
  ground can fall ~30 units from the centre to the plot edge, so on hill-capable wonders everything off the
  landmark sinks to **z = -34** (not -4); then the rim cannot hang in the air. In-game pictures (2026-11-13): the
  sink must be a SLOPE - a vertical step down to -34 shows as a dark wall where the terrain is low (Erebus). Where the ground rises towards a
  corner instead (up to ~+17..24), the hill buries the low parts of that side - unavoidable and acceptable.
* **Flat decals on land and space ground: z >= 2.5.** The game's 7 flat heightmap tiles put the ground up to 2 units
  above or below the plot centre (e.g. flat1_4: centre 62, edges 64), so a decal at z 0.5-1 is partly swallowed on
  some plots (review 2026-11-13). On water the surface is exactly flat: foam at +1..2 is fine.
* **Ground contact**: ~~set everything that is "just ground" to -4~~ - **WRONG in the game** (see the RULE above:
  coasts and lower neighbours put the ground well under -4, and the -4 patch shows as a square plate). Cut "just
  ground" away, fade it out with alpha, or let it slope smoothly to about -34 from the landmark's foot outward; no
  vertical skirts above -34 (the sample scripts and `heightfield(skirt=...)` still use the old -4 trick - do not copy
  it). Flat decals float **2-4 units above** z = 0 and need a soft alpha edge.
* **Budget**: 1,500-6,000 triangles per landmark (`mk.budget` reports it), at most 65,535 vertices per part, one or two
  textures of 256 or 512 (512 DXT1 = 171 KB with mips). More only with a reason written in the scene script.
* **Materials** (`nifkit.Part(kind=...)`): `'opaque'` for rock and ground (default); `'blend'` for water, mist,
  cloud, glow, storm decals (sorted, no depth write - keep these parts small and few); `'blend_zw'` (added
  2026-11-13) blended but writing depth like Fuji / Kilimanjaro - for soft-edged solid things and for blended parts
  standing above a water surface; `'cutout'` for foliage cards (hard alpha edge at 128). `double_sided=True` for thin sheets seen from both sides. Materials default to ambient =
  diffuse = 1, specular 0, emissive 0 like Firaxis' rocks; raise `emissive` a little only for things that should
  glow.
* **Textures**: albedo with baked ambient occlusion; no strong baked sun (the game lights the model: sun from the
  east-south-east, 44 degrees up, + ambient 0.3). DXT1 when opaque, DXT5 with alpha (soft edges), DXT3 only for
  hard-edged alpha. Square powers of two. `texkit.save` writes a `.png` master beside every `.dds`.
* **Naming (round 6)**: art id and folder `hz_nw_<name>` in lower case, `<NAME>` as in `content\ROUND6_GUIDE.md`
  (AN and AS tables): model `Art/Terrain/Horizons/hz_nw_<name>/hz_nw_<name>.nif`, textures `hz_nw_<name>.dds`
  (+ `hz_nw_<name>_<part>.dds`), button `hz_nw_<name>_button.dds` (64x64), scene script `scenes\hz_nw_<name>.py`
  writing `out\hz_nw_<name>\` (`landmark.finish('hz_nw_<name>', ...)`). Feature `FEATURE_PLATY_HZ_NW_<NAME>` (the
  mod's natural-wonder script places every `FEATURE_PLATY_*` on new maps), art define `ART_DEF_FEATURE_HZ_NW_<NAME>`
  (written by `pack_models.py`, never by hand). Optional `out\hz_nw_<name>\meta.json` for the art define, e.g.
  `{"fScale": 1.0}`. (The samples `hz_grand_canyon`, `hz_zhangjiajie`, `hz_great_red_spot` keep their spike names.)
* **Art define**: as `make_spike.art_entry`: `bAnimated 0`, `TileArtType NONE`, `LightType SUN`, `fScale 1.0`, one
  FeatureArtPiece with empty Connections, `bGenerateRotations 0`.
* **Staging**: a batch ships its finished art in `staging\<batch>\Assets\art\Terrain\Horizons\<name>\` (nif,
  textures, button - no pngs). `tools\test_stage.py install <batch>` and `remove` carry it for tests;
  `tools\integrate.py gather` copies it to `final\Assets\art`, `install` installs it, `uninstall` removes
  `Assets\art\Terrain\Horizons`. See `make_spike.py` for the XML side.

## Terrains: what the ground really looks like

`preview.py --terrain <T>` (repeatable) draws the real terrain: for each plot one full-plot cell of the terrain's
blend texture plus its detail texture, combined like `Shaders\FX\Terrain_SplatTile.fx` (ps 2.0):
`colour = base + (detail - 0.5) + (lightmap - 0.5)`, times fog of war. The detail texture is ADDED, which is why
grassland, plains and taiga share one base texture and still differ. The terrain is not lit by the sun the way models
are; its lightmap is unknown to us and taken as neutral 0.5. Average colours (0-255) of the terrains of the AN and AS
tables (`python terrains.py table` prints all 103):

| terrain | average RGB | std | blend texture | detail texture | kind |
|---|---|---|---|---|---|
| DESERT | 159 101 23 | 13 12 9 | DesertBlend.dds | DesertDetail.dds | land |
| DUNES | 186 144 71 | 7 7 8 | DunesBlend.dds | DunesDetail.dds | land |
| SCRUB | 117 105 67 | 29 24 20 | LushBlend.dds | ScrubDetail.dds | land |
| ROCKY | 82 79 75 | 23 22 22 | RockyBlend.dds | RockyDetail.dds | land |
| BADLAND | 108 92 69 | 31 24 16 | RockyBlend.dds | RockyAridDetail.dds | land |
| BARREN | 58 47 32 | 11 11 12 | LushBlend.dds | BarrenDetail.dds | land |
| PLAINS | 125 105 39 | 13 12 13 | PlainsBlend.dds | PlainsDetail.dds | land |
| GRASSLAND | 100 109 20 | 13 13 11 | PlainsBlend.dds | GrassDetail.dds | land |
| LUSH | 33 82 3 | 13 16 7 | LushBlend.dds | LushDetail.dds | land |
| MUDDY | 106 88 42 | 12 17 15 | MuddyBlend.dds | MuddyDetail.dds | land |
| TAIGA | 122 117 49 | 45 45 57 | PlainsBlend.dds | TaigaDetail.dds | land |
| TUNDRA | 148 129 109 | 43 53 64 | TundraBlend.dds | TundraDetail.dds | land |
| PERMAFROST | 180 192 198 | 34 34 38 | IceBlend.dds | PermafrostDetail.dds | land |
| ICE | 171 190 210 | 25 24 22 | IceBlend.dds | IceDetail.dds | land |
| JAGGED | 131 127 120 | 35 34 35 | RockyBlend.dds | RockyColdDetail.dds | land |
| SALT_FLATS | 199 195 188 | 5 5 6 | SaltBlend.dds | SaltDetail.dds | land |
| COAST | 26 48 86 | 10 11 11 | CoastBlend.dds | CoastDetail.dds | water (sea floor) |
| COAST_TROPICAL | 18 66 94 | 10 11 11 | CoastTropBlend.dds | CoastDetail.dds | water (sea floor) |
| COAST_POLAR | 45 49 96 | 11 11 11 | CoastPolarBlend.dds | CoastDetail.dds | water (sea floor) |
| SEA | 30 66 102 | 25 22 21 | SeaBlend.dds | SeaDetail.dds | water (sea floor) |
| SEA_TROPICAL | 28 94 83 | 25 22 21 | SeaTropBlend.dds | SeaDetail.dds | water (sea floor) |
| SEA_POLAR | 68 91 108 | 27 22 21 | SeaPolBlend.dds | SeaDetail.dds | water (sea floor) |
| (water plane) | 28 66 118 | | Water.dds, alpha 0.5 | | over every water plot |
| LUNAR_HIGHLAND | 120 120 120 | 16 15 16 | RockyBlend.dds | LunarHighlandsDetail.dds | space body |
| LUNAR_REGOLITH | 104 103 104 | 23 21 23 | LunarRegolithBlend.dds | LunarRegolithDetail.dds | space body |
| MERCURY | 197 196 220 | 9 9 9 | mercuryblend.dds | plainsdetail.dds | space body |
| VENUS_HIGHLANDS | 92 80 66 | 29 28 24 | venus3.dds | plainsdetail.dds | space body |
| MARTIAN_ROCKY | 82 79 75 | 23 22 22 | RockyBlend.dds | RockyDetail.dds | space body |
| MARTIAN_PLAINS | 182 85 0 | 11 13 0 | MartianPlainsBlend.dds | PlainsDetail.dds | space body |
| MARTIAN_BARREN | 154 48 0 | 10 13 0 | MartianBarrenBlend.dds | GrassDetail.dds | space body |
| MARTIAN_DESERT | 159 101 23 | 13 12 9 | DesertBlend.dds | DesertDetail.dds | space body |
| JUPITER | 196 178 120 | 26 28 28 | jupiter.dds | plainsdetail.dds | space body |
| IO | 46 28 19 | 31 19 16 | io.dds | GrassDETAIL.dds | space body |
| EUROPA | 152 177 215 | 19 20 21 | europa.dds | plainsdetail.dds | space body |
| CALLISTO | 192 213 223 | 14 15 11 | IceBlend.dds | IceDetail.dds | space body |
| SATURN | 254 247 91 | 2 8 9 | saturnblend.dds | plainsdetail.dds | space body |
| TITAN | 135 125 111 | 68 42 46 | titan.dds | plainsdetail.dds | space body |
| ENCELADUS | 226 223 203 | 14 13 13 | enceladus.dds | plainsdetail.dds | space body |
| UMBRIEL | 222 218 217 | 19 18 21 | umbriel.dds | plainsdetail.dds | space body |
| NEPTUNE | 48 68 189 | 19 26 30 | neptune.dds | plainsdetail.dds | space body |
| TRITON | 168 170 180 | 33 33 34 | triton.dds | plainsdetail.dds | space body |
| OUTER_SOLAR_SYSTEM | 0 0 0 | 2 1 1 | SpaceBlend.dds | StarField.dds | open space |
| TRANSNEPTUNIAN_SPACE | 0 0 0 | 2 1 1 | SpaceBlend.dds | StarField.dds | open space |
| KUIPER_BELT_OBJECT | 137 127 97 | 51 50 48 | kbo.dds | plainsdetail.dds | space body |

Practical: a landmark must stand out from its ground. Note the very dark grounds (LUSH 33 82 3, BARREN 58 47 32,
IO 46 28 19, open space black) and the very bright ones (SALT_FLATS, MERCURY, UMBRIEL, ENCELADUS, SATURN 254 247 91 -
a white or yellow cloud decal disappears on Saturn). Check every terrain the landmark may stand on:

    python preview.py out\hz_nw_x\hz_nw_x.nif out\hz_nw_x\look.png --terrain rocky --terrain badland --ref everest
    -> look.png (three views on the first terrain) + look_terrains.png (one row per terrain)

In a scene script: `landmark.finish(..., terrain=['rocky', 'badland', 'desert'])` writes both sheets.

## Water landmarks (coast / sea plots)

> **Corrected 2026-12-22 (seen in the real game): the sea is OPAQUE.** What lies under the water surface is not seen at half
> strength, it is not seen at all. Reefs, blue holes, whirlpools and shallows must be painted on a `blend_zw` decal just above the
> surface. Heights: `SCULPT_GUIDE.md`, "Facts about the game". The previewer still draws a half transparent sea and flatters.

Measured from the game's files:
* The origin of a water plot is the **water surface**. `CvPlot::getPoint()` takes its z from
  `GetHeightmapZ(pt, bClampAboveWater = true)`, and every water model of the mod agrees: Firaxis' fish resource has
  its splash rings at z 0.8-1.5 and the fish body at -6..+7; the pearl / clam model's wave sheet sits at 0.4-1.9;
  the coast wave pieces at 1.5-8; Krakatoa's island starts at -3 (fScale 0.7) and rises to 77; Sugarloaf rises
  from 0 to 28; the coral reef (fScale 0.45) spans -5.5..+4; Nukuoro's atoll (fScale 0.8) lies entirely at
  -16..-4, a reef seen through the water.
* The water plane (`Water.fx`, `CIV4WaterPlaneInfos.xml`): Water.dds, tiled every 480 units, plus glints, **alpha
  0.5**, depth write on, unlit. It is drawn over everything below it, so whatever is under z = 0 shows at half strength,
  tinted blue (the previewer draws it after all shapes, as the existing water wonders expect).
* Sea floor: the terrain heightmaps put the ocean floor at 26 and the water at 50 (flat land 64) - so about 24 units
  below the surface, if heightmap units are world units (estimate). The previewer puts the floor at z = -24 with the
  water terrain's texture.

Conventions:
* Islands and rocks rise **from about z = -6** (hidden under the water, so no hard waterline edge shows) to their full
  height; sea stacks and karst islets 25-60 units, volcanic islands up to ~80 (Krakatoa 77).
* Things meant to be seen UNDER water (reefs, blue holes, whirlpool funnels) sit between -16 and -2: they show at
  half strength. A dark blue hole or a whirlpool needs strong contrast to read through 50 % water.
* Do NOT model your own water sheet over the plot: the game draws its own (a second one doubles the tint and fights
  for depth). Foam, spray, a whirlpool's white streaks: a flat decal at z +1..+2 (`'blend'` is fine at the surface;
  `'blend_zw'` for steam or spray that stands higher above the water, otherwise the water is drawn over it).
* Hollows (blue holes, whirlpool throats) must keep their floor **above about -20**: the sea floor is estimated at
  -24 (the previewer's floor plane writes depth there), so anything deeper vanishes in the preview and may be cut by
  the real sea floor in the game. (Found by M3.)
* Colour under water: what you see is about half floor, half water (Water.dds averages 28 66 118). To make a shallow
  read as a target colour T, paint the opaque shelf at about `2 x T - water` (turquoise shallows need near-white
  cyan sand). Sink the shelf's rim to about -30 along a ragged round outline, so the terrain's own floor hides the
  boundary instead of a square showing on other sea terrains. (M3; see `scenes\_m3_common.py` `shelf()`, which also
  has `stack()` sea stacks, `tube()` bent trunks, `dead_tree()`, `junk()` - import them from there if useful.)
* `--terrain coast_tropical` (or coast, sea, ...) shows the water; references `nukuoro`, `krakatoa`, `sugarloaf`,
  `coral_reef` are in `ref\`.

## Space landmarks

Measured from the game's files:
* On the Sol map (`PrivateMaps\C2C_Sol.py`) space plots - giant planets, moons, open space - are ordinary flat land
  plots (`PLOT_LAND`; only the disc's rim and Titan's methane seas are ocean). The Pepper2000 terrains have no
  heightmap of their own; a space plot has the same flat relief as a land plot and the origin is its ground.
* Their look is the same terrain shader: planets and moons are coloured ground textures (Jupiter's bands, Saturn's
  yellow, Neptune's blue ...). Open space (INNER / OUTER_SOLAR_SYSTEM, TRANSNEPTUNIAN_SPACE, CISLUNAR) is the grey
  SpaceBlend (120) plus the StarField detail (about 2) minus 0.5: black with stars. The previewer draws open space as
  flat black (no stars) with lighter plot lines, and a black sky over every space terrain.
* Existing space features: asteroids (fScale 1) float at **z 31..70**, a full 4-way piece 204 x 204 units; the sednoid
  (an ice-pack piece, fScale 1) is a sheet at z 9..17.5 filling the plot; the small moon and the rogue / desert planets
  re-use a dark rockform (152 x 125, z -1..86) standing on the plane; lunar craters are `crater.nif` at fScale 3 / 6
  (107 / 214 units wide, z 2..22 / 4..44). References: `asteroids`, `sednoid`, `small_moon`, `lunar_crater_large`.

Conventions:
* Planet and moon surface features (craters, volcanoes, canyons, dunes, chaos, geysers): exactly like Earth landmarks
  on land - ground at z = 0, rims sunk to -4.
* Flat cloud-deck decals on gas giants (Great Red Spot, Saturn's hexagon, Great Dark Spot): a `'blend'` sheet 2-4
  units above the ground, filling most of the plot (the red spot sample is 168 x 104), alpha fading to 0 at its rim.
  Choose colours against the actual ground: Jupiter 196 178 120, Saturn 254 247 91 (almost white-yellow: the
  hexagon needs darker edges), Neptune 48 68 189 (a dark spot needs white companion clouds to read).
* Bodies in open space (Halley's Comet, Arrokoth): float like the asteroids, the body centred about **z 40-60**, 40-90
  units across so it reads at game zoom; a comet's coma and tail as `'blend'` sheets or crossed cards around and behind
  the nucleus (tail pointing away from the Sun - on the Sol map the Sun is the map's centre, so no fixed direction
  works for every plot; pick a diagonal), plus optionally a faint dark disc decal on the plane under the body (z +1,
  alpha 0.3-0.5) so that the eye can place it over its plot - the black ground gives no other cue.

## Useful pieces

* Heightfield landmarks: `mk.field` -> heights -> `mk.heightfield(H, size, skirt=4, uv=False)` ->
  `crease_normals(50)` -> `mk.box_unwrap(m, 512)` -> `tk.bake`. `mk.terrace` for steps, `mk.edge_falloff` to land a
  rim, `tk.fbm(tk.p3(X, Y))` for noise on grids (use `tk.p3`, `np.c_` breaks on 2D arrays).
* Objects: `mk.column` (pillars, hoodoos, sea stacks; `jitter=0` + `seg=6` for basalt columns), `mk.cylinder` /
  `cone` / `ellipsoid` / `dome` / `box` / `torus` / `extrude(polygon)` / `wall(path)` / `spline`. Place many with
  `mk.scatter` + `mk.instance`, combine with `mk.merge`.
* Material tags for baking: give parts vertex colours (`m.colors((1, 0, 0, 1))`) before merging; the shader gets
  them as `S['C']`; set `m.c = None` before export unless you want them in game (in game a vertex colour replaces the
  material colour).
* Decals: a flat sheet (`mk.disc`, `mk.ring`, `mk.polygon` or a custom polar grid as in `great_red_spot.py`) with
  `planar_uv` and a texture whose alpha fades to 0 at the rim (`tk.radial_alpha`, `tk.smoothstep`).
* Added after round 6 (from M4, 2026-11-13): `mk.polar_heightfield(radii, nseg, hfun, skirt)` - round heightfields
  (craters, calderas, basins) cheaper than a square grid; `mk.drop_sunk(m, z=-3.9)` - drop the triangles lying
  wholly under the terrain before `box_unwrap` (fewer triangles, fuller atlas; use z=-33.9 for -34 hill sinks);
  `tk.flat_look(rgb, N)` / `tk.game_light(N)` / `tk.terrain_rgb(name)` - paint a slope so that it RENDERS like the
  flat terrain around it (divides the game's sun light out), which makes a raised plateau or rim melt into the ground.
* `tk.HeightProbe(mesh).ao(P, N)` - cheap occlusion from a top-down height grid (no overhangs); `.shadow(P, N)` the
  game sun's shadow if you really want one.

## Preview and verify

    python preview.py out\hz_x\hz_x.nif out\hz_x\look.png --terrain desert --ref everest --ref uluru
    python preview.py --refs out\refs_scale.png          # the reference models side by side
    python nifkit.py verify out\hz_x\hz_x.nif             # counts, index ranges, bounds, textures beside the nif
    python nifkit.py dump out\hz_x\hz_x.nif               # the block tree
    python texkit.py verify out\hz_x\hz_x.dds             # mip chain, decode, PSNR vs the png master
    python nifkit.py selftest                             # the writer against Firaxis' models (byte-identical rebuild)
    python texkit.py selftest                             # DXT1/3/5 encode -> decode round trips

The previewer renders three views: oblique (45 degrees down, looking north, close), top (orthographic) and game zoom
(a plot about 120 px wide). It reads the files back from disk, lights them with the game's sun and ambient, culls back
faces unless the stencil property says both sides, honours alpha test / blend / depth-write flags (blended parts
sorted far to near, triangles in file order) and samples the DDS's own mip levels.

## Known limits

* Static models only (no animation, no particle systems, no scrolling water); one base texture per part.
* The previewer's ground is flat (with the real terrain textures, see "Terrains"); the real terrain has relief, blends
  between neighbouring terrains and is shaded by a lightmap the previewer takes as neutral. Fog of war, shadows, water
  waves and coast fading are not drawn. The game zoom view's scale is an estimate.
* `HeightProbe` ambient occlusion assumes no overhangs; `box_unwrap` can give small, padded charts on noisy meshes
  (texel density is printed: about 1-1.5 texels per unit at 512 for a full-plot landmark).
* In-game proof so far (2026-11-13): the 3D spike and all 46 round-6 models LOAD (resmgr.log names no failure; a
  missing model is named and a truncated one crashes, so the check is real). Their APPEARANCE has not been seen: the
  PC's session was locked during the round.

### What only the game can still tell - look here first with an unlocked screen

1. Terrain relief: whether a flat plot's +-2 units or a HILLS plot (Kailash, Matterhorn, Torres del Paine, Erebus,
   Heaven Lake; aprons sunk to -34) swallow or expose the models' rims, and how a hill buries one side of their base.
2. Terrain lightmap: the previewer takes it as neutral. If the real one is brighter or darker, every model looks
   darker / lighter than its ground than in the sheets (check one landmark on its own terrain against the ground).
3. Water: is the plot origin really the water surface (fish / clam / wave models say so) and the sea floor about
   -24? Are underwater parts seen through the water as in the previews (Great Blue Hole, Maelstrom, Galapagos, Ha Long
   Bay, Twelve Apostles shelves)? Is the water drawn after the features (the previewer assumes so)?
4. Blended parts against units, rivers, forests, borders and other blended features: mist / veil (Zhangjiajie),
   steam (Great Geysir, Erebus), spray (Iguazu), the gas-giant decals (Great Red Spot, Saturn Hexagon, Great Dark Spot),
   plumes and jets (Tiger Stripes, Triton, Halley's coma), surf rings on water.
5. Space: does a body floating at z 25-80 (Arrokoth, Halley) read as standing over its plot; do decals 2.5 above
   space ground show in full.
6. Plot size 180 and the game-zoom estimate: how big a plot really is on screen at the default zoom.

### Pairs rated acceptable but visible (review 2026-11-13) - check these on screen

| landmark | terrain(s) | what shows |
|---|---|---|
| Valles Marineris | martian_rocky | v2 (13:03): low brown troughs, no slab - fixed by the rework; still check the troughs' brown on grey |
| Dallol | desert, barren, badland | bright white-yellow crust plate with a stair-stepped rim |
| Salar de Uyuni | desert, barren | soft white salt halo nearly a plot wide |
| Richat | barren, rocky, badland | cream outer ring, a bullseye |
| Great Geysir | permafrost | beige sinter disc on white |
| Monument Valley | rocky, scrub | red sand decal around the buttes |
| Grand Canyon | desert, badland | green forested flanks read as a green mound |
| Iguazu Falls | muddy | green mound |
| Tsingy | lush | brown floor ring |
| Great Dark Spot | neptune | reworked with a pale collar; check that the dark oval reads on the real Neptune ground |
| hill wonders (5) | any, on hills | the hill can bury 13-39 % of the base on its rising side |

Review tools: `python art3d\review.py table | sheets | hills | one NAME`; sheets in `out\_review\final_*.png`.
