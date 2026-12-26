# Batch TX (round 7 "Tapestry") - tests in the running game

For the bench owner. Written 2026-11-14 by the TX Python author, who starts no game. It covers the four parts of
`Assets\Python\Contrib\HzTapestry.py`: the Old Books (1), the civic screens (2), the story pacer
`hzTapestryStoryTurn` (3) and the Prospectors (4).

**State 18:25, after stage 1** (`bench\TAPESTRY_TESTS.md`): parts 1 and 2 ran in the game and passed, the probe of
15:00 was PASS in runs B, D and E. Changed since, for findings F1 and F2: `HzTapestry.py` (the order of the offers),
the event file (a help text on choice 2), the text file (two sentences) and the probe (checks B6, B7, B8; it now
notes a choice when it sees it; the result line names what was not judged). **New to run: S-d in section 2 - the
order of the offers.** Copy the probe to `bench\scenarios\` again. Not yet run in the game: S-d, the story pacer with
the story batches, the Prospectors with batch TR.
Offline results (fake engine objects inside the game's python24.dll, patch proofs on copies) are in
`py_check\test_output_tx.txt`; design, engine references and open points in `..\notes_TX_python.md`.

One scenario serves parts 1, 3 and 4: `staging\TX\_work\bench\tapestry_probe.py` (copy it to `bench\scenarios\`).
It has been played against fake objects in python24.dll in ten variants (stub test section 16: the passes and the
faults it must name) and every engine call in it exists in this DLL's Python API, but it has **never run in the
game**: where the real hook disagrees, correct the scenario and say so.

Its output: `R7 OK TX <id> ...` / `R7 FAIL TX <id> ...` for every check, `TXB <new|save> ...` for facts and timings,
then `TXB RESULT <new|save>: PASS (n checks)` or `... FAIL (k of n checks): ...` and `TXB DONE` (the stop pattern);
a check that could not be judged is named in the result line (`PASS (n checks; not judged: P13)`).
Check ids: **B** the Old Books (B6, B7, B8: the order of the offers), **S** the story pacer, **P** the Prospectors,
**E1** no entry point of HzTapestry has failed. `findstr /B /C:"R7 FAIL TX" /C:"TXB RESULT" bench.log` is the short
reading.

## 0. What has to be installed (game CLOSED - the tools refuse while Civ4BeyondSword.exe runs)

| part | needs in the stage | without it |
|---|---|---|
| 1 Old Books | the woven tree (tech module file + core tech patch: the weave's unit), TX's two event files + text file, the Python patch | no `TECH_HZ_*` = no gaps, B0 fails |
| 2 civic screens | + civics batches TV and TI (two new categories) | the screens look as before the patch |
| 3 story pacer | + story batches ZA ZB ZC (57 triggers named `EVENTTRIGGER_HZ_Z<letter>_E<nn>_<NAME>`) | S1 passes with "0 story triggers": proven offline only |
| 4 Prospectors | + batch TR (17 map resources `BONUS_HZ_*`, its art defines; font unit as tools-int says) | P2 passes with "nobody is asked": proven offline only |

The Python patch, if `tools\test_stage.py` / `integrate.py` does not run it by itself:

    cd "<mod root>\HorizonsDev"
    python staging\TX\_work\apply_core_patch_tx.py check     # state of the 4 blocks + diff; writes nothing
    python staging\TX\_work\apply_core_patch_tx.py apply     # 4 files patched (.pre-horizons.bak), HzTapestry.py copied
    python staging\TX\_work\apply_core_patch_tx.py revert    # blocks out again, byte for byte

Afterwards `check` must print `applied` four times and `HzTapestry.py  same`.
Events must be on: with the game option "No Events" `CvPlayer::doEvents` returns at once (`CvPlayer.cpp` 22617) and
neither the Old Books nor the Prospectors nor any story comes; the probe then fails B0 and says why.
In every run `PythonErr.log` must stay empty and E1 must pass (`HzTapestry._errors = []`).

Scenario keys (`"ctl:key=value"`), all optional: `scn_turns=N` (new game: turns to watch, default 5), `scn_names=1`
(list the gap Types at load), `scn_direct=1` (fire the Prospectors by hand at load and compare every plot at once),
`scn_choice=2` (the AI must answer the Prospectors with choice 2), `scn_prospect=0` (leave the Prospectors' test
switch off), `scn_reauto=0` (do not put player 0 back on AI autoplay when its turn starts), `scn_brute=0` (skip the
probe's own plain count of `canHaveBonus`, 17 x 21,600 calls on the big map), `scn_more=N` (save: watch N more turns).

## 1. Run N - a new game: nobody may be asked

    $B = "<mod root>\HorizonsDev\bench"; cd $B
    python bench.py run tx_new turns=8 timeout=900 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=$B\scenarios\tapestry_probe.py" "ctl:scn_turns=6"

Pass: `TXB RESULT new: PASS`. What the lines must say:

* **B0, B1** (every turn): the round-7 technologies and the trigger are loaded; no player has a gap, nobody was asked,
  nothing was granted. Worth one more run with a later start era (the weave's test T7): all new technologies of
  earlier eras are owned at turn 0, so again no gaps.
* **S1**: the pacer's table equals the slot rule, which the probe works out by itself from the loaded trigger Types
  (`TXB new stories of era NN: n, ... each once in 8n turns`). **S2**: on every game turn of the run
  `hzTapestryStoryTurn` answered True exactly for the stories whose slot it was, and True for a trigger that is no
  story. **S3**: every story event a player holds was triggered on a slot turn of its story (`TXB new story fired:
  ...` lists them; a new game from the first era sees few - the save and a late start see more).
* **P1, P2** with batch TR in the stage: `TXB new resource <NAME>: n on the map; ...` for each of the 17, and "the
  generator has placed the new resources, so the question does not come". **A FAIL of P2 here is a finding, not a
  test fault**: this map script leaves two thirds of the new resources without a copy, so a new game on it would get
  the Prospectors popup on its first turn - report the map and the counts (the probe then lets the AI answer, and
  P8-P13 describe what was placed). Run it on C2C_Sol (Duel and Standard) and on one Continents map.
* The timing lines `TXB new load trigger tests for all N player slots (first)` / `(again)`: the first builds the
  tables once per session, `(again)` is what every later turn costs for the three hooks together.

## 2. Run S - a COPY of the player's save from before round 7 (never the original)

Four passes, a fresh copy of the save for each (`$SAVE`; ATLAS_TESTS.md says where round 6 kept its copy). S-a, S-b
and S-c need batch TR for their Prospectors part; S-d is the one that matters for the Old Books now:

    # S-a  the Old Books by the engine's own pass; the Prospectors fired by hand at load: the exact test
    python ab.py tx_save_a "$SAVE" "ctl:scenario=$B\scenarios\tapestry_probe.py" "ctl:scn_names=1" "ctl:scn_direct=1" "stop=^TXB DONE" maxwait=1500
    # S-b  both by the engine's own pass (what a player gets), and three more turns
    python ab.py tx_save_b "$SAVE" "ctl:scenario=$B\scenarios\tapestry_probe.py" "ctl:scn_more=3" turns=6 "stop=^TXB DONE" maxwait=3000
    # S-c  the Prospectors answered with "The maps are full enough"
    python ab.py tx_save_c "$SAVE" "ctl:scenario=$B\scenarios\tapestry_probe.py" "ctl:scn_choice=2" "stop=^TXB DONE" maxwait=1500
    # S-d  THE ORDER OF THE OFFERS (finding F1): the seat stays human while the other players finish the loaded turn
    python ab.py tx_save_d "$SAVE" "ctl:scenario=$B\scenarios\tapestry_probe.py" "ctl:endturn=1" "stop=^TXB DONE" maxwait=1500

### S-d - the order of the offers (new 2026-11-14 18:20, for finding F1)

The rule: no AI player enters its Old Books while a living human player who has gaps has not made its choice. A
human who accepts then owns every gap, silently, before a second team can own one - so tech sharing has nothing to
hand over. Under the hook's AI autoplay (S-a, S-b, S-c, stage 1's run E) **no seat is human**: there the AI players
enter at once, as in a game without a human, and player 0's team still gets its 16 shared technologies during the
loaded turn - by design (an autoplayed seat is an AI seat). The rule shows only when the seat is human while the
other players process the loaded turn: `"ctl:endturn=1"` (as in the timing runs: the human stays, its turn ends by
itself; if this save's human turn does not end by itself, say what blocks it).

What must come out, in this order:

1. at load: `TXB save human seats with gaps at load: [0] - the order rule applies ...` (with autoplay it says "no
   human seat with gaps at load ... the order rule is not exercised in this run");
2. the other players' turns of the loaded turn T: **no `GRANT` line**. Then
   `R7 OK TX B6 the order, loaded turn T: while the human seat(s) [0] had not answered, no AI player entered its Old
   Books (4 other players with 3 or more gaps waited) and no new technology reached a human seat's team before its
   own offer (player 0: technologies n -> n, new ones 0 -> 0, gaps 127 -> 127)`.
   **This is the line for "0 announced technologies for the human's team before its own offer"**; your own
   technology log of run F must agree: no `team 0 acquired ... (bAnnounce True)` before player 0's turn T+1;
3. player 0's turn T+1 starts; the probe hands the seat to the AI (nothing unattended can press a button), which
   answers "enter": `GRANT turn T+1: player 0 (team 0) - 127 technologies entered` (stage 1: 111; a few fewer than
   127 only if ordinary research finished some at that turn start - a `note` line says so);
4. the other players' turns T+1: `GRANT turn T+1: player P ...` for the four AI players (13 / 15 / 16 / 25); tech
   sharing hands team 0 nothing now (it owns them all): no announced technology for team 0 in T+1 either;
5. when game turn T+1 is over: B4, `R7 OK TX B7 the order: the human seat's team was entered first (player 0: 127
   entered of its 127 gaps at load ...), the other players after it (grants in order, player / technologies: [(0,
   127), (1, 13), ...])`, and `TXB RESULT save: PASS`.

Variant with `"ctl:scn_reauto=0"`: the seat stays human, its popups wait, and **B8** must say that nobody has
entered anything - no grant in turn T (B6) and none in turn T+1; the result is `PASS (...; not judged: P13)` when
batch TR is staged (the Prospectors' popup waits too). The second answer ("let the scholars work through them")
cannot be given unattended; offline (stub test section 17) it releases the AI players in the same way, and the
human's team then receives the shared technologies announced, the engine's way - which the help of that choice now
says. If a person presses the second button in a picture session: expect the AI `GRANT` lines in that same game turn
and up to 16 announced technologies for team 0 after them.
Time: the grant is now the full 127 (stage 1: 111 in 49.7 s), so about 57 s on a loaded PC.

### S-a, S-b, S-c - no human seat

In these runs the hook puts player 0 on AI autoplay, so every seat is run by the AI and the AI answers: for the Old
Books it takes choice 1 (choice 2 exists for human players only). The Prospectors ask human players only, so the
probe sets `HzTapestry.setTestMode(True, choice)`: the active player counts as human and the AI answers for it
(round 6's Great Survey was tested the same way). What should happen, in this order:

1. **At load** (game turn T, player 0 in mid-turn): `TXB save load player P ...` for every living player with its
   **gaps**. Player 0 (161 cities, Transhuman research front): about 120 expected; with the plan of 2026-11-14 a
   team that owns every old technology has 141, an old-rules game half way through the tree about 75 (stub test
   section 12). B2: player 0 has 3 or more. B3: the help text of choice 1 names that number. Then the resources:
   `TXB save resource <NAME>: 0 on the map; n plots can have it; candidates a unimproved, b improved` (P1; P2: most
   are missing and some have ground; P3: HzTapestry's scan with its terrain pre-filter finds exactly the plots of a
   plain count; P4-P6: who would be asked, choice 1 possible, its help names the resources that have ground).
   With `scn_direct=1` the Prospectors run now: `TXB save PROSPECT ...` lines and P8-P12.
2. **The loaded turn ends.** Players 1, 2, ... run their turns T: each AI whose team has 3 or more gaps gets
   `TXB save GRANT turn T: player P (team X) - N technologies entered, S s`. So the AI players are granted in the
   game turn in which the save was loaded; `TXB save after the AI turns player P ...` shows `gaps 0` for them.
3. **Game turn T+1 starts** with player 0's turn processing (research first, then events): the probe puts player 0
   back on autoplay, the Old Books come (`GRANT turn T+1: player 0 ...`), then - without `scn_direct` - the
   Prospectors (`PROSPECT after player 0's turn T+1: ... n deposits of m resources, placement S s`).
