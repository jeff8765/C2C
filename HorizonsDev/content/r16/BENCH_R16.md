# Round 16 "Sunward" - bench record (bench owner `r16-look`, from 2026-12-08 01:5x)

Written as I go, per `R16\BENCH_BRIEF_R16.md`. Every run has a "RUN <name> STARTED" line and every stage-off a "RESTORED"
line. RESTORED is checked as `INSTALL_R16.md` section 5 says:
- no game process;
- `test_stage.py remove`, then `status` = "no test install in place";
- `integrate.py check --dll rebuilt18` exit 0 with no "!!!" (the "new 94, CHANGE 1" plan lines are expected until the live
  install);
- `fp16_live.py` = `after_p152.json`, 0 `.pyc`;
- no `horizons-sunward` line in `CvRandomEventInterface.py` / `init.xml`.

Tools are in `R16\bench\`:
- `gob.ps1`: the launcher. A NEW C2C_Sol game or a fresh save copy, with the interactive driver; `-Front 1` for picture
  sessions, else bgguard keeps the game window behind the player's windows.
- `r16_bench.py`: the driver. Command files run in the game; turn hooks.
- `cmds\`: the command files.
- `chk24.ps1`: a Python 2.4 syntax check in python24.dll.
- Run outputs go to `R16\bench\runs\`; game logs per run are in `HZ\bench\out\<run>\`.

The game's round-16 code is the REAL module (`HzSunward.py` from the stage); my commands only set up scenes (cities,
technologies, units with real build missions, turns by AI autoplay) and read state.

## Before (01:5x)

- No game process. `test_stage.py status`: no test install in place. `dllswap.py status`: rebuilt18. `integrate.py check
  --dll rebuilt18`: exit 0, "generation installed: r15; final/ carries: r15" (the round-16 lines of section 1 are the
  plan).
- `fp16_live.py w_before`: 0 changed / 0 added / 0 removed of 10,335, 0 `.pyc`.
- No `Xml_MissingTypes.log` in the Logs folder; `PythonErr.log` 0 bytes. C: 143 GB free.

## W1 - load proof / W2 - census

- RUN w2_base STARTED 01:39:20 (stage OFF: the reference dump of the two retuned entries and the three work units; NEW small C2C_Sol, player 0 human, background)
- w2_base DONE 01:44 (142 s). STAGE IN 01:46: `test_stage.py install --r16-unit` exit 0, 95 files (19 painted pictures, 1 generated art define, both sunward blocks patched); `status` complete 95; the 48 model files in the game = MF staging byte for byte (48 / 0 bad).
- RUN w12_stage STARTED 01:42:19 (stage ON; stale Xml_MissingTypes.log deleted first; NEW small C2C_Sol, background)
- w12_stage DONE 02:0x. Stage taken off for the second reference dump: `remove` 95 files, both mod files byte-identical to before; `status` = no test install in place.
- RUN w2_base2 STARTED 01:46:18 (stage OFF: dump2 - containers expanded, indices as Type names)
- w2_base2 DONE 02:1x. STAGE IN again 02:2x (install exit 0, status 95 present, both mod files as installed).

## W3 - the carriers / W4 - the mass gate

- RUN w34 STARTED 01:51:03 (stage ON; NEW Large C2C_Sol, player 0 human, background; turns only by AI autoplay of seat 0)
- w34 setup (turn 0): Rome (capital, Earth), every technology to column 177, docking bay; city A "Ostia" at (19,48), one plot
  outside the ring, founded BEFORE the berths; its nine plots watched every turn. 10 turns of AI autoplay of seat 0: the Sun
  found on turn 4 (109 plots, centre (11,48), ring 104 plots, scan 6,000 plots a turn), berths laid on turn 7: **94 places**
  (104 minus 3 beside Ostia minus 7 that already hold Asteroids); one message. `isAutomatedCanBuild` of both builds: 0
  after the first pulse (FIXLIST SW line 23, first half: PASS).

### W3 results (turn 10, real MISSION_BUILD / MISSION_MOVE_TO orders, `canStartMission` = the button)
- **Lay a Field legal on a berth and nowhere else** - PASS. Berth X (6,41): group 1 / visible 1 / plot 1. Bare ring plot
  (18,47) beside Ostia: 0/0/0. Sun plot: 0. A field: 0/0/0, and an order there anyway does nothing (unit kept). Berth Y
  (4,43) owned by player 1 (`setOwner`): 0 / visible 1 / plot 0 = **greyed**; owner back to -1 -> 1/1/1.
- **The Cohort consumed and read in the event** - PASS. Order on X: the Cohort is gone, the plot is FILMS_A variety 5 (the
  south-west octant, correct for dx -5 dy -7), one `unitBuildImprovement` event, `fieldLog` (10, 0, 5746, "unit"),
  stage 1 on turn 10; the capital gets FIRST_FIELD, STAGE_1, BEAM_R_B1.
- **A second Cohort on the same berth** - PASS: an idle Cohort beside the working one survives (plot units 2 -> 1), and so does
  an idle Rigger; the second one is then refused on the field. (My first reading "both died" came from a broken helper.)
  Not tested: two Cohorts in ONE selection group (CyUnit has no `joinGroup`).
- **Movement over the ring** - PASS: one step onto a berth, a field, a bare plot or Asteroids costs 1 move (100 of 2,400)
  for the Cohort, Belt Prospector, Orbital Assembly Swarm and Rigger, and 1 of 1 for the two ground units
  (UNIT_HZ_HABITAT_DEFENCE_CORPS, UNIT_PLANETARY_INFANTRY). All four work units have bIgnoreTerrainCost 1, and a ground
  unit with 1 move cannot show a cost above 1, so a feature cost would not show here; the source review (R3, iMovement 0)
  stands.
- **The Sun closed to ground units / open to Sun Scoop** - first half now: the UNVEILED Sun is already impassable terrain:
  both ground units are refused (they stay put), the Cohort and the Rigger enter. With the veil: W5.
- **A city on a berth, no city on a field** - PASS: `canFound` on field X 0, on berths 1. City B "Signia" founded on berth
  (7,53): the berth is cleared; the places by the module's recount rule 94 -> 93 (the record follows at its audit).
- **A field beside a city founded after the berths** (the player's own order, berth (6,52) beside Signia): legal; the engine
  writes FILMS_NEW, the module enters it in the ledger and leaves the look unchanged (`_setLook` refuses beside a city).
  Watched from then on with Signia's other eight plots.
- **A quarry on an improved Mercury plot** - PASS (FIXLIST MF line 27): (7,76) got IMPROVEMENT_MERCURY_SOLAR_ARRAY by 2
  Orbital Assembly Swarms (yields 0/44/38), then OPEN_QUARRY by 2 Riggers: CUT_A, the array stays, yields still 0/44/38;
  afterwards no build of the three work units is legal there; the build's help says so. Bare quarries: (9,78) Mercury by
  Belt Prospectors, (58,1) asteroid surface by Orbital Assembly Swarms. Ledger {3 quarries, turn 10}, income 3 a turn.
  Features carry no help text (empty `getHelp`); the pedia text is in place.

### W4 results
- **Cohort greyed at mass 0, with the right hover** - PASS: in the space cities Ostia / Signia: train 0, visible 1. Hover:
  "Requires Collector Feedstock" in red, then the full explanation (mass, berths, 12 mass at Normal, random events needed).
  Rome (Earth) does not show it at all (a space unit).
- **Appearing at once when the marker comes** - PASS: mass 0 -> 3 -> 6 -> 9 (turns 10-13, three quarries); at the start of
  turn 14 mass 12: FEED_LEDGER in Rome, FEEDSTOCK in every space city, the Cohort trainable - all in the same state.
- **Two Cohorts in one turn** - PASS: a third space city (Circeii, (25,52)), `giveMass(0, 1)` (the story path) 15 -> 27, a
  Cohort order with full production in each of the three cities, one turn: Ostia and Signia built one each, mass 27 - 24
  + 3 income = 6, the marker gone, Circeii's order dropped (its queue empty; its 6,000 hammers are not kept as progress -
  the engine's handling of an order that can no longer be trained, not round 16's).
- Under autoplay the AI moved my idle Cohorts into Ostia and laid no field with them (turns 10-16).
- W4 continued (45 turns of autoplay, turns 16-61): **quarries deepen** - income 3 -> 6 on turn 25 (age 15), 6 -> 9 on turn 55
  (age 45); the looks follow at the next quarry period: CUT_B on turn 28, CUT_C on turn 56, on all three plots - PASS.
  **The stock's cap** - PASS: 144 (12 fields x 12) reached on turn 43 and held for 18 turns while income went on.
- **AI autoplay of seat 0** (FIXLIST SW line 23, second half / R2 rest), 51 turns with 6 idle Cohorts, a Rigger, mass at the
  cap and the feed marker standing: **0 Cohorts trained, 0 fields, 0 quarries** by the AI. The idle Cohorts were moved into
  Ostia and stayed there.
- **Rule 11** - PASS: Ostia's nine plots (founded before the berths) and Signia's nine (founded after, incl. the player's own
  field beside it) never changed over 61 turns: 61 turn checks, 0 changes, through 6 audits, the stage-1 look pass and 45 turns
  of quarry looks.
- Times (FIXLIST SW line 22, Large map, 6,000 plots a scan turn): the world step 61 calls, at most 7.7 ms (the four scan
  turns included); the pulse at most 8.0 ms; the stories 314 calls, at most 2.6 ms. Well under the 20 ms of decision 2.6.
- Logs of w34: PythonErr.log 0 bytes; resmgr.log 351 lines, none naming round-16 art (all Earth units / animals:
  tiger_blink.dds, PlayerColor01.tga, empty "Scene file" names); no Xml_MissingTypes line written by any stage run (the
  only line, 01:48:09, is my own lookup of the Cohort in the stage-off run w2_base2).
- Clock times above corrected: w2_base 01:40-01:42, w12_stage 01:43-01:46, w2_base2 01:47-01:50, w34 01:52-02:5x.
- w34 DONE 02:30.

## W5 - the time lapse

- RUN w5 STARTED 02:30:01 - FOREGROUND picture session (the bench's own window only, no clicks elsewhere);
  stage ON; NEW Large C2C_Sol, player 0 human; turns by AI autoplay of seat 0.
- w5 (first try) ended 02:45 at turn 12: technologies granted to a HUMAN seat queued era popups and the
  natural-wonder discoveries (up to 46) in front of the map; `setPausedPopups(True)` stops new ones, not those already up.
  Three guarded OK clicks (click11.py, the bench window only) showed more behind. What it proved before that (kept): stage 1
  in one turn (1 write, news "Glitter ... 1 of the 97 places", FIRST_FIELD + GLITTER stories once, +600 research per point),
  BERTHS story on turn 8; the seedship's Depart mission refused (canStartMission 0) -> hall by changeHasBuilding.
- RUN w5b STARTED 02:45:15 - FOREGROUND, fresh Large game; popups paused from the first command and the
  technologies granted under AI autoplay (round 11's lesson).
- w5b ENDED 03:19 (turn 49). RUN w5v STARTED 03:19:16 - background Small game (bgguard), the victory rule witnessed by the team's victory countdown.

### W5 results (w5b: Large C2C_Sol 140x140, Sun 109 plots centre (11,48), 97 places; w5v: Small, victory rule)
Turns by AI autoplay of seat 0; technologies granted (1,485) under autoplay. Logs: `bench\out\w5b\w5.log` (one line a turn:
stage, looks written, news, stories, beam, research, industry, round-12 stages, round-15 ledger), `bench\out\w5v\v.log`.
- **Fields: by REAL Cohorts** (layTo: Cohort units ordered to the open berths with the real build mission) - 88 fields, 0 refused.
  Berths: 97 written on turns 5-7 (40 / 40 / 17 - the look budget of 40 a turn), BERTHS story turn 8.
- **Stages at their thresholds** (thresholds(97) = 1 / 15 / 39 / 68 / 88), each news the turn the threshold was reached, look
  drawn within the budget, story once (each trigger fired once, no event twice - 13 triggers, 13 events):
  | stage | fields | news turn | look done (lk) | writes a turn | story | beam points |
  | 1 Glitter | 1 | 9 | 10 | 1 | FIRST_FIELD + GLITTER t10 | 1 |
  | 2 Arcs | 15 | 11 | 12 | 14 / 14 | TENTH_FIELD + ARCS t12 | 16 (x1.10) |
  | 3 Rings | 39 | 13 | 14 | 24 / 38 | RINGS t14 | 48 (x1.25) |
  | 4 The Veil | 68 | 15 | 18 | 29 / 40 / 40 / 29 | VEIL t16 | 95 (x1.40) |
  | 5 The Swarm Entire | 88 | 41 | 44 | 20 / 40 / 40 / 29 | ENTIRE t42, KEYSTONE t43 | 132 (x1.50) |
  Also fired once: DIAL t22, SAILS t27, MIRRORS t27, SHADE t30. The 213 "writes" on turn 4 are my snapshot taking in the
  ring when the scan ended (plots new to the watch list), not module writes.
- **Dial, four uses in real yields** (stage 4, 95 points):
  - research (8/8): capital research 91 -> 34,348 (BEAM_R markers 57,000 flat), capital research modifier 37% -> 60% (+23% =
    95/4: the percentage);
  - industry (8/8): 23 units -> rectennas B1+B2+B4+B16 in BOTH space cities at once; Signia production 355 -> 2,207
    (modifier 99% -> 122%); back to 361 when the dial left industry;
  - sails (8/8, then 2/8): Luyten's Star flight (launched turn 21, T 29) credit 60 a turn (capped) then 23; T 29 -> 25
    (4 turns off, 14%, under the 40% cap); "arrived and made landfall" on turn 47 (was due turn 50); the Lalande 21185
    flight (no sails, T 20) landed on time (turn 21);
  - mirrors (8/8): 11 units = BEAM_M B1+B2+B8; round 12's V1 (Venus cooling crust, 44 plots) ran at 155% from its start
    (rows 5+10+40 in V1's bonus list, cap 400): 6.3 plots a turn, done in 6 turns (turn 29-35) instead of ~10 at 100%.
    M1/M2 had finished before (M2 on turn 28) - round 12 re-reads multipliers only on turns divisible by 10.
- **Forced recalculation changes nothing** - PASS: `recalculateModifiers()` (7.7 s) at dial [2,2,2,2]: markers, research
  7,003, both space cities' production, rectennas, beam all identical at once and one turn later.
- **Capital moved** - PASS: Palace Rome -> Ostia (turn 34); at the next pulse (turn 35) all 11 markers left Rome and stood in
  Ostia; Ostia research 6,863 with 15,600 from the beam; the Keystone later went to Ostia.
- **Keystone** - PASS: to player 0 on turn 42 (log "the Keystone goes to player 0 on turn 42 (88 of 97 places)", 91% >= 25%).
- **Victory only with both** - PASS, witnessed by the team's victory countdown (set to 0 only when the DLL's testVictory
  passes, CvGame.cpp 7455-7461): w5v Coordinator alone 2 turns -1, Keystone alone 2 turns -1, both -> 0 the next turn.
  w5b: Coordinator alone 6 turns (35-40) and Keystone alone 6 turns (42-47): no winner; both: countdown 0.
  **Both bench games are Mastery games** (VICTORY_TOTAL valid): C2C then clears every ordinary winner (CvGame.cpp 7485-7503),
  so the game does not end on the Swarm victory - engine rule, not round 16. Not seen: the game ending in a non-Mastery game.
- **Epilogue waits for both** - PASS at function level only (fake trigger data, NOT a real Mastery Epilogue event): turn 47,
  round 8's Coordinator record turn 36 (5 turns needed): with the Keystone `swarmEpilogue` True (round 8's own True);
  Keystone taken away for the call: False while round 8's own says True. (A first try on turn 41 passed a bare object
  instead of the argument list: both functions logged the AttributeError to PythonErr.log and answered False - my error.)
- **Pictures** (foreground, `bench\out\w5b\shots`): s1-s5 at zoom 0.45 on the Sun and close (0.3) at a field, s5b/s5c close
  on the Veil. The module drove every look. Limits: popups the autoplay queued (a Great Person, the "Ten Million souls"
  advisor, a round-15 story) cover the middle of s3-s5; eight guarded clicks in all (click11.py, the bench window only:
  3 in w5, 5 in w5b) closed era popups and the advisor but not the Great Person card. resmgr.log: 0 lines naming round-16 art after the pictures (18 KB, Earth units only).
- Times (49 turns, Large): world step max 33.1 ms, pulse max 33.6 ms, story max 3.2 ms, event 3.4 ms. The maxima are
  above decision 2.6's 20 ms; which turn was not recorded (STATS keeps count / total / max only) - suspected a turn after a
  stage step laid 14-29 fields at once, which no player can do; w34 (fields one or two a turn) never passed 8 ms.
  OPEN for W6+: log the per-turn world time.
- Not real paths (module path, said so): the round-15 Depart mission is refused on this seat (canStartMission 0 for the
  seedship in its own capital), so both flights came from their halls by changeHasBuilding; the Venus Sunshade
  (canConstruct 0) by changeHasBuilding + round 12's own onBuildingBuilt; the Coordinator / Keystone / Palace by
  changeHasBuilding.
- PythonErr.log: only the two lines from my bad Epilogue call. Xml_MissingTypes: nothing new.
- w5v ENDED 03:25 (turn 17).

RESTORED 2026-12-08 03:25 - no game process; `test_stage.py remove` (95 files, 1 empty art folder; init.xml and
CvRandomEventInterface.py byte-identical to before), `status` = "no test install in place"; `integrate.py check --dll rebuilt18`
exit 0, 0 "!!!" lines, {'same': 7729, 'CHANGE': 1, 'new': 94} as section 5 expects; `fp16_live.py after_w5` = after_p152
(0 changed / added / removed of 10,335), 0 .pyc; no "horizons-sunward" line in either file; DLL in use rebuilt18; bench
state not dirty (no `bench.py finish` needed); C: 143 GB free. W6-W11 on the next go.

## Second half (W6-W11, decision 21) - 2026-12-08

- START 03:35: no Civ4BeyondSword.exe; stage installed (`install --r16-unit`); C: 143 GB free.
- RUN w6a STARTED 03:35:10 - FOREGROUND picture session (the bench's own window only), NEW Large C2C_Sol at
  1920 x 1080, player 0 human; slow pace (two real fields a turn) with a per-turn cost log; stage pictures out of / in sight;
  the tab; the real Depart mission.
- RUN w6a ENDED 03:59 (DONE, game closed by the bench). RUN w6c STARTED 03:59:56 - FOREGROUND, NEW Large C2C_Sol at 1920 x 1080: BURST pace (each stage's fields in one turn), clean stage pictures, the tab, burst cost log.
- RUN w6c ENDED 04:07 (DONE; its stage frames show the round-15 colony-board popup set off by the Worldship Yard of my setup - not clean). RUN w6d STARTED 04:07:38 - FOREGROUND, NEW Large C2C_Sol at 1920 x 1080, no Yard, BURST pace with FEATURES_PER_TURN = 20 in memory, clean stage frames.
- RUN w6d ENDED 04:16 (DONE; FEATURES_PER_TURN 20 burst measured; its frames show the production-advisor popup of the capital's empty queue - not clean). RUN w6e STARTED 04:16:20 - FOREGROUND, as w6d plus a standing research order in the capital.
- RUN w6e ENDED 04:25 (DONE; the popup is `CvAdvisorUtils.cityAdvise` (player option Advisor popups), not the queue - frames not clean). RUN w6f STARTED 04:25:09 - FOREGROUND, as w6e with `CvAdvisorUtils.cityAdvise` replaced IN MEMORY by a no-op (no file changed).
- RUN w6f ENDED 04:41 (DONE; frames show round 16's own story popups for the human seat - SetPausedPopups does not hold them. Tool `bench\popfix.py3` answers them by real clicks). RUN w6g STARTED 04:41:32 - FOREGROUND, as w6f, every stage frame taken after the story popups are answered by clicks.
- RUN w6g ENDED 04:54 (DONE; stage 1 clean, stages 2-5 show the Complex Traits level-up list, which has no option bullet; popfix.py3 now picks its first row). RUN w6h STARTED 04:54:44 - FOREGROUND, as w6g.
- RUN w6h ENDED 05:21 (DONE). Clean stage frames: w6h `k1..k4_z045`, `k5c_z045` (stage 5 retaken after the last popups were answered and the log faded).

### W6 result (runs w6a, w6c-w6h; shots in `HZ\bench\out\<run>\shots`)

**Popups (decision 21 item 4).** `setPausedPopups(True)` and `clearQueuedPopups()` do NOT keep popups off the human seat. Five kinds sat over my earlier frames:
(1) the round-15 colony-board event, set off by the Worldship Yard of my setup (w6a, w6c);
(2) the core production advisor, `CvAdvisorUtils.cityAdvise` (player option Advisor popups), replaced IN MEMORY by a no-op from w6f on;
(3) round 16's own stories (BERTHS, stage stories, crews, Keystone), one popup each for the human seat;
(4) the Complex Traits level-up list;
(5) random events (volcano).
`bench\popfix.py3` answers (3)-(5) by real clicks: scroll, then the green option or the first row of a list.
The five clean stage frames are w6h `k1`-`k4` and `k5c`.
Story texts stay in the message log about a minute after being answered; k1-k4 show them over the upper Sun, k5c has none.
NOTE for eyes: in w6h the Keystone story line appears TWICE in the log (k5b). It may be my repeated clicks on a re-shown popup; not settled.

**Fog (decision 21 item 3, report only).**
w6h `k4` vs `k4seen` (Cohorts on every third ring place) vs `k4debug` (debug mode), all at stage 4; the same pairs exist for stage 2 (w6h) and every stage (w6a `cN` / `cNseen`).
- Out of sight, the Sun and the fields are drawn as the player LAST SAW them, under the fog tint: the Sun dull olive-brown, the fields grey-brown, the stage-5 lattice just visible.
- Plots inside a unit's sight are bright: the Sun's own plots stay dull unless a unit sees them (k4seen shows a bright rim and a dull centre).
- Debug mode draws everything bright. The bright picture run (`look\bench\m01_info.py`) switched debug mode on, which explains bright vs dull.
- So a player with fields but no unit near the Sun sees a dull olive Sun and grey fields. The stage looks are only seen at full colour with units at the Sun or in debug mode.
- The look DOES change under fog: the stage-5 lattice and the stage-4 bands show through the tint, because Civ4 does not keep a revealed copy of features.

**The tab at 1920 x 1080** (w6a, w6c, w6h; tabs 0 / 3 / 5):
- History opens in 26-79 ms; the Swarm page draws in 18-40 ms at 104 places.
- Every box fits: `HzSwStageText` grows from 3 to 4 rows at stage 5, no scroll bar, no cut text (`cut []` each time).
- Title "A History of Rome" clear of the five tabs; Swarm is the leftmost tab; the tab row sits above the page top.
- Chart: yellow disc (striped at stages 4 and 5), owner-colour squares (magenta = Rome), grey dots for open berths, dark crosses for places that are not free, key line under the chart.
- Chart vs map: north up. The 9 open berths are the chart's top row; on the map they are offsets (dx -3..5, dy +7) from the Sun centre (11, 48), the north row. The 7 crosses are (5,5), (5,6), (6,1) and (-7,-1), (-6,-2), (-6,-4), (-4,-6): upper right, right and lower left, as drawn. No city on the ring in this game (white frame not seen).

**Real clicks on all 8 [+] / [-]** (w6a, stage 5, dial 6/0/2/0; click11 in the bench window):
- First pass: nothing changed. The round-15 colony popup was open over the screen and swallowed the clicks (popscroll.png). That is core behaviour, not a tab fault.
- After answering it:
  - ResDown gave 5/1/2/0 (research to industry, BEAM_I_B4 appears);
  - IndDown gave 6/0/2/0;
  - SailUp 5/0/3/0; SailDown 6/0/2/0;
  - MirUp 5/0/2/1 (BEAM_M_B2); MirDown 6/0/2/0;
  - IndUp 5/1/2/0; ResUp 6/1/1/0.
- A second MirDown at 0/8 (dim) did nothing.
- Markers in the capital changed at once each time (read back after 2 s); the page redrew (afterclicks.png).

**Depart (decision 21 item 5).**
- Refused on the W5 bench seat because DV's `isPossible` needs the Worldship Yard in the unit owner's own city AND 100 citizens left after the 10 leave (`getPopulation() - 10 >= 100`); that capital had 30.
- Real flights (w6a): capital 115 + Yard.
  - Seedship Lalande 21185: `canStartMission` 1, population 115 -> 105, the unit gone, the ship in the ledger (T 20), landfall message.
  - Second ship, Luyten's Star: 125 -> 113, launched turn 55 with the dial at 8/8 sails. The sails cut the voyage from 29 turns to 21 (landed turn 76; replay "the Roman ship has arrived").

**Times (W9 part, slow pace, w6a, 2 fields a turn, FEATURES_PER_TURN 40)**, per-turn `bench\out\w6a\cost.log`:
- Plain turns: pulse 0.3-0.8 ms; audit turns (every 10th) 0.7-0.8 ms.
- Look turns after a stage change: 10.8 ms (stage 2, queue 14), 33.4 ms (stage 3, queue 38 in one turn), 24.0 / 18.4 / 24.5 ms (stage 4, queue 109 over 3 turns), 27.2 / 18.2 ms (stage 5).
- CAUSE of the 33 ms peak: the stage look rewrites up to FEATURES_PER_TURN features in one turn, about 0.5-0.85 ms per write plus about 7 ms of stage work on the first look turn. Neither fields laid nor the story are the cause.
- Laying a field costs about 1.3 ms in the build event (`event` column: 24 fields 32.5 ms, 29 fields 37.9-45.3 ms), paid during the player's turn, not in the pulse.
- RUN d8 STARTED 05:22:34 - BACKGROUND, NEW Large C2C_Sol (Mastery valid, events on): rivals (W8), cost log from turn 0 (W9), FEATURES_PER_TURN 12.
- RUN d8 ENDED 05:37 (DONE). RUN b13 STARTED 05:37:08 - FOREGROUND, NEW Large C2C_Sol at 1366 x 768 (Mastery valid): the tab at 0 / half / entire, FEATURES_PER_TURN 12 in a foreground burst, the Epilogue with an ACTIVE Coordinator before and after the Keystone.
- RUN b13 ENDED 05:45 (DONE). RUN e10 STARTED 05:45:33 - FOREGROUND, NEW Large C2C_Sol at 1024 x 768 with ini overrides VictoryConditions=111111111011111 (Mastery off) and GameOptions bit 18 = 1 (NO_EVENTS).
- RUN e10 ENDED 06:06: the game ENDED with the victory (see W10). The bench loop stops with the game, so I closed my own bench process (pid 39716) and ran `bench.py finish`: state clean. The guard restored 10 autosaves it had flagged; a check against the pre-run manifest shows 351 save files before and 351 after.

### W8 result (run d8, background, Large C2C_Sol, 10 majors, all at column 188 from turn 1, AIs +200,000 gold; `bench\out\d8\rival.log`, `gold.log`)

- **Lag and period.** Every AI knew Swarm Orchestration from turn 1 (`tk` 1). First fields: all 9 AIs on turn 16 (lag 15). Then turns 22, 28, 34, 40 (period 6). `fieldLog` shows (16, 1) ... (16, 9), (22, 1) ...
- **Payment.** 600 gold a field at Normal (`COHORT_COST` x 10 %). gold.log, turn 40: players 1 / 2 / 3 at -556 / -456 / -416 against their usual +69 / +124 / +216 income, i.e. about 600 to 630 each.
- **Total cap.** This map has 97 places (104 is the figure for other maps), so 45 % allows 43. With `AI_PERIOD` 1 in memory from turn 46 the AIs stayed at 43 for 8 turns (5,5,5,5,5,5,5,4,4).
- **Per-AI cap.** Tried with `AI_TOTAL_SHARE` 100 and `AI_MAX_SHARE` 7 in memory (= at most 6 of 97): every AI reached exactly 6 (total 54) and none went beyond in 4 turns. The cap holds AFTER the purchase. Defaults restored at turn 59.
- **Reserve for the human.** With the AIs at their cap, the human laid 34 fields: 88 of 97, stage 5 on turn 65.
- **Keystone.** To the human on turn 66 (34 of 97 = 35 %). No AI team ever held it (`keystone []` on every line, 0 AI teams in epi.log), including while nine AIs together held 54.
- **News.** 30 rival lines reached the human after contact, on turns 22 to 40, e.g. `(22, 0, 'The Viking have unfurled a collector field at the Sun.')`.
  FINDING (text, batch SW, `RIVAL_KEY` TXT_KEY_HZ_SW_RIVAL_FIELD with `getCivilizationAdjective`): it reads "The Viking have" / "The Roman have". It wants the plural name or the short description.
- **Recommendation.** Keep AI_LAG 15, AI_PERIOD 6, AI_GOLD_PERCENT 10, AI_MAX_SHARE 15, AI_TOTAL_SHARE 45. In 25 turns after the lag, nine AIs took 43 of 97 places; a human who starts later still has 54. Values tried in memory: AI_PERIOD 1; AI_TOTAL_SHARE 100 with AI_MAX_SHARE 7.
- **No AI knows the technology: zero calls.** Run ps1 (the player's save copy, 24 players, nobody near column 188), 10 turns:
  ``no active record || STATS {'world': [0, ...], 'story': [0, ...], 'event': [0, ...], 'pulse': [0, ...]}`` before and after (see W7).

### W9 result (cost; `cost.log` per turn in w6a, w6c-w6h, d8, b13)

**Limits held at the recommended value.**
- Sun search, scan turns (d8, Large, `SCAN_PER_TURN` 6000): 9.6 / 12.2 / 7.4 / 7.7 ms for 4 turns, all players' pulses included. SCAN_PER_TURN 6000 holds (limit 20 ms).
- Steady turns with all 10 players past the gate (d8, T > 20, no look work, not an audit turn): average 3.1 ms, so 0.3 ms a player. Maximum 11.5 ms on turns when all nine AIs bought a field.
- Audit turns: 2.2-4.0 ms.

**The 33 ms peak (decision 21 item 1), cause settled.**
- It comes from the stage looks: `setFeatureType` on up to `FEATURES_PER_TURN` plots in one turn.
- A write is expensive only when its plot is ON SCREEN (the engine rebuilds the visible plot). b13, same game, 12 writes a turn: 0.9 ms with the camera on Earth (T22), 5.7 ms with the camera on the Sun (T23). Background runs (d8) are cheap for the same reason.
- The first look turn after a stage change carries about 7 ms of stage work besides.
- Slow pace (w6a, 2 fields a turn, 40 a turn, camera on the Sun for pictures): peak 33.4 ms (stage 3, 38 writes).
- Burst (w6c: 40 a turn, each stage's fields laid in one turn): 13.0 / 27.9 / 30.2 / 22.7 / 32.7 / 26.9 ms on the look turns.
- Burst with 20 a turn (w6d, w6e, w6h, same pattern): look turns 10-19 ms. The worst was the first look turn of stage 5, which was also an audit turn: 17.8 / 21.9 / 21.1 ms.
- Burst with 12 a turn: look turns 0.6-2.0 ms off screen and 5.7 ms on screen (b13); 2.6-10.1 ms background (d8).
- The veil turn (limit 60 ms) is never near its limit.
- Laying a field costs about 1.3 ms in the build event, in the player's own turn (29 fields at once: 40-45 ms). That is unit actions, not the turn pulse.

**RECOMMENDED: FEATURES_PER_TURN 16.**
- The worst turn is estimated at about 7 ms of stage work plus 16 x 0.5 ms = 15 ms on screen.
- 12 was measured well under the limit; 20 was measured 2 ms over it.
- Stage 4 / 5 looks (109 plots) then take 7 turns instead of 3.
- SCAN_PER_TURN 6000 stays.
- Note: seeding the berths shares the same budget, so 97 berths need 7 turns at 16 (d8: 9 turns at 12).

**FINDING (batch SW, small) - stage thresholds during seeding.**
- While the berths are still being seeded (`sd` 0), the places count `n` is the number seeded so far.
- b13: 48 fields laid on turn 9 with 60 places seeded gave stage 4 on turn 10. The stage did not fall back when n reached 97.
- Real players cannot lay many fields in the 3-9 turns of seeding, so this needs eyes only if FEATURES_PER_TURN is lowered a lot.
- RUN f12 STARTED 06:07:00 - FOREGROUND, NEW Large C2C_Sol at 1024 x 768 (events on, Mastery valid): the tab at 0 / half / entire at 1024; the Epilogue with an ACTIVE Coordinator given AFTER seeding, before and after the Keystone; FEATURES_PER_TURN 16.
- RUN f12 ENDED 06:14 (DONE). RUN w7 STARTED 06:14:56 - background, NEW Large C2C_Sol: the W7 stand-in (Mirror Swarms and an AI Coordinator in place BEFORE the ledger activates).
- RUN w7 ENDED 06:35 - the game process ended when I stopped my own waiting shell (the launch was a child of it); `bench.py finish` clean. Lesson: launch in a call of its own. RUN w7b STARTED 06:35:38 - background, same plan.
- RUN w7b ENDED 06:48 (DONE). RUN g1 STARTED 06:48:15 - background, NEW Small C2C_Pangaea (no Sun).
- RUN g1 refused by the launcher (quoting of the Map key; nothing started). RUN g2 STARTED 06:58:31 - background, NEW Small C2C_Pangaea.
- RUN g2 ENDED 07:08 (DONE). RUN ps1 STARTED 07:08:16 - background, the player's save COPY `research\save_copy_r16\save_bc4580` WITH the stage, 10 turns.
- RUN ps1 ENDED 07:19 (DONE). Stage REMOVED 07:19 (`test_stage.py remove`: 95 files; status = no test install). RUN ps0 STARTED 07:19:33 - background, the same save copy WITHOUT the stage, 10 turns, back to back with ps1.
- RUN ps0 ENDED 07:28 (DONE). RUN s0 STARTED 07:28:54 - background, stage OFF, the stage game's save `research\save_copy_r16\w6a_stage_t78` (88 fields, a quarry, markers, Keystone).
- RUN s0: the load stopped after LOADFILE (process idle); I brought the bench window to the front 07:38 to see why (foreground, bench window only).
- RUN s0 ENDED 07:40: the load stopped at the engine dialog 'Unreadable Save Game!' (see W11); I closed my own bench process, `bench.py finish` clean. Stage INSTALLED again 07:40. RUN s1 STARTED 07:40:08 - background, stage ON, the same save; the record emptied in memory to see it rebuilt.
- RUN s1 ENDED 07:52 (DONE).

### W10 result

**NO_EVENTS, Mastery off (run e10, 1024 x 768, ini GameOptions bit 18 = 1, VictoryConditions=111111111011111).**
- e1 reads `NO_EVENTS 1; TOTAL valid 0; DYSON valid 1; record False`.
- The Swarm tab shows only the notice: "Random events are switched off in this game, so no swarm can be built around the Sun. The Dyson Swarm Coordinator carries the Swarm Keystone by itself." (`e10\shots\tabNE0_1024`, `tabNEk_1024`).
- **What I did instead of a built Coordinator.** A real order cannot finish: `canConstruct 0` even with tech 943, the Dyson Sphere and population 110. The order was queued and `setProductionProgress(80000)` set, but nothing completed in 2 turns. The likely cause is that the Coordinator also needs round 8's victory prerequisites, which a bench capital lacks. So on turn 11 I placed it with `changeHasBuilding` and dispatched the real BUG event: `handleEvent(("buildingBuilt", cap, iC, ...))`.
- **Result, turn 11.** Keystone 1 in the capital. Message: "No collector fields can be laid around a Sun in this game: our Dyson Swarm Coordinator carries the Swarm Keystone by itself."
- **Next turn.** The game ENDED: "bench has won a Dyson Swarm Victory!!!", then the end-of-game history screen (`e10\shots\ext_now.png`, `ext_after_ok.png`; on the sheet).

**Epilogue by the real hook in a Mastery game (run f12, events on, Mastery valid).**
- Coordinator ACTIVE (Dyson Sphere + population 110) from turn 9; no Keystone through turn 19: trigger fired 0 on every turn (epi.log T 9-16). Round 16's gate holds.
- Fields laid to 88: stage 5 on turn 19, Keystone on turn 20.
- The Coordinator was inactive on turns 18-22 because the bench capital starved below 100. Once it was active again (turn 23), the trigger fired on turn 24 and gave BUILDING_HZ_KEPT_SUN: `T 24 | trigger fired 1 | coordinator active 1 | keystone 1 | KEPT_SUN 1`.
- d8 showed the same thing on turn 80.

**FINDING (b13; not a fault, by design).**
- A Coordinator held BEFORE the ledger activates gets the Keystone at once (`rec["old"]`, the Landfall rule), with 0 fields.
- b13 gave one on turn 0: Keystone on turn 1, and the Epilogue fired on turn 6 with st 0.
- f12, given after activation: no Keystone until stage 5.

**A map without a Sun (run g2, Small C2C_Pangaea, techs to column 188).**
- `scan -2 sun 0 ring 0 places 0` from turn 1; no error in bench.log or PythonErr.
- Coordinator given on turn 6 → turn 7: Keystone 1 and the same "carries the Swarm Keystone by itself" message (`g.log`).

**Rigger under AI autoplay.** Cited from W4 (51 turns, 6 idle Cohorts, a Rigger, mass at the cap: 0 Cohorts, 0 fields, 0 quarries). Not rerun.

### W7 result

**Stand-in for the old game (run w7b).**
- **What I did instead.** A stage-off game past Swarm Orchestration with live Mirror Swarms would have needed an uninstall, a long game and a reinstall. Instead I set up the state the stage meets on loading such a save, before the ledger activated: AI player 1 holds an ACTIVE Coordinator, and Mirror Swarms sit next to the Sun.
- **The Coordinator part works.** The ledger activated on turn 1 with `old [1]`: AI team 1 got the Keystone on turn 1 and kept its Coordinator (w7.log T 1-11). The human got no Keystone.
- **The Mirror Swarm part was NOT done.** `plot.setImprovementType(IMPROVEMENT_HZ_MIRROR_SWARM)` (id 250, `canHaveImprovement` True, TERRAIN_INNER_SOLAR_SYSTEM) left the improvement at -1, both before and after activation. Berths were then seeded on 6 of those 12 free plots.
- **What the code says.** A place counts as free only if it has no feature, no improvement and `_free(p)` (HzSunward.py line 872). So the stage never lays a berth over an improvement. This is untested in game: owed to a person's save.

**The player's save copy (column 32), with and without the stage, back to back (ps1, then ps0; 24 players, 59 cities, 2134 units).**
- With the stage: `no active record`, all STATS counts 0 before and after 10 turns. The game was identical (same units, gold and score on every turn).
- Turn times for turns 1887-1895:
  - with the stage: 10.85 / 7.94 / 8.81 / 7.83 / 7.20 / 6.38 / 6.35 / 6.83 / 8.50 s (sum 70.7);
  - without: 10.75 / 7.95 / 8.97 / 7.56 / 7.18 / 6.31 / 6.45 / 6.88 / 7.99 s (sum 70.0, +0.9 %, noise).
- Peak private memory: 1617 MB with the stage, 1610 MB without.

### W11 result

**Stage OFF, load a save holding fields, a quarry and markers (run s0, `w6a_stage_t78`).**
- The game does NOT load. The engine stops on a modal dialog: `Unreadable Save Game!` / `Save format is not compatible due to missing class EVENTTRIGGER_HZ_SW_FIRST_FIELD`.
- I read the dialog with `wincap.py list` and the dialog's child window text, then closed my own process.
- So a game played with round 16 cannot continue after round 16 is removed, once a round-16 trigger is in the save. Round 8's victory could therefore not be tested on that save; round 8 itself stays unchanged when the stage is off (fingerprint below).
- This must be stated in INSTALL_R16's removal section (batch SW / the installer). The player starts a new game after the mod, so it does not block install.

**Stage ON again, the same save (run s1).** It loads. The report matches the save: `places 97 fields 88 open 9 quarries 1 stage 5 ... ks 53`.

**The record rebuilt (the record emptied in memory, since a stage-off re-save could not be made).**
- From turn 80: scan, then on turn 85 `places 97 fields 88 open 9 stage 5`. The Keystone was kept (`ks 80`) and there was no error.
- FINDING (batch SW, minor): the rebuilt ledger has owner -1 for all 88 fields (`counts ({-1: 88}, 88)`).
  - The human's own fields, beam, mass (34 → 0), dial (`[0, 0, 8, 0]` → `[8, 0, 0, 0]`) and the quarry (1 → 0) are lost.
  - Only a damaged record reaches this path. A rebuild could give each field to the owner of its plot, or to the Keystone holder.

**Stage OFF, a pre-round-16 save loads.** Run ps0 (the player's save copy) loaded and played 10 turns. The fingerprint is checked in RESTORED below.

**The bench seat's other notes for eyes.**
- the Keystone story line appears twice in the message log (w6h k5b);
- out of sight, the Sun and the fields are dull olive / grey under the fog (W6 fog);
- the rival news grammar (W8).

## VERDICT: INSTALL AFTER THESE FIXES

**Reasons.** Every W1-W11 mechanism I could drive works:
- stages, looks, tab, real clicks;
- rivals inside their caps, never the Keystone;
- Keystone rules for events on / NO_EVENTS / no Sun / an old Coordinator;
- the Epilogue only with the Keystone;
- the Dyson victory screen in a non-Mastery game;
- zero calls and no time or memory cost in the player's save.

**Fixes.**
1. `FEATURES_PER_TURN` 40 → **16**. 40 gives 33 ms turns (limit 20); 16 keeps a look turn at about 15 ms on screen.
2. The rival news text (TXT_KEY_HZ_SW_RIVAL_FIELD): "The Viking have unfurled ..." needs the civilization's plural or short name.
3. INSTALL_R16 must say that a save with round-16 content does not load after removal ("Unreadable Save Game! ... missing class EVENTTRIGGER_HZ_SW_FIRST_FIELD").

**Later (not blocking).** A rebuilt record should keep field owners (W11).

**Constants recommended.**
- FEATURES_PER_TURN 16 (tried 40, 20, 12);
- SCAN_PER_TURN 6000 (kept);
- AI_LAG 15, AI_PERIOD 6, AI_GOLD_PERCENT 10, AI_MAX_SHARE 15, AI_TOTAL_SHARE 45 (kept; tried AI_PERIOD 1, AI_TOTAL_SHARE 100 + AI_MAX_SHARE 7);
- KEYSTONE_FLOOR 25 (kept).

**Owed to a person's eyes.**
- the fog look of the swarm for a player with no unit near the Sun;
- the doubled Keystone message;
- Mirror Swarms from a real old save (W7);
- the striped Sun disc on the stage-5 tab chart (it reads as olive at small sizes);
- one real game's pacing of the rival news.

Contact sheet: `look\SHEET_BENCH_R16.png` (five clean stages at 0.45, close view, fog pair, victory screen, the tab at 1920 / 1366 / 1024).
- RESTORED 2026-12-08 07:54: no game running; `test_stage.py remove` (95 files) and status = no test install in place; `integrate.py check --dll rebuilt18` exit 0, 0 '!!!', {'same': 7729, 'CHANGE': 1, 'new': 94}; `fp16_live.py w11final` = after_p152 (0 changed / 0 added / 0 removed of 10335), 0 .pyc; no horizons-sunward line in CvRandomEventInterface.py or init.xml; dllswap in use: rebuilt18; bench state dirty false; C: 142 GB free.

## LIVE LOAD PROOF (2026-12-08, round 16 INSTALLED, decisions 22-24; reference after_r16)

- RUN lp1 STARTED 08:40:15 - FOREGROUND, NEW Large C2C_Sol at 1366 x 768 in the installed game (no test stage, no constant changed).
- RUN lp1 ENDED 08:59 (DONE). RUN lps STARTED 08:59:05 - background, the player's save COPY `research\save_copy_r16\save_bc4580` in the installed game, 3 turns.
- RUN lps ENDED 09:06 (DONE).

**Results** (runs lp1, foreground 1366 x 768, Large C2C_Sol, 10 majors; and lps; logs `bench\out\lp1`, `bench\out\lps`):
1. **PASS** before: no game; `test_stage.py status` = no test install in place; `integrate.py check --dll rebuilt18` exit 0, files 7824 {same 7824}, 0 '!!!'; `fp16_live.py lp_before` = after_r16 (0 / 0 / 0 of 10429), 0 .pyc; rebuilt18; 351 save files.
2. **PASS** logs at start: no log file with content written since the launch (08:40); PythonErr.log 0 bytes; no Traceback in bench.log. `Xml_MissingTypes.log` was NOT rewritten (dated 03:57 = no missing type this start); its two old lines are my own wrong lookups of 03:57 (BUILDING_HZ_SWARM_*), not round 16's.
3. **PASS** technologies: `techs 14850` for 10 majors to column 188, gate 1; constants as installed: `FEATURES_PER_TURN 16 SCAN 6000 AI (15, 6, 10, 15, 45)`.
4. **PASS** the five History tabs (Swarm, Voyages, World, Book, Ledger) drawn without error in 7-69 ms (`lp1\shots\t0_tab0..4`).
5. **PASS** scan 6000 / 12000 / 18000 / -1 (turns 1-4, pulse 8-10 ms); berths seeded 16 a turn (turns 5-10: `writes 16 {'BERTH': 16}`).
6. **PASS (X7)** 20 fields laid by real Cohorts on turn 6 during seeding (`laid (20, 0, 20)`, fieldLog `(6, 0, 5894, 'unit')`): stage stayed 0 on turns 6-10 (`sd 0`), stage 2 on turn 11 when seeding ended (`sd 1 n 97`).
7. **PASS / OVER** look turns with the camera on the Sun (pulse ms + round-16 story ms in the same turn):
   - stage 2: T11 16.0 + 2.7, T12 5.1 + 3.8;
   - stage 5 (60 fields laid on T20): T21 17.8 + 8.0, T23 19.1 + 5.6, and T22 26.4 + 5.7: the eight AI fields of that turn are written on top of the 16 budgeted writes (`writes 24`);
   - the AI purchase turn T16: 19.8 + 2.4 (8 writes).
   So the pulse alone stays under 20 ms except when AI purchases fall in a look turn, and the pulse plus story goes over 20 on the stage-5 look turns (22-27 ms, 32 ms on T22). A write cost about 1 ms on screen at 1366 x 768 here (world 15.0 ms for 16 writes).
8. **PASS (X6)** AI purchases on turns 16 and 22 (one field per AI, 8 AIs): news `(16, 0, 'Scandinavia has unfurled a collector field at the Sun.')`, `'Korea has unfurled ...'`.
9. **PASS (X9)** Keystone to the human on turn 21 (80 of 97); AIs read `'Rome holds the leading share of the swarm around the Sun and has set its Keystone.'`; the Swarm tab seen from seat 1 reads "The Swarm Keystone is held by Rome." (`lp1\shots\lpk_seat1`; own seat `lpk_own`).
10. **PASS** the player's save COPY in the installed game (run lps): loaded, 3 turns (1887-1890), no Traceback, `no active record || STATS` all 0 before and after.
11. **PASS** after: no game; `bench.py finish` done by the runs (state dirty false); PythonErr.log 0 bytes; 0 .pyc; `fp16_live.py lp_after` = after_r16 (0 / 0 / 0 of 10429); `integrate.py check` exit 0, 0 '!!!'; test stage none; rebuilt18; 351 save files (as before).

LIVE LOAD PROOF: PASS, with one number over target. Look turns at stage 5 cost 22-27 ms (pulse + story), or 32 ms when AI fields land in the same turn, against 20 ms. The coordinator decides whether the AI writes should share the 16 budget or FEATURES_PER_TURN should go lower; nothing was changed.
