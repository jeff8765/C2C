# Batch TX, Python - notes of the author (r7-python, 2026-11-14)

The author starts no game. What is called "proven" here is proven offline (fake engine objects inside the game's own
python24.dll, patch runs on copies). The game tests are in `_work\BENCH_TESTS_TX.md`; stage 1 of the bench
(`bench\TAPESTRY_TESTS.md`, 2026-11-14 17:40) ran parts 1 and 2 in the game and passed. Its findings F1 and F2 led
to the section "The order of the offers" below (18:20); that change has not run in the game yet.
`Sources` below = `HorizonsDev\engine\c2c\Sources`; line numbers are those of the files as read on 2026-11-14.

## Files (all under `HorizonsDev\staging\TX`)

| file | what |
|---|---|
| `Python\Contrib\HzTapestry.py` | the module (Python 2.4, tabs): Old Books, civic-screen helpers, story pacer, Prospectors |
| `Modules\Horizons\Horizons_TX_CIV4EventTriggerInfos.xml` | `EVENTTRIGGER_HZ_OLD_BOOKS`, `EVENTTRIGGER_HZ_PROSPECTORS` (in this order) |
| `Modules\Horizons\Horizons_TX_CIV4EventInfos.xml` | `EVENT_HZ_OLD_BOOKS_1/_2`, `EVENT_HZ_PROSPECTORS_1/_2` |
| `XML\GameText\Modules\Horizons\Horizons_TX_CIV4GameText.xml` | 16 texts (6 named by the XML, 10 by HzTapestry) |
| `_work\apply_core_patch_tx.py` | `check / apply / revert [--root R]`: copies HzTapestry.py into `Assets\Python\Contrib` and inserts four fenced blocks |
| `_work\py_check\run_tests_tx.py`, `stub_test_tx.py`, `test_output_tx.txt` | the offline tests and their last output |
| `_work\bench\tapestry_probe.py` | the scenario for the bench (parts 1, 3, 4) |
| `_work\BENCH_TESTS_TX.md` | what the bench owner runs, what must come out, what to time |

Offline tests: `python staging\TX\_work\py_check\run_tests_tx.py [--no24] [--novalidate]` from `HorizonsDev` (about
4 minutes; scratch folder = environment variable `TX_SCRATCH`, else the temp folder; nothing under `Assets` is
written). Last run 2026-11-14 18:22: **350 checks ok, 0 failed**; the stub test's 284 result lines are identical
under Python 3 and python24.dll. `hz_validate.py staging\TX` (18:23): 0 errors, 1 warning (where the weave's tech
file lives; not this author's unit). With the environment variable `TX_SRC` the driver tests a WORKING COPY of the
batch folder instead of the staged files - how the change of 18:20 was tested before it was swapped in.

## The patch script

Four pure insertions, each fenced by `# horizons-tapestry begin - ...` / `# horizons-tapestry end`, exact anchors,
all or nothing, `.pre-horizons.bak` on first touch (an existing backup is never overwritten), atomic writes, refuses
for the live root while the game runs, `--root` for copies (what `integrate.patched_hooks` uses):

* `EntryPoints\CvRandomEventInterface.py`: nine wrappers `hzTapestryCanOldBooks`, `hzTapestryCanDefer`,
  `hzTapestryDoOldBooks`, `hzTapestryOldBooksHelp`, `hzTapestryStoryTurn`, `hzTapestryCanProspect`,
  `hzTapestryCanSend`, `hzTapestryDoProspect`, `hzTapestryProspectHelp` - each one `try` / bare `except` around the
  import and the call (defaults: False, False, nothing, u"", **True**, False, False, nothing, u""). The block goes
  BEFORE any trailing `# horizons-<name>` block of another script, so the layout is always original + TX + AY and
  neither script moves the other's text. Two older versions of this block (written by today's earlier versions of
  the script) are recognised and upgraded; `revert` removes whichever stands there.
* `Screens\Advisors\CvCivicsScreen.py`, `CvForeignAdvisor.py`, `Contrib\DynamicCivNames.py`: see part 2.

Proven on copies: apply twice = same bytes; apply + revert = the original tree; with AY's script in all four orders
= original again, the same bytes with both applied, a further apply of either changes nothing; on copies of today's
live files AY's and `core_patch.py`'s blocks are untouched and still managed by their scripts; CRLF kept; a
hand-edited block, a missing or doubled anchor, a missing file: refusal with nothing changed.

## Part 1 - the Old Books