4. `TXB save end player P team X: techs a -> b, new techs c -> d, gaps g -> 0, entered by the Old Books N`, B4, the
   remaining P checks, and `TXB RESULT save: PASS`.

Pass criteria, by check:

* **B3** (twice): the help of choice 1 names the number of technologies and ends with the sentence on time; the help
  of choice 2 is the sentence on shared technologies.
* **B4**: every team that had 3 or more gaps at load has none left and was granted at most its gap count (a gap that
  ordinary research finished in the same turn before the question is not entered again - a `note` line says so);
  teams with 0-2 gaps were not touched. **B5** (`scn_more`): nobody is asked a second time; the line after it lists
  players that sat without a research choice at a turn's end (an AI with technologies left should not).
* **P8**: the deposits on the map are those of HzTapestry's log, resource by resource, and `CyMap.getNumBonuses`
  agrees. **P9**: none under a city, none on a plot that had a resource. **P10**: no two deposits of one resource
  within its unique range (+ world size) on one land mass or sea. **P11** (`scn_direct` only): nothing else on the
  map has changed - no improvement, feature, route or owner of any plot, no other resource. **P12**: every deposit
  stands on a plot that `CvPlot::canHaveBonus` accepted at load (terrain or feature rule, relief, latitude, area
  size, map category - so none on the Moon, Mars or in space). **P13**: the question came exactly once and the
  active player holds choice 1 (S-c: choice 2 and the callback never ran; the line names new resources that gained
  copies all the same - the engine's own discovery, see the next point).
* Without `scn_direct` a game turn lies between the map at load and the comparison: the engine's own resource
  discovery (`CvPlot::doBonusDiscovery`, every worked plot without a resource, every turn; by my rough estimate a
  few copies of new resources per ten turns in this 161-city game) may add a copy and workers change plots. P8
  names such extra copies; read the `PROSPECT a game turn lies between ...` line before calling a P9 or P12 FAIL a
  fault. S-a has no such noise. (The prospectors count such a copy: a resource that already has one is still
  brought up to its number.)
* `PROSPECT <NAME>: 0 at load, wanted w, placed p, ...`: `wanted` is the engine's own count
  (`CvMapGenerator::calculateNumBonusesToAdd`), `placed` is what the unique range let stand; `placed` far below
  `wanted` is how the map generator behaves with these numbers too. **Report the 17 pairs** and the terrain lists:
  they show what an old game really gets (a resource with `placed 0` although plots can have it would be a fault).

**Measure and report** (S-a and S-b; timings mean something only back to back on a quiet PC):

* the Old Books: the seconds in player 0's GRANT line (about 120 `CvTeam::setHasTech` calls for the 161-city
  empire; each walks all plots twice and processes the technology for every city - `CvTeam.cpp` 5140-5640; this is
  what the popup's "this may take a moment" stands for) and the largest AI grant time (`end grant times` line);
* the Prospectors: `the map scan of HzTapestry.prospectReport() over 21600 plots: S s` (one scan = what the trigger's
  test costs in the one turn the popup comes; the popup's own questions reuse it), the two times in P5 (first
  question with the scan, again in the same turn), the help time in P6, and `placement S s` in the PROSPECT line
  (its own scan + every `setBonusType`, which updates plot groups and yields in the engine); P3 gives the time of a
  plain count without the pre-filter, for comparison only;
* the story pacer: `story pacer S s for 57 stories and one player` in the timing lines;
* the three hooks per turn afterwards: the `end trigger tests ... (again)` line;
* `P 0 end` of turn T+1 (it contains the grant and the placement) and of T+2 against a run of the same save copy
  without TX (the round-6 baseline, alternating A / B);
* how many stories fired for player 0 per turn (`story fired` lines): by construction at most one per era every 8
  turns - this is the popup burst a player with a late save gets;
* anything in `PythonErr.log`; whether a splash screen, a "you have discovered" line or a change-civics popup shows
  up in the logs for the entered technologies (none must: bFirst False, bAnnounce False).

## 3. The two popups with a human at the controls (pictures; unlocked session, `ctl:wake=1 ctl:front=1` as allowed)

The probe cannot show this: under autoplay there is no popup, and it queues no pictures. Load a save copy with
player 0 left human (`"ctl:endturn=1"`: the human stays and its turns end by themselves; a popup then holds the
turn) under a picture scenario of your own (SHOTS.md). If `tapestry_probe.py` runs in that game, give it
`"ctl:scn_reauto=0" "ctl:scn_prospect=0"` - otherwise it hands the seat to the AI again and no popup appears - and
do not stop at `TXB DONE`, which comes as soon as player 0's turn processing is over (its result is then `PASS`
with B6 and B8 - nobody has entered anything while the popup waits - and "not judged: P13").
When turn T+1 begins the popups queue up in trigger order, the Old Books before the Prospectors:

