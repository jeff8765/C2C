# Round 11 - art fix pass (r11-art-fix, 2026-11-29)

Work list: `content\r11\ART_FIXLIST_R11.md`. Every edited module has a `<module>.py.pre_fix` copy (taken before my first
edit of it) in `art\`. Scratch tools and review sheets: the session scratchpad `artfix\` folder (sweep.py,
redcross_scan.py, mini.py, view.py, kitproof.py) - not part of the pack.

## 1. Safety sweep (protected emblems and house rules)

**Method.** (a) `sweep.py` greps all 87 round-11 modules (`icons_r11_*.py`, `glyphs_r11_*.py`, not the sample) per
scene function for cross / crescent constructions, red and white colours within three lines, text / font calls, flags /
banners / bunting / stripes, logos, worship words, medical words: 471 hits (cross 120, red+white 115, worship 84, flag
51, medical 45, text 44, crescent 7, logo 5), every one read. (b) `redcross_scan.py` scans every rendered picture
(1,516: big icons, splashes, events) for red connected regions with a plus shape (centre bands full, corners empty) or
a crescent shape (low solidity), and the brightness of the ring around them; a second run at 16 px minimum caught
nothing more than dots. (c) I LOOKED at compact sheets of every module (icons at 128 px, all 323 splashes, all 60
stories), not only the flagged ones.

**Found and fixed (protected emblem):**
- `hz_promo_tradition_alms` (na): red cross on a white flag -> an open hand letting a coin fall into a bronze alms
  bowl over a grey ground (tradition frame kept).
- `hz_knights_templar` (um): plain red cross on mantle AND caparison -> the order's cross pattee (arms flaring to the
  ends) on the mantle only; the caparison is plain white.
- `hz_mobile_surgical_hospital`, `hz_forward_surgical_team` (ud): red crosses on white plates on the tents, the
  shelter and the ambulance (found by the image scan, not on the fix list) -> helper `red_cross()` replaced by
  `med_sign()`: a cream plate with a dark-green hospital-bed pictogram.
- `hz_promo_protocol1..4` (nb): a red ribbon crossing a white envelope read as a red cross on white at 32 px -> gold
  tape, red wax seal kept.

**Found and fixed (other house rules):**
- `hz_campus_martius` (rw, icon + splash body): two recruits sparring with swords AT EACH OTHER -> each recruit now
  strikes his own wooden drill post (the palus), facing away from the other.
- `seal()` in rl (`hz_hunminjeongeum`, `hz_shuowen_jiezi` + its splash): the "abstract" seal marks formed a T on two
  legs - a real character / Hangul letter shape on the Hangul wonder -> a border, a spiral stroke and a dot.

**Looked at and left (for the coordinator to know):**
- Aircraft national markings in um: roundels on `hz_lafayette_escadrille`, `hz_no_303_squadron`, a red star on
  `hz_night_witches`, the red tail of `hz_tuskegee_airmen`; the Desert Rats' jerboa. Historical vehicle markings, not
  flags; left. The red star over the portico of `hz_frunze_academy` (rw) and on the tank of its splash likewise.
- White cross on a green disc (`hz_promo_horse_care1..4`, nb) and green cross on a white shield
  (`hz_planetary_protection_office`, ph): not the protected emblem; left.
- The white eight-pointed cross of the Knights Hospitaller on `hz_sacra_infermeria` (pf) icon and on the knights of its
  splash: historical, white on black; left.
- Red-and-white diagonal hull stripe of `hz_offshore_patrol_vessel` (ur): generic coast-guard livery; left.
- Religious buildings with crosses (Lalibela, Coventry's charred cross, Liberation Theology's wooden cross, headstones,
  the Cross of Sacrifice): architecture / objects, no persons at worship; left. Crowds outside Touba and seated students
  in the Nizamiyya iwan: not shown at worship; left.
- `hz_civic_spirit_of_adventure` (ie): a thin red crescent MOON on a dark blue night sky - not on white; left.
- Prayer flags of `hz_gross_national_happiness` and plain pennants / bunting (exhibition halls, festivals): plain
  colour, no emblem; left.
- No text, digits or letters found in any picture (tally strokes, ruled lines, squiggle formulas, symbol plaques only).

## 2. The two missing pictures

- `hz_lg_surveyors` (batch LG, event): NEW module `art\icons_r11_lg.py` (`@event('coast', 'classical', tod='dawn')`,
  imports `figure` / `cedar_tree` from icons_r11_wm as the story modules do). Painted to the request row: the camp at the
  edge of a cedar grove at dawn, a plane table on its tripod with sheet and alidade, a surveyor with a red-and-white
  ranging rod pointing out over the bay, a second bent over the table, the rolled map weighted with stones, a black
  glossy tar seep in the foreground, a shoal of fish glinting in the bay. Rendered `art\out\r11_lg\event\`; looked at.
- `hz_promo_tradition_quantum` (na): repainted to the new brief (armour and aircraft, not ships): a lattice radar mast
  with a curved dish sending three bright echo arcs over a dark field, deep teal ground; the tradition family's frame
  (gold rim, LQ seal crest, ribbon) unchanged. Rendered and looked at (reads at 32 px).

## 3. The kit: riding pose and dish (`art\r11kit.py`, copy `r11kit.py.pre_fix`)

**Choice.** The two painter fixes are the same geometry: `rider()` (rw / rh) puts the pelvis 0.02 below the saddle line
with its own RIDE pose and figure; the RM / RJ fix keeps the kit's own `ride` pose and moves the feet to the saddle line
+ 0.40 of the rider's height, which puts the pelvis 0.04 above the back, the thigh along the flank, the lower leg
hanging. I took the RM / RJ fix: one number in `mounted()` (0.12 -> 0.40), the kit's pose, weapons, armour, cape,
caparison and saddle cloth all unchanged, the same for horse, camel and elephant.
**Dish.** `K` in r11kit is now a thin pass-through object over kit.py (`_KitR11`); only `K.dish` differs: kit.dish's
pedestal and signature with the dish of `icons_r11_rv.dish_` (filled three-quarter bowl, rim shading, feed arm).
kit.py itself is untouched, so no older round's picture can change.

**Proof** (scratch `kitproof.py`): before the kit edit (after the sweep's module edits) every icon of all 88
round-11 modules was rendered in icon mode to a scratch folder (1,137 icons, 0 errors); after the edit again (1,137,
0 errors); pixel-exact diff: **1,130 identical, 7 changed, none missing** - exactly the kit callers:
`hz_barid_officers`, `hz_border_reivers` (ub, mounted), `hz_buffalo_soldiers`, `hz_knights_templar` (um, mounted),
`hz_civic_chivalric_warfare` (ic, mounted), `hz_hq_geostationary_relay`, `hz_relay_company_agent` (jc, K.dish).
Looked at each: the riders sit in the saddle; the two dishes read as dishes. The 7 were re-rendered into their
`art\out\r11_<m>\` folders. Splash-only kit callers (not in the icon proof; their splash re-rendered in the batch at
the end): `hz_naqsh_e_jahan` (pa), `hz_mogao_caves` (pc, camels), `hz_malbork_castle` (pf), `hz_lanterns_of_la_reynie`
(lb). The kit's other known bugs were left alone, as briefed; no kit candidates were moved.

**Painter copies of the old offset** (not the kit's call, so not part of the proof): seven scenes call `person(...,
sy + rs * 0.12, ..., pose=<their RIDE pose>)` themselves - `hz_companion_cavalry`, `hz_hakkapeliitta`,
`hz_ironsides`, `hz_scots_greys` (um), `hz_ghulams`, `hz_khabir_guides` (ub), `hz_promo_tradition_saddle` (na); all
their poses have the kit's pelvis height, so each got the same 0.40 (see section 4 for the result).

## 4. Repaints of pictures that did not read (25 of the allowed 40)

Each: looked at the current picture, repainted in its own module, rendered into `art\out\r11_<m>\`, LOOKED, kept only
because it was clearly better (a wonder's change reaches its splash when the body is shared; those splashes were
re-rendered and looked at). Patch scripts in the scratchpad (`patch_tech.py`, `patch_won.py`, `patch_units.py`,
`patch2.py`, `patch3.py`) record every replacement; the `.pre_fix` copies restore any module.

(i) World Wonders: `hz_brasilia_pilot_plan` (icon only: the National Congress - twin towers, dome and bowl on the
platform, pool; the splash keeps the aerial plan), `hz_trajans_market` (hemicycle now concave toward the viewer; icon +
splash), `hz_peacock_throne` (one great fanned peacock, a bolster, the gold dais steps), `hz_pueblo_bonito` (D walls
with rows of T-doorways instead of the radial "fan"), `hz_nan_madol` (flat-faced basalt prisms, lit facets - the splash
no longer shows boulders), `hz_citadelle_laferriere` (a sharp ship's-prow corner, three tiers of gun ports, lit and
shaded faces), `hz_oil_rocks` (level trestle roads on many legs across the sea, smaller derrick), `hz_altar_of_the_
fatherland` (shaded portico wall behind the colonnade, stair lines, toned side wings, gilt frieze), `hz_dragon_kiln`
(fire at four stoking holes, thick smoke up the slope), `hz_pillars_of_ashoka` (splash: a zebu ox with hump, legs and
horns at the trough).
(ii) Technologies: `hz_tech_obstetrics` (real forceps: locked branches, finger rests, fenestrated blades),
`hz_tech_putting_out_system` (a spinning wheel and the merchant's corded wool bale), `hz_tech_diasporas` (dandelion
replaced by the emigrant's corded travelling chest, bundle and staff), `hz_tech_planned_towns` (an inked founder's plan
with four gates, plots and market square, and brass dividers), `hz_tech_camera_obscura` (a diagram: tree outside,
pinhole, crossing rays, the tree large and upside down on the back wall).
(iii) Units: `hz_coilgun_marksmen` (kneeling at aim, the banded coilgun at his shoulder), `hz_drone_carrier` (dark deck,
six large light swept-wing drones, one leaving the bow), `hz_abyssal_submarine` (lighter trench, larger lighter boat),
`hz_midwives` (coloured dress; swaddled baby with bands and a face).
(iv) Rest: `hz_civic_tripartism` (a three-legged stool instead of the "propeller"), `hz_civic_universal_suffrage`
(slimmer arms, no cuffs, the slips show), `hz_proj_labour_conference` (round table from above, three delegations in
three colours; icon + splash), `hz_habitat_glazing_works` (soft glare instead of the comet streak), `hz_camel_saddler`
(darker coat and a shadow - the legs read), `hz_bonus_tamarind` (slim knobbly pods instead of sausages).
Also re-seated (fix-list item 2, painter copies of the old offset, section 3): `hz_companion_cavalry`,
`hz_hakkapeliitta`, `hz_ironsides`, `hz_scots_greys`, `hz_ghulams`, `hz_khabir_guides`, `hz_promo_tradition_saddle`
(looked: all sit; the saddle tradition's archer is still thin at 32 px).

**Looked at and left** (adequate at 64 px or a repaint not clearly better within this pass): `hz_gymnasium_of_pergamon`,
`hz_tech_midwifery`, `hz_tech_self_determination`, `hz_tech_new_year_festivals`, `hz_tech_plastic_surgery`,
`hz_tech_microgravity_fitness`, `hz_tech_solid_state_physics` and `hz_tech_orbital_refueling` (the round-11 icons, not
the sample's, are fine), `hz_utility_fog_crew`, `hz_horse_leeches` / `hz_hippiatroi` (forge + kneeling farrier vs.
meadow + bending healer - distinct enough), `hz_school_of_salamanca`, `hz_frozen_zoo`, `hz_hull_walker_bay`,
`hz_hall_of_evolution`, `hz_civic_kin_band`, `hz_benin_bronze_casters`, `hz_ganges_canal`, `hz_marina_barrage`,
`hz_umbrella_ships`, `hz_lunar_float_railway`, `hz_deaf_society`, `hz_plate_measuring_bureau`,
`hz_kaiserswerth_deaconess_institute`, `hz_lingqu_canal`, `hz_fast_telescope`, `hz_capstone_bazaar`,
`hz_tuntian_garrison_farm`, `hz_bone_density_clinic`; all splashes and stories were seen on the contact sheets.
**Never reached** (splash-only or story wishes, each a whole-scene repaint): splashes of Spring Temple Buddha, JET,
Channel Tunnel, Ospedale degli Innocenti, Bara Imambara, Tower of the Sun, Wanamaker's, Jaquet-Droz automata,
capstone Quest, Bathysphere, St George's Chapel, Magnaura, Grand Anicut, Ajanta; stories `hz_ea_under_the_cloak`,
`hz_ea_first_scan`, `hz_ec_crew_asleep_to_mars`, `hz_eb_mulberry`; `hz_compagnie_della_calza`; the trepang glyph.

## 5. Final proof

`content\r11\review\ART_IDS_FINAL_R11.tsv`, made by `content\r11\review\art_ids_final_r11.py` (rerunnable): every
(id, kind) row of every round-11 `art_<B>.tsv` and `glyphs_<B>.tsv` of the registry batches, checked against the FILES:
icon / promo -> `art\out\r11_<m>\icon\<id>.png` + `big\<id>.png`; splash -> `...\splash\<id>.png`; event ->
`...\event\<id>.png`; glyph -> `art\prod\glyph\<id>.png` + `_16.png` (corporations also `_star` + `_star_16`), with
<m> the registering module (as build_art.scene_registry reads it). **Requested 1,534 rows (1,077 icon, 58 promo, 315
splash, 61 event, 23 glyph): present 1,534, MISSING 0**; duplicate ids 0. Painted but not requested (harmless): 2 -
`hz_mechanized_corps` (decision 28), `hz_civic_interspecies_accord`. The production masters `art\prod\<mode>\` hold none
of round 11 yet (`build_art.py render --r11` is the tools' step; it renders from the same scene functions).
Leftover partial `_sel` contact sheets deleted (25); the full sheets of every module I changed were rebuilt.
Kit lint over all modules once (1,137 icons of 83 modules, scratch `lint_all.py`): 80 warnings, all look-alike pairs
(0 dark, 0 flat), most of them the corporation emblems' shared frame and the tradition family; **last line:
`hz_the_thousand ~ hz_zouaves: look alike (shape 0.70 / 0.59, colour distance 0.36)`**.

## Open for the coordinator

- Aircraft national markings in um (roundels, red star) and Frunze's red star were left as historical vehicle
  markings - say if the "no flags" rule should cover them.
- Kit bug 2 (`legs or ...` with a `darken()` array) and the small-size crashes were left alone, as briefed.
