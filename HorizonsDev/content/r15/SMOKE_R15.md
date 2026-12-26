# Round 15 "The Long Voyages" - smoke test for a HUMAN (r14-tools, 2026-12-06; marks updated from the bench's verdict)

Round 15 was installed on 2026-12-06 at 20:43 (`content\r15\INSTALL_R15.md` section 7). The
bench proved the mechanics without looking at the screen (`content\r15\BENCH_R15.md`: U1-U10 all PASS, verdict
2026-12-06 19:30, "INSTALL AFTER ONE FIX" = the rivals' constants of decision 20; U11, the new constants and the four
rival stories in a real run, follows). These steps cover what it could not see: its OWED list (end of the verdict).
Sources: the reviewers' bench lists (`staging\LV\_work\review_LV.md` "Bench list", `staging\LO\_work\review_LO.md`
"Bench list", `notes_LO.md` sections 7 and 9) and `CONTENT_PLAN_R15.md` section J "Only a person's eyes can judge".

One line per step: what to do -> what to expect. Report a step as `V<n> ok` or `V<n> <what you saw>`. Use a NEW test
game for Tiers 2 and 3 (WorldBuilder or the Python console may grant technologies and place buildings); never test on
the player's save itself. The History screen opens with Alt+Ctrl+H (`ROUND12_GUIDE.md` 97). Column numbers are those of
the tech screen (188 columns). Arrival turns are those of `plan\ships_r15.tsv` (columns `normal_news_*`, turns after
the launch at Normal speed).

Marks: **[bench: part, U<n>]** - the bench proved this by code in stage U<n> (what it measured is named); only the
look is left. **[eyes]** - the bench did not test it, or only a person can see it.

## Tier 1 - ten minutes (the player's game after the install, or a new one)

