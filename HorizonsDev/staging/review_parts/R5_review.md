# Round 5 "Epics" - independent review

Independent review of batches SR (World Races), SA and SB (Sagas I and II) and SG (guide pages, hints, great-person
names) as staged at 14:47 on 2026-11-12. Nothing outside `staging\review_parts` was edited; the game was not launched.
`Sources\` = `HZ\engine\c2c\Sources\`. My helper scripts (XML summaries, goal-list check against the merged live mod,
placeholder check, WorldBuilder map scans, name scans) are in my scratchpad, not in the tree.

**Count: BLOCKER 0, MAJOR 3, MINOR 6.** The engine mechanics of both new systems hold up: I found no trigger that can
leak, no chain deeper than one level, no quest that dies by accident, and no reward that does nothing. The three MAJOR
findings are about the player's own game and map: the round was designed for a game that is not the one the player is
playing.

## What was reviewed

* Files: `staging\SR`, `SA`, `SB`, `SG` (XML, GameText, notes, generators, checkers), `content\ROUND5_GUIDE.md`.
* `python tools\hz_validate.py staging\SR staging\SA staging\SB staging\SG`: files 16, buildings 38, events 217,
  triggers 70, text keys 579, **ERRORS 38, WARNINGS 38**. All 38 errors are "unknown identifier UNIT_HZ_..." in SR's
  `UnitsRequired`: `hz_refs.json` predates the Horizons install. I checked all 16 unit types; each exists in
  `Assets\Modules\Horizons` (UA, UN, OU, QP unit files). The 38 warnings are "no PrereqTech" on the event-only buildings,
  which is by design.
* In-game evidence: `bench\out\r5a\bench.log` (14:48, the coordinator's first run of `bench\scenarios\epics_check.py`).
  It is evidence for the mechanics, not for every chain; see "In-game evidence" at the end.
* The player's game: `bench\out\r4save\bench.log` (the check of a copy of their save) and the map that log names,
  `PublicMaps\SM - Snofru Large02_V3.CivBeyondSwordWBSave`, which I scanned plot by plot.

---

## Findings

### 1. MAJOR - all batches, `ROUND5_GUIDE.md` 187 - the player's game is in the Transhuman era, not the Ancient era: most of round 5 plays out in its first six turns

The guide (line 187), `notes_SR.md` (Old saves) and `notes_SA.md` (Things I am not sure about) all build on "the
player's own game is in the Ancient era". That label is the **game's average era**, not the player's era.

Evidence

* `bench\out\r4save\bench.log` 42: `START LOAD ... map=SM - Snofru Large02_V3 ... era=C2C_ERA_ANCIENT players=12`. The
  hook prints `GAME.getCurrentEra()` (`Assets\Python\Contrib\HorizonsBench.py` 178-182). `CvGame::getCurrentEra` is the
  average over every alive player, NPCs included (`Sources\CvGame.cpp` 3236-3251). Only six of the twelve alive
  players are civilizations (players 0-5); the rest are animal, barbarian and Neanderthal NPC slots. The five AI
  civilizations are small and far behind.
* Same log, line 54: `FP load player=0 ... pop=11117 research=699 rates=639323/3253137/...`. `research` is
  `getCurrentResearch()` (`HorizonsBench.py` 673). Tech 699 in load order is `TECH_ARTIFICIAL_PHOTOSYNTHESIS`
  (`Assets\XML\Technologies\CIV4TechInfos.xml` 27704: Transhuman era, column 111). Its only OR prerequisite is
  `TECH_TRANSHUMAN_LIFESTYLE` (27738-27740, column 110). No module adds techs, so file order is load order. The player
  was researching column 111 and makes 3.25 million beakers a turn; the orbitals-round memory notes "already past Lunar
  Bases". The AI civilizations research techs 192-251 (lines 55-59: Classical Lifestyle to Medieval Lifestyle, columns
  32-41).
* Every Earth race opener (Seafaring x30 ... Modern Sports x78, Computer Science x77) and every chapter tech up to
  chapter 5 (highest: Planetary Colonization x102) is below column 110. The populations asked for (6-40) are far below
  their average city of 69. New triggers are active in an existing save (`CvGame::isEventActive` tests a saved list of
  inactive triggers).

What happens there on the first turns (the content works; this is about pacing and what the player is told)

* **The first End Turn after loading.** `doTurn`, and with it `doEvents`, runs at the start of each player's turn
  (`Sources\CvPlayer.cpp` 12271-12276, 3844-3847), so the AI civilizations act first. At research fronts of columns
  32-41 they very likely know Seafaring (x30), and the furthest of them Ship Building (x33) and City Planning (x35).
  So an AI probably opens Round Libya, and perhaps Thule and the City of a Million. An AI
  applies its choice at once (22861-22865), and each race's done trigger is tested later in the same `doEvents` loop
  (22641-22657). An AI that already has a ship on a Tropical Sea or polar plot therefore wins that race on the spot.
  The AIs also run through the early chapters of all six sagas in one pass, as far as their small cities meet the goals.
* **The player's turn T+1.** One popup for each race the player opens: up to eleven Earth races, plus Footprints on an
  Asteroid if they own a cislunar city (finding 3). Six saga openings. A done popup for each AI-opened race whose goal
  they already meet. Only an AI's choice is applied immediately; the player's next chapter is tested on their next turn.
* **T+2.** Done popups for the races the player opened. The City of a Million (a 45-citizen city) is certain. The
  Longitude Prize (Townclock in a coastal city), the Chess Machine (25+ city with a Supercomputer and Information
  Lifestyle known), the Orteig Prize (Commercial Airport and any aircraft) and Around the World (any powered ship on
  any Ocean plot) are very likely. The plot races depend on where their 684 units stand. Six chapter-1 popups.
* **T+3 to T+6.** Chapters 2-5 of each saga, six popups a turn.
* **Roughly 40-60 popups in six turns.** Up to 18 relics, most of the Earth trophies and about a dozen great people or
  golden ages are handed out within six turns of install. At Snail speed that is a blink. What stays open: the six
  chapter-6 finales (Planetary Trade x111 ... Planet Scanning x132), the Titan race (x115) and the Oort race (x126),
  and the Summit race, which can never be won on their map (finding 2).

Fix

* Correct the premise in `ROUND5_GUIDE.md` 187, `notes_SR.md` ("Old saves"), `notes_SA.md` and the memory file
  `c2c-performance-findings.md` ("turn 3310, Ancient era" - the era is the game average; the player's own research
  front is column ~111).
* Before installing, tell the player plainly that in their current game round 5 arrives as a burst of 40-60 popups
  over about six turns, and that the paced experience (a chapter per age) belongs to a new game.
* Pure XML cannot offer a clean "late entry" that skips the early chapters for a civilization that is already past
  them. A START_LATE trigger cannot test "START has not fired", so it would also cut short players who are merely slow
  on chapters. If pacing in this game matters, it needs a Python `CanDo` hook. Decide that with the player rather than
  in the XML.

### 2. MAJOR - SR - `EVENTTRIGGER_HZ_SR_EVEREST_DONE`: the summit race can never be won on the player's map

The goal is `iPlotType 0` (a Peak) with terrain Tundra, Permafrost or Ice
(`SR\Modules\Horizons\Horizons_SR_CIV4EventTriggerInfos.xml` 1048-1053, quest line `..._SR_CIV4GameText.xml` 484). The
DLL compares the plot type first, then the plot's own terrain (`Sources\CvPlot.cpp` 12007-12051).

Evidence (plot scan of `SM - Snofru Large02_V3`, the player's map per `r4save\bench.log` 42)

* The Earth part has 469 peaks. **None** stands on Tundra, Permafrost or Ice. By terrain: Grassland 125, Taiga 84,
  Muddy 82, Lush 66, Plains 48, Marsh 44, Jagged 6, Scrub 6, Rocky 3, Desert 3, Barren 2. The whole map has only 3
  Ice, 2 Permafrost and 34 Tundra plots, all hills or flat land.
* `notes_SR.md` (decision 1) rests on `CvMapGeneratorUtil.TerrainGenerator`. The Snofru Earths were made with
  Toffer90's World script, which assigns terrain from its own climate model (`PrivateMaps\C2C_World.py` 4360-4460) and
  puts few cold mountains anywhere. Of the 43 WorldBuilder maps shipped with the mod, five have no cold peak at all,
  two of them space maps: Large02 and ItSmallWorld. Snofru Duel16, Standard05 and Duel World have one each
  (`Docs\SnofruSpacemaps_Readme_5Large.txt` names the World script for the Snofru Earths).
* Consequence: in the player's game the race never closes and never expires (no ObsoleteTechs, nothing in its data
  can vanish). Every civilization keeps a dead quest line forever, and six civilizations scan the whole map for it
  every turn. The scan is cheap because the plot type is tested first, but it never ends.

Fix (in `gen_sr.py`)

* Add the cold terrains the World script actually puts under mountains: `TERRAIN_TAIGA` and `TERRAIN_JAGGED` (the
  script's "rocky cold", `C2C_World.py` 4372). On the player's map that gives 90 qualifying peaks; it stays a deliberate
  expedition to the cold north.
* Reword the quest line and the Epics 2 entry, e.g. "a Peak in cold country (Taiga, Tundra, Permafrost, Ice or Jagged
  rock)". Alternatively drop `TerrainsRequired` and accept any Peak.

### 3. MAJOR - SR, SG - "Sol map only" is false: the player's space map has all three Sol goals, and the colony cores build themselves

Quest lines `SR ..._SR_CIV4GameText.xml` 589, 641, 693 and Epics 2 (`SG ..._SG_CIV4GameText.xml` 17) begin "Sol map
only.". `notes_SR.md` says these races open only on the C2C_Sol map.

Evidence

* Plot scan of the player's map: 17 Asteroid Surface plots (rows 103-104), 6 Methane Ocean plots (each enclosed by
  Titan terrain) and 108 Oort Cloud plots on Trans-Neptunian space (row 133). All 32 shipped "SM -" space maps have the
  asteroid and Oort goals, and so does the UEM WorldBuilder map. All but the five Snofru Duel maps have methane seas;
  on those the Titan race can never close.
* The gates are colony cores with `bAutoBuild` 1 (`Assets\Modules\Pepper2000\P2K_CIV4BuildingInfos.xml`,
  `BUILDING_SPACE_COLONY_CISLUNAR` / `_TITAN_BASE` / `_DEEP_SPACE`). The cislunar core needs Advanced Environmental
  Systems (x100), which the player already knows. **If they own any cislunar city, Footprints on an Asteroid opens on
  their first turn** (Planetary Colonization x102 is known), and its quest line tells them it is for another map.
* Same texts: "an Oort Cloud plot in the far corners of the map" is wrong on this map (it is a full row). The XML also
  needs the Trans-Neptunian terrain; on this map the other 108 Oort plots (row 134, Transtellar space) do not count.
  Epics 1 (SG line 9) calls the 14 races "14 real 'firsts' of history". Three are invented races of the Sol age.

Fix

* In `gen_sr.py`, replace "Sol map only." with "Space maps only: the race opens when a civilization owns a Space Colony
  - Cislunar (Titan Base / Deep Space)".
* Oort line: "an Oort Cloud plot in trans-Neptunian space, at the outer edge of the solar system".
* Same changes in `gen_sg.py` (Epics 2, and Epics 1 "11 real firsts and 3 of the Sol age to come") and in
  `notes_SR.md`.

### 4. MINOR - SB - relics with empire-wide effects stack when captured

`BUILDING_HZ_CANON_OF_MEDICINE` and `BUILDING_HZ_TEMPLE_OF_VACCINIA` each give `iGlobalHealth` 1, and
`BUILDING_HZ_GREAT_THEODOLITE` gives `iWorkerSpeedModifier` 15 (`SB ..._SB_CIV4BuildingInfos.xml` 305, 341, 204).
All three are player-wide (`Sources\CvPlayer.cpp` 7546-7556). With `iConquestProb` 100 (303, 338, 203) and no
instance limit, `acquireCity` keeps every captured copy (`Sources\CvPlayer.cpp` 2532-2539). A conqueror who takes the
relic cities of N rivals holds N+1 copies: +N+1 health in every city from each of the two medicine relics, and
+15 percent worker speed per Theodolite. The guide's envelope is "one copy per player". `notes_SA.md` says captured
copies do not stack; that holds for SA's city-local relics, not for these three.

Fix (in `gen_sb.py`): make the empire part city-local (`iHealth` 2 instead of `iGlobalHealth` 1 on Canon and Temple;
the Theodolite's +15 percent worker speed as city production or research instead), or give these three
`bNeverCapture` like the crowns.

### 5. MINOR - SR, SA - a picked city plus a plot condition: the plot is searched in one random qualifying city per turn

`EVENTTRIGGER_HZ_SR_LONGITUDE_DONE` (Townclock or Watchmaker's Shop + a Sea or Ocean plot in the city radius;
`..._SR_CIV4EventTriggerInfos.xml` 543-588: `bPickCity`, `iNumPlotsRequired` 1, 12 sea terrains) and
`EVENTTRIGGER_HZ_SA_FLIGHT_C2` (Glassblower line + an owned hill; `..._SA_CIV4EventTriggerInfos.xml` 491-510).

The DLL first picks one city at random among those that pass the city test. `getTriggerValue` is food times
`iCityFoodWeight`, i.e. 0 for all, so the pick is uniform (`Sources\CvPlayer.cpp` 22971-22999,
`Sources\CvCity.cpp` 18494-18504). Only then does it search that city's 37 plots, and it gives up for the turn if
none fits (`Sources\CvPlayer.cpp` 20956-20976, 21112-21116). A civilization with fifteen clock cities, only one of
which faces the sea, wins the Longitude Prize on a 1-in-15 chance each turn. A rival that met the goal later
can beat it. The chapter only waits; the race can be lost.

Fix

* Longitude: drop the plot condition (any city with a Townclock or Watchmaker's Shop), or make it an empire goal.
  For the empire goal, remove `bPickCity`, keep `BuildingsRequired` as an empire count, and use `bOwnPlot` with the sea
  terrains; the trophy then goes to the city nearest a random owned sea plot. Adjust the quest line.
* Flight 2: drop the hill (it is flavour), or say in the quest line that a qualifying city is checked at random each
  turn.

### 6. MINOR - SR, guide rule 5 - global quest events have no live precedent; other players' quest-log lines are keyed by the opener's trigger ID

The guide calls the race pattern "exactly how the base game's own quests work". In the live mod (core and every
loaded module, Horizons rounds 1-4 included) none of the 20 quest events is global; all 44 global events are
non-quest, mostly the quests' DONE events (`Assets\XML\Events\CIV4EventInfos.xml`, e.g. EVENT_HORSE_WHISPERING_1 vs
_DONE_1). The engine does handle a global quest (`Sources\CvPlayer.cpp` 20714-20725; r5a confirms delivery and
clearing).

One side effect is new. Each player's quest-log line is stored under the trigger-data ID of the event that created it
(20711), and removed by the first message carrying that ID (22726-22735). For a global quest every other player's
line carries the opener's ID. Trigger IDs start at 8192 in every player's own list and step by 8192
(`Sources\FFreeListTrashArray.h` 14, 175, 380-382), so an opener's ID can equal one of the player's own quest IDs
(a saga chapter). Closing the race then removes the wrong line from that player's Turn Log, until the other quest
closes. This is cosmetic and rare; the quest state itself is right.

Fix (optional): the base game's own shape. Make the opening trigger, `OPEN` and the quest non-global, with OPEN
still adding the quest through `AdditionalEvents`, and keep the done trigger and its events global. A global done
event clears each player's own quest, with the fail text for the losers (21862-21868). Each civilization then joins
the race when it learns the opening tech:

* No leak: OPEN has no cost, and a quest refused after the race is won (`canDoEvent` 21689-21708) is simply skipped.
* A Revolution newcomer can join a race that is still open.
* Each player sees the race's story popup, which today only the opener ever sees (note 2).
* Each quest line carries the player's own ID.

The trade-off is the guide's "opens for everyone at once".

### 7. MINOR - SA - Stars chapter 1 and Library chapter 4 retell round-1 wonders almost line for line

* `TXT_KEY_EVENT_TRIGGER_HZ_SA_STARS_C1_1` (`..._SA_CIV4GameText.xml` 188): bronze disc, gold sun or full moon,
  crescent, thirty-two stars with seven as the Pleiades, the solstice arcs, found near Nebra in 1999. That is the
  round-1 World Wonder Nebra Sky Disc's pedia (`Assets\XML\GameText\Modules\Horizons\Horizons_HA_CIV4GameText.xml` 176).
* `TXT_KEY_EVENT_TRIGGER_HZ_SA_LIBRARY_C4_1` (SA text 100): "by 1500 presses in more than two hundred towns had turned
  out millions of books" and the Encyclopedie's 17 + 11 volumes and ban. These repeat the round-1 wonders Gutenberg's
  Press and Encyclopedie (`Horizons_HR_CIV4GameText.xml` 32, 104). The round-5 guide itself assigned both subjects; the
  round-4 review treated the same kind of repeat as MINOR.
* Fix: retell from another angle, e.g. Stars 1 the Pleiades as a farmer's calendar, and Library 4 what cheap books
  did to readers. Or name the round-1 wonders and add them as extra entries of the chapter lists. SA's validator
  blocked cross-batch references; validate SA together with HA and HR.

### 8. MINOR - SG, SA - the crown rules are told three ways

Hint 4 (`..._SG_CIV4GameText.xml` 48): "Trophies, relics and crowns cannot be built. If the city that holds one is
captured, the treasure changes hands." Crowns are `bNeverCapture` and are destroyed on any change of owner
(`Sources\CvPlayer.cpp` 2534). SB's crown strategy texts say so ("It can never be captured: if its city falls, the
crown is lost"). SA's three crown strategy texts say nothing.

Fix: hint 4 "... trophies and relics change hands with their city; a saga's crown is lost with it". Add SB's sentence
to the SA crown strategies in `gen_sa.py`.

### 9. MINOR - SG - "Nain Singh Rawat" duplicates the live great person "Nain Singh"

The live mod already names him: `TXT_KEY_GREAT_PERSON_NAIN_SINGH`, a Great Engineer name
(`Assets\XML\Units\U_Land_CIV4UnitInfos.xml` 37940; text `CIV4GameTextInfos_GreatPeople.xml` 9782). SG adds
`TXT_KEY_GREAT_PERSON_HZ_NAIN_SINGH_RAWAT` to the Scientist list (`zDepend_Horizons_SG_CIV4UnitInfos.xml` 15). His
hint (hint 10) can stay. Fix: replace the name in `gen_sg.py`, e.g. with Kishen Singh, his cousin and fellow pundit.
No other SG name collides with live or rounds 1-4 names.

---

## Notes (not findings)

1. **Ties are rarer than `notes_SR.md` says.** C2C runs a player's `doTurn` and `doEvents` at the start of that
   player's own turn (`Sources\CvPlayer.cpp` 12271-12276, `setTurnActive` default `bDoTurn` true). The player answers a
   done popup in their own turn, before any AI acts. "The human's popup waits until their next turn while the AI wins
   at once" does not happen in a single-player game.
2. **Only the opener sees a race's story.** `TriggerText` and the picture go to the civilization that fires the
   opener. Everyone else gets a silent quest line, plus the world news if they have met the opener
   (`setTriggerFired` 20838-20855). A global event's `LocalInfoText` reaches only the applying player (22115-22143).
   See finding 6 for a fix.
3. **SB sends world news for every chapter.** All 18 chapter triggers have world news; SA has only 3. Every
   civilization that has met a saga-runner hears of each of its chapters. In a big game that is a steady trickle of
   messages. Consider news only for chapter 6, as SA does.
4. **Nearest city.** On the player's map the Earth's polar rows (64-73) lie next to the space rows, so a plot race's
   nearest city can be an orbital city. Its Earth trophy and great person then land in space. This is harmless: grants
   ignore map categories, and great people can join or research where they stand. The same holds for SA's chapter-6
   great people.
5. **Empire chapters with `BuildingExtraCommerces`** (Map 2 and Map 5) reach only cities that exist at that moment
   (`Sources\CvPlayer.cpp` 22287-22299). After a modifier recalculation (every module install triggers one) the replay
   reaches all current cities. This matches the live precedent EVENT_HORSE_WHISPERING_DONE_3; `notes_SB.md` says so.
6. **Quest lines that list fewer buildings than the XML accepts** (harmless): Stars 2 and 4 omit the Planetarium and
   Astronomical Database, Stars 6 the Ephemeris Reconciliation Observatory, Flight 5 the Wireless Space Launch and
   Lunar Launch Site. Stars 1's "watched from two places" can be two buildings in one city.
7. **Titles that are live wonder names.** Library 3 is called "The House of Wisdom" and the Silk Road saga "The Silk
   Road", both live World Wonders, and neither is in its chapter's goal list. A player may think building the wonder
   advances the chapter. Flight 4 "Twelve Seconds" retells the round-1 Kitty Hawk wonder in one sentence (fine).
8. **Performance on the player's map.** An open plot race costs each civilization one pass over 21,600 plots per
   turn, and the plot type, feature and terrain are compared before any unit loop (`Sources\CvPlot.cpp` 12002-12133).
   Six civilizations run events (NPCs skip `doEvents`, `CvPlayer.cpp` 3844). With five plot races open that is about
   650,000 cheap tests, tens of milliseconds against a turn of about 17 s. A unit search (684 units, up to 109 types
   each) runs only once a plot qualifies. The Summit race (finding 2) would keep its scan forever.
9. **Style:** SB numbers its quest lines "(1 of 6)" and SA does not. SB's fail texts read "has been lost to us", SA's
   "has been lost".

## In-game evidence (r5a, 14:48, C2C_Sol Duel, 16 turns)

* The engine claims are confirmed:
  * 13 races opened and their quest reached the other player ("the quest is also in the logs of 1 of 1 other
    players");
  * 11 were won, each with its trophy granted and its quest cleared for both players, including the loser test of
    Round Libya;
  * saga chapters chained through AdditionalEvents (Silk 1-4, Map 1-2, Stars 1);
  * `logs\PythonErr.log` is empty (PYTOTAL: 0 handler errors).
* "SR_CITY_OF_A_MILLION: OPENING NEVER FIRED", yet the Golden Milestone stands in Brisbane. This is consistent with
  the opener and the done trigger running in the same `doEvents` pass (opener at a lower trigger index, AI applies at
  once), so the harness never saw the quest open. It is not a content fault.
* The STUCK lines are not content evidence as they stand:
  * Everest's set-up in r5a found a non-peak Ice plot ("found TERRAIN_TUNDRA/... at 34,27" without "plot type 0").
    `r5_lists.tsv` has carried `plottype=0` since 14:52.
  * Several saga steps set the population exactly to the threshold ("population for 6/8/20") while the test cities
    were shrinking (pop 190 -> 177).
  * The Map 3 step reported "NONE OF THE LIST IS ACTIVE HERE". A Cartographer's Shop needs one of
    Books/Paper/Scrolls/Tablets; a Modern Cartographer needs power plus Books or Computers.
  * Orteig needs `BONUS_AIRCRAFT` for any airport to stay active.
  * Re-run with the 14:53 scenario before drawing conclusions.

## Checked and found sound

Engine (all in `Sources\`, this build)

* **Race pattern.**
  * A global opener marks itself fired for all players when OPEN is applied (`CvPlayer.cpp` 21743-21746 ->
    20796-20811).
  * OPEN's quest is applied through AdditionalEvents after the clears (21855-21894, 22172-22183). It passes the quest
    check of `canDoEvent` while the done trigger is unfired (21689-21708), and is set for every player
    (20714-20725).
  * The quest never expires: its data hold no city, unit or other player, and the opener has no ObsoleteTechs or
    civic (22771-22840).
  * A done choice clears the quest for everyone, with the fail text for all but the winner (21862-21868, 22724-22740).
* **The OPEN workaround is right.** `initInGame` marks a global trigger fired for a newcomer if any other player
  holds any of its events, expired ones included (558-590, `getEventOccured(.., true)` 20667-20679). OPEN is never
  cleared, so no newcomer re-fires an opener.
* **Saga pattern.**
  * Quest k+1 carries chapter k's trigger data, so it fails only if chapter k picked a city that is later lost.
    Conquest, trade and flips all re-create the city with a new ID (`acquireCity` 2557-2563).
  * The "can fail" lists in `notes_SA.md` match the XML.
* **No leaks.** Every one of the 70 triggers has a choice that is always applicable:
  * openers: OPEN or Q1;
  * race done triggers: the golden age (no city);
  * empire chapters: free great people (at the capital, `CvPlayer.cpp` 22436-22452) or a golden age;
  * city chapters: happy turns, `iHappy`, a great person in the city (`CvCity.cpp` 18728-18735) or free specialists;
  * finales: every choice, since the crown city cannot already hold a `bNeverCapture` crown.

  No gold, tech percent, population loss or culture cost anywhere. The two culture rewards (Flight 1, Map 3) always
  sit beside free choices.
* **AI.**
  * `AI_chooseEvent` takes the best of the valid choices (CvPlayerAI.cpp 21157-21195).
  * Values: event-only building 300 x hammer percent, great person 200 x (20679-20731).
  * The recursion through AdditionalEvents and ClearEvents is one level deep everywhere (21118-21149): quests and
    crown events have no follow-ups.
* **Plot races.**
  * The whole-map search runs without `bPickCity` (`CvPlayer.cpp` 21082-21093). The nearest own city is found with
    `bSameArea` false (21106-21109, `CvMap.h` 110).
  * A unit of the list must stand on a qualifying plot (`CvPlot.cpp` 12113-12133, `CvUnit.cpp` 24974-24980).
  * The recorded unit never blocks a choice (`CvUnit::canApplyEvent` 25014-25026).
  * A winner without cities still gets the golden age.
* **Reach.**
  * Peaks are passable from Mountaineering (`CIV4TechInfos.xml` bCanPassPeaks on TECH_MOUNTAINEERING, `CvPlot.cpp`
    5600-5609).
  * Submarines enter FEATURE_ICE (`CvUnit.cpp` 6096).
  * A city of 45 is the 1,000,000 census line (`CvCity.cpp` 6985-7037).
  * I spot-checked SR's unit lists against the survey of terrain rules: galley, catamaran, trireme, cog, knarr,
    galleass, dhow, caravel, ironclad, iron frigate, paddle steamer, submarines.
* **Goal lists** (my own check of all 42 `BuildingsRequired` lists against the merged live mod):
  * every building exists;
  * every forward replacement is in its list, except Blackened Skies (deliberate, noted by SA) and the Hypermarket
    for Longitude (deliberate, the Townclock never goes obsolete);
  * each list has an ordinary or national building that is available at the chapter's own tech and on Earth. Its
    continuous needs are manufactured bonuses or power (Library: Bricks plus a writing medium; Glassblower: Sand;
    Observatory: Glassware). The exceptions are the three Sol race openers, whose colony cores are space-only by
    design;
  * wonders appear only as extra entries;
  * empire counts include replaced buildings (`CvCity.cpp` 14388, 22325), and obsolete buildings are removed
    (22283-22312).
* **Rewards.**
  * A granted building gets its `iTimeBuilt` (`CvCity.cpp` 14251-14256), so the relics' culture doubling works
    (12071-12076).
  * `iGlobalHappiness`, `iGlobalTradeRoutes`, `iGlobalHealth`, `iGlobalGreatPeopleRateModifier` and
    `iWorkerSpeedModifier` are player-wide (`CvPlayer.cpp` 7511-7556); `iLineOfSight` is city-local (`CvCity.cpp`
    4794).
  * SB's per-building happiness and health rewards sit on empire events only, where they are player modifiers
    (22301-22321).
  * No bonus, `SPECIALIST_CITIZEN`, `iTechPercent` or `iFood` anywhere.
* **Save compatibility.** Events and triggers in saves are remapped by type (`CvPlayer.cpp` 19151, `CvStructs.cpp` 59).
  Horizons is the last loaded module with event files (zWIP is `bLoad` 0), and the S* files sort after every earlier
  Horizons event file, so even the unremapped countdown list keeps its indices.

Balance

* Trophies, relics and crowns sit inside the era envelopes of `survey\wonder_tag_usage.tsv` and
  `national_wonder_tag_usage.tsv`:
  * global health 1 on Medieval and Renaissance relics, like the median national wonders of those eras;
  * worker speed 15 below the World Wonder medians of 25-50;
  * the crowns' global trade routes 2 against the Nanotech wonder median of 3;
  * the crowns' global happiness 1-2 against Nanotech 1 and Stellar 4;
  * global great-people modifier 10-15 against the wonder medians of 20-50.
  * These all sit in late wonders, where they are rare (2-6 percent).
* Free specialists come from Medieval on (x46 and later), inside the round-4 envelope.
* Rewards carry no gold, so the player's 1.3 billion treasury does not matter.

Texts

* Every quest line states the goal as the XML tests it (populations, happiness and health margins with the right
  sign, `CvCity.cpp` 18432-18460; religions counted per city or per empire as stated; techs; building lists, with
  the omissions in note 6).
* Every placeholder sits in a slot the DLL fills:
  * popup `%s2` = city (`CvPlayer.cpp` 21372-21384);
  * trigger news `%s1` own adjective, `%s2` city (21393-21403);
  * LocalInfoText `%s2` city (22125-22133).
* Quest lines and fail texts take no arguments.
* All 579 keys are referenced and unique across the game text, ASCII only, with no stray percent sign.
* None of the 38 building names is already used as a name anywhere in live or rounds 1-4 game text (only the great
  person "Gerardus Mercator" shares a word). Guide pages are within the length of installed pages (Epics 2: 7,244
  characters; Orbital Wonders: 12,599).
* History: I flagged only what is obviously off. The texts tell legends as legends and name Henson, Tenzing and the
  local peoples. They leave the living 1997 champion unnamed and tell Scott's deaths plainly.
