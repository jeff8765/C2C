# KA - models (modeller r12-model-c, 2026-12-01)

## What is staged

| id | Type / art define | file (staged) | triangles | texture | KFM |
|---|---|---|---|---|---|
| hz_impr_barge_canal | IMPROVEMENT_HZ_BARGE_CANAL / ART_DEF_IMPROVEMENT_HZ_BARGE_CANAL | `staging\KA\Assets\art\Terrain\Horizons\hz_impr_barge_canal\hz_impr_barge_canal.nif` + `.dds` | 1,124 (bank 872, water 40, details 212) | one 256 DXT5 | none (static) |
| hz_impr_ship_canal | IMPROVEMENT_HZ_SHIP_CANAL / ART_DEF_IMPROVEMENT_HZ_SHIP_CANAL | `staging\KA\Assets\art\Terrain\Horizons\hz_impr_ship_canal\hz_impr_ship_canal.nif` + `.dds` | 1,336 (bank 776, walls 80, water 40, details 400, lights 40) | one 256 DXT5 | none (static) |

Both: `nifkit.verify` + `texkit.verify_dds` on the source and on the staged COPY (identical bytes) - `stage` mode of the
scene scripts. Bounds x / y -104..104 (the arm ends reach 14 units into the neighbour, buried there), z -9..6.1
(barge) / -9..15.2 (ship, the light poles). Scene scripts `HZ\art3d\scenes\hz_impr_barge_canal.py`,
`hz_impr_ship_canal.py` (`quick | full | stage`), shared builder `_r12_canal_common.py`, helpers
`_r12_model_c_common.py`. Output and previews `HZ\art3d\out\r12\hz_impr_<x>_canal\` (`preview_close.png`,
`preview_chains.png`, `preview_terrains.png`, `preview_rough.png`).

## Generator change (gen_ka.py - art paths only)

- New table `CANAL_MODELS` (after `GEN`): Type suffix -> NIF path. In the canal art-define step the copied donor
  define (Village Tank, unchanged otherwise: fScale 1.0, fInterfaceScale 0.75, `<KFM/>`, bExtraAnimations 0) gets its
  `<NIF>` replaced by the table's path; the generator asserts the file exists in `staging\KA\Assets` and that the
  define keeps `<KFM/>`. Comment text in the XML says "own static canal tile model". Revert = empty the table and re-run.
- Re-run: only `Modules\Horizons\Horizons_KA_CIV4ArtDefines_Improvement.xml` changed (md5 of every other module
  file identical; the diff is the two `<NIF>` lines and the two comments). `gen_ka.py --check`: 0 faults, 0 notes.
- `python tools\validate_r12.py staging\KA`: **2 ERRORS, both R11-ART** ("art define ... is no tag-for-tag copy of
  any live improvement art define"). That is round 11's rule (painters only, every improvement art define a copy of a
  live one); it has no exemption for a pack-made model. NOT a fault of the model; the shared validator
  (`tools\validate_r11.py` part C, line ~1372) needs a round-12 exemption: a define whose NIF lies under
  `Art/Terrain/Horizons/` with the file staged in the batch's `Assets\art`, `<KFM/>` empty, otherwise identical to a
  live define. Owner: r12-tools. The KFM rule part (R10-K1): 0 errors. All other parts as before.

## How the tiles join (honest assessment) and one alternative

The exe draws the art define's NIF once at the plot centre; the tile knows nothing of its neighbours. The model is
therefore a CROSS: a square turning basin (barge 52, ship 68 units of water) with four arms (barge 24, ship 36 wide)
that reach every plot edge with the same cross-section, and whose ends dive into the ground over the 14 units past the
plot line (every height pulled toward z -9).
- **Straight chains N-S or E-W and L-turns join without a seam** (previews: three in a row both ways, an L, a
  five-tile chain with a turn): two neighbours' arms overlap past the plot line, the higher (the neighbour's
  full-height arm) hides the sunk end - pure opaque union, no blending.
- **The price:** every canal tile shows all four arms. In a straight chain each tile has two side stubs that run to
  the plot edge and stop in the terrain just beyond it; the chain reads as a canal with a basin and a short cross-cut
  at every tile ("comb" look, busier than a single channel). Side-by-side chains connect into a grid.
- **Dead ends** stop in the terrain's own shoreline about 3 units past the plot line on flat ground.
- **Coast / lower neighbour:** where the ground falls toward the neighbour (a coast plot, rough preview drop 6), the
  last 10 units of the arm stand above the falling ground as a low embankment end (visible in the low side views of
  `preview_rough.png`). The seaward end of a chain from the coast will show this. Hills (ship canal): the hill's
  relief buries the arms on its rising side; the model cannot cut terrain.
- **Alternative (better joins, needs engine / XML work):** draw the canal as a ROUTE type (ENGINE_MAP_SKYLINE E:
  route models carry `Connections` over eight directions and the exe picks and contours the right piece per tile; the
  kit can write the ~27 channel pieces). Costs: one route per plot (a canal tile could not also hold a road / rail)
  and the rules owner's decision. A cheaper half-step: three improvement art variants (straight N-S, straight E-W,
  cross) chosen by the engine when the canal is built, from the neighbours (engine change; the art define is fixed
  per improvement, so it would be three improvement Types or an engine-side art override).

## Unit re-skins (row C): NOT done - the stand-ins stay

- **Suction Dredger** keeps the Bucket Dredger's define (`Art/Units/Workboat_Modern/Workboat_Modern.nif`, its KFM,
  fScale 0.322). The donor's own texture (`Warlords\Assets\Art\Units\Workboat_Modern\Workboat_Modern.dds`, looked at)
  ALREADY has a red hull, white superstructure and a pale deck, and the hull's base slot is `TeamColor.bmp` with the
  texture as a decal - so the requested "red hull, white superstructure, grey deck" re-skin would look like the Bucket
  Dredger beside it. A re-skin cannot add the suction pipe or the hopper (texture only). Cheapest real distinction,
  for the coordinator: a slightly larger fScale (for example 0.36) - a scale value; not changed by me.
- **Mud Mill** keeps the Herring Buss define (`Art/Units/Galleon/Galleon.nif` + KFM + `Galleon_FX.nif` shader model,
  fScale 0.09). A re-skin would have to patch both the model and the shader model (round 8's WA method) and could
  only darken the hull and sails; no bucket ladder. Not credible within the hour; left to a unit-art pass.

## Variant models (pass 2, decision 21) - for r12-ka to wire (I did not edit gen_ka.py this time)

| improvement Type | NIF (art define `<NIF>`) | fScale | KFM |
|---|---|---|---|
| IMPROVEMENT_HZ_BARGE_CANAL (cross, as now) | `Art/Terrain/Horizons/hz_impr_barge_canal/hz_impr_barge_canal.nif` | 1.0 | none (`<KFM/>`) |
| IMPROVEMENT_HZ_BARGE_CANAL_NS | `Art/Terrain/Horizons/hz_impr_barge_canal/hz_impr_barge_canal_ns.nif` | 1.0 | none |
| IMPROVEMENT_HZ_BARGE_CANAL_EW | `Art/Terrain/Horizons/hz_impr_barge_canal/hz_impr_barge_canal_ew.nif` | 1.0 | none |
| IMPROVEMENT_HZ_SHIP_CANAL (cross, as now) | `Art/Terrain/Horizons/hz_impr_ship_canal/hz_impr_ship_canal.nif` | 1.0 | none |
| IMPROVEMENT_HZ_SHIP_CANAL_NS | `Art/Terrain/Horizons/hz_impr_ship_canal/hz_impr_ship_canal_ns.nif` | 1.0 | none |
| IMPROVEMENT_HZ_SHIP_CANAL_EW | `Art/Terrain/Horizons/hz_impr_ship_canal/hz_impr_ship_canal_ew.nif` | 1.0 | none |

All other art-define tags as the existing canal defines (copies of the Village Tank's: bExtraAnimations 0,
fInterfaceScale 0.75, `<KFM/>`); Button = the base canal's button. No plot-art (CIV4PlotLSystem) entry for any of the
six (KFM rule). The straight models share the canal's texture file (same folder, same `.dds`), so nothing else is
staged. All files staged and verified (source and copy, identical bytes): `staging\KA\Assets\art\Terrain\Horizons\
hz_impr_barge_canal\` (cross, _ns, _ew, .dds) and `...\hz_impr_ship_canal\` (same four).

- Straight tiles: the cross's two arms joined into one channel (no basin), same profile, textures and arm ends, so
  straight and cross tiles join without a seam (both pass through the same cross-section at the plot line). Barge
  straight 358 triangles (two bollards on the towpaths), ship straight 436 (cut-stone walls, eight quay bollards; the
  lock, kiosks and navigation lights stay on the cross only). `_NS` runs along y (north-south), `_EW` along x.
- Arm ends, all six models: the dive under the ground now starts at the plot line and is deeper and steeper (every
  height pulled toward z -20 between 90 and 98 units from the centre, was toward -9 between 90 and 104), so on flat
  ground a dead end stops right at the plot line and the end no longer reaches 14 units over a falling beach (now 8,
  and 6 units lower at the same distance). Inside the plot nothing changed (it cannot, or chains would break at the
  plot lines). Rough-ground sheet redone: `art3d\out\r12\hz_impr_<x>_canal\preview_rough.png`.
- `preview_chains.png` (both canals) now applies decision 21's swap rule (straight runs use _NS / _EW, ends, bends,
  junctions and single tiles the cross): five in a row E-W, four N-S, an L-turn, a chain of seven with one turn, a T
  junction, and the first pass's all-cross row for comparison. Straight runs show no stubs; the stubs remain at run
  ends, bends and junctions (by the rule). Faint colour steps of the towpath / quay at some plot lines (the straight
  tile's banks take the colour of the cross's far arm) - visible only enlarged.
- Swap rule caveat for KP: a "water" neighbour counts as canal, so a straight run that meets the coast at its last
  tile turns that tile straight too and its arm dives under the beach at the plot line - good; a run ending on land
  keeps a cross at its end (stubs there).

## Suction Dredger scale (decision 21) - for r12-ka

`ART_DEF_UNIT_HZ_SUCTION_DREDGER`: fScale **0.36** instead of the copied 0.322 (the Bucket Dredger's), so the two
Workboat_Modern hulls side by side differ by size (about 12 percent longer). fInterfaceScale unchanged (0.9).
NIF / KFM unchanged (no re-skins - decision 21). Mud Mill unchanged.

## What the bench must picture (with engine rc1, KA staged)

1. Barge Canal: one tile alone on grassland at the default zoom and close; three in a row E-W and N-S; an L-turn; a
   chain of five from a COAST plot inland (the seaward arm end over the falling beach); a tile next to a river.
   Judge: reads as a canal; joins seamless; how busy the side stubs are; the seaward end.
2. Ship Canal: the same, plus one tile on a HILL (the cut / burial) and one beside a city; the navigation lights at
   night lighting / fog of war.
3. Both: a unit (boat) standing on the tile (the water at z 2.5 vs the unit's draft); the upgrade Barge -> Ship on a
   worked tile swaps the model; `resmgr.log` names neither nif as missing; no crash on load (KFM rule: art define
   `<KFM/>`, no plot-art entry).
