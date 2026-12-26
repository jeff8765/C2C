# Round 15 picture session - the ONE foreground session of decision 23 (r14-bench, 2026-12-06)

Allowed by the player ("Sure!", decision 23). Budget about 90 minutes, 120 at most. Everything live (rounds 1-15 +
patch 13.1, engine rebuilt18): NO test stage; no save of the player's touched (a NEW Duel C2C_Sol test game, player 0
human). Method: launcher `content\r15\bench\gopic.ps1` (bench.py, autorun=0, `ctl:wake=1 ctl:front=1
ctl:frontwhen=PIC READY`, no bgguard), scenario `content\r15\bench\scenarios\r15_pics.py` = an interactive driver
(command files in `bench\out\<run>\cmd`, answered in the game); pictures by `shot()` (bench.py's ShotServer,
PrintWindow of the game window only); mouse input by `bench\r11tools\click11.py` (refuses unless the bench's own game
window is in front and under the point; cursor put back). Every picture was looked at before its line was written.
Pictures: `content\r15\pictures\<step>_*.png`. Nothing is fixed here.

Line format: step - expected - shown - **ok / fault / unclear** - picture(s).

- SESSION START 21:37, no other Civ4BeyondSword.exe running, C: free OK, session unlocked, display asleep (woken by the run).

- RUN r15pic_a STARTED 21:37 (1024 x 768, NEW Duel C2C_Sol, player 0 human "Rome"): wake accepted, front: Chrome in
  front before, game in front now True. `S0_start.png`: the game's first turn, city founded by the scenario - ok.

## Block A - round 15

- V3 - Alt+Ctrl+H, Voyages tab with no ship: a fourth tab left of World, no overlap with the screen title, the chart
  plate with 12 stars, no rows, no error - shown: tabs "Voyages World Book Ledger Exit", the chart (dark plate, 3 rings
  with 5 / 10 / 15 ly, 0h/6h/12h/18h, 12 labelled stars, "TRAPPIST-1, 40.7 ly" on the rim), the summary "Ships in the
  ledger: 0 of ours, 0 of others", the table header and "No ship known to us has left for the stars yet." BUT the
  screen title "A History of Rome" runs INTO the "Voyages" tab label ("A History of Ro" + "Voyages" printed over
  "me"), with a short civ name; a longer name covers more - **fault** (title overlap, notes_LO 7.1) -
  `V3_tab_empty_1024.png`.
- V1 - tech screen columns 171-184: nine new techs with painted icons, no overlap, no blank, no TXT_KEY - shown: col 171
  Mission Autonomy, 172 Delay-Tolerant Networking, 173 Interstellar Dust Shielding + Local Interstellar Medium; col 182
  Atmospheric Biosignatures, 183 Exocartography, 184 Wait Calculation, Deep-Space Parallax, Red Dwarf Habitability; each
  with its painted icon and unlock icons, no overlap, no raw key (names cut only by the window edge / the core cell
  width, like every cell) - **ok** - `V1_tech_col171.png`, `V1_tech_col182.png`.