- V0 [bench: part, U3] The first load of the player's save after the install asks the recalculation question once ->
  answer it; it does not come again. Research, the research queue, buildings and civics are as before. (U3, on a copy:
  cities, 3,621 buildings, 210 technologies, civics, research and queue identical before and after the recalculation;
  it answered through the call the popup's Yes runs, so the popup itself is eyes.)
- V1 [bench: part, U2] Open the tech screen (F6), columns 171-184 -> nine new technologies with painted icons: Mission
  Autonomy (171), Delay-Tolerant Networking (172), Interstellar Dust Shielding and Local Interstellar Medium (173),
  Atmospheric Biosignatures (182), Exocartography (183), Wait Calculation, Deep-Space Parallax and Red Dwarf
  Habitability (184). No cell overlaps another, none is blank or shows a raw `TXT_KEY_`. (U2: 9 / 9 cells and
  prerequisites = plan, 1,485 / 1,485 technologies reachable; the drawing is eyes.)
- V2 [bench: part, U2] Hover Generation Ships, Embryo Colonization and Stellar Husbandry -> each now also needs its round-15
  technology (Interstellar Dust Shielding; Mission Autonomy; Red Dwarf Habitability and Wait Calculation), and the
  arrows into them end at a cell, none pointing backwards. (U2: all eight older technologies carry their new
  prerequisite.)
- V3 [bench: part, U1 U3 U7] Alt+Ctrl+H -> the History screen has a fourth tab "Voyages", left of "World". At 1024 x 768 a long book
  title may run into the centred screen title (`notes_LO.md` 7.1): look whether it does. With no ship launched the tab
  opens with its chart (the sky-chart plate, 12 stars) and no rows; no Python error window. (U1: the tab registered
  once; U3 / U7: opens with 0 rows, 32 widgets, 0.01-0.07 s, PythonErr.log empty; how it LOOKS is owed.)

## Tier 2 - thirty minutes (a NEW test game; grant technologies, place a Departure Hall)

- V4 [bench: part, U2] Grant Mission Autonomy and Delay-Tolerant Networking, open a city -> the Flight Autonomy Testbed
  and the Custody Relay Node with their painted buttons; the Long Watch Receiver (National Wonder) and Project Lyra
  (World Wonder) in the wonder list - Lyra only in a city with the Testbed, the Receiver only with the Custody Relay
  Node. Hover each -> readable effects, no raw text key. (U2: every item resolvable, every button file exists.)
- V5 [bench: part, U2] Complete Project Lyra (WorldBuilder or a hurry) -> its wonder movie shows its painted splash, not black or a
  default picture. Repeat with one more of the five World Wonders (e.g. the Exo-Earth Imager in a space city). (U2:
  the 5 movie defines resolve to existing files; the movies themselves are owed.)
- V6 [bench: part, U4] Launch the worldship of Alpha Centauri (the Departure Hall and Depart mission as before) ->
  Voyages tab: one row, the stage "under way" with a percent (a `%` in a label, `notes_LO.md` 7.3), and a line from
  Earth to the star on the chart in your colour. (U4: the real Depart mission launches; the next pulse writes the
  ledger entry with the Depart's turn.)
- V7 [bench: part, U4 U7] Click the star's name in that row, then the star on the chart -> each opens the star's card; a second
  click and [Close] close it (`review_LO.md` 1). (U7: the tab's input handler opened the right card for 12 / 12 rows
  and 12 / 12 star labels; a real MOUSE click is owed.)
- V8 [eyes] (not tested by the bench) Hover a "Colony gives" cell -> the marker's building help appears; click it -> the Civilopedia opens on
  that marker; back in the History screen the Voyages tab is still there (`review_LO.md` 2).
- V9 [bench: part, U4] Play on (Ultrafast is quickest) to the news turns. At Normal they come 26 / 34 / 46 / 61 turns
  after the launch for Alpha Centauri -> on each: one message naming the star and its light years, a research burst
  message, at landfall a feast in the capital; the capital holds exactly ONE marker of that colony (Landfall, then
  Foothold, Settlement, Daughter World), with its painted button. (U4: every news turn = `ships_r15.tsv` for four
  ships, one marker per colony at any time, values = plan for all 48, bursts exact, x 1.5 with the Receiver, the feast;
  how the messages read on screen is owed.)
- V10 [bench: part, U4 U7] Move the Palace between two stages -> within 4 turns the marker stands once, in the new
  capital (`review_LV.md` 6); until then it waits in the old one and its values stay yours (U4, U7: never two copies).
- V11 [bench: part, U4] The events: "First Light of Alpha Centauri" near the end of the flight, "Word from Alpha
  Centauri" ONE TURN AFTER the landfall marker (known: the stories are tested before the pulse places it; accepted,
  decision 20.5) -> the painted event picture shows (not a blank frame), the text is whole, one choice costs nothing.
  (U4: 26 of 54 stories fired, each once; the popups as the player sees them are owed.)
- V12 [bench: part, U4 U7] Complete the Atlas of the Daughter Worlds (project, Exocartography) -> every star's card lists
  its planets, one line each, candidates in grey (`notes_LO.md` 9): Alpha Centauri 2 confirmed + 2 candidates,
  TRAPPIST-1 7, Tau Ceti none named. Chart labels gain "(N planets)" where room allows. (U4: the planet blocks as
  listed; the grey lines and the labels are owed.)

## Tier 3 - looks at several screen sizes, and the judgment calls (an hour; a late test game)

- V13 [eyes] The tab at 1024 x 768, 1280 x 720, 1366 x 768, 1920 x 1080 and 2560 x 1440 (`review_LO.md` 3,
  `notes_LO.md` 7.1-7.2) -> chart labels legible and not on one another, above all the two clusters (Epsilon Eridani /
  Gliese 1061 / Teegarden's Star near 3 o'clock; Lalande 21185 / Ross 128 near 11-12), the ring labels next to Luyten's
  Star and "TRAPPIST-1, 40.7 ly" on the rim; table cells cut only where the text really is too wide; the caption and
  the card inside their panels; at 1280 x 720 and wider, the table to the right of the chart.
- V14 [bench: part, U7] With twelve ships (grant the halls in WorldBuilder) -> all twelve rows fit above the bottom at
  1024 x 768 (U7: table bottom at y 716 of 768, nothing cut);
  the card of a stage-4 colony and TRAPPIST-1's card after the Atlas are longer than their box: does the box scroll
  (UNVERIFIED, `notes_LO.md` 7.4 and 9 a; U7's text estimate: at most 16 of 18 lines, TRAPPIST-1, so none should
  overflow)? Grey candidate lines readable on the panel (9 c).
- V15 [eyes] Colours -> every player's line and dot visible on the dark plate (a very dark player colour is lightened
  for text only, so its LINE may be hard to see); the red-dwarf marks readable; the plate under the lines, never
  hiding them (`notes_LO.md` 7.5, 7.7).
