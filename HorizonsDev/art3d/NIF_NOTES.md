# NIF notes: what the existing natural-wonder and feature models contain

Measured 2026-11-13 from the mod's FPK archives (`tools\fpk_extract.py`) with PyFFI 2.2.3 and the kit's own
reader (`nifkit.load` / `nifkit.dump`). Reproduce the table with `python art3d\survey_existing.py`. Things marked
**(game)** are inferences that only an in-game look can confirm.

## 1. Files and versions

* 22 natural-wonder art defines in `Assets\XML\Art\CIV4ArtDefines_Feature.xml` point at 22 models in
  `art/terrain/natural_wonders/<name>/` (85 files: .nif, .dds, buttons; Great Barrier also has `.kf` / `.kfm`).
* NIF versions: **20.0.0.4** (17 of them, and every Firaxis feature model we looked at), **10.1.0.0** (Everest,
  Aurora), **4.2.2.0** (Auyantepui, Ngorongoro, Shark Bay). The game loads all three versions. We write 20.0.0.4,
  user version 0, little endian - exactly the header of Firaxis' own `art/terrain/features/crater/crater.nif`.
* PyFFI 2.2.3 on Python 3.11 works after one shim (`time.clock = time.perf_counter`, done in `nifkit.py`; the wheel is
  installed privately in `art3d\vendor`). Read + re-write is byte-identical for 18 of the 23 natural-wonder nifs;
  Krakatoa (particle systems) reads with errors and does not round-trip; the three 4.2.2.0 files do not parse. None of
  that matters for writing: `nifkit selftest` rebuilds Firaxis' crater.nif byte for byte (section 8).
* A fresh `NifFormat.Data()` header says ENDIAN_BIG although PyFFI writes little-endian data: the file is then
  unreadable. `nifkit.build()` sets `header.endian_type = 1`.

## 2. Block tree

Typical static natural wonder (Uluru, Fuji, Kilimanjaro, Sinai, Basalt, Baikal, Barringer ...):

    NiNode "Scene Root"                 flags 16 (Firaxis features: 2), identity transform
      [NiVertexColorProperty]           flags 0x1, vertex mode SRC_IGNORE, lighting EMI_AMB_DIF
      [NiZBufferProperty]               flags 0xF (test + write), function LESS_EQUAL
      NiTriStrips / NiTriShape          one per material; sometimes its own translation / scale
        [NiTexturingProperty]           APPLY_MODULATE, base texture only (clamp WRAP_S_WRAP_T, filter TRILERP, uv set 0)
          -> NiSourceTexture            external file, pixel layout 6, mipmaps 1 (or 2), alpha format 3
        [NiMaterialProperty]
        [NiAlphaProperty]               optional
        [NiStencilProperty]             optional, draw mode 3 = both sides
        NiTriStripsData / NiTriShapeData

* **Strips vs shapes**: the natural wonders mostly use NiTriStrips (one long strip each: Uluru 5,604 points for
  1,704 triangles); Dead Sea, Victoria Falls and all Firaxis features we opened (crater, rockform, leafy trees, reef,
  burnt forest) use NiTriShape. Both load; nifkit writes **NiTriShape** (simpler, no strip winding to get wrong).
