# Round 9 "Firmament" - the 14 open-space resource models of batch BR

Made 2026-11-16 with the pack's kit `HZ\art3d` (nothing downloaded, nothing hand-drawn). Nothing under `<mod>\Assets`
was touched, the game and the bench were not run, `HZ\tools` and `HZ\staging\BR` were not written.

## Where the files are

| what | path |
|---|---|
| scene scripts (one per model) | `HZ\art3d\scenes\hz_bn_<key>.py` |
| shared helpers (camera-facing ribbons, glow textures, bodies, starfield ground for reviews) | `HZ\art3d\scenes\_r9_space_common.py` |
| review sheets script | `HZ\art3d\scenes\_r9_sheet.py` (`one <key>` / `all`) |
| verify + copy-for-packing script | `HZ\art3d\scenes\_r9_pack.py` (`verify` / `copy <dest>`) |
| live improvement / Oort models used for scale (read-only copies) | `HZ\art3d\out\hz_r9_live\` (written by `scenes\_r9_live_extract.py`) |
| built models | `HZ\art3d\out\hz_bn_<key>\hz_bn_<key>.nif` + `hz_bn_<key>.dds` and/or `hz_bn_<key>_fx.dds` (+ png masters, kit previews, `report.txt`, `notes.txt`, per-model review `hz_bn_<key>_r9review.png`) |
| preview sheets | `HZ\art3d\out\hz_r9_sheet_1.png` (models 1-7), `hz_r9_sheet_2.png` (8-14): per model close alone / with its live improvement at BR's fScale / on a plot with the live ASTEROIDS feature + improvement / with the OORT_CLOUD piece / game zoom (plot ~120 px) with a second copy + improvement on the NE plot; `HZ\art3d\out\hz_r9_lineup.png`: all 14 side by side at game zoom with the live asteroids, Oort piece, small moon, sednoid and round 6's Halley and Arrokoth |

The review sheets draw open space as a sparse starfield (the game's look in `bench\out\r6pic_nw4\shots\nw_halley_z08.png`);
the kit's own previews (`*_preview.png`, `*_alone.png`) draw it plain black.

## Verification

`python scenes\_r9_pack.py verify` (from `HZ\art3d`): for every model `nifkit.verify` (re-read from disk, counts, index
ranges, no degenerate triangles, unit normals, bounds, textures present beside the nif) and `texkit.verify_dds` on
every texture the nif names (decode, full mip chain). Result 2026-11-16: **ALL 14 OK**. Every `nifkit.write` also
proved the written file re-serialises byte-identically and equals the intended blocks field by field. The copy path
was tested into a scratch folder: copy verified again and byte-compared, ALL 14 OK.

## Conventions used (all models)

* NIF 20.0.0.4 static, `fScale 1.0` (BR's art defines already say so and already point at
  `Art/Terrain/Horizons/hz_bn_<key>/hz_bn_<key>.nif`), one or two parts, one or two textures (32-256 px, DXT1 for opaque,
  DXT5 for glow), 182-2,676 triangles.
* No ground, no plate, nothing plot-sized and flat. Bodies centred z 45-47 (like the live asteroids z 31-70, Halley,
  Arrokoth). Only flat parts: faint round glow discs (alpha <= 0.3, soft edge) at z 2.5 under bodies, as Halley's,
  which read in the real game.
* Lines and glows are blended (`'blend'`, no depth write, double-sided) and self-lit (emissive 0.95, ambient /
  diffuse 0.12): their colour is the texture's whatever the sun. Each line is ONE ribbon turned towards the game
  camera (pitch 50, looking north) with a soft gaussian profile and ends fading to 0 - the earlier rounds' lessons:
  crossed cards show edges as hard lines, constant-width hard-edged ribbons read as pipes, alpha means below ~0.1
  vanish. Opaque bodies carry a small emissive lift (0.06-0.12; craft 0.12-0.45) so their night side reads on black.
* "Donor replaced": BR's art defines point at these paths already; until the files are installed the defines name
  missing files (harmless in the game: a missing model is logged, not fatal). The stand-in `notes_BR.md` names for
  the case "models not made" is `Art/Terrain/Resources/Tin/copper.nif` (what Metallic Asteroid uses) - not needed now.

## The models

Sizes in world units (plot = 180); "size" is the visible thing, bounds include glow discs / haze cards.

| # | key (`hz_bn_<key>`) | tris | size / height | what it shows | textures |
|---|---|---|---|---|---|
| 1 | geostationary_arc | 428 | arc 152 long, bowing z 34->52; 4 satellites 18 each; blue glow disc r 55 at z 2.5 | a stretch of the GEO belt: gold-foil satellites with blue wings along one self-lit white-cyan arc; Earth glow below | 128 DXT1 + 256 DXT5 |
| 2 | lagrange_point | 582 | loops 110 x 60 and 60 x 34 at z 40; beacon 12; 12 grains | an empty point marked: green halo-orbit loops round a pale marker sphere, reddish dust grains (Kordylewski) | 64 DXT1 + 256 DXT5 |
| 3 | minimoon | 1,164 | rock 54 x 42 x 36 at z 45; dashed loop 124 x 74 | a captured grey-brown rock with metal flecks inside a dashed white closed loop | 256 DXT1 + 128 DXT5 |
| 4 | graveyard_orbit | 342 | five craft 14-30 each over ~115, z 27-68 | dead satellites tumbling: drum with a snapped wing, bus, spent stage, Vanguard-like sphere with whips, box with dish; dull, not self-lit | 128 DXT1 |
| 5 | low_energy_corridor | 208 | three tubes ~165 long, 9-15 wide, z 25-60, crossing at z 42 | soft cyan tubes of light crossing at a bright star node; a small orange cargo pod on one | 32 DXT1 + 256 DXT5 |
| 6 | extinct_comet | 1,122 | nucleus 70 x 34 x 28 at z 45; dust wisp 60 long WNW | a dark brown-black elongated dead nucleus with two pale scars, very faint dust trail | 256 DXT1 + 128 DXT5 |
| 7 | carbonaceous_asteroid | 2,676 | spinning top 62 wide, 48 high at z 45 | very dark (lightened a touch 2026-11-16, emissive 0.15) diamond-profile rubble pile (spin axis tilted 46 deg so the profile shows) strewn with ~34 paler boulders | 256 DXT1 + 64 DXT5 |
| 8 | earth_trojan | 1,058 | rock 50 x 44 x 40 at z 45; dashed arc to a blue point 80 west | pale grey stony rock with a blue-white night-side tint; an open dashed arc to a small blue point (the Earth on the same orbit) | 256 DXT1 + 128 DXT5 |
| 9 | trojan_swarm | 2,056 | eleven rocks 10-34 over ~115, z 24-70 | a loose knot of rounded red-brown rocks, one clearly largest | 256 DXT1 |
| 10 | centaur_planetoid | 986 | body 64 centred at (-30, 38, 60), north-west of the condenser tower; haze card 110 | a tholin-red icy body with white frost patches in a faint bluish haze | 256 DXT1 + 128 DXT5 |
| 11 | jupiter_family_comet | 1,550 | two lobes + neck, 66 long, centred at (-22, 36, 58), north-west of the condenser tower; jets 22-30; tail 48 WNW | 67P-like two-lobed grey nucleus, three thin bright jets on the sunward side, short soft tail | 256 DXT1 + 128 DXT5 |
| 12 | scattered_disc_object | 752 | sphere 60 centred at (-30, 38, 60), north-west of the condenser tower | pale grey-white icy dwarf planet with frost patches and one darker tilted band | 256 DXT1 + 64 DXT5 |
| 13 | gravitational_focus | 182 | ring 60 at z 45 (shows as a 0.6 ellipse); line 150 | a warm-white Einstein ring perpendicular to a faint straight focal line through its centre; a translucent dark disc inside (invisible on black, dims the stars) | 256 DXT5 |
| 14 | heliopause | 210 | sheet 160 wide, 64 high, z 12-69, bowed, leaning back 28 deg | a translucent curved sheet blue (west) to violet (east), alpha <= 0.22 inside, bright soft top edge; a tiny Voyager-like probe on the edge | 32 DXT1 + 256 DXT5 |

Distinctness (see `hz_r9_lineup.png`): the bodies differ by colour and shape - dark brown elongated (6), black diamond
(7), pale grey round with blue point (8), red swarm (9), red with white frost and haze (10), grey two-lobed with jets
(11), white sphere (12), grey-brown with dashed loop (3); none is grey-on-grey like the live asteroids, none flat like
the sednoid. The places are lines in four colours: white-cyan arc with craft (1), green loops (2), cyan crossing (5),
gold ring and line (13), blue-violet sheet (14); the graveyard (4) is the only cluster of craft.

## Seen in the real game (bench run r9_pictures2, 2026-11-16) and the tweak that followed

`HZench\out9_pictures2\shots\model_*.png`, `...\sheets\models_*.png`: all 14 draw, readable on black at the
default zoom and close; the heliopause sheet does not hide a unit; the gravitational focus reads as a thin ring; the
carbonaceous asteroid is dark but legible. Fault: on the three plots whose improvement is the condenser tower
(Volatile Extraction Rig, Ice Dwarf Station) the body sat on the tower and covered its top. Tweak 2026-11-16:
**centaur_planetoid, scattered_disc_object** moved to (-30, 38, 60) and **jupiter_family_comet** to (-22, 36, 58) -
north-west of the tower (tower about r 12 at the centre, top z 49 at fScale 0.15, z 65 at 0.2) and up, so the game
camera (from the south) sees the tower's top in front of and below the body; their glow discs and haze moved with
them, the comet's tail shortened to 48 so it stays inside the plot (all bounds within +-85). The scattered-disc
object may still just touch the upper edge of the larger (fScale 0.2) tower in the previews; the top stays visible.
Also **carbonaceous_asteroid** lightened a touch (albedo stops about +9 per channel, emissive 0.12 -> 0.15). Rebuilt,
`_r9_pack.py verify` ALL 14 OK, copied with `_r9_pack.py copy HZ\staging\BR\Assetsrt\Terrain\Horizons` (copy
re-verified, byte-compared: ALL 14 OK). Not yet re-pictured in the game.

## Must be judged in real game pictures (the list written before the first game run) (for the bench; not seen yet - no game frame of ANY space resource exists)

Cameras: the default zoom (the previewer assumes a plot about 120 px wide at pitch 50 - itself unverified), one step
closer (like the r6 `_z08` frames) and one step farther (`_z18`). For each of the 14:

* **P1 alone** on a featureless plot of its terrain (ORBIT for 1; CISLUNAR for 2-4; INNER for 6-8; OUTER for 5, 9-11;
  TRANSNEPTUNIAN for 12-14), no unit: does it read on the starfield; is it too big / small next to the plot grid.
* **P2 with its improvement** (Geostationary Platform, Lagrange Depot, Capture Rig, Salvage Tender, Corridor Beacon,
  Asteroid Processing Rig, Volatile Extraction Rig, Trojan Mining Station, Ice Dwarf Station, Focal Station,
  Heliopause Station): the previews put bodies right on top of the core mines and INSIDE the top of the condenser
  (Centaur, Jupiter-Family Comet, Scattered-Disc Object: condenser reaches z 49-65) - acceptable or not? The Starbase
  of 1, 2, 4 is a unit model mostly below the plot origin (z -96..17 at fScale 0.3); how much of it the game shows on
  space ground is unknown.
* **P3 with a unit** standing on the plot (e.g. a Solarsail worker and a warship): is the unit hidden by a body at
  z 45 or by the heliopause sheet / corridor tubes.
* **P4 on a plot with the ASTEROIDS feature** (inner / outer / TNO; z 31-70, full plot) and **P5 with the OORT_CLOUD
  feature** (TNO, half-tiling pieces): do our bodies get lost among the grey rocks (the swarm and the dark
  carbonaceous / extinct comet are the risks).
* **P6 two or three copies side by side** for the place resources that can neighbour each other (Geostationary Arc
  on the ORBIT ring, Heliopause): do neighbouring arcs / sheets form a pleasing chain or a cluttered curtain.

What only the game can tell, in order of doubt:
1. **Self-lit blended lines** (1, 2, 3 dashes, 5, 8 dashes, 13, 14): Halley's emissive jets and coma read in the r6
   frames, so the technique works; whether lines 3-6 units wide read at the default zoom or break into dots, and
   whether they show their flat side from the game's real camera pitch (the ribbons face a pitch-50 camera).
2. **Dark bodies** (6 extinct comet, 7 carbonaceous asteroid, 11 comet): visible on black? (Halley's similar
   nucleus was.)
3. **The translucent dark disc of 13**: on black it is invisible; does it dim the starfield or look like a smudge?
4. **Heliopause sheet** sorting against units, the lighthouse and neighbours' blended features (no depth write).
5. **Small craft** (1, 4): satellites 18 units and derelicts 14-30 - big enough at the default zoom?
6. Glow discs at z 2.5 on space ground (README: flat plots rise up to 2 units) - shown in full?

## Least sure

* **gravitational_focus** - a place drawn as ring + line; the dark disc does nothing on black; the ring may look like
  a bare wire hoop at game zoom.
* **heliopause** - a 160-unit translucent sheet over the plot; risk of hiding units or looking like a grey veil.
* **carbonaceous_asteroid** - very dark and the smallest-looking body at game zoom.
* **graveyard_orbit** - small dull craft may read as specks.

## For the tools agent (`r9-tools-int`): packing

1. From `HZ\art3d`: `python scenes\_r9_pack.py verify` -> must end `ALL 14 OK`.
2. `python scenes\_r9_pack.py copy <BR staging>\Assets\art\Terrain\Horizons` (e.g.
   `HZ\staging\BR\Assets\art\Terrain\Horizons`) - copies per model only the `.nif` and the `.dds` files it names
   (1-2 per model, 25 textures in all) into `hz_bn_<key>\`, byte-compares and re-verifies the COPY; must end
   `ALL 14 OK`. No png, no `_button.dds` (the resource buttons are the painted icons
   `Art/Interface/Buttons/Horizons/hz_bonus_<key>.dds`), no report.
3. Nothing else changes: BR's `Horizons_BR_CIV4ArtDefines_Bonus.xml` already names exactly these paths with fScale
   1.0 and empty KFM (static models), so the validator's "file missing" warnings for the 14 NIFs should clear.
4. Re-verify after any later copy into `final\Assets\art` (a truncated nif crashes the game silently).
