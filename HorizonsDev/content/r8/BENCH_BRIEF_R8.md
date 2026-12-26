# Round 8 "Crescendo" - brief for the bench owner (the only agent that may start the game)

`<mod>` = `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos`,
`HZ` = `<mod>\HorizonsDev`.

You run round 8's tests in the REAL game, unattended, with the pack's harness. You are the bench owner: nobody else
starts the game, and you never run two games at once.

## Read first (only what your current stage needs)

1. `HZ\content\r8\AGENT_RULES_R8.md` and `HZ\content\r8\DECISIONS_R8.md` (how to report: no message to `main`,
   end your turn with a final text).
2. `HZ\README.md`, section "Testing in the real game (`bench\`)" and the bold warnings at its end.
3. `HZ\bench\SHOTS.md` (pictures), `HZ\bench\TAPESTRY_TESTS.md` (round 7's results: how its game tests were
   organised - scenario scripts in `HZ\bench\scenarios\`, `OK` / `FAIL` lines, the save probe on a COPY of the
   player's save, the helper tools in `HZ\bench\r7tools`, what went wrong and how it was fixed). Reuse; do not
   reinvent. The memory notes of earlier rounds that matter are folded into those files.
4. For Stage 0: `HZ\engine\NOTES_REBUILT7.md` (the two engine variants, their test lists, `dllswap.py`,
   `verify_dll.py` and its caution about the cached reference run).
5. For Stages 1-2: `HZ\content\ROUND8_GUIDE.md` (what the round is), `HZ\content\r8\INSTALL_CHECKLIST_R8.md`,
   `HZ\tools\R8_TOOLS.md` (the integration engineer `r8-tools-int` writes it: test stage, baseline, fingerprint),
   and the test lists: the "Recommendations" / test sections of `HZ\content\r8\ENGINE_FACTS_R8_ENDGAME.md`,
   `_FAITH.md`, `_SOCIETY.md`, `_UNITS.md`, `_WORLD.md`; `HZ\staging\DA\notes_DA.md` (the Python author's tests);
   each batch's `notes_<B>.md` has a short "for the bench" part where its author wanted something seen.

## Safety rules (each one was learnt the hard way)

* Start the game ONLY through `HZ\bench\bench.py` / `ab.py`. NEVER use `/ALTROOT`. Never touch the player's saves:
  work on COPIES (a fresh copy for anything that writes).
* If a run is interrupted or you kill it, run `python HZ\bench\bench.py finish` at once and wait for it. Start the
  next run only when `python HZ\bench\bench.py status` shows `'dirty': False`.
* Never change a file under `<mod>\Assets` while the game runs. Never install or remove a test stage or swap the
  engine while the game runs.
* **The engine.** The installed game DLL is `rebuilt6`. You may switch with `python HZ\engine\dllswap.py use
  <variant>` for a test and you ALWAYS switch back to `rebuilt6` before you end your turn, unless the coordinator
  told you to leave another variant in. Say in the first line of every report which variant is installed.
* The game must NEVER be left with a test stage installed when you end your turn, unless your report says so in
  its first line. After every removal check that the game folder is back to its baseline (`R8_TOOLS.md`).
* A crash at game start with no log line means a damaged model file or an unknown type inside a tech
  prerequisite list: look at `Logs\Xml_MissingTypes.log` first (and remember that this log can be stale).
* Pictures: the game draws frames only with the Windows session unlocked, the display awake and the game window in
  front. The player has allowed the harness to nudge the pointer to wake the display and to bring ITS OWN game
  window to the front for a picture run (`"ctl:wake=1" "ctl:front=1"`), and nothing more: no clicks or typing in
  any other window, no whole-screen capture. If the session is locked (`python HZ\bench\deskstate.py`), skip the
  picture tests, say so, and go on with the others.
* Long waits: never wait for a completion notice. Start the job, then stay in a foreground loop (one command of at
  most 9 minutes, repeated) until its end marker appears.
* Timings mean something only back to back (A / B / A / B). Painters are rendering on this PC today: say for each
  timing whether renders were running (`Get-Process python`), and repeat the ones that decide something when the
  machine is quiet.
* Do not conclude from input or windows that a person is at the PC. Do not ask the player anything.

## How to work

Work in STAGES. After each stage write the results into `HZ\bench\CRESCENDO_TESTS.md` (what ran, the exact
command, OK / FAIL counts, every FAIL explained as test fault or content fault with the evidence path and, for
content faults, the batch that owns it), and END YOUR TURN with a final text of at most 20 lines, FAILs first.
The coordinator answers with the next stage. If something looks dangerous for the player's files: stop, restore,
report. Scenario scripts go to `HZ\bench\scenarios\crescendo_*.py` (Python 2.4, the harness conventions); every
check prints one line starting with `R8 OK` or `R8 FAIL`. Helper tools of yours go to `HZ\bench\r8tools`.

## Stage 0 - engine and baselines, on today's game (round 7 installed, nothing of round 8)

1. **F0** (decides which engine variant is installed with round 8): are the font signs of the live religions and
   corporations visible today (city bar, religion advisor, a help line that names a religion and a corporation)?
   Pictures if the session allows; otherwise the script-side test of NOTES_REBUILT7. Then the same with
   `rebuilt7g`: visible and correct?
2. **The engine variants** `rebuilt7` (E1 + F1) and `rebuilt7g` (+ G1): the notes' test lists - E1 on a COPY of
   the player's save (with `rebuilt6`: the Dyson Swarm victory is OFF; with `rebuilt7`: ON, Mastery still ON, the
   ten old switches unchanged, the Dyson Swarm Coordinator buildable where its conditions hold, no victory
   declared in 10 turns of autoplay); F1 (food of a megacity: equal to `rebuilt6` below the old overflow point,
   sane above it); `verify_dll.py` for both variants on a save WRITTEN TODAY with the installed XML (the cached
   reference run is useless here - notes); where E1 legitimately changes the digests (one more valid victory),
   show that this is the only cause (compare with the Dyson Swarm victory switched off by script).
3. **Timing**: the player's turn on the save copy, `rebuilt6` against the variant you would install, A / B / A / B.
4. **Baselines for round 8** (dump files in `HZ\bench\out\r8base\`, made with `rebuilt6` and today's XML; Stage 2
   compares against them):
   a. **Trainable units**: one test empire with a coastal city that owns every building and resource; for every
      tech column c of the tree, give exactly the technologies with grid x <= c and write the list of units for
      which `canTrain` is true. (Round 8 adds upgrade edges; the engine hides a unit while ALL its upgrade targets
      are available - `HZ\content\r8\ENGINE_FACTS_R8_UNITS.md` 5.3 - so a live unit that disappears from a column
      where it was trainable is a content fault. This dump is the proof.)
   b. **Improvements**: on a copy of the player's save, the count of each improvement type on the player's plots
      now and after 20 turns of autoplay with the workers automated as they are (round 8 adds improvements that
      must never replace a live one that stands).
   c. **Turn time** of the save (three turns) and of a 60-turn AI game on Sol Standard from an Industrial start
      (same seed and leaders as round 7's `r7ai0` if it can be reused), with the civics each AI holds at turns 20 /
      40 / 60.
   d. **First-turn popups**: how many popups the human gets on the first turn after loading the save copy today.

## Stage 1 - the probe (starts on the coordinator's "go": needs the test stage of `r8-tools-int`)

A test stage with the tech unit (316 technologies), batch DA (Python, victories) with DV DG DC DK DF DS, and one
batch of every NEW kind (the engineer's stage list says which), stand-in art. The engine variant chosen in Stage 0.

1. **Load + new game** (C2C_Sol, Duel): no message box; logs clean; counts of every kind equal the validator's
   totals; for EVERY technology the engine's OR / AND lists, grid cell, era and cost against the weave's files
   (zero differences); reachability by `canResearch` (every enabled technology reached, each before the
   technologies that require it); the six religion leaves found their religions when researched and nothing
   requires them.
2. **Victories**: the four `VICTORY_HZ_*` exist, each with at least one threshold; a new game with every victory
   enabled runs 60 turns of AI play and NOBODY has won (a victory without a condition is won by everybody on turn
   11); the victory screen (picture if possible) lists the destinies with the patch and raises no error.
3. **Destinies by script** (one human seat, one AI seat): for each road give the stations their requirements and
   let the REAL Python grant the markers on its pulse (`notes_DA.md` says how to force a pulse): each marker is
   granted exactly once and only when its condition holds; the finale is not buildable before all stations and
   is buildable after; with the finale built: in a game WITHOUT Mastery the game ends with the right victory; in a
   game WITH Mastery it does not end, `CyTeam.getVictoryCountdown(v) >= 0`, the Epilogue fires once with its
   reward, a second finale of another road works the same way. Team game of two: both members get the markers.
4. **Great Filters**: the offer appears once; declined = nothing ever fires; accepted = each of the twelve crises
   fired by script does what its text says, prepared and unprepared; the pacing of `notes_DA.md`.
5. **The Assembly**: its wonder creates the vote source; the First Speaker election and the six Charter articles
   can be proposed and passed by script; the forced civic binds and ends as the text says; NPC players (barbarians,
   animals, natives) cause no error; no vote ends the game.
6. **New kinds, one each**: a unit of each new unit combat trains, moves, upgrades; a promotion line can be taken
   and a capstone's free tradition promotion arrives on a unit trained in its city; a new religion spreads and its
   buildings work; a corporation is founded, spreads, pays and costs what `ENGINE_FACTS_R8_FAITH.md` computes for
   a city of 20 and of 340 citizens; the Preparedness property rises and falls and shows its levels (P1-P10 of
   `_SOCIETY`); the three specialists can be assigned; each espionage mission can be executed once; a new
   improvement and route can be built by a worker; a project of batch JA completes.
7. **The player's save** (fresh COPIES): loads with every new kind present; every living player holds the default
   civic of the new category "Purpose"; nothing of round 8 is owned; "The Old Books", second volume, and the
   Filters offer appear once each (test both answers on two copies); with the books accepted: technologies
   granted to the human first, no splash screens, the six founding technologies NOT granted; first-turn popups
   against baseline d; 10 turns of autoplay: logs clean; turn time against baseline c.

Then remove the stage, restore the engine, verify the baseline, write the results, end your turn.

## Stage 2 - the whole round on the real install (starts on the coordinator's "go" after the install)

You do NOT install or remove anything in this stage; if the game does not start, report at once with the logs.

1. Load and counts as Stage 1.1 for the whole round; the catalogue's help dump (`ctl:dump`).
2. **Every new building** by script as round 7's Stage 2.2 (give a city what the XML asks for, `canConstruct`,
   build, compare the totals with the stated effect), with the special cases: the 20 capstones (counts, never
   obsolete, tradition promotion), marker and reward buildings (never buildable), space-only and Earth-only map
   categories, buildings on green Martian / lunar land (batch WT), culture buildings (batch WC).
3. **Every new unit**: trainable with its requirements, its upgrade targets valid; baseline a repeated - the
   difference list must contain only round-8 units (a live unit that vanished = content fault of the batch that
   added the edge); the 16 animals spawn on a new map within 150 turns and can be subdued; subdued animals build
   their buildings; the culture units of batch WC.
4. **Re-homes**: every accepted row has the game's value equal to the table.
5. **Automated workers** (batch WI): baseline b repeated with the round installed - no live improvement type
   lost a plot to a new improvement in 20 turns; the three routes are built only where they are better.
6. **Stories**: the pacer lets each story through in its slot only; a sample of sixteen fired on a human seat.
7. **Civics**: `AI_civicValue` of every new civic against its category's live civics (10-city and 30-city
   empires, three leaders, three eras); the AI game of baseline c repeated: revolutions, anarchy turns, civics
   held, and no AI stuck in the category "Purpose".
8. **The player's save** (fresh copies): as Stage 1.7 with the whole round; then 20 turns of autoplay; turn time
   A / B against baseline c (the round should cost no more than a few percent - say what it costs).
9. **AI game**: 200 turns from a Classical start on Sol Standard: every AI owns new technologies, buildings and
   units, some hold new religions and corporations; nobody stuck; logs clean; who founded the six new religions.
10. **Pictures for the player** (if the session allows; last): the tech tree in four eras, a destiny's concept
    page, the victory screen, three wonder splash screens, a unit and its promotion line, a new religion in a
    city, the civics screen at "Purpose", green Mars with an improvement. Keep them in `bench\out\` and list them.
