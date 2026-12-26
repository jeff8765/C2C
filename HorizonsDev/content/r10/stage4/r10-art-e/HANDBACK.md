# r10-art-e - model group E (survey, digs and works): hand-back

STATUS 2026-11-16 23:45: ALL 8 MODELS BUILT AND VERIFIED (`_r10e_pack.py verify` = ALL 8 OK). Nothing staged,
nothing installed, no game / bench / generator run. Not yet seen in a real game picture.

## 1. What I made

| id | Type | name (folder = file stem) | home | triangles | texture | bounds x / y / z (world units, model centre = 0) |
|---|---|---|---|---|---|---|
| E1 | ARCHEOLOGICAL_SITE (live, art only) | hz_impr_archaeological_site | CN | 344 | 256 DXT5 | -18..18 / -18..18 / -20..10.2 |
| E2 | FOSSIL_DIG_SITE (live, art only) | hz_impr_fossil_dig_site | CN | 360 | 256 DXT5 | -18..18.5 / -18..18 / -20..16.9 |
| E3 | HZ_WAYSIDE_SHRINE | hz_impr_wayside_shrine | CN | 243 | 256 DXT5 | -13..13 / -13..13 / -20..22 |
| E4 | HZ_WAYSIDE_INN | hz_impr_wayside_inn | NW | 356 | 256 DXT5 | -17.2..16 / -16..16 / -20..22 |
| E5 | HZ_PUMPJACK | hz_impr_pumpjack | CE | 428 | 256 DXT5 | -15.2..15 / -15..15 / -20..22 |
| E6 | HZ_SEISMIC_SURVEY | hz_impr_seismic_survey | CE | 562 | 256 DXT5 | -17..17 / -17..17 / -20..13.2 |
| E7 | HZ_CARBON_CAPTURE | hz_impr_carbon_capture | CE | 456 | 256 DXT5 | -19..19 / -19..19 / -20..18 |
| E8 | HZ_AIRBORNE_WIND | hz_impr_airborne_wind | NW | 628 | 256 DXT5 | -14..22.3 / -14..44.9 / -20..146.9 |