* Leftovers that the game ignores: NiIntegerExtraData `EnvironmentMapIndex` / `NormalMapIndex` / ... (exporter
  junk on Uluru, Fuji, Sugarloaf, Devil's Table), NiStringExtraData `UserPropBuffer`, absolute texture paths of other
  people's PCs, and **wrong bounds**: Uluru's stored bounding sphere is centre (4386, -5258, 6634) radius 58,228 for
  a model 38 units wide - it still draws. nifkit writes correct bounds anyway (centre of the box, max distance).
* Winding: in every model checked (Uluru, Basalt, Dead Sea, Everest, Devil's Table 3,340 of 3,345, Firaxis
  rockform1 and crater) the triangle winding `cross(v1 - v0, v2 - v0)` agrees with the stored normals: **front faces
  are counter-clockwise seen from outside** (right-handed, Z up). Without a NiStencilProperty only the front is drawn.
* Rotations are stored for row vectors (`p' = (p * scale) @ R + t`) - checked with the sun light's node, whose
  target only matches with that convention. Our models use identity transforms, so this only matters for reading.

## 3. Properties - the combinations the existing models use

| what | values seen | meaning |
|---|---|---|
| NiAlphaProperty flags | 0x12ED (most), 0x32ED, 0x10ED, 0x00ED, 0x1001 (Aurora) | bit 0 blend, bits 1-4 src (6 = SRC_ALPHA), bits 5-8 dst (7 = INV_SRC_ALPHA), bit 9 alpha test, bits 10-12 test function (4 = GREATER), bit 13 "no sorter" |
| alpha threshold | 0 (blend, drop fully clear texels), 1-2 (water, lava), 30-150 (wheat, burnt forest 100, Firaxis leafy 150) | test is `alpha > threshold` |
| NiZBufferProperty on a shape | 0xD (Firaxis leafy's second shape, volcano smoke), 0x1 (Aurora, 10.1.0.0) | depth test without depth write, for blended things |
| NiStencilProperty | draw mode 3 (DRAW_BOTH) on Fuji, Kilimanjaro, Pamukkale, Sopka, Nukuoro, Pravcicka, Firaxis trees | two-sided |
| NiVertexColorProperty on a shape | flags 0x11, vertex mode 2 (SRC_AMB_DIF): Firaxis leafy trees, Victoria Falls | the vertex colour REPLACES the material's ambient + diffuse |
| NiMaterialProperty | Firaxis features: ambient = diffuse = 1, specular 0-1, emissive 0; natural wonders: all over the place (Uluru 0.51/0.36/0.28 ambient = diffuse; Fuji 0.68 + emissive 0.2; Basalt emissive 0.71) | colour = texture x (emissive + ambient x 0.3 + diffuse x 0.95 x N.L) |
| specular | no model carries a NiSpecularProperty, so specular is off in the fixed-function pipeline | |
| extra texture slots | Victoria Falls: gloss map; Krakatoa / oasis: decal_0 = the same lava / water texture with a NiTextureTransformController (scrolling) | |

Opaque models either have no NiAlphaProperty (Uluru, Basalt, Devil's Table, Sugarloaf, Firaxis rockform) or blend +
test with threshold 0 (Fuji, Kilimanjaro, Sinai), which costs sorting. nifkit's kinds (all copied from Firaxis blocks,
proven field by field in `nifkit selftest`):

* `opaque` - no NiAlphaProperty, depth write (Firaxis rockform1)
* `blend`  - NiAlphaProperty 0x12ED threshold 0 + NiZBufferProperty 0xD (no depth write; Firaxis leafy shape 2)
* `cutout` - NiAlphaProperty 0x12ED threshold 128, depth write (Firaxis burnt forest: same flags, threshold 100)
* `double_sided=True` adds NiStencilProperty draw mode 3 (identical to Firaxis leafy's block)

## 4. Textures: naming, lookup, formats

* NiSourceTexture holds a file name, external. Fuji says `Fuji3.dds`, Dead Sea `.\mm4.dds`, Everest
  `c:\games\firaxis games\...\everest\peak_single.dds`, Devil's Table a path under `c:\users\kyle\...`; all of them
  draw, so the game falls back to the **bare file name in the model's own folder**. The oasis uses
  `..\..\..\shared\oasis.dds` (a relative path into the shared art folder). nifkit writes the bare file name and
  `verify()` refuses folders in it and checks the file exists beside the nif.
* Formats in use (texture, size, format): DXT1 (Uluru 128, Sinai 256, Devil's Table 256), DXT3 (most: Fuji, Kilimanjaro,
  Sopka, Krakatoa 256; Pamukkale, Basalt, Baikal 512), DXT5 (Barringer 128, Dead Sea 512), uncompressed 32-bit BGRA
  (Everest 256, Sugarloaf 128), 24-bit (Ngorongoro, Shark Bay 256). Sizes 128-512, square, powers of two; 256 is the
  usual size.
* About half carry mipmaps. Mipmapped headers are always flags `0xA1007`, caps `0x401008`, the full chain to 1x1
  (256 -> 9 levels). texkit writes exactly that; a 256x256 DXT1 with mips is 43,832 bytes and DXT3/DXT5 87,536 bytes,
  the same sizes as `tepui_autana.dds` and `sopka.dds`.
* Buttons: 64x64, DXT1 or DXT3 in the natural-wonder folders; the pack's own buttons are uncompressed A8R8G8B8 64x64
  (`art\ddsio.save_a8r8g8b8`), which the kit uses too.

## 5. Coordinates, units, scale

> Added 2026-12-23, measured in the real game: tile improvements are drawn at **0.9** of their modelled size, resources and features at
> full size; none of the three is rotated. Newer models follow `SCULPT_GUIDE.md`.

* **+Z is up**, the model sits on z = 0 (bases between -17 and +1 after scaling), centred on x = y = 0. +X is east,
  +Y north (the map's plot -> point conversion in the DLL grows with x and y; the default camera looks north).
* **One plot = 180 world units** (`PLOT_SIZE` 180.0 in `Assets\XML\GlobalDefines.xml`, the same in vanilla, Warlords
  and BtS; the DLL's `CvMap::plotXToPointX` uses it and exports `getPLOT_SIZE` to the exe). The 192 we were told does
  not appear anywhere. The models agree with 180: Firaxis' rockform1 is 152 wide, the 4-way burnt forest 210 and the
  4-way leafy forest piece 230 x 219 (trees overhang into the neighbours), Krakatoa's base disc 195, Fuji 164, Uluru 152.
* The art define's `fScale` multiplies the model; the natural wonders were modelled at any scale and fixed with fScale
  (Sugarloaf 0.002, Aurora 20). **Our convention: model in world units and use fScale 1.0.**
* Measured world sizes after fScale (x by y, height range):

| model | fScale | tris | world size | notes |
|---|---|---|---|---|
| Everest | 1.4 | 180 | 239 x 246, z -17..114 | the tallest; snow cap |
| Kilimanjaro | 6 | 113 | 217 x 215, z -14..57 | |
| Krakatoa | 0.7 | 270 | 195 x 195, z -3..77 | + 4 particle systems (smoke), scrolling lava |
| Fuji | 6 | 50 | 164 x 156, z -2..42 | |
| Sinai | 4 | 206 | 175 x 95, z -6..57 | |
| Uluru | 4 | 1,704 | 152 x 102, z -1..17 | |
| Pamukkale | 3.4 | 409 | 133 x 147, z -1..16 | |
| Barringer crater | 1 | 72 | 130 x 130, z -5..2 | mostly below z = 0 |
| Sugarloaf | 0.002 | 575 | 135 x 126, z 0..28 | modelled in centimetres |
| Nukuoro | 0.8 | 103 | 123 x 85, z -16..-4 | under the water surface |
| Sopka | 2.5 | 182 | 107 x 107, z 1..34 | |
| Aurora | 20 | 226 | 113 x 103, z 0..113 | animated glow ribbons |
| Baikal | 1.5 | 378 | 82 x 107, z 0..13 | |
| Basalt organ | 2 | 62 | 84 x 75, z -2..57 | |
| Pravcicka brana | 4 | 291 | 84 x 33, z -2..28 | |
| Devil's Table | 0.2 | 3,345 | 74 x 74, z -4..94 | the most detailed |
| Dead Sea | 1.5 | 160 | 95 x 152, z -5..6 | |
| Victoria Falls | 0.7 | 91 | 55 x 96, z -8..7 | |
| Firaxis rockform1 (feature) | 1 | 520 | 152 x 125, z -1..86 | |

  So a "big" natural wonder covers 130-240 units (0.7-1.3 plots) and rises 40-115 units; flat ones float 2-6 units
  above z = 0 or sink below it.
* Terrain heights **(game)**: the terrain heightmap tiles (`art/terrain/heightmap/*.tga`, 16 x 16) have flat land at
  64-66, ocean floor 26, peaks up to 254; `CIV4TerrainSettings.xml` has water height 50, fPeakScale 0.33,
  fHillScale 0.13. If heightmap units are world units, a peak rises roughly 254 x 0.33 = 84 units above flat land
  and a hill 30 - which matches the tallest feature models (Everest 114, Devil's Table 94). Natural wonders are
  placed on flat plots (`bRequiresFlatlands`) and drawn from the plot centre's ground height. Flat plots still vary
  by about 2 heightmap units, hence: **sink rims 4-6 units below z = 0** (skirts) and float decals **2-4 units above**.
* Lighting (`art/terrain/lights/sunlight.nif` in the mod's FPK): one directional light pointing from
  **(0.567, -0.434, 0.700)** towards the origin - the sun stands east-south-east, 44 degrees up - diffuse 0.95,
  plus an ambient light 0.3. Faces turned north-west are the dark ones.

## 6. Budgets

* Triangles: natural wonders 50-3,345 (median about 180; Uluru 1,704; Devil's Table 3,345); Firaxis features up to
  3,056 (the 4-way leafy forest piece) and 1,020 (burnt forest). A map shows at most a few dozen natural wonders, so
  the kit's aim is **1,500-6,000 triangles per landmark**, one or two textures of **256 or 512**; at most 65,535
  vertices per part (16-bit indices). Our three samples: 5,610 / 5,810 / 1,216 triangles.
* Texture memory: 512x512 DXT1 with mips 171 KB, DXT5 342 KB; 256 DXT1 43 KB.

## 7. Odd things

* Animated wonders (`bAnimated 1`): Krakatoa (NiParticleSystem smoke, NiTextureTransformController lava), Victoria
  Falls (scrolling water), Aurora (NiKeyframeController ribbons, 10.1.0.0), Great Barrier (`wheat.nif` + `.kfm` +
  4 `.kf` files with worked / not-worked states - a re-used farm). Kilimanjaro, Dead Sea and Sopka say `bAnimated 1`
  but contain no controller blocks (Ngorongoro and Shark Bay also say 1; their 4.2.2.0 files could not be parsed).
  The kit writes static models only (`bAnimated 0`).
* Firaxis trees carry a second flat shape named "Shadow": a blob-shadow decal 0.7 units above the ground, vertex
  coloured, NiZBufferProperty 0xD, alpha 0x32ED threshold 1. Features get no real shadows; fake ones like that work.
* Several models sink below z = 0 (Barringer crater -5..2, Nukuoro under water, the Firaxis crater feature -4..-1).
* Multi-texture use is limited to decal / gloss slots; no glow maps on the natural wonders (Aurora's `templeofairglow`
  texture is present but its nif only uses the base slot).

## 8. How the writer was proven

`python art3d\nifkit.py selftest`:

1. Firaxis `crater.nif` is rebuilt by `nifkit.build()` from its own geometry. Before alignment there are exactly 6
   differing fields - shape translation z (-2.995 vs 0), material name, alpha flags (0x32ED vs our 0x12ED), bound
   centre and radius. After copying those 6 values over, the rebuilt file is **byte-identical** (6,414 bytes).
   So every other field nifkit writes - header, block order, NiNode, both root properties, NiTriShape, texturing
   property, source texture, material, alpha, NiTriShapeData layout - is what Firaxis' exporter wrote.
2. The blocks nifkit adds for the other kinds (NiZBufferProperty 0xD, NiStencilProperty DRAW_BOTH,
   NiVertexColorProperty SRC_AMB_DIF, root properties) equal Firaxis `leafy01_01.nif`'s blocks field by field.
3. Every `nifkit.write()` re-reads the file from disk, checks it re-serialises to the same bytes, compares every block
   field by field with what was meant to be written, and runs `verify()` (counts, index ranges, degenerate
   triangles, unit normals, bounds recomputed, textures present beside the nif, power-of-two sizes).

What only the game can tell: whether these models draw at all (no reason they should not - the format is Firaxis'),
the true terrain height under them and how their rims meet it, lighting and fog-of-war tinting, whether alpha-blended
parts sort correctly against water, units, rivers and other blended features, and how big a plot looks at the game's
zoom levels.

## 9. What the game has told since (December 2026; how it was tried: SCULPT_GUIDE.md)

- Order: terrain, rivers, roads (they leave no depth behind), then features, improvements and units.
- A blended shape is sorted and drawn at the very end, farthest first. With "no sorter" (bit 13, kind `under` of nifkit) it is drawn at once, in the ORDER OF
  THE SHAPES IN THE FILE; in a feature that is before the improvements and units of the plot (run v4try1: soft ground, strip, shadow, halls, lanes, in that order).
- The ALPHA of vertex colours counts (NiVertexColorProperty as in section 4, blended shape): black with alpha 0..0.5 is a soft shadow at any place, without a picture
  of its own (v4try1); a picture can fade out toward a rim in the same way.
- On the terrains of Venus the engine paints the ground over everything that is blended; alpha-tested and opaque shapes stay (v3road1). On Mars, the Moon and
  Earth blended shapes work.
- A shape with zbuffer flags 0xD (tests depth, writes none) never cuts into a unit or improvement that is drawn after it: lanes near the middle of a plot.
