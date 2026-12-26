# Round 16 "Sunward" - the picture probe (r16-look, 2026-12-07)

Brief: `R16\LOOK_BRIEF_R16.md`. Folders: `R16\look\` (models, scripts, pictures), probe batch `staging\QL`.
Probe batch code: **QL** ("quick look") - listed free in `content\r13\research\_work_census\out\codes.txt`, absent from
BATCHES_R11..R15 and pack_batches_r14, no `staging\QL` before.

## Log

- START 2026-12-07: no Civ4BeyondSword.exe; `test_stage.py status` = no test install in place; `integrate.py check
  --dll rebuilt18` exit 0; dllswap in use rebuilt18 (436ee9b6258d); C: 143 GB free.
- Probe models built (`R16\look\make_probe.py` -> `look\out\hz_ql`, staged `staging\QL\Assets\art\Terrain\Horizons\hz_ql`,
  23 files, every nif re-read by `nifkit.verify`): 7 pieces x 3 kinds (variety 0 = blend, 1 = cutout_nb, 2 = opaque) -
  glint (10 films, 20 tris), arc (28 films, 56), band (5 rows, 110), veil (dark hex lattice sheet over one plot at z 4,
  72), tall (mast z 0-170 + 12 stacked films, 32), ring (ONE piece: 120 films on a circle of radius 4.2 plots, 240),
  shell (ONE piece: lattice disc of radius 3.9 plots at z 6, 576). Films: dark-blue face, gold rim, emissive 0.45,
  double-sided. XML: `look\gen_xml.py` -> 7 features `FEATURE_HZ_QL_*` (iAppearance -1) + art defines (XSD valid).
- 21:48 fingerprint `fp16.py start` = after_p152 (0/0/0 of 10,282). `test_stage.py install QL` exit 0
  (26 files: 3 XML + 23 art); the 23 art files in Assets = staged, sha1 each.
- RUN r16look_a STARTED 21:49 (golook.ps1, NEW Duel C2C_Sol, 1600 x 900, player 0 human, QL stage on, rebuilt18; foreground session)
  Front: Chrome before, game in front True (bench front mode). Interactive driver ``look\bench\r16_look.py`` (copy of
  r15_pics.py), commands ``look\bench\c01..c08*.py`` sent with ``look\bench\send.py``; 77 accepted pictures (+2 BAD =
  same as previous), every one used below was looked at. The settler-sleep call of onStart failed (``CyUnit`` has no
  ``setActivityType``; ``getGroup().setActivityType`` works), so the first L0 frames show the settler's yield coins.
- RUN r16look_a ended 22:16 (then_finish, DONE after 1695 s; settings restored; 10 autosaves rotated away by the new
  game were restored from the bench's backup, Saves = 351 files as before, only WBQuickSave rewritten).
- RESTORED 22:19: no Civ4BeyondSword.exe; ``test_stage.py remove`` exit 0 (26 files + 1 empty art folder);
  ``status`` = no test install in place; ``integrate.py check --dll rebuilt18`` exit 0; dllswap in use rebuilt18
  (436ee9b6258d); ``fp16.py after_a`` vs after_p152: 0 changed / 0 added / 0 removed of 10,282, 0 .pyc; PythonErr.log
  0 bytes; HorizonsDev Hidden; ``Assets\art\Terrain\Horizons\hz_ql`` gone.

## L0 - baseline (Duel C2C_Sol 88 x 88 = the smallest size that keeps the Sun at full radius, map script comment line 84)

- The Sun = 45 plots of ``TERRAIN_SUN`` (x 4-10, y 27-33, centre exactly (7,30)), PLOT_LAND (plot type 2). It is a
  TERRAIN TEXTURE, not a feature or model: ``ART_DEF_TERRAIN_SUN`` = ``g_type.dds``, LayerOrder 141 (above every
  normal terrain; P2K_CIV4ArtDefines_Terrain.xml 513). Its edge is the usual soft terrain blend into the black ring.
  Ring = 32 plots of ``TERRAIN_INNER_SOLAR_SYSTEM`` (SpaceBlend + StarField = black with stars). Mercury = 9 plots
  (5-7, 48-50), very bright (``mercuryblend.dds``); asteroid rocks = 6 ``TERRAIN_ASTEROID_SURFACE`` plots, nearest (6,19).
- Zoom: the camera takes at most 1.0 (asked 1.3 / 2.0, got 1.0). Plot width on screen at 1600 x 900: zoom 0.12 ~ 500
  px, 0.3 ~ 230 px (the Sun fills the screen), **0.6 ~ 64 px (the whole Sun + ring = 9 x 9 plots, ~580 px, sits in the
  middle of the screen: the best "whole Sun" view)**, 1.0 ~ 24 px (Sun ~170 px; about 66 x 37 plots on screen).
  From zoom ~0.8 the game switches to its FAR renderer (the planet-wide cloud layer drawn over space, low-detail
  terrain); globe view (``CyEngine().toggleGlobeview()``) looks the same. Pictures: ``L0_sun_close``,
  ``L0_sun_wide``, ``L0_sun_z06``, ``L0_sun_z10``, ``L0_zoom_08``, ``L0_globe``, ``L0_mercury``, ``L0_rock``.
- L1c existing art: ``ART_DEF_IMPROVEMENT_DYSON_SPHERE`` = ``Arcology_Destroyed.nif`` (a ruined building, reused by 4
  other P2K improvements) - useless for a swarm. Live space improvements reuse land models too (Starbase, soltown solar
  panels, Bunker at fScale 3.5, Town). Nothing to reuse; the probe pieces are new.

## L2 - what was placed and how

Features, placed by ``CyPlot.setFeatureType(FEATURE_HZ_QL_*, variety)`` from Python (no validity check in
``CvPlot::setFeatureType``, CvPlot.cpp 7821; it accepted every plot incl. the impassable Sun: ``getFeatureType()``
read back as set). Variety changes on one plot were made as clear -> wait 2.5 s -> set (the Stage G1 rule). Terrain swap
by ``CyPlot.setTerrainType(t, True, True)`` (CvPlot.cpp 7757: ``RebuildPlot`` when bRebuildGraphics).

## L3 - verdict

All pictures in ``R16\look\pictures\r16look_a\`` (and ``HZ\bench\out\r16look_a\shots``).