(x / y bounds include the soft ground sheet, a square of 26-38 whose alpha is an irregular blob; the solid parts are
the plan's footprints: E1/E2 30 x 26, E3 18 x 18, E4 28 x 24, E5 26 x 12, E6 30 x 16, E7 34 x 12, E8 station 22 x 22.)
Each model: static NIF 20.0.0.4, one 256 x 256 DXT5 texture with mips (87,536 bytes), parts `solid` (opaque) + `decal`
(blend, the ground sheet at z 2.5); E8 also `wing` (opaque) and `tether` (blend, two-sided). Built in world units,
fScale / LSystem Scale 1, origin = the model's own centre at ground level, front toward the camera (-y).

Files:
- scenes: `HZ\art3d\scenes\hz_impr_<key>.py` (8; docstrings say round 10 / plan id), shared helpers
  `HZ\art3d\scenes\_r10e_common.py` (imports round 8's `_r8_gfx_improvements_common.py` read-only; adds homes, the
  ground sheet with baked sun shadow, the painted dig pit, bars / boxes / cylinders, the camera-facing ribbon, the
  review sheet), verify / copy `HZ\art3d\scenes\_r10e_pack.py`.
- results: `HZ\art3d\out\r10\hz_impr_<key>\` - `<name>.nif`, `<name>.dds` (+ `.png` master), the kit's
  `report.txt`, `_preview.png`, `_alone.png`, `_preview_terrains.png` (grassland, plains, desert, tundra), a button
  render `_button.dds` (stand-in only; the painted buttons are another job), `review.png` (close-up; game zoom x2 at
  its home beside the live Mine.nif | Town.nif | farm; oblique on the mine plot; rough ground drop 0 and 6); E8 also
  `wide.png` (the kite and tether at game zoom). Overview of all eight: `HZ\art3d\out\r10\hz_impr_group_e_sheet.png`.
- live stand-ins for the reviews (read-only copies): `HZ\art3d\out\r10\_live\` (mine, town, farm).
- my working files: `R10\stage4\r10-art-e\` (`probe_live.py`, `montage.py`, this file).

## 2. How to regenerate and check

From `HZ\art3d`: `python scenes\hz_impr_<key>.py full` (model + texture + every kit check + previews + review;
`quick` = files + review only), then `python scenes\_r10e_pack.py verify`.
Result 2026-11-16 23:40: `nifkit.write` reported for each "byte-identical, N blocks equal field by field" (written
file re-read, re-serialised, compared), `texkit.verify_dds` "decodes, full mip chain, PSNR 40-44 dB", and
`_r10e_pack.py verify` (nifkit.verify: counts, index ranges, degenerate triangles, unit normals, bounds, textures
beside the nif; verify_dds on each texture the nif names) printed **ALL 8 OK**.

Staging (for whoever stages; I did not write into `HZ\staging`):
`python scenes\_r10e_pack.py copy <HZ>\staging` copies per model only the `.nif` and its one `.dds` into
`staging\<B>\Assets\art\Terrain\Horizons\hz_impr_<key>\` (B = GX for E1/E2, GS for E8, GL for E3-E7), compares the
bytes and re-verifies the COPY; must end `ALL 8 OK`. Re-verify again after any later copy (a truncated nif crashes the
game silently). Note: GX has no `Assets\art` folder today and its art for the digs goes only through the plot-art
table (below), so the GX copy is needed only for the files to be installed at that path.

## 3. What the plot-art generator needs: rows for `R10\engine\gfx\layer_models.tsv` (ready lines, tab-separated)

```
ARCHEOLOGICAL_SITE	-	Art/Terrain/Horizons/hz_impr_archaeological_site/hz_impr_archaeological_site.nif	-	1	0,4	-	-	r10-art-e E1
FOSSIL_DIG_SITE	-	Art/Terrain/Horizons/hz_impr_fossil_dig_site/hz_impr_fossil_dig_site.nif	-	1	0,4	-	-	r10-art-e E2
HZ_WAYSIDE_SHRINE	-	Art/Terrain/Horizons/hz_impr_wayside_shrine/hz_impr_wayside_shrine.nif	-	1	0,4	-	-	r10-art-e E3
HZ_WAYSIDE_INN	-	Art/Terrain/Horizons/hz_impr_wayside_inn/hz_impr_wayside_inn.nif	-	1	-4,4	-	-	r10-art-e E4
HZ_PUMPJACK	-	Art/Terrain/Horizons/hz_impr_pumpjack/hz_impr_pumpjack.nif	-	1	5,0	-	-	r10-art-e E5
HZ_SEISMIC_SURVEY	-	Art/Terrain/Horizons/hz_impr_seismic_survey/hz_impr_seismic_survey.nif	-	1	5,0	-	-	r10-art-e E6
HZ_CARBON_CAPTURE	-	Art/Terrain/Horizons/hz_impr_carbon_capture/hz_impr_carbon_capture.nif	-	1	4.8,0	-	-	r10-art-e E7
HZ_AIRBORNE_WIND	-	Art/Terrain/Horizons/hz_impr_airborne_wind/hz_impr_airborne_wind.nif	-	1	-4,4	-	-	r10-art-e E8
```

Why each value: scale 1 (built in world units - the home default scales, CN 0.5 / NW 0.7, and the OVERRIDE lines of
the stand-ins, must NOT apply); translate = the home itself (models are centred on their own origin), written out
explicitly because the dig sites carry an OVERRIDE translate (0,3.8) for their stand-in and I do not know whether a
row's "-" falls back to the home or to that OVERRIDE - if "-" means the home, the CN/NW/CE rows can say "-". E7 is
34 wide (plan): at CE 5,0 (x 75) it would reach x 92, past the plot edge, so 4.8 (x 72: 55..89; the live mine's
heaps end at 55). Rotation none (the camera faces north and every model faces it as authored), one era variant each
(no era list). The pumpjack's stand-in OVERRIDE (0.7 + 2.1,-3.0) and the Pumpjack's stand-in KFM must be dropped for
it - the new model is static, kfm "-".

Art defines (so that the option-off case - the Types drawn as primaries - and anything else reading the art define
shows the new model): the writers own them -
- GL (`r10-wr-lwo`, its `ART` table, section 3.4 of its hand-back): Shrine, Inn, Pumpjack (KFM empty), Seismic,
  Carbon Capture -> `Art/Terrain/Horizons/hz_impr_<key>/hz_impr_<key>.nif`, fScale 1.0.
- GS (`r10-wr-xs`, `gen_gs.py` `MODEL`): Airborne Wind -> `Art/Terrain/Horizons/hz_impr_airborne_wind/
  hz_impr_airborne_wind.nif`, fScale 1.0, NO kfm (the stand-in uses the turbine's .kfm). The name is exactly the one
  its hand-back 2.3 expects.
- Dig sites: their live art defines (ForestPreserve.nif) stay; only the layer table changes their drawing. If the
  coordinator wants the new digs as primaries too (option off), GX would need a merge entry for the two art defines -
  not asked, not done.

## 4. Where I left the plan, and why

- **Ground-level parts sit at least 2.5-3 above the origin, not "at most 2"**: the kit's ground sheet (contact shadow,
  trodden earth) must float at z 2.5 (README: flat plots vary +-2), and a blended sheet is drawn over any opaque part
  below it. So the shrine's offering step tops out at 3.0, the vibroseis baseplate at 3.4, the dig sites' jackets and
  heaps rise to 4-6. The digs' pits are PAINTED on that sheet (nothing can be cut below the game's terrain): two
  steps, risers lit / shaded by the game's sun direction, a string grid (E1) or a skeleton (E2).
- **Shrine** a little larger than the plan's 18 x 18 x 22 cella proportions: the cella is 8.4 x 7.4, ridge 15 (marker
  post 22) - at 7 x 6 it was a speck at game zoom; the footprint stays inside 18 x 18.
- **Pumpjack** reaches z 22 (plan 20): the horsehead's arc above the raised beam end.
- **Airborne Wind**: wing span 30 at z 140 as the plan says; at the game camera (pitch about 50) a thing 140 up draws
  about 120 units further north, so the kite shows over the SOUTH HALF OF THE NEXT PLOT NORTH, joined to its station
  by the tether (see `wide.png`). If the pictures find that confusing, lower WING z in the scene (one number).
- **Solids run down to z = -20** (round 8's flat-plot rule, not the -34 of hill wonders): at a home 60-75 units from
  the plot centre a 30-unit model sees only a few units of relief; on low ground the walls / legs simply continue
  (see the drop-6 tiles of each `review.png`: walls and legs, no plates).
- No era variants (an Inn and a Shrine look the same in the Space Age); none was asked for.

## 5. What a game picture must settle (preview cannot)

1. **Size at the default zoom**: these are 18-34 unit objects beside a 120-unit mine; in the previews they read
   (inn, pumpjack, carbon wall, seismic truck clearly; shrine, digs smaller). If they are specks, the cheap lever is
   the layer row's scale (1.2-1.4) - the homes have room up to about 40 wide.
2. **Height of the model at its home**: whether the LSystem drops the model onto the terrain height at its own
   translated position or at the plot centre (UNVERIFIED). On a hill plot with the latter, a CE/NW model may float or
   sink by up to ~15 units.
3. **The ground sheet at z 2.5**: does it show as soft trodden earth / shadow, or float visibly; is the painted dig
   pit read as a pit.
4. **E8**: is the 1.6-wide tether visible (or invisible) at the default zoom, does the kite over the northern
   neighbour read as this tile's, and how the blended tether sorts against units and the neighbour's art.
5. **Overlaps the plan accepts**: Apiary + Pumpjack / Seismic (both CE), Watermill + Shrine / dig (CN), watchtower or
   Broadcast Mast + Inn / Airborne Wind (NW) will intersect.
6. Town tiles: the town's LSystem houses fill the grid; CN / NW models will stand among them.

## 6. What I could not do

- No real game picture (not allowed to start the game / bench); appearance in the game is unproven.
- Mine.nif's wooden part has no extracted texture, so the reviews show the mine without its timber; the farm
  stand-in lacks two shadow textures (`farm_light.dds`, `farm_shadow.dds`) and is drawn without them.
- Buttons: the kit's `_button.dds` renders exist but are only stand-ins; the painted improvement buttons
  (`hz_impr_<key>`, art_GL.tsv) are another job.