**Gap** of a team = a `TECH_HZ_*` technology the team lacks, which the asking player may research
(`CyPlayer.canResearch(tech, False, False)` = not owned and `canEverResearch`, `CvPlayer.cpp` 8359 / 8386), and which
stands in the AND list of an owned technology, or in the OR list of an owned technology of whose OR list the team
owns NO entry, or is required in one of these ways by another gap. With 3 or more (`MIN_GAPS`) the trigger is
possible. Choice 1 calls `CyTeam.setHasTech(tech, True, player, False, False)` for every gap, prerequisites first.

Engine facts it rests on:

* A `-1` trigger is tried for every player that is no NPC on every turn: `CvPlayer::doTurn` calls `doEvents` (3846,
  inside `if (!isNPC())`) after `doResearch` (3784); `doEvents` calls `trigger()` for each weight -1 (22646) and
  returns at once with the game option No Events (22617) - **then there is no remedy**.
* Trigger `PythonCanDo` gets `(EventTriggeredData,)` (21337-21339), an event's `(eEvent, EventTriggeredData)`
  (21710-21712), the callback the same (22041-22043). The popup body is formatted by the DLL (21372) and Python
  cannot add to it: **the number of technologies cannot stand in the popup text**; it is in the hover help of choice
  1 and in the report line.
* A human gets the popup, any other player `AI_chooseEvent` and `applyEvent` at once (22852-22866). The AI's value of
  a choice has a random part `getSorenRandNum(iAIValue)` (`CvPlayerAI.cpp` 20669), 0 for `iAIValue` 1: all equal, the
  first possible choice wins (21157). Choice 2 is not possible for an AI (`canDefer`), so an AI always enters them.
* The trigger counts as fired when the choice is applied (21745 -> 20784); not recurring, so the DLL never asks that
  player again (23066).
* `CvTeam::setHasTech` (`CvTeam.cpp` 5140) with bFirst False gives no first-discoverer unit / technology / religion
  (5304, 5453); with bAnnounce False no message, no change-civics popup (5594), no "what to research next" popup
  (5617) - all inside `if (bAnnounce)` (5534) - and the Python event gets bAnnounce False (5299), so no splash
  screen. It removes the technology from every member's research queue (`popResearch`, 5440 / 5447) and lets the
  other teams check tech sharing (5610). The test driver checks these source lines on every run.

Answers to the brief's "think about and document":

* **Teams with several players.** Gaps are the team's. An AI member of a team with a human member is never asked
  (the human decides); in an all-AI team every member is asked in turn, the first one enters them and the others
  then have no gap. Two humans in one team are both asked; the second "enter" finds nothing left and reports 0.
* **A gap that is queued or half researched.** It leaves the queue (above). Research already paid into it is not
  given back (no refund in `setHasTech`; UNVERIFIED in the game). If it was the current research the player has none
  until the next turn's `doResearch` (15658) asks (human) or chooses (AI). The grant is computed anew at the
  moment of the choice, so a gap that research finished in the same turn is not entered twice.
* **The recalculation after "assets changed".** `applyEvent(event, -1)` replays modifier effects only (21730-21731);
  the Python callback is not part of the replay, and these events have no XML effect at all. Nothing is granted or
  placed a second time; the technologies live in the team, the deposits on the plots.
* **AI players** enter the gaps (choice 1) without messages. **Under AI autoplay the human seat is an AI** and
  does the same - the bench relies on it. (Alternative, one line in `_canOldBooks`: wait until the seat is human.)
* **Same turn or next turn.** A save holds the human in mid-turn T. The other players process turn T after the
  human ends it; `CvGame::doTurn` (`CvGame.cpp` 5706-5807) then starts T+1 with the human's `doTurn`: research
  first, then the question. Since 18:20 (the order of the offers, below) the AI players are NOT asked in turn T while
  a human with gaps is still to answer: the human is asked at the start of T+1, after that turn's research, and
  the AI players in their turns T+1, after its answer. Without a human seat they are asked in turn T as before.
* **Cost.** The table "who requires whom" is built once per session (on the plan of 2026-11-14: 6,075 engine calls);
  the gap list is remembered per player under the key (team, `getTechScore()`, number of tech infos) - every
  acquired technology changes the score (`CvPlayer.cpp` 30749) - so a later turn costs 11-13 engine calls per
  player. The memory is not used in network games (every machine computes from the game state).