- V2 - Generation Ships, Embryo Colonization, Stellar Husbandry need their round-15 tech; arrows end at a cell - shown:
  the tech screen's hover help lists no prerequisites (core: they are the arrows), so the Civilopedia pages were used:
  Generation Ships "Requires" 3 icons incl. Interstellar Dust Shielding (grey disc), Embryo Colonization 2 (Mission
  Autonomy's satellite + Generation Ships), Stellar Husbandry 4 (incl. Wait Calculation's hourglass and Red Dwarf
  Habitability's red planet); the arrows into Generation Ships end at its cell with right-pointing heads, none
  backwards - **ok** - `V2_tech_col177.png`, `V2_hover_generation_ships2.png`, `V2_pedia_generation_ships.png`,
  `V2_pedia_embryo.png`, `V2_pedia_stellar_husbandry.png` (`V2_hover_generation_ships.png` = a unit's help: the
  pointer landed on an unlock icon).
- V4 - Mission Autonomy + Delay-Tolerant Networking granted (all techs to column 172, granted quietly): the Testbed and
  the Custody Relay Node with their painted buttons, the Long Watch Receiver (NW, needs the Relay Node) and Project Lyra
  (WW, needs the Testbed); readable effects, no raw key - shown: the four Civilopedia pages, each with its painted
  button, readable effects and history, "Required to Build Project Lyra" / "Required to Build Long Watch Receiver",
  Lyra "Requires Flight Autonomy Testbed", the Receiver "Requires Custody Relay Node", no raw key; the city screen of
  the test city (size 1) opens on the governor's City Management panel and the category buttons of the build list, so
  the buttons IN the build list and their hover were not reached - **ok** (pages) / build-list part **owed** -
  `V4_pedia_testbed.png`, `V4_pedia_custody_relay.png`, `V4_pedia_long_watch.png`, `V4_pedia_lyra.png`,
  `V4_city_screen.png`.
- V5 - two wonder splashes, painted, not black or default - shown: Project Lyra (a gold probe with a dish before a
  ringed giant; the info panel with its effects lies over the middle after 3 s, as for every wonder) and the Exo-Earth
  Imager (a ring of mirror segments round a star, a pale disc on a screen) - **ok** - `V5_splash_lyra.png`,
  `V5_splash_exo_earth.png` (`V5_splash_lyra_panel.BAD.png` = rejected as the same frame). Harness note: closing the
  splash by script left the known CvWonderMovieScreen errors (iMovieType / screenId) in PythonErr.log - the bench's
  close, not round 15.
- V6 - one ship (Alpha Centauri; hall + ship made by script, the ledger entry written by the module's own pulse):
  one row, "under way" with a percent, a line from Earth to the star in the player's colour - shown: row "Alpha
  Centauri, 4.37 ly | Roman | 200000 BC | 177042 BC? | under way 40% | in 16 turns | nothing yet", the summary "1 of
  ours, 0 of others; next word ... (landfall), in 16 turns"; the line is there (purple from the Sun 40 % of the way,
  dark grey on, a purple dot), but at 1:1 it is a few dark-purple pixels on the dark plate, and it crosses the "Sun"
  label - **ok** (the colour: see V15) - `V6_tab_one_ship.png`, `V6_zoom_chart_line.png`.
- V7 - a REAL mouse click on the row's star name, a second click, the star on the chart, [Close] - shown: click on the
  row -> the card (star facts in white, light time in grey, "Our worldship left ... 40 percent ... Word of its landfall
  is due ... 16 turns from now", [Close]) and "> " before the row; second click -> closed (the star click that
  followed opened it again); click on "Alpha Centauri" on the chart -> the same card (identical frame); click on
  [Close] -> the summary again - **ok** - `V7_click_row_card.png`, `V7_click_star_card_same_as_row_card.png`,
  `V7_click_close.png`.
- V8 - hover a "Colony gives" cell -> the marker's help; click -> Civilopedia on the marker; back -> the Voyages tab -
  shown: hover -> "Landfall at Alpha Centauri, +40 research, +60 culture, +1 Great Artist" with Sid's tip; real click ->
  the Civilopedia page "Landfall at Alpha Centauri" with its painted button (the ship hull), effects and history; real
  click on the page's Exit -> back in the History screen on the Voyages tab, unchanged - **ok** - `V8_hover_gives.png`,
  `V8_click_gives_pedia.png`, `V8_back_from_pedia.png`. (The "Colony gives" text is cut to "Landfall at Alpha Centa." /
  "Daughter World of Alpha." by the column width - expected by the fit rule.)
- V9 - a news message naming the star and its light years, a burst message, the feast, ONE marker in the capital with
  its painted button - shown: "Word from Alpha Centauri: our ship has arrived and its people have made landfall. The
  message crossed 4.37 light years to reach us." at the top of the screen (its end runs under the core's "FoV: 41"
  slider - core layout); the capital held exactly `BUILDING_HZ_LV_ALPHA_CENTAURI_S1`, later only `..._S4`; feast:
  the capital's happiness timer 40; no separate research-burst message was seen in the frames (it may have come and
  gone between pictures) - **ok** (message, marker) / burst message **unclear** - `V9_news_message2.png`
  (`V9_news_message.png`, `V9_turn1_screen.png`: harness misses - the module's per-turn memo skipped a second pulse in
  the same turn, and the scripted End Turn stopped at the "choose production" panel).
- V11 - a story popup with its painted picture, whole text, one choice that costs nothing - shown: "Word from Alpha
  Centauri" (EVENTTRIGGER_HZ_LS_ALPHA_CENTAURI_LANDFALL, fired by script for player 0): a painted picture (two suns
  over the hull's ring), text whole in C2C's scrolling event box (wheel-scrolled), choices "Feast under banners of the
  two suns in the capital" / "Bring two great painters ..." (greyed: not affordable) / "Publish their first pictures
  of the double sky" / Examine City; a real click on the first closed it. "First Light" (the approach story) and a
  stage story of a later stage were not shown - **ok** (one star story) / approach + stage story **owed** -
  `V11_story_landfall.png`, `V11_story_landfall_scrolled.png`, `V11_after_choice1.png`.
- V12 (extra, came with V14) - the Atlas (project given by script): every card lists its planets, candidates grey;
  chart labels gain "(N planets)" - shown: Alpha Centauri 2 confirmed (Proxima d, b) + 2 grey candidates (Proxima c,
  Alpha Centauri Ab), TRAPPIST-1 seven lines b-h, Barnard's Star four; labels "Gliese 1002 (2 planets)", "Teegarden's
  Star (3 planets)" etc. BUT two long labels moved FAR from their stars: "Alpha Centauri (2 planets)" sits at the 6h
  side (x 42-180) while its star is right of the Sun (x 218), and "Wolf 1061 (3 planets)" sits at the bottom near 12h,
  under Ross 128, far from its star at the right - a reader takes them for other stars - **fault** (label placement
  with the Atlas) - `V12_atlas_chart.png`, `V14_card_trappist_atlas.png`.
