# Batch VK - wave 1 running list (r12-model-probe)

Brief of 2026-12-01 evening (coordinator; DECISIONS_R12 20). Rules: 2x2 / 3x3 only; no enclosure, court or platform
covering the lot; the model is the building on the city's ground. Helper calibration: `art3d\scenes\_r12_skyline_common.py`
(docstring "CALIBRATION FROM THE REAL GAME"). Staging: `python -I stage_VK.py` (verifies, copies, verifies the copy,
writes `models_VK.tsv` from every model's `meta.json`).

## Choice of the eight (VK = odd numbers of the coordinator's owned list, then odd wave-1 ranks)

| # | owned list / rank | building | decision |
|---|---|---|---|
| 1 | owned (1) | Colossus of Djehutihotep `BUILDING_HZ_COLOSSUS_OF_DJEHUTIHOTEP` | model (statue on its sledge, haulers) |
| - | owned (3) | Great Bath of Mohenjo-daro | SKIPPED: a C2C core wonder (`BUILDING_GREAT_BATH_OF_MOHENJO_DARO`), already drawn by C2C's own model `Art/Structures/Buildings/Great_Bath/bath_middle_east.nif` (art_census.tsv); not a pack wonder, not in our art define file |
| - | owned (5) | Library of Nineveh | SKIPPED: C2C core wonder with its own model (`Art/Structures/Buildings/Nineveh/Library_of_Nineveh.nif`) |
| 2 | owned (7) | Botanical Garden of Thutmose `BUILDING_HZ_GARDEN_OF_THUTMOSE` | model (Akh-menu hall with plant reliefs, pool, palms) |
| 3 | next owned pack wonder with a silhouette (fixture_ledger: player 0) | Nabta Playa `BUILDING_HZ_NABTA_PLAYA` | model - replaces the Great Bath. r12-model-b had claimed it too; after the INCIDENT below model-b gave it up to VK (wave1_VL.md). Ananda Temple (wave-1 rank 13), which I had picked meanwhile, is NOT taken - free for anyone |
| 4 | wave 1 rank 1 | Tower of Jericho `BUILDING_HZ_TOWER_OF_JERICHO` | model |
| 5 | wave 1 rank 3 | Newgrange `BUILDING_HZ_NEWGRANGE` | model |
| 6 | wave 1 rank 5 | Valley of the Temples `BUILDING_HZ_VALLEY_OF_THE_TEMPLES` | model (Temple of Concordia), 3x3 instead of the list's 3x2 |
| 7 | wave 1 rank 9 (rank 7 Chankillo is a 4x2 row of towers) | Tower of the Winds `BUILDING_HZ_TOWER_OF_THE_WINDS` | model - replaces the Library of Nineveh |
| 0 | redo | Step Pyramid of Djoser `BUILDING_HZ_STEP_PYRAMID` | v2 as 3x3 |

## Status (updated as I go)

| model | lot | triangles | MB (nif + dds) | status |
|---|---|---|---|---|
| hz_wm_step_pyramid (v2) | 3x3 | 322 | 0.106 | PASSED in game (sky18); STAGED 21:03 (replaces the 4x4 probe model; needs game pictures) |
| hz_wm_stelae_of_aksum | 2x2 | 498 | 0.120 | PASSED in game (probe); staged |
| hz_wm_pantheon | 3x3 | 1,158 | 0.164 | PASSED in game (probe); staged |
| hz_wm_colossus_of_djehutihotep | 2x2 | 688 | 0.134 | PASSED in game (sky18); staged |
| hz_wm_garden_of_thutmose (v2) | 3x3 | 1,418 | 0.166 | REWORKED 22:20 after sky18 (garden dominates); re-staged; needs pictures |
| hz_wm_nabta_playa (v2) | 2x2 | 486 | 0.120 | REWORKED 22:20 after sky18 (stones 9-17 high, light sandstone, no sand sheet); re-staged; needs pictures |
| hz_wm_tower_of_jericho | 2x2 | 274 | 0.105 | PASSED in game (sky18); staged |
| hz_wm_newgrange (v2) | 3x3 | 840 | 0.142 | REWORKED 22:20 after sky18 (white quartz 330 deg, 8 high, emissive; kerb band; 13 standing stones); re-staged; needs pictures |
| hz_wm_valley_of_the_temples | 3x3 | 792 | 0.135 | PASSED in game (sky18); staged |
| hz_wm_tower_of_the_winds | 2x2 | 330 | 0.109 | PASSED in game (sky18); staged |

All ten: `nifkit verify` + `texkit verify_dds` on source and staged copy, byte-identical (`stage_VK_out.txt`: ALL
OK); `models_VK.tsv` 10 rows, fScale 4.0, all art defines present in the live Horizons art define file; the patch's
reader (`test_skyline_models.py`) accepts all ten. Previews per model in `art3d\out\r12\hz_wm_<name>\`:
`preview_036/072/256.png` (south), `preview_<px>_y<yaw>.png` + `preview_sides.png` (the four corner views at
36 / 72 / 256 and a tilted-ground row), `review.png` (game zoom beside stock wonders and house markers, rough ground).

## Sources (fetched 2026-12-01; texts in `refs\`; the facts used are quoted in each scene's docstring)

* Colossus of Djehutihotep: en.wikipedia.org "Djehutihotep" (statue nearly 6.8 m, 172 workers, ropes and a slide,
  water poured in front). Statue posture and wig from the pack's splash (the tomb painting's statue is the seated
  block form). Scale 2.4 u/m x 1.3 for the statue; haulers 1.4 x.
* Botanical Garden of Thutmose: "Festival Hall of Thutmose III" (Akh-menu; tent-shrine decoration with tent poles;
  "The walls contain the Botanical garden of Thutmose III"); "Karnak". The pool and palms follow the pack's splash
  (the theme, not a claim that the hall had a pool).
* Nabta Playa: "Nabta Playa" (calendar circle of smaller stones with gates, the summer-solstice sunrise direction,
  alignments of large megaliths nearby). SYMBOLIC SCALE about 4 x (the real circle is about 4 m across - not stated in
  the fetched page; commonly given).
* Tower of Jericho: "Tower of Jericho" (8.5 m tall, about 9 m diameter at the base and 7 m at the top, walls about
  1.5 m thick, built against the town wall inside the town). The inner stair of 22 steps: commonly given, not in the
  fetched page.
* Newgrange: "Newgrange" (mound of earth and stones with grass on top, reconstructed quartz facade with rounded
  cobbles covering part of the circumference, 85 m wide and 12 m high, engraved kerbstones averaging 1.5 m, entrance
  stone about 3 m long). Height drawn about 2 x.
* Valley of the Temples: "Temple of Concordia, Agrigento" (6 x 13 columns on a crepidoma of four steps 39.42 x
  16.92 m, cella 28.36 x 9.4 m, columns 6 m with twenty flutes). Shown roofless with both pediments, as it stands.
* Tower of the Winds: "Tower of the Winds" (octagonal Pentelic marble, eight wind-god reliefs round the top, three
  steps, 12 m tall, about 8 m diameter, roof of 24 slabs carved like tiles). Porticoes (NE, NW), the round turret (S)
  and the triton vane (Vitruvius): commonly given, not in the fetched page.
* Step Pyramid v2: as in `notes_VK.md` (Wikipedia "Pyramid of Djoser").

## INCIDENT 2026-12-01 ~20:42 (r12-model-probe)

I wrote `art3d\scenes\hz_wm_nabta_playa.py` without seeing that r12-model-b had claimed Nabta Playa minutes before
(`staging\VL\_work\wave1_VL.md`); the Write replaced model-b's script, and my one quick run replaced the files in
`art3d\out\r12\hz_wm_nabta_playa\`. Model-b's original script is lost. The file now carries an ownership note at its
top. Model-b then yielded Nabta Playa to VK (wave1_VL.md), so VK models and stages it. From now on I check `wave1_VL.md` and the scenes folder before every new model.
## Rework after the wave-1 game pictures (BENCH_PROBES_R12 section 7, runs r12_pic_sky18_new / _save)

* **Nabta Playa v2**: in the player's Chicago the ring vanished among agave / cactus scrub (the saguaro features stand
  far taller than a hut). Now 16 ring slabs 9-11 high, three gate pairs 15-17, three inner stones 7-9, four megaliths
  11-14 to the south-east, all light sandstone (#ddcfae and lighter) for contrast against dark ground; the sand sheet
  is gone (contact shadow only).
* **Newgrange v2**: the quartz front never faced the camera and in shade turned dark grey. Now the white quartz wraps
  330 degrees, 8 high, brighter, over a grey kerbstone band all round; it is its own part with emissive 0.35 / diffuse
  0.75 so that the sides away from the sun stay light grey-white (the fixed-function material emissive is written by
  nifkit like every material; how strong it looks in the game is UNVERIFIED - the next pictures tell); a bigger entrance
  with the roof-box; the great circle of 13 standing stones (6-8.5) round the mound. Mound 36 across, 13 high.
* **Botanical Garden of Thutmose v2**: the garden dominates - four date palms round the kerbed lotus pool with papyrus
  clumps, three dark sycomore figs (W), three forked doum palms (E), six planted beds with pomegranate shrubs (S), two
  spiky exotic plants, and only a small columned relief kiosk (N). 1,418 triangles (under the 1,500 aim).
* Helper (_r12_skyline_common.py, additions / fixes, no signature removed): palm(..., width=0.9) new keyword;
  ing_band() / ing_arc() no longer run past the swatch edge when seg / u_rep is not whole (it drew black stripes
  on Newgrange's quartz; models built before used whole ratios and are unchanged).
* All ten re-verified and re-staged (stage_VK_out.txt ALL OK, models_VK.tsv 10 rows).