* **Numbers on the real plan** (141 new technologies): a team with every enabled old technology has 141 gaps; an
  old-rules game at 82 / 206 / 412 / 618 / 824 technologies has 0 / 17 / 75 / 115 / 141; games researched by the
  woven rules never have one (three whole games, 2,895 research steps), so a game begun with round 7 is not asked.

### The order of the offers (2026-11-14 18:20, bench findings F1 and F2)

**F1.** The player's team has the engine's tech sharing: it receives - announced, with splash screen and
change-civics popup - every technology that two teams it has met know (`CvTeam::updateTechShare`, `CvTeam.cpp`
5764-5803, `setHasTech(eTech, true, NO_PLAYER, true, true)` 5799). In stage 1 the AI players entered their books in
the loaded turn, and 16 of the player's 127 gaps reached it that way before its own popup.

**The rule now** (`_humanToBeAsked`): no AI player enters its books while a living human player who has gaps to be
offered (its team has 3 or more) has not made its choice. After the last human answer - either choice - the AI
players enter theirs at their next turn processing, as before. A human who accepts owns every gap, silently,
before a second team can own one. A human who declines receives what is shared the engine's way; the help of the
second choice says so in one sentence. Humans do not wait for each other.

* **How "has made its choice" is known.** `CvPlayer::applyEvent` marks the trigger fired, records the chosen event
  for the player (`setEventOccured`, `CvPlayer.cpp` 21757; either choice) and only then calls the callback (22043).
  Python cannot read the fired flag (`isTriggerFired` is not bound), but `CyPlayer.getEventOccured(event)`
  (`CyPlayer.cpp` 1512) shows the record. So: answered = one of the two events is on record. The test driver checks
  these source lines.
* **The limit.** The engine expires such a record when it is more than two game turns old (`checkExpireEvent`
  22764) and then hides it from Python (`getEventOccured` 20673). The AI players need one turn, so the rule works;
  but after three game turns a human who DECLINED and still has 3 or more gaps looks unanswered again. Consequence:
  an AI player that comes by 3 gaps only then - in practice a new civilization - waits until that human has fewer
  than 3 left. (A human who accepted has no gaps and never holds anybody.) I know no state-only way around it; a
  session memory would be wrong after loading another game and is not allowed in network games.
* **Network games, hot seat.** The test reads game state only - who is human, the record of the choice, the teams'
  technologies - so every machine computes the same; the per-player memory of the gap list is not used in network
  games. With simultaneous turns the AI seats are, by my reading of `setTurnActive`, processed before the humans
  answer and so enter one turn later (not tried).
  One case is not covered: with three or more human teams, two humans who accept can make tech sharing hand a
  third human team technologies before ITS popup comes (humans do not wait for each other; making them wait would
  need stored state).
* **AI autoplay (decision 3 stands).** A seat under AI autoplay is not human: it holds nobody back and enters its
  own books like any AI player. In a game without a human seat everybody enters at once. That is why the bench's
  autoplay runs still show stage 1's order (16 technologies to player 0's team in the loaded turn); the rule needs
  a human seat - bench run S-d (`ctl:endturn=1`).
* **Cost.** Only an AI player that itself has 3 or more gaps looks: three engine calls per player slot and the
  human's remembered gap list (about 130 calls a turn with 40 slots), for the one or two turns it waits.