- V14 - twelve ships at 1024 x 768: all rows fit; a stage-4 card and TRAPPIST-1's card after the Atlas: does a long
  card scroll; grey candidates readable - shown: 12 rows (6 own, 6 of the one rival), the last at y 689, table bottom
  716, nothing cut; the stage-4 card of Alpha Centauri fits without the Atlas; with the Atlas it is longer than its
  box and a SCROLL BAR appears, the wheel scrolls it to its end ("All four stages have been heard ..."); TRAPPIST-1's
  card with seven planets fits without a bar; the grey candidate lines are readable on the panel - **ok** -
  `V14_tab_twelve_1024.png`, `V14_card_stage4_alpha.png`, `V14_card_alpha_atlas.png`,
  `V14_card_alpha_atlas_scrolled.png`, `V14_card_trappist_atlas.png`.
- V15 - colours: every player's line and dot visible on the dark plate; red-dwarf marks readable; the plate under the
  lines - shown: the rival's lines (grey while unmet, light lavender once met, "Viking") are clearly visible; the red
  "+" marks of the red dwarfs and yellow ones are readable; the plate is under the lines. BUT the player's own colour
  (Rome, purple) is NOT lightened for text: "Roman" in the Owner column is drawn in (114, 0, 124) on the panel's
  (23, 31, 51), contrast about 1.9 : 1 - hard to read; the own lines and dots in the same purple are visible only on
  close looking - **fault** (dark own colour, text not lightened) - `V14_tab_twelve_1024.png`, `V6_zoom_owner.png`,
  `V8_zoom_chart_after_landfall.png`, `V16_met_rival_card.png`.
- V16 - a rival's world-news line; an unmet rival as "an unknown power"; a rival story's SECOND choice - shown: rows of
  the unmet rival say "an unknown power" in the Owner column but still show launch year, expected arrival and
  "under way 95%" (next word and gives "-"); its card gives the star facts and "A ship of an unknown power left for
  this star in 200000 BC; expected arrival 196939 BC. Its word does not reach us." After meeting: owner "Viking", the
  card "The Viking worldship left ...; Last word heard: no word yet." Rival story "A Rival Sail" (fired by script for
  player 0): painted picture, whole text, choices "Send their crew our congratulations" / "Answer with a programme of
  our own"; hover on the second: "Subtract 15000 gold from your treasury; +2 free Great Engineer in Rome"; a REAL click
  on it: gold 62,180 -> 47,180 (-15,000, Normal speed) and the capital got 2 free Great Engineer SPECIALISTS (settled,
  not units) - as the text says. A rival's world-news line was not seen (the rival's ships were made by script, no
  rival launch or stage happened) - **ok** (unknown power, second choice) / whether launch year + percent count as
  "nothing more" for an unmet rival: **unclear** / world-news line **owed** - `V14_tab_twelve_1024.png`,
  `V16_card_unknown_power.png`, `V16_met_rival_card.png`, `V16_rival_story.png`, `V16_rival_story_choices.png`,
  `V16_rival_choice2_hover.png`, `V16_rival_after_choice2.png`.

## Block B - round 14 (same run, r15pic_a, 1024 x 768)

- Z1 - tech screen to the far right: 188 columns, Kardashev Ascension in column 188 fully seen, no blank cell, no raw
  key - shown: at the end of the scroll Stellar Engine and Phasing (col 186), nothing in col 187, Kardashev Ascension
  (col 188) whole with its painted icon and unlock icons, one arrow into it - **ok** - `Z1_tech_last_columns.png`
  (columns 171-184 also in `V1_tech_col171.png`, `V1_tech_col182.png`, `V2_tech_col177.png`).
- Z2 - arrows into round-14 techs end at a cell, none backwards - shown: in all five tree pictures every arrow ends in
  a right-pointing head at a cell; long arrows run between rows - **ok** - same pictures + `Z4_tech_col46.png`.
- Z3 - Centuriation (col 46): its own painted icon; hover: needs Court Ceremonial, Provincial Administration and
  Geography, leads to Surveying and Property Registers; unlocks Cadastre of Orange, Agrimensor's School, Boundary Stone
  Field with icons - shown: own icon (groma over a grid); hover help (the tech was already granted, so the core help
  shows no prerequisites / "Leads to"): "Can Construct Agrimensor's School, Boundary Stone Field" + Sid's tip naming
  the Cadastre too; the Civilopedia page: Requires 3 icons, Leads To 2, Buildings Enabled 3 (with the Cadastre) - **ok**
  - `Z3_hover_centuriation.png`, `Z13_pedia_tech_centuriation.png`.
