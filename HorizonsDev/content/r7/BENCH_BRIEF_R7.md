# Round 7 "Tapestry" - brief for the bench owner (the only agent that may start the game)

`<mod>` = `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos`,
`HZ` = `<mod>\HorizonsDev`.

You run round 7's tests in the REAL game, unattended, with the pack's harness. You are the bench owner: nobody else
starts the game, and you never run two games at once.

## Read first

1. `HZ\content\r7\AGENT_RULES_R7.md`.
2. `HZ\README.md`, section "Testing in the real game (`bench\`)" and the three bold warnings at its end.
3. `HZ\bench\SHOTS.md` (pictures from inside a run: `look / shot / pedia / city_screen`, what the game needs in order
   to draw frames) and `HZ\bench\ATLAS_TESTS.md` (how round 6 organised its game tests: scenario scripts in
   `HZ\bench\scenarios\`, `OK` / `FAIL` lines, stop patterns, the save probe on a COPY of the player's save, what
   went wrong and how it was fixed). Reuse those scenarios' helpers; do not reinvent them.
4. `HZ\tools\R6_TOOLS.md` (test stage) and `HZ\tools\R7_TOOLS.md` (what `tools\test_stage.py` can install for round 7).
5. The test lists you execute: `HZ\content\r7\ENGINE_FACTS_R7_TECH.md` Recommendations (d) T0-T8 and (e);
   `ENGINE_FACTS_R7_CIVIC.md` (d) G0-G11 and (e); `ENGINE_FACTS_R7_BONUS.md` (d) G1-G10 and (e);
   `HZ\staging\TX\_work\BENCH_TESTS_TX.md` (the Python author's tests: "The Old Books", the civics screens, the
   story pacer, later "The Prospectors").
6. `HZ\content\ROUND7_GUIDE.md` (what the round is) and `HZ\content\r7\TECH_PLAN_R7.tsv`.

## Safety rules (each one was learnt the hard way)

* Start the game ONLY through `HZ\bench\bench.py` / `ab.py` (they back up and restore the player's settings and
  check the save folder). NEVER use `/ALTROOT`. Never touch the player's saves: work on COPIES (ATLAS_TESTS.md says
  where round 6 kept its copy of the big save; make a fresh copy for anything that writes).
* If a run is interrupted or you kill it, run `python HZ\bench\bench.py finish` at once and wait for it. Start the
  next run only when `python HZ\bench\bench.py status` shows `'dirty': False`.
* Never change a file under `<mod>\Assets\Python` while the game runs. Never install or remove a test stage while
  the game runs.
* The game must NEVER be left with a test stage installed when you end your turn, unless your report says so in
  its first line. After every `test_stage.py remove` check that the game folder is back to its baseline
  (`python HZ\tools\fingerprint.py`; the engineer `r7-tools-int` documents the baseline in R7_TOOLS.md).
* A crash at game start with no log line means a damaged model file or an unknown type inside a tech
  prerequisite list (ENGINE_FACTS_R7_TECH trap 1): look at `Logs\Xml_MissingTypes.log` first.
* Pictures: the game draws frames only with the Windows session unlocked, the display awake and the game window in
  front. The player has allowed the harness to nudge the pointer to wake the display and to bring ITS OWN game
  window to the front for a picture run (`"ctl:wake=1" "ctl:front=1"`), and nothing more: no clicks or typing in
  any other window, no whole-screen capture (never `shotmethod ... scr`). If the session is locked
  (`python HZ\bench\deskstate.py`), skip the picture tests, say so, and go on with the others.
* Long waits: never wait for a completion notice. Start the job, then stay in a foreground loop (one command of at
  most 9 minutes, repeated) until its end marker appears.
* Timings mean something only back to back on a quiet PC (other compute jobs run here): alternate A / B / A / B.

## How to work

Work in STAGES. After each stage write the results into `HZ\bench\TAPESTRY_TESTS.md` (what ran, the exact command,
OK / FAIL counts, every FAIL explained: test fault or content fault, with the evidence path), send the coordinator
a short report, and END YOUR TURN. The coordinator answers with the next stage. If something looks dangerous for
the player's files, stop, remove the stage, report.

Scenario scripts go to `HZ\bench\scenarios\tapestry_*.py` (Python 2.4, the harness conventions). Every check prints
one line starting with `R7 OK` or `R7 FAIL`.

## Stage 1 - the probe (technologies and civics)

Install a test stage with batch TX (the generated module tech file + the core tech-file patch as one unit, the
placeholder tech texts, the Python patch and `HzTapestry.py`, the Old Books event) and the civics batches TV and TI,
then:

1. T1 load + new game (C2C_Sol, Duel): no message box; the logs the engine report names; counts of techs / civics /
   civic options; for EVERY technology (old and new) compare the engine's OR / AND prerequisite lists, grid cell,
   era and cost with the weave's own files (`HZ\content\r7\weave\grid_after.tsv`, `changes_existing.tsv`,
   `TECH_PLAN_R7.tsv`): dump them from the game (scenario) and diff offline - zero differences is the pass.
2. Reachability in the real engine: a script that, for one player, repeatedly gives itself every technology that
   `canResearch` allows right now until nothing is left - every enabled technology (965) must be reached, each new
   technology before the technologies that require it, each era's technologies only after that era's gateway.
3. T3 research by the real research code: `pushResearch` of late technologies queues the new prerequisites; several
   cheap technologies finish in one turn; a building of a staged batch can be built once its technology is known.
4. G0 / G1 / G3 civics: every player has a civic in the two new categories (the effect-free defaults); adopt each
   new civic by script, read the player totals, switch back, totals equal the start; anarchy and upkeep sane.
5. T2 / G2 on a COPY of the player's 2024 save: loads; new technologies not owned; the same owned-technology
   count, era and research as the round-6 baseline; every living player holds the defaults in the new civic
   categories; "The Old Books" fires for the human on the first turn - test both choices on two fresh copies: with
   "enter them in the records" count the technologies granted (to the human AND to each AI), time the grant, and
   confirm no splash screens and an empty `PythonErr.log`.
6. T6 save round trip (a save made with new technologies owned and new civics adopted loads again with the same
   state) and T7 late start.
7. T5 / G5 AI: 60 turns of AI play in a new game - every AI acquires new technologies, none sits without research,
   some AI adopts new civics, no AI flips civics every turn.
8. T4 / G4 pictures, if the session allows: the tech tree at 1600x900 - first column, an inserted column (new x =
   26, 60 and 103), an era border, the last column, the minimap - after scrolling through the whole tree
   `PythonErr.log` must be empty (the coordinator fixed an IndexError in `CvTechChooser.scroll()` on 2026-11-14:
   this is its test); a new technology's pedia page; the civics screen in both display types scrolled to the two new
   categories; the Foreign Advisor's "Info" tab.

Then remove the stage, verify the baseline, write the results, report, end your turn.

## Stage 2 - the whole round on the real install (written 2026-11-14 16:20; starts only on the coordinator's "go")

Before this stage the coordinator runs `python tools\assemble.py` and `python tools\integrate.py install` (the real
install of round 7: all 19 threads, TV TI, TR with models and font glyphs, ZA ZB ZC, TX, TY, the re-homes of
`content\r7\rehome_accepted.tsv`). You do NOT install or remove anything in this stage; if the game does not start,
report at once with the logs (the coordinator uninstalls). `python tools\integrate.py check` must be clean before
your first run and after your last.

Run, in this order (one game run per step where possible; every check prints `R7 OK` / `R7 FAIL`):

1. **Load and counts** (new game, C2C_Sol Duel): no message box; `Logs\Xml_MissingTypes.log`, `PythonErr.log`,
   `xml.log` clean; counts of technologies (965 enabled), buildings, civics, civic options, bonuses, event
   triggers and units equal the validator's totals for `final\` (`python tools\integrate.py check` prints them);
   the Stage 1 technology diff once more (zero differences). In the same run write the catalogue's help dump
   (`ctl:dump`, as rounds 3-6 did: README, section `catalog\`; the catalogue builder stops on a missing or stale row
   of `catalog\help_dump.tsv`) - it must now also cover the round's technologies, civics and map resources if the
   dump can give their help text; say what it covers.
2. **Every new building** (script, no pictures): for each `BUILDING_HZ_*` of round 7 give one city what the XML
   asks for (technology, required buildings, resources, terrain, population, map category - use the round-3 / 6
   scenario helpers that did this) and check `canConstruct`; build it; read the city's and the player's totals
   before and after and compare with the effect the XML states for the tags the helpers know; then the special
   cases: free buildings (The Universal Constructor: a Seed Factory in every colony on a body; Adams Power Plant:
   a Substation in every city of the continent), the five one-time population gates (`ConstructCondition`), the
   19 capstones (not buildable below their counts, buildable at them, on a Duel map), buildings that need a
   river, a coast or a resource in the city radius, obsolete technologies, replacement chains.
3. **Re-homes**: every row of `content\r7\rehome_accepted.tsv` - the game's value of the building's / unit's
   prerequisite technology and of the bonus's reveal and trade technology equals the table; one look (picture, if
   the session allows) at one re-homed core unit: formation and buttons (`content\r7\BENCH_ADDITIONS_TOOLS.md`).
4. **Map resources** (ENGINE_FACTS_R7_BONUS (d) G1-G10): placement counts of the 17 on new Sol maps (Duel and
   Standard, three seeds each) against the author's simulation in `staging\TR\notes_TR.md`, and no live resource
   losing copies against the same seeds without the round (the simulator's claim); G5 improvement merge entries
   (each chain stage accepts the resource, yields as written, the live improvements keep their
   `PropertyManipulators`: compare a plot's pollution source before / after); the resource buildings with the
   resource merely in the radius; G2 glyphs (pictures: city screen resource bar, a help line, the pedia resource
   list, at 1600x900 and at a low resolution); G4 model pictures: each of the 17 models on flat land, on a hill
   (cinchona, lapis lazuli, malachite), on the coast (the three sea resources), with and without its improvement,
   at default zoom and close - `resmgr.log` must name no failed load.
5. **Stories**: the pacer (`hzTapestryStoryTurn`) lets each of the 57 triggers through in its slot only; fire a
   sample of twelve (four per batch, spread over the eras) by script on a human seat: popup text complete, picture
   shown, each choice's effect applied once, `PythonErr.log` empty.
6. **Civics**: `AI_civicValue` of every new civic against its category's live civics for three AI leaders at
   three eras (table for the coordinator: a new civic the AI values at more than twice or less than half its
   neighbours is a finding); the civics screen and the Foreign Advisor with the icons (pictures). After Stage 1
   the two civics authors changed `iAnarchyLength` (only the two defaults are free now) and `iAIWeight` (early
   civics down, late ones up): repeat Stage 1's AI comparison (61 turns, same map and leaders, with against the
   `r7ai0` baseline) and report per AI player the revolutions, the changes undone within 5 turns, the TURNS SPENT
   IN ANARCHY with and without round 7, and which new civics each holds at turns 20 / 40 / 60; and the Industrial
   start once more (which civics the first revolution takes). The civics authors point out two limits of the
   Stage 1 measurement, to be lifted now: every AI in both AI games had ONE city (the weights and many of the
   engine's terms count per city), and the test empire with every technology owned no land unit of its era (the
   draft term then adds about 1,100 points to every Military civic): measure in GROWN empires (start the AI games
   with several cities per player, or measure after the expansion), and let each test empire build a land unit of
   its era before `AI_civicValue` is read; give the values for a 2-city, a 10-city and a 30-city empire.
7. **The player's save** (fresh COPIES of the 2024 save): first copy the Python author's NEW probe
   (`staging\TX\_work\bench\tapestry_probe.py` of 18:21) to `bench\scenarios` and run its new run S-d with a human
   seat (`"ctl:endturn=1"`; `staging\TX\_work\BENCH_TESTS_TX.md` section 2): since Stage 1 no AI player enters its
   Old Books before every human has answered - what must be seen: no GRANT line in the loaded turn, 0 announced
   technologies for the human's team before its own offer, then player 0's grant (all 127 gaps) first and the AI
   players after it. Then: loads; "The Old Books" and "The Prospectors" both offered
   once; with both accepted: technologies granted, resources placed (the 17 "wanted / placed" pairs), no splash
   screens, `PythonErr.log` empty; then 10 turns of autoplay: no error, the AI researches and builds new things;
   turn time against the round-6 baseline back to back (A / B / A / B) - the round must not cost more than a few
   percent.
8. **AI game**: 150 turns of AI play from a Classical start on Sol Standard: every AI owns new technologies and
   new buildings, some hold new civics and worked new resources; no AI stuck; logs clean.
9. **Pictures for the player** (if the session allows; last): the tech tree in four eras with the painted
   emblems, one new technology's pedia page with its quotation, three wonder splash screens, a city screen with new
   buildings, a guide page ("Tapestry 1"), the civics screen, the map with three resource models. Keep the files
   in `bench\out\` and list them in the results.

Write the results into `bench\TAPESTRY_TESTS.md` (Stage 2 section), report to `main` in at most 25 lines - FAILs
first, each as "test fault" or "content fault" with the evidence path and, for content faults, the batch that owns
it - and end your turn.