| piece | place | blend | cutout_nb | opaque | pictures |
|---|---|---|---|---|---|
| band (dense field) | ring plot beside the Sun | shows | shows | shows | A1_band_single_*_close, A2_band_sectors_close_se |
| arc | ring plots | shows | shows | shows | A2_arc_sectors_* |
| glint | ring plots | shows | shows | shows | A2_glint_sectors_* |
| band, 6 in a row | ring (south) | - | shows | - | A3_band_six_cutnb_* |
| band, full ring | ring, zoom 0.6 / 1.0 | shows / white specks | shows / specks | shows / specks | A4_band_fullring_v*_z06, _z10 |
| veil (dark lattice, z 4) | Sun plots | **shows, translucent: the Sun dimmed behind it** | shows (crisp) | shows (solid) | B_sun_row28..32_close, B_sun_wide |
| band | Sun plots | shows | shows | shows | B_sun_row31_close |
| tall mast + films to z 170 | Sun plots | shows | shows | shows, rises above the Sun's art | B_sun_row29_close, B_sun_row30_close |
| veil on all 45 Sun plots | Sun, zoom 0.6 / 1.0 | shows / **shows (whole Sun dimmed even in the far renderer)** | - | - | E1_allveil_blend_z06, _z10 |
| ONE big ring (r 4.2 plots) | Sun's centre plot | shows at 0.3 / 0.6, also when the centre plot is off screen; **gone at 1.0** | shows / gone at 1.0 | shows | B_big_ring_v*, E3_ring_cutnb_z10 |
| ONE big shell (r 3.9 plots) | Sun's centre plot | shows at 0.3 / 0.6 (whole Sun dimmed); **at 1.0 cut to a ~3 x 3-plot square** | shows | shows (solid dark-and-gold lattice disc, the Sun fully hidden) | B_big_shell_v*, E2_shell_blend_z10 |
| terrain swap 3+3 plots -> RED_DWARF / INNER_SOLAR_SYSTEM | Sun | redraws at once (the frame 0.3 s later shows it), soft terrain border, Sun's LayerOrder 141 blends over red dwarf's 140 | | | C1_swap_few_immediate, _close, _z06 |
| terrain swap all 45 -> RED_DWARF, then back | Sun | whole Sun red-brown at every zoom incl. 1.0; back to TERRAIN_SUN = identical to before (same frame statistics) | | | C2_swap_all_red_*, C3_restored_sun_wide |
| glint / band / veil | Mercury | shows (veil translucent) | shows | shows | D_mercury_mid, _wide, _close_south |
| band | asteroid rock (6,19) | shows | shows | shows | D_rock_band_v0 (v1 / v2 frames rejected by the harness as "same as previous" - the film kinds differ only at the edges; kept as .BAD.png) |

