# Batch VK - Act II probe models (r12-model-probe, 2026-12-01)

Three World Wonder models for the Skylines probe (DECISIONS_R12 5), built and staged as files only. Nothing under
`<mod>\Assets` was touched, `art\build_art.py` was not edited, the game was not started.

## 1. What is where

| what | path (HZ = `<mod>\HorizonsDev`) |
|---|---|
| shared helper | `HZ\art3d\scenes\_r12_skyline_common.py` (frustum, round pieces, saucer dome, prism, decal with own outline, previews, review, meta.json) |
| scene scripts | `HZ\art3d\scenes\hz_wm_step_pyramid.py`, `hz_wm_stelae_of_aksum.py`, `hz_wm_pantheon.py` (`python scenes\<name>.py full`, about 20 s each) |
| outputs | `HZ\art3d\out\r12\hz_wm_<name>\`: nif, dds (+png master), `meta.json`, `report.txt`, `preview_036/072/256.png`, `preview_036_x8.png` (the 36 px picture enlarged), `preview_twist.png` (the four city-twist corners), `review.png` (game zoom beside stock wonders, rough ground), the kit's own `_preview.png` / `_alone.png` / button |
| staged models | `HZ\staging\VK\Assets\art\Terrain\Horizons\hz_wm_<name>\hz_wm_<name>.nif + .dds` (copies verified: `stage_VK_out.txt`, ALL OK) |
| table for build_art | `HZ\staging\VK\_work\models_VK.tsv` |
| generator change | `HZ\staging\VK\_work\build_art_patch.md` (+ `.diff`, `make_build_art_patch.py`, `test_skyline_models.py`) |
| bench scenario | `HZ\staging\VK\_work\skyline_probe.py` (compiles in the game's Python 2.4.1: `py24_check_out.txt`) |
| helpers / evidence | `measure_stock.py` -> `measure_stock_out.txt`; `classify_candidates.py` -> `candidate_classes_VK.tsv`; `stage_VK.py`; reference texts in `refs\` |

| model | lot | footprint (units) | lot fill | height | triangles | texture | nif + dds |
|---|---|---|---|---|---|---|---|
| `hz_wm_step_pyramid` | `LSYSTEM_4x4` (72 x 72) | 54.7 x 63.6 | 76 / 88 % | 18.0 | 920 (792 solid + 128 sheet) | 256 DXT5 | 0.147 MB |
| `hz_wm_stelae_of_aksum` | `LSYSTEM_2x2` (36 x 36) | 24.0 x 17.0 (platform) | 67 / 47 % | 36.5 | 498 (426 + 72) | 256 DXT5 | 0.120 MB |
| `hz_wm_pantheon` | `LSYSTEM_3x3` (54 x 54) | 31.7 x 43.2 | 59 / 80 % | 24.1 | 1,158 (1,030 + 128) | 256 DXT5 | 0.164 MB |

All three: static, no KFM, `bAnimated 0`, two NiTriShapes (one opaque, one blended ground sheet at z 2.5), one
texture, every solid runs on down to z = -20, no ground plate. `nifkit.py verify` passes on the source and on the
staged copy (byte-identical). DXT5 because of the soft ground sheet (DXT1 would be 44 KB, but the sheet needs alpha).

## 2. Sources (fetched 2026-12-01 with curl; copies in `refs\`)

* Step Pyramid: en.wikipedia.org "Pyramid of Djoser" (`refs\wp_Pyramid_of_Djoser.txt`): six steps, 62.5 m (60-62.5) high,
  base 109 x 121 m, polished white limestone casing; enclosure wall 10.5 m high, over 1.6 km long, bastions every 4.1 m
  with 1,680 niches, 14 larger bastions with false double doors, the real entrance in the south-east corner of the
  east facade flanked by two towers, the entrance colonnade (40 reed columns) leading west to the south court; the
  south court between the pyramid and the South Tomb with the curved Heb-sed markers; the Heb-sed court with chapels;
  the northern mortuary temple. Enclosure 545 x 277 m: the commonly given figure (not in the fetched page; used only
  for the compression ratio).
* Stelae of Aksum: en.wikipedia.org "Obelisk of Aksum" (24 m, phonolite, two false doors at the base, window
  decorations on all sides), "King Ezana's Stela" (21 m, false door at its base, window apertures on all sides; the
  Great Stele 33 m lies collapsed), "Kingdom of Aksum" (stelae carved to resemble multi-storey towers); UNESCO World
  Heritage list entry 15, whc.unesco.org/en/list/15 (`refs\unesco_aksum.html`): "The largest standing obelisk rises to
  a height of over 23 meters and is exquisitely carved to represent a nine-storey building". Width and thickness
  are not in these sources: width = height / 8 from the proportion of photographs (ESTIMATE), thickness half the
  width.
* Pantheon: en.wikipedia.org "Pantheon, Rome" (`refs\wp_Pantheon,_Rome.txt`): portico with eight granite Corinthian
  columns in the first rank and two groups of four behind, under a pediment; rectangular intermediate block with the
  remains of a second, higher pediment; interior diameter = height to the oculus = 43 m; drum wall 6.4 m thick;
  oculus ring 9.1 m; column shafts 11.9 m + capitals 2.4 m, 1.5 m diameter, grey granite; the seven portico steps
  (1.3 m); the bronze doors 4.45 x 7.53 m; the lead roof (renovated by Martin V / Nicholas V). Portico width 33 m and
  the seven step rings of the dome: commonly given figures (not in the fetched page).
* Colour: the pack's own splash paintings `HZ\art\prod\splash\hz_step_pyramid.png`, `hz_stelae_of_aksum.png`,
  `hz_pantheon.png`.

## 3. What I computed

**Lot sizes.** ENGINE_MAP_SKYLINE A1.6: `CITY_LAYOUT_SIZE` 0.8 -> the 16-unit city grid spans 1.6 plots = 288 world
units -> 18 world units per city-LSystem unit [infer, the paper's]. `LSYSTEM_2x2` = 36, `3x3` = 54, `4x4` = 72 world
units. The LSystem node names are the generic leaves the paper names (`LSYSTEM_2x2 / 3x3 / 4x4`, `CLS:9153-9155` for 4x4).

**fScale = 4.0.** The exe draws a city building at NIF units x `fScale` x `CITY_BUILDING_SCALE` 0.25
(`CIV4DetailManager.xml`) x the generic ArtRef's Scale 1.0. The models are built in world units at their drawn size,
so `fScale` = 1 / 0.25 = 4.0. If the probe measures a different city unit u (world units per LSystem unit), only
the scale changes: `fScale = 4.0 x 18 / u` (one number in `models_VK.tsv`, nothing rebuilt).

**Correction to the paper (stock models measured again, `measure_stock_out.txt`).** The paper's stock footprints
("models fill their lot and may overhang it by a third") include Firaxis' flat SHADOW PLANES (a `*shadowMap.dds` quad
on the ground, reaching 20-40 units to the north-west). Without them, stock wonders fill only 55-80 percent of their
lot: Great Pyramid 52.6 x 55.9 on 72 (73-78 %), Stonehenge 30 on 54, Taj Mahal 37 on 54, Hagia Sophia 33 on 54,
Statue of Liberty 28 x 32 (58 high) on 54, Eiffel Tower 26 on 36 (65 high), Angkor Wat 30 on 36, Kremlin 27 x 29 on
36, Notre Dame 19 x 47 on 36 x 72. So I sized the models to 60-88 percent of the lot, never beyond it. Heights of
stock 2x2 wonders 32-65, 3x3 9-58, the 4x4 Great Pyramid 28.

**Monument scales.** Djoser 0.28 units per metre for the pyramid (base 34 x 30.6, 18 high: the real ratio), but the
enclosure (545 x 277 m) compressed to 52 x 62 so that the pyramid stays the main mass; Aksum 1.5 units per metre (24 m
-> 36 units, the tall thin silhouette the probe is meant to test); Pantheon 0.55 units per metre (portico front to
rotunda back 41.4 units; rotunda 56 m outside -> radius 15.4; drum 26 m -> 14.3; dome crown 43.5 m -> 23.9).

**fInterfaceScale** (pedia / production preview; framing UNVERIFIED, U4). Stock: largest raw NIF dimension x
`fInterfaceScale` comes to 27-59 units (Great Pyramid 74 x 0.36 = 27, Stonehenge 79 x 0.57 = 45, Taj Mahal 98 x 0.4
= 39, Eiffel 174 x 0.27 = 47, Angkor 123 x 0.48 = 59). Ours aim at about 45: Step Pyramid 64 x 0.7, Stelae 36.5 x 1.2,
Pantheon 43 x 1.0. Change the column in `models_VK.tsv` after the pedia pictures if the framing is off.

**Facing.** Front (main facade) toward -y = south in model space: the Pantheon's portico, the Aksum false doors and
altar, Djoser's south court / South Tomb (the real gate is on the EAST wall near its south end). The city layout is
turned 45 degrees (`CITY_TWIST`) and lots rotate by 90 degrees, so in a city the camera sees one of the four corners:
`preview_twist.png` checks all four at 72 and 36 px.

## 4. What the probe must show - checklist for the bench owner

Run `skyline_probe.py` (header has the command) with `scn_layout=a`, then `scn_layout=b` (every model once on flat
land, once on a hill), then `scn_mode=save` on a COPY of the newest save. Per picture, the log line `SKY pictures of
<tag> = city ... : <wonders>` says which wonder is in which city.

1. **Loaded at all** (U3): `resmgr.log` names none of `Art/Terrain/Horizons/hz_wm_*`; `PythonErr.log` empty; the log
   line `SKY BUILDING_HZ_... index N art define ART_DEF_...` for all three (types loaded).
2. **Drawn**: each model visible in its city at default zoom (`*_default.png`); if a city shows nothing, check the
   staged art define says `LSYSTEM_*`, the NIF path and `fScale 4.0` (build_art run with `--skyline=VK`).
3. **Size** (U2): Step Pyramid vs the stock Great Pyramid in the same city (layout a flat, layout b hill) - our
   pyramid's base should be about two thirds of the Great Pyramid's (34 vs 53 units) and its enclosure about the
   Great Pyramid's whole footprint; against the city's generic houses the Pantheon's drum should be clearly bigger
   than a house, the Aksum great stela the tallest thing in the city. If all three look 4 times too big or too small,
   the 0.25 is not applied the way the paper read it; if consistently off by a factor k, set fScale = 4.0 / k.
4. **Facing** (U5): which side of each model faces the camera (the Pantheon portico is the easy tell). Record it for
   production: if the exe turns generic lots at random, nothing to do; if every lot shows the same corner, future
   models can put their facade on that corner.
5. **Ground contact** (U6): close zoom on flat AND hill cities - no floating base (light gap under walls / platform),
   no model sunk so far that Djoser's walls or the Aksum platform vanish; the blended ground sheets (Djoser's sand
   court, Aksum's trodden earth, the Pantheon's paved forecourt, all at z 2.5) neither float visibly nor are cut into
   patches by the hill. If the sheets misbehave on hills, the fix is to drop them (models read without them).
6. **Recognisable** at default zoom to someone who knows the monument (coordinator's eye): stepped pyramid in a
   pale walled court; one tall grey storeyed slab with two smaller; grey dome with oculus on a warm drum behind a
   white-pedimented portico.
7. **Crowding** (U1, optional, the paper's S4): the default population 8 gives about 18 unique slots; note whether
   the 4x4 model always gets a lot beside the stock Great Pyramid.
8. **City screen** (`*_cityscreen.png`): the model is in the 3D view of the city screen.
9. **Pedia** (U4, `pedia_djoser / aksum / pantheon.png`): the model shows (not an empty box), whole and framed; note
   too small / cut off for the `fInterfaceScale` column.
10. **Save copy** (B3): no recalculation question in `save_first_screen.png`; the log lists the player's cities that
   own one of the three; if one does, the model appears there after nothing but the program restart. If none exists,
   the scenario grants the Step Pyramid to the capital and says GRANTED (that then only proves drawing in the old save,
   not "already built").

## 5. Production (40-60 models) - what I would change

* **Time per model** (measured here): the shared helper about 1 h (once); reference reading 10-15 min per monument;
  the first build of a model 15-25 min of writing; then 2-3 look-and-fix rounds of about 5 min each (a quick build is
  13-20 s, the full build with all sheets about 55 s for three in parallel). About 45 min per model of difficulty 1-2
  including notes; difficulty 3 (bridges, lattices, figures) 1-1.5 h because it needs new helper code first.
* **Shared material library.** Each model paints its own swatches; most recur. Move into `_r12_skyline_common.py`:
  limestone / sandstone / granite / marble / brick / stucco / lead / copper-green / gilt / terracotta tile / dark
  opening / glass painters with a coursed-block variant, the window/door/arch overlays, and a standard atlas layout
  (decal 128 + sixteen 32-px swatches + eight 32-px spares) so a new model picks names instead of writing painters.
  Keep one texture per model (sharing one texture between models saves nothing at 88 KB and couples the models).
* **Lessons from the previews:** (a) from the south-east every face a 45-degree camera sees is sun-lit, so steps and
  storeys must carry their shape in the TEXTURE (dark lip under every tread, dark windows), not only in geometry;
  (b) a ground sheet must never lie over a raised part (Aksum's first try drew the earth sheet over the platform):
  mask the sheet out where any top is below z 2.5; (c) two masses of one colour merge at 36 px (the Pantheon's
  portico roof was lightened to separate it from the dome); (d) the 45-degree city twist makes `preview_twist.png`
  the real review picture, not the south view.
* **Drop the ground sheet if the probe shows trouble on hills** - DXT1 then halves the texture (44 KB).
* **Kit families of the 80 candidates** (`candidate_classes_VK.tsv`, first family): STEP 23, ROUND 18, SHAFT 13,
  TEMPLE 7, and 19 that need a new helper first. In all 28 rows touch a new helper: lathe profile (onion domes,
  stupas, hyperboloid, twisted tower, spires) 6, arch / span (bridges, iwan portals) 6, lattice (Blackpool Tower,
  masts, derrick, dish frames) 5, pagoda eaves (pagodas, dzong, torii) 4, rock / cliff face (Sigiriya, Mogao,
  Kailasa, Mont-Saint-Michel) 4, figures (statues, sphinx rows, Tower of the Sun) 3. **31 of the 39 rows of the probe
  and waves 1-2 need no new helper** - the early eras are blocks, steps, drums and shafts. Order for production: waves
  1-2 with the existing code (about 2 agents x 8 models), the lathe and arch helpers before wave 3, lattice / figure /
  rock rows last or as reserves.

## 6. Open / UNVERIFIED (only the game can tell)

* U1-U6 of ENGINE_MAP_SKYLINE, in the checklist above. Particular to these models: the blended sheets at z 2.5 on
  hill cities; the Aksum platform's sides continue outward below ground (bevelled to z -20) and would show as an
  earth-coloured bank only where the terrain falls more than about 1 unit below the plot centre; the Djoser walls
  run straight down to -20 and on a strongly falling lot would show their full height (the same as any stock building).
* Whether a building NIF under `Art/Terrain/Horizons/` loads (U3): features and improvements do; nothing in the
  source limits building art to `Art/Structures`.
* The texture is referenced by bare file name beside the NIF (as for every pack model since round 6).

## 7. After the picture session (2026-12-01 evening; DECISIONS_R12 20, BENCH_PROBES_R12 section 5)

Seen in the game: Pantheon and Stelae PASS (flat, hill, the player's cities); the 4x4 Step Pyramid drew well on
flat ground but stood as a raised box with a dark skirt on a hill, lost its lot to the stock Great Pyramid in a
size-8 city and was not drawn at all in the crowded capital. The calibration (scale confirmed - fScale 4.0, a house
about 9.5 units; previews' colour = game colour; the camera sees a corner; hills expose 10-15 units below z 0; city
wheat grows through empty footprints; only 2x2 / 3x3) is written into the docstring of
`art3d\scenes\_r12_skyline_common.py` ("CALIBRATION FROM THE REAL GAME"), which also gained (additions only):
`ALLOWED_LOTS` (finish() refuses other lots), `HOUSE_UNITS`, `TILT`, `Flat(slope=...)`, `HouseMarker`,
`previews_sides()` (four corner views at 36 / 72 / 256 + a tilted-ground row; called by finish()), house markers in
`review()`, `ring_arc()`, `p_frond()` + `palm()`. `skyline_probe.py`: `cap.isNone()` replaced by
`cityOk()` (Python 2.4 check OK). The Step Pyramid is now v2 (3x3, the pyramid alone + a low gate fragment, the foot
running on down in the same masonry). Wave 1 of VK: `wave1_VK.md`.