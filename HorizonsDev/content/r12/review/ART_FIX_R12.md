# Round 12 - art fix pass (r12-art-fix, 2026-12-01)

Work list: the painters' own weak lists, then my own look at every picture (round 11's `ART_FIXLIST_R11.md` as the
checklist of fault kinds). Every edited module has a `<module>.py.pre_fix` copy in `art\` (eight modules: ka kb1 kb2 kb3 ke
ke2 ks kt; jk and kb4 were not changed, their copies were removed; `copy <m>.py.pre_fix <m>.py` restores any of them). Scratch tools: the session
scratchpad `artfix12\` (render_all.sh, crops) - not part of the pack.

Method: all ten modules rendered fresh (icons, the 30 stories, all 38 splashes) with the kit as it stands now (the
Earthworks seal included); every sheet read; stories and splashes also at full size where a fault was suspected.
Every repaint was rendered again into `art\out\r12_<m>\` and LOOKED at before it was kept.

## 1. Fixes (picture id - what was wrong - what I did)

### Painters' weak lists

- `hz_tech_earthen_dams` (kt) - a plan view that read as a loaf. -> A SECTION through an earth bank dam: reservoir high
  on the left, a broad trapezoid of rammed earth with a darker clay core, stone pitching on the water face, turf on the
  dry face, fields and a tree below. Reads as a dam at 32 px.
- `hz_tech_building_with_nature` (kt) - the sand-engine hook read as a horn and repeated the Sand Motor wonder. -> The
  principle instead of the wonder: a dune of sea sand held by planted marram grass tufts, waves running in and foam on
  its foot.
- `hz_proj_ecopoiesis_trials` icon (ks) - the lying capsule read as a test tube. -> A glass test cloche sealed on the
  red Martian ground with a green mat and first shoots inside, two more cloches behind, a sensor mast (splash unchanged:
  it already shows rows of domes). Module also imports `lens` from icons_r11_wm now.
- `hz_feat_lunar_heath` (ks) - the heather was drawn as fans of stems (combs). -> Low rounded heather bushes with purple
  bells on top, golden tussocks instead of the fan-shaped sedge; the green moss cushions kept.
- `hz_aswan_high_dam` (kb2, icon + splash share `lotus_tower`) - narrow pointed leaves read as blades. -> Five broad
  petals with ROUNDED tips rising from one stem, the outer ones curving outwards, a ring tying them under the tips: an
  opening lotus. Moved a little left off the frame.
- `hz_gezira_scheme` (kb2, icon + splash) - the free-standing gate box read as grey boxes. -> The canal now runs up the
  middle of the cotton; a concrete regulator spans it (deck, four piers, three steel gates on spindles with hand
  wheels, water spilling white underneath), field outlets feed the rows. Splash pickers moved off the canal.
- `hz_canal_commission` (kb3, icon + splash) - the lock (`mitre_lock`) was a grey box seen side-on. -> New
  `lock_view()`: the stone lock seen from above and in front - chamber narrowing away, high water beyond a pair of
  mitre gates meeting in a V, balance beams on the copings, low water in the near chamber, water spilling through.
  The surveyor's level moved left in the icon so both read.
- `hz_chek_lap_kok` (kb3, icon + splash) - the roof was a row of white bumps. -> The terminal as a broad low block seen
  from above with eight long shallow barrel vaults running front to back (each shaded across), vault ends at the glass
  front; the two upper aircraft moved onto the runway.
- `hz_sand_motor` (kb3) at 32 px - a pale crescent. -> Deeper blue sea for contrast, a wider beach and dune band on the
  coast, surf lines round the hook. Still the hook the brief asks for; better contrast, not a new composition.
- `hz_ke_south_fork` (ke2) - the dam read as two green slabs. -> A high bank of earth and rubble stone seen from
  downstream: sloping stony faces wider at the foot, rubble courses, a light crest road, raw-earth sides to a deep
  V breach, the torrent and spray pouring out of it.
- `hz_ke_river_that_runs_backward` (ke2) - no flow direction. -> Clear lake water pushes a blue tongue into the muddy
  canal from the gates; chevron ripples and the V wakes of three drifting ice floes all point away from the lake.
- `hz_ke_operation_noah` (ke2) - the tied antelope looked like a bundle. -> New `antelope_tied()`: lying on its side,
  folded legs with hooves tied by a soft cord, dark back, pale belly, head up with ear, eye, pale muzzle and ringed
  lyre horns; the two rangers stand further apart holding it.

### My own findings

- `hz_ke_mitre_gate` (ke) - the drawing in Leonardo's hands (a box, its diagonal and an upright) read as the LETTER N
  (house rule: no text). -> The sketch now shows the two gate leaves front-on with their rails, the paddle hatch and
  water lines - no letter shapes.
- `hz_sennacheribs_canal` SPLASH (kb1) - a flat wall across the whole frame (painter's list). -> The aqueduct now crosses
  the valley at a slant, big and near on the left, small and far on the right; its corbelled arches shrink into the
  distance, the open channel runs along the paved top, the stream passes under it toward the viewer. The splash's
  inscription panel (rows of wedge marks on the wall) was dropped - a script-like pattern is not needed there.
  Icon unchanged (it reads).
- `hz_proj_lunar_worldhouse` SPLASH (ks) - the roof read as hoops (painter's list). -> A continuous glass skin
  (stronger tint and sheen) and long purlins running the length of the vault between the ribs, so the ribs read as
  the frame of one roof. Improved, not perfect: the vault is still low.
- `hz_proj_coming_martian_spring` SPLASH + icon (ks, `mirror()`) - the mirrors read as flat cream discs (painter's
  list). -> A mirror surface: dark sky reflected across it, a hard bright band where it catches the Sun, a truss rim,
  spokes and a glint.
- `hz_build_empolder` (ka) - the weakest of the eight work buttons at 32 px (grey sea, brown mud: dull, nearly
  monochrome). -> Blue sea, the won land already greening, blue pools. Checked at 32 px beside the other seven
  (`scratchpad artfix12\ka32.png`): all eight are told apart by shape AND colour - towpath horse (barge canal), dark
  steam shovel (cut and fill), blue cut with spade (dig channel), diagonal dike between blue and green (empolder),
  level dam with white spillway (flood reservoir), sand / green split (green the desert), sand jet from a dredger
  (hydraulic fill), red bridge over a steamer in a walled cut (ship canal).
- `hz_sand_motor` SPLASH (kb3) - hard rectangular edges in the shallows and at the lagoon mouth (a cut mask
  `XN < 0.78` and the lagoon polygon's straight mouth). -> Soft ramp toward the beach, blurred lagoon mouth.

## 2. The Earthworks thread seal

Already in the kit when I started: `r12-tools` added `THREADS['KT']` (a sluice gate over a wave, water blue) and
`auto_thread()` to `art11kit.py` (R12_TOOLS.md section F.1). I did not touch the kit. All 22 KT icons were rendered
fresh with it; every one carries the seal bottom-right and no icon puts detail under it (looked at on the sheets).

## 3. Looked at and left as they are

- The 17 marker buttons (kb4): the scheme reads - five emblems told apart by shape and colour at 32 px (diagonal channel
  + spade, lock gates + boat, green wedge in blue, banked oval lake with a wave, flattened brown hill), silver ring +
  white pips for city counts, gold ring + gold diamonds (five) and pips (one) for empire counts. The lint's look-alike
  lines for them are by design. BUT see Open 1: twelve of the seventeen never reach the game as painted.
- `hz_canal_inspectorate` (kb3): the clay tablet carries rows of wedge-shaped dents - a clay tablet is the subject (the
  brief asks for it), the marks are identical triangles in a grid, no sign shapes; left.
- `hz_ke_dam_that_did_not_hold` / `hz_ke_when_the_great_dam_broke` (ke): both are ancient desert dams broken through the
  middle - the subjects are alike by nature. Told apart by limestone cliffs, kilted workmen on the stubs and a pale
  palette (Kafara) against two tall cut-stone sluice towers and a departing caravan with donkeys (Marib); left.
- `hz_marib_dam` ~ `hz_hohokam_canals` (lint look-alike): towers and walls against cactus and ditches; left.
- Protected emblems, flags, text, portraits: none found on any sheet (no red cross / crescent on white anywhere; the red
  marks are surveyor's flags, dams on a basin map, kites; the dark-blue and red shrine roofs of the Templo Mayor on
  `hz_dike_of_nezahualcoyotl` are architecture). Blackboards / screens carry only lines and curves.
- Disasters and people: `hz_ke_levees_only` (families, mules and tents on the levee crest) shows people standing calmly
  in a refuge, not in distress; South Fork, St Elizabeth, San Francisquito and the Vajont picture show no people; Kafara
  and Marib show bystanders and a departing caravan; the ship in the dike shows men at work with sandbags. Left.
- `hz_manchester_ship_canal` splash (the swing aqueduct drawn mid-turn, a little like a tipping girder), the Thames
  Barrier splash (shells a little like bullets), `hz_proj_ecopoiesis_trials` splash, Gezira splash pickers - adequate.
- `hz_history_button` (jk): an open book with a quill on a transparent ground; the painter's HUD mock-up
  (`out12_jk12_jk_hud.png`) shows it beside the game's own round buttons at true size - reads; left.

## 4. Final state

- Renders: all ten modules rendered fresh (97 icons, 30 stories, 38 splashes = 165 pictures), changed pictures again after each edit,
  full sheets rebuilt, partial `_sel` sheets deleted. Sheets: `art\out12_<m>12_<m>_<mode>_N.png`.
- `python artuild_art.py promote --r12 --check`: **153 requested, 0 not painted, 0 wrong size, 0 rendered twice**;
  1 already in art/prod (the History button, promoted by another agent), **152 to copy**. Exit 1 only because copies are
  due: the real `promote --r12` (and pack) is the TOOLS step (R12_TOOLS.md F.1) - I did not run it.
- `status --r12`: every requested scene exists (missing 0 for every batch); "rendered 0" there means "not yet in
  art\prod", i.e. waiting for that promote. KB's 12 marker aliases wait for their targets' prod icons (see Open 1).

## Open for the coordinator

1. **The marker pips do not reach the game.** `staging\KBrt_KB.tsv` (written by `staging\KB\_work\gen_kb.py`, line ~728:
   "the other markers of the counter are aliases of it") lists 12 of the 17 markers as ALIAS rows (`= hz_mark_channels_3`
   ...). For a building, `build_art.py pack` points an alias's art define at the TARGET's button, so
   `hz_mark_channels_6` would show three pips, and all eight empire markers the city marker's silver ring and pips - the
   accepted scheme is lost and the painter's 12 distinct pictures (already in `art\out12_kb4\icon\`) are ignored
   (promote skips aliases). Fix (KB's generator, not mine to edit): make those 12 rows ordinary `icon` rows; then
   `promote --r12` copies all 17. Nothing else changes - the scenes are registered under exactly those ids.
2. Nothing else open from this pass; the kit was not edited.