Plain answers:
- **Nothing is hidden by the Sun or Mercury.** Unlike TERRAIN_VENUS (round 12 Stage G1), blended parts show on and
  beside TERRAIN_SUN and on TERRAIN_MERCURY. All three material kinds work everywhere tested.
- **Fields next to the Sun:** visible at close and mid zoom. The probe films (dark-blue face, emissive 0.45, 15-20
  units) read as thin grey slivers at zoom 0.6 and as white specks at 1.0 - visible but faint. Glints read as glitter;
  a whole ring of bands reads as a thin striped frame round the Sun (all arcs bow the same way - they must follow
  the Sun's circle per plot).
- **Pieces on the Sun:** a dark lattice veil on a Sun plot dims that plot; on all 45 plots it dims the whole Sun and
  this survives the far renderer. A tall piece rises above the Sun's art without trouble.
- **Big pieces centred on the Sun** look best at zoom <= 0.6 (one clean circle / one clean disc) and are not culled
  when their plot is off screen, BUT the far renderer (zoom >= ~0.8, globe view) drops the ring entirely and cuts the
  shell to a square of about 3 x 3 plots - so they cannot carry a stage alone.
- **Terrain swap** works at run time: instant redraw, normal soft border, all zooms. 45 plots took 2.3 s of script time
  (busy PC - timing indicative only). Note: a swap changes the plot's terrain RULES too (yields, movement), so a stage
  look by swap needs its own terrain types that copy TERRAIN_SUN's rules with another texture (an XML terrain + art
  define; not tested here - the probe swapped to the live RED_DWARF).

## Recommendation

(i) **Fields:** one feature per ring plot (round 12's KS pattern: a feature with its own model, set by Python),
`cutout_nb` films (crisp, never sorted, safe on any terrain) with at most a small blended glow; make the films lighter
and brighter than the probe (silver / gold mirror faces, emissive ~0.7, 25-35 units) so they read at zoom 0.6; lay the
films along the Sun's circle (rotate per plot by the angle from the Sun's centre - pass it as variety: e.g. 8
orientations x density) so a full ring reads as concentric arcs, not as a striped square.
(ii) **Stages of the whole Sun:** many PLOT pieces + an optional big piece for the close view. Scattered glitter / arcs /
rings = the ring-plot fields themselves at rising density; the shell stage = a blended dark veil feature on every Sun
plot (proven at all zooms, E1), its opacity raised by stage via varieties. A big centred ring / shell model may be added
for zoom <= 0.6 beauty but must never be the only sign (it vanishes in the far view). Terrain swap is the robust
fallback for the "Sun dimmed" final look (new terrain types with TERRAIN_SUN's rules and a darker texture), costs a
one-off 2-3 s at the stage turn; prefer veils first (no rule change, removable by clearing features).
(iii) **Mercury:** everything shows on it; a mined / stripped look can be plot features (dark cut terraces, `cutout_nb`
or opaque, kept low - the RULE of no straight-edged slabs applies on its bright ground) or a terrain swap of worked
plots to a darker terrain (swap redraws at once). Both are open for the design; the veil test shows translucent dark
parts read well on its white ground.

Open: the films' look at the player's own resolution and in a game with units / city bars on screen; a dedicated
"dimmed Sun" terrain (not built); orientation-by-variety arcs (not built); far-renderer behaviour of a piece that
extends past ~1.5 plots (the shell cut suggests a bound near that - unmeasured).
