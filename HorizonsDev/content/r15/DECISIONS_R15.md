# Round 15 "The Long Voyages" - standing decisions (coordinator)

The only place where the coordinator answers questions. Newest at the end. `HZ` = `<mod>\HorizonsDev`,
`R15` = `HZ\content\r15`, `R14` = `HZ\content\r14`.

## 0. The order (2026-12-06 about 08:20 local)

The player was shown four choices for interstellar content (`R14\research\INTERSTELLAR_OPTIONS.md`, section 3:
finish the Voyage / the full programme / stars on the map / nothing more) and answered: **"Let's do the full
programme!"** That is Option A2: Option A1 (per-ship ledger, letters under way, arrivals, daughter colonies that
grow in stages and send back information at light speed, a screen) + rivals that launch too + 8-15 technologies
woven into the late tree + 10-20 buildings and wonders. The name "The Long Voyages", the round number and the
shape below are the coordinator's choices.

## 1. Shape

Round 15 is its OWN install unit, removable with one command, beside round 14 (decision 4 of round 14). Parts:

| part | what |
|---|---|
| I. The Ledger | a Python module of its own: one record per departed ship per player (star, distance, cruise speed from the ship's real study, launch turn, arrival turn, stage), kept in the save; seeded from the Departure Halls a game already has |
| II. The Road | letters while under way, per ship (the eight live worldship letters stay as they are) |
| III. Landfall and the Daughter Worlds | on arrival a marker for that star; the colony passes through stages (landfall, foothold, settlement, daughter society) on later timers; each stage sends back what physics allows - INFORMATION ONLY (research, culture, stories; never goods, people, gold shipments or units), and it arrives one light-travel time later |
| IV. The Screen | "Daughter Worlds": the near stars, the ships with their progress, the colonies' pages |
| V. Rivals | AI civilizations launch too, and their ships are in the ledger like the player's |
| VI. Technologies | 8-15, woven into the late tree (existing technologies must come to depend on them), on subjects the 36 live interstellar technologies do NOT cover |
| VII. Buildings, wonders, projects | 10-20 buildings and wonders (precursor missions and institutions where gaps exist, the home side of the programme), 1-2 projects (for example a laser-link campaign), plus the markers of part III |

## 2. Limits

1. No engine change, no map change, no new terrain; no unit except where part V needs one.
2. Nothing of round 15 unlocks before column 157 (the interstellar road of the live tree starts at 160; the
   player's save is at column 32, so the standing order "nothing before my current save" holds by a wide margin).
3. Works in a RUNNING game (ledger seeded from existing Departure Halls; tolerant of a save without a ledger and
   of its own removal) and in a new game.
4. Turn cost: all players together at most 20 ms per turn (round 11's ledger class); the screen costs nothing
   while closed.
5. AGENT_RULES_R15 rule 10: no older round's file is edited. Where the live Voyage destiny must change (the
   flat 40-turn "Word of Landfall" timer of round 8 becoming the first real arrival), the design must do it
   from round 15's own files in a way that removal undoes - or leave the rule alone and say why.
6. Pace is a design duty: these columns are the end of the game. The first arrival must come while the game
   is still being played, and the last stage of the nearest colony before a normal game ends. Real travel
   years are shown in the text; the mapping to turns is the design's, scaled by game speed.
7. Truth (rule 7): the status table in `R14\research\INTERSTELLAR_OPTIONS.md` section 4 and
   `anchors_interstellar.tsv` binds every text. Breakthrough Starshot and similar privately funded names are not
   used for new items.
8. Usage: one designer, then at most about a dozen agents in all (tools, authors, reviewers, painters, bench),
   re-using round 14's idle agents by name where they hold the context.

## 3. Order of work

Design (`r15-design`: guide version 0, content plan, tech plan checked by the weave checker, Python
specification, batch registry) -> coordinator accepts -> tools Stage A -> authors -> reviewers -> painters ->
Stage B (weave generation r15, assembly, sandbox proof) -> bench -> install -> catalogue, smoke steps, guide.
Stage B and the bench wait until round 14 is closed (its engine tests).

## 4. The design is ACCEPTED (2026-12-06 09:15)

`CONTENT_PLAN_R15.md`, `PYTHON_SPEC_R15.md`, the tables in `plan\` and `BATCHES_R15.tsv` are the plan: 9
technologies, 8 buildings, 2 National Wonders, 5 World Wonders, 1 team project, 48 stage markers, 54 events,
the Voyages tab, 2 Python files, batch codes LV LO LT LH LW LK LS LP LI. Column numbers are LIVE columns
(generation r14, 188 columns): the designer's correction to decision 2.2 stands - the road runs 167-185, nothing
of round 15 before column 171. The plan's five questions:

1. **A rival may win the Voyage**: cap 4 ships per AI team, humans first (15-turn lag), 12-turn gap, the
   reserve rule (an AI never takes a star if a human team could then no longer reach four). All constants in
   `HzVoyagesData.py`; the bench measures and may change them.
2. **Word of Landfall may follow The Fleet Is Away at once** when a real arrival's word is already in.
3. **Project Lyra is allowed** as a World Wonder name (a published study, like Project Daedalus and Project
   Hyperion). Texts name no person; the second interstellar object is written "2I" (its full designation
   carries a living person's name).
4. **Nine technologies.**
5. **Rivals pay the same citizens as a human, plus gold**; the bench sets the gold.

## 5. Who writes what (2026-12-06 09:15)

Authors write to `R15\staging\<code>\` (never `HZ\staging`), one generator `_work\gen_<code>.py` per batch,
by `AUTHOR_BRIEF_R15.md` (XML and events) or `PY_BRIEF_R15.md` (Python). Wave 1: `r14-tools` (Stage A: names
tool, validator and staging root for round 15, paper `R15_TOOLS.md`; then batch LK, the 48 markers, and the
technology XML skeleton of LT), `r15-py` (LV), `r15-xml` (LT texts, LH, LW), `r15-ev1` (LS, 36 star stories),
`r15-ev2` (LP, 18 stories). Wave 2 after LV reports: `r15-tab` (LO), three reviewers (Python; XML; events),
painters (LI). The Python interface the other batches rely on is PYTHON_SPEC sections 2, 5 and 8 (marker Types
`BUILDING_HZ_LV_<STAR>_S1..S4`, the story rule `hzVoyagesStory`): whoever must depart from it writes the change
into `R15\INTERFACE_CHANGES_R15.md` (one line, dated), and everyone reads that file before handing back.

## 6. Batch LS (36 star stories) is written; its reward forms (2026-12-06 09:30)

Accepted in form: "research" as a fixed research bonus on the star's Departure Hall (First Light) or settled
great scientists (A Voice from), "great people points" as settled great people (the event format has neither
a points tag nor a safe percent-of-technology gift). A ship caught up at activation skips its "Word from"
story - accepted. For the events reviewer to settle in numbers: everything one star's three stories can give
together must stay below that colony's standing stage-4 marker (plan section B) and inside the range of the
live worldship letters (batch AX); a bonus an event writes onto a building is lost by a recalculation (round 14
bench, T11 k) - prefer gifts that are not (settled specialists, culture, a happiness timer) where the choice is
free. Where the plan's anchors were wrong the fetched pages win (LS notes list ten).

## 7. Batch LV (the ledger) is written; wave 2 starts (2026-12-06 09:40)

`staging\LV` (HzVoyages.py 1,518 lines, 84 checks under python24) is accepted for review; its departures from
the specification (notes section 3) stand unless the reviewer finds a fault. Answers: a rival needs the ship's
citizens + 25 left in its city (a human 100) - kept, the bench judges; the rivals' gold price 100 percent of
the ship's cost - the bench sets it; a catch-up sends no messages to rivals - accepted. Wave 2: `r15-tab`
(LO, by spec section 9 and LV notes section 4), `r15-rev-py` (LV now, LO when written), `r15-rev-ev` (LS now,
LP when written); the XML reviewer when `r15-xml` reports (LK, LT, LH, LW); a painter on the art requests that
exist (LK stage buttons, LS star pictures, LH buttons), the rest as they are written. Brief for reviewers:
`REVIEW_BRIEF_R15.md`; for painters: `R14\ART_BRIEF_R14.md` with `r14` read as `r15` (modules
`HZ\art\icons_r15_<b>.py`, output `HZ\art\out\r15_<b>\`, new files only, no promote).

## 8. Batch LP (18 programme stories) is written (2026-12-06 09:45)

Accepted for review as staged: "The Faster Ship" (renamed from "The Wait Calculation", the technology's name);
stage stories also fire on later markers; The Last Ship's culture in the hall city; `RIVAL_PICK = False` stays
(A Rival Sail gives a happiness timer and names no rival - no change to batch LV for it). The reviewer
(`r15-rev-ev`) judges the anchors the pack already tells elsewhere and the Proxima flare wording.

## 9. Stage A tools and batch LK are accepted (2026-12-06 09:50)

`R15_TOOLS.md` section A stands (`prove_r15.py` PASS). Batch LK (48 markers): great-people points per stage
1 / 1 / 1 / 4 (a stage never takes a point away); the swap of a stage's marker is the Python's (no XML
mechanism); the eight rewritten star lines stand - the fetched pages win over the plan. Lalande 21185 and Wolf
1061 rest on the anchors table only: the XML reviewer fetches a page for both. Remove command of the round, for
Stage B: `integrate.py remove LV LO LT LH LW LK LS LP`.

## 10. Batches LT, LH, LW are written (2026-12-06 09:55)

Accepted for review. "Any city" means Earth and space cities alike (the late game's large cities are in
space). The Atlas of the Daughter Worlds keeps +8 percent culture and +1 happiness in every city unless the
reviewer finds it below the live team projects of round 8 on neighbouring columns - then it is raised to
their level, not above. Two technologies quote the same author: the reviewer replaces one quote. Splash movie
tags for World Wonders only - right. All of round 15's content is now WRITTEN except the tab (LO); XML
reviewer `r15-rev-xml`: LK, LT, LH, LW.

## 11. Batch LV is REVIEWED (2026-12-06 10:00)

`staging\LV\_work\review_LV.md`: 84 + 24 checks pass under python24; faults fixed (an AI taking a star a human
has in production, a reused player slot, remove-and-reinstall losing round 8's timer, lost research on a
failing call, a half-failed AI launch). The reserve rule keeps the largest single human team's need (as 4.1 is
written): humans race each other as well as the rivals, and the player's game has one human. The review's
8-step bench list is part of round 15's bench brief.

## 12. Batch LO (the Voyages tab) is written (2026-12-06 10:05)

Accepted for review (`r15-rev-py`): 67 checks under python24; rows as labels, the chart by right ascension and
true distance, calendar years for arrival turns with the real flight years on the card. The extra file
`Modules\Horizons\Horizons_LO_CIV4ArtDefines_Interface.xml` belongs to batch LO: the install tools carry it
(Stage B note). ALL of round 15's content is now written. The look of the tab is owed to the bench and to a
person's eyes (LO notes section 7).

## 13. Batches LS and LP are REVIEWED (2026-12-06 10:10)

`staging\LS\_work\review_LS.md`, `staging\LP\_work\review_LP.md`: texts corrected (facts, duplicates, a colony
on ground where the truth table allows none - now an orbital habitat), gifts unchanged and inside decision 6's
bound. CORRECTION to decision 6: gifts written by an EVENT are not lost by a recalculation - the engine stores
each event and re-applies it (CvCity.cpp 22454-22461, `c2cbuild16`); the loss of round 14's bench (T11 k) is of
values written by Python only.

## 14. First painting pass is done (2026-12-06 10:15)

`r14-art-t5` painted all seven batches (`HZ\art\icons_r15_<b>.py`, `HZ\art\out\r15_<b>\`; WEAK.md each): 8
stage buttons, 12 star pictures, 10 LH buttons, 9 technology icons, 5 wonders with splashes + the project
button, 6 LP pictures, the sky chart plate. Coordinator's look at the LT, LW, LS and LK sheets: the standard
of round 14. For the ONE fix pass after the XML review: the seedship stage buttons show a glowing reddish sky
(air) on S1-S3 and a seedling in the open - the truth rule allows no invented air: black star sky over bare
ground, the seedling under glass; plus the painter's own five weakest and every brief a reviewer changed.

## 15. Batch LO is REVIEWED (2026-12-06 10:20)

`staging\LO\_work\review_LO.md`: eight faults fixed (clicks lost because the exe cuts a widget name at its first
digit; two leaks about unmet powers; a missing key; the 1280 x 720 layout), 67 + 24 checks under python24.
Reviewed now: LV, LO, LS, LP. Open: the XML review (LK, LT, LH, LW), then the painter's fix pass, then Stage B.
The bench lists of `review_LV.md` (8 steps) and `review_LO.md` (8 steps; clicks on rows and stars first) go
into the bench brief.

## 16. ALL batches are reviewed; last changes before the freeze (2026-12-06 10:25)

The XML review (`review_LK / LT / LH / LW.md`) is accepted: star lines corrected (Wolf 1061, Luyten's Star,
TRAPPIST-1, "many generations"), quotes checked (one replaced), the Exo-Earth Imager's source named, the Atlas
project stays at +8 percent culture and +1 happiness. Two last changes: (a) the Atlas project DOES add the
planets to the tab - `r15-tab` implements it in batch LO; the sentence in the Atlas's Strategy text comes back
when that is done; (b) the painter's fix pass (decision 14 + the changed briefs). When both are in, the
coordinator writes "CONTENT FROZEN" here; Stage B may prepare everything else before that line but mirrors the
batches and promotes the art only after it.

## 17. CONTENT FROZEN (2026-12-06 10:25)

The nine batches under `R15\staging` and the pictures under `HZ\art\out\r15_<b>` (modules
`HZ\art\icons_r15_<b>.py`) are final for Stage B: the Atlas project's planets are in the tab (35 planets: 30
confirmed, 5 candidates; TRAPPIST-1 i dropped as too doubtful), the Atlas's Strategy text says so, the
painter's fix pass and the Luyten's Star repaint are in. From here a batch changes only by a decision in this
file. Stage B proper still waits for the line "the tools and the game are round 15's" (round 13's picture run
has the game; then round 14's engine tests).

## 18. The tools and the game are round 15's (2026-12-06 15:30)

Engine `rebuilt18` is installed (round 14 decision 45); round 13's patch 13.1 is installed by `r14-tools`
first (round 14 decision 46), and from the moment its Log says so the tools and the game are round 15's.
`STAGE_B_PREP.md` is accepted (26 of 26 in the sandbox; the REI block after the deeptime block is fine). Stage
B proper = its runbook S0-S8 with the game closed throughout, `<dll>` = rebuilt18, WITHOUT installing into the
live game: the live install waits for the bench (round 15 is tested on the test stage first, as round 14 was).
Then `r14-bench` runs round 15's bench by `BENCH_BRIEF_R15.md`.

## 19. Stage B is accepted; the bench starts (2026-12-06 16:10)

`INSTALL_R15.md`: patch 13.1 installed 15:50 (six files as approved; reference fingerprint
`content\r14\tools\_stageb\fp\after_patch_13_1.json`, engine rebuilt18), round 14 closed, Stage B S0-S7 all
passing: `final\` carries r15, the game holds rounds 1-14 + 13.1 and is safe to play. `r14-bench` owns the game
for `BENCH_BRIEF_R15.md` (U1-U10) on the test stage. The player confirmed this session's take-over of round 13
(round 14 decision 47).

## 20. The bench's verdict is accepted: INSTALL AFTER ONE FIX (2026-12-06 19:45)

`BENCH_R15.md` U1-U10 all pass (`r14-bench`, verdict 19:30). Rulings:

1. **Rival constants** in `staging\LV\Python\Contrib\HzVoyagesData.py` (data only, the one change the freeze of
   decision 17 is lifted for): **AI_POP_MARGIN 25 -> 3, AI_GOLD_PERCENT 100 -> 10**; AI_LAG 15, AI_GAP 12,
   AI_MAX_PER_TEAM 4, AI_RESERVE 1, AI_PERIOD 4 stay. Reason: with the staged values no rival launched in 95
   turns (U6). I weighed a larger margin (5-10) so that a launch does not empty a rival's best city, and chose
   the bench's values all the same: they are the only ones with evidence of at least one launch after the lag,
   the harm is bounded (at most four ships per team, twelve Normal turns apart, the city keeps 3 citizens and
   regrows), and what the rival gets back (hall, colony stages, bursts) is what the human gets. KNOWN LIMIT for
   the guide: the census behind these values is of rivals GRANTED the technologies in the player's save; a rival
   that reaches column 178 by itself has bigger cities, so it will launch sooner than that census says. Both
   numbers are plain constants at the top of `HzVoyagesData.py`.
2. `r14-tools`: change the two constants (and what the batch's tests and notes say about them), LV's checks
   green under python24, re-assemble (`final\`, verify, validate, the sandbox proof where the runbook asks for
   it), log in `INSTALL_R15.md`. No install yet.
3. **U11** (`r14-bench`, one run, about 35 minutes, test stage from the re-assembled `final\`): the new
   constants in a real run (margin and gold share were only computed in U6) and the four rival stories the
   bench could not see (Rival Sail, The Star Is Taken, The Orphan Ship, The Last Ship): each fires once, to the
   right player, with its gifts; event firings logged this time.
4. If U11 passes: the LIVE INSTALL (`INSTALL_R15.md` S8b / S8c, engine `rebuilt18`, game closed) by
   `r14-tools`, then a short live load proof by `r14-bench` (new game + a copy of the player's save).
5. Observations accepted as they are: stories one turn after their marker (trigger order); a marker waits in
   the old capital until the next pulse (values stay with the player); 54-165 ms on a launch or catch-up turn;
   a WorldBuilder hall without its ship leaves the star free.
6. OWED to a person's eyes stays owed (the list at the end of `BENCH_R15.md`); the foreground session for
   rounds 14 and 15 waits for the player's answer. Round 13's six pictures are allowed.

## 21. U11 passes; the LIVE INSTALL is ordered (2026-12-06 20:45)

`BENCH_R15.md` U11: with margin 3 and gold 10 % and no boost, two rivals launched by the rule (cities of 13 and
14 citizens, 7,920 and 9,240 gold paid, both cities left at 3 and back to 7 and 5 within about ten Snail turns,
then no further growth in the 36-45 Snail turns left = about seven Normal turns; cause not shown, noted for the
guide); the four rival stories fired once per eligible player and for nobody else, choice-1 gifts as the XML
says; choice 2 of each is owed to a person's click. No error. The constants stay as decision 20 set them.
`r14-tools` installs round 15 into the live game now (`INSTALL_R15.md` S8b / S8c, engine `rebuilt18`, the game
closed; a `Civ4BeyondSword.exe` that runs = wait, never close it). Then `r14-bench`: a short live load proof
(new game + a copy of the player's save, a few turns), and round 15 is closed by the coordinator.

## 22. ROUND 15 CLOSED (2026-12-06 21:05)

Installed 20:43 by `r14-tools` (`INSTALL_R15.md` section 7: 80 files added, 6 changed, `check --deep` exit 0,
reference fingerprint `tools\_stageb\fp\after_r15.json`). LIVE PROOF by `r14-bench` (end of `BENCH_R15.md`):
a new game loads clean with the modules, the pulse, the tab and the constants 3 / 10 in place; a fresh copy of
the player's save loads with nothing lost and plays 5 turns without an error; afterwards the game closed,
check exit 0, fingerprint 0 / 0 / 0, Saves folder 351. The catalogue is republished (same link as round 14,
version 1796619239-77de). The sandbox `tools\_stageb\sbx` (3 GB) is deleted. Open after the close: everything
a person's eyes must judge (`SMOKE_R15.md`; the foreground session for rounds 14 and 15 waits for the player's
answer), Word of Landfall for a computer team, the second choice of the four rival stories, and the player's
word on the rival constants.

## 23. The foreground picture session is allowed (2026-12-06 21:15)

Asked "May I run a foreground picture session that takes over the screen to check rounds 13, 14 and 15 in the
game?", the player answered "Sure!". ONE session, by `r14-bench`, now: round 15 first (`SMOKE_R15.md` V
steps), then round 14 (`R14\SMOKE_R14.md` Z steps), then patch 13.1 (P1-P6). About 90 minutes, 120 at most.
Pictures and findings into `R15\PICTURES_R15.md` + `R15\pictures\`; nothing is fixed in the session. This
permission is for this session only.

## 24. The picture session's faults: patch 15.1 (2026-12-06 22:35)

`PICTURES_R15.md` (89 pictures, 50 minutes, restored). I looked at the five named pictures: all six faults are
real. Patch 15.1 = Python and art only, no Type added or removed, no save change:

| # | fault | file (source of truth = its staging copy) | owner |
|---|---|---|---|
| F1 | V3: the History screen's title runs into the leftmost tab at 1024 x 768 now that there are four tabs | `HzHistory.py` (round 12) | `r15-tab` |
| F2 | V12: with the Atlas, long chart labels ("Alpha Centauri (2 planets)", "Wolf 1061 (3 planets)") land far from their stars | `HzVoyagesScreen.py` (LO) | `r15-tab` |
| F3 | V13: at 1920 x 1080 star and "Colony gives" cells are cut although there is room (width estimate) ; at 1024 "Daughter World of Alpha." | `HzVoyagesScreen.py` | `r15-tab` |
| F4 | V15: a dark own colour (Rome purple 114/0/124) is not lightened: owner text barely readable, own lines and dots faint on the dark plate | `HzVoyagesScreen.py` | `r15-tab` |
| F5 | P5: on the World tab at 1024 x 768 the "Real history: ..." line is printed over the right column | `HzDeepTime.py` (round 13) | `r15-tab` |
| F6 | V16: a rival's departure news goes to EVERY living player and names the civilization, also to those who have not met it (the tab hides it, the news tells it) - only teams that have met the launcher get the line | `HzVoyages.py` (LV) | `r15-tab` |
| F7 | Z11: four civics of the August civics round show magenta squares (button files missing: Autonomous Swarms, Emulated Labor, Habitat Autarky, Ecosynthetic Farming) | four painted buttons | `r14-art-t5` paints, `r14-tools` places |

Ruled fine as it is: an unmet rival's row shows the star, launch year and percent ("an unknown power") - that
a star is taken is world knowledge (one ship per star). The rule "no older round's file edited" (decision 1) is
lifted for F1 and F5: those ARE the older rounds' faults or follow from the fourth tab. `r14-tools` assembles
and installs patch 15.1 when the two authors have reported; the pictures of the fixes need a second short
foreground look, which I ask the player for.

## 25. Patch 15.1 is installed (2026-12-06 23:15)

`INSTALL_R15.md`: PATCH 15.1 INSTALLED 23:06 (4 Python files changed: `HzHistory.py`, `HzVoyagesScreen.py`,
`HzVoyages.py`, `HzDeepTime.py`; 8 civic buttons added by `tools\civic_buttons_p151.py`, which has `--check`
and `--undo` and belongs to no pack unit - the painter found eight missing buttons, not four; reference
fingerprint `tools\_stageb\fp\after_p151.json`). Accepted: the one-line addition of `hzvoyagesdata.py` to
`PACK_PY` in `tools\rehome_model.py` (every later assembly needs it), and `Assets\Config\init.xml` rewritten
with the same size (bytes inferred equal, not proven). `r14-bench` runs a background load proof ("PATCH 15.1
PROOF" in `BENCH_R15.md`). What only the screen can show (X1-X7 of `SMOKE_R15.md`) waits for the player's word
on a second, short foreground look.

## 26. Patch 15.1 proven in the background (2026-12-06 23:35)

"PATCH 15.1 PROOF" in `BENCH_R15.md`: B1 (new game, four tabs drawn), B2 (F1-F7 by code), B3 (a copy of the
player's save, 3 turns) pass; restored, fingerprint = `after_p151.json`. Known rest: by the module's estimate
some cells are cut at 1280 and 1366 wide. X1-X7 on the real screen wait for the player's answer.

## 27. Second foreground look allowed (2026-12-07)

The player answered "Sure!" to "May I run a second foreground session of about 15 minutes to look at the seven
fixes in the game?". This allows ONE session, for this purpose. `r14-bench` runs X1-X7 of `SMOKE_R15.md` at
1024 x 768 and 1920 x 1080, pictures into `pictures\`, findings into `PICTURES_R15.md` (section "PATCH 15.1
LOOK"). Cheap owed items may ride along only if they fit the same session (about 15 minutes of screen time,
25 at the very most): city build list in a larger city, research-jump message, a rival's world-news line,
climate question P3, magenta forecast plots P2. Restore: game closed, fingerprint = `after_p151.json`,
`check --deep --dll rebuilt18`, Saves 351. No further foreground session without a new yes.

## 28. Second look: X1-X7 pass; patch 15.2 ordered (2026-12-07 09:30)

"PATCH 15.1 LOOK" in `PICTURES_R15.md`: all seven fixes are seen and fine at 1024 x 768 and 1920 x 1080
(about 14 minutes of screen time, restored 09:24, fingerprint = `after_p151.json`). One new small fault, 1920
only: the chart's caption needs three rows since the chart went to 40 per cent, its box held two (last row
behind a scroll bar). Fixed by me in `staging\LO\Python\Contrib\HzVoyagesScreen.py` (`_layout`: wide layout
reserves three rows, `L["capH"]` = room under the chart, at most four rows; the caption call uses it).
`r14-tools` checks under python24, assembles and installs it as patch 15.2 (new reference fingerprint
`tools\_stageb\fp\after_p152.json`); `r14-bench` then proves it in the BACKGROUND only (new game, tab drawn,
no Python error). No third foreground session is asked for this: the box height is arithmetic.
Not faults: a plain star label 25-35 px from its star; red "not available" marks on civics without techs.
Still owed for a person's eyes: Family civics category, named round-14/15 buildings in a build list, V9, V16
world-news line, P3, P2 (see `SMOKE_R15.md`).

## 29. Patch 15.2 installed and proven in the background (2026-12-07 10:05)

`INSTALL_R15.md` section 9: PATCH 15.2 INSTALLED 09:45 (one live file, `HzVoyagesScreen.py` 566490cf -> 579e947e;
reference fingerprint `tools\_stageb\fp\after_p152.json`; `init.xml` bytes now proven equal). `BENCH_R15.md`
"PATCH 15.2 PROOF": new game at 1920 x 1080 in the background, wide layout, caption box 4 rows, no error;
restored 09:59. Owed to a person's eyes: the caption at 1920 (a background window gives a white frame), plus the
list in decision 28. Round 15 stays closed; nothing is running.

## 30. Foreground sessions need no asking any more; third look ordered (2026-12-07 10:15)

The player: "Sure you can run another session, you don't need my permission, if you do one while I'm using the
machine I'll just tell you to stop". Standing rule from now on (memory `foreground-sessions-standing-ok`):
foreground picture sessions of the bench game run without a question; they are announced in one line and stop at
once on the player's word. Unchanged: a running game that is not the bench's = wait; no clicks in other windows;
saves untouched; one agent owns the game.
`r14-bench` runs the third look now: everything still owed to eyes from rounds 13-15 ("OWED LOOK" in
`PICTURES_R15.md`), in sessions of at most about 25 minutes each.

## 31. Third look done; two small findings deferred (2026-12-07 12:10)

"OWED LOOK" in `PICTURES_R15.md` (three foreground runs, restored, fingerprint = `after_p152.json`): SEEN and
fine - the 15.2 caption at 1920 and 1366, the Family civics category, round-14/15 buildings + a round-14 wonder
in a build list with help, V9 research jump, V11 approach story, V16 rival news (departure and landfall), P3
climate question with a real click. Partly: P2 (488 plots at far zoom, thaw colours only).
Rulings:
- Climate question shown twice to the same player ("Another player has already chosen..."): NOT a fault of normal
  play. I read the trigger: `EVENTTRIGGER_HZ_DT_QUESTION` has bRecurring 0 and bGlobal 1 and `canAsk` refuses once
  answered, so the engine fires it once per game; the bench fired it by script on top. The wording for the same
  player (store who answered, stay silent for that player) goes into the next patch that touches `HzDeepTime.py`;
  no patch of its own.
- "Wolf 1061" label about 2 px past the chart's right edge at 1366 / 1280: cosmetic, same treatment
  (`HzVoyagesScreen.py`, next patch).
Still owed to eyes, accepted as owed: wide layout below 1400 px wide (needs a real 1280 x 720 display mode), P2
magenta plots and sea ice (needs a cold stage), P1 land-road message, Wait Calculation Bureau in a build list,
Word of Landfall for an AI team. Nothing is running. Round 15 stays closed.
