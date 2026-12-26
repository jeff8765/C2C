# Round 9 "Firmament" - brief for the bench owner (the only agent that may start the game)

`<mod>` = `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos`,
`HZ` = `<mod>\HorizonsDev`, `R9` = `HZ\content\r9`.

You run round 9's tests in the REAL game, unattended, with the pack's harness. You are the bench owner: nobody else
in this session starts the game, and two games never run at once.

## Read first (only what your current stage needs)

1. `R9\AGENT_RULES_R9.md` (its rule 2 is lifted FOR YOU as far as this brief says) and `R9\DECISIONS_R9.md` - all
   of it: the rulings of the round, and what each reviewer left "for the game test".
2. **`HZ\content\r8\BENCH_BRIEF_R8.md` sections "Safety rules" and "How to work": they apply word for word**, with
   these changes: the installed engine is `rebuilt7g` and stays (no engine swap in this round); results go to
   `HZ\bench\FIRMAMENT_TESTS.md`; scenario scripts are `HZ\bench\scenarios\firmament_*.py`; every check prints one
   line starting `R9 OK` or `R9 FAIL`; helper tools of yours go to `HZ\bench\r9tools`.
3. `HZ\README.md` "Testing in the real game", `HZ\bench\SHOTS.md`, `HZ\bench\CRESCENDO_TESTS.md` and
   `HZ\bench\TAPESTRY_TESTS.md` (how the last two rounds organised their runs, the save probe on a COPY of the
   player's save, what went wrong; `HZ\bench\r8tools` and `r7tools` - reuse, do not reinvent), and the memory notes
   `C:\Users\jeffr\.claude\projects\C--Program-Files--x86--Steam-steamapps-common-Sid-Meier-s-Civilization-IV-Beyond-the-Sword-Beyond-the-Sword-Mods-Caveman2Cosmos\memory\`
   `civ4-launch-and-altroot.md`, `bench-pictures.md`, `tapestry-bench-findings.md`, `c2c-megacity-engine-facts.md`,
   `orbitals-round.md` (round 3's megacity scenarios `orbitals_eras.py`, `orbitals_check.py`, `megacity_probe.py`).
4. `HZ\content\ROUND9_GUIDE.md` (what the round is), `HZ\tools\R9_TOOLS.md` (the test stage: the exact commands to
   put round 9 into the game and take it out again, the baseline check), the test lists: `R9\review\REVIEW_BR.md`
   section 8 (BR-G1 ... G7), `HZ\staging\BA\notes_BA.md` (P1 ... P10), `R9\review\REVIEW_BG.md` (the charter
   walk), and each review file's "must be seen in the game" lines.

## Extra safety rules of this round

* **Round 9 goes into the game only as a TEST STAGE** (`R9_TOOLS.md`): you install it before a stage's runs and
  remove it before you end your turn, and you prove after every removal that the game folder is back to the
  round-8 baseline. The first line of every report says "game = round 8 baseline, bench clean" (or what else).
  The real install is the coordinator's decision after your results.
* Another session of the player (`caveman2cosmos-a6`, round 8) still owes one 20-minute picture run and has
  promised to ask first. Before EVERY start: `python HZ\bench\bench.py status` must be clean and no
  `Civ4BeyondSword.exe` may be running (`tasklist`); if one is running that you did not start, do not touch it -
  wait in a foreground loop (up to 40 minutes), then go on; if it never ends, end your turn and say so.
* Disk: `df -h /c` before copying a save; below 5 GB free stop. Delete save copies when their result is recorded.

## Stages (after each: results into `FIRMAMENT_TESTS.md`, final text of at most 20 lines, FAILs first, END YOUR TURN)

**Stage 1 - it loads, and everything is what the files say.**
1. Test stage in; a new game on the Sol map starts: no XML message box, `PythonErr.log` empty, `xml.log` clean,
   `Xml_MissingTypes.log` (mind: it can be stale), `resmgr.log` against a round-8 baseline run (missing art).
   Counts in the engine = staged files (buildings by class, 14 + 4 resources, 11 improvements and their builds on
   the three space workers WITH round 3's four builds still there, the BA trigger, BK's pages).
2. Every one of the 374 buildings: buildable in a test city exactly where and when its XML says (category, terrain
   / feature / resource-in-vicinity gate, building needed in the city, technology), not elsewhere; its effects
   arrive (as round 7's Stage 2a did for 308 buildings - reuse that scenario's method). Charters: each population
   gate (more than 30; steps 40, 90, 160, 240), a step without its predecessor refused, a queued step dropped when
   the city shrinks, a finished one staying active; one city holding all eight lines. Trade goods of BI: maker ->
   resource -> user, and the user switching off when the resource goes. Partner bonuses, the ship production
   modifiers (decision 21), the Preparedness blocks, flammability given once.
3. The help-text dump of every round-9 item for the catalogue (as round 8's `dump8` run did).

**Stage 2 - the megacity, before and after.** A cislunar megacity of 340 citizens with EVERY live building an
orbital city can build, then the same with every round-9 building: food, production, research, gold, culture,
espionage, happiness, health, maintenance, defence, each before and after (guide 5's deciding test; the round's
own sums are in `python HZ\tools\slots_check_r9.py` section 5 - compare). The food ceiling before and after (it
may rise by 15 citizens at most). Round 3's era ceilings (`orbitals_eras.py`: end of Nanotech, end of Transhuman,
late Stellar, capstone) again with round 9, where happiness binds. The Academy line's per-citizen research
(REVIEW_BG point 2). A deep-space city beside Venus: can it build The Venus Spin Works?

**Stage 3 - the map: resources, signs, models, workers.** BR-G1 ... G6 and BA's P-tests that need no save: new Sol
maps (Duel, Standard; three seeds) - copies in the simulated range, none on a body or on Earth; the glyphs of row
13 in both font sizes; each resource with and without its improvement; an automated worker on a resource plot and
elsewhere; a building needing its resource; a trade good made in one orbital city reaching another over a
trajectory route. Pictures where the session is unlocked (glyphs in the city bar, the 14 models on space plots at
default zoom and close, new icons in a city screen and the pedia, one wonder splash, the survey popup, a guide
page); if locked, skip them and say so.

**Stage 4 - the player's game (on COPIES of their save).** It loads with round 9; before any round-9 building is
built every city's numbers equal the round-8 run (`fpcmp.py` digests); the survey question comes once, to the
human seat; placement as `prospectors_BR.md` (one copy of each resource near an orbital city, totals in range);
which of BZ's gates and BR's resources the player's orbital cities can actually reach; ten turns without a popup
other than the survey; turn time before / after, back to back; then autoplay 50 turns with the resource counts
logged every 10 turns (the discovery trickle, decision 20) and a look at what the AI and the automated workers do
with resource plots and habitat tiles.

**Stage 5 - an AI game.** 100 turns, 8 AIs, Sol map, start late enough that orbital cities exist (or with a boost):
do AIs build round-9 buildings and take charters; errors; turn time against a round-8 baseline of the same game.

A FAIL is explained as a test fault or a content fault, with the evidence path and the batch that owns it. You do
not edit staged batches or tools: say what must change. Do not spawn agents.
