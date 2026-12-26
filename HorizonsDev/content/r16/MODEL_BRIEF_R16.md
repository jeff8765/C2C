# Round 16 "Sunward" - brief for the modeller (`r16-look`, second task)

Your picture probe decided the looks (decision 8). Now build the real pieces. `HZ`, `R16` as in
`R16\AGENT_RULES_R16.md`. In THIS task you do not start the game (rule 1 is back in force for you until the
coordinator hands you the picture run); offline previews only.

## Read first

`R16\DECISIONS_R16.md` decisions 8-10; `R16\CONTENT_PLAN_R16.md` sections A, B, C and K;
`R16\plan\models_r16.tsv` (your list: 10 built pieces, 38 files - names, triangle budgets, materials, sizes);
`R16\plan\items_r16.tsv` (the features that use them); `R16\INTERFACE_CHANGES_R16.md` if it exists.

## Build

Into `R16\staging\MF\Assets\art\Terrain\Horizons\<folder>\` with exactly the file names of `models_r16.tsv`
(the XML author `r16-xml` writes the art defines against those names at the same time; if a name or a variety
count must change, write one dated line into `R16\INTERFACE_CHANGES_R16.md`). Scripts and previews under
`R16\look\models\`; one script builds everything (`make_models_r16.py`), rotations and offsets written by it.

What your own probe taught, as requirements:
- Films: `cutout_nb`, silver / gold mirror faces, emissive about 0.7, 25-35 units - they must read at zoom 0.6
  as bright slivers, not grey ones. The eight bearings follow the Sun's circle; the arcs of neighbouring plots
  must meet at the plot edge so that a filled ring reads as concentric arcs, never as a striped square. Render a
  preview of a FULL ring (use the real ring geometry of the player's map from `R16\research\CENSUS_SWARM.md` C3
  / its script) at the three densities to prove it before you call the films done.
- The berth: faint on purpose - it marks a place and must not read as a field; 104 of them will be on screen.
- Veils: blended, tileable over neighbouring Sun plots without a visible seam or a brighter overlap line; two
  opacities; the Sun must still read as the Sun under the lighter one.
- Quarry cuts on Mercury's bright ground: low, dark, no straight-edged slab, no vertical wall above ground.
- Every .nif verified by `nifkit.verify` after writing; a table of file, triangles, texture, sha1 in
  `R16\look\models\MODELS_R16.md`, with the preview sheet `R16\look\models\SHEET_MODELS_R16.png`.
- The optional great ring is NOT built now.

## Hand back

Final text, at most ten lines: the files (count, total triangles, total bytes), what the previews show, what
you could not judge without the game (the list for the picture run), any interface change. No messages. Then
end your turn.
