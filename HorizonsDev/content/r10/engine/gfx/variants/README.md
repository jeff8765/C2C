# RC3 load fault - plot-art variants (r10-eng-probe, 2026-11-17)

The game exits silently while the exe READS the generated `CIV4PlotLSystem.xml` (ENGINE_RC3_RUN.md, decision 32).
The failing file (`engine\rc3run\CIV4PlotLSystem.staged.xml`, sha1 2e1955817abd...) is exactly my generator's
`out_v2` (same sha1; `make_variants.py` re-generates it from the generator's defaults and checks it).

## Offline diff (`lsys_diff.py`; live = the original file, probe = the file that loaded and drew in the real game)

| measure | live | probe (loaded) | E3 v1 (never run) | failing |
|---|---|---|---|---|
| longest attribute value (the generic PLOT_ROOT production's Improvement list) | 371 chars / 16 items | 430 / 18 | 918 / 35 | **1,627 / 59** |
| PLOT_ROOT productions | 10 | 12 | 31 | **75** |
| LProductions / LNodes | 64 / 19 | 66 / 21 | 85 / 40 | 129 / 84 |
| production names used more than once | 3 (live: `WaterWorkedProd` x5, `LandImprovementProd` x2 ...) | 3 | 3 | 13 |
| RegionTest 0NW nodes | 3 | 5 | 24 | 68 |
| longest node / production name | 26 / 39 | 26 / 39 | 41 / 39 | 41 / 39 |
| longest NIF path / scalar | 87 / 91 | same | same | same |
| NIF paths with a space | 3 | 3 | 5 | 11 |
| distinct NIF paths the live file does not name | - | 1 | 9 | 40 (31 not in the probe / E3 files either, 23 of them `Art/Terrain/Horizons/...`; 59 references) |
| max ArtRefs per node, To per production, Scale / Rotate / Era / empty elements, non-ASCII | same in all four files (446, 20, ..., 0, 0) |

What stands out: (1) the generic production's Improvement attribute is 4.4 times the longest value in the live file
and 3.8 times the probe's - every other value stays at the live maximum (91), so a fixed text buffer in the exe's
attribute reader (1,024 would be typical) is the first suspect; (2) the number of productions from one node
(PLOT_ROOT: 75, live 10) - a fixed child table would be the second. Duplicate production names and `RegionTest 0NW`
are both in the live file already (and `WaterWorkedProd` shows several same-named productions of one Type), so they
are unlikely; new art paths cannot be ruled out offline (the exe might resolve paths while reading). Name lengths
(41) and spaces in paths are unlikely too (the live file has paths with spaces; 41 is short). Nothing else differs.

## The variants (each a complete file: swap it in over the staged `Assets\XML\Buildings\CIV4PlotLSystem.xml`)

| variant | what differs from the failing file | sha1 | PLOT_ROOT prods | generic list |
|---|---|---|---|---|
| `V1_generic_live` | ONLY the generic production's Improvement attribute = the live text (no exclusions added); 2 lines differ | e05b30ce222f | 75 | 371 chars |
| `V2_band_one_prod` | ONLY: each band Type gets ONE production with three `To` nodes instead of three productions | 666411da5bf3 | 55 | 1,627 chars |
| `V3_both` | V1 and V2 together | cfd085872ac6 | 55 | 371 chars |
| `V4_both_live_art` | V3, and every NIF path the live file does not name replaced by `Art/Structures/Improvements/WindMill/WindMill.nif` (59 refs), the 10 KFM lines the live file does not name dropped | 0d4f0fbaca33 | 55 | 371 chars |

## What the outcomes mean (run V1 first; stop as soon as the cause is named)

| V1 | V2 | V3 | V4 | cause | fix |
|---|---|---|---|---|---|
| loads | exits | (loads) | - | the long attribute (text buffer or item count) | generator default: no exclusions in the generic production (`--generic-budget=0`); V1 is the fixed file |
| exits | loads | (loads) | - | the number of productions from PLOT_ROOT | one production per band Type (`--band-prods=one`); V2 is the fixed file |
| exits | exits | loads | - | both limits | both options; V3 is the fixed file |
| exits | exits | exits | loads | a model path (a file the exe cannot find or read while loading) | find the path(s): `nifcheck.py` on the 59; stand-ins only from loose / packed live files |
| exits | exits | exits | exits | something common to all new nodes (count of nodes or of named productions, 0NW count) | next round: a bisection of the new productions (first / second half), from `make_variants.py` |

Shortest order: V1; if it loads, V2 (confirms the attribute alone, so the band can keep three productions); if V1
exits, V3, then V4 only if V3 exits.

## Note on the fix "no exclusions" (V1 / V3)

Without the `!IMPROVEMENT_X` list a proxy that draws a complementary Type also expands the generic `Node_12x12`
grid, as the live file already does for the Wind Turbine, Sea Mill, watchtowers and every other non-listed Type
today (only the windmill / watermill were listed, and they are still taken out of the two centre productions). Its
leaves are keyed to bonuses, farms, towns: a complementary Type without a bonus is not expected to place anything
there, so the drawing should not change - to be looked at in the E3 pictures. Cost: one more grid expansion per proxy
build.

## Files

`lsys_diff.py` (the offline comparison, read only), `make_variants.py` (writes `_base\` = the failing file re-made,
and V1-V4 with `make_layer_lsystem.py` options `--generic-budget=` and `--band-prods=`; `--report=` keeps each
report in its folder). The generator's defaults are unchanged until the bench names the cause.
