# Round 7 "Tapestry" - brief for a 3D modeller (map resource models)

`<mod>` = `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos`,
`HZ` = `<mod>\HorizonsDev`.

Round 7 adds 17 new map resources (batch TR). Each needs a small static 3D model that the game draws at the centre
of the plot that holds the resource. You build the models named in your task with the pack's own Python kit
`HZ\art3d` (it writes Gamebryo `.nif` models and `.dds` textures from code; nothing is downloaded, nothing is drawn
by hand, every model is original).

## Read first, in this order

1. `HZ\content\r7\AGENT_RULES_R7.md` (hard rules; rule 8 about long jobs matters: the PC is busy and Python starts
   slowly - run things in the background and wait in a foreground loop).
2. `HZ\art3d\README.md` - ALL of it: the worked example, **the RULE "no slabs, no walls"** (learned from real game
   pictures), conventions (units, axes, origin, materials, textures), water landmarks, "Useful pieces", "Preview
   and verify". `HZ\art3d\NIF_NOTES.md` for background.
3. `HZ\content\r7\ENGINE_FACTS_R7_BONUS.md`: Recommendations (a) point 2, and sections 3.3, 3.4, 3.5 (what live
   resource models are like, how a resource model sits on the plot, the sea).
4. Your rows of kind `model` in `HZ\staging\TR\art_TR.tsv` (id `hz_bn_<name>`: what stands on the plot, sizes,
   colours, ground) and the resource table in `HZ\staging\TR\notes_TR.md` ("where": the terrains and features the
   resource appears on - your model must read on every one of them).
5. Live precedents, to see size and manner at the game's zoom: the extracted live resource models in
   `HZ\content\r7\bonus_probe\models\` with their measurements in `bonus_probe\models_survey.tsv` - preview three
   or four static ones with `preview.py` (mushrooms, prickly pear, geode, prime timber; murex for the sea).
6. Two or three round-6 scene scripts in `HZ\art3d\scenes\` as code examples (pick ones with rocks, trees or sea
   stacks; `_m3_common.py` has `stack()`, `tube()` bent trunks, `dead_tree()`, `shelf()`).

## What a resource model must be (differs from the round-6 landmarks!)

* **A compact clump at the plot centre: 70-120 units across, 15-60 high** (plot = 180). Never a plot-filling
  field or plate: the improvement built on the resource (plantation, mine, quarry, fishing boats) draws its own
  pieces around your model, and the plot's own terrain, forest or jungle shows around and under it.
* **No ground plate at all.** The game's terrain is the ground. If the subject needs a patch of its own ground
  (a salt crust, spoil, foam), make it a small soft BLENDED decal with an irregular alpha edge, at z 2.5-4 on land
  (z 1-2 on water), no wider than the clump.
* **Nothing may end at z = 0.** The real ground lies up to about 10 units below the origin on flat plots and falls
  up to 30 across a HILLS plot (cinchona, lapis lazuli and malachite stand on hills). Every solid part that
  touches the ground continues downward, getting no wider, to at least z = -20 (hill resources: -34): trunks,
  stakes and posts simply run on down; rocks and mounds slope down under the ground on every side (never a
  vertical skirt, never a flat rim); loose things (billets, blocks, tubs, racks, a sledge) stand on such a rock or
  mound, or get their own hidden foot. Check with `--rough` and `--drop 0`, `6` and `12`.
* **It must read at the game's zoom**, where the whole plot is about 120 pixels wide and your clump 50-80: one
  strong silhouette and the resource's signature colour in a big enough patch (the blue of lapis, the red of
  coral, the white of guano, the rust-red stripped trunk of the cork oak). Small props (a pick, a rack, a
  windlass) are welcome only if they do not turn the clump into clutter. Exaggerate the telling part.
* It may stand inside a forest, jungle, savanna or bamboo feature (trees all around it) or on bare ground: make
  trees and shrubs clearly different from the game's forest trees (form, colour, the worked detail).
* Sea models (oysters, red coral, sturgeon): the origin is the water surface; span about z -8 to +12; no water
  sheet of your own; foam or ripples as one blended decal at z 1-2; things under water show at half strength.
  No animation exists in the kit: a static pose.
* Budget: **300-2,500 triangles**, one texture of 256 x 256 (512 only with a reason written in the script), DXT1
  when opaque, DXT5 for soft alpha; foliage as low-polygon solid crowns or as `'cutout'` cards - whichever reads
  better at game zoom (look, do not assume). Baked ambient occlusion, no baked sun.
* No text, no letters, no flags, no people. Birds (guano) are simple static shapes.

## Files

* Scene script: `HZ\art3d\scenes\hz_bn_<name>.py`, ending in `landmark.finish('hz_bn_<name>', ...)`, which writes
  `HZ\art3d\out\hz_bn_<name>\` (`hz_bn_<name>.nif`, `hz_bn_<name>.dds` [+ `hz_bn_<name>_<part>.dds`], previews,
  `report.txt`). The art define is already written by the batch author and expects exactly
  `Art/Terrain/Horizons/hz_bn_<name>/hz_bn_<name>.nif`, `fScale 1.0`.
* When a model is finished and verified, copy `hz_bn_<name>.nif` and its `.dds` textures (no png, no button, no
  report) to `HZ\staging\TR\Assets\art\Terrain\Horizons\hz_bn_<name>\`. A truncated or damaged `.nif` crashes
  the game at start: copy only files that `nifkit.py verify` and `texkit.py verify` passed, and verify the COPY
  again.
* Write nothing else outside `HZ\art3d\scenes\hz_bn_*`, `HZ\art3d\out\hz_bn_*` and that staging folder. Do not
  change the kit's own modules (if you need a helper, put it in your scene script or in
  `scenes\_r7_<your name>_common.py`); if you find a fault in the kit, report it.

## How to work

1. One model first, end to end (script, verify, previews on its terrains, rough ground, game zoom) - LOOK at the
   pictures with the Read tool and compare with the live precedents: is it as large, as bright and as clear as
   they are? Then the others.
2. At least two review rounds per model. Typical faults: too small or too dark at game zoom; a tree that is a
   green blob like every other tree; the signature colour lost in ambient occlusion; a part floating over low
   ground; a visible straight edge; a decal swallowed by the ground (below z 2.5) or showing as a square.
3. The real game will be pictured later by the bench owner; you may get a rework round from those pictures.

## Final message (compact)

Per model: triangles, footprint and height, textures, the path of its preview sheet and of its rough-ground
checks, what it shows at game zoom in one line; which models are copied to staging (and verified there); the
model you are least satisfied with and why; faults or wishes for the kit.
