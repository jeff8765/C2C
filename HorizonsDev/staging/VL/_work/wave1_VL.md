# Batch VL - wave 1 running list (r12-model-b, 2026-12-01)

Scenes `HZ\art3d\scenes\hz_wm_<name>.py` (+ my helper `_r12_skyline_b.py`), outputs `HZ\art3d\out\r12\hz_wm_<name>\`,
staged by `python -I staging\VL\_work\stage_VL.py` (verify source, copy, verify copy, compare bytes, write
`models_VL.tsv`; output `stage_VL_out.txt`: ALL OK). All fScale 4.0, static, no KFM, one 256 DXT5 texture, two shapes
(opaque + blended ground sheet at z 2.5), every solid runs on down to z = -20 in its own material.

| # | model | building type | lot | triangles | MB (nif + dds) | status |
|---|---|---|---|---|---|---|
| 1 | hz_wm_catalhoyuk | BUILDING_HZ_CATALHOYUK | 3x3 | 890 | 0.145 | GAME PASS; v1.1 re-staged: buried foot now plain mud plaster (the small dark base downhill) |
| 2 | hz_wm_dolni_vestonice | BUILDING_HZ_DOLNI_VESTONICE | 2x2 | 1,264 | 0.171 | v2 RE-STAGED (game: too small, read as a hut / pot): camp with 3 big kilns, emissive glowing mouths, bone hut - to be pictured |
| 3 | hz_wm_great_ball_court | BUILDING_HZ_GREAT_BALL_COURT | 3x3 (list: 4x2) | 508 | 0.118 | GAME PASS |
| 4 | hz_wm_tower_of_hercules | BUILDING_HZ_TOWER_OF_HERCULES | 2x2 | 250 | 0.103 | GAME PASS |
| 5 | hz_wm_pyramids_of_meroe | BUILDING_HZ_PYRAMIDS_OF_MEROE | 3x3 | 576 | 0.123 | GAME PASS |
| 6 | hz_wm_pillars_of_ashoka | BUILDING_HZ_PILLARS_OF_ASHOKA | 2x2 (list: 1x1) | 596 | 0.124 | v2 RE-STAGED (game: too thin): two thick pillars, oversized capitals, small 2-step plinths - to be pictured |
| 7 | hz_wm_lalibela_churches | BUILDING_HZ_LALIBELA_CHURCHES | 2x2 (list: 3x3) | 106 | 0.052 | v2 RE-STAGED (game: not seen in the hill city; sheet broke decision 20): no sheet, real rock rim + trench floor, DXT1 - to be pictured |
| 8 | hz_wm_tower_of_london | BUILDING_HZ_TOWER_OF_LONDON | 2x2 | 731 | 0.134 | GAME PASS |
| - | hz_wm_nabta_playa | BUILDING_HZ_NABTA_PLAYA | - | - | - | GIVEN UP: `r12-model-probe` claimed it too (wave1_VK.md) and rewrote the scene file at 20:42; it is theirs (batch VK) |

## Choice of the eight (deviations from the brief)

* Brief item 2 **Cleopatra's Needle** = `BUILDING_CLEOPATRAS_NEEDLE`, a CORE C2C wonder
  (`Assets\XML\Buildings\GreatWonders_CIV4BuildingInfos.xml`) that ALREADY has a model
  (`Art/Structures/Buildings/Cleopatra_Needle/Cleopatra.nif`, LSYSTEM_1x1, scale 0.15; `art_census.tsv`). Nothing to do.
* Brief item 6 **Hill of Tara** = `BUILDING_HILL_OF_TARA`, also CORE C2C (art define `Art/Empty.nif`, scale 0). The
  Act II path (`build_art.py --skyline`, `VK\_work\build_art_patch.md`) writes only the pack's own art defines, so a
  core wonder cannot get a model this way; and the hill is earthworks - no building silhouette. Skipped. (The same
  holds for Ha'amonga 'a Maui, core, no art - a fine trilithon if the coordinator ever opens core art defines.)
* Owned pack wonders with a built form: Catalhoyuk, Colossus of Djehutihotep, Botanical Garden of Thutmose, Kilns of
  Dolni Vestonice, Nabta Playa (player completions in `staging\JK\_work\fixture_events.tsv`). The probe has the
  Colossus, the Garden and Nabta; the rest are finds, caves, footprints, fish traps, a disc / wheel / flute / pebble.
  So VL has only two owned wonders; the other six come from the candidate list.
* Candidates: `candidate_classes_VK.tsv` has no rank column; "rank" = position among the wave-1 rows in file order
  (the probe reads it the same way, wave1_VK.md). Even ranks: 2 Catalhoyuk (owned, above), 4 Great Ball Court,
  6 Ifugao Rice Terraces, 8 Tower of Hercules, 10 Pyramids of Meroe, 12 Pillars of Ashoka, 14 Lalibela, 16 Tower of
  London. Ifugao skipped (terraces cover the lot; decision 5 makes terraces Act I improvement models). All the other
  even ranks are modelled - Lalibela taken because the loss of Nabta left one place open.