* **Offline proof**: stub test sections 3b (the rule: held, released by either choice, a human with two gaps, two
  humans, two humans in one team, no human, a dead human, network, failure) and 17 (played turn by turn with tech
  sharing: accept = 0 technologies announced; decline = 7 announced after the AI teams entered; the rule switched
  off = 7 announced before the offer, which then never comes - what F1 saw; hot seat; an open popup; the limit),
  and section 16 (the bench scenario's new checks B6, B7, B8).

**F2.** 111 technologies took 49.7 s (0.45 s each, 161 cities, PC under load). I see no cheap state-identical way to
make it faster from Python: every `CvTeam::setHasTech` does its own passes over the cities and plots in the DLL, and
Python has no call that batches them. The help of the first choice now ends with "In a very large empire entering
them can take up to a minute." With the order above the player's grant is the full 127, about 57 s at that rate.

## Part 2 - the civic screens

* **Foreign Advisor, Info tab**: `drawInfo` names 15 categories by hand. `HzTapestry.civicColumns` adds a title per
  further category before the favourite civic and widens the row by `dx` each: text
  `TXT_KEY_CIVICOPTION_ABBR_<Type without CIVICOPTION_>`, else the first four letters of the category's name. With
  15 categories the tuple and the width are exactly the old ones.
* **Civics screen**: each category is shown in the order of the tech tree (tech-less first, then grid column, ties
  in index order). Display only, as the brief allows: `CivicData.py` is NOT patched, because
  `Revolution\RevUtils.py` reads `CivicData.civicLists` too, with scans whose result depends on the order of equal
  candidates. Instead the name `CivicData` inside `CvCivicsScreen.py` is bound to `HzTapestry.CivicDisplay`, which
  hands that one screen a sorted copy (same entry objects, so every id stays with its civic; the four readers of
  the screen see one order). Among the live civics one pair changes place: Immigration "Post-Borders, Interstellar".
* **DynamicCivNames**: the loop over the stored civics runs to `min(len(prevCivics), number of categories)` - a
  game saved with 15 categories raised IndexError per player otherwise (Revolution option only).
* Each block steps aside (old behaviour) if HzTapestry cannot be imported or fails.

## Part 3 - the story pacer `hzTapestryStoryTurn`

A trigger Type `EVENTTRIGGER_HZ_Z<capital letter>_E<two digits>_<name>` is a story of era `<nn>`. With n stories of
that era among ALL loaded triggers (index order = file order, all batches together) and r the story's rank among
them, `storyTurn` is True only when `game turn % (8 * n) == 8 * r`. Any other trigger, any error: True. No state:
the table is built once per session from the Types (one pass over the trigger infos), an answer costs 2 engine
calls, every machine of a multiplayer game computes the same.

* Staged today (ZA, ZB, ZC): 57 triggers, all of the story shape; per era 01-10: 9, 4, 3, 10, 9, 7, 6, 4, 4, 1 -
  cycles of 72, 32, 24, 80, 72, 56, 48, 32, 32, 8 turns; slots unique within every era (tested on the staged files).
* A story must meet its XML conditions ON its slot turn, otherwise it waits a whole cycle (up to 80 turns today).
  A story with a positive `iWeight` must in addition win the era's event lottery on that one turn; the pacer suits
  `iWeight` -1 triggers. For the story authors to know; not checked here.
* Adding or removing a story batch moves the slots; nothing is stored, so saves do not care.
* Two digits are two digits: an era number above 10 is paced as a cycle of its own; any capital batch letter counts.

## Part 4 - the Prospectors

One-time, global (`bGlobal` on the trigger and both events: one answer for the world, the trigger is marked fired
for every player), human players only. **New map resource** = an entry of the engine's map-resource list
(`CyGlobalContext.getNumMapBonuses / getMapBonus`: bonuses with `iPlacementOrder` > -1) whose Type begins with
`BONUS_HZ_`; today exactly batch TR's 17 (no earlier Horizons bonus has a placement order). Without batch TR the
list is empty and nobody is ever asked.

* **Asked when**: human (or, under the bench's test switch, the active player), not WorldBuilder, at least two
  thirds of the new map resources have `CyMap.getNumBonuses == 0`, and at least one of the missing ones has a plot to
  stand on. The last test is one map scan in the turn the popup comes (the popup's own questions reuse it); a map
  with no ground is remembered for the session. In a network game the scan is left out of the trigger's test (game
  state only, nothing remembered), so choice 1 can show greyed there, with the help "no ground".
* **How many**: the DLL's `calculateNumBonusesToAdd` (`CvMapGenerator.cpp` 1003-1037) with what Python can read:
  `getRandAppearance()` (the constant plus four rolls of the MAP random generator, `CvBonusInfo.cpp` 140-147 - saved
  and synchronised, called only in the callback), players * `getPercentPerPlayer()`, eligible plots * 1000 /
  (`getTilesPer()` * (world size + 7)), the More Resources option, / 100, at least 1.
* **Where**: plots `CyPlot.canHaveBonus(bonus, False)` accepts - terrain or feature rule, relief, coast, river
  side, area size, latitude and the resource's map category (`CvPlot.cpp` 2772-2855, category 2850; TR's 17 are all
  Earth, so never the Moon, Mars or space); never a city plot; plots without an improvement first, improved ones
  only when those run out (the improvement stays, as with the engine's own discovery); spacing as
  `canPlaceBonusAt` (40-131): class range + (world size + 1) / 2, own range + world size, halved with More
  Resources, same area only; `iMinLandPercent`; cluster copies as `placeBonusWithCluster` (690-758); order =
  placement order, then index; plots drawn with `getSorenRandNum`.
* **Latitude**: respected; only a resource with no copy and no plot inside its limits is looked for without them.
* **Not reproduced**: `bArea` (one land mass first; TR does not use it), a map script's `canPlaceBonusAt` /
  `addBonusType` overrides and its ignore-latitude switch (they belong to map generation).
* `CyGlobalContext.getBonusClassInfo(0)` returns None (`CyGlobalContext.cpp` 166 tests `i > 0`): class 0 is
  BONUSCLASS_MISC, whose range is 0, and is treated so.
* **With TR's numbers** (iTilesPer 11-240, range 3-4 + world size) a resource wants more copies than its range
  lets stand, so every candidate plot is tried - exactly what the map generator does. The spacing of copies of one
  kind is therefore kept as a table (one look-up per plot). Offline, 21,600 plots, 27 resources of which 17 with
  TR-like numbers: 2,459 wanted, 1,320 placed, 268,838 engine calls, 1.6-3 s with fake objects. On the player's
  real map the bench will show `wanted` / `placed` per resource; I expect a few hundred deposits in all.
* **Told**: a summary line, then one line per resource found that the player's team can see (reveal technology
  known), pointing at a deposit on revealed land if there is one. Cinchona's reveal technology is a new one
  (`TECH_HZ_PHYSIC_GARDENS`): a player who lets the scholars work is told of it only later, by the engine.
* **Cost per turn**: an AI player 2 engine calls, a human one stored count per resource and a handful more (about
  25 calls with 17 resources) for as long as the trigger has not fired - in a game begun with round 7 that is
  for good; nothing once it has fired (the DLL no longer asks). The event's bGlobal only books the choice for every
  player (`CvPlayer.cpp` 20716, 20802); the callback runs once, for the player who chose.
* **AI, autoplay, several humans**: no AI is asked, so in a game without a human turn the resources come only by
  the engine's own discovery; a seat under AI autoplay is asked at its first turn start as a human. With several
  humans two popups can be open at once; the second "send" finds the resources at their numbers and adds nothing.

## Where I left the brief - for the coordinator to accept or turn back

1. **Gap, OR lists** (part 1): an OR entry counts only when the team owns no entry of that OR list (the brief said
   "requires directly"). Otherwise a team that came by the old arrow would be handed the new alternative as well.
2. **The number in the popup** (part 1): not possible in the body; hover help and report line instead.
3. **CivicData.py untouched** (part 2): display order through a stand-in inside the screen file, for Revolution's sake.
4. **Autoplayed human seat enters the Old Books** as an AI would. To wait for the human instead: add
   `GC.getGame().getAIAutoPlay(iPlayer) > 0 -> False` at the top of `_canOldBooks` (the bench probe would then need
   a switch like the Prospectors').
5. **The Prospectors top up** (part 4): the brief says "for each such resource with no copy". The callback brings
   EVERY new map resource up to the engine's count, minus the copies it has. Reason: the engine's own discovery
   (`CvPlot::doBonusDiscovery`, `CvPlot.cpp` 687: every worked plot without a resource rolls every turn) runs between
   load and the question; in the 161-city game a first copy of some new resource before the popup is likely over a
   few turns (my rough estimate: a few copies per ten turns), and that resource would be left with one copy for
   good. Who is asked is unchanged (two thirds without a copy). To follow the brief to the letter: in `_doProspect`
   replace `lNew = _newMapBonuses()` by `lNew = _missing()` (one stub check then needs its expectation changed).
6. **The Prospectors' trigger scans the map once** (part 4) so that no popup comes whose first choice is greyed
   (a space-only or fully built-over map). The brief's gate was the stored counts alone.
7. **Story Types** with an era number above 10 or another batch letter are still paced (part 3).

## Open - needs the game (all in BENCH_TESTS_TX.md)

* **the order of the offers in the game** (bench run S-d, a human seat at load): no AI grant and no new technology
  in the human's team during the loaded turn, the human's grant first, the AI players after it;
* the time of the full grant in the player's game (127 `setHasTech` calls for 161 cities; stage 1: 111 in 49.7 s);
* the scan and placement times on the 21,600-plot map and the number of deposits per resource there (several of
  TR's plants need forest or jungle: a late, built-over Earth may have few such plots - the load lines tell);
* that the hooks receive what the DLL source says (the scenario was only played against fakes);
* the popups, the help texts and the two screens as pictures;
* the scenario `tapestry_probe.py` itself: first contact with the real hook.