* **the Old Books**: five sentences beginning "The scholars have compared the records of our people with the old
  books", two buttons "Enter them in the records." and "Let the scholars work through them one by one.", no picture;
  pointer over the FIRST button (mouse movement only): "Technologies of earlier ages entered into the records at
  once, without research: N.", on the next line the first twelve technology names and "and M more." (N = player
  0's gaps from run S, M = N - 12), and on a third line "In a very large empire entering them can take up to a
  minute." (new, finding F2); pointer over the SECOND button: "Nothing is entered now; any of these technologies
  that later reaches us through knowledge shared with other nations arrives in the usual way, with its own
  announcement." (new, finding F1). With the order of the offers no technology splash may come BEFORE this popup;
* **the Prospectors**: four sentences beginning "Traders and travellers speak of goods our markets have never
  weighed", buttons "Send out the prospectors." and "The maps are full enough."; pointer over the first button:
  "Resources the prospectors can find on this world: n. New deposits appear on land and water that can bear them
  ..." and the n names (n = the resources with ground in run S);
* second button of either (a click, if the run may click): nothing changes, and the popup does not come back on the
  following turns (not recurring; it counts as fired when answered - the Prospectors for every player);
* first button, in a second copy: Old Books - one line "Technologies of earlier ages entered into the records: N."
  in the event log, NO technology splash screens, NO "change civics" popups, a sane research bar and choose-research
  list (a technology that was in the research queue is simply gone from it); Prospectors - "The prospectors have
  returned. New deposits found: n, of m different resources." and one line per resource the team can see, each
  jumping to a deposit on revealed land; the new resources show on the map with their models (test G4 of the bonus
  report) and in the resource bar of a city that works one under a fitting improvement.