- Z4 - Standard Measures, Sortition, Pass Roads, Roof Tiles (col 46): four different painted icons, arrows in from the
  left and out to the right - shown: four distinct icons; arrows in for all; out: Sortition -> Ballot Tablets, Pass
  Roads -> Transhumance, Roof Tiles -> Roof Trusses, Centuriation -> Property Registers; Standard Measures has no arrow
  out in the frame, but its Civilopedia page lists 2 "Leads To" techs (their cells lie further right) - **ok** -
  `Z4_tech_col46.png`, `Z4_hover_standard_measures.png`, `Z4_pedia_standard_measures.png`.
- Z5 - Agrimensor's School and Boundary Stone Field in a city's build list with their buttons, 280 hammers - shown:
  the Civilopedia page of Agrimensor's School (button, cost 280, +2 culture, obsolete with Cadastral Survey,
  replaced by the Cadastral Office); the build list itself was not reached (size-1 city; governor panel) - **owed**
  (page part ok) - `Z13_pedia_building_agrimensor.png`.
- Z6 - Cadastre of Orange: own button and help; its splash painted - shown: the splash (the marble land plans with two
  surveyors), the help panel over it "+1 happy, +4 gold, +3 culture, +2 Great Statesman ... +1 gold from Boundary Stone
  Field, Parcel Map Office ... Requires City Size of at least 5" - **ok** - `Z6_splash_cadastre_orange.png`.
- Z7 - a late dated wonder (Library of Congress): its splash plays - shown: the painted reading room (dome, galleries,
  readers at the round desk); the city-only research effect was not checked - **ok** (splash) -
  `Z7_splash_library_congress.png`, `Z13_pedia_wonder_library_congress.png`.
- Z9 - the capstone bonus once after a recalculation under rebuilt18 - shown by the city's numbers (scripted:
  Notary's Office, Cadastral Office, Parcel Map Office and the Land Registry Court put into the capital): Notary's
  Office gold 3 -> 4 with the capstone, Cadastral Office 4 -> 5, Parcel Map Office research 3 -> 4; after
  `recalculateModifiers()`: Notary's 4, Cadastral 5 - the +1 counted ONCE, not twice. (The recalculation took the
  Parcel Map Office out: with every technology granted it is obsolete - a test artefact.) The city screen shows the
  Land Registry Court line (+3 gold, +2 culture); the per-building lines were not brought on screen - **ok** (by the
  game's numbers) - `Z9_city_after_recalc2.png`, `Z9_city_buildings_after_recalc.png`.
- Z11 - Civics screen with a broad grant: the fullest categories fit; round-14 civics with painted emblems and
  readable names - shown: at 1024 x 768 C2C's civics screen is ONE scrolling list of categories (no columns), so
  nothing can overflow a column; round-14 rungs seen with their emblems (Race to the Moon, Moonshot Missions,
  Developmental State, Wellbeing Budget, Keepers of Memory ...). BUT four OLDER civics show a plain MAGENTA square
  (missing button file): Autonomous Swarms (`CIVIC_AUTONOMOUS_SWARMS`, button
  `art/Interface/buttons/civics/sparth/military_autonomous_swarms.dds`), Emulated Labor (`CIVIC_EMULATED_LABOR`,
  `.../workforce_emulated_labor.dds`), Habitat Autarky (`.../economy_habitat_autarky.dds`) and Ecosynthetic Farming -
  all from the August "civics-round" (core `CIV4CivicInfos.xml`), not round 14 - **ok** for round 14 / **fault**
  (older civics, magenta emblems) - `Z11_civics_screen.png`, `Z11_civics_scroll1.png` ... `_scroll6.png`.
  Foreign Affairs, Justice and Family were not scrolled to.
- Z13 - five Civilopedia pages: painted picture, history in full sentences, no raw key, no [LINK] / [COLOR] - shown:
  Centuriation (tech), Agrimensor's School (thread building), Library of Congress (dated wonder), Land Registry Court
  (capstone, "Requires Notary's Office (0/2 Total) in any city", "{Own 2 ... 2 ...}" in the Requires bar), Married
  Women's Property (civic) - all with pictures and full histories, no raw key, no markup. On the civic page the
  emblem overlaps "Requires: Family / Low Upkeep" and "Requires::" has a double colon - the SAME on the core civic
  Despotism, so core layout at 1024 x 768 - **ok** - `Z13_pedia_*.png`, `Z13_pedia_capstone.png`,
  `Z13_pedia_core_civic_compare.png` (`Z13_pedia_capstone_land_registry.png` = the ordinary Land Registry building).

## Block C - patch 13.1 (same run; the test game turned out to be an Ice Age (Deep Time) game)

- P2 - Alt+Ctrl+F near a coast: freeze / sea-ice plots MAGENTA, cyan only for kept plots, the legend says so; sea ice
  ragged, none beside land - shown: the World tab's link "[Show the forecast on the map (Alt+Ctrl+F)]" (a real click
  on it switched the overlay on); the legend message "Forecast overlay on: blue drowns, magenta freezes, green thaws or
  greens, yellow dries, cyan would drown but is kept as it is for a city - its doorstep or its land road"; blue and
  green plots near Rome's coast. The forecast was "The First Warmth" (a thaw), so NO magenta plot existed; at the far
  zoom (0.9) no overlay colours were drawn at all; sea ice not inspected (fog) - legend **ok** / magenta, far zoom and
  sea ice **unclear / owed** - `P2_after_link.png`, `P2_overlay_far.png`.
