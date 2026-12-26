# Batch VL - Act II wave 1 models (r12-model-b, 2026-12-01)

Eight World Wonder models, built and staged as files only. Nothing under `<mod>\Assets` touched, `art\build_art.py`
not edited, the game not started. Method and conventions exactly as batch VK (`VK\_work\notes_VK.md`, the helper
`art3d\scenes\_r12_skyline_common.py` with its "CALIBRATION FROM THE REAL GAME" rules: 2x2 / 3x3 only, no lot-covering
platform, buried parts in the building's own material, ground sheet at most building + 4).

## Files

| what | path (HZ = `<mod>\HorizonsDev`) |
|---|---|
| scenes | `HZ\art3d\scenes\hz_wm_<name>.py` (`python scenes\hz_wm_<name>.py full`) |
| my helper | `HZ\art3d\scenes\_r12_skyline_b.py` (`rail`, `tapered`, `pyramid`) |
| outputs | `HZ\art3d\out\r12\hz_wm_<name>\` (nif, dds, meta.json, previews 036 / 072 / 256, preview_twist, preview_sides, review) |
| staged | `HZ\staging\VL\Assets\art\Terrain\Horizons\hz_wm_<name>\` (nif + dds, copies verified: `stage_VL_out.txt` ALL OK) |
| table | `HZ\staging\VL\_work\models_VL.tsv` (VK column format; all art defines exist in the installed Horizons art file) |
| references | `HZ\staging\VL\_work\refs\wp_*.txt` (Wikipedia plain-text extracts, fetched 2026-12-01 by `fetch_refs.py`; the source URL is the first line of each) |

## Sources and readings per model

Colour reference for all: the pack's splash paintings `HZ\art\prod\splash\hz_<stem>.png` (looked at for each).

* **Catalhoyuk** (3x3): en.wikipedia.org "Catalhoyuk" - mudbrick houses "crammed together in an aggregate
  structure. No footpaths or streets", entered through roof openings by ladders, rooftops as streets, houses
  rebuilt on rubble so the town rose into a mound; plastered interiors, communal ovens on the roofs. Model: 30
  houses on a 6 x 6 honeycomb of 6.4-unit cells (about 5 m), one to four storeys of 3.4 units rising to the middle,
  two courtyards and the cut corners left open, roof hatches, 6 ladders, 3 domed roof ovens, a shrine wall with the
  splash's red panel and bull's horns. 38 x 38, 17.7 high with ladders.
* **Kilns of Dolni Vestonice** (2x2): en.wikipedia.org "Dolni Vestonice (archaeological site)" - huts inside a fence
  of mammoth bones round a large fire; upstream a lean-to dug into an embankment with about 2,300 clay figurines "in
  and around the remains of a kiln", "one of the first instances of a covered oven, hot enough to fire clay". There
  is no monument: the model is the camp as the splash paints it - a domed clay kiln (scaled up about 2x, r 5, 7.6
  high) with a glowing mouth south, the lean-to on its bank behind, two pale hide tents with crossed poles, six pairs
  of mammoth tusks on an arc. The weakest likeness of the eight by nature (no real silhouette exists); it reads as an
  orange domed oven among pale tents, unlike the city's dark huts.
* **Great Ball Court** (3x3; the list said 4x2): en.wikipedia.org "Chichen Itza" - 168 x 70 m, the North Temple, the
  bigger ruined South Temple, the Temples of the Jaguar built into the east wall, the Upper Temple with two
  feathered-serpent columns. Alley width, wall height and the rings are commonly given (not in the fetched page).
  Plan 0.3 units per metre (50 units along y), heights x 2.5 so that the walls read (6.5 high); alley 11 wide.
* **Tower of Hercules** (2x2): en.wikipedia.org "Tower of Hercules" - Roman, late 1st century, architect Gaius Sevius
  Lupus (inscription), the 34 m core restored with a new 21 m fourth storey by Eustaquio Giannini. Square plan and the
  diagonal ramp bands of the facade: commonly given. 0.65 units per metre: 7.4 square core in three storeys to 22,
  octagonal stage, glazed lantern, dark dome to 36.
* **Pyramids of Meroe** (3x3): en.wikipedia.org "Pyramids of Meroe" - sandstone, under 30 m, "steep angle of 72
  degrees", stepped, "slightly flattened at the top", on a low base; royal pyramids of the first group 18 m a side;
  chapels with a pylon in front. 0.9 units per metre: seven pyramids of 8.5-16 a side (largest 24 high), two
  truncated (the beheading of many tops is commonly told of Ferlini, 1834 - not in the fetched page), each with a
  chapel and pylon to the east.
* **Pillars of Ashoka** (2x2; the list said 1x1): en.wikipedia.org "Pillars of Ashoka" - monolithic, Mauryan polish,
  buff Chunar sandstone with small black spots, plain round slightly tapering shafts with no base, capital = lotus
  bell + abacus + animal; "Lion Capital of Ashoka". Heights of 12-15 m commonly given. Three pillars (Sarnath four
  lions, Rampurva bull, Vaishali lion), shafts about twice their true thickness so they read; railing ring round the
  main pillar.
* **Rock-Hewn Churches of Lalibela** (2x2; the list said 3x3): en.wikipedia.org "Church of Saint George, Lalibela" -
  carved downwards from volcanic tuff, late 12th / early 13th century, trench 25 x 25 x 30 m, reached by a narrow
  canyon. The cross plan with three nested crosses on the roof: the familiar aerial picture and the pack's splash.
  The terrain hides anything below z = 0, so the trench is PAINTED as a dark soft sheet (28 across, z 2.5) and the
  church is solid with its roof at 4.6: two units of wall with the window register above the dark pit.
* **Tower of London** (2x2): en.wikipedia.org "White Tower (Tower of London)" - William the Conqueror, early 1080s,
  whitewashed 1240; square towers at the western corners, round stair tower at the north-east, the chapel apse at the
  south-east; 36 x 32 m, 27 m high. The keep alone (decision 20: no curtain walls). 0.7 units per metre: 25.2 x 22.4 x
  18.9, lead ogee cupolas (commonly given) on the four turrets to about 28.

## Looked at (previews, all four corner views at 36 / 72 / 256 and tilted ground)

All eight read as their monument at 72 px and keep a distinct colour mass at 36 px: Catalhoyuk a pale tan honeycomb,
Dolni Vestonice an orange dome among pale tents, the Ball Court two long pale walls with a red-friezed temple,
Hercules a tall pale square tower with a dark dome, Meroe a cluster of steep red-brown pyramids, Ashoka three pale
columns with capitals (thin at 36 px - the weakest silhouette after Dolni), Lalibela a pink cross in a dark square,
London a white keep with four dark cupolas. Changes made after looking: Catalhoyuk heights raised and walls darkened
against paler roofs; Hercules ramp bands strengthened, long baked shadow faded; Ashoka shafts thickened, shadow sheet
limited; London roof lowered behind the parapet and lightened; Ball Court alley widened.

## Open / for the bench (UNVERIFIED until the game pictures)

* **Lalibela's painted pit on a hill**: a 28-unit flat sheet at z 2.5 will be cut by rising ground and float over
  falling ground; the probe's sheets were smaller (Pantheon forecourt). If it fails on a hill, the fallback is the
  church alone (drop the sheet; the cross still reads, without the pit).
* **Baked shadows turn with the lot**: the soft shadow in each sheet is baked for the game's sun in model space; a lot
  turned by 90 / 180 / 270 degrees turns it too. Kept short for that reason (worst case: the tall Hercules / Ashoka);
  the bench should glance at a turned lot.
* **Ashoka at 36 px**: three thin columns may disappear among huts; if so, thicken further or drop the two smaller
  pillars for one bigger.
* **City clutter**: the Ball Court's alley (11 x 28) is open city ground - wheat fields may grow in it (the probe saw
  them grow through Djoser's court).
* `fInterfaceScale` (pedia framing) set by the VK rule (largest dimension x scale about 45); check in the pedia pictures.

## Incidents (said plainly)

* Nabta Playa was claimed by both modellers; `r12-model-probe` rewrote `scenes\hz_wm_nabta_playa.py` while I was
  iterating on it. I dropped it; my one quick build in `out\r12\hz_wm_nabta_playa\` was overwritten by theirs.
* My first run of `stage_VL.py` (made from `stage_VK.py` by text replacement) kept VK's ten model names, because the
  probe had changed that line in the meantime: it copied VK's ten models into `staging\VL\Assets\...` and wrote a
  10-row `models_VL.tsv`. Nothing of VK's was changed (the script only reads `art3d\out\r12`). I deleted those ten
  copies from VL, fixed the names and re-ran: VL now holds exactly my eight (ALL OK, 8 rows).

## Rework after the game pictures (BENCH_PROBES_R12.md section 7, coordinator 2026-12-01 evening)

Game verdict: PASS Catalhoyuk (small dark base downhill), Great Ball Court, Tower of Hercules, Pyramids of Meroe, Tower
of London; NEEDS WORK Dolni Vestonice, Pillars of Ashoka, Lalibela. Rebuilt, previews (four corners at 36 / 72 / 256 +
tilted ground) looked at, verified and re-staged (`stage_VL_out.txt` ALL OK, `models_VL.tsv` 8 rows):

* **Catalhoyuk v1.1**: the buried foot of every house uses a plain mud-plaster swatch (was the darkest wall swatch
  with its dark foot band); geometry unchanged.
* **Kilns of Dolni Vestonice v2** (1,264 triangles, 3 shapes): a camp filling about 30 x 28 of the lot, 10 high -
  three domed clay kilns (r 5.8 / 4.6 / 4.0, crowns 10 / 8.4 / 7.4) with smoke-black crowns and stoke-hole porches
  whose glowing mouths face south-west, south-east and north-east; a mammoth-bone hut (ring of stacked bones, hide
  dome, tusk arch over the north-west door); an open tusk frame; a hide drying rack; contact sheets round each piece
  only. The fire mouths are a separate shape with material emissive 0.75 so they glow on the shaded side too
  (UNVERIFIED in the game: whether the exe honours a building material's emissive colour - if not they are still
  bright orange in the texture).
* **Pillars of Ashoka v2** (596 triangles): two pillars only, about three times true thickness - the Sarnath type
  (shaft 6 thick to 27, oversized bell and wheel abacus, four lions, crown 41.5) and a Vaishali type (5.2 thick, one
  lion, crown about 31), side by side along x so that no corner view puts one behind the other; each on a small
  two-step plinth (10 and 8.6 square). No railing.
* **Lalibela v2** (106 triangles, DXT1, no blended sheet at all): the cross (19 across, roof 6.0) stands in a trench
  whose rim is real geometry - a ring of red rock 2.4 high, outer foot 27.6 square (77 percent of the lot), battered
  outer faces that run on down to z = -20 as rock (on a hill the downhill side shows a red rock face); the trench
  floor is a dark rock surface at z 0.3 only inside the rim. The access canyon notch was left out (below one pixel; it
  drew a stray wedge).

## Lalibela, pass 2 (v3, 2026-12-02; after BENCH_R12.md Stage B: "hill: the trench is a box whose outer walls stand ABOVE the slope")

Offline only (no game, nothing installed, `models_VL_held.tsv` and every other model / table untouched).

* **Why v2 failed**: its rim was a square ring whose straight battered faces ran on down at one slope; the game's
  camera looks across a CORNER, and the square's corners stood 19.5 from the centre, so on a hill the downhill corner
  showed a planar red-brown prow about 2.4 + 0.3 x 19.5 = 8.3 units tall (14.7 at a 26.6-degree slope): a block.
* **What changed** (`art3d\scenes\hz_wm_lalibela_churches.py`, v2 kept as `_work\hz_wm_lalibela_churches.py.bak_r12lali`):
  * The church is the figure: Greek cross 17.2 across (was 19), on a plinth step, roof 8.0 (was 6.0) with the three
    nested crosses, two window registers - it rises about 6 units out of the rock.
  * The surround is one CLOSED, irregular outcrop of red tuff on a polar grid of 28 columns, each with its own angle
    jitter, inner radius (9.8-10.8, always 0.5+ clear of the plinth), crest height (1.0-2.65, mean 1.8: saddles and
    humps, no flat top) and width; outer foot at r 11.9-13.8 (round-irregular, no corner, no straight edge).
  * Below z 0 the outer face goes on as the SAME rock (bedding, vertical joints, lichen - no dark band) steeply (about
    75 degrees) with a broken bedding ledge 1-3 units below ground, to z -20. Steep on purpose: on falling ground the
    exposed rock ends where the skirt meets the slope; a gentle skirt meets a falling slope far out and shows more.
  * Six tors (faceted rounded rocks, in clusters, down to z -14) straddle the outline; seven talus boulders lie
    wholly UNDER the flat ground against the skirt (tops 1.7-3 below z 0): unseen on flat ground, they come out as
    scattered rocks at the foot of the exposed face when the ground falls away. Two fallen blocks in the trench.
  * The trench floor (z 0.3) is enclosed on every side by the rim's inner wall, so its edge never shows; on the
    rising side the terrain simply buries floor and rim (the church looks cut into the hillside).
* **Why it should hold on a hill**: what a falling slope exposes is now broken rock with ledges and boulders, and it is
  shorter than v2's prow: crest-to-slope rock face on the downhill side (computed per column)
  4.5-6.4 units at 15 degrees (v2: 6.4 on the axis, 8.3 at the corner), 5.6-7.7 at 20 degrees (v2: 8.0 / 10.7),
  7.3-9.7 at 26.6 degrees = "the ground drops a quarter of the footprint" (v2: 10.5 / 14.7). The church (roof 8)
  stays the tallest thing on every side. Exposure cannot go lower without shrinking the church: it is about
  slope x 13 + crest.
* **Numbers vs the two hill-passing models**: footprint above z -1.5 30.3 x 27.6 incl. tors (rim foot 24-27.5) = 84 /
  77 percent of its 2x2 lot (Catalhoyuk 38.4 x 38.6 = 71 percent of 3x3, Meroe 45.3 x 42.6 = 84 / 79); height 8.0
  (17.7 / 23.6); skirt to z -20 like both (tors / talus to -14); 1,369 triangles (890 / 576; batch range 250-1,418);
  181.5 KB (nif 137.7 KB, flat-shaded rock = many vertices; dds 43.8 KB 256 DXT1; batch 103-171 KB).
* **Checks**: kit `full` build - nif re-read byte-identical, 8 blocks equal field by field, 0 degenerate; dds decodes,
  9 mips; staged copies re-verified (nifkit.verify, texkit.verify_dds) and byte-equal to the export.
  sha1 nif f38352e87c58bd3ed7b30e46fe345e0649a2a4c4 -> **4b3dc5769e0a0bd6c14df931e274bc826fe3b137**,
  dds f4419f3dbb921203992afa1ec39ce68163ee74b0 -> **2b23644f12c4c9a0c30a712742e4d3e7028cf155**.
  Old pair: `_work\hz_wm_lalibela_churches.nif.bak_r12lali` / `.dds.bak_r12lali`; v2's whole out folder:
  `_work\lali_v2_out_r12lali\`.
* **Pictures** (`HZ\art3d\out\r12\hz_wm_lalibela_churches\`): `hill_check.png` (from above, the four corners flat,
  ground falling toward the camera at 15 / 20 / 26.6 degrees across a corner and along an axis, falling sideways,
  low view, rough ground, game pitch) - made by the new `art3d\scenes\_r12_lali_hillcheck.py [nif] [png] [label]`;
  `hill_check_v2.png` = the same sheet for v2 (shows its block); `preview_sides.png`, `preview_twist.png`, `review.png`.
* **Open for the bench**: whether the real hill ground falls more steeply than 26.6 degrees inside a 2x2 lot; at
  15-20 degrees a few talus tops show as small separate stones a little away from the rim (1-2 px at game zoom); the
  pit floor is narrower than v2's (the church is taller and the rim rounder), so the "trench" reads mostly in the
  corners - check the flat city at default zoom.