If only one picture of each is possible: the popup with the pointer on the first button.

## 4. The civic screens (pictures at 1600 x 900; TV and TI installed = 17 categories)

* **Civics screen, both display types** (`CvScreensInterface.showCivicsScreen()`; the type is `iType` of
  `CvScreensInterface.screenMap[CvScreensInterface.CIVICS_SCREEN]`, 1 = list, 0 = icons, toggled by the scroll
  button top left). In every category the civics must stand in tech order: tech-less first, the new `CIVIC_HZ_*`
  civics BETWEEN the old ones instead of all at the end. Click a new civic that is available and one old one: the
  highlight / yellow name must land on the civic that was clicked, the text on the right must describe it, and
  "Revolution" must list exactly the clicked civics. Compare with one picture taken with the patch reverted (module
  civics last). In the live game only one pair of old civics changes place: Immigration ends "... Post-Borders,
  Interstellar" instead of "... Interstellar, Post-Borders" (their techs stand in columns 127 and 129).
  **Trap:** `CvCivicsScreen.onClose` writes `UserSettings\CivicScreen.txt` (Tab, Type). Put `iType` back to the
  player's value (1) before the screen closes, or protect that file as bench.py protects `Revolution.ini`.
* **Foreign Advisor, "Info" tab** (`screenMap[FOREIGN_ADVISOR].iTab = 4` before `interfaceScreen()`): 17 column
  titles, the last two "Frgn." and "Just." (TI's and TV's `TXT_KEY_CIVICOPTION_ABBR_HZ_*`), each over its column of
  civic icons; "Fav. civic" over the favourite-civic icon; the row panel reaches past that icon. Row width is
  22*dx + 32 = 1,616 px at 1920 wide, 1,440 at 1600, 1,264 at smaller widths (the civic report: 14 px too wide on a
  1,440 screen - look whether the panel scrolls). Without TV / TI (15 categories) the tab must look exactly as
  before the patch.