- P3 - the climate question at the start of a Deep Time game, three answers without scrolling - the question comes 2
  turns after activation; the game was brought to turn 1 (forced End Turn), then each turn opened the earlier rounds'
  era popups (Stellar spirit choice, an Atomic-era story) for the all-tech test player - **owed** - `P3_turn_after_end.png`,
  `P3_popup_turn1.png`, `P3_turn2.png` (still turn 1).
- P4 - Ohalo II page and splash: "Requires Ice Age world (all its cities have it)" in red - shown: on both the page
  and the splash help: "Requires an Ice Age world: a game whose map began at the last glacial maximum (a World age
  option of the C2C_Sol map)." and, in red, "Requires Ice Age world (all its cities have it)" (a city that holds the
  marker was not checked: whether the line is absent there is owed); the painted splash (huts by a lake) - **ok** -
  `P4_pedia_ohalo.png`, `P4_splash_ohalo.png`.
- P5 - World tab: heading "The climate in this game (dates of the game's calendar, not of real history)", the model
  line begins "Real history:" - shown: both as expected ("This world began in an Ice Age. Now: The Glacial Maximum
  (since the game date 200000 BC) / Real history: the Last Glacial Maximum, about 26,000 to 19,000 years ago; the
  sea ... / Forecast: The First Warmth, in 8 turns / This game's climate: not chosen yet (Living until then)"). BUT
  at 1024 x 768 the long "Real history: ..." line runs into the right column and is printed over its heading "Cold
  (rows of ice and tundra against the world's baseline) through the game" - both unreadable there; the title
  overlap of V3 is on this tab too - **fault** (overlap) - `P5_world_tab.png`.
- P6 - Shelf Plain page: rules first, readable in the box; Woolly Rhinoceros and Irish Elk without "Cannot enter Ice"
  - shown: Shelf Plain: the rules text first in the top box ("Shelf Plain is poor land (1 food, 0 production, 1
  commerce) ... becomes Plains for good"), the "Raw Yields" row below; both animals: no "Cannot Enter Ice" (they list
  Badland, Jagged, Desert, Dunes, Salt Flats (Marsh)), "Enters all cities peacefully" stays - **ok** -
  `P6_pedia_shelf_plain.png`, `P6_pedia_woolly_rhinoceros.png`, `P6_pedia_irish_elk.png`.
- P1 - land-road message - no scenario within ten minutes - **owed**.
- RUN r15pic_a ended 22:16 (then_finish; settings restored, saves 341 checked, 0 new).

## Run r15pic_b - 1920 x 1080 (the session's own screen size), 22:18-22:23

- RUN r15pic_b STARTED 22:18 (same launcher, 1920 x 1080, a fresh test game): wake accepted; front: Chrome in front
  before, game in front now True. Twelve ships set up as in run A (6 own incl. Alpha Centauri at stage 4, 6 of the
  rival, met).
- V13 (Block A) - the tab at 1024 x 768 and at the session's size: chart labels legible and apart (the clusters near
  3 and 11-12 o'clock), ring labels, "TRAPPIST-1, 40.7 ly" on the rim, cells cut only where the text is too wide,
  caption and card in their panels, at 1280 x 720 and wider the table right of the chart - shown at 1920 x 1080: wide
  layout (chart left, 806 px; table right; card / summary below the table), the screen title clear of the tabs, every
  label legible and apart, also with the Atlas ("TRAPPIST-1, 40.7 ly (7 planets)" on the rim, "Wolf 1061 (3
  planets)" a little left of its mark), the Alpha Centauri stage-4 card with the Atlas fits its box without a bar,
  caption inside. BUT star cells are cut although there is room: "Teegarden's Star, 12.5." and "Epsilon Eridani,
  10.5 ." end some 50 px before the Owner column, "> Alpha Centauri, 4.37." when selected, and "Daughter World of ."
  in Colony gives - the fit rule's width estimate is too large for this font size. At 1024 x 768 (run A): the title
  overlap of V3, the Atlas label placement of V12; star cells there are not cut ("Teegarden's Star, 12.5 ly"). Other
  sizes (1280 x 720, 1366 x 768, 2560 x 1440) not run - **fault** (cells cut early at 1920; plus V3 / V12 at 1024) /
  other sizes **owed** - `V13_tab_1920_twelve.png`, `V13_tab_1920_atlas_card.png`, `V14_tab_twelve_1024.png`.
- P3 second try (fresh game, no technologies granted): turn 0 -> 1 by a forced End Turn; turn 1 opened the research
  choice (a real click: Cave Dwelling) and then the Departure stories of the six scripted halls ("A seedship has left
  Rome, and the Wolf 1061 Departure Hall stands ..." with its painted picture), so turn 2 and the question were not
  reached in the budget - P3 stays **owed** - `P3_b_turn1.png`, `P3_b_turn2.png`. Seen on the way (not a step): the
  catch-up message "While no one kept the ledger, word came home: Alpha Centauri (daughter world)." and core lines
  "Seedship Gliese 1002 has been created in a far away land!" for the rival's script-made ships (harness artefacts).
- RUN r15pic_b ended 22:23 (then_finish; settings restored).

## RESTORED 22:25

Game closed (no Civ4BeyondSword.exe); `test_stage.py status` = no test install in place; `integrate.py check --deep
--dll rebuilt18` exit 0; `dllswap.py status` = rebuilt18 (sha1 436ee9b6258d); 0 `.pyc` under Assets\Python;
fingerprint against `R15\tools\_stageb\fp\after_r15.json`: 0 changed / 0 added / 0 removed of 10,274; Saves folder
manifest 351 = 351, none missing, none new (only `WorldBuilder\WBQuickSave` rewritten by the engine, as always);
HorizonsDev Hidden; C: 151 GB free. No other Civ4BeyondSword.exe appeared during the session. The foreground was
given back to the player's browser after each run (bench.py front mode). One stray empty file I created by a typo
(`Steam\sid_dummy`, 0 bytes, 21:42) was deleted at once.

## SUMMARY (looked at: every picture named above, each before its line)

| block | ok | fault | owed / unclear |
|---|---|---|---|
| A round 15 | 10: V1 V2 V5 V6 V7 V8 V9 V11 V14 V16 (parts) | 4: V3, V12, V13, V15 | V4 build list, V9 burst message, V11 approach + stage story, V13 other sizes, V16 world-news line (+ "nothing more" unclear), V10 V17 V18 V19 not in this session |
| B round 14 | 8: Z1 Z2 Z3 Z4 Z6 Z7 Z9 Z13 | 1: Z11 (four OLDER civics with magenta emblems; round 14's fine) | Z5 build list; Z11 Foreign Affairs / Justice / Family not scrolled to |
| C patch 13.1 | 2: P4 P6 | 1: P5 | P2 (legend ok; magenta, far zoom, sea ice unclear), P3, P1 |

Faults, one line each:
- V3: the History screen's title "A History of Rome" runs into the "Voyages" tab at 1024 x 768 (also on the World
  tab) - `V3_tab_empty_1024.png`.
- V12: with the Atlas, "Alpha Centauri (2 planets)" and "Wolf 1061 (3 planets)" are placed far from their stars at
  1024 x 768 - `V12_atlas_chart.png`.
- V13: at 1920 x 1080 star cells and "Colony gives" are cut although there is room ("Teegarden's Star, 12.5.") -
  `V13_tab_1920_twelve.png`.
- V15: the player's own dark colour (Rome purple, 114/0/124) is not lightened for text: "Roman" barely readable on
  the panel; own lines faint - `V14_tab_twelve_1024.png`, `V6_zoom_owner.png`.
- Z11 (not round 14): Autonomous Swarms, Emulated Labor, Habitat Autarky, Ecosynthetic Farming show magenta squares
  (missing `art/Interface/buttons/civics/sparth/*.dds`, the August civics round) - `Z11_civics_scroll1.png`,
  `Z11_civics_scroll2.png`, `Z11_civics_scroll3.png`, `Z11_civics_scroll4.png`.
- P5: on the World tab at 1024 x 768 the long "Real history: ..." line is printed over the right column's heading -
  `P5_world_tab.png`.

Look at these five first: `V3_tab_empty_1024.png`, `V12_atlas_chart.png`, `V14_tab_twelve_1024.png`,
`V13_tab_1920_twelve.png`, `P5_world_tab.png`.

## PATCH 15.1 LOOK (decision 27; r14-bench 2026-12-07 09:04-09:3x)

Two foreground runs on the live install (rounds 1-15, patches 13.1 + 15.1, rebuilt18), NEW Small C2C_Sol games,
player 0 human (Rome, COLOR_PLAYER_DARK_PURPLE): r15x_a at 1024 x 768 (09:06-09:15), r15x_b at 1920 x 1080
(09:16-09:22); launcher `R15\bench\gopic.ps1` (now with -Size). Screen time about 14 minutes. Set-up by script as in
the first session: Alpha Centauri for Rome, rival launches by the rule (`_pulse` of an AI with AI_PERIOD 1 for the
call): Korea (player 2, NOT met by Rome) and the Hittites (player 3, met), then the other stars to Rome and the
Vikings (met), ages varied, the Atlas, every technology for the civics screen. Every picture below looked at.

| step | 1024 x 768 | 1920 x 1080 | pictures |
|---|---|---|---|
| X1 title vs tabs | ok - set at the left (x 16-168), clear of "Voyages" (x 569) on every tab | ok - centred, about 400 px clear | `X4_one_ship_1024`, `X1_ledger_tab_1024`, `X5_world_tab_1024`, `X1_ledger_tab_1920`, `X2_X3_tab_twelve_atlas_1920` |
| X2 Atlas labels | ok - 5 "(N planets)" labels, each beside its own star; Alpha Centauri and Wolf 1061 keep their plain names (no free place); no two labels overlap | ok - 10 labels with counts, Alpha Centauri (2) and Wolf 1061 (3) right beside their stars; no overlap | `X2_X3_tab_twelve_atlas_1024`, `X2_zoom_chart_1024`, `X2_X3_tab_twelve_atlas_1920` |
| X3 table cells | ok - all 84 cells whole, "Daughter World of Alpha Centauri" whole | ok - all whole ("Teegarden's Star, 12.5 ly") | same |
| X4 dark own colour | ok - "Roman" in a light purple, readable; own lines and dots magenta, clearly visible | ok - same | `X4_one_ship_1024`, `X2_zoom_chart_1024`, `X4_one_ship_1920` |
| X5 World tab | ok - "Real history: ..." wrapped over 2 rows inside the left column | ok - inside the left column (wrapped although there was room: only "lower" on the second row - cosmetic) | `X5_world_tab_1024`, `X5_world_tab_1920` |
| X6 rival news | ok - unmet Korea's launch: no departure line (only the core's "Seedship Lalande 21185 has been created in a far away land!", which names no civilization); its row says "an unknown power"; met Hittites: "The Hittite Seedship Gliese 1061 has departed from Hattusas with 12 wardens ..." | ok - unmet: no line (same core line only); row "an unknown power"; the met line was sent (recorded to player 0) but had not yet scrolled into the frames | `X6_met_launch_1024`, `X6_met_launch_b_1024`, `X6_met_launch_c_1024`, `X6_unmet_launch_1920`, `X6_messages_1920_crop`, the two tab pictures |
| X7 civic buttons | ok - all eight painted, colours of their neighbours (`X7_eight_emblems_1024`); 16 scroll pages, 0 magenta pixels | ok - 13 pages to the end of the list, 0 magenta pixels; Autonomous Swarms, Habitat Autarky, Emulated Labor, Total Archive seen painted | `X7_civics_granted_1024`, `X7_civics_s01..s12_1024`, `X7_civics_h1..h4_1024`, `X7_eight_emblems_1024`, `X7_civics_1920`, `X7_civics_s01..s13_1920` |

Faults and observations:
- **Fault (new, from F3's narrower chart, 1920 only):** the caption under the chart no longer fits its 2-row box: the
  third row ("... its owner's colour.") is cut off and a small scroll bar appears - `X2_X3_tab_twelve_atlas_1920.png`
  (bottom left). At 1024 the caption runs the full width and fits.
- Observation (not an X step): a PLAIN label can still sit some 25-35 px from its star - "Teegarden's Star" at 1024
  (`X2_zoom_chart_1024.png`); readable, but a reader has to guess which "+" it names.
- Observation: without technologies the civics screen shows the red "not available" mark in place of every emblem
  (`X7_civics_1024.png`) - core behaviour; the X7 look was made after granting every technology.
- Z11 rest: Foreign Affairs (1024 `s11`) and the end of Justice (1024 `s12`) seen, painted; Family not brought on
  screen.

Ride-alongs: V4 / Z5 - the build list of a size-20 capital opened (a real click on the buildings category,
`Z5_city_build_list_b_1024.png`): the first page of buttons all painted, none magenta; the named round-14 / round-15
buildings were not located (with every technology granted Agrimensor's School is obsolete) - **owed**. V9 burst
message, V16 world-news line, P3 climate question, P2 magenta forecast plots - **not tried** (budget).
- Also seen: the caption cut is in `X4_one_ship_1920.png` too (with one ship), so it does not depend on the table.

RESTORED 09:24: both games closed (no Civ4BeyondSword.exe; none foreign seen); `test_stage.py status` = no test install
in place; `integrate.py check --deep --dll rebuilt18` exit 0; dllswap rebuilt18 (436ee9b6258d); 0 `.pyc` under
Assets\Python; fingerprint against `after_p151.json`: 0 changed / 0 added / 0 removed of 10,282; Saves 351 = manifest
(only the bench's WBQuickSave rewritten); HorizonsDev Hidden; PythonErr.log 0 bytes, no `Xml_MissingTypes.log`.
The game window was in front only during the two runs (bench front mode, Chrome before).

## OWED LOOK (2026-12-07, third foreground look, decision 30)

Runs: r15o_a 1920 x 1080 Small (11:29-11:48), r15o_b 1366 x 768 (11:51-11:55), r15o_c asked 1280 x 720 (11:56-11:58).
Engine rebuilt18. Every picture below was looked at. Nobody took the foreground back from the game window.

| step | result | pictures (content\r15\pictures) |
|---|---|---|
| P152 caption at 1920 | ok: wide layout. The caption sits under the chart in three rows, all readable, no scroll bar. Twelve-ship table, no cell cut. | P152_caption_tab_1920 |
| P152 at 1366 x 768 | ok, stacked layout. This is by design: WIDE = 1400, and the short-screen rule gives a 354 px chart at 768 high, so the wide layout never happens at 1366 x 768. The caption is one full-width row. The table is full width: 0 of 84 cells cut (the 11-of-84 estimate was for the wide layout, which does not occur here). | P152_caption_tab_1366 |
| P152 wide layout below 1400 (1280 x 720) | not seen. Asked for 1280 x 720, the game took a 1280 x 768 mode (ScreenResolution 1280 x 768) inside a 1600 x 900 window. The tab was drawn stacked in the top-left 1280 x 768. This is a bench limit, not a mod fault. `_layout(1280, 720)` = wide, chart 512, table 712 wide (code only). | P152_caption_tab_1280x768_in_1600x900 |
| Z11 Family category | ok: the "Family" header with Kin Band active (yellow); all rungs on X7_civics_s10_1920. Hovering Matrilineal Clans shows its help (+1 health, -5% food to grow) and Kin Band's line. | Z11_family_header_1920, Z11_family_hover_1920 |
| V4 / Z5 build list | ok: all buttons painted, help on hover. Round 14: Notary's Office, Cadastral Office, Land Registry, Land Consolidation Board. Round-14 wonder: Mouseion of Alexandria (World Wonder: 1 Left). Round 15: Flight Autonomy Testbed and Hypervelocity Dust Range (each "Required to Build Project ..."), Long Watch Receiver (National Wonder). Wait Calculation Bureau was not constructible in that city, so not seen (reason not examined). | Z5_V4_city_1920, Z5_V4_buildlist_1920, Z5_V4_wonderlist_1920, Z5_hover_notary/cadastral/land_registry/land_consolidation/mouseion/autonomy_testbed/dust_range/long_watch_receiver_1920 |
| V9 research jump | ok: "The news from the colonies brings 1 research towards Nomadism." appeared together with "Word from Alpha Centauri: our ship has arrived and its people have made landfall. The message crossed 4.37 light years to reach us." The lines appeared only after the open climate popup was answered. | V9_word_burst_f_1920 (V9_word_burst_1920 / _e: before) |
| V11 approach story | ok: Tau Ceti approach popup (painted picture, story text with scroll bar, three choices + Examine City). One choice shows a grey dot. The first scripted fire showed nothing because Tau Ceti was not yet at its approach; once staged there it showed. | V11_approach_story_1920, V11_approach_story_choices_1920 (V11_approach_none_1920 = the empty first try) |
| V16 rival world news | ok (met Hittites): "The Hittite Seedship Gliese 1061 has departed from Hattusas with 12 wardens ... 12.0 light-years away. It will not arrive for about 280 years." and "Word from Gliese 1061: the Hittite ship has arrived and its people have made landfall." The shot was taken after scroll-in. The Korean launch (not met) told nobody, as designed. | V16_hittite_news_c_1920 (_1920 / _b: natural-wonder popups on top) |
| P3 climate question | ok: painted picture, three answers without scrolling, hover help, answered by a real click, then the message "The world's climate in this game: Living." | P3_question_1920, P3_question_hover_1920, P3_turn2_b_1920 |
| P2 forecast overlay | partly: Alt+Ctrl+F legend message ("blue drowns, magenta freezes, green thaws or greens, yellow dries, cyan ... kept for a city"); 488 plots coloured at far zoom (forecast = thaw T1: green / blue). Magenta and sea-ice-plus not seen (needs a cold stage queued first); the fill is faint at far zoom. | P2_overlay_thaw_far_1920 (P2_overlay_thaw_splash_1920: tech splash on top) |
| P1 land-road message | not seen: no cheap stage. | - |
| SMOKE leftovers under 2 min | not attempted (time spent on the 1280 attempt). | - |

Findings (no fixes made):
- Possible fault, small: the climate question was shown a second time to the same human player after they answered. It said "Another player has already chosen the world's climate for this game: Living. Your answer does not change it." The wording is wrong when the chooser was the same player. The bench probably caused the double popup: I fired the trigger by script at turn 2 while the engine's own trigger was due. Suspect file: Assets\Python\Contrib\HzDeepTime.py (answer handler / the "already chosen" text). Worth one look to see whether two queued popups can happen in normal play.
- Cosmetic: the "Wolf 1061" star label runs about 2 px past the chart's right edge at 1366 and 1280 (HzVoyagesScreen.py label placement).

RESTORED 12:00: no Civ4BeyondSword.exe; all three runs ended with "settings restored"; `test_stage.py status` = no test install in place. `integrate.py check --deep --dll rebuilt18` exit 0; dllswap in use rebuilt18 (436ee9b6258d). 0 .pyc under Assets\Python. Fingerprint against `after_p152.json`: 0 changed / 0 added / 0 removed of 10,282. Saves 351 = manifest (only the bench's WBQuickSave rewritten). HorizonsDev Hidden. PythonErr.log 0 bytes, no Xml_MissingTypes.log. The same checks also passed between r15o_a and r15o_b.
