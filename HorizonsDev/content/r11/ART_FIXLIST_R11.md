# Round 11 - art fix list (coordinator; for the art fix pass after the painters' first wave)

Collected from the painters' hand-backs and the coordinator's own look at the sheets. One agent works through it
when the first painter wave has ended (the kit is shared - it is not edited while painters render).

## Must change

1. **No protected emblems.** A plain red cross on a white ground is the protected Red Cross emblem (and the
   red crescent, red crystal likewise): it may not appear anywhere in the pack's pictures.
   - `hz_promo_tradition_alms` (art\icons_r11_na.py): replace the red cross on a white flag by a neutral sign of
     giving - an alms bowl with an open hand, or a loaf and a cup.
   - `hz_knights_templar` (art\icons_r11_um.py): the mantle and the horse's caparison carry a plain red Greek
     cross on white. Redraw the cross as the order's historical cross pattee (arms flaring to the ends) so that
     it cannot be read as the protected emblem; one on the mantle is enough - take it off the caparison.
   - Search every round-11 painter module for other red-on-white crosses, red crescents on white, and fix them
     the same way (medical buildings and units use a neutral sign: a lamp, a bowl and staff are also to be
     avoided if they copy a living body's emblem - prefer a bed, a bandage roll, a mortar and pestle).
2. **The kit's riding pose** (`art\r11kit.py`): a mounted figure looks as if it STANDS on the horse's back
   (`hz_ironsides`, `hz_hakkapeliitta`, `hz_companion_cavalry`). Fix the pose in the kit - seat on the saddle
   line, thigh along the flank, lower leg down - and re-render every picture that uses it in all painter modules.
3. **Kit bug**: `r11kit.person()` crashes when given a custom pose unless `wang=` is passed (r11kit.py about
   line 1462; painters worked round it).

## Should improve

4. `hz_promo_tradition_saddle`: the backward-shooting rider is too thin to read at 32 px.
5. `hz_midwives`: the newborn reads as a white loaf.
6. `hz_horse_leeches` / `hz_hippiatroi`: differ mostly by setting; make the hoof in hand readable or give each a
   distinct tool.
7. The art lead's own list from the sample: LED foundry, the solid-state physics technology, Thingvellir, the
   orbital refuelling technology.

## Kit candidates (move into r11kit.py so later painters can use them)

From `icons_r11_ub.py` / `icons_r11_um.py`: `hat()` (27 headgear kinds), `round_shield` / `scutum` / `kite`,
`fighter()`, `tank()`, `sedan()`, `maxim()`, `cattle()`, the `POSE_*` set.

## Added from the second unit painter (icons_r11_ur / ud / ue / jc)

- Kit bug 2: `legs or ...` fails when the colour comes from `darken()` (it returns an array) - fix in r11kit.
- Kit: `K.dish` draws as a crescent (`hz_relay_company_agent`, `hz_hq_geostationary_relay`) - fix the dish.
- Should improve: `hz_abyssal_submarine` (dark, the boat small in the frame), `hz_drone_carrier` (drones read as
  dark blobs), `hz_coilgun_marksmen` (the prone figure is a lump), `hz_utility_fog_crew` (reads only at 192 px).
- Kit candidates from `icons_r11_ur.py`: `hull()` / `box()` / `rig()` / `funnel()` / `gun()`, `oblique()` +
  `plan_hull()` + `plan_box()`, `plan()` (aircraft planforms), `tracked()`, `car()`, `helicopter()`, `POSES_X`
  (kneel, crouch, prone, run, throw, point), `suit()`. NOTE: icons_r11_ud / ue / jc IMPORT their ship and
  aircraft helpers from icons_r11_ur - when the helpers move into the kit, keep the old names importable.
- `glyphs_r11_jc.py` writes the 36 corporation glyph PNGs into `art\prod\glyph\` (the folder the font tool
  reads); the map-resource glyphs of WM must follow the same route.

## Added from the Solar System / Americas wonder painter (icons_r11_ph / pg)

- Kit bug 3: `bell()` crashes in splash mode for sizes below about 0.06 (negative ring radius).
- Should improve: `hz_citadelle_laferriere` (reads as a block; the ship's-prow corner is too subtle),
  `hz_umbrella_ships` (the radiator reads as a dish), `hz_nan_madol` splash (column ends read as boulders),
  `hz_pueblo_bonito` (the D plan reads as terraces), `hz_lunar_float_railway` (the robots are small).
- Kit candidates: `hull`, `ellpts`, `glowline`, `sun`, `rock_blob`, `truss`, `suited`, `lander`, `stepped`,
  `antenna`, `gum_tree`, `llama`, `bird`, `weave_basket`.
- Leftover `_sel` sheets in art\out\r11_ph and r11_pg are partial runs - delete them before a contact-sheet
  review of the whole round.

## Added from the East Asia / Europe wonder painter (icons_r11_pc / pf)

- Should improve: Spring Temple Buddha splash (stiff, column-like), JET splash (abstract tunnel of D frames),
  Lingqu canal and FAST (blobby karst hills), Kaiserswerth icon (small at 32 px), Channel Tunnel splash (tunnels
  read as stripes).
- Kit candidates: `ea_roof`, `reflect`, `parch`, `onion`, `pear_dome`, `birch`, `karst`, `locomotive` / `tender`
  / `carriage`, `truss_span`, `container_ship`, `turbine`, `press`, `kneel_pose`.

## Added from the stories / resources / improvements painter (icons_r11_wm / wn / ea / eb / ec)

- Should improve: `hz_ea_under_the_cloak` (the man in his cloak reads as a lump), `hz_ea_first_scan` (shoppers
  small, counter flat), `hz_ec_crew_asleep_to_mars` (sleep bays read as white pills), `hz_bonus_tamarind` (pods
  read as sausages), `hz_eb_mulberry` (lorries and ships too small); the trepang glyph sits close to a caterpillar.
- Kit candidates: `figure()` (hats, poses sit / kneel / work / point / bow / offer, robes, accepts `darken()`
  colours - a better base than `person()`), `hall()`, `screen()`, `window_lit()`, `crowd()`, `starsky()`,
  `galley_ship()`, `cedar_tree()`, `palm_fan()`, `spread_tree()`, `whale()`, `windmill()`, `cauldron()`.
  NOTE: icons_r11_wn / eb / ec IMPORT helpers from icons_r11_wm and icons_r11_ea - keep those names importable.
- WM glyphs are written to art\prod\glyph\ for cells -68..-55 (proof clean); glyph sheet
  art\out\r11_wm\r11_wm_glyphs.png.

## Added from the civics / projects painter (icons_r11_ia / ib / ic / id / ie / jb)

- Should improve: `hz_proj_labour_conference` (stacked hands read as tubes), `hz_civic_universal_suffrage`
  (lumpy cuffs hide the slips), `hz_civic_chivalric_warfare` (riding pose - item 2 - and small),
  `hz_civic_tripartism` (three arms read as a propeller), `hz_civic_kin_band` (seated figures are blobs).
- Kit candidates: `family_kinds` / `fam_border` (category frames whose material climbs by rung), `porthole`,
  `clasp`, `padlock`, `anchor`, `gavel`, `bubble`, `robot_hand`, `arrow`, `pigeonholes`, `mosaic`, `seated`.
  NOTE: the other civic modules IMPORT helpers from icons_r11_ia and icons_r11_ie - keep those importable.
- Side-by-side sheet of the three new civic families at 64 px: art\out\r11_ia\r11_families_64.png.

## Added from the Africa / South Asia wonder painter (icons_r11_pa / pb)

- Should improve: `hz_grand_anicut` splash (falling water is one wide white band), `hz_ajanta_caves` splash (cave
  front instead of the curving gorge; no mural hall), `hz_benin_bronze_casters` (crude face),
  `hz_ganges_canal` (cartoonish lion), `hz_marina_barrage` (busy; skyline of grey boxes).
- Kit candidates: `parch` / `rarch`, `arcade`, `ott_minaret`, `lead_dome`, `dhow`, `locomotive`, `pylon`, `folk`,
  `seated` + `SIT`, `ndi_scale_y`; from pb: `prang`, `bell_stupa`, `junk`, `mirror_water`.
  NOTE: icons_r11_pb IMPORTS helpers from icons_r11_pa - keep them importable.

## Added from the first tech-icon painter (icons_r11_tech_rw ... tech_rt, 101 icons)

- Should improve: Midwifery (figures on the birth brick small and abstract), Putting-Out System (wool reads as a
  cloud, spindle as a cocoon), Obstetrics (forceps read as pruning shears), Self-Determination (the hand is a
  blob), Diasporas (the dandelion's seed head reads as a letter C - replace the metaphor by an object).
- Kit: `quadruped_robot` reads as a table - take `legbot()` from icons_r11_tech_rh. Candidates: `chain()` (rp),
  `perforated()` (ru), `rosette()` (rf), `padlock()` (ra), `oil_lamp()` (rt), `brilliant()` (rj), `cow_head()`
  (rh), `swaddled()` (rd).

## Added from the second tech-icon painter (icons_r11_tech_re ... tech_la, 101 icons)

- Should improve: Planned Towns (the walled grid reads like a waffle), New Year Festivals (the horned statue is
  small inside the gate), Camera Obscura (the inverted picture is tiny), Plastic Surgery (blocky profile),
  Microgravity Fitness (the runner seen from behind; straps only adequate).
- Kit bug 4: `rect()` crashes when x0 > x1. `bez3` is not exported by r11kit (painters copied it).
- Kit candidates: `bubble()` (rl), `microscope()` (rx), `gauge()` (rq), `coin_stack()` / `pawn()` (le), `box3()`
  (rv), `club()` (lm), `glowline()` / `bez3()` (rz, lq).
- Overview of these 101 at 48 px: art\out\r11_tech_overview_t2.png.

## Added from thread painter b6 (icons_r11_la / lf / lq / le / lm)

- Should improve: `hz_oil_rocks` (trestle road reads as a ramp; the derrick dominates), `hz_gymnasium_of_pergamon`
  (terraces read as stacked boxes), `hz_school_of_salamanca` (the carved facade becomes a grid of panels),
  `hz_frozen_zoo` (the condor in its vial is a squiggle at 48 px), `hz_bone_density_clinic` (unclear screen).
- Kit candidates: `diving_helmet`, `dolphin`, `diver_suit`, `buoy`, `corals` (la); `dewar`, `snowflake`,
  `vapour` (lf); `small_sat`, `clock_face` (lq); `print_lines` (dashes instead of text), `tome` (le); `chedi`,
  `doric_row`, `module_room` (lm); extra poses `grapple`, `push`, `guide`, `lift`, `write`.

## Added from thread painter b3 (icons_r11_rk / ro / rt / rd / ra)

- Should improve: Ospedale degli Innocenti splash (the loggia fills the frame; the hooded woman is a lump),
  Habitat Glazing Works (a bright streak reads as a comet), Pillars of Ashoka (lions passable at 32 px; the ox
  in the splash is a white blob), Bara Imambara splash (scaffolding only on the middle square), Dragon Kiln (reads
  a little like a fence; faint smoke).
- Kit bug 5: `flask()` crashes in splash mode at small sizes (same family as `bell()`: `ring()` gets x1 < x0).
- Kit candidates: `gaff_cutter()`, `paddle_tug()` (ro); `swaddled()`, `handbell()` (rd); `headstone()`,
  `cypress()`, `umbrella_pine()` (rt); `iron_chest()`, `ashoka_pillar()` / `lion_seated()` (ra); `rainbow()`,
  `bottle_kiln()` (rk); `figure()` poses push / look / raise1 and `apron=`.

## Added from thread painter b2 (icons_r11_rj / rg / rb / ru / rm)

- RIDING POSE FIX FOUND (item 2): in icons_r11_rm / rj the `RIDE` pose with the person's base at the horse's back
  plus 0.40 of the rider's height seats the rider in the saddle - move that into the kit and re-render every
  mounted picture.
- Should improve: `hz_trajans_market` (the hemicycle reads as an amphitheatre at 32 px), `hz_capstone_bazaar`
  (flat corner; frontal splash), `hz_peacock_throne` (peacocks read as one fan; the throne as a canopied bed),
  `hz_wanamakers_grand_depot` splash (front instead of the interior with its round counter),
  `hz_tuntian_garrison_farm` (sparse).
- Kit candidates: `gem`, `drop_gem`, `peacock`, `candle`, `chandelier`, `doric_temple`, `lattice_mast`,
  `mail_coach`, `stopwatch`, `horseshoe`, `fresco`, `goat`, `tent`, `suitcase`, `olive`, `curved_corridor`.

## Added from thread painter b4 (icons_r11_ry / rz / rn / re / rl)

- Should improve: Pilot Plan of Brasilia (reads like a bow and arrow), Compagnie della Calza icon (the cloak is
  a green triangle), Plate Measuring Bureau (abstract machine), Deaf Society (signing hands small at 32 px),
  Tower of the Sun splash (the Expo roof reads as a fence).
- Kit bug 6: `armillary()` crashes below a size of about 0.3 (negative inner radius; safe copy in icons_r11_rz).
- Kit candidates: `arcaded_house`, `halle`, `favela`, `cabin` (ry); `sperm_whale`, `ruled` (lines for writing),
  `seal` (rl); `barrel` / `barrel_stack`, `cog`, `galley_boat` (rn); `sphinx`, `mask`, `string_lamps`,
  `lantern` (re); `mirror_disc` (rz).
- The Geodesic Mission (RZ) was dropped: its picture is not painted, on purpose.

## Added from thread painter b5 (icons_r11_lb / rq / rr / rx / rv)

- Should improve: `hz_lanterns_of_la_reynie` splash (riding pose - item 2; flat house walls),
  `hz_jaquet_droz_automata` splash (weak candlelight, flat salon), `hz_capstone_quest` splash (commissioners sit
  awkwardly), `hz_hall_of_evolution` (horse skeletons stick-like at 32 px), `hz_bathysphere` splash (the barge
  reads as two piers).
- Kit: `dish_` in icons_r11_rv draws a dish correctly - use it to replace `K.dish`. Candidates: `glazed_lantern`,
  `fresnel`, `lattice_tower`, `three_master`, `spiderbot`, `kilobot`, `sequencer`, `glasshouse`, `georgian`,
  `pea_plant`, `skeleton`, `aurora`, `reel` / `film_strip`.

## Added from thread painter b1 (icons_r11_rw / rp / rh / rc / rf) - the LAST painter

- Should improve: `hz_altar_of_the_fatherland` (white on white; the stairs a blank field), `hz_hull_walker_bay`
  (robot small on a plain hull), `hz_camel_saddler` (thin pale legs), `hz_st_georges_chapel` splash (helms read
  as chess pawns), `hz_magnaura` splash (the emperor is a featureless oval).
- `rider()` in icons_r11_rw / rh seats a figure on the saddle line (a second working fix for item 2).
- Kit bug 7: `cannon()` crashes in icon mode below s of about 0.24.
- `hz_mechanized_corps` is painted but the unit stays out (decision 28): an unused picture.