- V16 [bench: part, U6 U11] A rival launches (an AI that has held Embryo Colonization for 15 Normal turns,
  with a city of 13 or more for the cheapest seedship - Lalande's 10 citizens + AI_POP_MARGIN 3 - and gold of a tenth
  of the ship's production cost, AI_GOLD_PERCENT 10; decision 20) -> a world news line; in the tab a met rival's row and card show the star and launch, an unmet one's say "an unknown power"
  and nothing more (`review_LO.md` 4). Over a long game: do rival launches read as a RACE or as NOISE (plan J)? (U6:
  lag, gap, the cap of four, the reserve, a human's queued ship never taken, the news lines - all by code; with the
  first constants no rival launched in 95 turns, hence decision 20. U11, with them and no boost: two rivals launched,
  from cities of 13 and 14 citizens, left at 3, back to 7 and 5 within about ten Snail turns, then no further growth
  in the rest of the run; the four rival stories fired once per eligible player with their first-choice gifts.)
  -> Also, when one of the four rival stories comes to YOU (A Rival Sail, The Star Is Taken, The Orphan Ship, The Last
  Ship): take the SECOND choice -> its gift arrives as the text says (owed: the AI always took the first). Word of
  Landfall for a computer team by the new rule is still untested.
- V17 [eyes] The wait (plan J): from a launch to Alpha Centauri's landfall is 26 turns at Normal -> does it feel
  like waiting for news, or like forgetting the ship? Does the tab's percent help?
- V18 [eyes] The tone of the 54 stories (plan J): read at least the three of one worldship star, the three of one
  seedship star, one stage story and two programme stories -> sober and concrete, each star's three on different
  subjects, no discovery invented, no life found (The Quiet Air).
- V19 [bench: part, U3 U7 U8] Open the tab with twelve ships -> no visible hitch (U7: 0.01-0.07 s); play 10 turns of
  the player's game -> End Turn feels as before (U3: 11.78 s with round 15 against 12.12 s without; U8: 3.2 ms a turn
  for 18 players and 12 ships, at most 10 ms with the stories; a launch turn up to 165 ms once).

What the bench proved and needs no eyes (U1-U10, all PASS): the load with no XML / Python / art error, the census
(nine technologies in their cells, the eight older ones with their new prerequisite, 63 buildings with 48 markers, the
project, 54 stories plus the pulse, every button file), the seeding of a running game (one catch-up message, round 8's
timer kept for a team that had The Fleet Is Away), the news turns, one marker per colony through a forced
recalculation, Word of Landfall by the new rule, the rivals' rule, the cost, the save that refuses to load without
round 15 and loads whole with it again, and the remove. Not yet tested: the four rival stories (Rival Sail, The Star Is
Taken, The Orphan Ship, The Last Ship) and Word of Landfall for a computer team - U11.

## Patch 15.1 - what the screen must show for the seven fixes (installed 2026-12-06 23:06)

Decision 24 of `DECISIONS_R15.md`. Look at each at **1024 x 768** and at **1920 x 1080**. Report as `X<n> ok` or
`X<n> <what you saw>`.

