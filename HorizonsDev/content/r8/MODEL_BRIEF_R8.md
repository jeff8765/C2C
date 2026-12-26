# Round 8 "Crescendo" - brief for the graphics follow-up (animal re-skins, improvement models)

`<mod>` = `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos`,
`HZ` = `<mod>\HorizonsDev`.

Round 8 is INSTALLED in the real game since 2026-11-15 15:46 and its game tests are running. Three batches were
installed with stand-in ("donor") 3D models because the Windows session was locked and new models could not be
checked in game pictures: the 16 animals of batch WA look like the live animals they copy, and 13 tile improvements
of batches WI and WT use live improvement models. The session is unlocked now. Your task (which half is in your
prompt) is to make the real thing, as a follow-up update: nothing of yours enters the game until the bench owner
has pictured it in the real game and the coordinator has said yes.

## Read first

1. `HZ\content\r8\AGENT_RULES_R8.md` and `HZ\content\r8\DECISIONS_R8.md` (how to report: no message to `main`,
   end your turn with a final text; the disk rule).
2. `HZ\art3d\README.md` - ALL of it (the kit that writes Gamebryo `.nif` models and `.dds` textures from Python;
   the worked example; **the rule "no slabs, no walls"** learned from real game pictures; conventions; "Preview and
   verify") and `HZ\art3d\NIF_NOTES.md`. `HZ\content\r7\MODEL_BRIEF_R7.md` is the brief of the last model round:
   its rules about the ground (nothing ends at z = 0, no ground plate, soft blended decals, read at game zoom,
   triangle and texture budgets, verify the COPY) hold here too unless this file says otherwise.
3. `HZ\content\r8\ENGINE_FACTS_R8_WORLD.md`: what it says about improvement art (how an improvement's art define
   names its model, scale, how the model sits on land and on water plots, what the worker AI sees) and about animal
   units (art defines, `UNIT_SUBDUED_*`, scale).
4. Your rows of kind `reskin` / `model` in `HZ\staging\<B>\art_<B>.tsv` (the brief of each) and the batch's
   `notes_<B>.md` and generator `_work\gen_<b>.py`: which donor each thing uses today and where its art define is
   written. A swap is a table edit in that generator (path, scale), then the generator, the batch's checker and
   `python HZ\tools\validate_r8.py HZ\staging\<B>` - nothing else in the batch changes.
5. How earlier rounds read the game's packed art: the `.fpk` reader (README of `HZ`, section on the art build /
   "FPK"; `HZ\art3d\survey_existing.py`) - you need it to get a donor's `.nif`, `.kfm` and textures.

## Hard rules

* A damaged or truncated `.nif` crashes the game at start. Copy to staging only files that `nifkit.py verify` and
  `texkit.py verify` passed, verify the COPY again, and never write under `<mod>\Assets` yourself.
* Nothing is downloaded and nothing is hand-drawn: models from the kit, textures from code. A re-skin starts from
  the donor's own texture (the game's file), repainted by code.
* Keep every stand-in working until your replacement is verified: one model or animal at a time, each complete
  (files in staging, art define switched, batch checks clean) or not started. Say exactly which are complete.
* Stay inside: `HZ\art3d\scenes\hz_r8_*`, `HZ\art3d\out\hz_r8_*` (or the ids of your rows), `HZ\staging\<your
  batches>` (the model folders and the one generator table), your own scratch files. Do not change the kit's
  modules (helpers go into `scenes\_r8_<your name>_common.py`); report kit faults.
* Usage is scarce: one complete piece end to end first, look at it, then the rest; two review rounds at most.

## Animal re-skins (batch WA, 18 rows)

Sixteen animals plus two "Tales of" cards. Each row names the donor's art define and says how to repaint it.
What a finished re-skin is: a copy of the donor's model that points at YOUR texture (the texture file name is
stored inside the `.nif`: change it with the kit, keep everything else byte for byte where the kit allows), your
repainted `.dds` (same size and format as the donor's, mip levels as the donor has them), the donor's animation
left in place (the unit art define names the model and the animation set separately - find in the engine facts or
in a live re-skinned unit of the mod how a unit can use its own model with another unit's `.kfm`, and prove it on
ONE animal in a game picture before making the others), and WA's art define switched to your model. Paint on the
texture's own layout: load the donor texture, look at it (write it out as PNG and read it), find which regions are
body, belly, head, legs; change colour and pattern there (a colour remap keeps the donor's shading; rosettes,
stripes, scales and feather panels are painted in texture space and must not break at seams - keep patterns small
near seams). The briefs describe real animals: a naturalist should accept the result at game zoom, where the
animal is about 40 pixels long. Where a brief asks for something a texture cannot do (a different silhouette),
do what the texture can and say so.

## Improvement models (batch WI 4 rows, batch WT 9 rows)

Each row describes what stands on the plot. An improvement differs from the resource models of round 7: it may
fill most of the plot (0.6 to 0.9 plot across, as its row says), it is seen on every plot where the improvement
is built, often many side by side, and on WI's four also on WATER plots (origin = the water surface; no water
sheet of your own). The lessons of rounds 6 and 7 hold with full force: no plot-sized ground plate (it shows as a
square slab; use soft BLENDED ground decals with irregular alpha edges, or none), nothing ends at z = 0, rows of
fields or beds must not form a hard rectangle at the plot edge (break the outline, let the terrain show through),
and neighbours must not look like one tiled carpet: build the model so that it reads when eight copies surround
it. Look at three or four live improvement models first (extract and preview: a farm, a town, a fishing-boat
improvement, a lunar or Martian improvement) and match their size, brightness and level of detail. Green-world
improvements (WT) stand on the green Martian and lunar terrains (`TERRAIN_GREEN_MARS`, `TERRAIN_GREEN_MOON`):
preview on those colours. Budget: 400 to 3,000 triangles, one 256 x 256 texture (512 with a reason).

## Game pictures

When your first complete piece is in staging, and again when all are, END YOUR TURN and say in your final text
exactly what the bench owner must picture (ids, the unit or improvement Types, on which terrains, land or water,
alone and with eight neighbours for improvements; for animals: the wild unit and the subdued unit side by side with
the donor animal). The coordinator arranges the picture run on a sandbox stage and sends you the frames; expect one
rework round from them.

## Final text (at most 12 lines)

Which pieces are complete (in staging, verified, art define switched, batch checks clean) and which are not; per
piece one line (triangles or texture size, what it shows at game zoom); the preview sheet paths; what the bench
must picture; the piece you are least satisfied with; kit faults.