* `DynamicCivNames` (only with the Revolution game option, which the player's save does not use): in a game that
  runs Revolution and gets the two categories added, `PythonErr.log` must show no IndexError from
  `DynamicCivNames.onBeginPlayerTurn` on the first turns after the load. Without the patch it shows one per player.

## 5. Console lines that answer most questions (Python 2.4, in the game)

    import HzTapestry
    HzTapestry.gapReport()        # [(player, team, is human, [gap Types in grant order])] - computed anew, changes nothing
    HzTapestry.grantLog           # [(game turn, player, team, technologies entered, seconds)] of this session
    HzTapestry._stories()         # {trigger index: (cycle in turns, slot)} of every story trigger
    HzTapestry.prospectReport()   # [(Type, copies on the map, plots that can have it, unimproved, improved, without latitude)]
    HzTapestry.prospectLog        # [(game turn, player, deposits, resources, {Type: placed}, seconds, {Type: wanted})]
    HzTapestry._errors            # [] = no entry point has failed
    import CvRandomEventInterface as R
    class D: pass
    d = D(); d.ePlayer = 0; d.eTrigger = GC.getInfoTypeForString("EVENTTRIGGER_HZ_OLD_BOOKS")
    R.hzTapestryCanOldBooks((d,)), R.hzTapestryCanDefer((0, d)), R.hzTapestryOldBooksHelp((0, d))
    R.hzTapestryCanProspect((d,)), R.hzTapestryCanSend((0, d)), R.hzTapestryProspectHelp((0, d)), R.hzTapestryStoryTurn((d,))
    HzTapestry.setTestMode(True, 0)    # the active player counts as human for the Prospectors (0 = first choice, 2 = choice 2); setTestMode(False, 0) = normal
    GC.getPlayer(0).trigger(GC.getInfoTypeForString("EVENTTRIGGER_HZ_PROSPECTORS"))   # fires it now, if possible

## 6. Afterwards

`python tools\test_stage.py remove` (or `apply_core_patch_tx.py revert`), then `apply_core_patch_tx.py check`: four
blocks `pending`, `HzTapestry.py  NEW`. The test switch lives in the session only; the probe turns it off at its end.
A save in which a team OWNS a `TECH_HZ_*` technology (after the Old Books: all of them) can no longer be loaded once
the tech file is gone (ENGINE_FACTS_R7_TECH section 5), and a save with `BONUS_HZ_*` deposits loses them without
batch TR (ENGINE_FACTS_R7_BONUS test G8): work on throwaway copies only.

## Report back

The RESULT line of every run and every `R7 FAIL TX` line with its run; **from S-d the B6 and B7 lines in full, the
`GRANT` lines in their order, and whether your technology log shows any announced technology for team 0 before or
after its own grant (it must show none)**; player 0's gap count and grant time, the
largest AI grant time; the 17 `PROSPECT <NAME>: ... wanted w, placed p` lines of S-a and the placement time; the
scan time; `P 0 end` with / without; the per-turn cost of the three hooks; the stories fired per turn for player 0;
the pictures of parts 3 and 4; every line of `PythonErr.log`; and each place where the scenario had to be corrected.