- X1 (F1, V3) Alt+Ctrl+H with all four tabs (Ledger, Book, World, Voyages) -> the title ("A History of ...") does not
  touch the leftmost tab: centred at 1920, at 1024 set at the left or cut with "..." - never under a tab.
- X2 (F2, V12) Voyages tab after the Atlas -> every label that carries "(N planets)" sits right beside its own star
  (Alpha Centauri, Wolf 1061 above all); a star with no free place beside it keeps its plain name. No two labels
  overlap.
- X3 (F3, V13) The table with twelve ships -> at 1920 x 1080 star names and "Colony gives" cells are whole; at 1024
  a cell is cut only where its text is really too wide, and never ends in "of ." ("Daughter World of Alpha." was
  the fault).
- X4 (F4, V15) A dark player colour (Rome, purple 114 / 0 / 124) -> the owner's name in the table is readable (a
  lighter purple), its line and dot on the chart clearly visible on the dark plate (a magenta-like colour).
- X5 (F5, P5) History screen, World tab -> the "Real history: ..." line stays in the left column, wrapped over two
  rows at 1024, and does not run into the right column.
- X6 (F6, V16) A rival you have NOT met launches a ship -> no departure message reaches you; its row in the Voyages
  tab says "an unknown power". A rival you HAVE met -> the line names it.
- X7 (F7, Z11) Civics screen (F3) -> Autonomous Swarms (Military), Emulated Labor (Workforce), Habitat Autarky
  (Economy), Ecosynthetic Farming (Agriculture), Ascendancy (Power), Adapted Lineages (Society), Total Archive
  (Education) and Closed Loop (Garbage) show painted emblems in the style of their neighbours, no magenta square.

## Round 13's patch 13.1 - six check pictures (installed 2026-12-06 15:39, never looked at)

Decision 38 a-h of `content\r13\DECISIONS_R13.md`; what each fix does: `staging\DT\_work\notes_DT.md` "Patch 13.1".
These can be done in the player's game (or a copy) NOW: the patch is live. The forecast overlay is Alt+Ctrl+F
(`ROUND13_GUIDE.md` 176). Report as `P<n> ok` or `P<n> <what you saw>`.

- P1 (a, land-road message) Found a city whose only land link to the mainland is a kept road (a plot the thaw would
  otherwise drown) -> at the START of your next turn the message "A land road to <city> is kept" is on screen and in
  the log, once; not during the founding / naming popup. A captured or razed city gets none.
- P2 (b, overlay; with g, h) Alt+Ctrl+F near a coast in a forecast -> plots that will freeze or gain sea ice are
  MAGENTA (no longer white): visible on ice and at far zoom; cyan plots are only those that "would drown but are kept as
  they are for a city"; the legend says so. Look at the sea ice itself: no sea ice on a water plot next to land ice
  or any land (an open lead shows the coast), and the sea-ice edge is ragged, not dead straight.
- P3 (c, the climate question) The question at the start of a Deep Time game -> all three answers visible without
  scrolling: "Living - the climate moves the land", "Gentle - epochs, but the land stays", "Still - nothing after the
  thaw"; the long explanation appears when you point at Living.
- P4 (d, Ohalo II) The Civilopedia page and the wonder splash of Ohalo II (or another Ice Age wonder) -> the line still
  says "Requires" in red without a city (the core engine writes it, not fixable in DT), but now reads "Requires Ice Age
  world (all its cities have it)"; inside a city that has the marker, the line is absent.
- P5 (e, World tab) Alt+Ctrl+H, World -> the list is headed "The climate in this game (dates of the game's calendar,
  not of real history)"; in a game that got Deep Time after it began, past epochs say "(before this game's climate was
  recorded)" with no date, not all at the load date; the model line begins "Real history:".
- P6 (f, Civilopedia) The Shelf Plain page -> its rules come first and are readable in the box (the "Raw Yields"
  row without icons is the core's, left); Woolly Rhinoceros and Irish Elk -> "Cannot enter Ice" no longer appears
  ("Enters all cities peacefully" stays: the core animal template).
